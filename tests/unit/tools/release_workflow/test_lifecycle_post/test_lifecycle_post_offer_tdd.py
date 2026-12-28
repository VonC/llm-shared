"""What `post` does with the engine files of a release it validated.

Step 13 of v0.14.0 build-release-lifecycle (design section "Inventory, listing
and the counting line"; decisions Q04 and Q11). The build that ran the gate is
still alive in every case, as it is when `post` runs: it has read its handoff.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.lifecycle_support import ID, OTHER_ID, TAG
from tests.unit.tools.release_workflow.post_support import Posts, posts
from tools.release_workflow.inputs import ConfirmationError
from tools.release_workflow.lifecycle.record import State
from tools.release_workflow.lifecycle.transaction import directory_name
from tools.release_workflow.operation_lock import LockState

if TYPE_CHECKING:
    from pathlib import Path

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

_OUTCOME = "release outcome: validated v0.15.0 (status 0, gate status 0)\n"


@pytest.fixture
def release(git_sandbox: GitSandbox, lock_facts: LockFacts) -> Posts:
    """A release that awaits its gate, beside the finished one of another day."""
    found = posts(git_sandbox, lock_facts)
    found.project.home.handoff()
    found.project.home.record(State.RESTORED, OTHER_ID)
    return found


def _files(release: Posts) -> list[Path]:
    """Return the files of the artifact home, its ignore file and the operation lock apart."""
    home = release.project.home
    return [path for path in home.path.rglob("*") if path.is_file() and path not in (home.path / ".gitignore", home.view().path)]


def _own(release: Posts) -> list[Path]:
    """Return the files of this release, those of the other transaction apart."""
    return [path for path in _files(release) if OTHER_ID not in str(path)]


def test_a_yes_deletes_exactly_the_files_of_this_release(release: Posts) -> None:
    """The other transaction and the release itself stay, although the build is still alive."""
    release.answer = lambda: True
    own = _own(release)
    run = release.run("0")
    assert (run.status, run.err.startswith(f"{_OUTCOME}deleted {len(own)} engine files, ")) == (0, True)
    assert {path.name for path in release.project.home.path.iterdir()} == {".gitignore", directory_name(OTHER_ID)}
    assert TAG in release.project.simulation.facts.refs
    assert release.project.home.view().state is LockState.ABSENT


def test_the_question_names_each_file_of_this_release(release: Posts) -> None:
    """By its path, with the total size, and nothing of another transaction."""
    release.answer = lambda: False
    own = _own(release)
    release.run("0")
    question, = release.questions
    first, *lines, total, last = question.splitlines()
    assert (first, last) == (f"The release {ID} is validated. It left these engine files:", "Delete them?")
    assert {line.partition(": ")[0] for line in lines} == {str(path) for path in own}
    assert total.endswith(" bytes in all")


def test_a_no_keeps_every_file(release: Posts) -> None:
    """The release is complete, and `cleanup` offers the files again later."""
    release.answer = lambda: False
    before = set(_files(release))
    run = release.run("0")
    assert (run.status, run.err) == (0, f"{_OUTCOME}its engine files stay; cleanup offers them again once its build has ended\n")
    assert set(_files(release)) == before


@pytest.mark.parametrize("mode", ["no console", "handoff"])
def test_a_non_interactive_release_lists_what_it_left(release: Posts, mode: str) -> None:
    """Every path with the total size, no question and no deletion, whatever console the build has."""
    if mode == "handoff":
        release.answer = lambda: True
        release.environment["release_non_interactive"] = "1"
    run = release.run("0")
    lines = run.err.removeprefix(_OUTCOME).splitlines()
    own = _own(release)
    assert (run.status, release.questions) == (0, [])
    assert lines[0] == "the release left these engine files; cleanup can delete them once its build has ended:"
    assert sorted(line.partition(": ")[0] for line in lines[1:-1]) == sorted(map(str, own))
    assert lines[-1] == f"{len(own)} engine files, {sum(path.stat().st_size for path in own)} bytes in all"


def test_an_answer_that_cannot_be_read_changes_nothing_of_the_release(release: Posts) -> None:
    """A warning, the files kept, and status 0: the release is valid."""
    def answer() -> bool:
        message = "input ended"
        raise ConfirmationError(message)

    release.answer = answer
    run = release.run("0")
    assert (run.status, run.err) == (0, f"{_OUTCOME}warning: the engine files of {ID} stay: input ended\n")


def test_files_that_cannot_be_listed_are_named(release: Posts) -> None:
    """A handoff nobody can decode may belong to the release, so nothing is offered."""
    release.answer = lambda: True
    handoff = release.project.home.handoff()
    handoff.write_bytes(b"@rem\r\n")
    run = release.run("0")
    assert (run.status, release.questions) == (0, [])
    assert run.err.startswith(f"{_OUTCOME}{handoff}: may belong to the transaction {ID} and counts as pending: its assignments cannot be read")


def test_a_restored_release_keeps_its_files_without_a_word(release: Posts) -> None:
    """Its record and evidence need the go-ahead of `cleanup`."""
    release.answer = lambda: True
    before = set(_files(release))
    run = release.run("1")
    assert (run.status, release.questions, set(_files(release))) == (1, [], before)
    assert "engine files" not in run.err


# eof
