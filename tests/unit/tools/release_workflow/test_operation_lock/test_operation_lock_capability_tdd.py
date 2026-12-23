"""Prove the supplied capability, the read-only inspection and the confirmed removal of a lock.

Step 2 of v0.14.0 build-release-lifecycle (design decisions Q08 and Q22). A
caller saves a capability first, then retains the lock with it; a person can
remove one exact retained record nobody will take back, checked again under
the transition mutex. Process facts are declared and the mutex is recorded.
"""

from __future__ import annotations

from contextlib import contextmanager
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.managed_transition_support import managed_project
from tools.release_workflow import operation_lock
from tools.release_workflow.lock_records import new_capability
from tools.release_workflow.operation_lock import (
    LockState,
    OperationLock,
    OperationLockError,
    RetainedOwnership,
    inspect_lock,
    remove_abandoned,
)
from tools.release_workflow.windows_process import ProcessIdentity, ProcessState

if TYPE_CHECKING:
    from collections.abc import Generator
    from pathlib import Path

    from tools.release_workflow.artifacts import PreparedArtifacts

_OWNER = ProcessIdentity(42, 123)
_HANDOFF = "20261216T101502-8f3c2a91d04e7b65"
_SAVED = "0123456789abcdef" * 4
_RECORD = "a.release-operation.lock"


