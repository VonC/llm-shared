"""A whole restoration: its order, what stops it, and what a second one does.

Step 7 of v0.14.0 build-release-lifecycle (design section "Conflict checks per
owned element"). The release wrote everything. A failure is injected at each
step: the later ones never run, the record keeps every step's intent, and a new
restoration finishes the work.
"""

from __future__ import annotations

import subprocess
from dataclasses import replace
from typing import TYPE_CHECKING, ClassVar

import pytest

from tests.unit.tools.release_workflow.git_write_simulation import MAIN
from tests.unit.tools.release_workflow.lifecycle_support import (
    CREATED,
    DELETED,
    ORIGINAL,
    ROOT,
    TAG,
    UNRELATED,
    VERSION,
    WRITTEN,
    ReleasedProject,
    released_project,
)
from tools.release_workflow.git import GitCommandError
from tools.release_workflow.git_index import IndexUpdate
from tools.release_workflow.git_queries import GitQueries
from tools.release_workflow.git_refs import GitRefs
from tools.release_workflow.lifecycle.record import (
    Intent,
    IntentKind,
    IntentState,
    Kind,
    Outcome,
    OwnedPath,
    PathState,
    RecordError,
    State,
    Target,
    TransactionRecord,
)
from tools.release_workflow.lifecycle.restoration import (
    ProjectAccess,
    classify,
    restore,
)
from tools.release_workflow.managed_files import ManagedWriteError
from tools.release_workflow.managed_transition import DEFAULT_PORTS
from tools.release_workflow.repository_mutex import repository_mutex

if TYPE_CHECKING:
    from collections.abc import Iterator

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow.managed_files import ManagedTarget

_MANY = 30
_RESTORE = (IntentKind.RESTORE_TAG, IntentKind.RESTORE_BRANCH, IntentKind.RESTORE_FILE, IntentKind.RESTORE_INDEX)


def _git_failure() -> GitCommandError:
    """Return a Git call that ended without saying whether it wrote."""
    return GitCommandError(subprocess.CompletedProcess(["git"], 3, "", "injected Git failure"))


@pytest.fixture
def project(git_sandbox: GitSandbox, lock_facts: LockFacts) -> ReleasedProject:
    """Declare a project at its original state, whose release could write everything."""
    return released_project(git_sandbox, lock_facts)


@pytest.fixture
def original(project: ReleasedProject) -> object:
    """Read the original state, then let the release write everything and keep its lock."""
    before = project.state()
    project.release()
    project.save()
    return before


def _steps(project: ReleasedProject) -> list[tuple[IntentKind, str, IntentState]]:
    """Return the restoration steps the record on disk holds."""
    return [(intent.kind, intent.element, intent.state) for intent in project.disk().intents if intent.kind in _RESTORE]


def test_everything_the_release_wrote_is_undone_in_order(project: ReleasedProject, original: object) -> None:
    """Tag and branch under the repository mutex, then the files in reverse, then the index; unrelated work stays."""
    project.write(UNRELATED, b"edited meanwhile\n")
    restoration = project.restore(project.resume())
    refs, index, files = project.state()
    assert (refs, index, {**files, UNRELATED: b"mine\n"}) == original
    assert files[UNRELATED] == b"edited meanwhile\n"
    assert (restoration.outcome, restoration.describe(), project.disk().state) == (Outcome.RESTORED, (), State.RESTORED)
    applied = IntentState.APPLIED
    assert _steps(project) == [
        (IntentKind.RESTORE_TAG, TAG, applied), (IntentKind.RESTORE_BRANCH, MAIN, applied),
        *((IntentKind.RESTORE_FILE, name, applied) for name in (DELETED, ROOT, CREATED, VERSION)), (IntentKind.RESTORE_INDEX, "index", applied)]
    writes = [call[0] for call in project.simulation.facts.calls if call[0] in {"mutex", "delete", "move", "released", "index"}]
    assert writes == ["mutex", "delete", "move", "released", "index"]


def test_a_second_restoration_changes_nothing(project: ReleasedProject, original: object) -> None:
    """Every element is at its original value, so no step, no mutex and no write."""
    first = project.resume()
    project.restore(first)
    project.simulation.facts.calls.clear()
    events = len(project.recorder.events)
    assessment = project.assess()
    assert (assessment.restore, assessment.conflicts, assessment.foreign, assessment.settled) == ((), (), (), True)
    assert len(assessment.at_baseline) == 2 + 2 * len(ORIGINAL)
    assert (project.state(), len(project.recorder.events)) == (original, events)
    assert ("mutex",) not in project.simulation.facts.calls


