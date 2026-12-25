"""Finish or undo the pending release or snapshot of a project: the `recover` command, typed as `crel`.

Step 7 of v0.14.0 build-release-lifecycle (design section "The recover command,
crel and the abandoned lock"; decisions Q06, Q09, Q22, Q23 and Q27). The
command takes no choice about the release: the record says what is due.

- A release that awaits its gate is refused while its build may still run.
  Only a build proved dead lets the command go on, and the proof is made again
  under the operation lock.
- A release whose own valid tag is in place, after a green gate, is completed.
- Everything else goes through the checked restoration.

What a readable record does not explain is only named. The one question the
command ever asks is about an operation lock kept for a record that is lost:
nothing else could free it. Its removal leaves every other file in place, so
what the transaction left is still pending afterwards.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from tools.release_workflow import inputs
from tools.release_workflow.artifacts import PreparedArtifacts
from tools.release_workflow.lifecycle import messages
from tools.release_workflow.lifecycle.pending import scan
from tools.release_workflow.lifecycle.record import (
    CHANGES,
    IntentKind,
    Outcome,
    RecordError,
    RecordSchemaError,
    State,
)
from tools.release_workflow.lifecycle.restoration import (
    WRITTEN_STATES,
    ProjectAccess,
    classify,
    run,
    tag_ref,
)
from tools.release_workflow.lifecycle.transaction import (
    PRODUCTION,
    Transaction,
    TransactionPorts,
    read_record,
)
from tools.release_workflow.operation_lock import (
    LockState,
    OperationLockError,
    inspect_lock,
    remove_abandoned,
)
from tools.release_workflow.results import OperationResult
from tools.release_workflow.windows_process import ProcessState

if TYPE_CHECKING:
    from collections.abc import Callable

    from tools.release_workflow.artifacts import ArtifactDeclaration
    from tools.release_workflow.git import GitExecutionContext
    from tools.release_workflow.invocation import InvocationContext
    from tools.release_workflow.lifecycle.pending import KnownTransaction, RootState
    from tools.release_workflow.lifecycle.record import TransactionRecord
    from tools.release_workflow.lifecycle.restoration import RestorationView
    from tools.release_workflow.operation_lock import LockView

_FAILED, _REFUSED = 1, 2


@dataclass(frozen=True)
class RecoverPorts:
    """The boundaries of a recovery: the project's adapters, the transaction's side effects and the one question."""

    access: Callable[[ArtifactDeclaration, GitExecutionContext], ProjectAccess] = ProjectAccess.of
    transaction: TransactionPorts = PRODUCTION
    confirm: Callable[[str], bool] = inputs.confirm


def _selected(state: RootState, lock: LockView) -> KnownTransaction | None:
    """Choose the transaction to settle: the one the lock is kept for, else the latest pending one."""
    if lock.state is LockState.RETAINED:
        return next((known for known in (*state.pending, *state.finished) if known.identifier == lock.handoff), None)
    return state.pending[-1] if state.pending else None


def _lost(prepared: PreparedArtifacts, identifier: str) -> bool:
    """Tell whether a record is missing or unreadable; one another tooling can read is not lost."""
    try:
        read_record(prepared, identifier)
    except RecordSchemaError:
        return False
    except RecordError:
        return True
    return False


def _completed(record: TransactionRecord, view: RestorationView) -> bool:
    """Tell whether the release's own valid tag is in place; a state that may end validated has a green gate result."""
    tag = tag_ref(record)
    final = None if tag is None else record.intent(IntentKind.FINALIZATION, tag)
    return (final is not None and final.state in WRITTEN_STATES and view.tag is not None and view.tag == final.intended
            and State.VALIDATED in CHANGES[record.state])


def _close(transaction: Transaction) -> tuple[str, ...]:
    """End the command's part of the transaction; a lock that cannot be handed over stays with a process about to end."""
    try:
        transaction.close()
    except (ValueError, OSError) as exc:
        return (f"warning: the operation lock could not be passed on and stays until this process ends: {exc}",)
    return ()