@pytest.fixture
def mutex(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Declare the process and log when the transition mutex is taken and released."""
    events: list[str] = []

    @contextmanager
    def recorded(_name: str) -> Generator[None]:
        events.append("taken")
        yield
        events.append("released")

    monkeypatch.setattr(operation_lock, "current_identity", lambda: _OWNER)
    monkeypatch.setattr(operation_lock, "transition_mutex", recorded)
    return events


@pytest.fixture
def prepared(tmp_path: Path, mutex: list[str]) -> PreparedArtifacts:
    """Give a project with an empty prepared home."""
    del mutex
    return managed_project(tmp_path, {}).prepared


def _lock(prepared: PreparedArtifacts) -> OperationLock:
    """Take the lock; any other owner counts as dead."""
    return OperationLock(prepared, probe=lambda _owner: ProcessState.DEAD).acquire()


def test_a_supplied_capability_takes_the_lock_back(prepared: PreparedArtifacts) -> None:
    """What the caller saved, with the operation the record names, is the whole proof."""
    proof = _lock(prepared).retain(_HANDOFF, secret=_SAVED)
    operation = inspect_lock(prepared).operation
    assert proof == RetainedOwnership(operation, _HANDOFF, _SAVED)
    successor = OperationLock(prepared)
    successor.transfer(RetainedOwnership(operation, _HANDOFF, _SAVED))
    successor.release()
    assert inspect_lock(prepared).state is LockState.ABSENT


def test_without_one_each_retention_issues_its_own(prepared: PreparedArtifacts) -> None:
    """Two retentions never share a capability, and only the issued one transfers."""
    first = _lock(prepared).retain(_HANDOFF)
    successor = OperationLock(prepared)
    with pytest.raises(OperationLockError, match="does not match"):
        successor.transfer(RetainedOwnership(first.operation, _HANDOFF, _SAVED))
    successor.transfer(first)
    assert successor.retain(_HANDOFF).secret != first.secret


@pytest.mark.parametrize("secret", ["", "short", _SAVED.upper(), f"{_SAVED}0", f"{_SAVED}\n"])
def test_an_invalid_capability_is_refused_before_the_record_changes(prepared: PreparedArtifacts, mutex: list[str], secret: str) -> None:
    """The lock stays held by this process, and the refusal does not repeat the value."""
    lock = _lock(prepared)
    before = (prepared.home / _RECORD).read_bytes()
    mutex.clear()
    with pytest.raises(OperationLockError, match="Invalid transfer capability") as caught:
        lock.retain(_HANDOFF, secret=secret)
    assert not secret or secret not in str(caught.value)
    assert ((prepared.home / _RECORD).read_bytes(), mutex) == (before, [])
    lock.release()


def test_an_inspection_describes_each_state_without_changing_anything(prepared: PreparedArtifacts, mutex: list[str]) -> None:
    """Absent, held, retained and unreadable, without the mutex and without printing the capability."""
    assert inspect_lock(prepared).state is LockState.ABSENT
    lock = _lock(prepared)
    held = inspect_lock(prepared)
    assert (held.state, held.process, held.handoff) == (LockState.HELD, _OWNER, "")
    lock.retain(_HANDOFF, secret=_SAVED)
    before = (prepared.home / _RECORD).read_bytes()
    mutex.clear()
    retained = inspect_lock(prepared)
    assert (retained.state, retained.process, retained.operation, retained.handoff) == (LockState.RETAINED, _OWNER, held.operation, _HANDOFF)
    assert retained.path == prepared.home / _RECORD
    assert _SAVED not in repr(retained)
    assert ((prepared.home / _RECORD).read_bytes(), mutex) == (before, [])


@pytest.mark.parametrize("content", [b"{", b"[]", b'{"version": 2}'])
def test_an_undecodable_record_is_unreadable_never_absent(prepared: PreparedArtifacts, content: bytes) -> None:
    """The view keeps its bytes and claims no owner."""
    (prepared.home / _RECORD).write_bytes(content)
    view = inspect_lock(prepared)
    assert (view.state, view.content, view.process) == (LockState.UNREADABLE, content, None)


def test_a_record_that_cannot_be_opened_is_unreadable(prepared: PreparedArtifacts) -> None:
    """A folder in its place is not an absence."""
    (prepared.home / _RECORD).mkdir()
    view = inspect_lock(prepared)
    assert (view.state, view.content) == (LockState.UNREADABLE, None)


def test_a_confirmed_removal_deletes_the_record_shown(prepared: PreparedArtifacts, mutex: list[str]) -> None:
    """The caller's recheck runs inside the mutex, before the record goes."""
    _lock(prepared).retain(_HANDOFF)
    view = inspect_lock(prepared)
    mutex.clear()

    def still_abandoned() -> bool:
        assert (prepared.home / _RECORD).exists()
        mutex.append("checked")
        return True

    remove_abandoned(view, still_abandoned=still_abandoned)
    assert mutex == ["taken", "checked", "released"]
    assert inspect_lock(prepared).state is LockState.ABSENT


def _no_recheck() -> bool:
    """Fail when the caller's recheck runs although the record already changed."""
    pytest.fail("the recheck must not run")


@pytest.mark.parametrize("gone", [False, True])
def test_a_record_that_changed_since_it_was_shown_stays(prepared: PreparedArtifacts, *, gone: bool) -> None:
    """Another retention, or a release, is not what the person confirmed."""
    proof = _lock(prepared).retain(_HANDOFF)
    view = inspect_lock(prepared)
    successor = OperationLock(prepared)
    successor.transfer(proof)
    if gone:
        successor.release()
    else:
        successor.retain(_HANDOFF, secret=new_capability())
    after = inspect_lock(prepared)
    with pytest.raises(OperationLockError, match="changed since it was shown"):
        remove_abandoned(view, still_abandoned=_no_recheck)
    assert inspect_lock(prepared) == after


@pytest.mark.parametrize("shown_through_the_link", [False, True])
def test_a_record_replaced_by_a_link_leaves_its_target(prepared: PreparedArtifacts, *, shown_through_the_link: bool) -> None:
    """A link to an identical backup, made before or after the inspection, deletes neither."""
    _lock(prepared).retain(_HANDOFF)
    view = inspect_lock(prepared)
    record = prepared.home / _RECORD
    backup = prepared.home / "backup.lock"
    content = record.read_bytes()
    backup.write_bytes(content)
    record.unlink()
    record.symlink_to(backup)
    if shown_through_the_link:
        view = inspect_lock(prepared)
    with pytest.raises(OperationLockError, match="link to another file" if shown_through_the_link else "changed since it was shown"):
        remove_abandoned(view, still_abandoned=_no_recheck if not shown_through_the_link else lambda: True)
    assert (backup.read_bytes(), record.is_symlink()) == (content, True)


def test_a_lock_its_caller_can_use_again_stays(prepared: PreparedArtifacts) -> None:
    """The handoff's record came back meanwhile: the lock is kept for it."""
    _lock(prepared).retain(_HANDOFF)
    view = inspect_lock(prepared)
    with pytest.raises(OperationLockError, match="no longer abandoned"):
        remove_abandoned(view, still_abandoned=lambda: False)
    assert inspect_lock(prepared) == view


@pytest.mark.parametrize("state", [LockState.ABSENT, LockState.HELD, LockState.UNREADABLE])
def test_only_a_retained_lock_can_be_removed(prepared: PreparedArtifacts, state: LockState) -> None:
    """A process's lock has its own recovery, and an unreadable record proves nothing."""
    if state is LockState.HELD:
        _lock(prepared)
    elif state is LockState.UNREADABLE:
        (prepared.home / _RECORD).write_bytes(b"{")
    view = inspect_lock(prepared)
    with pytest.raises(OperationLockError, match=f"only a retained lock can be removed as abandoned; this one is {state.value}"):
        remove_abandoned(view, still_abandoned=_no_recheck)
    assert inspect_lock(prepared) == view


# eof
