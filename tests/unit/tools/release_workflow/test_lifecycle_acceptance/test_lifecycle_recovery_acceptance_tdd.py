"""A release that fails or stops while it writes: what goes back, and what a person must settle.

Step 14 of v0.14.0 build-release-lifecycle, acceptance criterion AC5. The
failures of the first part happen inside `pre rel`, which restores the project
itself. The second part declares what a stopped release left, element by element,
and lets `crel` read it: only a value the engine wrote is ever undone.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.git_write_simulation import MAIN
from tests.unit.tools.release_workflow.lifecycle_acceptance_support import (
    CHANGELOG,
    EXECUTION,
    INCOMPLETE,
    NOTES,
    RELEASE_TAG,
    UNRELATED,
    VERSION,
    World,
    awaiting,
    interrupted,
    world,
)
from tests.unit.tools.release_workflow.lifecycle_support import (
    CREATED,
    DELETED,
    ORIGINAL,
    WRITTEN,
    Stopped,
)
from tests.unit.tools.release_workflow.test_lifecycle_acceptance.acceptance_rows import (
    case,
    rows,
)
from tools.release_workflow.lifecycle.record import (
    IntentKind,
    IntentState,
    State,
    TransactionRecord,
)
from tools.release_workflow.managed_evidence import (
    CHANGELOG_DOMAIN,
    VERSION_DOMAIN,
    EvidenceState,
)

if TYPE_CHECKING:
    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

_RESTORED = "release outcome: restored v0.15.0 (status 1)"
_INCOMPLETE = "release outcome: incomplete v0.15.0 (status 3)"
_FAILED, _POSSIBLE, _APPLIED = IntentState.PROVED_FAILED, IntentState.POSSIBLY_APPLIED, IntentState.APPLIED


@pytest.fixture
def project(git_sandbox: GitSandbox, lock_facts: LockFacts) -> World:
    """A project whose changelog a person writes."""
    return world(git_sandbox, lock_facts)


@pytest.fixture
def generated(git_sandbox: GitSandbox, lock_facts: LockFacts) -> World:
    """A project whose changelog the engine writes."""
    return world(git_sandbox, lock_facts, curated=False)


@pytest.fixture
def stopped(git_sandbox: GitSandbox, lock_facts: LockFacts) -> World:
    """A project at its original state, on which a release began and whose build has ended."""
    return interrupted(git_sandbox, lock_facts)


# A failure inside `pre rel`.


def _undone(found: World, words: str) -> None:
    """Release beside an unrelated edit, which must fail and leave everything as it was."""
    (found.root / NOTES).write_bytes(b"edited\n")
    before = found.release.state()
    run = found.run("pre", "rel", UNRELATED)
    assert (run.status, run.out) == (EXECUTION, "")
    assert words in run.err
    assert run.err.endswith(f"{_RESTORED}\n")
    assert (found.release.state(), found.record().state, found.stage()) == (before, State.RESTORED, None)


@rows("Injected failure on each version write, changelog write")
@pytest.mark.parametrize(("position", "name"), [(0, VERSION), (1, CHANGELOG), (2, "CHANGELOG.provenance.json")])
def test_a_file_that_cannot_be_written(generated: World, position: int, name: str) -> None:
    """The project is as before, the unrelated edit and the earlier release included."""
    generated.release.recorder.fail_at = position
    _undone(generated, f"injected failure at write {name}")


@rows("Injected failure on each version write, changelog write")
@pytest.mark.parametrize(("operation", "applied"), [("commit", False), ("move", False), ("move", True), ("index", False), ("index", True), ("create", False)])
def test_a_git_write_that_fails(project: World, operation: str, *, applied: bool) -> None:
    """The commit, the branch, the index and the tag, refused or reported as failed once in place."""
    project.simulation.fail(operation, OSError(f"injected failure of {operation}"), applied=applied)
    _undone(project, f"injected failure of {operation}")


@rows("Tag creation refused because another process created a different `v0.15.0` first", "A second compare-and-swap creating an existing")
def test_a_tag_somebody_else_created_first(project: World) -> None:
    """Git refuses the second creation: their tag is named and left alone, and everything the release wrote goes back."""
    simulation = project.simulation
    before = project.release.state()

    def create(record: TransactionRecord) -> None:
        if record.intents and (record.intents[-1].kind, record.intents[-1].state) == (IntentKind.TAG, _POSSIBLE):
            simulation.facts.refs[RELEASE_TAG] = simulation.facts.refs["refs/tags/v0.14.0"]

    project.release.writes.after = create
    run = project.run("pre", "rel")
    files, index, refs = before
    assert (run.status, run.err.endswith(f"{_RESTORED}\n"), f"left alone: {RELEASE_TAG}" in run.err) == (EXECUTION, True, True)
    assert project.release.state() == (files, index, {**refs, RELEASE_TAG: refs["refs/tags/v0.14.0"]})
    tag = next(intent for intent in project.record().intents if intent.kind is IntentKind.TAG)
    assert tag.state is _FAILED


@rows("Tag creation possibly applied, the ref holding the transaction's exact tag object")
def test_a_tag_created_without_an_answer(project: World) -> None:
    """It may be somebody else's: nothing is restored around it, and the way out is given."""
    project.simulation.fail("create", OSError("the answer was lost"), applied=True)
    run = project.run("pre", "rel")
    held = project.simulation.facts.refs[RELEASE_TAG]
    assert (run.status, run.out, project.stage()) == (INCOMPLETE, "", "unvalidated")
    assert f"git update-ref -d {RELEASE_TAG} {held}" in run.err
    assert "at its original value" not in run.err
    assert (project.root / VERSION).read_bytes().startswith(b"0.15.0 --")
    assert project.record().state is State.RESTORATION_INCOMPLETE


