"""What `status` answers for one invocation, and what it never hides nor shows.

Step 13 of v0.14.0 build-release-lifecycle (design section "The status command
and the outcome item 7 reads"; decisions Q09 and Q12). Every case runs the
command through the dispatcher and shows that the artifact home did not change.
"""

from __future__ import annotations

import io
import json
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.acceptance_support import snapshot
from tests.unit.tools.release_workflow.git_write_simulation import WriteSimulation
from tests.unit.tools.release_workflow.launcher_simulation import patch_git
from tests.unit.tools.release_workflow.lifecycle_support import (
    AT,
    ID,
    INVOCATION,
    OTHER_ID,
    OWNER,
    lifecycle_home,
    record_at,
)
from tests.unit.tools.release_workflow.minimum_support import NAMESPACE
from tests.unit.tools.release_workflow.pre_support import builds
from tests.unit.tools.release_workflow.version_support import CommandRun, run_command
from tools.release_workflow import cli
from tools.release_workflow.git_environment import GitPolicyError
from tools.release_workflow.git_refs import GitRefs
from tools.release_workflow.lifecycle.pending import scan
from tools.release_workflow.lifecycle.record import GateResult, State
from tools.release_workflow.lifecycle.status import StatusCommand, StatusPorts, report
from tools.release_workflow.lifecycle.transaction import RECORD_NAME
from tools.release_workflow.runtime_identity import RuntimeIdentity
from tools.release_workflow.windows_process import (
    ProcessState,
    current_identity,
    process_state,
)

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tests.unit.tools.release_workflow.lifecycle_support import Home

REFUSED = 2
_OTHER = "b3d5" * 8
_KEYS = ["answer", "invocation", "transaction", "kind", "version", "tag", "state", "outcome", "status", "gate_status", "pending",
         "pending_in_root", "next", "recorded"]
_EMPTY = dict.fromkeys(_KEYS[2:-3])
_FINISH = f"finish it with post --transaction {ID} 0, or recover it with crel"


@dataclass
class Statuses:
    """The `status` command on one project, whose refs are simulated."""

    sandbox: GitSandbox
    home: Home
    simulation: WriteSimulation
    refs: Callable[[Path], GitRefs] = field(init=False)

    def __post_init__(self) -> None:
        """Read the simulated refs unless a test replaces them."""
        self.refs = self.simulation.refs

    def transaction(self, state: State, identifier: str = ID, *, invocation: str | None = INVOCATION, **changes: object) -> Path:
        """Declare a transaction one attempt started, and return its directory."""
        record = replace(record_at(self.home.project.root, state, identifier=identifier), invocation=invocation, owner=OWNER,
                         **changes)  # pyright: ignore[reportArgumentType] - one helper for every field
        return self.home.directory(identifier, {RECORD_NAME: record.encode()})

    def run(self, *arguments: str) -> CommandRun:
        """Run the command, showing that it changed neither the project nor a ref."""
        before, refs = snapshot(self.home.project.root), dict(self.simulation.facts.refs)
        ports = StatusPorts(lambda _git, cwd: self.refs(cwd), self.home.facts.identity, self.home.facts.probe)
        handler = replace(cli.SHIPPED_HANDLERS["status"], execute=StatusCommand(ports))
        out, err = io.StringIO(), io.StringIO()
        with pytest.MonkeyPatch.context() as patch, redirect_stdout(out), redirect_stderr(err):
            patch_git(patch, self.sandbox)
            patch.setattr(cli, "stdin_is_console", lambda: False)
            status = cli.main(["status", *arguments, "--project-root", str(self.home.project.root)], entry_kind="explicit-native",
                              original_cwd=self.sandbox.home, runtime=RuntimeIdentity(self.sandbox.home, "venvs/prepared"),
                              environment=self.sandbox.environment, handlers={"status": handler})
        assert (snapshot(self.home.project.root), self.simulation.facts.refs) == (before, refs)
        return CommandRun(status, out.getvalue(), err.getvalue())

    def answer(self, invocation: str | None = INVOCATION) -> dict[str, object]:
        """Return the report about one attempt; the command itself always succeeds."""
        run = self.run(*(() if invocation is None else ("--invocation", invocation)))
        assert run.status == 0
        return json.loads(run.out)


