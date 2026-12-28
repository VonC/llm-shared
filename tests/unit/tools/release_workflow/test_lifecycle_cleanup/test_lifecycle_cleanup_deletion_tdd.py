"""What an accepted listing deletes, in which order, and where a discrepancy stops it.

Step 13 of v0.14.0 build-release-lifecycle (design section "The cleanup command
and its listing binding"; decisions Q24 and Q28). Every case deletes through the
production `Cleaner` and reads the artifact home afterwards. A file added or
changed after a removal stands for a person or another tool.
"""

from __future__ import annotations

import _winapi
import shutil
from dataclasses import replace
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.cleanup_support import (
    TAG_FILE,
    EngineFiles,
    engine_files,
)
from tests.unit.tools.release_workflow.lifecycle_support import (
    BUILD,
    ID,
    OTHER_ID,
    Stopped,
    finding_names,
    record_at,
)
from tools.release_workflow.lifecycle.cleanup import CleanupPorts, Deletion
from tools.release_workflow.lifecycle.handoff import handoff_name
from tools.release_workflow.lifecycle.record import State
from tools.release_workflow.lifecycle.transaction import RECORD_NAME, directory_name
from tools.release_workflow.managed_evidence import MANIFEST_NAME, STANDALONE
from tools.release_workflow.managed_files import authorize_write
from tools.release_workflow.managed_transition import DEFAULT_PORTS, check_leftover
from tools.release_workflow.windows_process import ProcessState

if TYPE_CHECKING:
    from collections.abc import Callable

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tools.release_workflow.lifecycle.inventory import Listing
    from tools.release_workflow.managed_files import ManagedTarget

_CHANGELOG, _VERSION = "a.changelog-transition.20261216T101503+0100-1", "a.version-transition.20261216T101503+0100-1"
_DIRECTORY, _RECORD = directory_name(ID), f"{directory_name(ID)}/{RECORD_NAME}"
_ORDER = [handoff_name(ID), f"{_DIRECTORY}/{TAG_FILE}",
          f"{_CHANGELOG}/original.1", f"{_CHANGELOG}/{MANIFEST_NAME}", _CHANGELOG,
          f"{_VERSION}/original.1", f"{_VERSION}/{MANIFEST_NAME}", _VERSION, _RECORD, _DIRECTORY]


@pytest.fixture
def files(tmp_path: Path, lock_facts: LockFacts) -> EngineFiles:
    """One validated release whose build has ended, with all its files."""
    found = engine_files(tmp_path, lock_facts)
    found.release()
    return found


def _when(files: EngineFiles, name: str, act: Callable[[], object]) -> None:
    """Act once, just after the removal of one entry."""
    def after(path: Path) -> None:
        if path == files.path / name:
            act()

    files.after = after


def _raise() -> None:
    """End the process here."""
    raise Stopped


def _delete(files: EngineFiles, listing: Listing | None = None) -> Deletion:
    """Delete a listing under the lock, the current one by default."""
    cleaner = files.cleaner()
    shown = cleaner.listing() if listing is None else listing
    with cleaner.held():
        return cleaner.delete(shown)


def _resumed(files: EngineFiles) -> None:
    """Show that a fresh listing offers what remains, and that its deletion ends the work."""
    files.after = lambda _path: None
    assert _delete(files).stops == []
    assert files.names() == set()


def _resumed_beside(files: EngineFiles, *unreadable: Path) -> None:
    """Show that directories the scan could not read are pending, and keep no finished record."""
    files.after = lambda _path: None
    assert _delete(files).stops == []
    assert finding_names(files.state()) == {None: [path.name for path in unreadable]}
    assert _RECORD not in files.names()


def test_the_record_goes_last(files: EngineFiles) -> None:
    """Handoff, tag message, each evidence directory with its manifest last, then the record and its directory."""
    size = sum(item.size for item in files.cleaner().listing().files)
    done = _delete(files)
    assert (files.removed, files.names()) == (_ORDER, set())
    assert done.describe() == (f"deleted 7 engine files, {size} bytes in all",)


@pytest.mark.parametrize("changed", [name for name in _ORDER if Path(name).name in (TAG_FILE, "original.1", MANIFEST_NAME)])
def test_a_changed_file_stops_its_transaction_only(files: EngineFiles, changed: str) -> None:
    """What stands before it is gone, it and what follows stay, and the other transaction is deleted; a fresh listing offers the rest."""
    files.release(OTHER_ID, suffix="2")
    listing = files.cleaner().listing()
    path = files.path / changed
    # The same size, so only the digest tells.
    path.write_bytes(path.read_bytes()[:-1] + b"\t")
    done = _delete(files, listing)
    assert done.stops == [f"the deletion of {ID} stopped, and its record stays: {changed} changed since it was listed"]
    assert files.names() == {*_ORDER[_ORDER.index(changed):], _DIRECTORY}
    assert not files.state().blocked
    _resumed(files)


