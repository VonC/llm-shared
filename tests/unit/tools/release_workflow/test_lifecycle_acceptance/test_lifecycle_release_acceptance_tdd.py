"""A whole release, from `pre rel` to the result of its gate, each command through the dispatcher.

Step 14 of v0.14.0 build-release-lifecycle, acceptance criteria AC2, AC3 and AC4
with the durable gate result of AC15. Every annotation is classified at the
stage it reached: only a green gate on the release it tested makes it valid.
"""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.git_write_simulation import FILE_MODE, MAIN
from tests.unit.tools.release_workflow.lifecycle_acceptance_support import (
    CHANGELOG,
    EXECUTION,
    INCOMPLETE,
    INVALID,
    NOTES,
    RELEASE_TAG,
    UNRELATED,
    VERSION,
    World,
    awaiting,
    world,
)
from tests.unit.tools.release_workflow.lifecycle_support import (
    ID,
    OWNER,
    Stopped,
)
from tests.unit.tools.release_workflow.post_support import MESSAGE
from tests.unit.tools.release_workflow.pre_support import BUILD_PROCESS
from tests.unit.tools.release_workflow.preflight_support import (
    RELEASED_TAG,
)
from tests.unit.tools.release_workflow.test_lifecycle_acceptance.acceptance_rows import (
    case,
    rows,
)
from tests.unit.tools.release_workflow.version_support import (
    crlf,
    pyproject_toml,
    uv_lock,
)
from tools.release_workflow import bootstrap
from tools.release_workflow.changelog.inputs import RECORD
from tools.release_workflow.git_index import IndexEntry
from tools.release_workflow.lifecycle.record import IntentKind, IntentState, State
from tools.release_workflow.lifecycle.transaction import RECORD_NAME, directory_name
from tools.release_workflow.windows_process import ProcessIdentity

if TYPE_CHECKING:
    from collections.abc import Callable

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow.lifecycle.record import TransactionRecord

_MESSAGE = "2026-12-16 -- Groundhog Signs the Ledger\n\nThe ledger is signed.\n\nRelease tooling: llm-shared v0.14.0-4-gabc1234\n"
_MARKER = "refs/tags/v0.15.0-SNAPSHOT"
_THIRD = IndexEntry(FILE_MODE, "9" * 40)
# The tooling is a checkout of its own, or the project that releases itself.
_SEPARATE, _ITSELF = "separate", "itself"


@pytest.fixture
def project(git_sandbox: GitSandbox, lock_facts: LockFacts) -> World:
    """A project whose changelog a person writes."""
    return world(git_sandbox, lock_facts)


@pytest.fixture
def generated(git_sandbox: GitSandbox, lock_facts: LockFacts) -> World:
    """A project whose changelog the engine writes."""
    return world(git_sandbox, lock_facts, curated=False)


@pytest.fixture
def pending(git_sandbox: GitSandbox, lock_facts: LockFacts) -> World:
    """A release that awaits its gate."""
    return awaiting(git_sandbox, lock_facts)


# The commit and the tag of a prepared release.


@rows("Successful release, generated mode", "Curated mode | Section validated")
@pytest.mark.parametrize("curated", [True, False])
def test_a_release_is_one_commit_and_one_tag(git_sandbox: GitSandbox, lock_facts: LockFacts, *, curated: bool) -> None:
    """Only the owned paths move, and the annotation is unvalidated."""
    found = world(git_sandbox, lock_facts, curated=curated)
    facts, head = found.simulation.facts, found.simulation.facts.refs[MAIN]
    found.prepare("rel")
    made, before = found.simulation.files_of(facts.refs[MAIN]), found.simulation.files_of(head)
    commit = facts.commits[facts.refs[MAIN]]
    assert (commit.message, commit.parent) == ("chore(release): set new 'v0.15.0'\n", head)
    assert {name for name in made if made[name] != before.get(name)} == ({VERSION} if curated else {VERSION, CHANGELOG, RECORD})
    tag = found.simulation.objects(found.root).read_tag(facts.refs[RELEASE_TAG])
    assert (tag.name, tag.target, tag.message) == ("v0.15.0", facts.refs[MAIN], _MESSAGE)


