"""What `pre` hands to an ordinary build and to a release, what it refuses, and what it takes back.

Step 10 of v0.14.0 build-release-lifecycle. Step 11 ships the release with
`post`, and Step 12 the snapshot of `snap`: its handoff ends the build, and stays
the only thing that fails once the snapshot is committed.
"""

from __future__ import annotations

import hashlib
from dataclasses import replace
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.git_write_simulation import MAIN
from tests.unit.tools.release_workflow.lifecycle_support import (
    BUILD,
    ID,
    INVOCATION,
    OWNER,
    TOKEN,
    Home,
    Stopped,
    record_at,
)
from tests.unit.tools.release_workflow.managed_transition_support import managed_project
from tests.unit.tools.release_workflow.pre_support import Builds, builds
from tests.unit.tools.release_workflow.preflight_support import SNAPSHOT_TEXT
from tests.unit.tools.release_workflow.preparation_support import RELEASE_TAG
from tests.unit.tools.release_workflow.version_support import run_command
from tools.release_workflow.artifacts import PreparedArtifacts
from tools.release_workflow.invocation import InvocationRequest
from tools.release_workflow.lifecycle.handoff import VARIABLES, Handoff, handoff_name
from tools.release_workflow.lifecycle.pre import PreCommand, PrePorts
from tools.release_workflow.lifecycle.preparation import PreparationPorts
from tools.release_workflow.lifecycle.record import Kind, State, TransactionRecord
from tools.release_workflow.lifecycle.recover import RecoverCommand, RecoverPorts
from tools.release_workflow.lifecycle.transaction import RECORD_NAME, directory_name
from tools.release_workflow.managed_files import ManagedWriteError
from tools.release_workflow.operation_lock import (
    LockState,
    OperationLock,
    inspect_lock,
)
from tools.release_workflow.process_ancestry import ancestors
from tools.release_workflow.windows_process import ProcessState

if TYPE_CHECKING:
    from pathlib import Path

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow.results import OperationResult

EXECUTION, INVALID, INCOMPLETE = 1, 2, 3
# A restored release is no success: `recover` says so with status 1.
RESTORED = 1
TITLE = "Groundhog Signs the Ledger"
NEXT = "0.16.0-SNAPSHOT"
ADMISSION = ".reviews/a.admission.1.txt"


@pytest.fixture
def build(git_sandbox: GitSandbox, lock_facts: LockFacts) -> Builds:
    """One build of a project ready for its release."""
    return builds(git_sandbox, lock_facts)


def _names(build: Builds) -> list[str]:
    """List the artifact home, its ignore file apart; a home nobody made is empty."""
    return sorted(path.name for path in build.home.iterdir() if path.name != ".gitignore") if build.home.is_dir() else []


def _lifecycle(build: Builds) -> Home:
    """Return the artifact home of the project, where a test declares transactions."""
    return Home(managed_project(build.root, {}), build.release.facts)


def _recover(build: Builds) -> OperationResult:
    """Settle the pending release as `crel` does, on the same simulated repository."""
    context = build.release.project.context(InvocationRequest())
    access = build.release.ports(context.artifacts).access
    ports = RecoverPorts(lambda _artifacts, _git: access, build.release.ports(context.artifacts).transaction)
    return RecoverCommand(ports)(context)


# An ordinary build.


def test_an_ordinary_build_gets_eleven_variables_and_nothing_else(build: Builds) -> None:
    """The current version and title, the arguments and a fresh id; no lock, no record, and no file of the project changes."""
    before = build.release.state()
    run = build.run("prj_error", "-k", "a b")
    handoff = build.handoff(run)
    assert handoff == Handoff(BUILD, "0.15.0-SNAPSHOT", TITLE, OWNER, '"-k" "a b"', must_fail=True, non_interactive=True)
    assert _names(build) == [handoff_name(BUILD)]
    assert (build.home / handoff_name(BUILD)).read_text(encoding="utf-8").count("@set ") == 2 * len(VARIABLES)
    assert (run.err, build.release.state()) == ("", before)


def test_an_ordinary_build_needs_no_owner_and_ignores_the_caller_identifier(build: Builds) -> None:
    """Outside `build.bat` the owner is unknown, and the id stays the engine's own."""
    build.ancestors = ()
    handoff = build.handoff(build.run("--invocation", INVOCATION))
    assert (handoff.owner, handoff.identifier) == (None, BUILD)


