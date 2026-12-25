"""A transaction's durable changes, its intents and the lock that passes between processes.

Step 6 of v0.14.0 build-release-lifecycle (design decisions Q01, Q08 and Q16).
`Writes` stops the run just before or just after one write of the record, so
each case reads from the disk what a killed process left there.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import UTC, datetime, timedelta, timezone
from typing import TYPE_CHECKING, NoReturn

import pytest

from tests.unit.tools.release_workflow.lifecycle_support import (
    ID,
    OTHER_ID,
    Home,
    Stopped,
    Writes,
    first_record,
    lifecycle_home,
    record_at,
)
from tools.release_workflow.git_index import IndexConflictError
from tools.release_workflow.invocation import TRANSACTION_ID
from tools.release_workflow.lifecycle.record import (
    Intent,
    IntentKind,
    IntentState,
    Kind,
    RecordChangeError,
    State,
)
from tools.release_workflow.lifecycle.record_codec import RecordError
from tools.release_workflow.lifecycle.transaction import (
    RECORD_NAME,
    Transaction,
    TransactionError,
    directory_name,
    new_id,
    read_record,
)
from tools.release_workflow.managed_files import ManagedWriteError
from tools.release_workflow.operation_lock import LockState, OperationLockError

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tools.release_workflow.lifecycle.record import TransactionRecord
    from tools.release_workflow.managed_files import ManagedTarget

_INVALID = 2
_BRANCH = Intent(IntentKind.BRANCH, "refs/heads/main", "a" * 40, "d" * 40)
_FINALIZATION = Intent(IntentKind.FINALIZATION, "refs/tags/v0.15.0", "a" * 40, "d" * 40)
_RETAINED = (LockState.RETAINED, ID)


@pytest.fixture
def home(tmp_path: Path, lock_facts: LockFacts) -> Home:
    """Prepare one project with an artifact home and no transaction."""
    return lifecycle_home(tmp_path, lock_facts)


def _disk(home: Home) -> TransactionRecord:
    """Read the record the disk holds."""
    return read_record(home.project.prepared, ID)


def _advance(transaction: Transaction, *states: State) -> None:
    """Enter states one after the other."""
    for state in states:
        transaction.advance(state)


def test_an_id_holds_the_local_start_and_random_digits() -> None:
    """The form the option and every reader accept; two ids of one second differ."""
    zone = timezone(timedelta(hours=1))
    assert new_id(lambda: datetime(2026, 12, 16, 10, 15, 2, tzinfo=zone), lambda size: "8f" * size) == "20261216T101502-8f8f8f8f8f8f8f8f"
    first, second = new_id(), new_id()
    assert TRANSACTION_ID.fullmatch(first)
    assert first != second


def test_begin_writes_the_first_record(home: Home) -> None:
    """Under the held lock, in a directory of its own."""
    transaction = home.begin()
    assert _disk(home) == transaction.record == first_record(home.project.root)
    assert (transaction.identifier, home.view().state) == (ID, LockState.HELD)


def test_begin_needs_the_lock(home: Home) -> None:
    """Without it, nothing is created."""
    with pytest.raises(OperationLockError):
        Transaction.begin(home.lock(), home.project.declaration, first_record(home.project.root), ports=home.ports())
    assert not (home.path / directory_name(ID)).exists()


def test_begin_takes_only_a_first_record_of_this_project(home: Home, tmp_path: Path) -> None:
    """Another project's record, or one that already went on, starts nothing."""
    lock = home.lock().acquire()
    for record in (first_record(tmp_path / "other"), record_at(home.project.root, State.RESTORING),
                   replace(first_record(home.project.root), intents=(_BRANCH,))):
        with pytest.raises(TransactionError, match="is not the first one"):
            Transaction.begin(lock, home.project.declaration, record, ports=home.ports())
    assert not (home.path / directory_name(ID)).exists()


def test_begin_never_enters_an_existing_directory(home: Home) -> None:
    """Even an empty one, which may be another run's."""
    home.directory()
    with pytest.raises(TransactionError, match="cannot create") as caught:
        home.begin()
    assert caught.value.exit_code == 1


def test_a_stop_before_the_first_record_leaves_an_empty_directory(home: Home) -> None:
    """Which proves nothing, and blocks nothing."""
    with pytest.raises(Stopped):
        home.begin(Writes(before=1))
    assert list((home.path / directory_name(ID)).iterdir()) == []