@pytest.fixture
def status(git_sandbox: GitSandbox, lock_facts: LockFacts) -> Statuses:
    """A project with an empty artifact home, whose builds have ended."""
    lock_facts.states[OWNER.pid] = ProcessState.DEAD
    return Statuses(git_sandbox, lifecycle_home(git_sandbox.home / "A", lock_facts), WriteSimulation(git_sandbox.context()))


# Found.


def test_a_validated_release_is_reported_with_every_field(status: Statuses) -> None:
    """One JSON object on one line, its fields in the order of the design, and nothing on stderr."""
    status.transaction(State.VALIDATED)
    run = status.run("--invocation", INVOCATION)
    document = json.loads(run.out)
    assert (run.status, run.err, run.out.count("\n"), list(document)) == (0, "", 1, _KEYS)
    assert document == {
        "answer": "found", "invocation": INVOCATION, "transaction": ID, "kind": "release", "version": "0.15.0", "tag": "v0.15.0",
        "state": "validated", "outcome": "validated", "status": 0, "gate_status": 0, "pending": False, "pending_in_root": False,
        "next": None, "recorded": AT}


@pytest.mark.parametrize(("state", "raw", "outcome", "normalized", "way"), [
    (State.VALIDATED, 0, "validated", 0, None),
    (State.RESTORED, None, "restored", 1, None),
    (State.COMMITTED, None, "committed", 0, None),
    (State.RESTORATION_INCOMPLETE, None, "incomplete", 3, "recover it with crel"),
    (State.UNVALIDATED, 0, "unvalidated", 1, _FINISH),
    (State.UNRESOLVED, 0, "unresolved", 1, _FINISH),
    (State.FINALIZING, 0, None, None, _FINISH),
    (State.PREPARING, None, None, None, "recover it with crel"),
    (State.RESTORING, None, None, None, "recover it with crel"),
    (State.AWAITING_GATE, None, None, None, "recover it with crel"),
])
def test_each_state_gives_its_outcome_and_its_command(status: Statuses, state: State, raw: int | None, outcome: str | None,  # noqa: PLR0913 - one row of the outcome table
                                                      normalized: int | None, way: str | None) -> None:
    """A finished state has an outcome; a pending one is pending whatever its outcome, and names the way on."""
    status.transaction(state)
    answer = status.answer()
    assert [answer[name] for name in ("answer", "state", "outcome", "status", "gate_status", "next")] == [
        "found", str(state), outcome, normalized, raw, way]
    assert (answer["pending"], answer["pending_in_root"]) == (state.pending, state.pending)


def test_a_red_gate_keeps_its_raw_status(status: Statuses) -> None:
    """The release ended with 1, whatever its gate returned."""
    history = (*record_at(status.home.project.root, State.AWAITING_GATE).history, *record_at(status.home.project.root, State.RESTORED).history[1:])
    status.transaction(State.RESTORED, history=history, gate=GateResult(9009, AT))
    answer = status.answer()
    assert (answer["outcome"], answer["status"], answer["gate_status"]) == ("restored", 1, 9009)


def test_a_release_whose_build_runs_says_to_wait(status: Statuses) -> None:
    """The command that ends it comes after the end of the build."""
    status.transaction(State.AWAITING_GATE)
    status.home.facts.states[OWNER.pid] = ProcessState.ALIVE
    assert status.answer()["next"] == "its build still runs: once it has ended, recover it with crel"


def test_two_attempts_each_read_their_own_outcome(status: Statuses) -> None:
    """The validated one never answers for the restored one."""
    status.transaction(State.RESTORED)
    status.transaction(State.VALIDATED, OTHER_ID, invocation=_OTHER)
    first, second = status.answer(), status.answer(_OTHER)
    assert (first["transaction"], first["outcome"], second["transaction"], second["outcome"]) == (ID, "restored", OTHER_ID, "validated")


@pytest.mark.parametrize("beside", ["unreadable", "orphan", "pending"])
def test_other_pending_work_never_weakens_a_match(status: Statuses, beside: str) -> None:
    """It shows in `pending_in_root` and by name on stderr."""
    status.transaction(State.VALIDATED)
    if beside == "unreadable":
        status.home.directory(OTHER_ID, {RECORD_NAME: b"{}"})
    elif beside == "orphan":
        status.home.evidence(OTHER_ID)
    else:
        status.transaction(State.UNVALIDATED, OTHER_ID, invocation=None)
    run = status.run("--invocation", INVOCATION)
    answer = json.loads(run.out)
    assert (answer["answer"], answer["transaction"], answer["pending"], answer["pending_in_root"]) == ("found", ID, False, True)
    assert OTHER_ID in run.err


