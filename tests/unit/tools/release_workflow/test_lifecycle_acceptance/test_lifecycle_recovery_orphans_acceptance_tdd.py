"""A release whose record is lost: what stays pending, what one answer frees, and what only a person settles.

Step 14 of v0.14.0 build-release-lifecycle, the rows of acceptance criterion AC6
without a readable record. The engine names every file that may belong to a
transaction, never moves or deletes one, and refuses the next release until a
person put the record back or archived the whole set.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.lifecycle_acceptance_support import (
    EXECUTION,
    INCOMPLETE,
    INVALID,
    World,
    awaiting,
)
from tests.unit.tools.release_workflow.lifecycle_support import (
    BUILD,
    ID,
    INVOCATION,
    OTHER_ID,
    TOKEN,
)
from tests.unit.tools.release_workflow.test_lifecycle_acceptance.acceptance_rows import (
    case,
    rows,
)
from tools.release_workflow.lifecycle.handoff import handoff_name
from tools.release_workflow.lifecycle.messages import ARCHIVE
from tools.release_workflow.lifecycle.preparation import TAG_MESSAGE
from tools.release_workflow.lifecycle.record import State
from tools.release_workflow.lifecycle.transaction import RECORD_NAME, directory_name
from tools.release_workflow.managed_evidence import (
    CHANGELOG_DOMAIN,
    STANDALONE,
    VERSION_DOMAIN,
)
from tools.release_workflow.operation_lock import LockState

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

_DIRECTORY = directory_name(ID)
_PREFIXES = (f"{_DIRECTORY}", CHANGELOG_DOMAIN.prefix, VERSION_DOMAIN.prefix)
_RESTORED = "release outcome: restored v0.15.0 (status 1)\n"


@pytest.fixture
def lost(git_sandbox: GitSandbox, lock_facts: LockFacts) -> World:
    """A release whose build has ended, whose lock is kept and whose record cannot be read."""
    found = awaiting(git_sandbox, lock_facts)
    found.end()
    _record(found).write_bytes(b"{ torn")
    return found


@pytest.fixture
def unlocked(lost: World) -> World:
    """The same, once a person removed the lock."""
    _lock(lost).unlink()
    return lost


def _record(found: World) -> Path:
    """Locate the record."""
    return found.home / _DIRECTORY / RECORD_NAME


def _lock(found: World) -> Path:
    """Locate the operation lock."""
    return found.release.lock().path


def _restore(found: World) -> None:
    """Put the record back, as from a verified backup."""
    _record(found).write_bytes(found.declared.record.encode())


def _only(found: World, *kept: str) -> None:
    """Remove every file of the artifact home but these ones, given by the beginning of their path."""
    for path in sorted(found.home.rglob("*"), reverse=True):
        name = path.relative_to(found.home).as_posix()
        if name == ".gitignore" or any(name.startswith(start) for start in kept):
            continue
        if path.is_dir():
            path.rmdir()
        else:
            path.unlink()


def _blocks(found: World) -> None:
    """Show that the next release and the next snapshot are refused, and that no attempt is answered for."""
    found.another_build()
    for command in (("pre", "rel"), ("snapshot", "0.16.0-SNAPSHOT")):
        assert "counts as pending" in found.refused(*command)
    answer = found.answer(INVOCATION)
    assert (answer["answer"], answer["pending_in_root"]) == ("uncertain", True)


# The lock kept for a lost record.


@rows("Lock retained by a handoff whose record is unreadable, `crel` in a console, answer yes")
def test_a_yes_removes_the_lock_alone(lost: World) -> None:
    """No restoration is claimed, the evidence stays and everything is still refused."""
    before, files = lost.release.state(), lost.files()
    lost.agree = lambda: True
    run = lost.run("recover")
    assert (run.status, len(lost.questions), lost.release.lock().state) == (INVALID, 1, LockState.ABSENT)
    assert ("was removed; nothing was restored" in run.err, "outcome" in run.err) == (True, False)
    assert (lost.release.state(), files - lost.files()) == (before, {"a.release-operation.lock"})
    lost.agree = None
    _blocks(lost)


@rows("Same, answer no")
def test_a_no_changes_nothing(lost: World) -> None:
    """The question alone was asked."""
    lost.agree = lambda: False
    assert lost.refused("recover") == "nothing was changed: the operation lock stays\n"
    assert len(lost.questions) == 1


@rows("Same, non-interactive")
def test_without_a_console_the_way_by_hand_is_given(lost: World) -> None:
    """The lock, the files and the archive are named."""
    message = lost.refused("recover")
    assert all(text in message for text in (str(_lock(lost)), ID, ARCHIVE, "nothing was changed: in a console, crel offers to remove this operation lock"))


@rows("Same, the lock record changed between the display and the confirmation")
def test_a_lock_that_changed_stays(lost: World) -> None:
    """Another process took it after the question."""
    def answer() -> bool:
        _lock(lost).write_bytes(_lock(lost).read_bytes().replace(b'"pid": ', b'"pid": 1'))
        return True

    lost.agree = answer
    run = lost.run("recover")
    assert (run.status, "the lock record changed since it was shown" in run.err) == (EXECUTION, True)
    assert lost.release.lock().state is LockState.RETAINED


@rows("Same, the record restored readable before the confirmation")
def test_a_record_that_came_back_is_recovered(lost: World) -> None:
    """The lock serves its release again."""
    def answer() -> bool:
        _restore(lost)
        return True

    lost.agree = answer
    run = lost.run("recover")
    assert (run.status, run.err, lost.original()) == (EXECUTION, _RESTORED, True)


# Files without a record.


@pytest.mark.parametrize("kept", [
    case("Record missing, the lock removed, only version evidence naming the id left by a curated release", (VERSION_DOMAIN.prefix,)),
    case("Record unreadable, `tag-message.txt` and both evidence directories naming the id, the lock removed", _PREFIXES),
    case("Record and transaction directory lost, a lone `a.release-handoff.<id>.bat` assigning `release_transaction`", (handoff_name(ID),)),
])
def test_what_names_a_lost_release_is_pending(unlocked: World, kept: tuple[str, ...]) -> None:
    """Each entry is named, nothing is moved or deleted, and no listing offers it."""
    _only(unlocked, *kept)
    entries = {path.name for path in unlocked.home.iterdir()} - {".gitignore"}
    message = unlocked.refused("recover")
    assert message.startswith("no readable record explains the files below, so they stay as they are")
    assert all(name in message for name in entries)
    assert f"to settle {ID} by hand:" in message
    assert unlocked.run("cleanup").out == "0 engine files, 0 bytes in all\n"
    _blocks(unlocked)


@rows("An `a.release-handoff.<id>.bat` whose assignments cannot be decoded")
def test_a_handoff_nobody_can_read_is_pending(unlocked: World) -> None:
    """Even under the name of an ordinary build: it is reported and never listed."""
    _only(unlocked)
    path = unlocked.home / handoff_name(BUILD)
    path.write_bytes(b"@rem\r\n")
    run = unlocked.run("cleanup")
    assert (run.status, run.out) == (0, "0 engine files, 0 bytes in all\n")
    assert f"{path}: may belong to the transaction {BUILD} and counts as pending: its assignments cannot be read" in run.err
    assert unlocked.answer()["pending_in_root"] is True


@rows("Same, a verified backup of the record restored, then `recover`")
def test_a_backup_of_the_record_gives_the_recovery_back(unlocked: World) -> None:
    """The lock is not needed, and nothing is pending afterwards."""
    _restore(unlocked)
    run = unlocked.run("recover")
    assert (run.status, run.err, unlocked.original()) == (EXECUTION, _RESTORED, True)
    assert unlocked.answer()["pending_in_root"] is False


@rows("Same, the restored record's evidence incomplete, one copy missing")
def test_a_backup_without_its_copies_is_a_conflict(unlocked: World) -> None:
    """The missing copy is named with what to do, and nothing is changed."""
    _restore(unlocked)
    copy = next(unlocked.home.glob(f"{CHANGELOG_DOMAIN.prefix}*")) / "original.3"
    copy.unlink()
    before = unlocked.release.state()
    run = unlocked.run("recover")
    assert (run.status, unlocked.release.state(), unlocked.record().state) == (INCOMPLETE, before, State.RESTORATION_INCOMPLETE)
    line, = (line for line in run.err.splitlines() if "its retained copy cannot be read" in line)
    assert (copy.as_posix() in line, "from a backup or from Git" in line) == (True, True)


@rows("An orphan set beside a readable finished transaction and standalone evidence of item 2")
def test_an_orphan_set_hides_nothing_else(unlocked: World) -> None:
    """The finished release is still listed, and the evidence of a standalone command is neither listed nor pending."""
    home = unlocked.declared.home
    home.record(State.VALIDATED, OTHER_ID)
    evidence = home.evidence(STANDALONE, suffix="9")
    run = unlocked.run("cleanup")
    assert [line.partition(": ")[0] for line in run.out.splitlines()[:-1]] == [str(home.path / directory_name(OTHER_ID) / RECORD_NAME)]
    assert (ID in run.err, OTHER_ID in run.err, evidence.name in run.err) == (True, False, False)


# The archive a person makes.


def _archive(found: World, identifier: str, names: Sequence[str]) -> dict[str, bytes]:
    """Move a whole set into its archive as the manual says, and return what its files held."""
    destination = found.home / ARCHIVE / f"20261219T100000-{identifier}"
    destination.mkdir(parents=True)
    held: dict[str, bytes] = {}
    for name in names:
        source = found.home / name
        held.update({f"{ARCHIVE}/{destination.name}/{path.relative_to(found.home).as_posix()}": path.read_bytes()
                     for path in (source, *source.rglob("*")) if path.is_file()})
        source.rename(destination / name)
    return held


def _inventory(found: World) -> dict[str, bytes]:
    """Read every file of the artifact home by its path."""
    return {name: (found.home / name).read_bytes() for name in found.files()}


def _names(found: World, *starts: str) -> list[str]:
    """Name the entries of the artifact home that begin so."""
    return sorted(path.name for path in found.home.iterdir() if path.name.startswith(starts))


@rows("The orphan set archived by hand, then `status`")
def test_an_archived_set_is_no_longer_pending(unlocked: World) -> None:
    """The engine sees nothing below the archive, and every other file is as it was."""
    unlocked.declared.home.record(State.VALIDATED, OTHER_ID)
    names, before = _names(unlocked, *_PREFIXES, handoff_name(ID)), _inventory(unlocked)
    moved = _archive(unlocked, ID, names)
    after = _inventory(unlocked)
    assert {name: content for name, content in before.items() if name.split("/")[0] not in names} == {
        name: content for name, content in after.items() if name not in moved}
    assert {name: after[name] for name in moved} == moved
    assert (unlocked.answer()["pending_in_root"], ARCHIVE in unlocked.run("cleanup").out) == (False, False)


@rows("Two orphan sets, one archived by hand")
def test_the_other_set_stays_pending(unlocked: World) -> None:
    """Only that one is named, by the refusals and by `recover`."""
    unlocked.declared.home.directory(OTHER_ID, {TAG_MESSAGE: b"text"})
    moved = _archive(unlocked, ID, _names(unlocked, *_PREFIXES, handoff_name(ID)))
    unlocked.another_build()
    for command in (("recover",), ("pre", "rel")):
        message = unlocked.refused(*command)
        assert (OTHER_ID in message, ID in message) == (True, False)
    assert unlocked.answer()["pending_in_root"] is True
    after = _inventory(unlocked)
    assert {name: after[name] for name in moved} == moved
    assert all(TOKEN not in name for name in after)


# eof
