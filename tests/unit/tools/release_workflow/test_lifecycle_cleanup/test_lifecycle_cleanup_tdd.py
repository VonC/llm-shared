"""How `cleanup` asks, and how a caller binds a listing to a handle, then accepts or discards it once.

Step 13 of v0.14.0 build-release-lifecycle (design section "The cleanup command
and its listing binding"; decision Q11). Every case runs the command through the
dispatcher; the deletion itself has its own tests.
"""

from __future__ import annotations

import json
from dataclasses import replace
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.cleanup_support import (
    Cleanups,
    cleanups,
)
from tests.unit.tools.release_workflow.lifecycle_support import (
    BUILD,
    ID,
    OTHER_ID,
    Stopped,
    first_record,
)
from tests.unit.tools.release_workflow.minimum_support import separate_world
from tests.unit.tools.release_workflow.version_support import run_command
from tools.release_workflow.inputs import ConfirmationError, confirm
from tools.release_workflow.lifecycle.cleanup import (
    REGISTRY_NAME,
    CleanupPorts,
    listing_name,
)
from tools.release_workflow.lifecycle.handoff import handoff_name
from tools.release_workflow.lifecycle.record import State
from tools.release_workflow.lifecycle.transaction import (
    PRODUCTION,
    RECORD_NAME,
    directory_name,
)
from tools.release_workflow.managed_evidence import remove_managed
from tools.release_workflow.operation_lock import LockState, OperationLock

if TYPE_CHECKING:
    from pathlib import Path

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

FAILED, REFUSED = 1, 2
_A, _B = "list-a7c19e02", "list-5d30b4f8"
_DIRECTORY = directory_name(ID)


@pytest.fixture
def cleanup(git_sandbox: GitSandbox, lock_facts: LockFacts) -> Cleanups:
    """One finished release whose build has ended, and no console."""
    found = cleanups(git_sandbox, lock_facts)
    found.files.release()
    return found


def _paths(out: str) -> list[str]:
    """Return the paths of a printed listing, without its total."""
    return [line.partition(": ")[0] for line in out.splitlines()[:-1]]


def _listed(cleanup: Cleanups, handle: str) -> str:
    """Bind a listing to a handle, and return what was printed."""
    run = cleanup.run("--listing", handle)
    assert (run.status, run.err) == (0, f"this listing is remembered as {handle}\n")
    return run.out


def _refused(cleanup: Cleanups, *arguments: str) -> str:
    """Return why a call failed, showing that it changed no file and holds no lock."""
    before = cleanup.files.names()
    run = cleanup.run(*arguments)
    assert (run.status, run.out, cleanup.files.names()) == (FAILED, "", before)
    assert cleanup.files.home.view().state is LockState.ABSENT
    return run.err


# In a console, and without one.


def test_a_console_deletes_what_it_showed_after_a_yes(cleanup: Cleanups) -> None:
    """The listing is on stdout, the question names it, and nothing stays."""
    shown = cleanup.files.cleaner().listing().describe(cleanup.files.path)
    cleanup.answer = lambda: True
    run = cleanup.run()
    assert (run.status, run.out, cleanup.questions) == (0, "".join(f"{line}\n" for line in shown), ["Delete these files?"])
    assert run.err == f"deleted {shown[-1]}\n"
    assert cleanup.files.names() == set()


def test_a_console_keeps_everything_after_a_no(cleanup: Cleanups) -> None:
    """The listing was still useful, so the status is 0."""
    before = cleanup.files.names()
    cleanup.answer = lambda: False
    run = cleanup.run()
    assert (run.status, run.err, cleanup.files.names()) == (0, "nothing was deleted\n", before)


def test_a_file_written_after_the_question_is_not_deleted(cleanup: Cleanups) -> None:
    """Only what was displayed goes: a release that ended meanwhile keeps its files."""
    def answer() -> bool:
        cleanup.files.release(OTHER_ID, suffix="2")
        return True

    cleanup.answer = answer
    assert cleanup.run().status == 0
    names = cleanup.files.names()
    assert (_DIRECTORY in names, directory_name(OTHER_ID) in names) == (False, True)


def test_an_answer_that_cannot_be_read_deletes_nothing(cleanup: Cleanups) -> None:
    """Standard input ended: status 1."""
    def answer() -> bool:
        message = "input ended"
        raise ConfirmationError(message)

    before = cleanup.files.names()
    cleanup.answer = answer
    run = cleanup.run()
    assert (run.status, run.err, cleanup.files.names()) == (FAILED, "nothing was deleted: input ended\n", before)