def test_an_ordinary_build_goes_on_beside_a_pending_release(build: Builds) -> None:
    """One warning names the release and its command; its record, its lock and its evidence stay."""
    home = _lifecycle(build)
    home.record(State.AWAITING_GATE)
    home.retained()
    run = build.run()
    assert build.handoff(run).version == "0.15.0-SNAPSHOT"
    assert run.err.count("warning: ") == 1
    assert f"the release {ID} of v0.15.0 is pending (awaiting-gate)" in run.err
    assert (build.release.lock().state, len(_names(build))) == (LockState.RETAINED, 3)


def test_an_ordinary_build_counts_what_can_be_deleted(build: Builds) -> None:
    """One line on stderr with the number, the size and the command; stdout holds the handoff alone, and nothing is deleted."""
    directory = _lifecycle(build).record(State.VALIDATED)
    run = build.run()
    build.handoff(run)
    size = (directory / RECORD_NAME).stat().st_size
    assert run.err == f"1 engine file, {size} bytes in all, can be deleted: cleanup lists them, then asks\n"
    assert _names(build) == [handoff_name(BUILD), directory.name]


def test_an_ordinary_build_works_below_the_minimum(build: Builds) -> None:
    """One warning; the unknown newer section is never read, while a release stops there."""
    build.release.project.commit({".release.ini": b"[tooling]\nminimum-version = 9.0.0\n[future]\nx = 1\n"})
    run = build.run()
    assert build.handoff(run).version == "0.15.0-SNAPSHOT"
    assert run.err.count("warning: ") == 1
    assert "minimum-version = 9.0.0" in run.err
    refused = build.run("rel")
    assert (refused.status, refused.out) == (INVALID, "")
    assert "warning: " not in refused.err


def test_a_title_too_long_for_a_batch_file_is_refused_before_the_handoff(build: Builds) -> None:
    """Status 2, with the artifact home not even made."""
    (build.root / "version.txt").write_bytes(b"0.15.0-SNAPSHOT -- " + b"a" * 7001 + b"\n")
    run = build.run()
    assert (run.status, run.out, build.home.exists()) == (INVALID, "", False)
    assert "project_title is too long for a batch file" in run.err


def test_a_handoff_that_does_not_read_back_is_not_announced(build: Builds) -> None:
    """The file of another content stands at the published path: status 1, and no path on stdout."""
    target = build.home / handoff_name(BUILD)
    command = build.command()
    context = build.release.project.context(InvocationRequest())

    def tampered(handoff: Handoff, prepared: PreparedArtifacts) -> Path:
        path = handoff.publish(prepared)
        path.write_bytes(path.read_bytes()[:-1])
        return path

    result = PreCommand(replace(command.ports, publish=tampered))(context)
    assert (result.status, result.data) == (EXECUTION, "")
    assert result.diagnostics == (f"pre failed: {target} does not hold the handoff this run wrote",)


# A release.


def test_a_release_hands_its_transaction_and_token_to_the_gate(build: Builds) -> None:
    """The handoff holds both, the record only the digest of the token; the release is written and its lock kept."""
    run = build.run("rel", "-q", "--invocation", INVOCATION, "--admission-file", str(build.root / ADMISSION))
    handoff, record = build.handoff(run), build.release.disk()
    assert handoff == Handoff(record.transaction, "0.15.0", TITLE, OWNER, '"-q"', gate_token=TOKEN, non_interactive=True)
    assert (record.state, record.owner, record.invocation) == (State.AWAITING_GATE, OWNER, INVOCATION)
    assert record.token_digest == hashlib.sha256(TOKEN.encode()).hexdigest()
    assert TOKEN not in record.encode().decode() + run.out + run.err
    assert (build.root / ADMISSION).read_text(encoding="ascii") == f"{record.transaction}\n"
    assert (build.release.lock().state, build.release.lock().handoff) == (LockState.RETAINED, record.transaction)
    assert RELEASE_TAG in build.release.simulation.facts.refs
    assert f"the release {record.transaction} of v0.15.0 awaits the result of its gate" in run.err
    assert "crel" in run.err