@pytest.mark.parametrize("states", [
    (State.AWAITING_GATE, State.FINALIZING, State.VALIDATED),
    (State.AWAITING_GATE, State.UNVALIDATED, State.UNRESOLVED),
    (State.RESTORING, State.RESTORATION_INCOMPLETE, State.RESTORING, State.RESTORED),
    (State.COMMITTED,),
])
def test_a_stop_after_any_change_of_state_keeps_that_state(home: Home, states: tuple[State, ...]) -> None:
    """Each state of the design is on disk before the step it announces, with its time."""
    kind = Kind.SNAPSHOT if State.COMMITTED in states else Kind.RELEASE
    transaction = home.begin(kind=kind)
    for state in states:
        if state in (State.FINALIZING, State.UNVALIDATED) and transaction.record.gate is None:
            transaction.record_gate(0)
        vars(transaction)["_ports"] = home.ports(Writes(after=1))
        with pytest.raises(Stopped):
            transaction.advance(state)
        assert _disk(home).state is state
        home.crash()
        transaction = home.resume()
    times = [step.at for step in _disk(home).history]
    assert times == sorted(times)
    assert all(moment.endswith("+01:00") for moment in times)


def test_a_failed_write_leaves_the_previous_record(home: Home) -> None:
    """The process knows no more than the disk: the state is not entered in memory either."""
    transaction = home.begin()
    before = transaction.record

    def refused(_target: ManagedTarget, _content: bytes) -> NoReturn:
        message = "disk full"
        raise ManagedWriteError(message)

    vars(transaction)["_ports"] = replace(home.ports(), replace=refused)
    with pytest.raises(ManagedWriteError, match="disk full"):
        transaction.advance(State.AWAITING_GATE)
    assert transaction.record == before == _disk(home)


def test_a_refused_change_writes_nothing(home: Home) -> None:
    """A state that does not follow, or that needs a green gate result."""
    writes = Writes()
    transaction = home.begin(writes)
    for state in (State.VALIDATED, State.RESTORED):
        with pytest.raises(RecordChangeError, match="cannot change that way") as caught:
            transaction.advance(state)
        assert caught.value.exit_code == _INVALID
    transaction.advance(State.AWAITING_GATE)
    with pytest.raises(RecordChangeError, match="green gate result"):
        transaction.advance(State.FINALIZING)
    assert [record.state for record in writes.records] == [State.PREPARING, State.AWAITING_GATE]


def test_the_first_gate_result_never_changes(home: Home) -> None:
    """The same result again writes nothing; another one is refused, then and after the release is finished."""
    writes = Writes()
    transaction = home.begin(writes)
    with pytest.raises(RecordChangeError, match="awaits no gate result"):
        transaction.record_gate(0)
    transaction.advance(State.AWAITING_GATE)
    transaction.record_gate(7)
    written = len(writes.records)
    transaction.record_gate(7)
    with pytest.raises(RecordChangeError, match="already recorded as 7"):
        transaction.record_gate(0)
    _advance(transaction, State.RESTORING, State.RESTORED)
    with pytest.raises(RecordChangeError, match="already recorded as 7"):
        transaction.record_gate(0)
    assert len(writes.records) == written + 2
    gate = _disk(home).gate
    assert gate is not None
    assert gate.raw == 7  # noqa: PLR2004 - the raw status recorded above


def test_save_refuses_what_is_settled(home: Home) -> None:
    """A caller's own version of the record goes through the same check; an equal one writes nothing."""
    writes = Writes()
    transaction = home.begin(writes)
    transaction.save(transaction.record)
    with pytest.raises(RecordChangeError, match="already settled: project"):
        transaction.save(replace(transaction.record, project="elsewhere"))
    assert len(writes.records) == 1


def test_an_intent_is_durable_before_each_next_action(home: Home) -> None:
    """Planned, then possibly applied, then the write, then applied."""
    writes = Writes()
    transaction = home.begin(writes)
    seen: list[IntentState] = []

    def write() -> str:
        intent = _disk(home).intent(IntentKind.BRANCH, "refs/heads/main")
        assert intent is not None
        seen.append(intent.state)
        return "moved"

    assert transaction.perform(_BRANCH, write) == "moved"
    assert seen == [IntentState.POSSIBLY_APPLIED]
    assert [record.intents[0].state for record in writes.records[1:]] == [
        IntentState.UNATTEMPTED, IntentState.POSSIBLY_APPLIED, IntentState.APPLIED]


@pytest.mark.parametrize(("writes", "issued", "state"), [
    (Writes(after=2), False, IntentState.UNATTEMPTED),
    (Writes(before=3), False, IntentState.UNATTEMPTED),
    (Writes(after=3), False, IntentState.POSSIBLY_APPLIED),
    (Writes(before=4), True, IntentState.POSSIBLY_APPLIED),
    (Writes(after=4), True, IntentState.APPLIED),
])
def test_a_stop_around_a_write_never_reads_unattempted_after_it(home: Home, writes: Writes, state: IntentState, *, issued: bool) -> None:
    """The write is issued only once the disk says it may have been."""
    done: list[str] = []
    transaction = home.begin(writes)
    with pytest.raises(Stopped):
        transaction.perform(_BRANCH, lambda: done.append("moved"))
    assert (_disk(home).intents[0].state, bool(done)) == (state, issued)


