"""What `cleanup` lists, what one acceptance deletes, and what makes a deletion stop.

Step 14 of v0.14.0 build-release-lifecycle, acceptance criterion AC13. Only files
of a finished transaction whose build has ended are offered. Each deletion
reads its target again, and the record of a transaction goes last, so a stop
always leaves something the next `cleanup` can offer.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.cleanup_support import TAG_FILE, EngineFiles
from tests.unit.tools.release_workflow.lifecycle_acceptance_support import (
    EXECUTION,
    World,
    awaiting,
    interrupted,
    world,
)
from tests.unit.tools.release_workflow.lifecycle_support import (
    BUILD,
    ID,
    OTHER_ID,
    OWNER,
    Stopped,
    record_at,
)
from tests.unit.tools.release_workflow.preparation_support import RecordWrites
from tests.unit.tools.release_workflow.test_lifecycle_acceptance.acceptance_rows import (
    case,
    rows,
)
from tools.release_workflow.lifecycle.cleanup import REGISTRY_NAME, listing_name
from tools.release_workflow.lifecycle.handoff import handoff_name
from tools.release_workflow.lifecycle.record import State
from tools.release_workflow.lifecycle.transaction import RECORD_NAME, directory_name
from tools.release_workflow.managed_evidence import MANIFEST_NAME
from tools.release_workflow.operation_lock import OperationLock
from tools.release_workflow.windows_process import ProcessState

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow.managed_files import ManagedTarget

_A, _B, _C = "list-a7c19e02", "list-5d30b4f8", "list-0b6d2c91"
_CHANGELOG, _VERSION = "a.changelog-transition.20261216T101503+0100-1", "a.version-transition.20261216T101503+0100-1"
_DIRECTORY = directory_name(ID)
_RECORD = f"{_DIRECTORY}/{RECORD_NAME}"
_FILES = 7
_NOTHING = "0 engine files, 0 bytes in all\n"


@pytest.fixture
def finished(git_sandbox: GitSandbox, lock_facts: LockFacts) -> World:
    """A project with one validated release, all its files and a build that has ended."""
    found = interrupted(git_sandbox, lock_facts)
    _release(found)
    return found


def _release(found: World, identifier: str = ID, suffix: str = "1") -> None:
    """Declare a validated release with its handoff, its tag message and its evidence."""
    EngineFiles(found.declared.home).release(identifier, suffix=suffix)


def _listed(found: World, handle: str) -> set[str]:
    """Bind a listing to a handle, and return the names it shows."""
    run = found.run("cleanup", "--listing", handle)
    assert (run.status, run.err) == (0, f"this listing is remembered as {handle}\n")
    return _names(found, run.out)


def _names(found: World, out: str) -> set[str]:
    """Return the names below the artifact home that a printed listing holds."""
    return {line.partition(": ")[0].removeprefix(f"{found.home}\\").replace("\\", "/") for line in out.splitlines()[:-1]}


def _refused(found: World, *arguments: str) -> str:
    """Return why a call failed, showing that it changed no file."""
    before = found.files()
    run = found.run("cleanup", *arguments)
    assert (run.status, run.out, found.files()) == (EXECUTION, "", before)
    return run.err


def _accepted(found: World, handle: str = _A) -> str:
    """Accept a listing whose deletion must stop somewhere, and return what was said."""
    run = found.run("cleanup", "--listing", handle, "--accept")
    assert run.status == EXECUTION
    return run.err


def _offered(found: World) -> int:
    """Delete what a person is offered next, and return how many entries that listing had."""
    found.removing = found.removed = lambda _path: None
    found.agree = lambda: True
    run = found.run("cleanup")
    assert (run.status, found.files()) == (0, {REGISTRY_NAME})
    return len(_names(found, run.out))


def _pending(found: World) -> bool:
    """Tell whether anything of the project is pending."""
    return found.answer()["pending_in_root"] is True


# The offer at the end of a release.


@rows("Validated interactive release, user answers yes", "Interactive validated release, the person answers yes")
def test_a_yes_after_the_gate_deletes_the_files_of_this_release(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Its build still runs, and has read its handoff; those of another release stay."""
    found = awaiting(git_sandbox, lock_facts)
    assert found.handoff is not None
    found.handoff = replace(found.handoff, non_interactive=False)
    _release(found, OTHER_ID, "2")
    others = {name for name in found.files() if OTHER_ID in name or name.split("/")[0].endswith("-2")}
    found.agree = lambda: True
    run = found.gate(0)
    assert (run.status, found.stage(), len(found.questions), found.files()) == (0, "validated", 1, others)