def test_a_release_that_must_fail_says_so_to_the_gate(build: Builds) -> None:
    """`prj_error` reaches the gate of a release too."""
    assert build.handoff(build.run("rel", "prj_error")).must_fail


def test_the_second_plan_is_made_under_the_lock(build: Builds) -> None:
    """The first record is written while the lock is held, after a second reading of the project."""
    seen: list[LockState] = []
    artifacts = build.release.project.context(InvocationRequest()).artifacts
    prepared = PreparedArtifacts(artifacts.project, artifacts.destination)
    build.release.writes.after = lambda _record: seen.append(inspect_lock(prepared).state)
    build.handoff(build.run("rel"))
    assert set(seen) == {LockState.HELD}
    assert [call[0] for call in build.release.project.calls].count("identities") >= 2  # noqa: PLR2004 - one reading for each plan


# Refusals.


def _refused(build: Builds, *arguments: str, status: int = INVALID) -> str:
    """Return why a release is refused, and prove that it changed nothing of the project nor gave a proof of admission."""
    before = build.release.state()
    run = build.run("rel", *arguments, "--admission-file", str(build.root / ADMISSION))
    assert (run.status, run.out, build.release.state()) == (status, "", before)
    assert not (build.root / ADMISSION).exists()
    return run.err


def test_a_release_needs_a_build_owner(build: Builds) -> None:
    """Started by hand, `pre rel` has no build that could report the gate."""
    build.ancestors = ()
    assert "a release is prepared only by build.bat" in _refused(build)
    assert not build.home.exists()


def test_a_pending_release_refuses_another(build: Builds) -> None:
    """The report names it, and its lock stays."""
    home = _lifecycle(build)
    home.record(State.AWAITING_GATE)
    home.retained()
    assert f"the release {ID} of v0.15.0 is pending" in _refused(build)
    assert build.release.lock().state is LockState.RETAINED


@pytest.mark.parametrize("state", [State.VALIDATED, State.RESTORED])
def test_an_identifier_of_an_earlier_attempt_is_refused(build: Builds, state: State) -> None:
    """A finished record keeps it for ever."""
    directory = _lifecycle(build).record(state)
    record = TransactionRecord.decode((directory / RECORD_NAME).read_bytes())
    (directory / RECORD_NAME).write_bytes(replace(record, invocation=INVOCATION).encode())
    assert f"the invocation identifier {INVOCATION} already belongs to {ID}" in _refused(build, "--invocation", INVOCATION)
    assert build.release.lock().state is LockState.ABSENT


def test_an_identifier_lost_to_a_race_is_refused_under_the_lock(build: Builds) -> None:
    """The other attempt finished between both checks: status 2, the lock released, no admission file."""
    home = _lifecycle(build)
    record = replace(record_at(build.root, State.RESTORED), invocation=INVOCATION)
    acquire = OperationLock.acquire

    def finish_other(lock: OperationLock) -> OperationLock:
        home.directory(files={RECORD_NAME: record.encode()})
        return acquire(lock)

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(OperationLock, "acquire", finish_other)
        message = _refused(build, "--invocation", INVOCATION)
    assert f"already belongs to {ID}" in message
    assert (build.release.lock().state, _names(build)) == (LockState.ABSENT, [directory_name(ID)])


def test_another_operation_holding_the_project_is_contention(build: Builds) -> None:
    """A release that lost the lock ends with status 1, and the other keeps it."""
    _lifecycle(build).lock().acquire()
    assert "another operation holds this project, so nothing is written" in _refused(build, status=EXECUTION)
    assert build.release.lock().state is LockState.HELD


def test_a_first_record_that_cannot_be_written_releases_the_lock(build: Builds) -> None:
    """Status 1 with nothing written, and the project free for the next attempt."""
    build.release.writes.fail_at = 1
    assert "injected failure of the record" in _refused(build, status=EXECUTION)
    assert build.release.lock().state is LockState.ABSENT


def test_the_launcher_must_see_the_command_first(build: Builds) -> None:
    """An option before `pre` would hide it from the launcher, which then would call no handoff."""
    context = replace(build.release.project.context(InvocationRequest()), entry_kind="explicit-batch", original_argv=("--non-interactive", "pre"))
    result = build.command()(context)
    assert (result.status, result.data, build.home.exists()) == (INVALID, "", False)
    assert "pre must be the first word after the launcher" in result.diagnostics[0]
    assert build.command()(replace(context, original_argv=("pre",))).status == 0