def test_without_a_console_the_files_are_only_listed(cleanup: Cleanups) -> None:
    """The report names the form that deletes."""
    before = cleanup.files.names()
    run = cleanup.run()
    assert (run.status, len(_paths(run.out)), cleanup.files.names()) == (0, 7, before)
    assert run.err == "nothing was deleted: without a console, only --listing <handle>, then --listing <handle> --accept, deletes files\n"


def test_nothing_to_delete_asks_nothing(cleanup: Cleanups) -> None:
    """A pending release is named, and its files are not listed."""
    (cleanup.files.path / _DIRECTORY / RECORD_NAME).write_bytes(first_record(cleanup.files.home.project.root).encode())
    cleanup.answer = lambda: True
    run = cleanup.run()
    assert (run.status, run.out, cleanup.questions) == (0, "0 engine files, 0 bytes in all\n", [])
    assert f"the release {ID} of v0.15.0 is pending (preparing)" in run.err


def test_a_kept_lock_prevents_the_question(cleanup: Cleanups) -> None:
    """The files of the finished release are listed, but the lock of the pending one would refuse their deletion."""
    cleanup.files.home.record(State.AWAITING_GATE, OTHER_ID)
    cleanup.files.home.retained(OTHER_ID)
    cleanup.answer = lambda: True
    run = cleanup.run()
    assert (run.status, len(_paths(run.out)), cleanup.questions) == (0, 7, [])
    assert run.err.endswith("nothing was deleted: an unfinished release or snapshot keeps the operation lock\n")


def test_a_deletion_that_stops_is_a_failure(cleanup: Cleanups) -> None:
    """Status 1 names what stays, and how to go on."""
    def answer() -> bool:
        (cleanup.files.path / _DIRECTORY / "tag-message.txt").write_bytes(b"changed")
        return True

    cleanup.answer = answer
    run = cleanup.run()
    assert run.status == FAILED
    assert f"the deletion of {ID} stopped, and its record stays: {_DIRECTORY}/tag-message.txt changed since it was listed\n" in run.err
    assert run.err.endswith("cleanup lists what remains and can still be deleted\n")


# Handles.


def test_an_accepted_listing_deletes_at_most_what_it_shows(cleanup: Cleanups) -> None:
    """A lists X, then B lists X and Y: the acceptance of A leaves Y."""
    first = _listed(cleanup, _A)
    cleanup.files.release(OTHER_ID, suffix="2")
    second = _listed(cleanup, _B)
    assert set(_paths(first)) < set(_paths(second))
    run = cleanup.run("--listing", _A, "--accept")
    assert (run.status, run.out, run.err) == (0, "", f"deleted {first.splitlines()[-1]}\n")
    names = cleanup.files.names()
    assert (_DIRECTORY in names, directory_name(OTHER_ID) in names, listing_name(_B) in names) == (False, True, True)


def test_a_listing_never_shows_the_coordination_files(cleanup: Cleanups) -> None:
    """A live listing and the registry of consumed handles exist, and neither is an engine file."""
    _listed(cleanup, _A)
    _listed(cleanup, _B)
    assert cleanup.run("--listing", _A, "--discard").status == 0
    assert {listing_name(_B), REGISTRY_NAME} <= cleanup.files.names()
    assert "a.release-cleanup" not in cleanup.run().out


@pytest.mark.parametrize("consumed", [False, True])
def test_a_handle_binds_one_listing_ever(cleanup: Cleanups, *, consumed: bool) -> None:
    """Live or consumed, it is refused, nothing is remembered, and a live listing stays as it was."""
    _listed(cleanup, _A)
    if consumed:
        cleanup.run("--listing", _A, "--discard")
    path = cleanup.files.path / listing_name(_A)
    before = path.read_bytes() if path.exists() else None
    assert f"the handle {_A} already named a listing, and a handle serves once" in _refused(cleanup, "--listing", _A)
    assert (path.read_bytes() if path.exists() else None) == before


def test_a_listing_is_accepted_once(cleanup: Cleanups) -> None:
    """The replay fails before it reads a listing."""
    _listed(cleanup, _A)
    assert cleanup.run("--listing", _A, "--accept").status == 0
    cleanup.files.release()
    assert f"the listing of the handle {_A} was already accepted or discarded" in _refused(cleanup, "--listing", _A, "--accept")


