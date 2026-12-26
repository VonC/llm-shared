"""Prepare a build: the `pre` command, which a consuming `build.bat` calls before its gate.

Step 10 of v0.14.0 build-release-lifecycle (design decisions Q05, Q11, Q14 and
Q23). `pre` ends with one line on stdout, the path of a handoff: the batch file
that gives the build its version, title and arguments. The launcher calls that
file in the scope of `build.bat`; everything a person reads goes to stderr.

An ordinary build takes no lock and writes no record. It reads `version.txt` and
no declaration of the project, so it also works below the tooling minimum or
beside a pending release, with one warning for each. Its handoff has a fresh id.

A release needs a build owner, the command processor `build.bat` started for
this build, since only that build may report the result of the gate. It runs in
this order: the checks, the operation lock, the checks again, the first record,
the writes, then the handoff. The caller's invocation identifier must be unused
at both checks. When the handoff cannot be published, the lock that was left to
the release is taken back and the project restored.

`available` names what the shipped command prepares. Step 11 adds the release,
whose gate result `post` now receives; `snap` is refused until the snapshot
exists. Tests pass the kinds and the boundaries they need.
"""

from __future__ import annotations

import contextlib
import secrets
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from tools.release_workflow import process_ancestry
from tools.release_workflow.artifacts import (
    PreparedArtifacts,
    prepare_artifacts,
    resolve_artifacts,
)
from tools.release_workflow.lifecycle.admission import lock_refusal
from tools.release_workflow.lifecycle.handoff import Handoff, handoff_name
from tools.release_workflow.lifecycle.messages import RECOVER
from tools.release_workflow.lifecycle.owner import build_owner
from tools.release_workflow.lifecycle.pending import scan
from tools.release_workflow.lifecycle.preflight import PreflightPorts, ReleasePreflight
from tools.release_workflow.lifecycle.preparation import (
    PreparationError,
    PreparationPorts,
    begin_release,
    prepare_release,
    regain,
    undo,
)
from tools.release_workflow.lifecycle.words import (
    COMMAND,
    BuildKind,
    WordsError,
)
from tools.release_workflow.lifecycle.words import scan as scan_words
from tools.release_workflow.managed_files import ManagedWriteError
from tools.release_workflow.operation_lock import OperationLock, OperationLockError
from tools.release_workflow.results import OperationResult
from tools.release_workflow.sources.anchor import read_document
from tools.release_workflow.sources.model import FileView

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable
    from pathlib import Path

    from tools.release_workflow.invocation import InvocationContext
    from tools.release_workflow.lifecycle.preflight import ReleasePlan
    from tools.release_workflow.lifecycle.transaction import Transaction
    from tools.release_workflow.lifecycle.words import BuildWords
    from tools.release_workflow.process_ancestry import Ancestor
    from tools.release_workflow.windows_process import ProcessIdentity

_BUILD_ID_BYTES = 16
_FAILURES = (ValueError, OSError)
_BATCH_ENTRY = "explicit-batch"


class PreError(ValueError):
    """A build `pre` refuses before any write: status 2."""

    exit_code = 2


def _build_id() -> str:
    """Issue the id of one ordinary build."""
    return secrets.token_hex(_BUILD_ID_BYTES)


@dataclass(frozen=True)
class PrePorts:
    """The boundaries of `pre`, with their production defaults."""

    preflight: PreflightPorts = field(default_factory=PreflightPorts)
    preparation: Callable[[InvocationContext, ProcessIdentity], PreparationPorts] = PreparationPorts.of
    ancestors: Callable[[], Iterable[Ancestor]] = process_ancestry.ancestors
    build_id: Callable[[], str] = _build_id
    publish: Callable[[Handoff, PreparedArtifacts], Path] = Handoff.publish


def _check_invocation(context: InvocationContext, ports: PrePorts) -> None:
    """Refuse an invocation identifier that a record of this project already holds."""
    identifier = context.request.invocation
    if identifier is None:
        return
    state = scan(context.artifacts, probe=ports.preflight.probe)
    for known in (*state.pending, *state.finished):
        if known.record.invocation == identifier:
            msg = f"the invocation identifier {identifier} already belongs to {known.identifier}; use a new one for each attempt"
            raise PreError(msg)


def _published(context: InvocationContext, ports: PrePorts, handoff: Handoff, prepared: PreparedArtifacts) -> str:
    """Publish the handoff, read it back where the declarations place it now, and return the line that names it."""
    ports.publish(handoff, prepared)
    path = resolve_artifacts(context.project, context.git).home / handoff_name(handoff.identifier)
    if path.read_bytes() != handoff.encode():
        msg = f"{path} does not hold the handoff this run wrote"
        raise ManagedWriteError(msg)
    # A normal batch line ending, which the launcher's check of the whole line needs.
    return f"{path}\r\n"


def _failure(notices: list[str], exc: Exception) -> OperationResult:
    """Report why no build is prepared, with the status the error carries, 1 without one."""
    if isinstance(exc, PreparationError):
        return OperationResult(exc.exit_code, diagnostics=(*notices, *exc.diagnostics))
    return OperationResult(getattr(exc, "exit_code", 1), diagnostics=(*notices, f"pre failed: {exc}", *getattr(exc, "__notes__", ())))


