"""What one listing of an artifact home finds pending, finished, empty or unexplained.

Step 6 of v0.14.0 build-release-lifecycle (design decisions Q09, Q27 and Q28,
"Pending, finished and what blocks"). Homes come from `lifecycle_support`; the
scan reads them and changes nothing.
"""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.acceptance_support import snapshot
from tests.unit.tools.release_workflow.lifecycle_support import (
    BUILD,
    ID,
    OTHER_ID,
    OWNER,
    Home,
    finding_names,
    first_record,
    lifecycle_home,
    record_at,
)
from tools.release_workflow.lifecycle.handoff import handoff_name
from tools.release_workflow.lifecycle.pending import BuildHandoff, RootState, scan
from tools.release_workflow.lifecycle.record import GateResult, State
from tools.release_workflow.lifecycle.transaction import RECORD_NAME, directory_name
from tools.release_workflow.managed_evidence import CHANGELOG_DOMAIN, STANDALONE
from tools.release_workflow.operation_lock import LockState
from tools.release_workflow.windows_process import ProcessState

if TYPE_CHECKING:
    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tools.release_workflow.lifecycle.record import TransactionRecord

_DIRECTORY = directory_name(ID)
_HANDOFF = handoff_name(ID)
_LOCK = "a.release-operation.lock"


@pytest.fixture
def home(tmp_path: Path, lock_facts: LockFacts) -> Home:
    """Prepare one project with an empty artifact home."""
    return lifecycle_home(tmp_path, lock_facts)


def _scan(home: Home) -> RootState:
    """Scan the home, showing that nothing in it changed."""
    before = snapshot(home.path)
    state = scan(home.project.declaration, probe=home.facts.probe)
    assert snapshot(home.path) == before
    return state


@pytest.mark.parametrize("state", list(State))
def test_a_readable_record_says_whether_its_transaction_is_pending(home: Home, state: State) -> None:
    """Its evidence of both domains and its handoff are joined to it, whatever it says."""
    directory = home.record(state)
    evidence = (home.evidence(domain=CHANGELOG_DOMAIN), home.evidence())
    handoff = home.handoff()
    found = _scan(home)
    known, = found.pending or found.finished
    assert (known.identifier, known.directory, known.handoff) == (ID, directory, handoff)
    assert tuple(entry.path for entry in known.evidence) == evidence
    assert (bool(found.pending), bool(found.finished), found.blocked) == (state.pending, not state.pending, state.pending)
    assert found.finished_owners == (frozenset() if state.pending else frozenset({ID}))
    assert (found.residue, found.orphans) == ((), ())


def test_a_home_that_does_not_exist_holds_nothing(home: Home) -> None:
    """And the scan does not create it."""
    (home.path / ".gitignore").unlink()
    home.path.rmdir()
    assert scan(home.project.declaration) == RootState()
    assert not home.path.exists()


def test_other_files_of_the_home_say_nothing(home: Home) -> None:
    """Standalone evidence, an ordinary build's handoff that was renamed, and another tool's files."""
    home.evidence(STANDALONE)
    home.handoff(BUILD, name="copy", ordinary=True)
    (home.path / "a.md").write_bytes(b"notes")
    assert _scan(home) == RootState()


def test_the_handoff_of_an_ordinary_build_is_returned_apart(home: Home) -> None:
    """With the build its first line names; it blocks nothing."""
    path = home.handoff(BUILD, ordinary=True)
    found = _scan(home)
    assert (found, found.blocked) == (RootState(builds=(BuildHandoff(path, OWNER),)), False)


def test_an_archived_set_is_out_of_sight(home: Home) -> None:
    """Only the top level is listed: a set a person moved away blocks nothing."""
    archive = home.path / "a.release-archive" / f"20261218T080000-{ID}"
    archive.mkdir(parents=True)
    for path in (home.record(State.AWAITING_GATE), home.evidence(), home.handoff()):
        path.rename(archive / path.name)
    assert _scan(home) == RootState()


