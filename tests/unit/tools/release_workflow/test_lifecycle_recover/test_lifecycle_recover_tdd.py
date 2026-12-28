"""What `recover` does with each pending state, and when it refuses.

Step 7 of v0.14.0 build-release-lifecycle (design sections "The recover command,
crel and the abandoned lock" and "Binding the gate result to its build"). Every
case runs the command through the dispatcher and reads the project, the record
and the lock afterwards.
"""

from __future__ import annotations

import subprocess
from dataclasses import replace
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.git_write_simulation import MAIN
from tests.unit.tools.release_workflow.lifecycle_support import (
    AT,
    ID,
    ORIGINAL,
    OTHER_ID,
    OWNER,
    ROOT,
    TAG,
    VERSION,
    WRITTEN,
    ReleasedProject,
    first_record,
    reach,
)
from tests.unit.tools.release_workflow.recover_support import Recovery, recovery
from tools.release_workflow.git import GitCommandError
from tools.release_workflow.lifecycle.record import (
    GateResult,
    Intent,
    IntentKind,
    IntentState,
    Kind,
    Original,
    State,
    Target,
)
from tools.release_workflow.lifecycle.recover import RecoverCommand
from tools.release_workflow.lifecycle.transaction import (
    RECORD_NAME,
    Transaction,
    directory_name,
)
from tools.release_workflow.managed_evidence import VERSION_DOMAIN
from tools.release_workflow.operation_lock import LockState
from tools.release_workflow.windows_process import ProcessState

if TYPE_CHECKING:
    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow.lifecycle.record import TransactionRecord
    from tools.release_workflow.windows_process import ProcessIdentity

_RESTORED, _REFUSED, _INCOMPLETE = 1, 2, 3
_FINAL_MESSAGE = "Title\n\nRelease tooling: llm-shared v0.13.0-4-gabc1234\n[valid]\n"


@pytest.fixture
def run(git_sandbox: GitSandbox, lock_facts: LockFacts) -> Recovery:
    """Declare one project and the command."""
    return recovery(git_sandbox, lock_facts)


def _green(project: ReleasedProject, state: State) -> TransactionRecord:
    """Return the release after a green gate, in a state of its finalization."""
    return reach(replace(project.record, history=project.record.history[:1]), state)


def _finalized(project: ReleasedProject, intent: IntentState, state: State = State.FINALIZING) -> tuple[str, TransactionRecord]:
    """Store the valid tag object and return it with the record that announced it."""
    tagger = "Release User <user@example.invalid> 1731400000 +0100"
    valid = project.simulation.objects(project.root).tag(project.commit, "v0.15.0", tagger, _FINAL_MESSAGE)
    record = _green(project, state)
    return valid, replace(record, intents=(*record.intents, Intent(IntentKind.FINALIZATION, TAG, project.tag, valid, intent)))


@pytest.mark.parametrize("state", [State.PREPARING, State.AWAITING_GATE, State.RESTORING, State.RESTORATION_INCOMPLETE,
                                   State.FINALIZING, State.UNVALIDATED, State.UNRESOLVED])
def test_every_pending_release_is_restored(run: Recovery, state: State) -> None:
    """The unvalidated tag goes, the lock is released and the record says how it ended."""
    project = run.project
    before = project.state()
    project.release()
    project.save(_green(project, state))
    status, messages = run.run()
    gate = ", gate status 0" if state in {State.FINALIZING, State.UNVALIDATED, State.UNRESOLVED} else ""
    assert (status, messages) == (_RESTORED, f"release outcome: restored v0.15.0 (status 1{gate})\n")
    assert (project.state(), project.disk().state, project.home.view().state) == (before, State.RESTORED, LockState.ABSENT)


def test_a_second_run_finds_nothing_pending(run: Recovery) -> None:
    """And changes nothing."""
    run.project.release()
    run.project.save()
    run.run()
    before, record = run.project.state(), run.project.disk()
    assert run.run() == (0, "there is nothing to recover: no release or snapshot of this project is pending\n")
    assert (run.project.state(), run.project.disk()) == (before, record)


