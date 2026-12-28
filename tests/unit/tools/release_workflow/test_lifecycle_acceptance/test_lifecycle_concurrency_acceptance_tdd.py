"""Runs that meet: two worktrees, two projects, two commands, and what `status` answers to each attempt.

Step 14 of v0.14.0 build-release-lifecycle, acceptance criteria AC7 and AC11.
The other run acts at the moment the test chooses, inside the mutex of the
repository or just before the operation lock, so each order is certain.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.acceptance_support import hold
from tests.unit.tools.release_workflow.git_test_support import copy_template
from tests.unit.tools.release_workflow.git_write_simulation import MAIN
from tests.unit.tools.release_workflow.lifecycle_acceptance_support import (
    EXECUTION,
    INCOMPLETE,
    INVALID,
    RELEASE_TAG,
    SNAPSHOT_TEXT,
    VERSION,
    World,
    awaiting,
    world,
)
from tests.unit.tools.release_workflow.lifecycle_support import (
    ID,
    INVOCATION,
    OWNER,
    Stopped,
    record_at,
)
from tests.unit.tools.release_workflow.minimum_support import UNVALIDATED
from tests.unit.tools.release_workflow.preflight_support import RELEASED_TAG
from tests.unit.tools.release_workflow.snapshot_support import Snapshots
from tests.unit.tools.release_workflow.test_lifecycle_acceptance.acceptance_rows import (
    case,
    rows,
)
from tools.release_workflow.lifecycle.record import State
from tools.release_workflow.lifecycle.transaction import RECORD_NAME, directory_name
from tools.release_workflow.operation_lock import LockState, OperationLock

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

_OTHER = "b3d5" * 8
_THEIRS = "refs/heads/develop"


@pytest.fixture
def project(git_sandbox: GitSandbox, lock_facts: LockFacts) -> World:
    """A project whose changelog a person writes."""
    return world(git_sandbox, lock_facts)


@pytest.fixture
def attempt(git_sandbox: GitSandbox, lock_facts: LockFacts) -> World:
    """A release that awaits its gate, started under an identifier."""
    return awaiting(git_sandbox, lock_facts, invocation=INVOCATION)


# Two worktrees of one repository.


@rows("`uver 0.15.0-SNAPSHOT` in a linked worktree while `brel` on `main` creates `v0.15.0`, both orders")
def test_a_tag_created_first_refuses_the_snapshot(project: World) -> None:
    """The tags are read again under the mutex, so the branch of the snapshot does not move."""
    snapshots = Snapshots(project.release)
    snapshots.at("0.14.1-SNAPSHOT -- Lantern")
    files, index, refs = project.release.state()
    project.release.in_mutex = lambda: snapshots.tag("v0.15.0", UNVALIDATED)
    run = project.run("snapshot", "0.15.0-SNAPSHOT")
    assert (run.status, "version 0.15.0 is reserved: tag v0.15.0 already names it" in run.err) == (EXECUTION, True)
    assert project.release.state() == (files, index, {**refs, RELEASE_TAG: project.simulation.facts.refs[RELEASE_TAG]})


@rows("`uver 0.15.0-SNAPSHOT` in a linked worktree while `brel` on `main` creates `v0.15.0`, both orders")
def test_a_snapshot_published_first_stops_no_release(project: World) -> None:
    """It moved another branch and made no tag, so the release goes on."""
    theirs = project.simulation.store_commit(replace(project.simulation.facts.commits[project.simulation.facts.refs[MAIN]],
                                                     parent=project.simulation.facts.refs[MAIN], message="chore(release): prepare for new '0.15.0-SNAPSHOT'\n"))
    project.release.in_mutex = lambda: project.simulation.point(_THEIRS, theirs)
    project.prepare("rel")
    assert project.simulation.facts.refs[_THEIRS] == theirs


# Two commands on one project.


@rows("A standalone `uc` after a crash left a pending record and a dead process owner")
@pytest.mark.parametrize("command", [("changelog",), ("versions", "set", "0.16.0-SNAPSHOT")])
def test_a_standalone_writer_after_a_crash_is_refused(git_sandbox: GitSandbox, lock_facts: LockFacts, command: tuple[str, ...]) -> None:
    """It takes the lock of the dead process, finds the release, writes nothing and gives the lock back."""
    found = world(git_sandbox, lock_facts, curated=False)

    def stop(_position: int) -> None:
        raise Stopped

    found.release.recorder.after = stop
    found.stops("pre", "rel")
    found.release.recorder.after = None
    assert found.release.lock().state is LockState.HELD
    before = found.release.state()
    run = found.run(*command)
    assert (run.status, run.out, found.release.state(), found.release.lock().state) == (INVALID, "", before, LockState.ABSENT)
    assert f"the release {found.record().transaction} of v0.15.0 is pending (preparing)" in run.err


@rows("Two projects release at once")
@pytest.mark.parametrize("names", [("one", "two"), ("two", "one")])
def test_two_projects_release_beside_each_other(git_template: GitSandbox, tmp_path: Path, lock_facts: LockFacts, names: tuple[str, str]) -> None:
    """Each has its own lock, record and handoff, and whichever gate ends first, its result says nothing of the other."""
    places = [tmp_path / name for name in sorted(names)]
    released = {place.name: awaiting(copy_template(git_template, place), lock_facts) for place in places}
    first, second = (released[name] for name in names)
    other, files = second.release.state(), second.files()
    assert first.home != second.home
    assert (first.gate(0).status, first.stage(), first.release.lock().state) == (0, "validated", LockState.ABSENT)
    assert (second.release.state(), second.files(), second.release.lock().state) == (other, files, LockState.RETAINED)


@rows("Handoff with a title holding `%PATH%`")
def test_a_title_reaches_the_handoff_unchanged(project: World) -> None:
    """The batch file that reads it back is a native check."""
    title = 'Say "50% & !more!" %PATH% ^up'
    Snapshots(project.release).at(f"0.15.0-SNAPSHOT -- {title}")
    project.prepare()
    assert project.handoff is not None
    assert project.handoff.title == title


# What `status` answers.


def _validated(found: World) -> None:
    """Give a green result."""
    assert found.gate(0).status == 0


def _restored(found: World) -> None:
    """Give a red result."""
    assert found.gate(2).status == EXECUTION


def _incomplete(found: World) -> None:
    """Give a red result while a file cannot be put back."""
    found.release.recorder.fail_at = 0
    assert found.gate(1).status == INCOMPLETE


def _unvalidated(found: World) -> None:
    """Give a green result after an edit of `version.txt`."""
    (found.root / VERSION).write_bytes(b"mine\n")
    assert found.gate(0).status == EXECUTION


def _unresolved(found: World) -> None:
    """Give a green result under a tag somebody replaced."""
    found.simulation.point(RELEASE_TAG, found.simulation.facts.refs[MAIN])
    assert found.gate(0).status == EXECUTION


@rows("Each outcome of the status table, its record present and readable")
@pytest.mark.parametrize(("settle", "outcome", "status", "raw"), [
    (_validated, "validated", 0, 0), (_restored, "restored", 1, 2), (_incomplete, "incomplete", 3, 1),
    (_unvalidated, "unvalidated", 1, 0), (_unresolved, "unresolved", 1, 0)])
def test_an_attempt_finds_its_outcome(attempt: World, settle: Callable[[World], None], outcome: str, status: int, raw: int) -> None:
    """The normalized status, and the raw one of the gate in its own field."""
    settle(attempt)
    answer = attempt.answer(INVOCATION)
    assert [answer[name] for name in ("answer", "transaction", "outcome", "status", "gate_status")] == ["found", ID, outcome, status, raw]


@rows("Each outcome of the status table, its record present and readable")
def test_a_snapshot_finds_its_outcome(project: World) -> None:
    """It has no gate."""
    assert project.run("snapshot", "0.16.0-SNAPSHOT", "--invocation", INVOCATION).status == 0
    answer = project.answer(INVOCATION)
    assert [answer[name] for name in ("answer", "kind", "outcome", "status", "gate_status")] == ["found", "snapshot", "committed", 0, None]


@rows("Invocation A refused while invocation B validates a release")
def test_the_success_of_another_attempt_is_not_reported(attempt: World) -> None:
    """The refused one gets `none`."""
    attempt.another_build()
    assert attempt.run("pre", "rel", "--invocation", _OTHER).status == INVALID
    attempt.build.ancestors = (replace(attempt.build.ancestors[0], identity=OWNER),)
    _validated(attempt)
    answer = attempt.answer(_OTHER)
    assert [answer[name] for name in ("answer", "transaction", "outcome", "status")] == ["none", None, None, None]


def _admission(found: World) -> Path:
    """Name the admission file of an attempt."""
    return found.home / "a.admission.4f1c.txt"


def _attempt(found: World, invocation: str = INVOCATION) -> tuple[str, ...]:
    """Return the words of a release under an identifier, with its admission file."""
    return "pre", "rel", "--invocation", invocation, "--admission-file", str(_admission(found))


@rows("Invocation refused in preflight")
def test_a_refused_preflight_leaves_no_trace(project: World) -> None:
    """No artifact home is made, and there is nothing to report."""
    (project.root / VERSION).write_bytes(SNAPSHOT_TEXT + b"more\n")
    project.refused(*_attempt(project))
    assert (project.home.exists(), project.answer(INVOCATION)["answer"]) == (False, "none")


@rows("Admitted attempt")
def test_an_admitted_attempt_owns_its_outcome(project: World) -> None:
    """The admission file and `status` name the same transaction."""
    project.prepare(*_attempt(project)[1:])
    answer = project.answer(INVOCATION)
    assert (answer["answer"], f"{answer['transaction']}\n") == ("found", _admission(project).read_text(encoding="ascii"))


@rows("A refused attempt reusing the identifier of an earlier validated release")
def test_an_identifier_serves_once(project: World) -> None:
    """The record of the earlier release keeps it."""
    _finished(project)
    assert f"the invocation identifier {INVOCATION} already belongs to {ID}" in project.refused(*_attempt(project))
    assert project.answer(INVOCATION)["answer"] == "found"


def _finished(found: World) -> None:
    """Declare the validated release of another attempt with the same identifier."""
    directory = found.home / directory_name(ID)
    directory.mkdir(parents=True, exist_ok=True)
    (found.home / ".gitignore").write_bytes(b"*\n")
    (directory / RECORD_NAME).write_bytes(replace(record_at(found.root, State.VALIDATED), invocation=INVOCATION).encode())


@rows("Two attempts racing with one identifier, both having seen `none`")
def test_a_lost_race_admits_nobody(project: World, monkeypatch: pytest.MonkeyPatch) -> None:
    """The other one finished just before the lock: this one writes no record and gets no admission file."""
    acquire = OperationLock.acquire

    def overtaken(lock: OperationLock) -> OperationLock:
        _finished(project)
        return acquire(lock)

    assert project.answer(INVOCATION)["answer"] == "none"
    before = project.release.state()
    monkeypatch.setattr(OperationLock, "acquire", overtaken)
    run = project.run(*_attempt(project))
    assert (run.status, f"already belongs to {ID}" in run.err, project.release.writes.versions) == (INVALID, True, [])
    assert (_admission(project).exists(), project.release.state()) == (False, before)


@rows("Lock contention or a refusal, both with status 1 or 2")
@pytest.mark.parametrize("contention", [True, False])
def test_a_refused_attempt_gets_no_admission(project: World, *, contention: bool) -> None:
    """Whatever its status."""
    if contention:
        hold(project.root, project.release.facts, OWNER.pid)
    else:
        project.simulation.point(RELEASE_TAG, project.simulation.facts.refs[RELEASED_TAG])
    project.refused(*_attempt(project), status=EXECUTION if contention else INVALID)
    assert (_admission(project).exists(), project.answer(INVOCATION)["transaction"]) == (False, None)


def _torn(found: World) -> None:
    """Leave a record nobody can read."""
    (found.home / directory_name(ID) / RECORD_NAME).write_bytes(b"{ torn")


def _lost(found: World) -> None:
    """Leave the lock alone."""
    lock = found.release.lock().path
    for path in sorted(found.home.rglob("*"), reverse=True):
        if path.is_dir():
            path.rmdir()
        elif path not in (lock, found.home / ".gitignore"):
            path.unlink()


@pytest.mark.parametrize("leave", [
    case("`status --invocation <id>` answers `uncertain` before the build", _torn),
    case("No readable record holds the identifier, but an unreadable record or a retained lock", _torn),
    case("No readable record holds the identifier, but an unreadable record or a retained lock", _lost),
])
def test_what_cannot_be_read_is_uncertain(attempt: World, leave: Callable[[World], None]) -> None:
    """Whoever asks, it may be theirs, and the project is not clear."""
    leave(attempt)
    for invocation in (INVOCATION, _OTHER):
        answer = attempt.answer(invocation)
        assert (answer["answer"], answer["transaction"], answer["pending_in_root"]) == ("uncertain", None, True)


@rows("Identifier with an uppercase letter")
@pytest.mark.parametrize("command", [("status",), ("pre", "rel")])
def test_an_identifier_has_one_form(project: World, command: tuple[str, ...]) -> None:
    """Status 2, and nothing is read or written."""
    assert f"Invalid --invocation {INVOCATION.upper()!r}" in project.refused(*command, "--invocation", INVOCATION.upper())


@rows("Build status 0, then `status --invocation <id>` answers `none` after a cleanup elsewhere")
def test_a_deleted_record_is_a_missing_proof(attempt: World) -> None:
    """The release is still valid, and the report claims nothing."""
    assert attempt.handoff is not None
    attempt.handoff = replace(attempt.handoff, non_interactive=False)
    attempt.agree = lambda: True
    _validated(attempt)
    answer = attempt.answer(INVOCATION)
    assert ([answer[name] for name in ("answer", "outcome", "status")], attempt.stage()) == (["none", None, None], "validated")


# eof