@pytest.mark.parametrize("applied", [False, True])
@pytest.mark.parametrize(("operation", "position"), [("delete", 0), ("move", 1), ("index", 6)])
def test_a_git_failure_stops_every_later_step(project: ReleasedProject, original: object, operation: str, position: int, *, applied: bool) -> None:
    """Its intent stays possibly applied, whatever Git did, and a new restoration finishes from what it finds."""
    project.simulation.fail(operation, _git_failure(), applied=applied)
    transaction = project.resume()
    restoration = project.restore(transaction)
    finished = operation == "index" and applied
    assert restoration.outcome is (Outcome.RESTORED if finished else Outcome.INCOMPLETE)
    assert restoration.describe()[0].startswith("the restoration stopped: ")
    assert "injected Git failure" in restoration.describe()[0]
    assert [state for _, _, state in _steps(project)] == [IntentState.APPLIED] * position + [IntentState.POSSIBLY_APPLIED]
    if not finished:
        assert project.disk().state is State.RESTORATION_INCOMPLETE
        assert project.restore(transaction).outcome is Outcome.RESTORED
    assert project.state() == original


@pytest.mark.parametrize("position", range(4))
def test_a_file_failure_stops_every_later_step(project: ReleasedProject, original: object, position: int) -> None:
    """The report names each file that is not back with its retained copy, and the entries, which come last."""
    project.recorder.fail_at = position
    transaction = project.resume()
    restoration = project.restore(transaction)
    lines = restoration.describe()
    remaining = (DELETED, ROOT, CREATED, VERSION)[position:]
    assert restoration.outcome is Outcome.INCOMPLETE
    assert [line for line in lines if line.startswith("not restored: ") and "retained at" in line] == [
        line for line in lines if any(f"{project.root / name}: still" in line for name in remaining if ORIGINAL[name] is not None)]
    assert sum(line.startswith("not restored: ") for line in lines) == len(remaining) + 1
    assert any(line.startswith("not restored: index entries") for line in lines)
    assert any(line.startswith("at its original value: ") and TAG in line for line in lines)
    project.recorder.fail_at = None
    assert project.restore(transaction).outcome is Outcome.RESTORED
    assert project.state() == original


def test_a_file_edited_before_its_own_step_keeps_the_edit(project: ReleasedProject, original: object) -> None:
    """The steps before it stay done, the later ones never run, and nothing is written over the edit."""
    edited = b"# My own changelog\n"

    def edit(position: int) -> None:
        if position == 0:
            project.write(ROOT, edited)

    project.recorder.after = edit
    transaction = project.resume()
    restoration = project.restore(transaction)
    refs, index, files = project.state()
    assert (restoration.outcome, refs) == (Outcome.INCOMPLETE, {MAIN: project.head})
    assert files == {**WRITTEN, DELETED: ORIGINAL[DELETED], ROOT: edited, UNRELATED: b"mine\n"}
    assert VERSION in index
    conflict, = (line for line in restoration.describe() if line.startswith("conflict: "))
    assert "copy /y" in conflict
    assert _steps(project)[-1] == (IntentKind.RESTORE_FILE, ROOT, IntentState.PROVED_FAILED)
    project.write(ROOT, ORIGINAL[ROOT])
    assert project.restore(transaction).outcome is Outcome.RESTORED
    assert project.state() == original


@pytest.mark.usefixtures("original")
def test_a_detached_head_is_a_conflict(project: ReleasedProject) -> None:
    """The index and the files belong to what HEAD names, so nothing is touched."""
    project.simulation.detach(project.root)
    found = project.state()
    restoration = project.restore(project.resume())
    assert (restoration.outcome, restoration.started, project.state()) == (Outcome.INCOMPLETE, False, found)
    line, = (line for line in restoration.describe() if line.startswith("conflict: HEAD: it is not attached to the branch"))
    assert line.endswith("(expected refs/heads/main, found a detached commit); return to it with: git switch main, then type crel again")
    assert _steps(project) == []


@pytest.mark.usefixtures("original")
def test_another_branch_is_a_conflict_even_at_the_same_commit(project: ReleasedProject) -> None:
    """A switch keeps the files and still changes what the index belongs to."""
    view = replace(project.access().observe(project.record), head="refs/heads/other")
    conflict, = classify(project.record, view).conflicts
    assert (conflict.element, conflict.found) == ("HEAD", "refs/heads/other")