def _refused(home: Home) -> None:
    """Fail as Git's index does when an owned entry changed."""
    del home
    raise IndexConflictError(())


def _failed(home: Home) -> None:
    """Fail in a way that proves nothing."""
    del home
    message = "the connection was lost"
    raise OSError(message)


@pytest.mark.parametrize(("action", "error", "state"), [
    (_refused, IndexConflictError, IntentState.PROVED_FAILED), (_failed, OSError, IntentState.POSSIBLY_APPLIED),
])
def test_only_a_refusal_proves_a_failure(home: Home, action: Callable[[Home], None], error: type[Exception], state: IntentState) -> None:
    """Any other error leaves the write possibly applied, for the restoration to judge."""
    transaction = home.begin()
    with pytest.raises(error):
        transaction.perform(_BRANCH, lambda: action(home))
    assert _disk(home).intents[0].state is state


@pytest.mark.parametrize(("writes", "state"), [
    (Writes(before=4), IntentState.POSSIBLY_APPLIED), (Writes(after=4), IntentState.PROVED_FAILED),
])
def test_a_stop_around_a_recorded_refusal(home: Home, writes: Writes, state: IntentState) -> None:
    """A failure is proved only once its record is durable."""
    transaction = home.begin(writes)
    with pytest.raises(Stopped):
        transaction.perform(_BRANCH, lambda: _refused(home))
    assert _disk(home).intents[0].state is state


def test_a_caller_names_its_own_refusals(home: Home) -> None:
    """A file step knows which errors of the managed writes prove nothing changed."""
    transaction = home.begin()
    with pytest.raises(OSError, match="lost"):
        transaction.perform(_BRANCH, lambda: _failed(home), refusals=(OSError,))
    assert _disk(home).intents[0].state is IntentState.PROVED_FAILED


def test_a_write_is_attempted_once(home: Home) -> None:
    """A second attempt, and another write for the same element, issue nothing."""
    transaction = home.begin()
    transaction.plan(_BRANCH)
    transaction.plan(_BRANCH)
    assert len(transaction.record.intents) == 1
    with pytest.raises(RecordChangeError, match="already recorded as unattempted"):
        transaction.plan(replace(_BRANCH, intended="e" * 40))
    transaction.perform(_BRANCH, lambda: None)
    done: list[str] = []
    with pytest.raises(RecordChangeError, match="already recorded as applied"):
        transaction.perform(_BRANCH, lambda: done.append("again"))
    assert done == []


def test_a_retried_finalization_is_a_new_intent(home: Home) -> None:
    """The first attempt keeps its own state in the record."""
    transaction = home.begin()
    with pytest.raises(IndexConflictError):
        transaction.perform(_FINALIZATION, lambda: _refused(home))
    transaction.perform(_FINALIZATION, lambda: None)
    assert [intent.state for intent in _disk(home).intents] == [IntentState.PROVED_FAILED, IntentState.APPLIED]


def test_the_capability_is_saved_before_the_lock_is_kept(home: Home) -> None:
    """The record and the lock then name the same private value, and this process holds nothing any more."""
    transaction = home.begin()
    _advance(transaction, State.AWAITING_GATE)
    transaction.retain()
    capability = _disk(home).capability
    assert capability is not None
    assert (home.view().state, home.view().handoff) == _RETAINED
    assert capability.encode() in (home.view().content or b"")
    with pytest.raises(TransactionError, match="no longer holds the operation lock"):
        transaction.advance(State.RESTORING)


@pytest.mark.parametrize(("writes", "saved"), [(Writes(before=3), False), (Writes(after=3), True)])
def test_a_stop_around_the_saved_capability_is_recovered(home: Home, writes: Writes, *, saved: bool) -> None:
    """The lock still names the dead process, which the next one replaces."""
    transaction = home.begin(writes)
    _advance(transaction, State.AWAITING_GATE)
    with pytest.raises(Stopped):
        transaction.retain()
    assert (_disk(home).capability is not None, home.view().state) == (saved, LockState.HELD)
    home.crash()
    assert home.resume().record.state is State.AWAITING_GATE


def test_a_kept_lock_is_transferred_and_the_record_read_again(home: Home) -> None:
    """The first process may still live: the capability is what gives the lock back."""
    first = home.begin()
    _advance(first, State.AWAITING_GATE)
    first.retain()
    home.facts.pid += 1
    second = home.resume()
    second.record_gate(0)
    assert (home.view().state, second.record) == (LockState.HELD, _disk(home))