@rows("Every prepared and finalized annotation the engine writes")
def test_a_green_gate_adds_one_line_to_the_tag(project: World) -> None:
    """The tag the release really made keeps everything else, and only then counts as a release."""
    project.prepare("rel")
    facts, objects = project.simulation.facts, project.simulation.objects(project.root)
    tag = objects.read_tag(facts.refs[RELEASE_TAG])
    run = project.gate(0)
    assert (run.status, project.stage(), project.record().state) == (0, "validated", State.VALIDATED)
    assert objects.read_tag(facts.refs[RELEASE_TAG]) == replace(tag, message=f"{_MESSAGE}[valid]\n")


@rows("Curated mode | Section validated")
def test_a_curated_section_is_required(project: World) -> None:
    """A changelog without the section of the release stops it."""
    project.release.project.commit({CHANGELOG: b"# Changelog\n\n## 0.14.0\n\n- Lit.\n"})
    assert "0.15.0" in project.refused("pre", "rel")


@rows("`uv.lock` with the clean filter among the owned paths")
def test_the_commit_stores_what_git_add_would(project: World) -> None:
    """The planned bytes go through the filter; the working file keeps its own line endings."""
    project.simulation.facts.filters["uv.lock"] = lambda content: content.replace(b"\r\n", b"\n")
    project.release.project.commit({"pyproject.toml": pyproject_toml("0.15.0"), "uv.lock": crlf(uv_lock("0.15.0"))})
    assert project.run("snapshot", "0.16.0-SNAPSHOT").status == 0
    entry = project.simulation.files_of(project.simulation.facts.refs[MAIN])["uv.lock"]
    assert (project.root / "uv.lock").read_bytes() == crlf(uv_lock("0.16.0"))
    assert project.simulation.facts.blobs[entry.object_id] == uv_lock("0.16.0")
    assert project.simulation.queries(project.root).status() == ()


@rows("`CHANGELOG.md` edited by another process after the changelog write")
def test_an_edit_before_the_commit_stops_the_release(generated: World) -> None:
    """The file is named as a conflict and kept, and nothing is committed."""
    head = generated.simulation.facts.refs[MAIN]

    def edit(record: TransactionRecord) -> None:
        if record.intents and (record.intents[-1].element, record.intents[-1].state) == ("changelog", IntentState.APPLIED):
            (generated.root / CHANGELOG).write_bytes(b"mine\n")

    generated.release.writes.after = edit
    run = generated.run("pre", "rel")
    assert (run.status, run.out) == (INCOMPLETE, "")
    assert f"files changed while the release was prepared: {CHANGELOG}" in run.err
    assert f"conflict: {generated.root / CHANGELOG}" in run.err
    assert ((generated.root / CHANGELOG).read_bytes(), generated.simulation.facts.refs[MAIN], generated.stage()) == (b"mine\n", head, None)


@rows("An owned index entry staged by another process before the index update")
def test_an_entry_staged_meanwhile_is_never_replaced(project: World) -> None:
    """The update refuses as a whole, and the release is undone around the other's entry."""
    head, index = project.simulation.facts.refs[MAIN], project.simulation.index(project.root)

    def stage(record: TransactionRecord) -> None:
        last = record.intents[-1] if record.intents else None
        if last is not None and (last.kind, last.state) == (IntentKind.BRANCH, IntentState.APPLIED):
            project.simulation.stage(project.root, {**index, VERSION: _THIRD})

    project.release.writes.after = stage
    run = project.run("pre", "rel")
    assert (run.status, run.out, VERSION in run.err) == (EXECUTION, "", True)
    assert project.simulation.index(project.root) == {**index, VERSION: _THIRD}
    assert (project.simulation.facts.refs[MAIN], project.stage()) == (head, None)