def test_a_leftover_index_lock_stops_before_any_change(project: ReleasedProject, original: object) -> None:
    """It is named with its remedy and never deleted; once a person removed it, everything comes back."""
    lock = project.root / ".git" / "index.lock"
    lock.write_bytes(b"")
    found = project.state()
    transaction = project.resume()
    restoration = project.restore(transaction)
    assert (restoration.outcome, restoration.started, project.state()) == (Outcome.INCOMPLETE, False, found)
    line, = (line for line in restoration.describe() if line.startswith("conflict: "))
    assert f"check that no Git process works in this repository, delete {lock}, then type crel again" in line
    assert lock.exists()
    lock.unlink()
    assert project.restore(transaction).outcome is Outcome.RESTORED
    assert project.state() == original


def test_an_index_lock_that_appears_late_stops_at_the_index(project: ReleasedProject, original: object) -> None:
    """The refusal proves that no entry changed."""
    lock = project.root / ".git" / "index.lock"

    def leave(position: int) -> None:
        if position == len(ORIGINAL) - 1:
            lock.write_bytes(b"")

    project.recorder.after = leave
    transaction = project.resume()
    restoration = project.restore(transaction)
    assert restoration.outcome is Outcome.INCOMPLETE
    assert _steps(project)[-1] == (IntentKind.RESTORE_INDEX, "index", IntentState.PROVED_FAILED)
    lock.unlink()
    assert project.restore(transaction).outcome is Outcome.RESTORED
    assert project.state() == original


def test_a_busy_repository_mutex_leaves_the_restoration_incomplete(project: ReleasedProject, original: object) -> None:
    """Nothing was undone yet, and every element that is not back is named."""
    found = project.state()
    project.busy = True
    transaction = project.resume()
    restoration = project.restore(transaction)
    assert (restoration.outcome.status, project.state(), _steps(project)) == (3, found, [])
    assert "still holds the repository" in restoration.describe()[0]
    assert sum(line.startswith("not restored: ") for line in restoration.describe()) == 2 + len(ORIGINAL) + 1
    project.busy = False
    assert project.restore(transaction).outcome is Outcome.RESTORED
    assert project.state() == original


def test_a_deleted_branch_can_be_created_again(project: ReleasedProject) -> None:
    """The report gives the commit it started from."""
    project.release()
    del project.simulation.facts.refs[MAIN]
    conflict, = project.assess().conflicts
    assert (conflict.found, conflict.manual) == ("absent", f"create it again with: git update-ref {MAIN} {project.head}, then type crel again")


def test_a_created_files_entry_staged_again_is_a_conflict(project: ReleasedProject) -> None:
    """The project had no such entry, so the way back takes it out of the index and leaves the file alone."""
    project.release()
    project.stage(CREATED, project.entry(b"staged by a person\n"))
    conflict, = project.assess().conflicts
    assert (CREATED in conflict.element, conflict.manual) == (
        True, f'take it out of the index with: git update-index --force-remove -- "{CREATED}", then type crel again')


class _CountedIntents(tuple[Intent, ...]):
    """An intent history that counts each intent somebody reads."""

    __slots__ = ()
    visits: ClassVar[int] = 0

    def __iter__(self) -> Iterator[Intent]:
        """Count from the first one."""
        for intent in super().__iter__():
            _CountedIntents.visits += 1
            yield intent

    def __reversed__(self) -> Iterator[Intent]:
        """Count from the last one."""
        for intent in self[::-1]:
            _CountedIntents.visits += 1
            yield intent


def test_a_classification_reads_a_long_history_once(project: ReleasedProject, monkeypatch: pytest.MonkeyPatch) -> None:
    """A restoration kept one intent per file: the next pass must not read them all again for each file."""
    absent = PathState(None, None)
    paths = tuple(OwnedPath(f"new.{number}", "version", absent, absent) for number in range(_MANY))
    history = _CountedIntents(Intent(IntentKind.RESTORE_FILE, owned.path, state=IntentState.APPLIED) for owned in paths)
    record = replace(project.record, paths=paths, intents=history)
    view = project.access().observe(record)
    monkeypatch.setattr(_CountedIntents, "visits", 0)
    assert classify(record, view).settled
    assert _CountedIntents.visits == _MANY


def test_the_last_intent_of_an_element_decides(project: ReleasedProject) -> None:
    """An older intent for the same element says nothing any more."""
    project.release()
    older = tuple(replace(intent, state=IntentState.UNATTEMPTED) for intent in project.record.intents)
    record = replace(project.record, intents=(*older, *project.record.intents))
    assert project.assess(record) == project.assess()