def test_a_changed_handoff_makes_its_transaction_pending(files: EngineFiles) -> None:
    """Nothing says any more whose it is, so nothing is deleted."""
    listing = files.cleaner().listing()
    path = files.path / handoff_name(ID)
    path.write_bytes(path.read_bytes() + b"\r\n")
    assert len(_delete(files, listing).stops) == 1
    assert (files.removed, files.state().blocked) == ([], True)


@pytest.mark.parametrize("added", ["notes.txt", "original.1"])
def test_a_file_beside_a_manifest_keeps_it(files: EngineFiles, added: str) -> None:
    """A new name, or a deleted copy made again: the manifest and the record stay, so the evidence keeps its owner."""
    evidence = files.path / _CHANGELOG
    _when(files, f"{_CHANGELOG}/original.1", lambda: (evidence / added).write_bytes(b"late"))
    done = _delete(files)
    assert f"{evidence} also holds {added}, so {MANIFEST_NAME} stays with it" in done.stops[0]
    assert {f"{_CHANGELOG}/{added}", f"{_CHANGELOG}/{MANIFEST_NAME}", _RECORD} <= files.names()
    assert not files.state().blocked
    (evidence / added).unlink()
    _resumed(files)


def test_a_file_arriving_after_the_manifest_is_never_deleted(files: EngineFiles) -> None:
    """The directory is removed only empty, so the file stays and its directory counts as pending."""
    late = files.path / _CHANGELOG / "late.txt"
    _when(files, f"{_CHANGELOG}/{MANIFEST_NAME}", lambda: late.write_bytes(b"late"))
    done = _delete(files)
    assert (len(done.stops), late.read_bytes(), (files.path / _RECORD).exists()) == (1, b"late", True)
    assert finding_names(files.state()) == {None: [_CHANGELOG]}


def test_evidence_made_again_keeps_the_record(files: EngineFiles) -> None:
    """A directory whose manifest names the transaction needs its record."""
    files.release(OTHER_ID, suffix="2")
    _when(files, _VERSION, lambda: files.home.evidence(suffix="9"))
    done = _delete(files)
    again = files.path / _VERSION.replace("-1", "-9")
    assert done.stops == [f"the deletion of {ID} stopped, and its record stays: {again} appeared and names it"]
    assert files.names() == {_DIRECTORY, _RECORD, again.name, f"{again.name}/original.1", f"{again.name}/{MANIFEST_NAME}"}
    _resumed(files)


def test_known_evidence_that_changes_its_owner_keeps_the_record(files: EngineFiles) -> None:
    """The scan read that directory as another transaction's, which proves nothing once a directory of the same name replaced it."""
    files.release(OTHER_ID, suffix="2")
    listing = files.cleaner().listing()
    only = replace(listing, transactions=tuple(item for item in listing.transactions if item.identifier == ID))
    known = files.path / _VERSION.replace("-1", "-2")

    def replaced() -> None:
        shutil.rmtree(known)
        files.home.evidence(suffix="2")

    _when(files, _VERSION, replaced)
    done = _delete(files, only)
    assert done.stops == [f"the deletion of {ID} stopped, and its record stays: {known} appeared and names it"]
    assert {_RECORD, f"{known.name}/original.1", f"{known.name}/{MANIFEST_NAME}"} <= files.names()
    assert not files.state().blocked


def test_a_manifest_rewritten_in_place_keeps_the_record(files: EngineFiles) -> None:
    """The directory is the same one, and only its manifest names this transaction now."""
    files.release(OTHER_ID, suffix="2")
    known = files.path / _VERSION.replace("-1", "-2") / MANIFEST_NAME
    _when(files, _VERSION, lambda: known.write_bytes(known.read_bytes().replace(OTHER_ID.encode(), ID.encode())))
    assert f"{known.parent} appeared and names it" in _delete(files).stops[0]
    assert {_RECORD, f"{known.parent.name}/{MANIFEST_NAME}"} <= files.names()