@rows("Snapshot marker `v0.15.0-SNAPSHOT` on HEAD")
def test_a_marker_on_head_is_no_release(generated: World) -> None:
    """It stays, and the changelog starts from the last release."""
    head = generated.simulation.facts.refs[MAIN]
    generated.simulation.point(_MARKER, head)
    generated.prepare("rel")
    assert generated.simulation.facts.refs[_MARKER] == head
    first = generated.simulation.objects(generated.root).read_tag(generated.simulation.facts.refs[RELEASED_TAG]).target
    assert {request.arguments[-1] for request in generated.release.project.starter.requests} == {f"{first}..{head}"}


# The result of the gate.


@rows("`b` with a gate status of 0, 1, 2 or 3", "`b` with a gate status of 4, or a negative one")
@pytest.mark.parametrize(("raw", "status"), [(0, 0), (1, 1), (2, 2), (3, 3), (4, 1), (-1, 1)])
def test_an_ordinary_build_ends_with_its_gate(project: World, raw: int, status: int) -> None:
    """The public statuses are kept; any other becomes 1, with the raw value in the message."""
    before = project.release.state()
    project.prepare()
    run = project.gate(raw)
    assert (run.status, project.release.state()) == (status, before)
    assert (f"the gate ended with status {raw}" in run.err) == (raw != status)


def _switched(project: World) -> None:
    """Switch to another branch at the same commit."""
    project.simulation.facts.refs["refs/heads/other"] = project.simulation.facts.refs[MAIN]
    project.simulation.switch("refs/heads/other")


def _staged(project: World) -> None:
    """Stage another content of `version.txt`."""
    project.simulation.stage(project.root, {**project.simulation.index(project.root), VERSION: _THIRD})


def _writes(name: str) -> Callable[[World], None]:
    """Write one file of the project or, when it is not the same place, of its tooling."""
    def write(project: World) -> None:
        path = project.tooling / name
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(b"changed = 1\n")
        project.release.project.tooling_simulation.facts.ignored.add("tools/review_artifact_configuration")

    return write


@pytest.mark.parametrize(("change", "tooling"), [
    case("Green gate, branch switched to another branch at the same commit", _switched, _SEPARATE),
    case("Green gate, staged-only edit of a managed file", _staged, _SEPARATE),
    case("Green gate, engine file edited during llm-shared's own release", _writes("tools/release_workflow/cli.py"), _ITSELF),
    case("Green gate, tracked file outside the engine edited during llm-shared's own release", _writes(NOTES), _ITSELF),
    case("Untracked `.py` file appearing in the engine package during the gate", _writes("tools/release_workflow/late.py"), _SEPARATE),
    case("An ignored `tools/review_artifact_configuration/__init__.py` appearing during the gate",
         _writes("tools/review_artifact_configuration/__init__.py"), _SEPARATE),
])
def test_a_green_gate_on_something_else(git_sandbox: GitSandbox, lock_facts: LockFacts, change: Callable[[World], None], tooling: str) -> None:
    """Status 1: the release keeps its unvalidated annotation and waits, with nothing rolled back."""
    project = awaiting(git_sandbox, lock_facts, own=tooling == _ITSELF)
    change(project)
    before = project.release.state()
    run = project.gate(0)
    assert (run.status, "release outcome: unvalidated v0.15.0 (status 1, gate status 0)" in run.err) == (EXECUTION, True)
    assert (project.stage(), project.record().state, project.release.state()) == ("unvalidated", State.UNVALIDATED, before)


@rows("Green gate, tag replaced by another object")
def test_a_green_gate_under_a_replaced_tag(pending: World) -> None:
    """Nobody knows whose release it is: unresolved, and nothing is rolled back."""
    project = pending
    project.simulation.point(RELEASE_TAG, project.simulation.facts.refs[MAIN])
    before = project.release.state()
    run = project.gate(0)
    assert (run.status, "release outcome: unresolved v0.15.0 (status 1, gate status 0)" in run.err) == (EXECUTION, True)
    assert (project.release.state(), project.record().state) == (before, State.UNRESOLVED)


