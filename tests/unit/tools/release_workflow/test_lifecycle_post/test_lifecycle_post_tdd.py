"""What `post` returns to an ordinary build, which first result it accepts, and how it ends a release.

Step 11 of v0.14.0 build-release-lifecycle (design section "Gate result,
finalization and validation"). Every case runs the command through the
dispatcher and reads the project, the record and the lock afterwards.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

import pytest
from hypothesis import given
from hypothesis import strategies as st

from tests.unit.tools.release_workflow.git_write_simulation import MAIN
from tests.unit.tools.release_workflow.lifecycle_support import (
    ID,
    OWNER,
    TAG,
    TOKEN,
    UNRELATED,
    VERSION,
)
from tests.unit.tools.release_workflow.post_support import (
    ENGINE,
    MESSAGE,
    TEMPLATE,
    Posts,
    posts,
)
from tests.unit.tools.release_workflow.pre_support import BUILD_PROCESS
from tests.unit.tools.release_workflow.version_support import run_command
from tools.release_workflow.git_objects import GitObjects
from tools.release_workflow.git_queries import GitQueries
from tools.release_workflow.lifecycle.post import PostPorts, map_gate_status
from tools.release_workflow.lifecycle.record import (
    IntentKind,
    IntentState,
    Outcome,
    State,
)
from tools.release_workflow.lifecycle.restoration import ProjectAccess
from tools.release_workflow.operation_lock import LockState
from tools.release_workflow.process_ancestry import ancestors
from tools.release_workflow.tags import Eligibility, eligibility
from tools.release_workflow.windows_process import ProcessIdentity

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow.git import GitExecutionContext
    from tools.release_workflow.git_objects import RawTag
    from tools.release_workflow.managed_files import ManagedTarget

FAILED, REFUSED, INCOMPLETE = 1, 2, 3
FINISH = f"finish it with post --transaction {ID} 0, or recover it with crel\n"


@pytest.fixture
def release(git_sandbox: GitSandbox, lock_facts: LockFacts) -> Posts:
    """A release that awaits its gate."""
    return posts(git_sandbox, lock_facts)


def _facts(release: Posts) -> tuple[object, ...]:
    """Read everything a refused call may not change."""
    project = release.project
    return project.state(), project.disk(), project.home.view()


# An ordinary build.


@pytest.mark.parametrize(("raw", "status"), [("0", 0), ("1", 1), ("2", 2), ("3", 3), ("4", 1), ("9009", 1), ("-1", 1), ("-1073741510", 1)])
def test_an_ordinary_build_gets_its_gate_status_back(release: Posts, raw: str, status: int) -> None:
    """0 to 3 unchanged, 1 for any other with the raw value on stderr; the pending release beside it is never touched."""
    release.environment.update(release_transaction="", release_gate_token="")
    before = _facts(release)
    run = release.run(raw)
    said = "" if str(status) == raw else f"the gate ended with status {raw}, so the build ends with status 1\n"
    assert (run.status, run.err) == (status, said)
    assert _facts(release) == before


@given(raw=st.integers())
def test_a_public_status_is_kept_and_every_other_is_one(raw: int) -> None:
    """No gate failure ever becomes a success."""
    assert map_gate_status(raw) == (raw if raw in (0, 1, 2, 3) else 1)


@pytest.mark.parametrize("arguments", [(), ("green",), ("0", "1"), ("0x1",), ("12345678901",)])
def test_a_call_without_one_integer_is_refused(release: Posts, arguments: tuple[str, ...]) -> None:
    """Status 2 before anything is read."""
    before = _facts(release)
    run = release.run(*arguments)
    assert (run.status, "post takes the status of the gate, one integer" in run.err, _facts(release)) == (REFUSED, True, before)


# The first result.


def _no_token(release: Posts) -> None:
    """Give an inherited id alone."""
    del release.environment["release_gate_token"]


def _wrong_token(release: Posts) -> None:
    """Give the token of another build."""
    release.environment["release_gate_token"] = "00" * 16


def _other_owner(release: Posts) -> None:
    """Call from the build of a second window."""
    release.ancestors = (replace(BUILD_PROCESS, identity=ProcessIdentity(OWNER.pid, OWNER.created + 1)),)


def _no_owner(release: Posts) -> None:
    """Call from a prompt that inherited the variables."""
    release.ancestors = ()


def _no_recorded_owner(release: Posts) -> None:
    """Name no build in the record, as none calls."""
    _no_owner(release)
    _rewrite(release, owner=None)


def _no_recorded_token(release: Posts) -> None:
    """Leave the token out of the record."""
    _rewrite(release, token_digest=None)


def _rewrite(release: Posts, **changes: object) -> None:
    """Replace the record on disk, its lock kept as it is."""
    record = replace(release.project.record, **changes)  # pyright: ignore[reportArgumentType] - one helper for every field
    path, = release.project.home.path.glob("a.release-transaction.*/record.json")
    path.write_bytes(record.encode())


@pytest.mark.parametrize("change", [_no_token, _wrong_token, _other_owner, _no_owner, _no_recorded_owner, _no_recorded_token])
def test_only_the_build_that_ran_the_gate_gives_the_first_result(release: Posts, change: Callable[[Posts], None]) -> None:
    """Status 2, green or red: nothing is recorded, validated or restored."""
    change(release)
    before = _facts(release)
    for raw in ("0", "1"):
        run = release.run(raw)
        assert (run.status, run.err.startswith(f"nothing was changed: the release {ID} of v0.15.0 awaits")) == (REFUSED, True)
    assert _facts(release) == before


@pytest.mark.parametrize("identifier", [
    "-", "-" * 32, "20261216T1015a2-8f3c2a91d04e7b65", "20261216T101502-8f3c2a91d04e7b6", "20261216-101502T8f3c2a91d04e7b65", "7f3a9c2e5b1d4e60"])
def test_an_inherited_id_of_another_form_is_refused(release: Posts, identifier: str) -> None:
    """Status 2 without a look at any file."""
    release.environment["release_transaction"] = identifier
    before = _facts(release)
    run = release.run("0")
    assert (run.status, run.err) == (REFUSED, f"nothing was changed: release_transaction holds no transaction id: {identifier!r}\n")
    assert _facts(release) == before


def test_a_stop_before_the_gate_awaits_no_result(release: Posts) -> None:
    """A release that was never handed over takes none."""
    _rewrite(release, history=release.project.record.history[:1])
    run = release.run("0")
    assert (run.status, "is preparing and awaits no gate result" in run.err) == (REFUSED, True)


def test_another_operation_that_holds_the_project_is_contention(release: Posts) -> None:
    """Status 1, with nothing recorded."""
    release.project.resume()
    before = _facts(release)
    run = release.run("0")
    assert (run.status, "another operation holds this project" in run.err, _facts(release)) == (FAILED, True, before)


def test_the_record_is_checked_again_under_the_lock(release: Posts) -> None:
    """The second look finds no build any more: status 2, and the lock is kept again."""
    seen = iter([(BUILD_PROCESS,)])
    release.adjust = lambda ports: replace(ports, ancestors=lambda: next(seen, ()))
    run = release.run("0")
    assert (run.status, "awaits the result of another build" in run.err) == (REFUSED, True)
    assert (release.project.disk().gate, release.project.home.view().state) == (None, LockState.RETAINED)


@pytest.mark.parametrize(("raw", "status", "outcome"), [("0", FAILED, "unresolved"), ("2", INCOMPLETE, "incomplete")])
def test_a_result_that_cannot_be_recorded_changes_nothing(release: Posts, raw: str, status: int, outcome: str) -> None:
    """The record comes first; without it the project stays as it is, and only `crel` remains."""
    ports, before = release.project.ports(), release.project.state()

    def full(_target: object, _content: bytes) -> None:
        message = "the disk is full"
        raise OSError(message)

    vars(release.project)["ports"] = lambda: replace(ports, replace=full)
    run = release.run(raw)
    assert run.status == status
    assert f"the result of the gate, {raw}, was not recorded: the disk is full\n" in run.err
    assert run.err.endswith(f"release outcome: {outcome} v0.15.0 (status {status})\nrecover it with crel\n")
    assert (release.project.state(), release.project.disk().gate) == (before, None)


# A green gate.


def test_a_green_gate_marks_the_release_valid(release: Posts) -> None:
    """The same tag with one line more, moved once under the repository mutex, after one status listing."""
    project = release.project
    known = project.simulation.objects(project.root).read_tag(project.tag)
    project.simulation.facts.calls.clear()
    run = release.run("0")
    assert run.status == 0
    assert run.err.startswith("release outcome: validated v0.15.0 (status 0, gate status 0)\nthe release left these engine files; ")
    names = [call[0] for call in project.simulation.facts.calls]
    assert names[names.index("mutex"):names.index("released") + 1] == ["mutex", "move", "released"]
    assert (names.count("move"), names.count("status")) == (1, 1)
    valid = project.simulation.objects(project.root).read_tag(project.simulation.facts.refs[TAG])
    assert valid == replace(known, message=f"{MESSAGE}[valid]\n")
    assert (eligibility(known.message), eligibility(valid.message)) == (Eligibility.UNVALIDATED, Eligibility.VALIDATED)


def test_a_validated_release_is_finished(release: Posts) -> None:
    """Its record names both tag objects and every state it went through, and its lock is released."""
    project = release.project
    release.run("0")
    record = project.disk()
    assert [step.state for step in record.history[1:]] == [State.AWAITING_GATE, State.FINALIZING, State.VALIDATED]
    final = record.intent(IntentKind.FINALIZATION, TAG)
    assert final is not None
    assert (final.expected, final.intended, final.state) == (project.tag, project.simulation.facts.refs[TAG], IntentState.APPLIED)
    assert project.home.view().state is LockState.ABSENT


def test_the_token_never_leaves_the_environment(release: Posts) -> None:
    """Neither the messages nor the record repeat it."""
    run = release.run("0")
    assert TOKEN not in run.err + release.project.disk().encode().decode()


def test_the_raw_value_is_recorded_before_anything_moves(release: Posts) -> None:
    """The first version written after the lock is taken holds the result."""
    seen: list[tuple[int | None, bool]] = []
    ports = release.project.ports()

    def spy(target: ManagedTarget, content: bytes) -> None:
        ports.replace(target, content)
        record = release.project.disk()
        seen.append((None if record.gate is None else record.gate.raw, release.project.simulation.facts.refs[TAG] == release.project.tag))

    vars(release.project)["ports"] = lambda: replace(ports, replace=spy)
    release.run("0")
    assert seen[0] == (0, True)


def test_other_files_the_gate_wrote_are_named_and_kept(release: Posts) -> None:
    """The release is validated, and the warning comes first."""
    release.project.write(UNRELATED, b"written by the gate\n")
    run = release.run("0")
    assert (run.status, run.err.splitlines()[0]) == (0, f"warning: {UNRELATED} changed during the gate and is left as it is")
    assert (release.project.root / UNRELATED).read_bytes() == b"written by the gate\n"


def test_a_release_that_changed_is_not_validated(release: Posts) -> None:
    """Status 1: nothing rolled back, the lock kept, and both ways on named."""
    release.project.write(VERSION, b"0.15.0 -- Other\n")
    before = release.project.state()
    run = release.run("0")
    assert run.status == FAILED
    assert run.err.startswith(f"the release was not validated: {VERSION}: expected SHA-256 ")
    assert run.err.endswith(f"release outcome: unvalidated v0.15.0 (status 1, gate status 0)\n{FINISH}")
    assert (release.project.state(), release.project.disk().state, release.project.home.view().state) == (before, State.UNVALIDATED, LockState.RETAINED)


@pytest.mark.parametrize("path", [TEMPLATE, ENGINE])
def test_a_tooling_that_releases_itself_must_not_change(git_sandbox: GitSandbox, lock_facts: LockFacts, path: str) -> None:
    """Its rules template or its engine, edited during the gate, leaves the release unvalidated."""
    release = posts(git_sandbox, lock_facts, own=True)
    release.edit_tooling(path, b"changed\n")
    run = release.run("0")
    assert (run.status, f"found {path}: a tracked difference appeared" in run.err, release.project.disk().state) == (FAILED, True, State.UNVALIDATED)


def test_a_tooling_releases_itself_with_the_trailer_of_its_start(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """A tag fetched meanwhile changes its description, not the trailer."""
    release = posts(git_sandbox, lock_facts, own=True)
    release.project.simulation.facts.description = "v0.15.0-0-gabc1234"
    assert release.run("0").status == 0
    assert release.message() == f"{MESSAGE}[valid]\n"


# Finalization failures.


def _missing_tag(release: Posts) -> None:
    """Delete the tag."""
    release.project.simulation.point(TAG, None)


def _replaced_tag(release: Posts) -> None:
    """Replace it by another object."""
    release.project.simulation.point(TAG, release.project.commit)


@pytest.mark.parametrize("change", [_missing_tag, _replaced_tag])
def test_a_tag_that_is_not_the_release_s_own_is_left_alone(release: Posts, change: Callable[[Posts], None]) -> None:
    """Unresolved, status 1, nothing rolled back."""
    change(release)
    before = release.project.state()
    run = release.run("0")
    assert (run.status, "release outcome: unresolved v0.15.0 (status 1, gate status 0)" in run.err) == (FAILED, True)
    assert (release.project.state(), release.project.disk().state) == (before, State.UNRESOLVED)


def _refused_move(release: Posts) -> None:
    """Let the compare and swap fail before its effect."""
    release.project.simulation.fail("move", ValueError("the ref is locked"))


def _busy(release: Posts) -> None:
    """Let another run hold the repository."""
    release.project.busy = True


def _unread_status(release: Posts) -> None:
    """Let Git refuse the listing of the tooling."""
    release.tooling_simulation.fail("status", ValueError("Git refused"))


@pytest.mark.parametrize(("change", "words"), [
    (_refused_move, "the ref is locked"), (_busy, "another release operation still holds the repository"), (_unread_status, "Git refused")])
def test_a_finalization_that_fails_keeps_the_exact_tag(release: Posts, change: Callable[[Posts], None], words: str) -> None:
    """Unvalidated, status 1, with the cause."""
    change(release)
    before = release.project.state()
    run = release.run("0")
    assert (run.status, f"the release was not validated: {words}\n" in run.err, release.project.state()) == (FAILED, True, before)
    assert release.project.disk().state is State.UNVALIDATED


def test_a_tag_replaced_just_before_the_swap_is_unresolved(release: Posts) -> None:
    """Git refuses the move, and the object it found stays."""
    project = release.project
    access = project.access()

    def replaced(ref: str, new: str, expected: str) -> None:
        project.simulation.point(ref, project.commit)
        project.simulation.refs(project.root).move(ref, new, expected)

    refs = access.refs
    object.__setattr__(refs, "move", replaced)
    vars(project)["access"] = lambda: access
    run = release.run("0")
    assert (run.status, project.disk().state, project.simulation.facts.refs[TAG]) == (FAILED, State.UNRESOLVED, project.commit)
    final = project.disk().intent(IntentKind.FINALIZATION, TAG)
    assert (final is not None and final.state, project.simulation.facts.refs[MAIN]) == (IntentState.PROVED_FAILED, project.commit)


def test_an_error_after_the_swap_does_not_hide_a_valid_tag(release: Posts) -> None:
    """The tag decides, not the error."""
    release.project.simulation.fail("move", ValueError("the connection was lost"), applied=True)
    run = release.run("0")
    assert (run.status, release.project.disk().state) == (0, State.VALIDATED)
    assert "the connection was lost" in run.err


def test_a_tag_that_cannot_be_read_proves_nothing(release: Posts) -> None:
    """Unresolved."""
    project = release.project
    access = project.access()

    def unreadable(ref: str) -> str | None:
        message = f"cannot read {ref}"
        raise ValueError(message)

    object.__setattr__(access.refs, "read", unreadable)
    vars(project)["access"] = lambda: access
    run = release.run("0")
    assert (run.status, project.disk().state, f"cannot read {TAG}" in run.err) == (FAILED, State.UNRESOLVED, True)


def test_a_tag_object_that_does_not_read_back_moves_no_ref(release: Posts) -> None:
    """The stored object is proved before the ref names it."""
    facts, stored = release.project.simulation.facts, release.project.simulation.objects(release.project.root)
    known = stored.read_tag(release.project.tag)
    objects = release.project.simulation.objects(release.project.root)

    def other(_name: str) -> RawTag:
        return known

    def store(_git: GitExecutionContext, _cwd: Path) -> GitObjects:
        return objects

    object.__setattr__(objects, "read_tag", other)
    release.adjust = lambda ports: replace(ports, objects=store)
    run = release.run("0")
    assert (run.status, "does not read back as it was written" in run.err, facts.refs[TAG]) == (FAILED, True, release.project.tag)
    assert [step.state for step in release.project.disk().history[1:]] == [State.AWAITING_GATE, State.UNVALIDATED]


def test_a_valid_tag_whose_record_fails_is_only_acknowledged_later(release: Posts) -> None:
    """The last state cannot be written: unresolved for now, and the next call finishes without a second replacement."""
    ports, failed = release.project.ports(), [False]

    def once(target: ManagedTarget, content: bytes) -> None:
        if not failed[0] and b'"validated"' in content:
            failed[0] = True
            message = "the disk is full"
            raise OSError(message)
        ports.replace(target, content)

    vars(release.project)["ports"] = lambda: replace(ports, replace=once)
    run = release.run("0")
    assert (run.status, release.project.disk().state) == (FAILED, State.FINALIZING)
    assert "the record still says finalizing: the disk is full\n" in run.err
    assert run.err.endswith(f"release outcome: unresolved v0.15.0 (status 1, gate status 0)\n{FINISH}")
    valid = release.project.simulation.facts.refs[TAG]
    assert (release.retry(0).status, release.project.simulation.facts.refs[TAG], release.project.disk().state) == (0, valid, State.VALIDATED)


# A red gate.


@pytest.mark.parametrize("raw", [1, 2, 9009, -1073741510])
def test_a_red_gate_undoes_the_release(git_sandbox: GitSandbox, lock_facts: LockFacts, raw: int) -> None:
    """Whatever the raw status, restored is status 1; the raw one stays in the report and the record."""
    release = posts(git_sandbox, lock_facts)
    run = release.run(str(raw))
    assert (run.status, run.err) == (FAILED, f"the release stopped: its gate ended with status {raw}\n"
                                             f"release outcome: restored v0.15.0 (status 1, gate status {raw})\n")
    refs, index, files = release.project.state()
    assert (refs, files[VERSION], index[VERSION]) == ({MAIN: release.project.head}, b"0.15.0-SNAPSHOT -- Title\n",
                                                     release.project.record.paths[0].baseline.index)
    record = release.project.disk()
    assert (record.state, record.gate and record.gate.raw, release.project.home.view().state) == (State.RESTORED, raw, LockState.ABSENT)


def test_a_red_gate_that_cannot_be_undone_is_incomplete(release: Posts) -> None:
    """A file edited since: status 3, nothing restored, and `crel` named."""
    release.project.write(VERSION, b"mine\n")
    before = release.project.state()
    run = release.run("2")
    assert (run.status, release.project.state(), release.project.disk().state) == (INCOMPLETE, before, State.RESTORATION_INCOMPLETE)
    assert "release outcome: incomplete v0.15.0 (status 3, gate status 2)" in run.err
    assert run.err.endswith("is not finished; recover it with crel\n")


def test_the_outcome_of_each_final_state_has_the_same_name() -> None:
    """The proof of the tag names the state it records."""
    for outcome in (Outcome.VALIDATED, Outcome.UNVALIDATED, Outcome.UNRESOLVED):
        assert State(outcome.value).outcome is outcome


def test_the_shipped_boundaries_are_the_real_ones() -> None:
    """The project's own adapters and the processes above this one."""
    ports = PostPorts()
    assert (ports.access, ports.objects, ports.queries, ports.ancestors) == (ProjectAccess.of, GitObjects, GitQueries, ancestors)


def test_the_shipped_handler_reaches_the_command(git_sandbox: GitSandbox) -> None:
    """The public registry ends an ordinary build with its gate status, and leaves no trace."""
    run = run_command(git_sandbox, ["post", "3"])
    assert (run.status, run.out, (git_sandbox.home / "A/.reviews").exists()) == (3, "", False)


# eof
