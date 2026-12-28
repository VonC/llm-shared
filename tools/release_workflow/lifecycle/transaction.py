"""One release or snapshot transaction: its durable record, its intents and the lock that passes between processes.

Step 6 of v0.14.0 build-release-lifecycle (design decisions Q01, Q08 and Q16).
Every change goes through `save`, which writes the complete record by atomic
replacement and only then takes it as the current one: this process never knows
more than the disk does. `check_successor` refuses a record that rewrites
what an earlier one settled, such as a gate result.

`perform` wraps one visible write. Its intent is on disk as planned, then as
possibly applied, before the write is issued; the result follows. Only a
refusal that proves nothing was written makes it proved failed. After any other
error, or a stop, it stays possibly applied, and the restoration decides from
what it finds.

A result this process received may fail to reach the disk. `confirm` records it
again before a restoration in the same process, which Step 9 adds: only this
process can tell that the write was its own.

The operation lock belongs to the transaction from `begin` to a finished state.
`retain` saves a fresh capability in the record first, then hands the lock to
the transaction's id, so a stop between the two leaves a dead process as owner,
which `resume` recovers like any other. `resume` takes the lock back and only
then reads the record it works on.
"""

from __future__ import annotations

import os
import secrets
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from typing import TYPE_CHECKING

from tools.release_workflow.git_index import IndexConflictError, IndexLockedError
from tools.release_workflow.git_refs import RefRefusedError
from tools.release_workflow.lifecycle.record import (
    GateResult,
    IntentState,
    RecordChangeError,
    RecordError,
    State,
    Step,
    TransactionRecord,
    check_successor,
)
from tools.release_workflow.lock_records import new_capability
from tools.release_workflow.managed_files import authorize_write, replace_bytes
from tools.release_workflow.operation_lock import (
    LockState,
    OperationLock,
    RetainedOwnership,
    inspect_lock,
)
from tools.release_workflow.windows_process import process_state

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from tools.release_workflow.artifacts import ArtifactDeclaration, PreparedArtifacts
    from tools.release_workflow.lifecycle.record import Intent
    from tools.release_workflow.managed_files import ManagedTarget
    from tools.release_workflow.windows_process import ProcessIdentity, ProcessState

DIRECTORY_PREFIX = "a.release-transaction."
RECORD_NAME = "record.json"
_RANDOM_BYTES = 8
# Git refuses these before it changes anything.
REFUSALS: tuple[type[Exception], ...] = (RefRefusedError, IndexLockedError, IndexConflictError)


class TransactionError(ValueError):
    """A transaction that cannot start, continue or end as asked, with its public status."""

    def __init__(self, message: str, *, exit_code: int = 1) -> None:
        """Keep the status for the command that reports the failure."""
        self.exit_code = exit_code
        super().__init__(message)


def _local_now() -> datetime:
    """Return the local time with its offset."""
    return datetime.now(UTC).astimezone()


@dataclass(frozen=True)
class TransactionPorts:
    """The side effects of a transaction, with their production defaults."""

    replace: Callable[[ManagedTarget, bytes], None] = replace_bytes
    clock: Callable[[], datetime] = _local_now
    probe: Callable[[ProcessIdentity], ProcessState] = process_state
    capability: Callable[[], str] = new_capability


PRODUCTION = TransactionPorts()


def new_id(clock: Callable[[], datetime] = _local_now, random: Callable[[int], str] = secrets.token_hex) -> str:
    """Issue a transaction id: the local start time, then 16 random hexadecimal digits."""
    now = clock()
    return f"{now.year:04d}{now:%m%dT%H%M%S}-{random(_RANDOM_BYTES)}"


def directory_name(identifier: str) -> str:
    """Name the directory of one transaction in the artifact home."""
    return f"{DIRECTORY_PREFIX}{identifier}"


def record_path(home: Path, identifier: str) -> Path:
    """Locate the record of one transaction."""
    return home / directory_name(identifier) / RECORD_NAME


def read_record(place: ArtifactDeclaration | PreparedArtifacts, identifier: str) -> TransactionRecord:
    """Read the record of a transaction, which must name that transaction, this project and this artifact home.

    Raises:
        RecordError: The record is missing, unreadable, unverifiable or not the one of this transaction here.
    """
    path = record_path(place.home, identifier)
    try:
        record = TransactionRecord.decode(path.read_bytes())
    except OSError as exc:
        msg = f"{path} cannot be read: {exc.strerror}"
        raise RecordError(msg) from exc
    if record.transaction != identifier:
        msg = f"{path} is the record of another transaction, {record.transaction}"
        raise RecordError(msg)
    if [os.path.normcase(name) for name in (record.project, record.home)] != [os.path.normcase(path) for path in (place.project.root, place.home)]:
        msg = f"{path} is the record of another project, {record.project}, with its artifact home {record.home}"
        raise RecordError(msg)
    return record


