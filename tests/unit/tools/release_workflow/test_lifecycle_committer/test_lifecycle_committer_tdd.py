"""The commit of a transaction: exactly the planned bytes of its own paths, whatever else is staged or edited.

Step 9 of v0.14.0 build-release-lifecycle. The project is the released one of
the restoration tests, with its files written and nothing else done, so the
commit this makes must be the very one that project declares.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.git_write_simulation import FILE_MODE, MAIN
from tests.unit.tools.release_workflow.lifecycle_support import (
    CREATED,
    DELETED,
    ORIGINAL,
    ROOT,
    UNRELATED,
    VERSION,
    WRITTEN,
    ReleasedProject,
    released_project,
)
from tools.release_workflow.git_index import (
    IndexConflictError,
    IndexEntry,
    IndexUpdate,
)
from tools.release_workflow.git_objects import GitObjects
from tools.release_workflow.git_refs import RefRefusedError
from tools.release_workflow.lifecycle.committer import (
    CommitRequest,
    Committer,
    require_files,
)
from tools.release_workflow.lifecycle.record import IntentKind, IntentState, PathState
from tools.release_workflow.lifecycle.transaction import Transaction, TransactionError
from tools.release_workflow.managed_restoration import FileState

if TYPE_CHECKING:
    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

SUBJECT = "chore(release): set new 'v0.15.0'"
OTHER = IndexEntry(FILE_MODE, "9" * 40)


@pytest.fixture
def project(git_sandbox: GitSandbox, lock_facts: LockFacts) -> ReleasedProject:
    """A project whose files are written, with nothing committed and no index entry changed."""
    found = released_project(git_sandbox, lock_facts)
    for name, content in WRITTEN.items():
        found.write(name, content)
    return found


def _begin(project: ReleasedProject) -> Transaction:
    """Start the transaction whose record has no built index entry yet."""
    paths = tuple(owned if owned.planned.sha256 is None else replace(owned, planned=PathState(owned.planned.sha256, None, indexed=False))
                  for owned in project.record.paths)
    first = replace(project.record, paths=paths, intents=(), history=project.record.history[:1], owner=None, capability=None)
    return Transaction.begin(project.home.lock().acquire(), project.home.project.declaration, first, ports=project.ports())


def _committer(project: ReleasedProject, *, console: bool = False) -> Committer:
    """Return the committer on the simulated repository, with or without a console."""
    objects = project.simulation.objects(project.root)
    return Committer(project.access(), replace(objects, git=replace(objects.git, non_interactive=not console)))


def _request(project: ReleasedProject, *, sign: bool = False) -> CommitRequest:
    """Ask for the commit of the written files."""
    return CommitRequest(project.head, WRITTEN, SUBJECT, sign)


def _names(project: ReleasedProject) -> list[str]:
    """Return the names of the Git calls."""
    return [call[0] for call in project.simulation.facts.calls]


def test_the_commit_holds_the_owned_paths_alone(project: ReleasedProject) -> None:
    """Its tree, its only parent and its message are the declared ones; the branch and the index follow it."""
    transaction = _begin(project)
    assert _committer(project).commit(transaction, _request(project)) == project.commit
    made = project.simulation.facts.commits[project.commit]
    assert (made.parent, made.message, made.signed) == (project.head, f"{SUBJECT}\n", False)
    assert DELETED not in project.simulation.files_of(project.commit)
    assert project.simulation.facts.refs[MAIN] == project.commit
    assert project.simulation.index(project.root) == project.simulation.files_of(project.commit)


def test_each_write_is_an_intent_with_its_values(project: ReleasedProject) -> None:
    """The object, the branch and the entries, in that order; the built entries are on disk before the first of them."""
    transaction = _begin(project)
    commit = _committer(project).commit(transaction, _request(project))
    record = project.disk()
    made = project.simulation.facts.commits[commit]
    assert [(intent.kind, intent.element, intent.expected, intent.intended) for intent in record.intents] == [
        (IntentKind.COMMIT, made.tree, project.head, None), (IntentKind.BRANCH, MAIN, project.head, commit), (IntentKind.INDEX, "index", None, None)]
    assert {intent.state for intent in record.intents} == {IntentState.APPLIED}
    assert record.paths == project.record.paths
    assert [name for name in _names(project) if name != "index_entries"] == ["blob", "blob", "blob", "tree", "commit", "move", "index"]


def test_blobs_come_from_the_planned_bytes_through_the_filter_of_their_path(project: ReleasedProject) -> None:
    """As `git add` would store them."""
    project.simulation.facts.filters[ROOT] = lambda content: content.replace(b"0.15.0", b"filtered")
    commit = _committer(project).commit(_begin(project), _request(project))
    entry = project.simulation.files_of(commit)[ROOT]
    assert project.simulation.facts.blobs[entry.object_id] == b"# Changelog\n\n## vfiltered\n"
    assert project.simulation.index(project.root)[ROOT] == entry


def test_a_file_keeps_its_mode(project: ReleasedProject) -> None:
    """An executable version source stays one; a created file is a plain one."""
    first, *others = project.record.paths
    assert first.baseline.index is not None
    executable = replace(first.baseline.index, mode="100755")
    project.stage(VERSION, executable)
    project.record = replace(project.record, paths=(replace(first, baseline=replace(first.baseline, index=executable)), *others))
    files = project.simulation.files_of(_committer(project).commit(_begin(project), _request(project)))
    assert (files[VERSION].mode, files[CREATED].mode) == ("100755", FILE_MODE)


def test_unrelated_staged_work_stays_out_and_stays_staged(project: ReleasedProject) -> None:
    """A changed entry and a new one are the user's."""
    project.stage(UNRELATED, OTHER)
    project.stage("new.txt", OTHER)
    files = project.simulation.files_of(_committer(project).commit(_begin(project), _request(project)))
    before = project.simulation.files_of(project.head)
    assert "new.txt" not in files
    assert files[UNRELATED] == before[UNRELATED]
    assert {name: entry for name, entry in project.simulation.index(project.root).items() if entry == OTHER} == {UNRELATED: OTHER, "new.txt": OTHER}