def _nothing(_project: World) -> None:
    """Change nothing."""


def _output(project: World) -> None:
    """Leave the untracked output of a build."""
    (project.root / "build.log").write_bytes(b"done\n")


def _described_anew(project: World) -> None:
    """Fetch a tag that changes the description of the tooling, not its code."""
    project.release.project.tooling_simulation.facts.description = "v0.14.1-0-gabc1234"


@pytest.mark.parametrize(("change", "tooling", "said"), [
    case("Green gate, identity intact", _nothing, _SEPARATE, ""),
    case("llm-shared's own release, release commit on HEAD, engine unchanged", _nothing, _ITSELF, ""),
    case("Consumer gate writes a tracked file outside the owned paths", _writes("../A/notes.txt"), _SEPARATE,
         f"warning: {NOTES} changed during the gate and is left as it is"),
    case("Another project fetches tags into the shared tooling during the gate", _described_anew, _SEPARATE, ""),
    case("Gate leaves an untracked build output", _output, _SEPARATE, ""),
])
def test_a_green_gate_on_the_release_it_tested(git_sandbox: GitSandbox, lock_facts: LockFacts, change: Callable[[World], None], tooling: str,  # noqa: PLR0913 - one row of the table
                                               said: str) -> None:
    """Validated by one compare and swap, with the trailer of its start; what else the gate wrote is kept, and named when it is tracked."""
    project = awaiting(git_sandbox, lock_facts, own=tooling == _ITSELF)
    change(project)
    files = project.release.state()[0]
    project.simulation.facts.calls.clear()
    run = project.gate(0)
    assert (run.status, project.stage(), project.names().count("move")) == (0, "validated", 1)
    assert "release outcome: validated v0.15.0 (status 0, gate status 0)" in run.err
    assert [line for line in run.err.splitlines() if line.startswith("warning: ")] == ([said] if said else [])
    assert project.simulation.objects(project.root).read_tag(project.simulation.facts.refs[RELEASE_TAG]).message == f"{MESSAGE}[valid]\n"
    assert project.release.state()[0] == files


@rows("Unrelated path kept under the option, unchanged during the gate")
def test_work_kept_out_of_the_release_is_not_reported_again(project: World) -> None:
    """It was already modified when the gate began."""
    (project.root / NOTES).write_bytes(b"edited\n")
    project.prepare("rel", UNRELATED)
    run = project.gate(0)
    assert (run.status, NOTES in run.err, project.stage()) == (0, False, "validated")


# Who may give the result.


@rows("`post 0` with the inherited transaction id from a second window while the gate runs")
def test_another_window_gives_no_result(pending: World) -> None:
    """Another build owner without the token: nothing is recorded, and the build itself still can."""
    pending.build.ancestors = (replace(BUILD_PROCESS, identity=ProcessIdentity(OWNER.pid + 1, OWNER.created)),)
    run = pending.run("post", "0", environment={"release_transaction": pending.variables["release_transaction"]})
    assert (run.status, pending.record().gate, pending.stage()) == (INVALID, None, "unvalidated")
    pending.build.ancestors = (BUILD_PROCESS,)
    assert (pending.gate(0).status, pending.stage()) == (0, "validated")


@rows("`pre` started by a command processor that is not a build-scoped owner")
def test_a_release_needs_the_owner_of_a_build(project: World) -> None:
    """An ordinary command processor is no build: refused before any write."""
    project.build.ancestors = (replace(BUILD_PROCESS, command_line='"C:\\Windows\\System32\\cmd.exe" /k'),)
    assert "a release is prepared only by build.bat" in project.refused("pre", "rel")
    assert not project.home.exists()