def test_a_snapshot_has_no_tag(project: ReleasedProject) -> None:
    """Its restoration never looks at one, whatever tags exist."""
    base = project.intents({IntentKind.BRANCH: IntentState.APPLIED})
    record = replace(base, kind=Kind.SNAPSHOT, target=Target("0.16.0-SNAPSHOT", None, None, "1" * 64),
                     original=replace(base.original, absent_tags=()), history=base.history[:1])
    project.simulation.point(MAIN, project.commit)
    project.simulation.point(TAG, project.tag)
    project.save(record)
    transaction = project.resume()
    assert restore(transaction, project.access()).outcome is Outcome.RESTORED
    assert project.simulation.facts.refs == {MAIN: project.head, TAG: project.tag}


def test_a_stop_during_the_restoration_is_finished_by_the_next_one(project: ReleasedProject, original: object) -> None:
    """The record already says `restoring`, a state that is not entered twice."""
    project.simulation.fail("move", KeyboardInterrupt())
    with pytest.raises(KeyboardInterrupt):
        project.restore(project.resume())
    assert project.disk().state is State.RESTORING
    project.home.crash()
    assert project.restore(project.resume()).outcome is Outcome.RESTORED
    assert project.state() == original


def test_an_outcome_that_cannot_be_recorded_is_incomplete(project: ReleasedProject, original: object) -> None:
    """Everything is back, but the project stays blocked, so no success is claimed."""
    def replace_or_fail(target: ManagedTarget, content: bytes) -> None:
        if b'"state": "restored"' in content:
            message = "injected full disk"
            raise ManagedWriteError(message)
        target.path.write_bytes(content)

    transaction = project.resume()
    vars(transaction)["_ports"] = replace(project.ports(), replace=replace_or_fail)
    restoration = project.restore(transaction)
    assert (restoration.outcome, project.state()) == (Outcome.INCOMPLETE, original)
    assert "the restoration stopped: the record still says restoring: injected full disk" in restoration.describe()


@pytest.mark.usefixtures("original")
def test_a_conflict_that_cannot_be_recorded_is_still_reported(project: ReleasedProject) -> None:
    """The conflict and the failure are both named."""
    def refuse(_target: ManagedTarget, _content: bytes) -> None:
        message = "injected full disk"
        raise ManagedWriteError(message)

    project.simulation.detach(project.root)
    transaction = project.resume()
    vars(transaction)["_ports"] = replace(project.ports(), replace=refuse)
    restoration = project.restore(transaction)
    assert (restoration.outcome, project.disk().state) == (Outcome.INCOMPLETE, State.AWAITING_GATE)
    assert "injected full disk" in restoration.describe()[0]
    assert any(line.startswith("conflict: HEAD") for line in restoration.describe())


@pytest.mark.usefixtures("original")
def test_a_project_that_cannot_be_read_again_is_not_called_restored(project: ReleasedProject) -> None:
    """Every step ran, and nothing proves the result."""
    transaction, access = project.resume(), project.access()

    def fail_next_reading(position: int) -> None:
        if position == len(ORIGINAL) - 1:
            project.simulation.fail("symbolic_head", _git_failure())

    project.recorder.after = fail_next_reading
    restoration = restore(transaction, access)
    assert (restoration.outcome, restoration.assessment) == (Outcome.INCOMPLETE, None)
    assert restoration.describe()[0].startswith("the restoration stopped: the project cannot be read again")


def test_a_file_is_restored_only_where_the_engine_wrote_it(project: ReleasedProject) -> None:
    """The record keeps the place a link of the project led to; a path that now leads elsewhere is a conflict."""
    first, *others = project.record.paths
    linked = replace(first, physical="data/version.txt")
    project.release()
    conflicts = project.assess(replace(project.record, paths=(linked, *others))).conflicts
    assert [conflict.element for conflict in conflicts] == [str(project.root / VERSION)]
    assert "its path now leads to" in conflicts[0].found
    assert project.assess(replace(project.record, paths=(replace(first, physical=VERSION), *others))).conflicts == ()


def test_a_record_names_only_domains_that_keep_evidence(project: ReleasedProject) -> None:
    """Another one makes the record unverifiable."""
    first = project.record.paths[0]
    with pytest.raises(ValueError, match="unknown domain"):
        OwnedPath(first.path, "notes", first.baseline, first.planned)
    with pytest.raises(RecordError, match="unknown domain"):
        TransactionRecord.decode(project.record.encode().replace(b'"domain": "version"', b'"domain": "notes"'))


def test_production_binds_the_real_adapters(project: ReleasedProject) -> None:
    """On the root of the declared project."""
    access = ProjectAccess.of(project.home.project.declaration, project.simulation.git)
    git, root = project.simulation.git, project.root
    assert (access.refs, access.queries, access.index) == (GitRefs(git, root), GitQueries(git, root), IndexUpdate(git, root))
    assert (access.files, access.mutex) == (DEFAULT_PORTS, repository_mutex)


# eof