@dataclass(frozen=True)
class _Started:
    """A release whose first record is written: its transaction, the plan made under the lock and the boundaries of its writes."""

    transaction: Transaction
    plan: ReleasePlan
    ports: PreparationPorts


@dataclass(frozen=True)
class PreCommand:
    """The `pre` handler; `available` are the kinds of build it prepares."""

    ports: PrePorts = field(default_factory=PrePorts)
    available: frozenset[BuildKind] = frozenset({BuildKind.ORDINARY, BuildKind.RELEASE})

    def __call__(self, context: InvocationContext) -> OperationResult:
        """Prepare what the words ask for, and print the path of its handoff."""
        notices: list[str] = []
        try:
            words = self._words(context)
            line = (self._ordinary if words.kind is BuildKind.ORDINARY else self._release)(context, words, notices)
        except _FAILURES as exc:
            return _failure(notices, exc)
        return OperationResult(data=line, diagnostics=tuple(notices), verbatim=True)

    def _words(self, context: InvocationContext) -> BuildWords:
        """Read the words again from the operation tokens, and refuse what this command does not prepare or its launcher would not see."""
        words = scan_words(context.operation)
        if words.kind not in self.available:
            msg = f"a {words.kind.value} is unavailable in this tooling checkout"
            raise WordsError(msg)
        if context.entry_kind == _BATCH_ENTRY and context.original_argv[:1] != (COMMAND,):
            msg = f"{COMMAND} must be the first word after the launcher, which otherwise would not call the handoff"
            raise WordsError(msg)
        return words

    def _owner(self, context: InvocationContext) -> ProcessIdentity | None:
        """Find the command processor `build.bat` started for this build."""
        return build_owner(self.ports.ancestors(), context.git.environment.values, context.project.root)

    def _ordinary(self, context: InvocationContext, words: BuildWords, notices: list[str]) -> str:
        """Hand the current version over, whatever is pending."""
        document = read_document(context.project.root, FileView())
        handoff = Handoff(self.ports.build_id(), str(document.token), document.title, self._owner(context), words.build_params,
                          words.must_fail, non_interactive=context.non_interactive)
        # A value no batch line can carry is refused before the artifact home is made.
        handoff.encode()
        state = scan(context.artifacts, probe=self.ports.preflight.probe)
        if state.blocked:
            notices.append(f"warning: this build uses the files as they are: {'; '.join(state.describe())}")
        return _published(context, self.ports, handoff, prepare_artifacts(context.artifacts, context.git))

    def _release(self, context: InvocationContext, words: BuildWords, notices: list[str]) -> str:
        """Check, write and hand over a release that awaits the gate of this build."""
        owner = self._owner(context)
        if owner is None:
            msg = "a release is prepared only by build.bat, which starts one command processor of its own for each build; run build.bat rel"
            raise PreError(msg)
        _check_invocation(context, self.ports)
        started = self._started(context, self.ports.preparation(context, owner), notices)
        released = prepare_release(started.transaction, started.plan, started.ports)
        notices += released.notices
        line = self._handed_over(context, words, started, released.token)
        notices.append(f"the release {started.transaction.identifier} of v{started.plan.target} awaits the result of its gate; "
                       f"if this build stops before that, {RECOVER}")
        return line

    def _started(self, context: InvocationContext, ports: PreparationPorts, notices: list[str]) -> _Started:
        """Check the release, take the lock, check it again and write the first record; only the second plan is kept."""
        preflight = ReleasePreflight(context, self.ports.preflight)
        try:
            with preflight:
                preflight.run()
                lock = self._locked(prepare_artifacts(context.artifacts, context.git))
                try:
                    plan = preflight.replan()
                    _check_invocation(context, self.ports)
                    transaction = begin_release(lock, plan, ports)
                except BaseException:
                    with contextlib.suppress(OperationLockError):
                        lock.release()
                    raise
        finally:
            notices += preflight.diagnostics
        notices += (*plan.notices, *plan.describe(context.project.root))
        return _Started(transaction, plan, ports)

    def _locked(self, prepared: PreparedArtifacts) -> OperationLock:
        """Take the operation lock; one kept for a release refuses this one, another operation's is contention."""
        try:
            return OperationLock(prepared, probe=self.ports.preflight.probe).acquire()
        except OperationLockError as exc:
            raise lock_refusal(prepared, exc) from exc

    def _handed_over(self, context: InvocationContext, words: BuildWords, started: _Started, token: str) -> str:
        """Publish the handoff of the release, or take the lock back and restore the project."""
        transaction, plan = started.transaction, started.plan
        try:
            handoff = Handoff(transaction.identifier, str(plan.target), plan.title, started.ports.owner, words.build_params, words.must_fail,
                              token, non_interactive=context.non_interactive)
            return _published(context, self.ports, handoff, PreparedArtifacts(context.artifacts.project, context.artifacts.destination))
        except _FAILURES as exc:
            try:
                transaction = regain(transaction)
            except PreparationError as lost:
                raise PreparationError(lost.exit_code, (f"the handoff was not published: {exc}", *lost.diagnostics)) from exc
            raise undo(transaction, exc, started.ports.access) from exc


# eof