@rows("A stop right after a write was published, before its result was recorded")
@pytest.mark.parametrize("element", ["version", MAIN, RELEASE_TAG])
def test_a_write_without_its_result_is_never_called_unattempted(project: World, element: str) -> None:
    """The record says that the write may be in place, and it is."""
    def stop(_position: int) -> None:
        raise Stopped

    if element == "version":
        project.release.recorder.after = stop
    else:
        project.simulation.fail("move" if element == MAIN else "create", Stopped(), applied=True)
    project.stops("pre", "rel")
    last = project.record().intents[-1]
    assert (last.element, last.state) == (element, _POSSIBLE)
    assert (project.root / VERSION).read_bytes().startswith(b"0.15.0 --")


# What a stopped release left, read by `crel`.


def _recovered(found: World, status: int) -> str:
    """Recover, and return what was said; status 3 must leave the project as it was found."""
    before = found.declared.state()
    run = found.run("recover")
    assert (run.status, run.out) == (status, ""), run.err
    if status == INCOMPLETE:
        assert (found.declared.state(), found.record().state) == (before, State.RESTORATION_INCOMPLETE)
        assert _INCOMPLETE in run.err
    return run.err


@rows("Failure after creating a new archive and deleting an obsolete one")
def test_the_archives_go_back(stopped: World) -> None:
    """The tag failed once all was written: the created one leaves and the deleted one returns, with everything else."""
    declared = stopped.declared
    declared.release()
    declared.simulation.point(RELEASE_TAG, None)
    declared.save(declared.intents({IntentKind.DOMAIN: _APPLIED, IntentKind.BRANCH: _APPLIED, IntentKind.INDEX: _APPLIED, IntentKind.TAG: _FAILED}))
    assert ((stopped.root / CREATED).exists(), (stopped.root / DELETED).exists()) == (True, False)
    _recovered(stopped, EXECUTION)
    assert ((stopped.root / CREATED).exists(), stopped.original()) == (False, True)