def test_two_racing_acceptances_delete_once(cleanup: Cleanups) -> None:
    """Both saw a live listing; the one that gets the lock second finds it consumed."""
    _listed(cleanup, _A)
    acquire = OperationLock.acquire
    first: list[int] = []

    def overtaken(lock: OperationLock) -> OperationLock:
        if not first:
            first.append(-1)
            first[0] = cleanup.run("--listing", _A, "--accept").status
            cleanup.files.release()
        return acquire(lock)

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(OperationLock, "acquire", overtaken)
        run = cleanup.run("--listing", _A, "--accept")
    assert (first, run.status) == ([0], FAILED)
    assert "was already accepted or discarded" in run.err
    assert _DIRECTORY in cleanup.files.names()


def test_a_stop_after_the_first_deletion_consumed_the_handle(cleanup: Cleanups) -> None:
    """The replay deletes nothing; a fresh listing under a fresh handle offers what remains."""
    _listed(cleanup, _A)

    def stop(_path: Path) -> None:
        raise Stopped

    cleanup.files.after = stop
    with pytest.raises(Stopped):
        cleanup.run("--listing", _A, "--accept")
    cleanup.files.after = lambda _path: None
    assert cleanup.files.removed == [handoff_name(ID)]
    assert "was already accepted or discarded" in _refused(cleanup, "--listing", _A, "--accept")
    assert len(_paths(_listed(cleanup, _B))) == 6  # noqa: PLR2004 - the seven files less the handoff
    assert cleanup.run("--listing", _B, "--accept").status == 0
    assert cleanup.files.names() == {REGISTRY_NAME}


def test_a_discarded_listing_deletes_nothing(cleanup: Cleanups) -> None:
    """The listing goes, its handle is consumed with its time, and the engine files stay."""
    before = cleanup.files.names()
    _listed(cleanup, _A)
    run = cleanup.run("--listing", _A, "--discard")
    assert (run.status, run.err) == (0, f"the listing {_A} is discarded; nothing was deleted\n")
    assert cleanup.files.names() == before | {REGISTRY_NAME}
    registry = json.loads((cleanup.files.path / REGISTRY_NAME).read_bytes())
    assert (registry["schema"], list(registry["handles"])) == (1, [_A])
    assert registry["handles"][_A].endswith("+01:00")
    assert "was already accepted or discarded" in _refused(cleanup, "--listing", _A, "--accept")


@pytest.mark.parametrize("arguments", [("--accept",), ("--discard",), ("--listing", _A, "--accept"), ("--listing", _A, "--discard")])
def test_an_answer_needs_a_listing(cleanup: Cleanups, arguments: tuple[str, ...]) -> None:
    """Without a handle, or with one that has no listing, nothing is deleted."""
    message = f"the handle {_A} has no listing" if _A in arguments else "need the --listing handle"
    assert message in _refused(cleanup, *arguments)


def test_an_answer_is_one_of_two(cleanup: Cleanups) -> None:
    """Status 2 before any read."""
    run = cleanup.run("--listing", _A, "--accept", "--discard")
    assert (run.status, "--accept or --discard, not both" in run.err) == (REFUSED, True)


def test_an_empty_listing_can_be_accepted(cleanup: Cleanups) -> None:
    """A caller gets the same answers when there is nothing to delete."""
    cleanup.files.cleaner().delete(cleanup.files.cleaner().listing())
    assert _listed(cleanup, _A) == "0 engine files, 0 bytes in all\n"
    run = cleanup.run("--listing", _A, "--accept")
    assert (run.status, run.err) == (0, "deleted 0 engine files, 0 bytes in all\n")


def test_what_is_not_listed_is_named_beside_a_listing(cleanup: Cleanups) -> None:
    """The remembered listing holds the files alone."""
    (cleanup.files.path / handoff_name(BUILD)).write_bytes(b"@rem\r\n")
    run = cleanup.run("--listing", _A)
    assert (run.status, len(_paths(run.out))) == (0, 7)
    assert "its assignments cannot be read" in run.err
    assert b"assignments" not in (cleanup.files.path / listing_name(_A)).read_bytes()