class Transaction:
    """A transaction this process holds the operation lock for, with the record the disk holds."""

    def __init__(self, prepared: PreparedArtifacts, lock: OperationLock, record: TransactionRecord, ports: TransactionPorts) -> None:
        """Bind a held lock to a record already on disk; `begin` and `resume` call this."""
        self._prepared = prepared
        self._lock: OperationLock | None = lock
        self._record = record
        self._ports = ports
        # Authorized once: the writer revalidates it at every write.
        self._target = authorize_write(prepared.project, record_path(prepared.home, record.transaction))
        self._unrecorded: tuple[Intent, IntentState] | None = None

    @classmethod
    def begin(cls, lock: OperationLock, declaration: ArtifactDeclaration, record: TransactionRecord, *,
              ports: TransactionPorts = PRODUCTION) -> Transaction:
        """Write the first record under a lock the caller holds, in a directory that must be new.

        Raises:
            OperationLockError: The lock is not held for this project.
            TransactionError: The record is not a first one of this project, or its directory exists or cannot be created.
            ManagedWriteError: The record cannot be written; an empty directory may remain, which blocks nothing.
        """
        prepared = lock.verify_held(declaration)
        if len(record.history) != 1 or record.intents or (record.project, record.home) != (str(prepared.project.root), str(prepared.home)):
            msg = f"the record of {record.transaction} is not the first one of a transaction of {prepared.project.root}"
            raise TransactionError(msg)
        target = authorize_write(prepared.project, prepared.home / directory_name(record.transaction))
        try:
            target.revalidate().mkdir()
        except OSError as exc:
            msg = f"cannot create {target.path}: {exc.strerror}"
            raise TransactionError(msg) from exc
        transaction = cls(prepared, lock, record, ports)
        transaction._write(record)
        return transaction

    @classmethod
    def resume(cls, prepared: PreparedArtifacts, identifier: str, *, ports: TransactionPorts = PRODUCTION) -> Transaction:
        """Take back the lock of a transaction, then read its record again under that lock.

        A lock retained for this transaction is transferred with the record's
        capability. Any other lock is acquired, which succeeds only when none
        exists or its owner process is dead.

        Raises:
            RecordError: The record cannot be read, before or under the lock; the lock is left as it was found.
            OperationLockError: Another operation holds the project.
        """
        record = read_record(prepared, identifier)
        lock = OperationLock(prepared, probe=ports.probe)
        view = inspect_lock(prepared)
        secret = record.capability if view.state is LockState.RETAINED and view.handoff == identifier else None
        if secret is None:
            lock.acquire()
        else:
            lock.transfer(RetainedOwnership(view.operation, identifier, secret))
        try:
            return cls(prepared, lock, read_record(prepared, identifier), ports)
        except BaseException:
            if secret is None:
                lock.release()
            else:
                lock.retain(identifier, secret=secret)
            raise

    @property
    def record(self) -> TransactionRecord:
        """Return the record as the disk holds it."""
        return self._record

    @property
    def identifier(self) -> str:
        """Return the transaction id, which owns the evidence and the retained lock."""
        return self._record.transaction

    @property
    def lock(self) -> OperationLock:
        """Return the held lock, for a domain's own transition.

        Raises:
            TransactionError: The lock was retained or released.
        """
        if self._lock is None:
            msg = f"the transaction {self.identifier} no longer holds the operation lock"
            raise TransactionError(msg)
        return self._lock

    def _write(self, record: TransactionRecord) -> None:
        """Replace the record on disk, then take it as the current one."""
        self._ports.replace(self._target, record.encode())
        self._record = record

    def save(self, record: TransactionRecord) -> None:
        """Make a later version of the record durable; an equal one writes nothing.

        Raises:
            RecordChangeError: It rewrites something already settled.
            TransactionError: The lock is no longer held.
            ManagedWriteError: The disk still holds the previous record.
        """
        _ = self.lock
        check_successor(self._record, record)
        if record != self._record:
            self._write(record)

    def _changed(self, **changes: object) -> TransactionRecord:
        """Return the current record with these fields changed, refusing a contradiction as a change."""
        try:
            # The record checks its own fields; the callers below give them their types.
            return replace(self._record, **changes)  # pyright: ignore[reportArgumentType] - one helper for every field
        except ValueError as exc:
            msg = f"the transaction {self.identifier} cannot change that way: {exc}"
            raise RecordChangeError(msg) from exc

    def _now(self) -> str:
        """Return the local time with its offset, to the second."""
        return self._ports.clock().isoformat(timespec="seconds")

    def advance(self, state: State) -> None:
        """Enter a state durably, before the step it announces.

        Raises:
            RecordChangeError: This state does not follow the current one, or needs a green gate result.
        """
        self.save(self._changed(history=(*self._record.history, Step.to(state, self._now()))))

    def record_gate(self, raw: int) -> None:
        """Record the first gate result; the same one again changes nothing.

        Raises:
            RecordChangeError: Another result is already recorded, or the transaction does not await its gate.
        """
        known = self._record.gate
        if known is None and self._record.state is State.AWAITING_GATE:
            self.save(self._changed(gate=GateResult(raw, self._now())))
        elif known is None:
            msg = f"the transaction {self.identifier} is {self._record.state} and awaits no gate result"
            raise RecordChangeError(msg)
        elif known.raw != raw:
            msg = f"the gate result of {self.identifier} is already recorded as {known.raw}; it never changes"
            raise RecordChangeError(msg)

    def plan(self, intent: Intent) -> None:
        """Record a write as unattempted, once; only a finalization or a restoration step may be planned again.

        Raises:
            RecordChangeError: The write was already attempted, or another one is planned for this element.
        """
        known = self._record.intent(intent.kind, intent.element)
        fresh = replace(intent, state=IntentState.UNATTEMPTED)
        if known == fresh:
            return
        if known is not None and not intent.kind.repeatable:
            msg = f"the {intent.kind} of {intent.element} is already recorded as {known.state}"
            raise RecordChangeError(msg)
        self.save(self._changed(intents=(*self._record.intents, fresh)))

    def _mark(self, intent: Intent, state: IntentState) -> None:
        """Record how far the last write planned for an element went."""
        intents = list(self._record.intents)
        position = max(index for index, known in enumerate(intents) if known.same_write(intent))
        intents[position] = replace(intents[position], state=state)
        self.save(self._changed(intents=tuple(intents)))

    def perform[T](self, intent: Intent, action: Callable[[], T], *, refusals: tuple[type[Exception], ...] = REFUSALS) -> T:
        """Issue one visible write between its durable marks, and return its result.

        Args:
            intent: The write; it is planned here unless `plan` already did.
            action: Issues the write.
            refusals: The errors that prove nothing was written.

        Raises:
            RecordChangeError: The write was already attempted; nothing was issued.
            Exception: The error of `action`, after a refusal was recorded as proved failed.
        """
        self.plan(intent)
        self._mark(intent, IntentState.POSSIBLY_APPLIED)
        try:
            result = action()
        except refusals:
            self._settle(intent, IntentState.PROVED_FAILED)
            raise
        self._settle(intent, IntentState.APPLIED)
        return result

    def _settle(self, intent: Intent, state: IntentState) -> None:
        """Record the result of a write, and remember it until the disk holds it."""
        self._unrecorded = intent, state
        self._mark(intent, state)
        self._unrecorded = None

    def confirm(self) -> None:
        """Record again the last result this process received and could not record; without one, nothing happens.

        Another process never knows that result, so for it the write stays possibly applied.
        """
        if self._unrecorded is not None:
            self._settle(*self._unrecorded)

    def retain(self) -> None:
        """Save a fresh capability in the record, then leave the lock to this transaction while no process runs.

        Raises:
            TransactionError: The transaction is finished, so its lock is released, not kept.
        """
        if not self._record.state.pending:
            msg = f"the transaction {self.identifier} is {self._record.state}: its lock is released, not kept"
            raise TransactionError(msg)
        secret = self._ports.capability()
        self.save(self._changed(capability=secret))
        self.lock.retain(self.identifier, secret=secret)
        self._lock = None

    def close(self) -> None:
        """End this process's part: release the lock of a finished transaction, retain that of a pending one."""
        if self._record.state.pending:
            self.retain()
        else:
            self.lock.release()
            self._lock = None

    def leave(self) -> tuple[str, ...]:
        """Close the part of a process about to end, and return a warning when the lock could not be passed on."""
        try:
            self.close()
        except (ValueError, OSError) as exc:
            return (f"warning: the operation lock could not be passed on and stays until this process ends: {exc}",)
        return ()

    def taken_back(self) -> Transaction:
        """Resume this transaction after its lock was retained, as any other process would.

        Raises:
            RecordError: The record cannot be read.
            OperationLockError: The lock is not the one this transaction left.
        """
        return Transaction.resume(self._prepared, self.identifier, ports=self._ports)


# eof
