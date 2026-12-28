"""Snapshots, from a level to the commit, and what a build does around one.

Step 14 of v0.14.0 build-release-lifecycle, acceptance criteria AC8, AC9 and
AC10. `snapshot` is what `uver` runs and `pre snap` what `build.bat snap` runs.
A refusal leaves the project, the tags and the artifact home as they were.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.git_write_simulation import MAIN
from tests.unit.tools.release_workflow.lifecycle_acceptance_support import (
    EXECUTION,
    NOTES,
    SNAPSHOT_TEXT,
    VERSION,
    World,
    world,
)
from tests.unit.tools.release_workflow.minimum_support import NAMESPACE, UNVALIDATED
from tests.unit.tools.release_workflow.preflight_support import CURATED_INI
from tests.unit.tools.release_workflow.preparation_support import PACKAGE
from tests.unit.tools.release_workflow.snapshot_support import Snapshots
from tests.unit.tools.release_workflow.test_lifecycle_acceptance.acceptance_rows import (
    case,
    rows,
)
from tests.unit.tools.release_workflow.version_support import pyproject_toml
from tools.release_workflow.lifecycle.record import State
from tools.release_workflow.managed_files import ManagedWriteError

if TYPE_CHECKING:
    from collections.abc import Callable

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow.lifecycle.handoff import Handoff

    type Answer = str | tuple[str, ...]

_NEXT = "0.16.0-SNAPSHOT"
_SOURCES = CURATED_INI + b"[source:npm]\nform = snapshot\n"
_KEPT = b"0.16.0-SNAPSHOT -- Groundhog Signs the Ledger\n\nThe ledger is signed.\n"
_TITLED = b"0.16.0-SNAPSHOT -- Next one\n\nThe ledger is signed.\n"


@pytest.fixture
def project(git_sandbox: GitSandbox, lock_facts: LockFacts) -> World:
    """A project at 0.15.0-SNAPSHOT after a validated `v0.14.0`."""
    return world(git_sandbox, lock_facts)


def _of(found: World) -> Snapshots:
    """Return the helpers that place versions, tags and a required tooling in the project."""
    return Snapshots(found.release)


def _committed(found: World, *words: str) -> str:
    """Make a snapshot that must succeed, and return the version it left."""
    run = found.run("snapshot", *words)
    version = (found.root / VERSION).read_text(encoding="utf-8").split()[0]
    assert (run.status, run.out) == (0, ""), run.err
    assert run.err.endswith(f"snapshot outcome: committed {version} (status 0)\n")
    return version


# The version, the commit and the tags.


@rows("`uver minor` after valid `v0.15.0`")
def test_every_source_form_moves_in_one_commit(project: World) -> None:
    """The notes are kept, and no tag is touched."""
    _of(project).at("0.15.0 -- Lantern", ("package.json", PACKAGE.replace(b"-SNAPSHOT", b"")), ("pyproject.toml", pyproject_toml("0.15.0")), (".release.ini", _SOURCES))
    _of(project).tag("v0.15.0")
    refs = dict(project.simulation.facts.refs)
    assert _committed(project, "minor") == _NEXT
    assert (project.root / VERSION).read_bytes() == b"0.16.0-SNAPSHOT -- Lantern\n\nNotes.\n"
    assert (project.root / "package.json").read_bytes() == PACKAGE.replace(b"0.15.0", b"0.16.0")
    assert (project.root / "pyproject.toml").read_bytes() == pyproject_toml("0.16.0")
    now = project.simulation.facts.refs
    assert project.simulation.facts.commits[now[MAIN]].message == "chore(release): prepare for new '0.16.0-SNAPSHOT'\n"
    assert {name for name in now if now[name] != refs.get(name)} == {MAIN}


@rows("`b` on a snapshot")
def test_an_ordinary_build_changes_no_version(project: World) -> None:
    """The build gets the version as it is."""
    before = project.release.state()
    project.prepare()
    assert project.handoff is not None
    assert (project.handoff.version, project.gate(0).status, project.release.state()) == ("0.15.0-SNAPSHOT", 0, before)


@pytest.mark.parametrize(("first_line", "tags", "level", "target"), [
    case("From `0.15.0-SNAPSHOT` with no tag, run `uver 0.15.1-SNAPSHOT`", "0.15.0-SNAPSHOT -- T", None, "0.15.1-SNAPSHOT", "0.15.1-SNAPSHOT"),
    case("`uver minor` from `0.14.1-SNAPSHOT`, then again", "0.14.1-SNAPSHOT -- T", (), "minor", "0.15.0-SNAPSHOT"),
    case("`uver patch` with no reachable release, from `0.0.1-SNAPSHOT`", "0.0.1-SNAPSHOT -- T", None, "minor", "0.1.0-SNAPSHOT"),
    case("`version.txt` `0.14.0` with `v0.14.0` and `v0.15.0` reachable, `uver patch`", "0.14.0 -- T", ("v0.15.0",), "patch", "0.15.1-SNAPSHOT"),
])
def test_a_level_counts_from_the_highest_release(project: World, first_line: str, tags: tuple[str, ...] | None, level: str, target: str) -> None:
    """Of the releases HEAD reaches; without one, a level counts from zero."""
    _of(project).at(first_line)
    if tags is None:
        project.simulation.point("refs/tags/v0.14.0", None)
    for name in tags or ():
        _of(project).tag(name)
    assert _committed(project, level) == target


@pytest.mark.parametrize("markers", [("v0.15.0-SNAPSHOT",), ("0.15.0-SNAPSHOT",), ("v0.99.0-SNAPSHOT", "0.98.0-SNAPSHOT")])
@pytest.mark.parametrize("released", [True, False])
def test_a_marker_never_counts_as_a_release(project: World, markers: tuple[str, ...], *, released: bool) -> None:
    """On HEAD or below it, in either spelling, beside a release or alone, and it stays."""
    for name in markers:
        _of(project).tag(name)
    project.release.project.commit({NOTES: b"later\n"})
    if not released:
        project.simulation.point("refs/tags/v0.14.0", None)
    kept = {f"refs/tags/{name}": project.simulation.facts.refs[f"refs/tags/{name}"] for name in markers}
    assert _committed(project, "major") == "1.0.0-SNAPSHOT"
    assert kept.items() <= project.simulation.facts.refs.items()


# What a snapshot refuses.


def _unvalidated(found: World) -> None:
    """Release 0.15.0 without its validation."""
    _of(found).at("0.15.0 -- Lantern")
    _of(found).tag("v0.15.0", UNVALIDATED)


def _first(found: World) -> None:
    """Begin a project that has released nothing."""
    _of(found).at("0.0.1-SNAPSHOT -- Lantern")
    found.simulation.point("refs/tags/v0.14.0", None)


def _reserved(found: World) -> None:
    """Tag the target somewhere HEAD does not reach."""
    _of(found).tag("0.16.0", on=_of(found).elsewhere())


def _detached(found: World) -> None:
    """Leave the branch."""
    found.simulation.detach(found.root)


def _rebasing(found: World) -> None:
    """Stop in the middle of a rebase."""
    found.simulation.facts.operations[found.root.resolve()] = "rebase"


def _dirty(found: World) -> None:
    """Edit the file the snapshot writes."""
    (found.root / VERSION).write_bytes(SNAPSHOT_TEXT + b"more\n")


def _as_it_is(_found: World) -> None:
    """Keep the project at 0.15.0-SNAPSHOT."""


@pytest.mark.parametrize(("arrange", "words", "said"), [
    case("`snapshot --non-interactive` without a level", _as_it_is, ("--non-interactive",), "a snapshot needs a level"),
    case("Snapshot from `0.15.0` with only unvalidated `v0.15.0`", _unvalidated, ("minor",), "v0.15.0 is unvalidated"),
    case("`uver minor` from `0.14.1-SNAPSHOT`, then again", _as_it_is, ("minor",), "0.15.0-SNAPSHOT is not higher than the current version"),
    case("Target core reserved by tag `0.16.0`", _reserved, (_NEXT,), "version 0.16.0 is reserved: tag 0.16.0 already names it"),
    case("`uver patch` with no reachable release, from `0.0.1-SNAPSHOT`", _first, ("patch",), "0.0.1-SNAPSHOT is not higher than the current version"),
    case("Snapshot on a detached HEAD or during a rebase", _detached, (_NEXT,), "HEAD is detached"),
    case("Snapshot on a detached HEAD or during a rebase", _rebasing, (_NEXT,), "a rebase is in progress"),
    case("Dirty `version.txt` before `uver`", _dirty, (_NEXT,), "files the snapshot writes or reads differ from the last commit: version.txt (.M)"),
])
def test_a_snapshot_that_cannot_start(project: World, arrange: Callable[[World], None], words: tuple[str, ...], said: str) -> None:
    """Status 2 with the reason, and nothing written."""
    arrange(project)
    assert said in project.refused("snapshot", *words)


# The title and the notes.


@pytest.mark.parametrize(("payload", "text"), [
    case("Snapshot payload of one line", b"Next one\n", _TITLED),
    case("Payload of one title line with a CRLF ending, and the same without an ending", b"Next one\r\n", _TITLED),
    case("Payload of one title line with a CRLF ending, and the same without an ending", b"Next one", _TITLED),
    case("Payload with a nonblank title containing a tab, then note lines", b"Ne\txt\n\n- one\n\n- two\n", b"0.16.0-SNAPSHOT -- Ne\txt\n\n- one\n\n- two\n"),
])
def test_a_payload_is_written_with_the_version(project: World, payload: bytes, text: bytes) -> None:
    """What it does not give is kept."""
    assert _committed(project, _NEXT, *project.payload(payload)) == _NEXT
    assert (project.root / VERSION).read_bytes() == text


@pytest.mark.parametrize(("answers", "text"), [
    case("Console snapshot, empty title answer and empty first note line", ("", ()), _KEPT),
    case("An empty first note line in the console", ("Next one", ()), _TITLED),
    case("Console title answer with a leading and a trailing space", (" Next one ", ()), b"0.16.0-SNAPSHOT --  Next one \n\nThe ledger is signed.\n"),
])
def test_console_answers_are_written_as_typed(project: World, answers: tuple[Answer, ...], text: bytes) -> None:
    """An empty one keeps the text."""
    project.typed = list(answers)
    assert (_committed(project, _NEXT), len(project.questions)) == (_NEXT, 2)
    assert (project.root / VERSION).read_bytes() == text


@pytest.mark.parametrize(("payload", "field"), [
    case("Snapshot payload whose first line is blank", b"\nnotes\n", "title"),
    case("Payload whose first line holds only a tab", b"\t\nnotes\n", "title"),
    case("Payload of a title line followed by two empty lines", b"Title\n\n\n", "notes"),
])
def test_a_blank_payload_is_refused(project: World, payload: bytes, field: str) -> None:
    """The blank field is named."""
    assert f"the new {field} from the payload" in project.refused("snapshot", _NEXT, *project.payload(payload))


@pytest.mark.parametrize(("answers", "field"), [
    case("Console title answer of three spaces, or of one tab", ("   ",), "title"),
    case("Console title answer of three spaces, or of one tab", ("\t",), "title"),
    case("A supplied space-only or tab-only first note line in the console", ("", (" ",)), "notes"),
    case("A supplied space-only or tab-only first note line in the console", ("", ("\t",)), "notes"),
])
def test_a_blank_answer_is_refused(project: World, answers: tuple[Answer, ...], field: str) -> None:
    """The blank field is named, and what follows is not asked."""
    project.typed = list(answers)
    assert f"the new {field} from the console" in project.refused("snapshot", _NEXT)
    assert len(project.questions) == len(answers)


# The fetch of the tooling's tags.


@pytest.fixture(params=[False, True], ids=["separate", "shared"])
def below(request: pytest.FixtureRequest, git_sandbox: GitSandbox, lock_facts: LockFacts) -> World:
    """A project below its minimum until a fetch, its tooling of its own repository or sharing the project's."""
    found = world(git_sandbox, lock_facts, linked=bool(request.param))
    _of(found).requires("0.14.5")
    return found