@pytest.mark.parametrize(("name", "content"), [(VERSION, b"mine\n"), (CREATED, None), (DELETED, b"mine again\n")])
def test_a_file_changed_after_its_write_stops_the_commit(project: ReleasedProject, name: str, content: bytes | None) -> None:
    """It is named, and Git was asked nothing."""
    transaction = _begin(project)
    project.write(name, content)
    with pytest.raises(TransactionError, match=name):
        _committer(project).commit(transaction, _request(project))
    assert project.simulation.facts.calls == []
    assert transaction.record.intents == ()


def test_files_can_be_required_at_their_original_value(project: ReleasedProject) -> None:
    """The preparation asks this before its first write."""
    record = project.record
    with pytest.raises(TransactionError, match=r"version\.txt.*CHANGELOG\.old\.md"):
        require_files(record, project.home.project.declaration.project, FileState.BASELINE)
    for name, content in ORIGINAL.items():
        project.write(name, content)
    require_files(record, project.home.project.declaration.project, FileState.BASELINE)


def test_an_owned_entry_staged_by_someone_else_is_a_conflict(project: ReleasedProject) -> None:
    """No entry changes, the refusal is recorded, and the branch had already moved."""
    project.stage(ROOT, OTHER)
    before = project.simulation.index(project.root)
    transaction = _begin(project)
    with pytest.raises(IndexConflictError, match=ROOT):
        _committer(project).commit(transaction, _request(project))
    assert project.simulation.index(project.root) == before
    assert [intent.state for intent in transaction.record.intents] == [IntentState.APPLIED, IntentState.APPLIED, IntentState.PROVED_FAILED]


def test_a_branch_moved_since_the_plan_is_left_alone(project: ReleasedProject) -> None:
    """The index is not touched either."""
    theirs = project.user_commit(project.head)
    project.simulation.point(MAIN, theirs)
    before = project.simulation.index(project.root)
    with pytest.raises(RefRefusedError):
        _committer(project).commit(_begin(project), _request(project))
    assert (project.simulation.facts.refs[MAIN], project.simulation.index(project.root)) == (theirs, before)


@pytest.mark.parametrize(("console", "asked"), [(False, ["signed"]), (True, ["signed", "interactive"])])
def test_a_signature_may_prompt_only_in_a_console(project: ReleasedProject, *, console: bool, asked: list[str]) -> None:
    """The flags reach the object writer, which suppresses every prompt without `interactive`."""
    _committer(project, console=console).commit(_begin(project), _request(project, sign=True))
    call = next(call for call in project.simulation.facts.calls if call[0] == "commit")
    assert list(call[4:]) == asked


def test_production_binds_the_real_adapters(project: ReleasedProject) -> None:
    """On the root of the declared project."""
    git = project.simulation.git
    committer = Committer.of(project.home.project.declaration, git)
    assert committer.objects == GitObjects(git, project.root)
    assert committer.access.index == IndexUpdate(git, project.root)


# eof
