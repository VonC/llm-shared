"""When `crel` recovers, when it refuses, and what a pending release stops.

Step 14 of v0.14.0 build-release-lifecycle, acceptance criteria AC6 and AC12.
A release is recovered once nothing can still write its result: its build is
proved dead and its lock is free, or belonged to a process that ended.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.git_write_simulation import MAIN
from tests.unit.tools.release_workflow.lifecycle_acceptance_support import (
    CHANGELOG,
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
    OTHER_ID,
    OWNER,
    Stopped,
    reach,
    record_at,
)
from tests.unit.tools.release_workflow.test_lifecycle_acceptance.acceptance_rows import (
    case,
    rows,
)
from tools.release_workflow.lifecycle.record import IntentKind, IntentState, State
from tools.release_workflow.lifecycle.transaction import RECORD_NAME, directory_name
from tools.release_workflow.managed_evidence import CHANGELOG_DOMAIN
from tools.release_workflow.operation_lock import LockState, OperationLock
from tools.release_workflow.windows_process import ProcessState

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow.lifecycle.record import TransactionRecord

_RESTORED = "release outcome: restored v0.15.0 (status 1)\n"


@pytest.fixture
def project(git_sandbox: GitSandbox, lock_facts: LockFacts) -> World:
    """A project whose changelog a person writes."""
    return world(git_sandbox, lock_facts)


@pytest.fixture
def pending(git_sandbox: GitSandbox, lock_facts: LockFacts) -> World:
    """A release that awaits its gate, its build still running."""
    return awaiting(git_sandbox, lock_facts)


def _stop(*_arguments: object, **_options: object) -> None:
    """End the process here."""
    raise Stopped


# The build and its gate.


@pytest.mark.parametrize(("state", "inside", "said"), [
    case("`crel` from another window while the gate runs", ProcessState.ALIVE, {}, "still runs"),
    case("The gate calls a batch file that runs `crel` inside the same build owner", ProcessState.ALIVE, {"release_transaction": ID}, "still runs"),
    case("Process probe cannot tell whether the build owner lives", ProcessState.UNKNOWN, {}, "may still run"),
])
def test_a_gate_that_may_still_run_prevents_the_recovery(pending: World, state: ProcessState, inside: dict[str, str], said: str) -> None:
    """The message names the build, and nothing is changed, whoever asks."""
    pending.release.facts.states[OWNER.pid] = state
    before, files = pending.release.state(), pending.files()
    run = pending.run("recover", environment=inside)
    assert (run.status, f"its build, process {OWNER.pid}, {said}; nothing was changed" in run.err) == (INVALID, True)
    assert (pending.release.state(), pending.files(), pending.record().state) == (before, files, State.AWAITING_GATE)


@rows("Record in `awaiting-gate` naming no build owner, then `crel`")
def test_a_release_without_an_owner_is_unsafe(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Nothing can prove that its gate ended."""
    found = awaiting(git_sandbox, lock_facts, saved=False)
    found.declared.save(replace(found.declared.record, owner=None))
    assert "its record names no build" in found.refused("recover")


@rows("Build killed between `pre` and `post`, then `crel`")
def test_a_killed_build_is_recovered(pending: World) -> None:
    """Every element was checked, and the lock is free again."""
    pending.end()
    run = pending.run("recover")
    assert (run.status, run.err, pending.original()) == (EXECUTION, _RESTORED, True)
    assert (pending.record().state, pending.release.lock().state) == (State.RESTORED, LockState.ABSENT)


@rows("Same, then the user edits `CHANGELOG.md`, then `crel`")
def test_an_edit_after_the_kill_is_a_conflict(pending: World) -> None:
    """It is named with the copy of the original, and nothing is put back around it."""
    pending.end()
    (pending.root / CHANGELOG).write_bytes(b"# Mine\n")
    before = pending.release.state()
    run = pending.run("recover")
    assert (run.status, pending.release.state()) == (INCOMPLETE, before)
    line, = (line for line in run.err.splitlines() if line.startswith("conflict: "))
    assert (str(pending.root / CHANGELOG) in line, "its original is retained at" in line) == (True, True)


@rows("`recover` run twice")
def test_a_second_recovery_changes_nothing(pending: World) -> None:
    """Nothing is pending any more."""
    pending.end()
    assert pending.run("recover").status == EXECUTION
    assert "there is nothing to recover" in pending.refused("recover", status=0)


# What a recovery needs, and does not need.


def _recover(pending: World) -> tuple[int, str]:
    """Recover once the build ended."""
    pending.end()
    return pending.run("recover").status, "restored"


def _validate(pending: World) -> tuple[int, str]:
    """Give a green result."""
    return EXECUTION - pending.gate(0).status, "validated"


