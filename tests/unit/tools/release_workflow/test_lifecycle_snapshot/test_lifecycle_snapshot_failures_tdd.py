"""A snapshot that stops: at every write, at its commit, for a tag made meanwhile, or by an interruption.

Step 12 of v0.14.0 build-release-lifecycle. A failure is undone at once, like that
of a release: the files, the index and the refs are what they were, status 1. What
cannot be undone keeps the record and its lock, status 3.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.acceptance_support import hold
from tests.unit.tools.release_workflow.git_write_simulation import FILE_MODE, MAIN
from tests.unit.tools.release_workflow.lifecycle_support import OWNER
from tests.unit.tools.release_workflow.minimum_support import UNVALIDATED, VALID
from tests.unit.tools.release_workflow.preparation_support import PACKAGE
from tests.unit.tools.release_workflow.snapshot_support import (
    VERSION,
    Snapshots,
    snapshots,
)
from tools.release_workflow.git import GitPolicyError
from tools.release_workflow.git_index import IndexEntry
from tools.release_workflow.git_queries import SigningReadiness
from tools.release_workflow.lifecycle.record import IntentState, State
from tools.release_workflow.operation_lock import LockState

if TYPE_CHECKING:
    from collections.abc import Callable

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow.lifecycle.record import TransactionRecord
    from tools.release_workflow.results import OperationResult

RESTORED, INVALID, INCOMPLETE = 1, 2, 3
NEXT = "0.16.0-SNAPSHOT"
NPM_INI = b"[changelog]\nmode = curated\n[source:npm]\nform = snapshot\n"
# The first record; the version domain planned, attempted and applied, then its evidence; the built entries; the same three
# states for the commit, the branch and the index; and the end.
RECORD_WRITES = 16
GIT_WRITES = ("blob", "tree", "commit", "move", "index")


@pytest.fixture
def project(git_sandbox: GitSandbox, lock_facts: LockFacts) -> Snapshots:
    """A project with two version sources, given a new title and new notes."""
    found = snapshots(git_sandbox, lock_facts)
    found.release.project.commit({"package.json": PACKAGE, ".release.ini": NPM_INI})
    found.payload = "Next\n\n- one\n"
    return found


def _restored(project: Snapshots, before: object, result: OperationResult) -> None:
    """Require the project as it was, a finished record, a free lock and the normalized status."""
    assert (result.status, result.data) == (RESTORED, ""), result.diagnostics
    assert result.diagnostics[-1] == "snapshot outcome: restored 0.16.0-SNAPSHOT (status 1)"
    assert project.release.state() == before
    assert (project.release.disk().state, project.release.lock().state) == (State.RESTORED, LockState.ABSENT)


def test_the_boundaries_below_are_all_of_them(project: Snapshots) -> None:
    """A run without a failure crosses exactly this many writes of each kind."""
    project.committed(NEXT)
    assert project.release.recorder.events == [("write", "package.json"), ("write", VERSION)]
    assert len(project.release.writes.versions) == RECORD_WRITES
    assert [name for name in project.names() if name in GIT_WRITES] == ["blob", "blob", "tree", "commit", "move", "index"]


@pytest.mark.parametrize(("position", "name"), [(0, "package.json"), (1, VERSION)])
def test_a_source_that_cannot_be_written(project: Snapshots, position: int, name: str) -> None:
    """The first one, or `version.txt` once the first is written: its version and its text go back together."""
    before = project.release.state()
    project.release.recorder.fail_at = position
    result = project.run(NEXT)
    assert f"injected failure at write {name}" in "\n".join(result.diagnostics)
    _restored(project, before, result)


@pytest.mark.parametrize("state", ["writing", "complete"])
def test_evidence_that_cannot_be_written(project: Snapshots, state: str) -> None:
    """Before the first file, or once both are in place."""
    before = project.release.state()
    project.release.recorder.fail_evidence = lambda name, content: name == "manifest.json" and f'"{state}"'.encode() in (content or b"")
    _restored(project, before, project.run(NEXT))


@pytest.mark.parametrize("number", range(2, RECORD_WRITES + 1))
def test_a_record_that_cannot_be_written(project: Snapshots, number: int) -> None:
    """Each version after the first, the finished one included."""
    before = project.release.state()
    project.release.writes.fail_at = number
    _restored(project, before, project.run(NEXT))


def test_a_first_record_that_cannot_be_written_starts_nothing(project: Snapshots) -> None:
    """Nothing is written, and the lock is free for the next attempt."""
    before = project.release.state()
    project.release.writes.fail_at = 1
    result = project.run(NEXT)
    assert (result.status, result.diagnostics[-1]) == (RESTORED, "snapshot failed: injected failure of the record")
    assert (project.release.state(), project.release.lock().state) == (before, LockState.ABSENT)


@pytest.mark.parametrize("applied", [False, True])
@pytest.mark.parametrize("operation", GIT_WRITES)
def test_a_git_write_that_fails(project: Snapshots, operation: str, *, applied: bool) -> None:
    """Refused, or reported as failed once its effect is in place."""
    before = project.release.state()
    project.simulation.fail(operation, OSError(f"injected failure of {operation}"), applied=applied)
    result = project.run(NEXT)
    assert f"the snapshot stopped: injected failure of {operation}" in result.diagnostics
    _restored(project, before, result)


def test_a_signature_that_fails_is_undone(project: Snapshots) -> None:
    """A key that looked ready may still refuse."""
    before = project.release.state()
    project.simulation.facts.signing = SigningReadiness(required=True)
    project.simulation.fail("commit", GitPolicyError("gpg failed to sign the data"))
    _restored(project, before, project.run(NEXT))


@pytest.mark.parametrize(("name", "kind", "message"), [
    ("v0.16.0", UNVALIDATED, "version 0.16.0 is reserved: tag v0.16.0 already names it"),
    ("0.16.0", UNVALIDATED, "version 0.16.0 is reserved: tag 0.16.0 already names it"),
    ("v0.15.7", VALID, "the tags changed while the snapshot was prepared: 0.16.0-SNAPSHOT now gives 0.16.0-SNAPSHOT after v0.15.7, not 0.16.0-SNAPSHOT after v0.14.0"),
    ("v0.17.0", VALID, "0.16.0-SNAPSHOT is not higher than the release 0.17.0"),
])
def test_a_tag_made_before_the_mutex_stops_the_commit(project: Snapshots, name: str, kind: str, message: str) -> None:
    """Another worktree reserved the version, or released: the branch does not move, and that tag stays."""
    files, index, refs = project.release.state()
    project.release.in_mutex = lambda: project.tag(name, kind)
    result = project.run(NEXT)
    made = project.simulation.facts.refs[f"refs/tags/{name}"]
    assert f"the snapshot stopped: {message}" in "\n".join(result.diagnostics)
    _restored(project, (files, index, {**refs, f"refs/tags/{name}": made}), result)


def test_an_unvalidated_tag_of_another_version_changes_nothing(project: Snapshots) -> None:
    """Only the target and the release it counts from matter."""
    project.release.in_mutex = lambda: project.tag("v0.18.0", UNVALIDATED)
    assert project.committed(NEXT) == "0.16.0-SNAPSHOT"


def test_a_repository_that_stays_busy_undoes_the_snapshot(project: Snapshots) -> None:
    """The mutex was not obtained, so the branch did not move."""
    before = project.release.state()
    project.release.busy = True
    result = project.run(NEXT)
    assert "another release operation still holds the repository" in "\n".join(result.diagnostics)
    _restored(project, before, result)


def test_a_release_under_way_refuses_a_snapshot(project: Snapshots) -> None:
    """Status 2 naming it, and it keeps its lock."""
    project.release.begin()
    project.release.writes.versions.clear()
    assert "is pending (preparing)" in project.refused(NEXT, status=INVALID)
    assert project.release.lock().state is LockState.HELD


def test_another_operation_holding_the_project_is_contention(project: Snapshots) -> None:
    """Status 1 with nothing written, and the other keeps its lock."""
    hold(project.root, project.release.facts, OWNER.pid)
    assert "another operation holds this project, so nothing is written" in project.refused(NEXT, status=RESTORED)
    assert project.release.lock().state is LockState.HELD


def _when_started(project: Snapshots, change: Callable[[], None]) -> None:
    """Change the project once the versions are marked started."""

    def after(record: TransactionRecord) -> None:
        if record.intents and record.intents[-1].state is IntentState.POSSIBLY_APPLIED and len(record.intents) == 1:
            change()

    project.release.writes.after = after


def _edit(project: Snapshots) -> None:
    """Write another `version.txt`."""
    (project.root / VERSION).write_bytes(b"mine\n")


def test_a_source_edited_after_the_plan_is_left_to_its_author(project: Snapshots) -> None:
    """It is never written, and nothing is committed."""
    files, index, refs = project.release.state()
    _when_started(project, lambda: _edit(project))
    result = project.run(NEXT)
    assert VERSION in result.diagnostics[-3]
    _restored(project, ({**files, VERSION: b"mine\n"}, index, refs), result)


def test_a_file_edited_after_its_write_is_a_conflict(project: Snapshots) -> None:
    """The edit stays, status 3, and the record waits for `recover` with its lock."""

    def edit(position: int) -> None:
        if position == 1:
            _edit(project)

    project.release.recorder.after = edit
    result = project.run(NEXT)
    record, lock = project.release.disk(), project.release.lock()
    assert result.status == INCOMPLETE
    assert "snapshot outcome: incomplete 0.16.0-SNAPSHOT (status 3)" in result.diagnostics
    assert result.diagnostics[-1] == f"the snapshot {record.transaction} is not finished; recover it with crel"
    assert (record.state, lock.state, lock.handoff) == (State.RESTORATION_INCOMPLETE, LockState.RETAINED, record.transaction)
    assert project.text == b"mine\n"


def test_an_owned_entry_staged_meanwhile_is_left_to_its_author(project: Snapshots) -> None:
    """The branch goes back, and the staged entry stays."""
    files, index, refs = project.release.state()
    staged = {**index, VERSION: IndexEntry(FILE_MODE, "9" * 40)}
    _when_started(project, lambda: project.simulation.stage(project.root, staged))
    result = project.run(NEXT)
    assert project.simulation.facts.refs[MAIN] == refs[MAIN]
    _restored(project, (files, staged, refs), result)


def test_an_interruption_leaves_the_record_to_recover(project: Snapshots) -> None:
    """Nothing is undone by a process being stopped: the report names the snapshot and the command."""
    project.simulation.fail("commit", KeyboardInterrupt())
    result = project.run(NEXT)
    record = project.release.disk()
    assert (result.status, record.state) == (RESTORED, State.PREPARING)
    assert result.diagnostics[-1] == f"the snapshot {record.transaction} was interrupted and is not finished; recover it with crel"


# eof