@pytest.mark.parametrize(("content", "reason"), [
    (b"{}", "unverifiable transaction record"),
    (b'{"schema": 9, "tooling": "v0.20.0-0-gdef5678"}', "has schema 9, written by v0.20.0-0-gdef5678"),
])
def test_an_unverifiable_record_leaves_its_whole_set_pending(home: Home, content: bytes, reason: str) -> None:
    """Each file is named once: the record, the tag message, both evidence directories and the handoff."""
    home.directory(files={RECORD_NAME: content, "tag-message.txt": b"Release"})
    home.evidence()
    home.evidence(domain=CHANGELOG_DOMAIN)
    home.handoff()
    found = _scan(home)
    assert finding_names(found) == {ID: [
        RECORD_NAME, "tag-message.txt", "a.changelog-transition.20261216T101503+0100-1", "a.version-transition.20261216T101503+0100-1", _HANDOFF]}
    assert reason in found.describe()[0]
    assert found.blocked
    assert all(ID in line and "counts as pending" in line for line in found.describe())


@pytest.mark.parametrize(("identifier", "folder"), [(OTHER_ID, "."), (ID, "moved")])
def test_a_record_of_something_else_proves_nothing(home: Home, identifier: str, folder: str) -> None:
    """A record copied from another transaction or another project."""
    home.directory(files={RECORD_NAME: first_record(home.project.root / folder, identifier=identifier).encode()})
    assert finding_names(_scan(home)) == {ID: [RECORD_NAME]}


def test_files_without_a_record_are_pending(home: Home) -> None:
    """The tag message alone, as a record removed by hand leaves it."""
    home.directory(files={"tag-message.txt": b"Release"})
    found = _scan(home)
    assert finding_names(found) == {ID: ["tag-message.txt"]}
    assert "the record beside it cannot be used" in found.describe()[0]


def test_evidence_without_a_record_is_pending(home: Home) -> None:
    """Its manifest names the owner; the finished transaction beside it keeps its own."""
    home.record(State.VALIDATED, OTHER_ID)
    home.evidence(OTHER_ID)
    orphan = home.evidence(suffix="2")
    found = _scan(home)
    assert finding_names(found) == {ID: [orphan.name]}
    assert found.finished_owners == {OTHER_ID}


def test_a_lone_transaction_handoff_is_pending(home: Home) -> None:
    """The record and its directory were lost: it is no ordinary build's."""
    home.handoff()
    assert finding_names(_scan(home)) == {ID: [_HANDOFF]}


def test_a_handoff_that_cannot_be_decoded_is_pending(home: Home) -> None:
    """Even beside a finished record of its id, since it may be another transaction's."""
    home.record(State.VALIDATED)
    (home.path / _HANDOFF).write_bytes(b"@set release_transaction=\r\n")
    found = _scan(home)
    assert finding_names(found) == {ID: [_HANDOFF]}
    assert (found.finished_owners, "its assignments cannot be read" in found.describe()[0]) == ({ID}, True)


def test_a_handoff_renamed_to_another_transaction_is_pending(home: Home) -> None:
    """Its name and its assignments must agree."""
    home.record(State.VALIDATED, OTHER_ID)
    home.handoff(ID, name=OTHER_ID)
    found = _scan(home)
    assert finding_names(found) == {OTHER_ID: [handoff_name(OTHER_ID)]}
    assert f"it assigns another transaction, {ID}" in found.describe()[0]


def test_evidence_of_an_unknown_owner_is_pending(home: Home) -> None:
    """A manifest that cannot be read names nobody, and comes last."""
    unknown = home.evidence()
    (unknown / "manifest.json").write_bytes(b"{}")
    home.handoff()
    found = _scan(home)
    assert finding_names(found) == {ID: [_HANDOFF], None: [unknown.name]}
    assert "may belong to an unknown transaction" in found.describe()[-1]


@pytest.mark.parametrize("known", [True, False])
def test_a_kept_lock_needs_a_readable_record(home: Home, *, known: bool) -> None:
    """With one, the transaction itself is pending; without, the lock record is."""
    if known:
        home.record(State.AWAITING_GATE)
    home.retained()
    found = _scan(home)
    assert finding_names(found) == ({} if known else {ID: [_LOCK]})
    assert (len(found.pending), found.blocked) == (int(known), True)


def test_a_lock_that_cannot_be_read_may_be_a_kept_one(home: Home) -> None:
    """It is named, and an empty transaction directory beside it proves nothing."""
    (home.path / _LOCK).write_bytes(b"{}")
    home.directory()
    assert home.view().state is LockState.UNREADABLE
    assert finding_names(_scan(home)) == {ID: [_DIRECTORY], None: [_LOCK]}


def test_an_empty_directory_alone_is_residue(home: Home) -> None:
    """A stop around the first or the last write of a record leaves it; a lock held by a process changes nothing."""
    directory = home.directory()
    home.lock().acquire()
    found = _scan(home)
    assert (found.residue, found.blocked, found.describe()) == ((directory,), False, ())