def _retry(pending: World) -> tuple[int, str]:
    """Stop once the result is recorded, then give it again."""
    pending.simulation.fail("move", Stopped())
    pending.stops("post", "0", environment=pending.variables)
    return EXECUTION - pending.retry(0).status, "validated"


@rows("Release `post`, its retry and `recover` with the tooling's remote unreachable")
@pytest.mark.parametrize("settle", [_validate, _retry, _recover])
def test_a_release_is_settled_without_its_remote(pending: World, settle: Callable[[World], tuple[int, str]]) -> None:
    """Each command works from the record and the evidence, and calls no remote."""
    tooling = pending.release.project.tooling_simulation
    tooling.facts.upstream = "origin"
    tooling.fail("fetch_tags", OSError("the remote cannot be reached"))
    pending.simulation.facts.calls.clear()
    status, state = settle(pending)
    assert (status, str(pending.record().state)) == (EXECUTION, state)
    assert "fetch_tags" not in pending.names()


@rows("Pending record written by a newer record schema, then `recover`")
def test_a_newer_record_needs_its_own_tooling(pending: World) -> None:
    """The schema and the tooling that wrote it are named."""
    pending.end()
    path = pending.home / directory_name(ID) / RECORD_NAME
    newer = path.read_bytes().replace(b'"schema": 1', b'"schema": 2')
    path.write_bytes(newer)
    assert "has schema 2, written by v0.13.0-4-gabc1234-dirty" in pending.refused("recover")
    assert path.read_bytes() == newer


# A process that ended while it held the lock.


def _started(found: World) -> None:
    """Release, with a stop in the middle, and leave the lock to a dead process."""
    before = found.release.state()
    found.stops("pre", "rel")
    assert found.release.lock().state is LockState.HELD
    _settled(found, before, _RESTORED)


def _settled(found: World, before: object, outcome: str) -> None:
    """Recover in another process, which must put everything back."""
    found.release.writes.after = found.release.recorder.after = None
    run = found.run("recover")
    assert (run.status, run.err) == (EXECUTION, outcome)
    assert (found.release.state(), found.record().state, found.release.lock().state) == (before, State.RESTORED, LockState.ABSENT)


@rows("Release killed in `preparing` after a version write, before any build owner was recorded")
def test_a_preparation_killed_after_a_write_is_recovered(project: World) -> None:
    """The lock of the dead `pre` is taken over."""
    project.release.recorder.after = _stop
    _started(project)


@rows("Direct `uver minor` killed after `version.txt` was written, then `crel`")
def test_a_snapshot_killed_after_its_write_is_recovered(project: World) -> None:
    """It never had a build: its own process is the one that ended."""
    before = project.release.state()
    project.release.recorder.after = _stop
    project.stops("snapshot", "0.16.0-SNAPSHOT")
    assert (project.root / VERSION).read_bytes().startswith(b"0.16.0-SNAPSHOT --")
    _settled(project, before, "snapshot outcome: restored 0.16.0-SNAPSHOT (status 1)\n")


@rows("Stop between saving the capability and retaining the lock, then `crel`")
def test_a_stop_before_the_lock_is_kept_is_recovered(project: World, monkeypatch: pytest.MonkeyPatch) -> None:
    """The record already awaits a gate that never began."""
    before = project.release.state()
    with monkeypatch.context() as patch:
        patch.setattr(OperationLock, "retain", _stop)
        project.stops("pre", "rel")
    assert (project.record().state, project.record().capability is None) == (State.AWAITING_GATE, False)
    _settled(project, before, _RESTORED)


@rows("Stop after `post` transferred the lock and before it retained it again, then retry")
def test_a_stop_of_post_is_retried(pending: World) -> None:
    """The result was recorded, so the dead process's lock and the record are enough."""
    def stop(record: TransactionRecord) -> None:
        if record.gate is not None:
            raise Stopped

    pending.release.writes.after = stop
    pending.stops("post", "0", environment=pending.variables)
    assert pending.release.lock().state is LockState.HELD
    pending.release.writes.after = None
    assert (pending.retry(0).status, pending.stage(), pending.release.lock().state) == (0, "validated", LockState.ABSENT)


def _at(place: tuple[IntentKind, str, IntentState] | None) -> Callable[[TransactionRecord], None]:
    """End the process once the record holds this intent last, or none for the first record."""
    def stop(record: TransactionRecord) -> None:
        last = record.intents[-1] if record.intents else None
        if (None if last is None else (last.kind, last.element, last.state)) == place:
            raise Stopped

    return stop


