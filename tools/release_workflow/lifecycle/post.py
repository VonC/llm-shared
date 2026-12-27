"""Receive the result of a build's gate: the `post` command, which `build.bat` calls last.

Step 11 of v0.14.0 build-release-lifecycle (design section "Gate result,
finalization and validation"; decisions Q05, Q06, Q16 and Q19). The command has
three forms, tested in this order:

- `--transaction` is the retry form. It continues a result already recorded, and
  never records a first one.
- A nonempty `release_transaction`, which the handoff of `pre` sets, is a
  release. Its first result is accepted only from the build that ran the gate:
  the recorded owner, with the token only that build received.
- Anything else is an ordinary build, whose gate status is returned: 0 to 3
  unchanged, 1 for any other.

The first recorded result never changes. A red one undoes the release. After a
green one the identity of the release is proved again, then a new tag object,
the same with one `[valid]` line more, takes the place of the unvalidated one by
compare and swap. This is the only tag the engine ever replaces.

Whatever stops that, the tag is read again and alone decides the outcome: the
valid object is validated, the unvalidated one can be tried again or undone, and
anything else is named and left. Every check is local: no remote is contacted.

Step 13 ends a validated release with its engine files: a console is offered
their deletion, and any other caller gets their paths and total size. The gate
has run, so the build has read its handoff, which can go although that build
still runs. Nothing about these files changes the outcome or its status.
"""

from __future__ import annotations

import hashlib
import hmac
import re
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING

from tools.release_workflow import process_ancestry
from tools.release_workflow.artifacts import PreparedArtifacts
from tools.release_workflow.git_objects import GitObjects
from tools.release_workflow.git_queries import GitQueries
from tools.release_workflow.invocation import TRANSACTION_ID
from tools.release_workflow.lifecycle import messages
from tools.release_workflow.lifecycle.annotation import finalized
from tools.release_workflow.lifecycle.cleanup import Cleaner, CleanupPorts, offer
from tools.release_workflow.lifecycle.owner import build_owner
from tools.release_workflow.lifecycle.preparation import undo
from tools.release_workflow.lifecycle.record import (
    Intent,
    IntentKind,
    Outcome,
    RecordError,
    State,
)
from tools.release_workflow.lifecycle.restoration import (
    ProjectAccess,
    completed,
    tag_ref,
)
from tools.release_workflow.lifecycle.transaction import (
    PRODUCTION,
    Transaction,
    TransactionPorts,
    read_record,
)
from tools.release_workflow.lifecycle.validation import (
    check_identity,
    gate_changes,
    observe,
    written,
)
from tools.release_workflow.operation_lock import OperationLockError
from tools.release_workflow.paths import validate_project
from tools.release_workflow.results import OperationResult

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable, Mapping
    from pathlib import Path

    from tools.release_workflow.artifacts import ArtifactDeclaration
    from tools.release_workflow.git import GitExecutionContext
    from tools.release_workflow.invocation import InvocationContext, InvocationRequest
    from tools.release_workflow.lifecycle.record import TransactionRecord
    from tools.release_workflow.process_ancestry import Ancestor

TRANSACTION_VARIABLE, TOKEN_VARIABLE = "release_transaction", "release_gate_token"
_MODE_VARIABLE = "release_non_interactive"
_STATUS = re.compile(r"-?[0-9]{1,10}")
_PUBLIC = frozenset({0, 1, 2, 3})
_FAILED, _REFUSED = 1, 2
_FAILURES = (ValueError, OSError)
_ROLLED_BACK = frozenset({State.RESTORING, State.RESTORATION_INCOMPLETE})


class GateFailedError(ValueError):
    """The gate of a release ended with a failure, so the release is undone."""


def map_gate_status(raw: int) -> int:
    """Return the public status of an ordinary build: 0 to 3 unchanged, 1 for anything else."""
    return raw if raw in _PUBLIC else _FAILED


def validate_post(operation: tuple[str, ...]) -> None:
    """Require one gate status.

    Raises:
        ValueError: The token is missing, repeated or no integer.
    """
    if len(operation) != 1 or _STATUS.fullmatch(operation[0]) is None:
        msg = f"post takes the status of the gate, one integer, not {' '.join(operation) or 'nothing'}"
        raise ValueError(msg)


def _value(environment: Mapping[str, str], variable: str) -> str:
    """Read a variable whatever its capitals, as Windows does; an absent one is empty."""
    return next((value for name, value in environment.items() if name.lower() == variable), "")


def released(request: InvocationRequest, environment: Mapping[str, str]) -> str | None:
    """Return the transaction this call is about, the option before the handoff, or `None` for an ordinary build."""
    return request.transaction or _value(environment, TRANSACTION_VARIABLE) or None