@pytest.fixture(scope="module")
def engine() -> dict[str, bytes]:
    """Read every source of the engine once."""
    place = Path(bootstrap.__file__).parent
    return {path.relative_to(place).as_posix(): path.read_bytes() for path in place.rglob("*.py")}


@rows("No push on any path")
def test_no_source_names_a_push(engine: dict[str, bytes]) -> None:
    """The engine never gives that command to Git."""
    assert "lifecycle/preparation.py" in engine
    assert [name for name, source in engine.items() if b'"push"' in source] == []


@rows("No push on any path")
def test_a_release_calls_no_remote(project: World) -> None:
    """With a sufficient tooling, neither the preparation nor the validation reads or writes one."""
    project.simulation.facts.upstream, project.simulation.facts.remote_tags["origin"] = "origin", {}
    project.prepare("rel")
    assert project.gate(0).status == 0
    assert {"fetch_tags", "upstream_of_main"}.isdisjoint(project.names())
    assert project.simulation.facts.remote_tags == {"origin": {}}


# A result is given once, and recorded.


@rows("Red result, then `post --transaction <id> 0`")
def test_a_red_result_stays_red(pending: World) -> None:
    """The release was restored; a later green status validates nothing."""
    assert (pending.gate(1).status, pending.record().state, pending.stage()) == (EXECUTION, State.RESTORED, None)
    pending.end()
    run = pending.retry(0)
    assert (run.status, "is already recorded as 1" in run.err, pending.stage()) == (INVALID, True, None)


@rows("Build interrupted, `post --transaction <id> 0`", "Build killed before `post`, `post --transaction <id> 0`",
      "Intact record without a gate result")
def test_a_release_without_a_result_is_only_recovered(pending: World) -> None:
    """The retry form never gives the first result, and `crel` puts everything back."""
    pending.end()
    assert "has no recorded gate result" in pending.refused("post", "--transaction", pending.record().transaction, "0")
    assert pending.stage() == "unvalidated"
    run = pending.run("recover")
    assert (run.status, pending.record().state, pending.stage()) == (EXECUTION, State.RESTORED, None)


@rows("Record removed by hand")
@pytest.mark.parametrize("command", [("post", "--transaction", ID, "0"), ("recover",)])
def test_without_its_record_a_release_is_never_claimed(pending: World, command: tuple[str, ...]) -> None:
    """Neither command changes anything or reports an outcome."""
    pending.end()
    (pending.home / directory_name(ID) / RECORD_NAME).unlink()
    before = pending.release.state()
    run = pending.run(*command)
    assert (run.status, "outcome" in run.err, pending.release.state(), pending.stage()) == (INVALID, False, before, "unvalidated")


@rows("State `finalizing`, ref still unvalidated, a managed file edited after the stop, then retry")
def test_an_edit_after_a_stop_prevents_the_validation(pending: World) -> None:
    """The process ended before the swap; every check runs again."""
    pending.simulation.fail("move", Stopped())
    pending.stops("post", "0", environment=pending.variables)
    assert pending.record().state is State.FINALIZING
    (pending.root / VERSION).write_bytes(b"0.15.0 -- Other\n")
    assert (pending.retry(0).status, pending.record().state, pending.stage()) == (EXECUTION, State.UNVALIDATED, "unvalidated")


@rows("Interruption between the tag replacement and the completion record, then retry")
def test_a_swap_already_made_is_acknowledged(pending: World) -> None:
    """Status 0 without a second replacement."""
    pending.simulation.fail("move", Stopped(), applied=True)
    pending.stops("post", "0", environment=pending.variables)
    held = pending.simulation.facts.refs[RELEASE_TAG]
    pending.simulation.facts.calls.clear()
    assert (pending.retry(0).status, pending.record().state, pending.stage()) == (0, State.VALIDATED, "validated")
    assert (pending.simulation.facts.refs[RELEASE_TAG], "move" in pending.names()) == (held, False)


# eof