# After the lock was left to the release.


def test_a_handoff_that_cannot_be_published_undoes_the_release(build: Builds) -> None:
    """The lock is taken back and the project restored: status 1, no handoff, no path."""

    def fail(_handoff: Handoff) -> None:
        message = "the disk is full"
        raise ManagedWriteError(message)

    build.publish, before = fail, build.release.state()
    run = build.run("rel")
    assert (run.status, run.out, build.release.state()) == (EXECUTION, "", before)
    assert "the release stopped: the disk is full" in run.err
    assert "release outcome: restored v0.15.0 (status 1)" in run.err
    assert (build.release.disk().state, build.release.lock().state) == (State.RESTORED, LockState.ABSENT)


def test_a_release_whose_lock_is_lost_keeps_waiting(build: Builds) -> None:
    """Neither the handoff nor the restoration is possible: status 3, both causes, and the command that settles it."""

    def fail(handoff: Handoff) -> None:
        (build.home / directory_name(handoff.identifier) / RECORD_NAME).write_bytes(b"{}")
        message = "the disk is full"
        raise ManagedWriteError(message)

    build.publish = fail
    run = build.run("rel")
    assert (run.status, run.out) == (INCOMPLETE, "")
    assert "the handoff was not published: the disk is full" in run.err
    assert "still awaits its gate; once this build has ended, recover it with crel" in run.err


def _stop(_handoff: Handoff) -> None:
    """End the process."""
    raise Stopped


def test_a_stop_before_the_handoff_is_recovered_once_the_build_ended(build: Builds) -> None:
    """The release awaits a gate that never comes; `recover` refuses while the build lives and restores after it."""
    build.publish, before = _stop, build.release.state()
    with pytest.raises(Stopped):
        build.run("rel")
    assert (build.release.disk().state, build.published) == (State.AWAITING_GATE, [])
    assert _recover(build).status == INVALID
    build.release.facts.states[OWNER.pid] = ProcessState.DEAD
    assert _recover(build).status == RESTORED
    assert (build.release.disk().state, build.release.state()) == (State.RESTORED, before)


def test_a_launcher_that_loses_the_handoff_leaves_a_recoverable_release(build: Builds) -> None:
    """The engine published it, so its report names the release and `crel`, which restores once the build ended."""
    before = build.release.state()
    run = build.run("rel")
    identifier = build.handoff(run).identifier
    build.published[0].unlink()
    assert f"the release {identifier} of v0.15.0 awaits the result of its gate; if this build stops before that, recover it with crel" in run.err
    build.release.facts.states[OWNER.pid] = ProcessState.DEAD
    assert (_recover(build).status, build.release.state()) == (RESTORED, before)


# A snapshot.


def test_snap_commits_the_snapshot_and_ends_the_build(build: Builds) -> None:
    """The handoff says the work is done, with the new version and title; the record names the owner, and the lock is free."""
    payload = build.sandbox.home / "text.txt"
    payload.write_bytes(b"Next one\n")
    run = build.run("snap", NEXT, "--input-file", str(payload))
    handoff, record = build.handoff(run), build.release.disk()
    assert handoff == Handoff(record.transaction, "0.16.0-SNAPSHOT", "Next one", OWNER, snapshot_done=True, non_interactive=True)
    assert (record.kind, record.state, record.owner) == (Kind.SNAPSHOT, State.COMMITTED, OWNER)
    assert (build.root / "version.txt").read_bytes().startswith(b"0.16.0-SNAPSHOT -- Next one\n\nThe ledger")
    assert run.err.endswith("snapshot outcome: committed 0.16.0-SNAPSHOT (status 0)\n")
    assert build.release.lock().state is LockState.ABSENT