def test_a_manifest_that_became_unreadable_keeps_the_record(files: EngineFiles) -> None:
    """It may name this transaction; one the scan could not read either is pending already, and stops nothing."""
    before, late = (files.home.evidence(STANDALONE, suffix=suffix) for suffix in ("8", "9"))
    (before / MANIFEST_NAME).write_bytes(b"{")
    _when(files, _VERSION, lambda: (late / MANIFEST_NAME).write_bytes(b"{"))
    done = _delete(files)
    assert done.stops == [f"the deletion of {ID} stopped, and its record stays: "
                          f"{late} has a manifest that can no longer be read, and may name it"]
    assert _RECORD in files.names()
    _resumed_beside(files, before, late)


def test_a_directory_left_without_a_manifest_stops_no_other_transaction(files: EngineFiles) -> None:
    """It names nobody, so the next transaction loses its record as usual."""
    files.release(OTHER_ID, suffix="2")
    late = files.path / _CHANGELOG / "late.txt"
    _when(files, f"{_CHANGELOG}/{MANIFEST_NAME}", lambda: late.write_bytes(b"late"))
    assert len(_delete(files).stops) == 1
    assert (files.path / _RECORD).exists()
    assert not (files.path / directory_name(OTHER_ID)).exists()


def test_a_handoff_made_again_keeps_the_record(files: EngineFiles) -> None:
    """Without its record it would be pending."""
    _when(files, _VERSION, files.home.handoff)
    assert f"{files.path / handoff_name(ID)} appeared and names it" in _delete(files).stops[0]
    assert files.names() == {_DIRECTORY, _RECORD, handoff_name(ID)}


def test_a_file_beside_the_record_keeps_it(files: EngineFiles) -> None:
    """The record goes only when it is alone in its directory."""
    _when(files, _VERSION, lambda: (files.path / _DIRECTORY / "mine.txt").write_bytes(b"mine"))
    assert f"also holds mine.txt, so {RECORD_NAME} stays with it" in _delete(files).stops[0]
    assert files.names() == {_DIRECTORY, _RECORD, f"{_DIRECTORY}/mine.txt"}


def test_a_file_arriving_after_the_record_stays_in_its_directory(files: EngineFiles) -> None:
    """The record is gone and cannot be kept; the directory is named, then pending."""
    late = files.path / _DIRECTORY / "late.txt"
    _when(files, _RECORD, lambda: late.write_bytes(b"late"))
    done = _delete(files)
    assert done.stops[0].startswith(f"{files.path / _DIRECTORY} stays: ")
    assert (files.names(), finding_names(files.state())) == ({_DIRECTORY, f"{_DIRECTORY}/late.txt"}, {ID: ["late.txt"]})


def test_files_that_were_not_shown_stop_the_deletion_before_it_starts(files: EngineFiles) -> None:
    """New evidence of the transaction, and a listed file that is gone."""
    listing = files.cleaner().listing()
    files.home.evidence(suffix="9")
    (files.path / _DIRECTORY / TAG_FILE).unlink()
    before = files.names()
    done = _delete(files, listing)
    assert (files.removed, files.names()) == ([], before)
    assert all(name in done.stops[0] for name in (f"{_DIRECTORY}/{TAG_FILE}", _VERSION.replace("-1", "-9")))


@pytest.mark.parametrize("why", ["pending", "alive"])
def test_a_transaction_no_longer_listable_is_skipped(files: EngineFiles, why: str) -> None:
    """Pending again, or its build not proved ended any more: nothing of it is deleted."""
    listing = files.cleaner().listing()
    if why == "alive":
        files.build(ProcessState.ALIVE)
    else:
        (files.path / _RECORD).write_bytes(record_at(files.home.project.root, State.UNVALIDATED).encode())
    done = _delete(files, listing)
    assert (files.removed, done.stops) == ([], [
        f"the deletion of {ID} stopped, and its record stays: it is no longer finished, or its build may still run"])


def test_a_failed_deletion_keeps_the_record_and_blocks_nothing(files: EngineFiles) -> None:
    """The transaction stays finished, and the next cleanup goes on."""
    cleaner = files.cleaner()
    remove = cleaner.ports.remove

    def fail(target: ManagedTarget) -> None:
        if target.path == files.path / _VERSION / "original.1":
            raise PermissionError(13, "in use")
        remove(target)

    failing = replace(cleaner, ports=replace(cleaner.ports, remove=fail))
    with failing.held():
        done = failing.delete(failing.listing())
    assert ("in use" in done.stops[0], files.state().blocked, (files.path / _RECORD).exists()) == (True, False, True)
    _resumed(files)


def test_a_stop_after_some_copies_leaves_a_finished_transaction(files: EngineFiles) -> None:
    """The manifest still names a finished owner, so no writer is stopped and the next cleanup resumes."""
    _when(files, f"{_CHANGELOG}/original.1", _raise)
    with pytest.raises(Stopped):
        _delete(files)
    state = files.state()
    assert not state.blocked
    assert check_leftover(files.home.project.declaration, STANDALONE, DEFAULT_PORTS, finished=state.finished_owners) == ()
    _resumed(files)