def test_a_stop_after_a_transfer_is_recovered(home: Home) -> None:
    """The lock names the dead second process, and the record keeps what it wrote."""
    first = home.begin()
    _advance(first, State.AWAITING_GATE)
    first.retain()
    home.crash()
    home.resume().record_gate(0)
    home.crash()
    third = home.resume()
    assert third.record.gate is not None
    third.advance(State.FINALIZING)


def test_a_live_process_keeps_its_transaction(home: Home) -> None:
    """Its lock is contention, and the record stays as it is."""
    home.begin()
    home.facts.pid += 1
    with pytest.raises(OperationLockError, match="live or unverifiable owner"):
        home.resume()


def test_a_lock_kept_for_another_transaction_is_not_taken(home: Home) -> None:
    """The record of this one holds no capability for it."""
    home.record(State.AWAITING_GATE)
    home.retained(OTHER_ID)
    with pytest.raises(OperationLockError, match="retained owner"):
        home.resume()
    assert home.view().handoff == OTHER_ID


def test_a_transaction_without_a_lock_is_resumed(home: Home) -> None:
    """A standalone writer took and released the lock of the dead process meanwhile."""
    home.record(State.PREPARING)
    home.resume().advance(State.RESTORING)
    assert _disk(home).state is State.RESTORING


@pytest.mark.parametrize("kept", [True, False])
def test_a_record_lost_before_the_second_reading_gives_the_lock_back(home: Home, monkeypatch: pytest.MonkeyPatch, *, kept: bool) -> None:
    """A kept lock stays kept with the same capability, any other one is released; nothing else changes."""
    first = home.begin()
    _advance(first, State.AWAITING_GATE)
    if kept:
        first.retain()
    home.crash()
    path = home.path / directory_name(ID) / RECORD_NAME
    content, name = path.read_bytes(), "transfer" if kept else "acquire"
    lock_type = type(home.lock())
    taken: Callable[..., object] = getattr(lock_type, name)

    def taken_then_lost(*arguments: object) -> object:
        result = taken(*arguments)
        path.write_bytes(b"{}")
        return result

    monkeypatch.setattr(lock_type, name, taken_then_lost)
    with pytest.raises(RecordError):
        home.resume()
    path.write_bytes(content)
    assert home.view().state is (LockState.RETAINED if kept else LockState.ABSENT)


@pytest.mark.parametrize(("content", "message"), [
    (None, "cannot be read"), (b"{}", "unverifiable"),
])
def test_an_unreadable_record_leaves_the_lock_alone(home: Home, content: bytes | None, message: str) -> None:
    """Nothing is taken for a transaction nothing describes."""
    home.directory(files={} if content is None else {RECORD_NAME: content})
    home.retained()
    with pytest.raises(RecordError, match=message):
        home.resume()
    assert (home.view().state, home.view().handoff) == _RETAINED


def test_a_record_belongs_to_its_directory_and_its_project(home: Home, tmp_path: Path) -> None:
    """One copied from another transaction or another project describes nothing here."""
    for record, message in ((first_record(home.project.root, identifier=OTHER_ID), "another transaction"),
                            (first_record(tmp_path / "moved"), "another project")):
        path = home.directory(files={RECORD_NAME: record.encode()}) / RECORD_NAME
        with pytest.raises(RecordError, match=message):
            _disk(home)
        path.unlink()
        path.parent.rmdir()


@pytest.mark.parametrize("state", [State.RESTORATION_INCOMPLETE, State.UNVALIDATED, State.UNRESOLVED])
def test_a_pending_end_keeps_the_lock_with_a_fresh_capability(home: Home, state: State) -> None:
    """The next process takes it back as after `pre`."""
    transaction = home.begin()
    if state is State.RESTORATION_INCOMPLETE:
        _advance(transaction, State.RESTORING, state)
    else:
        _advance(transaction, State.AWAITING_GATE)
        transaction.record_gate(0)
        _advance(transaction, state)
    transaction.close()
    first = _disk(home).capability
    assert (home.view().state, home.view().handoff) == _RETAINED
    home.crash()
    home.resume().close()
    assert _disk(home).capability not in (None, first)


def test_a_finished_end_releases_the_lock(home: Home) -> None:
    """It is never kept, and the closed transaction writes nothing more."""
    transaction = home.begin()
    _advance(transaction, State.RESTORING, State.RESTORED)
    with pytest.raises(TransactionError, match="released, not kept"):
        transaction.retain()
    transaction.close()
    assert home.view().state is LockState.ABSENT
    with pytest.raises(TransactionError, match="no longer holds"):
        transaction.close()


def test_the_production_clock_gives_an_offset() -> None:
    """An id is dated with the local time."""
    now = datetime.now(UTC).astimezone()
    assert abs(datetime.strptime(new_id()[:15], "%Y%m%dT%H%M%S").replace(tzinfo=now.tzinfo) - now) < timedelta(minutes=5)


# eof
