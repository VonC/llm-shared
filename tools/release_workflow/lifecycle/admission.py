"""Admit a standalone writer: `versions set`, `changelog`, `fixes init` and `fixes convert`.

Step 6 of v0.14.0 build-release-lifecycle (design decisions Q08, Q09 and Q13).
A crash can free the operation lock of a release that is still pending, so
holding that lock proves nothing by itself. `admit_writer` runs under the
writer's own lock and stops on anything pending; it returns the finished
transactions, whose kept evidence stops nobody.

A writer whose tooling is below the project's minimum first calls
`prepare_minimum`. It takes the lock, admits the writer, makes the one fetch
of the tooling's tags and compares again, before any declaration of a domain is
read. The lock is then released: the writer's own locked run admits itself
again, since something may have become pending in between.

Step 10 shares `lock_refusal` with `pre`, which takes the same lock. Step 12
gives a release and a snapshot `take_lock`, which words that refusal itself.
"""

from __future__ import annotations

import contextlib
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Protocol

from tools.release_workflow.artifacts import prepare_artifacts
from tools.release_workflow.configuration import (
    UntrustedConfigurationError,
    load_configuration,
    read_declarations,
)
from tools.release_workflow.lifecycle.pending import scan
from tools.release_workflow.lifecycle.tooling_minimum import PRODUCTION, MinimumCheck
from tools.release_workflow.managed_evidence import STANDALONE
from tools.release_workflow.managed_transition import (
    DEFAULT_PORTS,
    TransitionError,
    check_leftover,
)
from tools.release_workflow.operation_lock import (
    LockState,
    OperationLock,
    OperationLockError,
    inspect_lock,
)
from tools.release_workflow.windows_process import MutexBusyError, process_state

if TYPE_CHECKING:
    from collections.abc import Callable, Generator, Sequence

    from tools.release_workflow.artifacts import ArtifactDeclaration, PreparedArtifacts
    from tools.release_workflow.invocation import InvocationContext
    from tools.release_workflow.managed_transition import (
        TransitionLock,
        TransitionPorts,
    )
    from tools.release_workflow.results import OperationResult
    from tools.release_workflow.windows_process import ProcessIdentity, ProcessState

_INVALID = 2


class WriterContext(Protocol):
    """What an admission needs of a writer's inputs: the declared artifact home."""

    @property
    def artifacts(self) -> ArtifactDeclaration:
        """Return the declared artifact home."""
        ...


def finished_owners(context: WriterContext) -> frozenset[str]:
    """Return the finished transactions, for a release that checked the pending ones itself."""
    return scan(context.artifacts).finished_owners


def admit_writer(context: WriterContext, lock: TransitionLock, *,
                 probe: Callable[[ProcessIdentity], ProcessState] = process_state) -> frozenset[str]:
    """Return the finished transactions, or stop a standalone writer because something is pending.

    Evidence whose owner cannot be read is left to `check_leftover`, which every
    writer calls next and which names what the directory holds.

    Raises:
        OperationLockError: The writer does not hold the lock of this project.
        TransitionError: Status 2; the message names each pending transaction and file.
    """
    lock.verify_held(context.artifacts)
    state = scan(context.artifacts, probe=probe)
    lines = (*(known.describe() for known in state.pending),
             *(line for orphan in state.orphans if orphan.identifier is not None for line in orphan.describe()))
    if lines:
        msg = f"a release or snapshot of this project is not finished, so nothing is written: {'; '.join(lines)}"
        raise TransitionError(msg, exit_code=_INVALID)
    return state.finished_owners


@dataclass(frozen=True)
class PreparedWriter:
    """A writer's context whose declarations can be trusted, and what the preparation has to say on stderr."""

    context: InvocationContext
    notices: tuple[str, ...] = ()

    def run(self, execute: Callable[[InvocationContext], OperationResult]) -> OperationResult:
        """Run the writer on that context, its own output after the notices, which a failure keeps as notes."""
        with _noting(self.notices):
            result = execute(self.context)
        return replace(result, diagnostics=(*self.notices, *result.diagnostics))


