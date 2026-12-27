"""Which engine files can be deleted, in which order, and which are only named or ignored.

Step 13 of v0.14.0 build-release-lifecycle (design section "Inventory, listing
and the counting line"; decisions Q04, Q11 and Q28). Every case reads one
artifact home and changes nothing in it.
"""

from __future__ import annotations

import hashlib
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.acceptance_support import snapshot
from tests.unit.tools.release_workflow.cleanup_support import (
    TAG_FILE,
    EngineFiles,
    engine_files,
)
from tests.unit.tools.release_workflow.lifecycle_support import (
    BUILD,
    ID,
    OTHER_ID,
    OWNER,
)
from tools.release_workflow.lifecycle import inventory
from tools.release_workflow.lifecycle.handoff import Handoff, handoff_name
from tools.release_workflow.lifecycle.inventory import (
    EmptyDirectory,
    ListedFile,
    Listing,
    counting_line,
    listable,
    total,
)
from tools.release_workflow.lifecycle.record import State
from tools.release_workflow.lifecycle.transaction import RECORD_NAME, directory_name
from tools.release_workflow.managed_evidence import STANDALONE
from tools.release_workflow.windows_process import ProcessState

if TYPE_CHECKING:
    from pathlib import Path

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts

_CHANGELOG, _VERSION = "a.changelog-transition.20261216T101503+0100-1", "a.version-transition.20261216T101503+0100-1"
_DIRECTORY = directory_name(ID)
_ORDER = [handoff_name(ID), f"{_DIRECTORY}/{TAG_FILE}", f"{_CHANGELOG}/original.1", f"{_CHANGELOG}/manifest.json",
          f"{_VERSION}/original.1", f"{_VERSION}/manifest.json", f"{_DIRECTORY}/{RECORD_NAME}"]


@pytest.fixture
def files(tmp_path: Path, lock_facts: LockFacts) -> EngineFiles:
    """Prepare one project with an empty artifact home, whose builds have ended."""
    return engine_files(tmp_path, lock_facts)


def _listing(files: EngineFiles, consumed: str | None = None) -> Listing:
    """List the home, showing that nothing in it changed."""
    before = snapshot(files.path)
    listing = listable(files.state(), probe=files.home.facts.probe, consumed=consumed)
    assert snapshot(files.path) == before
    return listing


def _names(listing: Listing) -> list[str]:
    """Name what is listed, files then directories."""
    return [*(item.name for item in listing.files), *(item.name for item in listing.empties)]


@pytest.mark.parametrize("state", [state for state in State if not state.pending])
def test_a_finished_transaction_is_listed_in_the_order_of_its_deletion(files: EngineFiles, state: State) -> None:
    """The record comes last, and each manifest after its copies."""
    files.release(state=state)
    listing = _listing(files)
    assert ([listed.identifier for listed in listing.transactions], _names(listing), listing.kept) == ([ID], _ORDER, ())


def test_each_file_has_its_size_and_digest(files: EngineFiles) -> None:
    """The report names each path with its size, then the total."""
    files.release()
    listing = _listing(files)
    contents = {name: (files.path / name).read_bytes() for name in _ORDER}
    assert list(listing.files) == [ListedFile(name, len(content), hashlib.sha256(content).hexdigest()) for name, content in contents.items()]
    lines = listing.describe(files.path)
    assert lines[0] == f"{files.path / handoff_name(ID)}: {len(contents[handoff_name(ID)])} bytes"
    assert lines[-1] == f"7 engine files, {sum(map(len, contents.values()))} bytes in all"


@pytest.mark.parametrize("state", [state for state in State if state.pending])
def test_a_pending_transaction_is_named_and_never_listed(files: EngineFiles, state: State) -> None:
    """Whatever its state, none of its files can be deleted."""
    files.release(state=state)
    listing = _listing(files)
    assert (listing.empty, len(listing.kept)) == (True, 1)
    assert f"the release {ID} of v0.15.0 is pending ({state})" in listing.kept[0]