@rows("Injected failure while restoring")
def test_a_restoration_that_fails_names_what_is_left(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """After a red gate: the element, its retained copy, then a later run that ends the work."""
    project = awaiting(git_sandbox, lock_facts)
    project.release.recorder.fail_at = 1
    run = project.gate(1)
    assert (run.status, project.record().state) == (INCOMPLETE, State.RESTORATION_INCOMPLETE)
    left = [line for line in run.err.splitlines() if line.startswith("not restored: ")]
    assert any(str(project.root / CHANGELOG) in line and "its original is retained at" in line for line in left)
    assert "release outcome: incomplete v0.15.0 (status 3, gate status 1)" in run.err
    project.release.recorder.fail_at = None
    assert (project.run("recover").status, project.original()) == (EXECUTION, True)


@rows("A working file edited between the restoration's first pass and its own step")
def test_an_edit_during_the_restoration_is_kept(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """The steps before it stay done, and the record lists both."""
    project = awaiting(git_sandbox, lock_facts)

    def edit(position: int) -> None:
        if position == 0:
            (project.root / CHANGELOG).write_bytes(b"# Mine\n")

    project.release.recorder.after = edit
    run = project.gate(1)
    assert (run.status, (project.root / CHANGELOG).read_bytes()) == (INCOMPLETE, b"# Mine\n")
    assert (project.root / DELETED).read_bytes() == ORIGINAL[DELETED]
    steps = {intent.element: intent.state for intent in project.record().intents if intent.kind is IntentKind.RESTORE_FILE}
    assert steps == {DELETED: _APPLIED, CHANGELOG: _FAILED}


@rows("Branch intent unattempted, the branch nevertheless at the release commit")
def test_a_branch_nobody_was_told_to_move(stopped: World) -> None:
    """The engine did not write it, so it does not undo it, and nothing else either."""
    stopped.declared.release()
    stopped.declared.save(stopped.declared.intents({IntentKind.DOMAIN: _APPLIED, IntentKind.BRANCH: IntentState.UNATTEMPTED}))
    assert f"conflict: {MAIN}" in _recovered(stopped, INCOMPLETE)


@rows("Branch compare-and-swap refused and recorded as failed, then the user commits on top")
def test_a_refused_branch_leaves_the_commits_of_others(stopped: World) -> None:
    """Their commit stays, and the files go back."""
    declared = stopped.declared
    declared.keep_evidence(VERSION_DOMAIN)
    declared.write(VERSION, WRITTEN[VERSION])
    theirs = declared.user_commit(declared.head)
    declared.simulation.point(MAIN, theirs)
    declared.save(declared.intents({IntentKind.DOMAIN: _APPLIED, IntentKind.BRANCH: _FAILED}))
    assert _RESTORED in _recovered(stopped, EXECUTION)
    assert (declared.simulation.facts.refs[MAIN], (stopped.root / VERSION).read_bytes()) == (theirs, ORIGINAL[VERSION])


@pytest.mark.parametrize("moved", [
    case("Branch compare-and-swap succeeded, stop before the applied mark, then the user commits on top", True),  # noqa: FBT003 - the one value of a row
    case("Branch compare-and-swap refused, stop before the refusal became durable", False),  # noqa: FBT003 - the one value of a row
])
def test_a_third_commit_is_a_conflict(stopped: World, *, moved: bool) -> None:
    """Nobody can tell whether the release is below it, so nothing is undone under it, and the evidence stays."""
    declared = stopped.declared
    declared.release()
    declared.simulation.point(RELEASE_TAG, None)
    theirs = declared.user_commit(declared.commit if moved else declared.head)
    declared.simulation.point(MAIN, theirs)
    declared.save(declared.intents({IntentKind.DOMAIN: _APPLIED, IntentKind.BRANCH: _POSSIBLE}))
    before = stopped.files()
    messages = _recovered(stopped, INCOMPLETE)
    assert (f"conflict: {MAIN}" in messages, theirs in messages, stopped.files()) == (True, True, before)


@rows("Changelog evidence still `writing` after a stop, `CHANGELOG.md` holding neither")
def test_a_changelog_with_a_third_text_is_a_conflict(stopped: World) -> None:
    """It is found before any restoration, so the version stays as the release wrote it."""
    declared = stopped.declared
    declared.keep_evidence(VERSION_DOMAIN)
    declared.keep_evidence(CHANGELOG_DOMAIN, EvidenceState.WRITING)
    declared.write(VERSION, WRITTEN[VERSION])
    declared.write(CHANGELOG, b"# Mine\n")
    declared.save(declared.intents({IntentKind.DOMAIN: _POSSIBLE}))
    assert f"conflict: {stopped.root / CHANGELOG}" in _recovered(stopped, INCOMPLETE)
    assert (stopped.root / VERSION).read_bytes() == WRITTEN[VERSION]


# eof
