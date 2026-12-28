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

Step 11 adds the release, whose gate result `post` receives. Step 12 adds `snap`,
the snapshot of the `snapshot` command, run in this process. Its handoff says
that the work is done, so the build ends without a gate. When only that handoff
fails, the snapshot stays committed and the report says so. The snapshot's record
names the build owner when there is one.

Step 13 adds one line on stderr to an ordinary build: how many engine files of
finished work can be deleted, and their size. The build never asks about them.
"""

from __future__ import annotations

import contextlib
import secrets
from dataclasses import dataclass, field
from functools import partial
from typing import TYPE_CHECKING

from tools.release_workflow import process_ancestry
from tools.release_workflow.artifacts import (
    PreparedArtifacts,
    prepare_artifacts,
    resolve_artifacts,
)
from tools.release_workflow.lifecycle.admission import take_lock
from tools.release_workflow.lifecycle.handoff import Handoff, handoff_name
from tools.release_workflow.lifecycle.inventory import counting_line
from tools.release_workflow.lifecycle.messages import RECOVER
from tools.release_workflow.lifecycle.owner import build_owner
from tools.release_workflow.lifecycle.pending import scan
from tools.release_workflow.lifecycle.preflight import (
    PreflightPorts,
    ReleasePreflight,
    check_invocation,
)
from tools.release_workflow.lifecycle.preparation import (
    PreparationError,
    PreparationPorts,
    begin_release,
    failure,
    prepare_release,
    regain,
    undo,
)
from tools.release_workflow.lifecycle.snapshot import SnapshotPorts, from_build, run
from tools.release_workflow.lifecycle.snapshot_inputs import Asker, collect
from tools.release_workflow.lifecycle.words import (
    COMMAND,
    BuildKind,
    WordsError,
)
from tools.release_workflow.lifecycle.words import scan as scan_words
from tools.release_workflow.managed_files import ManagedWriteError
from tools.release_workflow.operation_lock import OperationLockError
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
    preparation: Callable[[InvocationContext, ProcessIdentity | None], PreparationPorts] = PreparationPorts.of
    ancestors: Callable[[], Iterable[Ancestor]] = process_ancestry.ancestors
    build_id: Callable[[], str] = _build_id
    publish: Callable[[Handoff, PreparedArtifacts], Path] = Handoff.publish
    ask: Asker = field(default_factory=Asker)


def _published(context: InvocationContext, ports: PrePorts, handoff: Handoff, prepared: PreparedArtifacts) -> str:
    """Publish the handoff, read it back where the declarations place it now, and return the line that names it."""
    ports.publish(handoff, prepared)
    path = resolve_artifacts(context.project, context.git).home / handoff_name(handoff.identifier)
    if path.read_bytes() != handoff.encode():
        msg = f"{path} does not hold the handoff this run wrote"
        raise ManagedWriteError(msg)
    # A normal batch line ending, which the launcher's check of the whole line needs.
    return f"{path}\r\n"


@dataclass(frozen=True)
class _Started:
    """A release whose first record is written: its transaction, the plan made under the lock and the boundaries of its writes."""

    transaction: Transaction
    plan: ReleasePlan
    ports: PreparationPorts


@dataclass(frozen=True)
class PreCommand:
    """The `pre` handler."""

    ports: PrePorts = field(default_factory=PrePorts)

    def __call__(self, context: InvocationContext) -> OperationResult:
        """Prepare what the words ask for, and print the path of its handoff."""
        notices: list[str] = []
        try:
            words = self._words(context)
            prepare = {BuildKind.ORDINARY: self._ordinary, BuildKind.RELEASE: self._release, BuildKind.SNAPSHOT: self._snapshot}[words.kind]
            line = prepare(context, words, notices)
        except _FAILURES as exc:
            return failure("pre", notices, exc)
        return OperationResult(data=line, diagnostics=tuple(notices), verbatim=True)

    def _words(self, context: InvocationContext) -> BuildWords:
        """Read the words again from the operation tokens, and refuse what its launcher would not see."""
        words = scan_words(context.operation)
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
        counted = counting_line(state, probe=self.ports.preflight.probe)
        if counted is not None:
            notices.append(counted)
        return _published(context, self.ports, handoff, prepare_artifacts(context.artifacts, context.git))

    def _release(self, context: InvocationContext, words: BuildWords, notices: list[str]) -> str:
        """Check, write and hand over a release that awaits the gate of this build."""
        owner = self._owner(context)
        if owner is None:
            msg = "a release is prepared only by build.bat, which starts one command processor of its own for each build; run build.bat rel"
            raise PreError(msg)
        check_invocation(context, self.ports.preflight.probe)
        started = self._started(context, self.ports.preparation(context, owner), notices)
        released = prepare_release(started.transaction, started.plan, started.ports)
        notices += released.notices
        line = self._handed_over(context, words, started, released.token)
        notices.append(f"the release {started.transaction.identifier} of v{started.plan.target} awaits the result of its gate; "
                       f"if this build stops before that, {RECOVER}")
        return line

    def _snapshot(self, context: InvocationContext, words: BuildWords, notices: list[str]) -> str:
        """Make the next snapshot, then tell the build that its work is done."""
        owner, asked = self._owner(context), from_build(context, words.level)
        done = run(asked, partial(collect, asked, self.ports.ask), notices, owner=owner,
                   ports=SnapshotPorts(self.ports.preflight, self.ports.preparation))
        record = done.record
        try:
            handoff = Handoff(record.transaction, record.target.version, done.title, owner, snapshot_done=True, non_interactive=context.non_interactive)
            line = _published(context, self.ports, handoff, PreparedArtifacts(context.artifacts.project, context.artifacts.destination))
        except _FAILURES as exc:
            raise PreparationError(1, (f"the snapshot {record.target.version} is committed as {done.commit} and stays; only its handoff "
                                       f"failed, so this build stops: {exc}",)) from exc
        notices.append(done.outcome)
        return line

    def _started(self, context: InvocationContext, ports: PreparationPorts, notices: list[str]) -> _Started:
        """Check the release, take the lock, check it again and write the first record; only the second plan is kept."""
        preflight = ReleasePreflight(context, self.ports.preflight)
        try:
            with preflight:
                preflight.run()
                lock = take_lock(prepare_artifacts(context.artifacts, context.git), self.ports.preflight.probe)
                try:
                    plan = preflight.replan()
                    check_invocation(context, self.ports.preflight.probe)
                    transaction = begin_release(lock, plan, ports)
                except BaseException:
                    with contextlib.suppress(OperationLockError):
                        lock.release()
                    raise
        finally:
            notices += preflight.diagnostics
        notices += (*plan.notices, *plan.describe(context.project.root))
        return _Started(transaction, plan, ports)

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