def test_an_admitted_attempt_is_found_under_the_transaction_it_was_given(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """The admission file and the report name the same transaction, so the caller may take the outcome as its own."""
    build = builds(git_sandbox, lock_facts)
    admission = build.home / "a.admission.4f1c.txt"
    assert build.run("rel", "--invocation", INVOCATION, "--admission-file", str(admission)).status == 0
    artifacts = lifecycle_home(build.root, lock_facts).project.declaration
    answer = report(scan(artifacts, probe=lock_facts.probe), INVOCATION)
    assert (answer["answer"], f"{answer['transaction']}\n", answer["state"]) == ("found", admission.read_text(encoding="ascii"), "awaiting-gate")


# None.


def test_a_refused_attempt_gets_none_while_another_one_succeeds(status: Statuses) -> None:
    """The success of the other is never reported for it."""
    status.transaction(State.VALIDATED, OTHER_ID, invocation=_OTHER)
    assert status.answer() == {**_EMPTY, "answer": "none", "invocation": INVOCATION, "pending_in_root": False, "next": None, "recorded": None}


def test_a_refused_preflight_leaves_no_trace(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Without an artifact home the answer is `none`, and the shipped command creates nothing."""
    del lock_facts

    def nothing(_refs: GitRefs, _prefix: str) -> dict[str, str]:
        return {}

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(GitRefs, "under", nothing)
        run = run_command(git_sandbox, ["status", "--invocation", INVOCATION])
    assert (run.status, json.loads(run.out)["answer"], run.err) == (0, "none", "")
    assert not (git_sandbox.home / "A/.reviews").exists()


def test_an_outcome_removed_by_a_cleanup_is_missing_proof(status: Statuses) -> None:
    """The report claims no success once the record is gone, whatever the build returned."""
    directory = status.transaction(State.VALIDATED)
    (directory / RECORD_NAME).unlink()
    directory.rmdir()
    answer = status.answer()
    assert (answer["answer"], answer["outcome"], answer["status"]) == ("none", None, None)


def test_none_says_nothing_of_other_pending_work(status: Statuses) -> None:
    """A readable pending release cannot hold this identifier, but the root is not clear."""
    status.transaction(State.AWAITING_GATE, invocation=_OTHER)
    answer = status.answer()
    assert (answer["answer"], answer["pending"], answer["pending_in_root"]) == ("none", None, True)


# Uncertain.


def _unreadable(status: Statuses) -> None:
    """Leave a record nobody can read."""
    status.home.directory(files={RECORD_NAME: b"{}"})


def _evidence(status: Statuses) -> None:
    """Leave evidence whose owner has no record."""
    status.home.evidence()


def _handoff(status: Statuses) -> None:
    """Leave a transaction's handoff without its record."""
    status.home.handoff()


def _lock(status: Statuses) -> None:
    """Leave a lock kept for a lost record."""
    status.home.retained()


@pytest.mark.parametrize("leave", [_unreadable, _evidence, _handoff, _lock])
def test_what_cannot_be_read_may_hold_the_identifier(status: Statuses, leave: Callable[[Statuses], None]) -> None:
    """Nothing is ruled out, nothing is a success, and stderr names what is in the way."""
    leave(status)
    run = status.run("--invocation", INVOCATION)
    assert json.loads(run.out) == {**_EMPTY, "answer": "uncertain", "invocation": INVOCATION, "pending_in_root": True, "next": None, "recorded": None}
    assert f"may belong to the transaction {ID} and counts as pending" in run.err


def test_two_records_with_one_identifier_are_uncertain(status: Statuses) -> None:
    """The engine never writes that, so neither answers; both are named."""
    status.transaction(State.VALIDATED)
    status.transaction(State.RESTORED, OTHER_ID)
    run = status.run("--invocation", INVOCATION)
    answer = json.loads(run.out)
    assert (answer["answer"], answer["transaction"], answer["pending_in_root"]) == ("uncertain", None, False)
    assert run.err == f"the invocation {INVOCATION} is held by {ID}, {OTHER_ID}\n"


# For a person.


def test_without_an_identifier_the_latest_transaction_is_reported(status: Statuses) -> None:
    """The start time decides, pending or not."""
    status.transaction(State.UNVALIDATED, started="2026-12-18T09:00:00+01:00")
    status.transaction(State.VALIDATED, OTHER_ID)
    answer = status.answer(None)
    assert (answer["answer"], answer["invocation"], answer["transaction"]) == ("found", None, ID)


def test_a_project_without_a_transaction_has_nothing_to_report(status: Statuses) -> None:
    """The answer is `none`, or `uncertain` beside an unreadable record."""
    assert status.answer(None)["answer"] == "none"
    status.home.directory(files={RECORD_NAME: b"{}"})
    assert status.answer(None)["answer"] == "uncertain"


# What is refused, hidden or only named.


@pytest.mark.parametrize("invocation", [INVOCATION.upper(), "short"])
def test_another_form_of_identifier_is_refused(status: Statuses, invocation: str) -> None:
    """Status 2 and no report."""
    run = status.run("--invocation", invocation)
    assert (run.status, run.out, f"Invalid --invocation {invocation!r}" in run.err) == (REFUSED, "", True)


def test_no_secret_and_no_digest_is_shown(status: Statuses) -> None:
    """The capability of the lock, the digest of the gate token and those of the files stay in the record."""
    capability, token = "ab" * 32, "cd" * 32
    directory = status.transaction(State.AWAITING_GATE, capability=capability, token_digest=token)
    record = (directory / RECORD_NAME).read_text(encoding="ascii")
    run = status.run("--invocation", INVOCATION)
    digests = {word for word in record.split('"') if len(word) == len(token) and not word.strip("0123456789abcdef")}
    assert {capability, token} < digests
    assert not [digest for digest in digests if digest in run.out + run.err]


def test_private_tags_of_other_runs_are_named_with_their_owner(status: Statuses) -> None:
    """Live, dead or unknown, their runs keep them: nothing is deleted, and this run's own are no news."""
    facts = status.home.facts
    facts.states |= {11: ProcessState.DEAD, 12: ProcessState.UNKNOWN}
    own = facts.identity()
    for owner in ("10-5", "11-5", "12-5", f"{own.pid}-{own.created}"):
        status.simulation.point(f"{NAMESPACE}/{owner}/v1.0.0", "a" * 40)
    run = status.run()
    assert run.err.splitlines() == [
        f"warning: {NAMESPACE}/10-5 holds private tags of another release run; that run is still running",
        f"warning: {NAMESPACE}/11-5 holds private tags of another release run; that run has ended, so they can be deleted by hand",
        f"warning: {NAMESPACE}/12-5 holds private tags of another release run; the state of that run cannot be determined"]


def test_a_failed_listing_of_private_tags_is_a_warning(status: Statuses) -> None:
    """The report does not depend on it."""
    class Unlisted(GitRefs):
        """Refs that Git cannot list."""

        def under(self, prefix: str) -> dict[str, str]:
            """Fail."""
            message = f"cannot list {prefix}"
            raise GitPolicyError(message)

    status.transaction(State.VALIDATED)
    status.refs = lambda cwd: Unlisted(status.simulation.git, cwd)
    run = status.run("--invocation", INVOCATION)
    assert (run.status, json.loads(run.out)["answer"]) == (0, "found")
    assert run.err == f"warning: the private tags of other release runs cannot be listed: cannot list {NAMESPACE}\n"


def test_the_command_only_warns_below_the_minimum(status: Statuses) -> None:
    """It reads no declaration of the project."""
    status.transaction(State.VALIDATED)
    (status.home.project.root / ".release.ini").write_text("[tooling]\nminimum-version = 9.0.0\n[future]\nx = 1\n", encoding="utf-8")
    run = status.run("--invocation", INVOCATION)
    assert (run.status, json.loads(run.out)["answer"], run.err.count("warning: ")) == (0, "found", 1)
    assert "minimum-version = 9.0.0" in run.err


def test_the_shipped_boundaries_are_the_real_ones() -> None:
    """The project's own refs and the process table."""
    ports = StatusPorts()
    assert (ports.refs, ports.owner, ports.probe) == (GitRefs, current_identity, process_state)


# eof