@dataclass(frozen=True)
class PostPorts:
    """The boundaries of `post`, with their production defaults."""

    access: Callable[[ArtifactDeclaration, GitExecutionContext], ProjectAccess] = ProjectAccess.of
    objects: Callable[[GitExecutionContext, Path], GitObjects] = GitObjects
    queries: Callable[[GitExecutionContext, Path], GitQueries] = GitQueries
    ancestors: Callable[[], Iterable[Ancestor]] = process_ancestry.ancestors
    transaction: TransactionPorts = PRODUCTION
    cleanup: CleanupPorts = field(default_factory=CleanupPorts)


def _refused(reason: str) -> OperationResult:
    """End a call that recorded, validated and restored nothing."""
    return OperationResult(_REFUSED, diagnostics=(f"nothing was changed: {reason}",))


def _finished(record: TransactionRecord, outcome: Outcome) -> OperationResult:
    """Acknowledge a transaction that ended with the same gate result."""
    return OperationResult(outcome.status, diagnostics=("the transaction was already finished", messages.outcome_line(record, outcome)))


def _proved(record: TransactionRecord, access: ProjectAccess, tag: str) -> Outcome:
    """Read the tag again and let its object decide; one that cannot be read proves nothing."""
    try:
        found = access.refs.read(tag)
        if completed(record, found):
            return Outcome.VALIDATED
        return Outcome.UNVALIDATED if found == written(record, IntentKind.TAG, tag) else Outcome.UNRESOLVED
    except _FAILURES:
        return Outcome.UNRESOLVED


@dataclass(frozen=True)
class _Finalization:
    """The validation of one release after its green gate."""

    transaction: Transaction
    access: ProjectAccess
    objects: GitObjects
    tooling: Callable[[], GitQueries]
    tag: str
    lines: list[str] = field(default_factory=list[str])

    def run(self) -> Outcome:
        """Validate the release unless its valid tag is already there, and record how it ended."""
        try:
            if not completed(self.transaction.record, self.access.refs.read(self.tag)):
                self._validate()
        except _FAILURES as exc:
            self.lines.append(f"the release was not validated: {exc}")
        outcome = _proved(self.transaction.record, self.access, self.tag)
        try:
            self.transaction.advance(State(outcome.value))
        except _FAILURES as exc:
            self.lines.append(f"the record still says {self.transaction.record.state}: {exc}")
            # A valid tag without its record is no finished release: a retry only has to acknowledge it.
            outcome = Outcome.UNRESOLVED if outcome is Outcome.VALIDATED else outcome
        return outcome

    def _validate(self) -> None:
        """Prove the identity of the release, then replace its tag."""
        view = observe(self.transaction.record, self.access, self.tooling())
        self.lines.extend(gate_changes(self.transaction.record, view))
        findings = check_identity(self.transaction.record, view)
        self.lines.extend(f"the release was not validated: {finding}" for finding in findings)
        if not findings:
            self._replace_tag()

    def _replace_tag(self) -> None:
        """Store the valid tag object, read it back, record the state, then compare and swap the ref."""
        unvalidated = written(self.transaction.record, IntentKind.TAG, self.tag)
        known = self.objects.read_tag(unvalidated)
        valid = replace(known, message=finalized(known.message.encode("utf-8")).decode("utf-8"))
        stored = self.objects.tag(valid.target, valid.name, valid.tagger, valid.message)
        if self.objects.read_tag(stored) != valid:
            msg = f"the tag object {stored} does not read back as it was written"
            raise ValueError(msg)
        intent = Intent(IntentKind.FINALIZATION, self.tag, unvalidated, stored)
        self.transaction.plan(intent)
        if self.transaction.record.state is not State.FINALIZING:
            self.transaction.advance(State.FINALIZING)
        with self.access.mutex(self.access.declaration.project.common_dir):
            self.transaction.perform(intent, lambda: self.access.refs.move(self.tag, stored, unvalidated))