@contextlib.contextmanager
def _noting(notices: Sequence[str]) -> Generator[None]:
    """Keep what was already done as notes of a failure raised inside."""
    try:
        yield
    except ValueError as exc:
        for notice in notices:
            exc.add_note(notice)
        raise


def lock_refusal(prepared: PreparedArtifacts, exc: OperationLockError) -> TransitionError:
    """Say why the operation lock could not be taken: kept for a release or snapshot (2), or held by another operation (1)."""
    view = inspect_lock(prepared)
    if view.state is LockState.RETAINED:
        return TransitionError(f"the operation lock is kept for the release or snapshot {view.handoff}, which is not finished, so nothing is written: {exc}",
                               exit_code=_INVALID)
    return TransitionError(f"another operation holds this project, so nothing is written: {exc}", exit_code=1)


def take_lock(prepared: PreparedArtifacts, probe: Callable[[ProcessIdentity], ProcessState]) -> OperationLock:
    """Take the operation lock; one kept for a release refuses this one, another operation's is contention.

    Raises:
        TransitionError: The lock is kept (2) or held (1), see `lock_refusal`.
    """
    try:
        return OperationLock(prepared, probe=probe).acquire()
    except OperationLockError as exc:
        raise lock_refusal(prepared, exc) from exc


@contextlib.contextmanager
def _held(prepared: PreparedArtifacts, ports: TransitionPorts) -> Generator[TransitionLock]:
    """Hold the operation lock; one kept for a release is a refusal, another operation's is contention."""
    try:
        lock = ports.lock_factory(prepared, probe=ports.probe).acquire()
    except OperationLockError as exc:
        raise lock_refusal(prepared, exc) from exc
    try:
        yield lock
    except BaseException:
        with contextlib.suppress(OperationLockError):
            lock.release()
        raise
    try:
        lock.release()
    except OperationLockError as exc:
        msg = f"nothing is written; releasing the operation lock failed and its record remains until this process ends: {exc}"
        raise TransitionError(msg, exit_code=1) from exc


def prepare_minimum(context: InvocationContext, ports: TransitionPorts | None = None) -> PreparedWriter:
    """Return the writer's context with trusted declarations, after one fetch of the tooling's tags when they need it.

    A context whose declarations are already trusted is returned as it is,
    without a lock or a read.

    Raises:
        TransitionError: The writer is not admitted (2), or another run holds the project or the repository (1).
        UntrustedConfigurationError: The tooling is still below the minimum, or its fetch failed; its notes hold the notices.
    """
    if not isinstance(context.declared, UntrustedConfigurationError):
        return PreparedWriter(context)
    active = DEFAULT_PORTS if ports is None else ports
    notices: list[str] = []
    with _noting(notices), _held(prepare_artifacts(context.artifacts, context.git), active) as lock:
        return PreparedWriter(_compared(context, lock, active, notices), tuple(notices))


def _compared(context: InvocationContext, lock: TransitionLock, ports: TransitionPorts, notices: list[str]) -> InvocationContext:
    """Compare the minimum the project declares now, fetching once the writer is admitted, then load the declarations just read."""
    declarations = read_declarations(context.project)
    check = MinimumCheck(context.project, declarations.minimum, context.runtime.root, context.git, ports=PRODUCTION)

    def admit() -> None:
        finished = admit_writer(context, lock, probe=ports.probe)
        notices.extend(check_leftover(context.artifacts, STANDALONE, ports, finished=finished))

    try:
        with check:
            verdict = check.fetch_once(admit)
    except MutexBusyError as exc:
        msg = f"the tooling's tags cannot be fetched now, so nothing is written: {exc}"
        raise TransitionError(msg, exit_code=1) from exc
    finally:
        notices.extend(check.diagnostics)
    if not verdict.satisfied:
        raise verdict.refusal()
    return replace(context, declared=load_configuration(context.project, declarations=declarations))


# eof