@pytest.mark.parametrize(("state", "why"), [(ProcessState.ALIVE, "still runs"), (ProcessState.UNKNOWN, "may still run")])
def test_a_build_that_has_not_ended_keeps_its_files(files: EngineFiles, state: ProcessState, why: str) -> None:
    """Its launcher may still have to read the handoff, as during a `build.bat snap`: neither the record nor the handoff is listed."""
    files.release(state=State.COMMITTED)
    files.home.handoff(BUILD, ordinary=True)
    files.build(state)
    listing = _listing(files)
    assert (listing.empty, len(listing.kept)) == (True, 2)
    assert all(line.endswith(f"its build, process {OWNER.pid}, {why}") for line in listing.kept)


def test_a_snapshot_between_its_commit_and_its_handoff_is_protected(files: EngineFiles) -> None:
    """The record alone names the live build, before the handoff exists."""
    files.release(state=State.COMMITTED)
    (files.path / handoff_name(ID)).unlink()
    files.build(ProcessState.ALIVE)
    assert _listing(files).empty


def test_a_transaction_without_a_build_needs_no_proof(files: EngineFiles) -> None:
    """A snapshot made by hand has no owner to wait for."""
    files.release(state=State.COMMITTED, owner=None)
    assert _names(_listing(files)) == _ORDER


def test_the_transaction_post_just_finished_is_listed_alone(files: EngineFiles) -> None:
    """Its build is alive but has read the handoff; no other file is offered."""
    files.release()
    files.release(OTHER_ID, suffix="2")
    files.home.handoff(BUILD, ordinary=True)
    files.build(ProcessState.ALIVE)
    listing = _listing(files, ID)
    assert (_names(listing), listing.kept) == (_ORDER, ())


def test_an_unfinished_transaction_is_no_exception(files: EngineFiles) -> None:
    """The exception is about the build, never about what is pending."""
    files.release(state=State.UNVALIDATED)
    listing = _listing(files, ID)
    assert listing.empty
    assert "is pending (unvalidated)" in listing.kept[0]


def test_an_ordinary_handoff_is_listed_once_its_build_ended(files: EngineFiles) -> None:
    """It belongs to no transaction."""
    path = files.home.handoff(BUILD, ordinary=True)
    listing = _listing(files)
    assert (listing.transactions, _names(listing)) == ((), [path.name])


def test_an_ordinary_handoff_without_a_build_is_only_named(files: EngineFiles) -> None:
    """`pre` run by hand names no owner, so nothing proves that its caller ended."""
    path = files.path / handoff_name(BUILD)
    path.write_bytes(Handoff(BUILD, "0.15.0", "Title").encode())
    listing = _listing(files)
    assert listing.empty
    assert listing.kept == (f"{path}: the handoff of an ordinary build is not listed: it names no build, so nothing proves that its build ended",)


def test_an_undecodable_handoff_is_pending(files: EngineFiles) -> None:
    """It may belong to a transaction, so it is named and never listed, and the finished transaction it names keeps its files."""
    files.release()
    (files.path / handoff_name(ID)).write_bytes(b"@set release_transaction=\r\n")
    listing = _listing(files)
    assert (listing.empty, files.state().blocked) == (True, True)
    assert "its assignments cannot be read" in listing.kept[0]
    assert listing.kept[1].endswith("is finished, but its files are not listed: the files named above may be its own")


@pytest.mark.parametrize("name", ["a.release-cleanup.list-a7c19e02.json", "a.release-cleanup.handles.json", "a.admission.4f1c.txt",
                                  "a.build-release-lifecycle.tmp.x.md", "a.build-release-lifecycle.step13.tmp.y.py",
                                  "a.build-release-lifecycle.step13.journal.md", "a.build-release-lifecycle.step13.handoff.md"])
def test_another_file_of_the_home_is_ignored(files: EngineFiles, name: str) -> None:
    """Listing records, consumed handles, admission files, notes and scratch files are neither listed nor named."""
    (files.path / name).write_bytes(b"{}")
    listing = _listing(files)
    assert (listing.empty, listing.kept) == (True, ())