@dataclass(frozen=True)
class PostCommand:
    """The `post` handler."""

    ports: PostPorts = field(default_factory=PostPorts)

    def __call__(self, context: InvocationContext) -> OperationResult:
        """Return the status of an ordinary build, or settle the release this result belongs to."""
        raw = int(context.operation[0])
        identifier = released(context.request, context.git.environment.values)
        if identifier is None:
            mapped = map_gate_status(raw)
            return OperationResult(mapped, diagnostics=() if mapped == raw else (f"the gate ended with status {raw}, so the build ends with status {mapped}",))
        if TRANSACTION_ID.fullmatch(identifier) is None:
            return _refused(f"{TRANSACTION_VARIABLE} holds no transaction id: {identifier!r}")
        return self._release(context, identifier, raw)

    def _release(self, context: InvocationContext, identifier: str, raw: int) -> OperationResult:
        """Check the result against the record, before and under the lock, then settle the release."""
        prepared = PreparedArtifacts(context.artifacts.project, context.artifacts.destination)
        try:
            known = self._answered(context, read_record(prepared, identifier), raw)
            if known is not None:
                return known
            transaction = Transaction.resume(prepared, identifier, ports=self.ports.transaction)
        except RecordError as exc:
            return _refused(str(exc))
        except OperationLockError as exc:
            return OperationResult(_FAILED, diagnostics=(f"another operation holds this project, so nothing was changed: {exc}",))
        known = self._answered(context, transaction.record, raw)
        if known is not None:
            return replace(known, diagnostics=(*known.diagnostics, *transaction.leave()))
        return self._recorded(context, transaction, raw)

    def _answered(self, context: InvocationContext, record: TransactionRecord, raw: int) -> OperationResult | None:
        """Answer a result that changes nothing, from the record alone; `None` lets the call go on."""
        if record.gate is None:
            reason = self._unbound(context, record)
            return None if reason is None else _refused(reason)
        if record.gate.raw != raw:
            return _refused(f"the gate result of {record.transaction} is already recorded as {record.gate.raw}, and never changes")
        outcome = record.state.outcome
        return None if record.state.pending or outcome is None else _finished(record, outcome)

    def _unbound(self, context: InvocationContext, record: TransactionRecord) -> str | None:
        """Say why this call may not give the first result: only the build that ran the gate can."""
        name = f"the {record.kind} {record.transaction} of {messages.target_name(record)}"
        if context.request.transaction is not None:
            way = f"; {messages.RECOVER}" if record.state.pending else ""
            return f"{name} has no recorded gate result, and --transaction only continues one{way}"
        if record.state is not State.AWAITING_GATE:
            return f"{name} is {record.state} and awaits no gate result"
        environment = context.git.environment.values
        owner = build_owner(self.ports.ancestors(), environment, context.project.root)
        if owner is None or owner != record.owner:
            return f"{name} awaits the result of another build, so this one is not taken"
        digest = hashlib.sha256(_value(environment, TOKEN_VARIABLE).encode("utf-8")).hexdigest()
        if record.token_digest is None or not hmac.compare_digest(digest, record.token_digest):
            return f"{name} awaits its result with the token of its build, which this call does not hold"
        return None

    def _recorded(self, context: InvocationContext, transaction: Transaction, raw: int) -> OperationResult:
        """Record the first result, which then never changes, and act on it."""
        try:
            if transaction.record.gate is None:
                transaction.record_gate(raw)
        except _FAILURES as exc:
            return self._ended(context, transaction, Outcome.INCOMPLETE if raw else Outcome.UNRESOLVED, [f"the result of the gate, {raw}, was not recorded: {exc}"])
        access = self.ports.access(context.artifacts, context.git)
        if raw:
            undone = undo(transaction, GateFailedError(f"its gate ended with status {raw}"), access)
            return OperationResult(undone.exit_code, diagnostics=undone.diagnostics)
        if transaction.record.state in _ROLLED_BACK:
            return self._ended(context, transaction, Outcome.INCOMPLETE, ["nothing was changed: the restoration of this release has begun, so it can no longer be validated"])

        def tooling() -> GitQueries:
            return self.ports.queries(context.git, validate_project(context.runtime.root, context.git).root)

        finalization = _Finalization(transaction, access, self.ports.objects(context.git, context.project.root), tooling, tag_ref(transaction.record) or "")
        return self._ended(context, transaction, finalization.run(), finalization.lines)

    def _ended(self, context: InvocationContext, transaction: Transaction, outcome: Outcome, lines: Iterable[str]) -> OperationResult:
        """Pass the lock on or release it, and report the outcome, with the ways on while it is pending and the files it left once validated."""
        record = transaction.record
        green = record.gate is not None and record.gate.raw == 0 and record.state not in _ROLLED_BACK
        reported = (*lines, *transaction.leave(), messages.outcome_line(record, outcome))
        if outcome is Outcome.VALIDATED:
            interactive = not (context.non_interactive or _value(context.git.environment.values, _MODE_VARIABLE))
            left = offer(Cleaner(context.artifacts, self.ports.cleanup), record.transaction, interactive=interactive)
            return OperationResult(outcome.status, diagnostics=(*reported, *left))
        return OperationResult(outcome.status, diagnostics=(*reported, messages.finish(record.transaction) if green else messages.RECOVER))


# eof
