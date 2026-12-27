"""What the retry form of `post` continues, from a shell that has nothing of the build.

Step 11 of v0.14.0 build-release-lifecycle (design section "Finalization
failures and idempotent retries"). A retry continues a recorded result only. The
last cases issue a real transaction id through `pre` and give it back as a token.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.lifecycle_support import (
    AT,
    ID,
    INVOCATION,
    OTHER_ID,
    TAG,
    VERSION,
    WRITTEN,
    first_record,
    reach,
)
from tests.unit.tools.release_workflow.post_support import (
    MESSAGE,
    Posts,
    post_after,
    posts,
)
from tests.unit.tools.release_workflow.pre_support import builds
from tests.unit.tools.release_workflow.preparation_support import RELEASE_TAG
from tools.release_workflow.lifecycle.annotation import finalized
from tools.release_workflow.lifecycle.record import (
    GateResult,
    Intent,
    IntentKind,
    IntentState,
    Kind,
    State,
)
from tools.release_workflow.lifecycle.transaction import directory_name
from tools.release_workflow.operation_lock import LockState
from tools.release_workflow.windows_process import ProcessState

if TYPE_CHECKING:
    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tests.unit.tools.release_workflow.pre_support import Builds
    from tools.release_workflow.lifecycle.record import TransactionRecord

FAILED, REFUSED, INCOMPLETE = 1, 2, 3
_UNDONE = frozenset({State.RESTORING, State.RESTORATION_INCOMPLETE, State.RESTORED})


@pytest.fixture
def release(git_sandbox: GitSandbox, lock_facts: LockFacts) -> Posts:
    """A complete release whose record each case writes."""
    return posts(git_sandbox, lock_facts, saved=False)


def _at(release: Posts, state: State, raw: int = 0) -> TransactionRecord:
    """Return the record of the release in a state, with a gate result; a restoration comes after the handover too."""
    record = release.project.record
    start = record.history if state in _UNDONE else record.history[:1]
    return replace(reach(replace(record, history=start, gate=None), state), gate=GateResult(raw, AT))


def _stopped(release: Posts, *, moved: bool) -> str:
    """Leave a finalization that stopped before or after its compare and swap, and return the valid object."""
    project = release.project
    objects = project.simulation.objects(project.root)
    known = objects.read_tag(project.tag)
    valid = objects.tag(known.target, known.name, known.tagger, finalized(known.message.encode()).decode())
    record = _at(release, State.FINALIZING)
    release.save(replace(record, intents=(*record.intents, Intent(IntentKind.FINALIZATION, TAG, project.tag, valid, IntentState.POSSIBLY_APPLIED))))
    if moved:
        project.simulation.point(TAG, valid)
    project.simulation.facts.calls.clear()
    return valid


def _moves(release: Posts) -> int:
    """Count the refs moved."""
    return [call[0] for call in release.project.simulation.facts.calls].count("move")


# Without a recorded result.


@pytest.mark.parametrize("raw", [0, 1])
def test_a_retry_never_gives_the_first_result(release: Posts, raw: int) -> None:
    """The build was interrupted: only `crel` settles the release."""
    release.project.save()
    before = (release.project.state(), release.project.disk())
    run = release.retry(raw)
    assert (run.status, "has no recorded gate result, and --transaction only continues one; recover it with crel" in run.err) == (REFUSED, True)
    assert (release.project.state(), release.project.disk()) == before


def test_the_option_comes_before_the_handoff(release: Posts) -> None:
    """Even the build that ran the gate gives no first result with the option."""
    release.project.save()
    run = release.run("--transaction", ID, "0")
    assert (run.status, release.project.disk().gate) == (REFUSED, None)


def test_a_restored_release_without_a_result_needs_nothing(release: Posts) -> None:
    """It is named as it is, without a command to type."""
    release.save(replace(_at(release, State.RESTORED), gate=None))
    run = release.retry(0)
    assert (run.status, "crel" in run.err) == (REFUSED, False)


def test_a_snapshot_has_no_gate(release: Posts) -> None:
    """Its record takes no result."""
    record = first_record(release.project.root, Kind.SNAPSHOT)
    release.save(replace(record, capability="ab" * 32))
    run = release.retry(0)
    assert (run.status, f"the snapshot {ID} of 0.16.0-SNAPSHOT has no recorded gate result" in run.err) == (REFUSED, True)


def test_without_the_record_nothing_is_claimed(release: Posts) -> None:
    """Removed by hand, or the id of another project: status 2, and the project stays."""
    release.project.save()
    before = release.project.state()
    run = release.retry(0, OTHER_ID)
    assert (run.status, "cannot be read" in run.err, "outcome" in run.err) == (REFUSED, True, False)
    (release.project.home.path / directory_name(ID) / "record.json").unlink()
    assert (release.retry(0).status, release.project.state()) == (REFUSED, before)


@pytest.mark.parametrize("identifier", [
    "-" * 32, "20261216T1015a2-8f3c2a91d04e7b65", "20261216T101502-8f3c2a91d04e7b6", "20261216-101502T8f3c2a91d04e7b65", INVOCATION])
def test_a_malformed_id_is_refused_before_any_read(release: Posts, identifier: str) -> None:
    """Status 2 with the expected form."""
    release.project.save()
    before = (release.project.state(), release.project.disk())
    run = release.run(f"--transaction={identifier}", "0")
    assert (run.status, "expected a transaction id such as" in run.err) == (REFUSED, True)
    assert (release.project.state(), release.project.disk()) == before


def test_a_single_hyphen_is_no_id(release: Posts) -> None:
    """As a token of its own too."""
    release.project.save()
    assert (release.run("--transaction", "-", "0").status, release.project.disk().gate) == (REFUSED, None)


# With a recorded result.


@pytest.mark.parametrize(("recorded", "given"), [(0, 1), (2, 0), (2, 1)])
@pytest.mark.parametrize("state", [State.AWAITING_GATE, State.RESTORED])
def test_another_result_never_replaces_the_first(release: Posts, state: State, recorded: int, given: int) -> None:
    """Pending or finished, with the option or from the build itself."""
    release.save(_at(release, state, recorded))
    before = (release.project.state(), release.project.disk())
    for run in (release.run(str(given)), release.retry(given)):
        assert (run.status, f"is already recorded as {recorded}, and never changes" in run.err) == (REFUSED, True)
    assert (release.project.state(), release.project.disk()) == before


@pytest.mark.parametrize(("state", "raw", "status"), [(State.VALIDATED, 0, 0), (State.RESTORED, 2, FAILED), (State.RESTORED, 0, FAILED)])
def test_a_finished_release_is_acknowledged(release: Posts, state: State, raw: int, status: int) -> None:
    """Its outcome is reported again, and nothing is written."""
    release.save(_at(release, state, raw))
    before = (release.project.state(), release.project.disk())
    run = release.retry(raw)
    assert (run.status, run.err) == (status, "the transaction was already finished\n"
                                             f"release outcome: {state} v0.15.0 (status {status}, gate status {raw})\n")
    assert (release.project.state(), release.project.disk()) == before


@pytest.mark.parametrize("state", [State.AWAITING_GATE, State.UNVALIDATED, State.UNRESOLVED])
def test_a_green_release_is_validated_by_a_retry(release: Posts, state: State) -> None:
    """The identity is proved again, then the tag moves once."""
    release.save(_at(release, state))
    release.project.simulation.facts.calls.clear()
    run = release.retry(0)
    assert run.status == 0
    assert run.err.startswith("release outcome: validated v0.15.0 (status 0, gate status 0)\nthe release left these engine files; ")
    assert (_moves(release), release.message(), release.project.home.view().state) == (1, f"{MESSAGE}[valid]\n", LockState.ABSENT)


def test_a_release_put_right_by_hand_is_validated(release: Posts) -> None:
    """Refused while a file differs, with the same record state again, and accepted once it is back."""
    release.save(_at(release, State.UNVALIDATED))
    release.project.write(VERSION, b"0.15.0 -- Other\n")
    assert (release.retry(0).status, release.project.disk().state) == (FAILED, State.UNVALIDATED)
    release.project.write(VERSION, WRITTEN[VERSION])
    assert release.retry(0).status == 0


def test_a_stop_after_the_swap_is_finished_without_another(release: Posts) -> None:
    """The valid tag is acknowledged, even though a file was edited since."""
    valid = _stopped(release, moved=True)
    release.project.write(VERSION, b"later work\n")
    run = release.retry(0)
    assert (run.status, _moves(release), release.project.simulation.facts.refs[TAG]) == (0, 0, valid)
    assert (release.project.disk().state, (release.project.root / VERSION).read_bytes()) == (State.VALIDATED, b"later work\n")


def test_a_stop_before_the_swap_is_tried_again(release: Posts) -> None:
    """The same object, under a second intent."""
    valid = _stopped(release, moved=False)
    assert (release.retry(0).status, _moves(release), release.project.simulation.facts.refs[TAG]) == (0, 1, valid)
    finals = [intent.state for intent in release.project.disk().intents if intent.kind is IntentKind.FINALIZATION]
    assert finals == [IntentState.POSSIBLY_APPLIED, IntentState.APPLIED]


def test_an_edit_after_the_stop_prevents_the_validation(release: Posts) -> None:
    """Every check runs again before the swap."""
    _stopped(release, moved=False)
    release.project.write(VERSION, b"0.15.0 -- Other\n")
    run = release.retry(0)
    assert (run.status, _moves(release), release.message()) == (FAILED, 0, MESSAGE)
    assert release.project.disk().state is State.UNVALIDATED


def test_a_stop_that_held_the_lock_is_taken_over(release: Posts) -> None:
    """The dead process left no kept lock: it is acquired, and the record read again."""
    release.save(_at(release, State.UNVALIDATED))
    release.project.resume()
    assert release.project.home.view().state is LockState.HELD
    release.facts.states[release.facts.pid] = ProcessState.DEAD
    release.facts.pid += 1
    assert (release.retry(0).status, release.project.home.view().state) == (0, LockState.ABSENT)


@pytest.mark.parametrize("state", [State.AWAITING_GATE, State.RESTORING, State.RESTORATION_INCOMPLETE])
def test_a_red_result_is_undone_by_a_retry(release: Posts, state: State) -> None:
    """A stop before or during the restoration."""
    release.save(_at(release, state, 2))
    run = release.retry(2)
    assert (run.status, release.project.disk().state, TAG in release.project.simulation.facts.refs) == (FAILED, State.RESTORED, False)


def test_a_red_result_that_still_cannot_be_undone_is_status_three(release: Posts) -> None:
    """Also when the status given is 1."""
    release.save(_at(release, State.RESTORATION_INCOMPLETE, 1))
    release.project.write(VERSION, b"mine\n")
    assert (release.retry(1).status, release.project.disk().state) == (INCOMPLETE, State.RESTORATION_INCOMPLETE)


@pytest.mark.parametrize("state", [State.RESTORING, State.RESTORATION_INCOMPLETE])
def test_a_green_release_whose_restoration_began_is_never_validated(release: Posts, state: State) -> None:
    """Someone chose `crel`: the retry changes nothing and names it again."""
    release.save(_at(release, state))
    before = release.project.state()
    run = release.retry(0)
    assert (run.status, release.project.state(), release.project.disk().state) == (INCOMPLETE, before, state)
    assert "the restoration of this release has begun" in run.err
    assert run.err.endswith("release outcome: incomplete v0.15.0 (status 3, gate status 0)\nrecover it with crel\n")


# With an id `pre` has just issued.


def _gate_that_changed_the_tooling(build: Builds) -> str:
    """Make a release whose green gate changed the tooling, put the tooling back, and return the id its record holds."""
    handoff = build.handoff(build.run("rel"))
    engine = build.release.project.tooling / "tools/release_workflow/cli.py"
    kept = engine.read_bytes()
    engine.write_bytes(b"edited\n")
    first = post_after(build, "0", environment={"release_build_root": f"{build.root}\\", "release_transaction": handoff.identifier,
                                               "release_gate_token": handoff.gate_token})
    record = build.release.disk()
    assert (first.status, record.state) == (FAILED, State.UNVALIDATED)
    engine.write_bytes(kept)
    return record.transaction


def test_the_id_of_a_real_release_continues_it_from_a_fresh_shell(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """The tooling changed during the gate, was put back, and the id read from the record finishes the release."""
    build = builds(git_sandbox, lock_facts)
    assert post_after(build, "--transaction", _gate_that_changed_the_tooling(build), "0").status == 0
    refs = build.release.simulation.facts.refs
    assert build.release.simulation.objects(build.root).read_tag(refs[RELEASE_TAG]).message.endswith("\n[valid]\n")


def test_the_id_of_a_real_release_takes_no_other_result(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """A red status after the recorded green one is refused, and the release waits as it was."""
    build = builds(git_sandbox, lock_facts)
    assert post_after(build, "--transaction", _gate_that_changed_the_tooling(build), "1").status == REFUSED
    assert build.release.disk().state is State.UNVALIDATED


# eof