def test_standalone_evidence_keeps_its_own_cleanup(files: EngineFiles) -> None:
    """The next standalone writer settles it."""
    files.home.evidence(STANDALONE)
    listing = _listing(files)
    assert (listing.empty, listing.kept) == (True, ())


def test_an_empty_transaction_directory_is_listed_with_its_identity(files: EngineFiles) -> None:
    """A stop around the first or the last write of a record leaves one; it blocks nothing."""
    directory = files.home.directory()
    stat = directory.stat()
    listing = _listing(files)
    assert (listing.empties, files.state().blocked) == ((EmptyDirectory(directory.name, stat.st_dev, stat.st_ino),), False)
    assert listing.describe(files.path) == (f"{directory}: an empty directory, {stat.st_dev:x}-{stat.st_ino:x}",
                                            "0 engine files, 0 bytes in all, and 1 empty directory")


def test_an_empty_directory_beside_a_handoff_is_pending(files: EngineFiles) -> None:
    """The handoff of the same id says that a record is missing."""
    files.home.directory()
    files.home.handoff()
    listing = _listing(files)
    assert (listing.empty, files.state().blocked, len(listing.kept)) == (True, True, 2)


def _refuse(names: tuple[str, ...]) -> pytest.MonkeyPatch:
    """Return a patch that fails the reading of the files with these names."""
    patch, read, stat = pytest.MonkeyPatch(), inventory.ListedFile.read, inventory.EmptyDirectory.read

    def read_file(home: Path, path: Path) -> ListedFile:
        if path.name in names:
            raise PermissionError(13, "denied")
        return read(home, path)

    def read_directory(path: Path) -> EmptyDirectory:
        if path.name in names:
            raise PermissionError(13, "denied")
        return stat(path)

    patch.setattr(inventory.ListedFile, "read", staticmethod(read_file))
    patch.setattr(inventory.EmptyDirectory, "read", staticmethod(read_directory))
    return patch


def test_what_cannot_be_read_is_named_with_its_transaction(files: EngineFiles) -> None:
    """One unreadable file keeps its whole transaction; the rest of the home is still listed."""
    files.release()
    files.release(OTHER_ID, suffix="2")
    files.home.handoff(BUILD, ordinary=True)
    empty = files.home.directory("20261218T080000-00000000000000ff")
    patch = _refuse((handoff_name(ID), handoff_name(BUILD), empty.name))
    try:
        listing = _listing(files)
    finally:
        patch.undo()
    assert ([listed.identifier for listed in listing.transactions], listing.builds, listing.empties) == ([OTHER_ID], (), ())
    assert [line.partition(": ")[0] for line in listing.kept] == [
        str(files.path / _DIRECTORY), str(files.path / handoff_name(BUILD)), str(empty)]


def test_the_counting_line_gives_the_number_and_the_size(files: EngineFiles) -> None:
    """It names the command, and says nothing when there is nothing to delete."""
    probe = files.home.facts.probe
    assert counting_line(files.state(), probe=probe) is None
    files.release()
    files.home.handoff(BUILD, ordinary=True)
    files.home.directory(OTHER_ID)
    size = sum(item.size for item in _listing(files).files)
    assert counting_line(files.state(), probe=probe) == (
        f"8 engine files, {size} bytes in all, and 1 empty directory, can be deleted: cleanup lists them, then asks")


def test_a_file_that_disappears_is_not_counted(files: EngineFiles) -> None:
    """The line never fails the build that prints it."""
    files.home.handoff(BUILD, ordinary=True)
    state = files.state()
    (files.path / handoff_name(BUILD)).unlink()
    assert counting_line(state, probe=files.home.facts.probe) is None


def test_the_total_counts_in_words() -> None:
    """One file, several directories."""
    assert total(1, 5, 0) == "1 engine file, 5 bytes in all"
    assert total(2, 5, 2) == "2 engine files, 5 bytes in all, and 2 empty directories"


# eof