@pytest.mark.parametrize("beside", ["evidence", "handoff", "retained"])
def test_an_empty_directory_beside_something_of_its_id_is_pending(home: Home, beside: str) -> None:
    """Evidence, a transaction handoff or a kept lock of its id."""
    home.directory()
    {"evidence": home.evidence, "handoff": home.handoff, "retained": home.retained}[beside]()
    found = _scan(home)
    names, = finding_names(found).values()
    assert (names[-1], len(names), found.residue) == (_DIRECTORY, 2, ())


def test_an_empty_directory_beside_another_transaction_is_residue(home: Home) -> None:
    """The join is by id: another transaction's files say nothing about it."""
    home.evidence(OTHER_ID)
    directory = home.directory()
    found = _scan(home)
    assert (found.residue, list(finding_names(found))) == ((directory,), [OTHER_ID])


def test_a_directory_that_cannot_be_listed_is_pending(home: Home, monkeypatch: pytest.MonkeyPatch) -> None:
    """Never taken for an empty one; nor is a file of that name, which Windows refuses to list."""
    directory, file = home.directory(), home.path / directory_name(OTHER_ID)
    file.write_bytes(b"")
    listing = Path.iterdir

    def refused(path: Path) -> object:
        if path == directory:
            raise PermissionError(13, "Access is denied")
        if path == file:
            raise NotADirectoryError(20, "The directory name is invalid")
        return listing(path)

    monkeypatch.setattr(Path, "iterdir", refused)
    found = scan(home.project.declaration)
    assert finding_names(found) == {ID: [_DIRECTORY], OTHER_ID: [directory_name(OTHER_ID)]}
    assert "it cannot be listed: Access is denied" in found.describe()[0]


def _declared(home: Home, record: TransactionRecord) -> str:
    """Declare one record and return the line that names its transaction."""
    home.directory(files={RECORD_NAME: record.encode()})
    line, = _scan(home).describe()
    return line


@pytest.mark.parametrize(("state", "ways"), [
    (State.PREPARING, "; recover it with crel"), (State.RESTORATION_INCOMPLETE, "; recover it with crel"),
    (State.UNVALIDATED, f"; finish it with post --transaction {ID} 0, or recover it with crel"),
])
def test_a_pending_transaction_is_named_with_its_ways_on(home: Home, state: State, ways: str) -> None:
    """Its id, tag, state and record; a retry is offered only once a green result is recorded."""
    line = _declared(home, record_at(home.project.root, state))
    assert line.startswith(f"the release {ID} of v0.15.0 is pending ({state}), recorded in {home.path / _DIRECTORY / RECORD_NAME}")
    assert line.endswith(ways)


@pytest.mark.parametrize(("owned", "state", "words"), [
    (True, ProcessState.ALIVE, "its build still runs: once it has ended"), (True, ProcessState.UNKNOWN, "its build may still run"),
    (True, ProcessState.DEAD, "record.json; recover it"), (False, ProcessState.DEAD, "its build may still run"),
])
def test_a_build_that_may_run_its_gate_comes_first(home: Home, state: ProcessState, words: str, *, owned: bool) -> None:
    """Only a proved end of the recorded build allows a recovery; a record without one proves nothing."""
    home.facts.states[OWNER.pid] = state
    assert words in _declared(home, replace(record_at(home.project.root, State.AWAITING_GATE), owner=OWNER if owned else None))


def test_a_recorded_gate_result_needs_no_live_build(home: Home) -> None:
    """The result can no longer change, so nobody asks about the build."""
    record = replace(record_at(home.project.root, State.AWAITING_GATE), owner=OWNER, gate=GateResult(1, "2026-12-16T10:17:44+01:00"))
    assert "its build" not in _declared(home, record)


def test_the_home_is_listed_once(home: Home, monkeypatch: pytest.MonkeyPatch) -> None:
    """Whatever it holds; every join is by id."""
    for number in range(3):
        home.record(State.VALIDATED, f"20261216T10150{number}-8f3c2a91d04e7b65")
        home.evidence(f"20261216T10150{number}-8f3c2a91d04e7b65", suffix=str(number))
    listing, listed = Path.iterdir, list[Path]()

    def counted(path: Path) -> object:
        listed.append(path)
        return listing(path)

    monkeypatch.setattr(Path, "iterdir", counted)
    assert len(scan(home.project.declaration).finished) == len(listed) - 1
    assert listed.count(home.path) == 1


# eof