@pytest.mark.parametrize("place", [
    case("A stop right after the initial record was written, then `recover`", None),
    case("A stop after the version files were written and before the changelog was marked started", (IntentKind.DOMAIN, "version", IntentState.APPLIED)),
    case("A stop after the changelog was marked started and before its evidence was created",
         (IntentKind.DOMAIN, "changelog", IntentState.POSSIBLY_APPLIED)),
])
def test_only_evidence_that_is_due_is_asked_for(git_sandbox: GitSandbox, lock_facts: LockFacts, place: tuple[IntentKind, str, IntentState] | None) -> None:
    """A changelog not yet written needs none, and the version files come back from theirs."""
    found = world(git_sandbox, lock_facts, curated=False)
    found.release.writes.after = _at(place)
    before = found.release.state()
    found.stops("pre", "rel")
    assert not list(found.home.glob(f"{CHANGELOG_DOMAIN.prefix}*"))
    _settled(found, before, _RESTORED)


@rows("The changelog marked started, its manifest lost, `CHANGELOG.md` holding the planned bytes")
def test_lost_evidence_that_was_due_is_a_conflict(pending: World) -> None:
    """Nothing else says what the file held, so nothing is restored."""
    pending.end()
    next(pending.home.glob(f"{CHANGELOG_DOMAIN.prefix}*/manifest.json")).unlink()
    before = pending.release.state()
    run = pending.run("recover")
    assert (run.status, "its changelog-transition evidence is missing" in run.err, pending.release.state()) == (INCOMPLETE, True, before)


# Other tags.


@rows("Snapshot marker or valid release is the newest tag by creation date, `crel`")
def test_the_newest_tag_is_never_what_decides(pending: World) -> None:
    """Only the tag the record names goes."""
    others = {"refs/tags/v0.15.0-SNAPSHOT": pending.declared.commit, "refs/tags/v0.15.1": pending.declared.commit}
    pending.simulation.facts.refs.update(others)
    pending.end()
    assert pending.run("recover").status == EXECUTION
    assert pending.simulation.facts.refs == {MAIN: pending.declared.head, **others}


@rows("`v2.3.1-SNAPSHOT` reachable with commits after it")
def test_a_marker_never_gives_the_commit_count(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """The range of the changelog counts from the last release, below the marker."""
    found = world(git_sandbox, lock_facts, curated=False)
    facts = found.simulation.facts
    facts.refs["refs/tags/v2.3.1-SNAPSHOT"] = facts.refs[MAIN]
    found.release.project.commit({"notes.txt": b"later\n"})
    run = found.run("changelog")
    line, = (line for line in run.out.splitlines() if line.startswith("rendered "))
    assert (run.status, line) == (0, "rendered 0.15.0-SNAPSHOT range=v0.14.0..HEAD commits=2")


# What a pending release stops.


@rows("Pending `unvalidated` release, then `b`")
def test_an_ordinary_build_only_warns(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """One warning names the release and both ways out."""
    found = awaiting(git_sandbox, lock_facts, saved=False)
    record = found.declared.record
    found.declared.save(reach(replace(record, history=record.history[:1]), State.UNVALIDATED))
    found.end()
    found.another_build()
    run = found.run("pre")
    warning, = (line for line in run.err.splitlines() if line.startswith("warning: "))
    assert (run.status, all(words in warning for words in (ID, "v0.15.0", "post --transaction", "crel"))) == (0, True)


@rows("Pending release, then `brel` or `uver` or `b snap`")
@pytest.mark.parametrize("command", [("pre", "rel"), ("snapshot", "minor"), ("pre", "snap", "minor")])
def test_another_writer_is_refused(pending: World, command: Sequence[str]) -> None:
    """Before any change, with the release that stands in the way."""
    pending.end()
    pending.another_build()
    assert ID in pending.refused(*command)


@rows("Pending release, then `cleanup`")
def test_a_pending_release_keeps_its_files(pending: World) -> None:
    """They are not listed, and the release is named."""
    pending.end()
    run = pending.run("cleanup")
    assert (run.status, run.out) == (0, "0 engine files, 0 bytes in all\n")
    assert f"the release {ID} of v0.15.0 is pending (awaiting-gate)" in run.err


@rows("Restored release kept only for cleanup, then `brel`")
def test_a_restored_release_stops_nothing(project: World) -> None:
    """Its record only waits to be deleted."""
    directory = project.home / directory_name(OTHER_ID)
    directory.mkdir(parents=True)
    (project.home / ".gitignore").write_bytes(b"*\n")
    (directory / RECORD_NAME).write_bytes(record_at(project.root, State.RESTORED, identifier=OTHER_ID).encode())
    assert (project.root / VERSION).read_bytes() == SNAPSHOT_TEXT
    project.prepare("rel")
    assert project.eligibility(project.simulation.facts.refs[RELEASE_TAG]) == "unvalidated"


# eof