@rows("A console snapshot with the tooling below the minimum locally and a satisfying tag only upstream")
@pytest.mark.parametrize(("answers", "payload", "field"), [
    (["   "], None, "title"), (["", (" ",)], None, "notes"), (None, b"Title\n \n", "notes")])
def test_a_blank_text_prevents_the_fetch(below: World, answers: list[Answer] | None, payload: bytes | None, field: str) -> None:
    """The refusal comes before the attempt, so there is no new tag and no private ref."""
    below.typed = None if answers is None else list(answers)
    given = () if payload is None else below.payload(payload)
    assert f"the new {field} from the {'console' if payload is None else 'payload'}" in below.refused("snapshot", _NEXT, *given)
    assert "fetch_tags" not in below.names()


@rows("The same minimum and upstream tag, both repository layouts, valid or kept notes")
@pytest.mark.parametrize("answers", [["Next one", ("- one",)], ["", ()], ["Next one", ()]])
def test_each_question_comes_once_before_the_only_fetch(below: World, answers: list[Answer]) -> None:
    """The second plan, under the lock, asks and fetches nothing, and the private tags are gone afterwards."""
    below.typed = list(answers)
    assert _committed(below, _NEXT) == _NEXT
    assert (len(below.questions), below.names().count("fetch_tags")) == (2, 1)
    assert not [name for name in below.simulation.facts.refs if name.startswith(NAMESPACE)]