@rows("Non-interactive validated release")
def test_a_release_without_a_console_only_lists_its_files(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Each path, then the number of files and their size."""
    found = awaiting(git_sandbox, lock_facts)
    run = found.gate(0)
    files = sorted(found.home / name for name in found.files())
    lines = run.err.splitlines()[-len(files) - 1:]
    assert sorted(line.partition(": ")[0] for line in lines[:-1]) == [str(path) for path in files]
    assert lines[-1] == f"{len(files)} engine files, {sum(path.stat().st_size for path in files)} bytes in all"


# Handles.


@rows("A lists X with `list-a7c19e02`, B lists X and Y with `list-5d30b4f8`")
def test_an_acceptance_deletes_at_most_what_its_listing_showed(finished: World) -> None:
    """The release listed later stays, and so does its listing."""
    first = _listed(finished, _A)
    _release(finished, OTHER_ID, "2")
    second = _listed(finished, _B)
    assert first < second
    assert finished.run("cleanup", "--listing", _A, "--accept").status == 0
    assert finished.files() == (second - first) | {REGISTRY_NAME, listing_name(_B)}


@pytest.mark.parametrize("answer", [
    case("B lists with A's live handle `list-a7c19e02`", None),
    case("A listing with a consumed handle", "--discard"),
])
def test_a_handle_names_one_listing_ever(finished: World, answer: str | None) -> None:
    """Live or consumed, it is refused, and nothing is remembered."""
    _listed(finished, _A)
    if answer is not None:
        finished.run("cleanup", "--listing", _A, answer)
    path = finished.home / listing_name(_A)
    before = path.read_bytes() if path.exists() else None
    assert f"the handle {_A} already named a listing, and a handle serves once" in _refused(finished, "--listing", _A)
    assert (path.read_bytes() if path.exists() else None) == before


@rows("A accepts `list-a7c19e02` twice")
def test_a_listing_is_accepted_once(finished: World) -> None:
    """Even when the same files are back."""
    _listed(finished, _A)
    assert finished.run("cleanup", "--listing", _A, "--accept").status == 0
    _release(finished)
    assert "was already accepted or discarded" in _refused(finished, "--listing", _A, "--accept")


@rows("Two acceptances of `list-a7c19e02` racing")
def test_two_racing_acceptances_delete_once(finished: World, monkeypatch: pytest.MonkeyPatch) -> None:
    """Both saw the listing; the one that gets the lock second finds it consumed."""
    _listed(finished, _A)
    acquire, first = OperationLock.acquire, list[int]()

    def overtaken(lock: OperationLock) -> OperationLock:
        if not first:
            first.append(-1)
            first[0] = finished.run("cleanup", "--listing", _A, "--accept").status
            _release(finished)
        return acquire(lock)

    monkeypatch.setattr(OperationLock, "acquire", overtaken)
    assert "was already accepted or discarded" in _accepted(finished)
    assert (first, _RECORD in finished.files()) == ([0], True)


@rows("A stop after the first deletion of an accepted listing, then a second acceptance with the same handle")
def test_a_stop_consumed_the_handle(finished: World) -> None:
    """A fresh listing under a fresh handle offers what remains."""
    _listed(finished, _A)
    finished.removed = _stop
    finished.stops("cleanup", "--listing", _A, "--accept")
    assert "was already accepted or discarded" in _accepted(finished)
    assert _offered(finished) == _FILES - 1


@rows("`cleanup --listing list-0b6d2c91 --discard`")
def test_a_discarded_listing_deletes_nothing(finished: World) -> None:
    """The listing goes, and its handle with it."""
    before = finished.files()
    _listed(finished, _C)
    run = finished.run("cleanup", "--listing", _C, "--discard")
    assert (run.status, run.err, finished.files()) == (0, f"the listing {_C} is discarded; nothing was deleted\n", before | {REGISTRY_NAME})
    assert "was already accepted or discarded" in _refused(finished, "--listing", _C, "--accept")


@rows("`cleanup --accept` without a handle, or with a handle that has no listing")
@pytest.mark.parametrize(("arguments", "said"), [(("--accept",), "need the --listing handle"), (("--listing", _A, "--accept"), f"the handle {_A} has no listing")])
def test_an_acceptance_needs_its_listing(finished: World, arguments: tuple[str, ...], said: str) -> None:
    """Nothing is deleted."""
    assert said in _refused(finished, *arguments)


@rows("Any listing")
def test_the_listings_are_not_listed(finished: World) -> None:
    """Neither a live one nor the registry of the consumed handles."""
    engine = finished.files()
    _listed(finished, _A)
    _listed(finished, _B)
    assert finished.run("cleanup", "--listing", _A, "--discard").status == 0
    assert finished.files() == engine | {REGISTRY_NAME, listing_name(_B)}
    assert _names(finished, finished.run("cleanup").out) == engine


@rows("Any listing", "Effort `a.build-release-lifecycle.tmp.x.md` present")
def test_only_engine_files_are_listed(finished: World) -> None:
    """An admission file and a note are neither listed nor deleted."""
    engine = finished.files()
    others = {"a.admission.4f1c.txt", "a.build-release-lifecycle.tmp.x.md"}
    for name in others:
        (finished.home / name).write_bytes(b"mine\n")
    assert _listed(finished, _A) == engine
    assert finished.run("cleanup", "--listing", _A, "--accept").status == 0
    assert finished.files() == {*others, REGISTRY_NAME}


# What changed since the listing.


@rows("`cleanup --listing list-a7c19e02`, a listed file changed")
def test_a_changed_file_stops_its_own_release(finished: World) -> None:
    """The other release of the listing is deleted, and a fresh listing offers the rest."""
    _release(finished, OTHER_ID, "2")
    _listed(finished, _A)
    path = finished.home / _DIRECTORY / TAG_FILE
    path.write_bytes(path.read_bytes()[:-1] + b"\t")
    assert f"the deletion of {ID} stopped, and its record stays: {_DIRECTORY}/{TAG_FILE} changed since it was listed" in _accepted(finished)
    assert not [name for name in finished.files() if OTHER_ID in name]
    assert {f"{_DIRECTORY}/{TAG_FILE}", _RECORD, f"{_VERSION}/{MANIFEST_NAME}"} <= finished.files()
    assert _offered(finished) == _FILES - 1


@rows("Acceptance of a listed file whose transaction became pending since the listing")
def test_a_release_pending_again_is_skipped(finished: World) -> None:
    """Nothing of it is deleted."""
    before = _listed(finished, _A)
    (finished.home / _RECORD).write_bytes(record_at(finished.root, State.UNVALIDATED).encode())
    assert f"the deletion of {ID} stopped, and its record stays: it is no longer finished" in _accepted(finished)
    assert before <= finished.files()


def _when(found: World, name: str, act: Callable[[], object]) -> None:
    """Act just after the removal of one entry."""
    def after(path: Path) -> None:
        if path == found.home / name:
            act()

    found.removed = after


@pytest.mark.parametrize("name", [
    case("A file arrives in an evidence directory before its `manifest.json` is deleted", "notes.txt"),
    case("A deleted evidence copy recreated under the same name before the `manifest.json` is deleted", "original.1"),
])
def test_a_file_beside_a_manifest_stops_the_deletion(finished: World, name: str) -> None:
    """The manifest and the record stay, so the evidence keeps its owner and nothing is pending."""
    _listed(finished, _A)
    late = finished.home / _CHANGELOG / name
    _when(finished, f"{_CHANGELOG}/original.1", lambda: late.write_bytes(b"late"))
    assert f"also holds {name}, so {MANIFEST_NAME} stays with it" in _accepted(finished)
    assert {f"{_CHANGELOG}/{name}", f"{_CHANGELOG}/{MANIFEST_NAME}", _RECORD} <= finished.files()
    assert not _pending(finished)


@rows("An evidence directory naming the id recreated before `record.json` is deleted")
def test_evidence_made_again_keeps_the_record(finished: World) -> None:
    """The record goes only when nothing needs it."""
    _listed(finished, _A)
    _when(finished, _VERSION, lambda: finished.declared.home.evidence(suffix="9"))
    assert f"{_VERSION[:-1]}9 appeared and names it" in _accepted(finished)
    assert _RECORD in finished.files()


@rows("A file created after the manifest's deletion, before the evidence directory's removal")
def test_a_directory_is_removed_only_when_it_is_empty(finished: World) -> None:
    """The file stays, and its directory, which names nobody any more, is pending."""
    _listed(finished, _A)
    late = finished.home / _CHANGELOG / "late.txt"
    _when(finished, f"{_CHANGELOG}/{MANIFEST_NAME}", lambda: late.write_bytes(b"late"))
    _accepted(finished)
    assert (late.read_bytes(), _RECORD in finished.files(), _pending(finished)) == (b"late", True, True)
    assert str(late.parent) in finished.run("cleanup").err


@rows("Evidence deletion fails midway")
def test_a_failed_deletion_can_go_on_later(finished: World) -> None:
    """The release stays finished, and stops nobody."""
    _listed(finished, _A)

    def refuse(path: Path) -> None:
        if path == finished.home / _VERSION / "original.1":
            raise PermissionError(13, "in use")

    finished.removing = refuse
    assert "in use" in _accepted(finished)
    assert (_RECORD in finished.files(), _pending(finished)) == (True, False)
    assert _offered(finished) == 3  # noqa: PLR2004 - the copy, its manifest and the record


# A stop in the middle.


def _stop(_path: Path) -> None:
    """End the process here."""
    raise Stopped


def _stopped_after(found: World, name: str) -> None:
    """End the process just after the removal of one entry."""
    _listed(found, _A)
    _when(found, name, lambda: _stop(found.home))
    found.stops("cleanup", "--listing", _A, "--accept")
    assert not _pending(found)


@rows("A stop inside an evidence directory deletion after some copies")
def test_a_stop_among_the_copies_is_resumed(finished: World) -> None:
    """The manifest still names a finished release."""
    _stopped_after(finished, f"{_CHANGELOG}/original.1")
    assert f"{_CHANGELOG}/{MANIFEST_NAME}" in finished.files()
    assert _offered(finished) == _FILES - 3


@rows("A stop inside an evidence directory deletion after some copies")
def test_a_stop_after_the_manifest_leaves_residue(finished: World) -> None:
    """The next command that writes removes the empty directory, and says so."""
    _stopped_after(finished, f"{_CHANGELOG}/{MANIFEST_NAME}")
    run = finished.run("versions", "set", "0.16.0-SNAPSHOT")
    assert (run.status, f"removed completed standalone residue {finished.home / _CHANGELOG}" in run.err) == (0, True)
    assert not (finished.home / _CHANGELOG).exists()


@rows("A stop after `record.json` is deleted, before the empty transaction directory is removed")
def test_a_stop_after_the_record_leaves_an_empty_directory(finished: World) -> None:
    """It is counted by a build and listed, and the next acceptance removes it."""
    _stopped_after(finished, _RECORD)
    finished.another_build()
    assert "1 empty directory, can be deleted: cleanup lists them, then asks" in finished.run("pre").err
    (finished.home / handoff_name(BUILD)).unlink()
    assert _offered(finished) == 1
    assert not (finished.home / _DIRECTORY).exists()


@rows("A stop between creating a transaction directory and writing its first record")
def test_a_stop_before_the_first_record_leaves_the_same(git_sandbox: GitSandbox, lock_facts: LockFacts, monkeypatch: pytest.MonkeyPatch) -> None:
    """Nothing of the project was written, so the directory stops nobody."""
    def end(_writes: RecordWrites, target: ManagedTarget, _content: bytes) -> None:
        _stop(target.path)

    found = world(git_sandbox, lock_facts)
    with monkeypatch.context() as patch:
        patch.setattr(RecordWrites, "__call__", end)
        found.stops("pre", "rel")
    run = found.run("cleanup")
    assert (run.status, run.out.splitlines()[-1]) == (0, "0 engine files, 0 bytes in all, and 1 empty directory")
    assert not _pending(found)


# Empty transaction directories.


@pytest.fixture
def empty(finished: World) -> Path:
    """An empty transaction directory beside the finished release, listed by A."""
    directory = finished.declared.home.directory(OTHER_ID)
    assert directory.name in _listed(finished, _A)
    return directory


@rows("An empty transaction directory listed, then accepted")
def test_a_listed_empty_directory_is_removed(finished: World, empty: Path) -> None:
    """With the files of the release."""
    run = finished.run("cleanup", "--listing", _A, "--accept")
    assert (run.status, "and 1 empty directory" in run.err, empty.exists()) == (0, True, False)


@rows("The listed empty directory replaced by a new one of the same name before acceptance")
def test_another_directory_of_the_same_name_stays(finished: World, empty: Path) -> None:
    """Both exist at once, so their identities differ."""
    other = finished.home / "other"
    other.mkdir()
    empty.rmdir()
    other.rename(empty)
    assert f"{empty} stays: another directory took its name since it was listed" in _accepted(finished)
    assert empty.is_dir()


@rows("A file added to the listed empty directory before acceptance")
def test_a_directory_that_got_a_file_stays(finished: World, empty: Path) -> None:
    """It is named, then pending."""
    (empty / "late.txt").write_bytes(b"late")
    assert f"{empty} stays: it is gone, holds files or belongs to something pending" in _accepted(finished)
    assert ((empty / "late.txt").exists(), _pending(finished)) == (True, True)


@rows("An empty `a.release-transaction.<id>/` beside a transaction handoff of the same id")
def test_an_empty_directory_with_a_handoff_is_pending(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """The handoff says that a record is missing, so neither is listed."""
    found = interrupted(git_sandbox, lock_facts)
    directory, handoff = found.declared.home.directory(), found.declared.home.handoff()
    run = found.run("cleanup")
    assert (run.out, _pending(found)) == (_NOTHING, True)
    assert all(str(path) in run.err for path in (directory, handoff))


# Builds that still run.


@rows("Ordinary build handoff while its build still runs")
def test_the_handoff_of_a_running_build_is_not_listed(finished: World) -> None:
    """Its launcher may not have called it yet."""
    path = finished.declared.home.handoff(BUILD, ordinary=True)
    finished.release.facts.states[OWNER.pid] = ProcessState.ALIVE
    run = finished.run("cleanup")
    assert (run.out, f"{path}: " in run.err, "still runs" in run.err) == (_NOTHING, True, True)


@rows("`cleanup` during a `build.bat snap`")
def test_a_cleanup_beside_a_snapshot_takes_nothing_from_it(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Neither between the commit and the handoff, nor between the handoff and its call; once the build ended, both are listed."""
    found = world(git_sandbox, lock_facts)
    shown: list[str] = []

    def list_now(_handoff: object) -> None:
        assert found.record().state is State.COMMITTED
        shown.append(found.run("cleanup").out)

    found.build.publish = list_now
    handoff = found.build.handoff(found.run("pre", "snap", "0.16.0-SNAPSHOT"))
    shown.append(found.run("cleanup").out)
    assert shown == [_NOTHING, _NOTHING]
    found.end()
    names = _names(found, found.run("cleanup").out)
    assert {handoff_name(handoff.identifier), f"{directory_name(handoff.identifier)}/{RECORD_NAME}"} <= names


# eof