def test_a_red_gate_still_recorded_needs_no_proof_about_the_build(run: Recovery) -> None:
    """Its result can no longer change."""
    run.build(ProcessState.ALIVE)
    run.project.release()
    run.project.save(replace(run.project.record, gate=GateResult(-7, AT)))
    status, messages = run.run()
    assert (status, messages) == (_RESTORED, "release outcome: restored v0.15.0 (status 1, gate status -7)\n")


@pytest.mark.parametrize(("state", "words"), [(ProcessState.ALIVE, "still runs"), (ProcessState.UNKNOWN, "may still run")])
def test_a_build_not_proved_dead_is_refused(run: Recovery, state: ProcessState, words: str) -> None:
    """The gate may still run: the message names the process, and nothing moves."""
    run.build(state)
    run.project.release()
    run.project.save()
    before = (run.project.state(), run.project.disk(), run.project.home.view())
    status, messages = run.run()
    assert status == _REFUSED
    assert f"its build, process 900, {words}; nothing was changed" in messages
    assert (run.project.state(), run.project.disk(), run.project.home.view()) == before


def test_a_release_that_names_no_build_is_refused(run: Recovery) -> None:
    """Nothing can prove that its gate ended."""
    run.project.release()
    run.project.save(replace(run.project.record, owner=None))
    status, messages = run.run()
    assert (status, "its record names no build" in messages, run.project.disk().state) == (_REFUSED, True, State.AWAITING_GATE)


def test_the_build_is_probed_again_under_the_lock(run: Recovery) -> None:
    """A second answer that is no proof stops the command, and the lock is kept again."""
    run.project.release()
    run.project.save()
    before, answers = run.project.state(), iter([ProcessState.DEAD, ProcessState.DEAD])

    def probe(owner: ProcessIdentity) -> ProcessState:
        return next(answers, ProcessState.UNKNOWN) if owner == OWNER else run.facts.probe(owner)

    ports = replace(run.project.ports(), probe=probe)
    vars(run.project)["ports"] = lambda: ports
    status, messages = run.run()
    assert (status, "may still run" in messages) == (_REFUSED, True)
    view = run.project.home.view()
    assert (run.project.state(), view.state, view.handoff) == (before, LockState.RETAINED, ID)


@pytest.mark.parametrize("state", [State.FINALIZING, State.UNVALIDATED, State.UNRESOLVED])
@pytest.mark.parametrize("intent", [IntentState.POSSIBLY_APPLIED, IntentState.APPLIED])
def test_an_owned_valid_tag_is_completed_and_never_rolled_back(run: Recovery, state: State, intent: IntentState) -> None:
    """The gate was green and the tag is in place: only the record was missing."""
    project = run.project
    project.release()
    valid, record = _finalized(project, intent, state)
    project.simulation.point(TAG, valid)
    project.save(record)
    before = project.state()
    status, messages = run.run()
    assert (status, messages.splitlines()[-1]) == (0, "release outcome: validated v0.15.0 (status 0, gate status 0)")
    assert (project.state(), project.disk().state, project.home.view().state) == (before, State.VALIDATED, LockState.ABSENT)


def test_a_valid_tag_the_record_says_was_refused_is_a_conflict(run: Recovery) -> None:
    """Somebody else put it there; it is neither claimed nor deleted."""
    project = run.project
    project.release()
    valid, record = _finalized(project, IntentState.PROVED_FAILED)
    project.simulation.point(TAG, valid)
    project.save(record)
    before = project.state()
    status, messages = run.run()
    assert (status, project.state(), project.disk().state) == (_INCOMPLETE, before, State.RESTORATION_INCOMPLETE)
    assert f"conflict: {TAG}: it changed since the engine wrote it (expected {project.tag}, found {valid})" in messages