@dataclass(frozen=True)
class RecoverCommand:
    """The `recover` handler."""

    ports: RecoverPorts = RecoverPorts()

    def __call__(self, context: InvocationContext) -> OperationResult:
        """Settle the pending transaction, or name what stands in the way."""
        prepared = PreparedArtifacts(context.artifacts.project, context.artifacts.destination)
        state = scan(context.artifacts, probe=self.ports.transaction.probe)
        lock = inspect_lock(prepared)
        known = _selected(state, lock)
        if known is not None:
            return self._recover(context, prepared, known, state)
        if lock.state is LockState.RETAINED and _lost(prepared, lock.handoff):
            return self._abandoned(context, prepared, lock, state)
        return _named(prepared, state)

    def _refusal(self, record: TransactionRecord) -> str | None:
        """Say why a release that awaits its gate must wait: its build is not proved dead."""
        if record.state is not State.AWAITING_GATE or record.gate is not None:
            return None
        release = f"the release {record.transaction} of {messages.target_name(record)} awaits the result of its gate"
        if record.owner is None:
            return f"{release}, and its record names no build, so nothing proves that the gate ended; nothing was changed"
        state = self.ports.transaction.probe(record.owner)
        if state is ProcessState.DEAD:
            return None
        why = "still runs" if state is ProcessState.ALIVE else "may still run"
        return f"{release}, and its build, process {record.owner.pid}, {why}; nothing was changed: wait for its end, {messages.AGAIN}"

    def _recover(self, context: InvocationContext, prepared: PreparedArtifacts, known: KnownTransaction, state: RootState) -> OperationResult:
        """Take the lock back, settle the transaction and pass the lock on."""
        refusal = self._refusal(known.record)
        if refusal is not None:
            return OperationResult(_REFUSED, diagnostics=(refusal,))
        try:
            transaction = Transaction.resume(prepared, known.identifier, ports=self.ports.transaction)
        except RecordError as exc:
            return OperationResult(_REFUSED, diagnostics=(f"nothing was changed: {exc}",))
        except OperationLockError as exc:
            return OperationResult(_FAILED, diagnostics=(f"another operation holds this project, so nothing was changed: {exc}",))
        try:
            status, lines = self._settle(transaction, self.ports.access(context.artifacts, context.git))
        except (ValueError, OSError) as exc:
            status, lines = _FAILED, (f"the recovery of {known.identifier} failed before any change of the project: {exc}",)
        others = (*(other.describe() for other in state.pending if other is not known), *(line for orphan in state.orphans for line in orphan.describe()))
        return OperationResult(status, diagnostics=(*lines, *_close(transaction), *others))

    def _settle(self, transaction: Transaction, access: ProjectAccess) -> tuple[int, tuple[str, ...]]:
        """Act on the record as it is under the lock: refuse, report, complete or restore."""
        refusal = self._refusal(transaction.record)
        if refusal is not None:
            return _REFUSED, (refusal,)
        outcome = transaction.record.state.outcome
        if not transaction.record.state.pending and outcome is not None:
            return outcome.status, ("the transaction was already finished; only its operation lock was left", messages.outcome_line(transaction.record, outcome))
        view = access.observe(transaction.record)
        if _completed(transaction.record, view):
            transaction.advance(State.VALIDATED)
            return 0, ("the valid tag was already in place; the release is now recorded as complete",
                       messages.outcome_line(transaction.record, Outcome.VALIDATED))
        restoration = run(transaction, classify(transaction.record, view), access)
        return restoration.outcome.status, (*restoration.describe(), messages.outcome_line(transaction.record, restoration.outcome))

    def _abandoned(self, context: InvocationContext, prepared: PreparedArtifacts, lock: LockView, state: RootState) -> OperationResult:
        """Name a lock kept for a lost record, and remove it once a person confirmed that no build runs."""
        report = (*state.describe(), *messages.manual_path(prepared.home, lock.handoff))
        if context.non_interactive:
            return OperationResult(_REFUSED, diagnostics=(*report, "nothing was changed: in a console, crel offers to remove this operation lock"))
        if not self.ports.confirm("\n".join((*report, messages.abandoned_question(lock.path, lock.handoff)))):
            return OperationResult(_REFUSED, diagnostics=("nothing was changed: the operation lock stays",))
        try:
            remove_abandoned(lock, still_abandoned=lambda: _lost(prepared, lock.handoff))
        except OperationLockError as exc:
            if not _lost(prepared, lock.handoff):
                return self(context)
            return OperationResult(_FAILED, diagnostics=(f"nothing was changed: {exc}",))
        remaining = _named(prepared, scan(context.artifacts, probe=self.ports.transaction.probe))
        removed = f"the operation lock {lock.path} was removed; nothing was restored"
        return OperationResult(remaining.status, diagnostics=(removed, *remaining.diagnostics))


def _named(prepared: PreparedArtifacts, state: RootState) -> OperationResult:
    """Report a project without a readable pending record: nothing to do, or files only a person can settle."""
    if not state.blocked:
        return OperationResult(diagnostics=(messages.NOTHING_PENDING,))
    lost = (orphan.identifier for orphan in state.orphans if orphan.identifier is not None and _lost(prepared, orphan.identifier))
    paths = (line for identifier in lost for line in messages.manual_path(prepared.home, identifier))
    return OperationResult(_REFUSED, diagnostics=("no readable record explains the files below, so they stay as they are", *state.describe(), *paths))


# eof