@pytest.mark.parametrize("kept", [True, False], ids=["kept", "replaced"])
@pytest.mark.parametrize(("length", "status"), [(6998, 0), (6999, INVALID)])
def test_a_title_is_measured_as_its_handoff_writes_it(build: Builds, length: int, status: int, *, kept: bool) -> None:
    """At 7000 units, one percent sign counting twice, the handoff follows; one more commits nothing."""
    title = "t" * length + "%"
    payload = build.sandbox.home / "text.txt"
    payload.write_text(title, encoding="utf-8")
    if kept:
        build.release.project.commit({"version.txt": f"0.15.0-SNAPSHOT -- {title}\n\nNotes\n".encode()})
    before = build.release.state()
    run = build.run("snap", NEXT, *(() if kept else ("--input-file", str(payload))))
    assert (run.status, build.release.state() == before) == (status, bool(status))
    if not status:
        assert build.handoff(run).title == title


def test_a_build_after_a_snapshot_runs_its_gate(build: Builds) -> None:
    """The next ordinary handoff says nothing is done, with the version the snapshot left."""
    assert build.handoff(build.run("snap", "0.15.1-SNAPSHOT")).snapshot_done
    handoff = build.handoff(build.run())
    assert (handoff.snapshot_done, handoff.version) == (False, "0.15.1-SNAPSHOT")


def test_a_snapshot_outside_a_build_has_no_owner(build: Builds) -> None:
    """It waits for no gate, so it needs none."""
    build.ancestors = ()
    assert build.handoff(build.run("snap", NEXT)).owner is None
    assert build.release.disk().owner is None


@pytest.mark.parametrize(("words", "message"), [
    (("snap",), "pre failed: a snapshot needs a level when no console can be asked"), (("snap", "patch"), "0.14.1-SNAPSHOT is not higher"),
    (("snap", "rel"), "'snap' takes a level at most"), (("snap", "prj_error"), "'snap' takes a level at most"),
    (("snap", "-k", "x"), "'snap' takes a level at most"),
])
def test_a_refused_snapshot_writes_nothing(build: Builds, words: tuple[str, ...], message: str) -> None:
    """Status 2 before any mutation, without a handoff."""
    before = build.release.state()
    run = build.run(*words)
    assert (run.status, run.out, build.home.exists()) == (INVALID, "", False)
    assert message in run.err
    assert build.release.state() == before


def test_a_failed_handoff_names_the_snapshot_as_committed(build: Builds) -> None:
    """Status 1 and no path; the commit stays, its record is finished and the lock is free."""

    def fail(_handoff: Handoff) -> None:
        message = "the disk is full"
        raise ManagedWriteError(message)

    build.publish = fail
    run = build.run("snap", NEXT)
    commit = build.release.simulation.facts.refs[MAIN]
    assert (run.status, run.out) == (EXECUTION, "")
    assert f"the snapshot 0.16.0-SNAPSHOT is committed as {commit} and stays; only its handoff failed, so this build stops: the disk is full" in run.err
    assert "restored" not in run.err
    assert (build.release.disk().state, build.release.lock().state) == (State.COMMITTED, LockState.ABSENT)


def test_a_failed_snapshot_gives_no_handoff(build: Builds) -> None:
    """The project is restored and the build stops with status 1."""
    before = build.release.state()
    build.release.simulation.fail("commit", ManagedWriteError("no commit today"))
    run = build.run("snap", NEXT)
    assert (run.status, run.out, build.published, build.release.state()) == (EXECUTION, "", [], before)
    assert "the snapshot stopped: no commit today" in run.err


# The production boundaries.


def test_the_shipped_boundaries_are_the_real_ones() -> None:
    """The processes above this one, the project's own writers, and a new random id for each build."""
    ports = PrePorts()
    assert (ports.ancestors, ports.preparation, ports.publish) == (ancestors, PreparationPorts.of, Handoff.publish)
    first, second = ports.build_id(), ports.build_id()
    assert first != second
    assert Handoff(first, "1.0.0", "").identifier == first


def test_the_shipped_handler_reaches_the_command(git_sandbox: GitSandbox) -> None:
    """The public registry runs it on the real adapters, which find no identity here: status 2, and no trace."""
    project = git_sandbox.home / "A"
    (project / "version.txt").write_bytes(SNAPSHOT_TEXT)
    run = run_command(git_sandbox, ["pre", "snap"])
    assert (run.status, run.out, (project / ".reviews").exists()) == (INVALID, "", False)
    assert run.err.startswith("pre failed: Git exited 1")


# eof