@pytest.mark.parametrize("content", [b"{}", b"[]", b'{"schema": 2, "handles": {}}', b'{"schema": 1, "handles": []}'])
def test_an_unreadable_registry_proves_no_handle_unused(cleanup: Cleanups, content: bytes) -> None:
    """Every form with a handle is refused until a person looks at the file."""
    _listed(cleanup, _A)
    (cleanup.files.path / REGISTRY_NAME).write_bytes(content)
    for arguments in (("--listing", _B), ("--listing", _A, "--accept"), ("--listing", _A, "--discard")):
        assert "so no handle can be proved unused" in _refused(cleanup, *arguments)


def test_an_unreadable_listing_can_only_be_discarded(cleanup: Cleanups) -> None:
    """Nothing says what it showed."""
    (cleanup.files.path / listing_name(_A)).write_bytes(b"{")
    assert f"the listing of the handle {_A} cannot be read, so it can only be discarded" in _refused(cleanup, "--listing", _A, "--accept")
    assert cleanup.run("--listing", _A, "--discard").status == 0


def test_a_renamed_listing_is_refused(cleanup: Cleanups) -> None:
    """The record names its own handle."""
    _listed(cleanup, _A)
    (cleanup.files.path / listing_name(_A)).rename(cleanup.files.path / listing_name(_B))
    assert f"the listing of the handle {_B} is the one of another handle" in _refused(cleanup, "--listing", _B, "--accept")


@pytest.mark.parametrize(("retained", "status", "message"), [
    (True, REFUSED, "the operation lock is kept for the release or snapshot"), (False, FAILED, "another operation holds this project")])
def test_a_lock_that_is_not_free_refuses_a_handle(cleanup: Cleanups, *, retained: bool, status: int, message: str) -> None:
    """Nothing is remembered."""
    home = cleanup.files.home
    if retained:
        home.retained(OTHER_ID)
    else:
        home.lock().acquire()
    before = cleanup.files.names()
    run = cleanup.run("--listing", _A)
    assert (run.status, run.out, message in run.err, cleanup.files.names()) == (status, "", True, before)


def test_a_lock_that_cannot_be_released_does_not_hide_the_result(cleanup: Cleanups) -> None:
    """The deletion is reported; the lock belongs to a process that ends."""
    _listed(cleanup, _A)
    lock = cleanup.files.path / "a.release-operation.lock"
    cleanup.files.after = lambda _path: lock.unlink(missing_ok=True)
    run = cleanup.run("--listing", _A, "--accept")
    assert (run.status, run.err.startswith("deleted 7 engine files")) == (0, True)


# The shipped command.


def test_the_shipped_handler_reaches_the_command(git_sandbox: GitSandbox) -> None:
    """A project without an artifact home has nothing to delete, and none is made, even for an answer."""
    run = run_command(git_sandbox, ["cleanup"])
    assert (run.status, run.out, run.err) == (0, "0 engine files, 0 bytes in all\n", "")
    refused = run_command(git_sandbox, ["cleanup", "--listing", _A, "--accept"])
    assert (refused.status, f"the handle {_A} has no listing" in refused.err) == (FAILED, True)
    assert not (git_sandbox.home / "A/.reviews").exists()


def test_the_first_handle_prepares_the_artifact_home(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Even an empty listing binds its handle."""
    del lock_facts
    assert run_command(git_sandbox, ["cleanup", "--listing", _A]).status == 0
    assert {path.name for path in (git_sandbox.home / "A/.reviews").iterdir()} == {".gitignore", listing_name(_A)}


def test_the_command_only_warns_below_the_minimum(git_sandbox: GitSandbox) -> None:
    """It reads no declaration of the project."""
    world = separate_world(git_sandbox)
    world.tag("v1.1.0", world.commit("release"), local=True)
    (git_sandbox.home / "A/.release.ini").write_text("[tooling]\nminimum-version = 9.0.0\n[future]\nx = 1\n", encoding="utf-8")
    run = run_command(git_sandbox, ["cleanup"])
    assert (run.status, run.err.count("warning: "), "minimum-version = 9.0.0" in run.err) == (0, 1, True)


def test_the_shipped_boundaries_are_the_real_ones(capsys: pytest.CaptureFixture[str]) -> None:
    """Stdin, the file system and the process table; the listing goes to stdout at once."""
    ports = CleanupPorts()
    assert (ports.probe, ports.confirm, ports.remove, ports.clock) == (PRODUCTION.probe, confirm, remove_managed, PRODUCTION.clock)
    ports.show("listing\n")
    assert capsys.readouterr().out == "listing\n"
    assert replace(ports) == ports


# eof