def test_the_newest_tag_is_never_what_decides(run: Recovery) -> None:
    """A snapshot marker and an earlier valid release stay, whatever their date."""
    project = run.project
    project.release()
    for name in ("v0.15.0-SNAPSHOT", "v0.14.0"):
        project.simulation.point(f"refs/tags/{name}", project.head)
    project.save()
    assert run.run()[0] == _RESTORED
    assert project.simulation.facts.refs == {MAIN: project.head, "refs/tags/v0.15.0-SNAPSHOT": project.head, "refs/tags/v0.14.0": project.head}


def test_a_tag_refused_to_the_engine_is_left_alone_and_named(run: Recovery) -> None:
    """Another process created it first; the rest is restored."""
    project = run.project
    project.release()
    project.simulation.point(TAG, project.head)
    states = {intent.kind: intent.state for intent in project.record.intents} | {IntentKind.TAG: IntentState.PROVED_FAILED}
    project.save(project.intents(states))
    status, messages = run.run()
    assert (status, project.simulation.facts.refs) == (_RESTORED, {MAIN: project.head, TAG: project.head})
    assert f"left alone: {TAG}: the engine never wrote it, so it is left as it is" in messages


def test_a_conflict_changes_nothing_and_keeps_the_lock(run: Recovery) -> None:
    """The report names both values, the copy and the step; a run after that step restores the rest."""
    project = run.project
    before = project.state()
    project.release()
    project.write(ROOT, b"mine\n")
    project.save()
    found = project.state()
    status, messages = run.run()
    view = project.home.view()
    assert (status, project.state(), project.disk().state) == (_INCOMPLETE, found, State.RESTORATION_INCOMPLETE)
    assert (view.state, view.handoff) == (LockState.RETAINED, ID)
    assert "nothing was changed" in messages
    assert "its original is retained at " in messages
    assert messages.splitlines()[-1] == "release outcome: incomplete v0.15.0 (status 3)"
    project.write(ROOT, ORIGINAL[ROOT])
    assert (run.run()[0], project.state()) == (_RESTORED, before)


def test_a_dead_process_without_a_kept_lock_is_recovered(run: Recovery) -> None:
    """As a snapshot stopped after its first file: no build, no handoff, only a dead owner of the lock."""
    project = run.project
    before = project.state()
    record = first_record(project.root, Kind.SNAPSHOT)
    record = replace(record, original=Original("main", project.head, ()), target=Target("0.16.0-SNAPSHOT", None, None, "1" * 64),
                     paths=project.record.paths[:1], intents=(Intent(IntentKind.DOMAIN, "version", state=IntentState.POSSIBLY_APPLIED),))
    project.keep_evidence(VERSION_DOMAIN)
    project.write(VERSION, WRITTEN[VERSION])
    project.home.directory(files={RECORD_NAME: record.encode()})
    project.home.lock().acquire()
    project.home.crash()
    assert run.run() == (_RESTORED, "snapshot outcome: restored 0.16.0-SNAPSHOT (status 1)\n")
    assert project.state() == before


def test_a_live_writer_is_contention(run: Recovery) -> None:
    """The process that writes holds the lock, so nothing is touched."""
    run.project.release()
    run.project.home.directory(files={RECORD_NAME: _green(run.project, State.PREPARING).encode()})
    run.project.home.lock().acquire()
    run.facts.pid += 1
    before = run.project.state()
    status, messages = run.run()
    assert (status, "another operation holds this project, so nothing was changed" in messages, run.project.state()) == (1, True, before)


def test_a_newer_record_is_refused_without_a_change(run: Recovery) -> None:
    """The message names its schema and its tooling, and offers no way around it."""
    run.project.release()
    run.project.save()
    path = run.project.home.path / directory_name(ID) / RECORD_NAME
    path.write_bytes(path.read_bytes().replace(b'"schema": 1', b'"schema": 2'))
    before = (run.project.state(), path.read_bytes(), run.project.home.view())
    run.answer = lambda: True
    status, messages = run.run()
    assert (status, run.questions) == (_REFUSED, [])
    assert "has schema 2, written by v0.13.0-4-gabc1234-dirty" in messages
    assert "by hand" not in messages
    assert (run.project.state(), path.read_bytes(), run.project.home.view()) == before


