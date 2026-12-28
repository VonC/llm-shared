"""The intent table: what a value means depends on how far the engine's write went.

Step 7 of v0.14.0 build-release-lifecycle (design section "Intents before every
visible write"). The 48 cases cross the four states of an intent, the three
values an element can hold and the four elements a transaction writes. Each one
runs the whole restoration, so it shows both the classification and what is
then on disk. The other cases say which evidence a domain owes.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.git_write_simulation import FILE_MODE, MAIN
from tests.unit.tools.release_workflow.lifecycle_support import (
    CREATED,
    DELETED,
    ORIGINAL,
    ROOT,
    TAG,
    VERSION,
    WRITTEN,
    ReleasedProject,
    released_project,
)
from tools.release_workflow.git_index import IndexEntry
from tools.release_workflow.lifecycle.record import IntentKind, IntentState, Outcome
from tools.release_workflow.managed_evidence import (
    CHANGELOG_DOMAIN,
    VERSION_DOMAIN,
    EvidenceState,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

_THIRD = b"someone else's text\n"
_BASELINE, _INTENDED, _OTHER = "baseline", "intended", "third"
_NOTHING, _RESTORED, _CONFLICT, _FOREIGN = "nothing", "restored", "conflict", "foreign"
_NEVER = {_BASELINE: _NOTHING, _INTENDED: _CONFLICT, _OTHER: _FOREIGN}
_WROTE = {_BASELINE: _NOTHING, _INTENDED: _RESTORED, _OTHER: _CONFLICT}
_TABLE = {IntentState.UNATTEMPTED: _NEVER, IntentState.PROVED_FAILED: _NEVER, IntentState.POSSIBLY_APPLIED: _WROTE, IntentState.APPLIED: _WROTE}


@pytest.fixture
def project(git_sandbox: GitSandbox, lock_facts: LockFacts) -> ReleasedProject:
    """Declare a project at its original state, whose release could write everything."""
    return released_project(git_sandbox, lock_facts)


@dataclass(frozen=True)
class _Element:
    """One element of the table: its intent, its name in a report, how a test sets it and how it is read."""

    kind: IntentKind
    name: str
    put: Callable[[ReleasedProject, str], None]
    read: Callable[[ReleasedProject], object]


def _put_branch(project: ReleasedProject, value: str) -> None:
    """Leave the branch, move it to the release commit, or to a commit made on top of it."""
    if value != _BASELINE:
        project.simulation.point(MAIN, project.commit if value == _INTENDED else project.user_commit(project.commit))


def _put_tag(project: ReleasedProject, value: str) -> None:
    """Leave the tag absent, create the engine's one, or another one of the same name."""
    if value != _BASELINE:
        project.simulation.point(TAG, project.tag if value == _INTENDED else project.head)


def _put_entry(project: ReleasedProject, value: str) -> None:
    """Leave the entry of `version.txt`, stage the release's one, or another one."""
    if value != _BASELINE:
        project.stage(VERSION, project.entry(WRITTEN[VERSION] if value == _INTENDED else _THIRD))


def _put_file(project: ReleasedProject, value: str) -> None:
    """Leave `version.txt`, write the release's bytes, or others; the domain kept its evidence first."""
    project.keep_evidence(VERSION_DOMAIN)
    if value != _BASELINE:
        project.write(VERSION, WRITTEN[VERSION] if value == _INTENDED else _THIRD)


_ELEMENTS = {
    "branch": _Element(IntentKind.BRANCH, MAIN, _put_branch, lambda project: project.simulation.facts.refs[MAIN]),
    "tag": _Element(IntentKind.TAG, TAG, _put_tag, lambda project: project.simulation.facts.refs.get(TAG)),
    "index entry": _Element(IntentKind.INDEX, f"index entry of {VERSION}", _put_entry, lambda project: project.simulation.index(project.root)[VERSION]),
    "file": _Element(IntentKind.DOMAIN, VERSION, _put_file, lambda project: (project.root / VERSION).read_bytes()),
}


@pytest.mark.parametrize("value", [_BASELINE, _INTENDED, _OTHER])
@pytest.mark.parametrize("state", list(IntentState))
@pytest.mark.parametrize("name", _ELEMENTS)
def test_the_intent_table(project: ReleasedProject, name: str, state: IntentState, value: str) -> None:
    """Only the engine's own value is undone, only after a write that was issued, and a conflict changes nothing."""
    element = _ELEMENTS[name]
    ambiguous = (name, state, value) == ("tag", IntentState.POSSIBLY_APPLIED, _INTENDED)
    expected = _CONFLICT if ambiguous else _TABLE[state][value]
    original = element.read(project)
    element.put(project, value)
    found = project.state()
    project.save(project.intents({element.kind: state}))

    restoration = project.restore(project.resume())

    assert restoration.assessment is not None
    named = {_CONFLICT: restoration.assessment.conflicts, _FOREIGN: restoration.assessment.foreign}
    assert {kind: [item.element.endswith(element.name) for item in items] for kind, items in named.items()} == {
        kind: [True] if kind == expected else [] for kind in named}
    assert (restoration.outcome, restoration.started) == ((Outcome.INCOMPLETE, False) if expected == _CONFLICT else (Outcome.RESTORED, True))
    if expected == _RESTORED:
        assert element.read(project) == original
    else:
        assert project.state() == found


