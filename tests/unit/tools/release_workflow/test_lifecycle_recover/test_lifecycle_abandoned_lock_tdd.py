"""An operation lock kept for a release whose record is lost, and the files that stay behind.

Step 7 of v0.14.0 build-release-lifecycle (design decisions Q22 and Q27). The
command never restores anything here. It can only remove that one lock, once a
person confirmed, and everything the transaction left still counts as pending.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.lifecycle_support import ID
from tests.unit.tools.release_workflow.recover_support import Recovery, recovery
from tools.release_workflow.lifecycle.pending import scan
from tools.release_workflow.lifecycle.record import State
from tools.release_workflow.lifecycle.transaction import RECORD_NAME, directory_name
from tools.release_workflow.operation_lock import LockState

if TYPE_CHECKING:
    from pathlib import Path

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

_REFUSED = 2


@pytest.fixture
def run(git_sandbox: GitSandbox, lock_facts: LockFacts) -> Recovery:
    """Declare a release that wrote everything, then lost its record while the lock is kept for it."""
    found = recovery(git_sandbox, lock_facts)
    found.project.release()
    found.project.save()
    _record(found).write_bytes(b"{ torn")
    return found


def _record(run: Recovery) -> Path:
    """Locate the record."""
    return run.project.home.path / directory_name(ID) / RECORD_NAME


def _home(run: Recovery) -> list[str]:
    """Name everything in the artifact home."""
    return sorted(path.relative_to(run.project.home.path).as_posix() for path in run.project.home.path.rglob("*"))


def test_a_confirmed_removal_frees_the_lock_and_nothing_else(run: Recovery) -> None:
    """The project and the evidence stay, no restoration is claimed, and the release is still pending."""
    run.answer = lambda: True
    before, files = run.project.state(), _home(run)
    status, messages = run.run()
    question, = run.questions
    assert str(run.project.home.view().path) in question
    assert f"is kept for {ID}" in question
    assert "does not prove that its gate ended" in question
    assert (status, run.project.home.view().state, run.project.state()) == (_REFUSED, LockState.ABSENT, before)
    assert _home(run) == [name for name in files if name != run.project.home.view().path.name]
    assert "was removed; nothing was restored" in messages
    assert "outcome" not in messages
    assert "original.* copies" in messages
    assert scan(run.project.home.project.declaration).blocked


def test_a_lock_that_was_the_only_trace_leaves_nothing_pending(run: Recovery) -> None:
    """The record, its directory and the evidence were already set aside."""
    for path in sorted(run.project.home.path.rglob("*"), reverse=True):
        if path.is_dir():
            path.rmdir()
        elif path != run.project.home.view().path and path.name != ".gitignore":
            path.unlink()
    run.answer = lambda: True
    status, messages = run.run()
    assert (status, "there is nothing to recover" in messages, run.project.home.view().state) == (0, True, LockState.ABSENT)


def test_a_refusal_changes_nothing(run: Recovery) -> None:
    """Any answer but yes."""
    run.answer = lambda: False
    before, view = _home(run), run.project.home.view()
    assert run.run() == (_REFUSED, "nothing was changed: the operation lock stays\n")
    assert (_home(run), run.project.home.view()) == (before, view)


@pytest.mark.parametrize("arguments", [(), ("--non-interactive",)])
def test_without_a_console_the_command_only_reports(run: Recovery, arguments: tuple[str, ...]) -> None:
    """The lock, the transaction, its files and the way out by hand are named."""
    if arguments:
        run.answer = lambda: True
    before, view = _home(run), run.project.home.view()
    status, messages = run.run(*arguments)
    assert (status, run.questions, _home(run), run.project.home.view()) == (_REFUSED, [], before, view)
    for text in (str(view.path), ID, "a.version-transition.", "a.changelog-transition.", RECORD_NAME, "a.release-archive", "git reflog"):
        assert text in messages


def test_a_lock_that_changed_meanwhile_stays(run: Recovery) -> None:
    """Another process took it after the question was shown."""
    def answer() -> bool:
        path = run.project.home.view().path
        path.write_bytes(path.read_bytes().replace(b'"pid": ', b'"pid": 1'))
        return True

    run.answer = answer
    status, messages = run.run()
    assert (status, "the lock record changed since it was shown" in messages) == (1, True)
    assert run.project.home.view().state is LockState.RETAINED


def test_a_record_restored_meanwhile_is_recovered_normally(run: Recovery) -> None:
    """The lock is not removed: the record gives it back, and the release is undone."""
    def answer() -> bool:
        _record(run).write_bytes(run.project.record.encode())
        return True

    run.answer = answer
    status, messages = run.run()
    assert (status, messages) == (1, "release outcome: restored v0.15.0 (status 1)\n")
    assert (run.project.disk().state, run.project.home.view().state, len(run.questions)) == (State.RESTORED, LockState.ABSENT, 1)


def test_files_without_a_record_and_without_a_lock_are_only_named(run: Recovery) -> None:
    """Nothing is asked, since no lock stands in the way."""
    run.project.home.view().path.unlink()
    run.answer = lambda: True
    before = _home(run)
    status, messages = run.run()
    assert (status, run.questions, _home(run)) == (_REFUSED, [], before)
    assert messages.startswith("no readable record explains the files below")
    assert f"to settle {ID} by hand:" in messages


def test_an_unreadable_lock_is_named_and_never_removed(run: Recovery) -> None:
    """Nobody knows whose it is."""
    lock = run.project.home.view().path
    lock.write_bytes(b"torn")
    run.answer = lambda: True
    status, messages = run.run()
    assert (status, run.questions, lock.read_bytes()) == (_REFUSED, [], b"torn")
    assert f"{lock}: may belong to an unknown transaction" in messages


# eof