def test_a_record_that_disappears_before_the_lock_is_refused(run: Recovery, monkeypatch: pytest.MonkeyPatch) -> None:
    """Nothing can be restored without it."""
    run.project.release()
    run.project.save()
    refusal = RecoverCommand._refusal  # noqa: SLF001 - the moment between the scan and the lock

    def lose(command: RecoverCommand, record: TransactionRecord) -> str | None:
        (run.project.home.path / directory_name(ID) / RECORD_NAME).unlink()
        return refusal(command, record)

    monkeypatch.setattr(RecoverCommand, "_refusal", lose)
    status, messages = run.run()
    assert (status, messages.startswith("nothing was changed: "), "cannot be read" in messages) == (_REFUSED, True, True)


def test_a_git_failure_before_the_restoration_changes_nothing(run: Recovery) -> None:
    """Status 1, and the lock is kept for the next run."""
    run.project.release()
    run.project.save()
    run.project.simulation.fail("symbolic_head", GitCommandError(subprocess.CompletedProcess(["git"], 3, "", "injected")))
    before = run.project.state()
    status, messages = run.run()
    assert (status, "failed before any change of the project" in messages, run.project.state()) == (1, True, before)
    assert (run.project.disk().state, run.project.home.view().state) == (State.AWAITING_GATE, LockState.RETAINED)
    assert run.run()[0] == _RESTORED


def test_a_lock_that_cannot_be_passed_on_is_a_warning(run: Recovery, monkeypatch: pytest.MonkeyPatch) -> None:
    """The outcome stands; the lock ends with this process."""
    def refuse(_transaction: Transaction) -> None:
        message = "injected sharing violation"
        raise OSError(message)

    run.project.release()
    run.project.save()
    monkeypatch.setattr(Transaction, "close", refuse)
    status, messages = run.run()
    assert (status, "stays until this process ends: injected sharing violation" in messages) == (_RESTORED, True)


def test_a_lock_left_by_a_finished_transaction_is_released(run: Recovery) -> None:
    """As when a person puts back the record of a release that had ended."""
    record = _green(run.project, State.VALIDATED)
    run.project.save(record)
    status, messages = run.run()
    assert (status, messages.splitlines()) == (0, ["the transaction was already finished; only its operation lock was left",
                                                   "release outcome: validated v0.15.0 (status 0, gate status 0)"])
    assert run.project.home.view().state is LockState.ABSENT


def test_what_is_still_pending_is_named_after_the_outcome(run: Recovery) -> None:
    """One run settles one transaction, the one the lock is kept for."""
    run.project.release()
    run.project.save()
    run.project.home.record(State.PREPARING, OTHER_ID)
    orphan = run.project.home.directory("20261218T090000-0123456789abcdef", {"tag-message.txt": b"text"})
    status, messages = run.run()
    assert status == _RESTORED
    assert f"the release {OTHER_ID} of v0.15.0 is pending (preparing)" in messages
    assert f"{orphan / 'tag-message.txt'}: may belong to" in messages


def test_recover_takes_no_word(run: Recovery) -> None:
    """The record says what is due."""
    status, messages = run.run("restore")
    assert (status, "takes no arguments: restore" in messages) == (_REFUSED, True)


def test_the_declarations_of_the_project_are_never_read(run: Recovery) -> None:
    """A release stays recoverable whatever `.release.ini` says."""
    (run.project.root / ".release.ini").write_text("[tooling]\nminimum-version = 99.0.0\n[broken", encoding="utf-8")
    run.project.release()
    run.project.save()
    assert run.run()[0] == _RESTORED


# eof