def test_an_unconfirmed_tag_names_the_command_that_deletes_exactly_it(project: ReleasedProject) -> None:
    """Once a person deleted it, the next restoration finds it absent."""
    project.simulation.point(TAG, project.tag)
    project.save(project.intents({IntentKind.TAG: IntentState.POSSIBLY_APPLIED}))
    transaction = project.resume()
    line, = project.restore(transaction).describe()[1:2]
    assert f"git update-ref -d {TAG} {project.tag}" in line
    assert "another process may have created it" in line
    project.simulation.point(TAG, None)
    assert project.restore(transaction).outcome is Outcome.RESTORED


def test_a_domain_the_plan_does_not_hold_owes_nothing(project: ReleasedProject) -> None:
    """As the changelog of a curated release."""
    record = project.intents({IntentKind.DOMAIN: IntentState.APPLIED})
    record = replace(record, paths=record.paths[:1], intents=record.intents[:1])
    project.keep_evidence(VERSION_DOMAIN)
    project.write(VERSION, WRITTEN[VERSION])
    project.save(record)
    assert project.restore(project.resume()).outcome is Outcome.RESTORED
    assert project.state()[2][VERSION] == ORIGINAL[VERSION]


@pytest.mark.parametrize("marked", [False, True])
def test_a_stop_before_the_changelog_writes_restores_the_version_alone(project: ReleasedProject, *, marked: bool) -> None:
    """Whether or not the changelog was marked started, its files are at their originals, so its missing evidence is no conflict."""
    before = project.state()
    record = project.intents({IntentKind.DOMAIN: IntentState.POSSIBLY_APPLIED})
    project.keep_evidence(VERSION_DOMAIN, EvidenceState.WRITING)
    project.write(VERSION, WRITTEN[VERSION])
    project.save(record if marked else replace(record, intents=record.intents[:1]))
    assert project.restore(project.resume()).outcome is Outcome.RESTORED
    assert project.state() == before


def test_a_started_domain_without_evidence_and_with_a_written_file_is_a_conflict(project: ReleasedProject) -> None:
    """Nothing says what the file held."""
    project.keep_evidence(VERSION_DOMAIN)
    project.write(VERSION, WRITTEN[VERSION])
    project.write(ROOT, WRITTEN[ROOT])
    found = project.state()
    project.save(project.intents({IntentKind.DOMAIN: IntentState.APPLIED}))
    restoration = project.restore(project.resume())
    assert (restoration.outcome, restoration.started, project.state()) == (Outcome.INCOMPLETE, False, found)
    lines = "\n".join(restoration.describe())
    assert "its changelog-transition evidence is missing" in lines
    assert "from a backup or from Git" in lines
    assert f"not restored: {project.root / VERSION}" in lines


def test_a_missing_copy_is_a_conflict(project: ReleasedProject) -> None:
    """The deleted file has no other original."""
    project.release()
    evidence = next(project.home.path.glob(f"{CHANGELOG_DOMAIN.prefix}*"))
    copy = evidence / "original.3"
    assert copy.read_bytes() == ORIGINAL[DELETED]
    copy.unlink()
    found = project.state()
    project.save()
    restoration = project.restore(project.resume())
    assert (restoration.outcome, restoration.started, project.state()) == (Outcome.INCOMPLETE, False, found)
    assert "its retained copy cannot be read" in "\n".join(restoration.describe())


def test_evidence_of_another_transaction_is_not_used(project: ReleasedProject) -> None:
    """Only the manifest that names this transaction gives originals."""
    evidence = project.keep_evidence(VERSION_DOMAIN)
    manifest = evidence / "manifest.json"
    manifest.write_bytes(manifest.read_bytes().replace(b"20261216T101502", b"20261215T101502"))
    project.write(VERSION, WRITTEN[VERSION])
    project.save(project.intents({IntentKind.DOMAIN: IntentState.APPLIED}))
    assert project.restore(project.resume()).outcome is Outcome.INCOMPLETE


def test_an_unreadable_file_of_a_domain_never_started_is_a_conflict(project: ReleasedProject) -> None:
    """It may hold anything, the engine's own value included."""
    (project.root / CREATED).mkdir(parents=True)
    conflict, = project.assess(project.intents({})).conflicts
    assert conflict.reason == "it cannot be read"
    assert "move it out of the project" in conflict.manual


def test_an_entry_not_built_yet_is_never_taken_for_the_engine_s(project: ReleasedProject) -> None:
    """Before the commit, the record knows the bytes only: whatever is staged is somebody else's."""
    record = project.intents({})
    paths = tuple(replace(owned, planned=replace(owned.planned, index=None, indexed=False)) for owned in record.paths)
    project.stage(DELETED, None)
    project.stage(ROOT, replace(IndexEntry(FILE_MODE, project.head), stage=1))
    assessment = project.assess(replace(record, paths=paths))
    assert (assessment.restore, assessment.conflicts) == ((), ())
    assert [difference.found for difference in assessment.foreign] == [f"{FILE_MODE} {project.head} at stage 1", "absent"]


# eof