def test_a_stop_after_the_manifest_leaves_residue(files: EngineFiles) -> None:
    """The next standalone writer removes the empty directory with a notice."""
    _when(files, f"{_CHANGELOG}/{MANIFEST_NAME}", _raise)
    with pytest.raises(Stopped):
        _delete(files)
    state = files.state()
    notices = check_leftover(files.home.project.declaration, STANDALONE, DEFAULT_PORTS, finished=state.finished_owners)
    assert (state.blocked, notices) == (False, (f"removed completed standalone residue {files.path / _CHANGELOG}",))
    _resumed(files)


def test_a_stop_after_the_record_leaves_a_listed_directory(files: EngineFiles) -> None:
    """The empty directory is never pending, and a fresh listing offers it."""
    _when(files, _RECORD, _raise)
    with pytest.raises(Stopped):
        _delete(files)
    listing = files.cleaner().listing()
    assert (files.state().blocked, [item.name for item in listing.empties], listing.files) == (False, [_DIRECTORY], ())
    _resumed(files)


# Empty transaction directories.


def test_a_listed_empty_directory_is_removed(files: EngineFiles) -> None:
    """Alone, it needs neither a digest nor a record."""
    empty = files.home.directory(OTHER_ID)
    done = _delete(files)
    assert (done.empties, done.stops, empty.exists()) == (1, [], False)


def _replace(files: EngineFiles, empty: Path) -> None:
    """Put another directory under the same name; both exist at once, so their identities differ."""
    other = files.path / "other"
    other.mkdir()
    empty.rmdir()
    other.rename(empty)


def _fill(_files: EngineFiles, empty: Path) -> None:
    """Add a file."""
    (empty / "late.txt").write_bytes(b"late")


def _claim(files: EngineFiles, _empty: Path) -> None:
    """Add evidence that names the transaction."""
    files.home.evidence(OTHER_ID, suffix="2")


@pytest.mark.parametrize(("change", "why", "pending"), [
    (_replace, "another directory took its name since it was listed", False),
    (_fill, "it is gone, holds files or belongs to something pending", True),
    (_claim, "it is gone, holds files or belongs to something pending", True),
])
def test_an_empty_directory_that_changed_is_skipped(files: EngineFiles, change: Callable[[EngineFiles, Path], None], why: str, *, pending: bool) -> None:
    """It is named and stays; one that holds a file, or is claimed, is pending."""
    empty = files.home.directory(OTHER_ID)
    listing = files.cleaner().listing()
    change(files, empty)
    done = _delete(files, listing)
    assert (done.stops, empty.is_dir(), files.state().blocked) == ([f"{empty} stays: {why}"], True, pending)


# Ordinary handoffs and links.


def test_an_ordinary_handoff_is_deleted_or_named(files: EngineFiles) -> None:
    """One that changed or whose build cannot be proved ended stays."""
    path = files.home.handoff(BUILD, ordinary=True)
    listing = replace(files.cleaner().listing(), transactions=())
    files.build(ProcessState.UNKNOWN)
    assert _delete(files, listing).stops == [f"{path} stays: it is gone, or its build may still run"]
    files.build(ProcessState.DEAD)
    done = _delete(files, listing)
    assert (done.files, done.stops, path.exists()) == (1, [], False)


def test_a_directory_that_leads_elsewhere_is_never_followed(files: EngineFiles) -> None:
    """The deletion stops before it touches the other end of a junction."""
    elsewhere, evidence = files.home.project.root / "elsewhere", files.path / _VERSION
    evidence.rename(elsewhere)
    _winapi.CreateJunction(str(elsewhere), str(evidence))
    done = _delete(files)
    assert f"{evidence / 'original.1'} leads to {elsewhere / 'original.1'}" in done.stops[0]
    assert ({path.name for path in elsewhere.iterdir()}, (files.path / _RECORD).exists()) == ({"original.1", MANIFEST_NAME}, True)


def test_the_shipped_removal_is_never_recursive(tmp_path: Path, files: EngineFiles) -> None:
    """A directory that holds a file is refused whole."""
    directory = tmp_path / "kept"
    directory.mkdir()
    (directory / "file.txt").write_bytes(b"kept")
    with pytest.raises(OSError, match="kept"):
        CleanupPorts().remove(authorize_write(files.home.project.prepared.project, directory))
    assert (directory / "file.txt").exists()


# eof