@rows("`uver patch` in llm-shared, below the minimum locally")
def test_private_tags_are_no_base(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """The newer version is known to the engine alone: the base comes from the project's own tags, which stay as they are."""
    found = world(git_sandbox, lock_facts, linked=True)
    _of(found).at("0.14.0 -- Lantern")
    _of(found).requires("0.14.5")
    before = {name: held for name, held in found.simulation.facts.refs.items() if name != MAIN}
    assert _committed(found, "patch") == "0.14.1-SNAPSHOT"
    assert {name: held for name, held in found.simulation.facts.refs.items() if name != MAIN} == before


# The commit.


@rows("`tag.gpgSign` true, `uver minor`")
def test_the_signature_of_tags_does_not_matter(project: World) -> None:
    """A snapshot makes no tag."""
    project.simulation.facts.tag_signing = "tag.gpgSign"
    assert _committed(project, "0.15.1-SNAPSHOT") == "0.15.1-SNAPSHOT"


@rows("Unrelated unstaged work during `uver`")
def test_other_work_stays_outside_the_commit(project: World) -> None:
    """It is named, and still there."""
    (project.root / NOTES).write_bytes(b"edited\n")
    run = project.run("snapshot", _NEXT)
    made = project.simulation.files_of(project.simulation.facts.refs[MAIN])
    assert (run.status, "left out of the snapshot: notes.txt (.M)" in run.err) == (0, True)
    assert ((project.root / NOTES).read_bytes(), project.simulation.facts.blobs[made[NOTES].object_id]) == (b"edited\n", b"mine\n")


@rows("Snapshot commit fails")
def test_a_failed_commit_puts_the_version_back(project: World) -> None:
    """Status 1, and the project as it was."""
    before = project.release.state()
    project.simulation.fail("commit", OSError("no commit today"))
    run = project.run("snapshot", _NEXT)
    assert (run.status, project.release.state(), project.record().state) == (EXECUTION, before, State.RESTORED)
    assert run.err.endswith("snapshot outcome: restored 0.16.0-SNAPSHOT (status 1)\n")


# Builds.


@rows("`build.bat snap patch`")
def test_a_build_that_makes_a_snapshot_ends_there(project: World) -> None:
    """Its handoff says that the work is done, so `build.bat` runs neither its gate nor `post`."""
    _of(project).at("0.15.0 -- Lantern")
    _of(project).tag("v0.15.0")
    handoff = project.build.handoff(project.run("pre", "snap", "patch"))
    assert (handoff.version, handoff.snapshot_done, handoff.gate_token) == ("0.15.1-SNAPSHOT", True, "")
    assert project.record().state is State.COMMITTED


@rows("`build.bat snap rel` or `snap prj_error` or `snap -k x`")
@pytest.mark.parametrize("words", [("rel",), ("prj_error",), ("-k", "x")])
def test_a_snapshot_takes_no_other_word(project: World, words: tuple[str, ...]) -> None:
    """Nothing is changed."""
    assert "'snap' takes a level at most" in project.refused("pre", "snap", *words)


@rows('`build.bat rel_title "X"`')
def test_a_title_belongs_to_the_version_file(project: World) -> None:
    """The word is refused, and says where the title is now."""
    message = project.refused("pre", "rel_title", "X")
    assert ("rel_title" in message, VERSION in message) == (True, True)


@rows("`build.bat prj_error`")
def test_a_deliberate_failure_restores_a_release(project: World) -> None:
    """The handoff asks the build to fail after its gate, and the red result undoes the release."""
    before = project.release.state()
    project.prepare("rel", "prj_error")
    assert project.handoff is not None
    assert project.handoff.must_fail
    assert (project.gate(1).status, project.release.state(), project.stage()) == (EXECUTION, before, None)


@rows("`b snap` whose handoff cannot be called after the snapshot commit")
def test_a_handoff_lost_after_the_commit(project: World) -> None:
    """The snapshot stays, and the build stops without a gate."""
    def fail(_handoff: Handoff) -> None:
        message = "the disk is full"
        raise ManagedWriteError(message)

    project.build.publish = fail
    run = project.run("pre", "snap", _NEXT)
    commit = project.simulation.facts.refs[MAIN]
    assert (run.status, run.out, project.record().state) == (EXECUTION, "", State.COMMITTED)
    assert f"the snapshot {_NEXT} is committed as {commit} and stays; only its handoff failed, so this build stops: the disk is full" in run.err


# eof
