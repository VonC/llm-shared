"""The private tags of a tooling that shares the project's common Git directory.

Step 4 of v0.14.0 build-release-lifecycle (design decision Q25). A fetch must
not change the project's tags, so it lands in a namespace of this invocation,
which only the minimum reads and which is deleted on every way out.
"""

from __future__ import annotations

import subprocess
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.minimum_support import (
    NAMESPACE,
    OWN,
    OWNER,
    MinimumWorld,
    shared_world,
)
from tools.release_workflow.git import GitCommandError
from tools.release_workflow.git_refs import TagFetchError
from tools.release_workflow.lifecycle.tooling_minimum import foreign_namespaces
from tools.release_workflow.windows_process import ProcessIdentity, ProcessState

if TYPE_CHECKING:
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

_FAILED = subprocess.CompletedProcess(["fetch"], 128, "", "fatal: the connection was lost")


@pytest.fixture
def world(git_sandbox: GitSandbox) -> MinimumWorld:
    """Project A and its linked tooling, one local release below the minimum and one sufficient on the remote."""
    built = shared_world(git_sandbox)
    built.tag("v1.0.0", built.commit("first"), local=True, remote=True)
    built.tag("v1.2.0", built.commit("release"), remote=True)
    return built


def test_fetched_tags_stay_out_of_the_project(world: MinimumWorld) -> None:
    """The minimum passes from the private tags while `refs/tags` is unchanged."""
    before = world.refs_under("refs/tags")
    check = world.check()
    verdict = check.fetch_once(world.refusals)
    assert (verdict.satisfied, str(verdict.tooling.version)) == (True, "1.2.0")
    assert ("fetch_tags", "origin", f"{OWN}/*") in world.calls
    assert set(world.refs_under(NAMESPACE)) == {f"{OWN}/v1.0.0", f"{OWN}/v1.2.0"}
    assert world.refs_under("refs/tags") == before


def test_the_locked_replan_reads_the_kept_tags_then_deletes_them(world: MinimumWorld) -> None:
    """The second comparison fetches nothing; closing deletes the namespace under the mutex, in one call."""
    check = world.check()
    check.fetch_once(world.refusals)
    world.calls.clear()
    assert check.compare().satisfied
    assert world.calls == []
    assert check.close() == ()
    assert world.names == ["mutex", "delete_all", "released"]
    assert world.refs_under(NAMESPACE) == {}
    assert check.close() == ()


def test_reachability_is_computed_again_at_the_current_head(world: MinimumWorld) -> None:
    """A tooling moved below the release no longer satisfies the minimum."""
    check = world.check()
    assert check.fetch_once(world.refusals).satisfied
    world.simulation.point("refs/heads/main", world.simulation.facts.commits[world.simulation.facts.refs["refs/heads/main"]].parent)
    assert str(check.compare().tooling.version) == "1.0.0"
    assert not check.compare().satisfied
    check.close()
    assert world.refs_under(NAMESPACE) == {}


@pytest.mark.parametrize("change", ["moved", "deleted", "added"])
def test_a_changed_private_tag_is_never_trusted(world: MinimumWorld, change: str) -> None:
    """The version becomes unknown; only the tags still holding their recorded object are deleted."""
    check = world.check()
    check.fetch_once(world.refusals)
    ref = f"{OWN}/v1.2.0"
    target = {"moved": world.simulation.facts.refs["refs/heads/main"], "deleted": None, "added": world.simulation.facts.refs[ref]}[change]
    world.simulation.point(f"{OWN}/v3.0.0" if change == "added" else ref, target)
    verdict = check.compare()
    assert (verdict.satisfied, verdict.tooling.version) == (False, None)
    assert f"the private tags {OWN} changed" in verdict.tooling.problem
    problems = check.close()
    assert set(world.refs_under(OWN)) == {"moved": {ref}, "deleted": set(), "added": {f"{OWN}/v3.0.0"}}[change]
    assert [ref in problem for problem in problems] == ([] if change == "added" else [True])


def test_a_conflicting_local_tag_fails_closed(world: MinimumWorld) -> None:
    """One version on two commits is a conflict, whichever side holds it."""
    world.tag("v1.2.0", world.commit("another release"), local=True)
    verdict = world.check("1.3.0").fetch_once(world.refusals)
    assert (verdict.satisfied, verdict.tooling.version) == (False, None)
    assert "conflicting tags v1.2.0 and v1.2.0" in verdict.tooling.problem


def test_a_still_insufficient_run_deletes_its_tags(world: MinimumWorld) -> None:
    """A refusal leaves nothing behind once the caller closes the check."""
    with world.check("2.0.0") as check:
        assert not check.fetch_once(world.refusals).satisfied
        assert world.refs_under(OWN)
    assert world.refs_under(NAMESPACE) == {}


@pytest.mark.parametrize("applied", [False, True])
def test_a_failed_fetch_deletes_what_it_wrote(world: MinimumWorld, *, applied: bool) -> None:
    """Partial tags are deleted at once, and are never used."""
    world.simulation.fail("fetch_tags", TagFetchError(_FAILED), applied=applied)
    check = world.check()
    verdict = check.fetch_once(world.refusals)
    assert (verdict.satisfied, str(verdict.tooling.version)) == (False, "1.0.0")
    assert "the connection was lost" in str(verdict.refusal())
    assert world.refs_under(NAMESPACE) == {}
    assert world.names[-1] == "released"
    assert check.close() == ()


def test_an_interrupted_fetch_deletes_what_it_wrote(world: MinimumWorld) -> None:
    """The interruption reaches the caller after the cleanup."""
    world.simulation.fail("fetch_tags", KeyboardInterrupt(), applied=True)
    with pytest.raises(KeyboardInterrupt):
        world.check().fetch_once(world.refusals)
    assert world.refs_under(NAMESPACE) == {}


def test_an_existing_namespace_of_this_process_is_refused(world: MinimumWorld) -> None:
    """A namespace this attempt did not make is neither read nor deleted."""
    old = world.simulation.facts.remote_tags["origin"]["v1.2.0"]
    world.simulation.point(f"{OWN}/v1.2.0", old)
    check = world.check()
    verdict = check.fetch_once(world.refusals)
    assert not verdict.satisfied
    assert f"{OWN} already holds tags" in str(verdict.refusal())
    assert "fetch_tags" not in world.names
    check.close()
    assert world.refs_under(OWN) == {f"{OWN}/v1.2.0": old}


def test_a_crashed_runs_tags_never_satisfy_the_minimum(world: MinimumWorld) -> None:
    """Upstream deleted the release, so only the residue holds it: it is named, not read and not deleted."""
    residue = f"{NAMESPACE}/8-5/v1.2.0"
    world.simulation.point(residue, world.simulation.facts.remote_tags["origin"].pop("v1.2.0"))
    world.states[ProcessIdentity(8, 5)] = ProcessState.DEAD
    check = world.check()
    assert not check.fetch_once(world.refusals).satisfied
    assert [f"{NAMESPACE}/8-5" in line for line in check.diagnostics] == [True]
    check.close()
    assert set(world.refs_under(NAMESPACE)) == {residue}


def test_other_namespaces_are_named_with_the_state_of_their_owner(world: MinimumWorld) -> None:
    """A live, a dead and two indeterminate owners; this process's own namespace is not listed."""
    target = world.simulation.facts.refs["refs/heads/main"]
    for owner in ("7-99", "8-5", "9-5", "10-5", "renamed"):
        for tag in ("v1", "v2"):
            world.simulation.point(f"{NAMESPACE}/{owner}/{tag}", target)
    world.states.update({ProcessIdentity(8, 5): ProcessState.ALIVE, ProcessIdentity(9, 5): ProcessState.DEAD})
    lines = foreign_namespaces(world.simulation.refs(world.tooling), OWNER, lambda owner: world.states.get(owner, ProcessState.UNKNOWN))
    states = {"8-5": "is still running", "9-5": "has ended", "10-5": "cannot be determined", "renamed": "cannot be determined"}
    assert {owner: next(line for line in lines if f"{NAMESPACE}/{owner} " in line).count(state) for owner, state in states.items()} == dict.fromkeys(states, 1)
    assert len(lines) == len(states)


def test_two_runs_read_and_delete_only_their_own_tags(world: MinimumWorld) -> None:
    """Each has its namespace; closing one leaves the other satisfied."""
    first = world.check()
    first.fetch_once(world.refusals)
    world.owner = ProcessIdentity(8, 5)
    world.states[OWNER] = ProcessState.ALIVE
    second = world.check()
    assert second.fetch_once(world.refusals).satisfied
    assert [OWN in line for line in second.diagnostics] == [True]
    first.close()
    assert second.compare().satisfied
    assert set(world.refs_under(NAMESPACE)) == {f"{NAMESPACE}/8-5/v1.0.0", f"{NAMESPACE}/8-5/v1.2.0"}


@pytest.mark.parametrize("failure", ["busy", "unknown"])
def test_a_cleanup_that_cannot_run_names_what_remains(world: MinimumWorld, failure: str) -> None:
    """The run keeps its result; the message names the namespace."""
    check = world.check()
    check.fetch_once(world.refusals)
    if failure == "busy":
        world.busy = True
    else:
        world.simulation.fail("delete_all", GitCommandError(subprocess.CompletedProcess(["update-ref"], 3, "", "stopped")))
    (problem,) = check.close()
    assert f"the private tags {OWN} may remain" in problem
    assert world.refs_under(OWN)


@pytest.mark.parametrize("failed", [False, True])
def test_unusual_tag_names_are_deleted_with_the_others(world: MinimumWorld, *, failed: bool) -> None:
    """Git accepts these names, and the fetch takes every tag: none may keep the namespace alive, or touch another's."""
    head = world.simulation.facts.refs["refs/heads/main"]
    for character in ("\u00a0", "\u2028"):
        world.tag(f"note{character}one", head, remote=True)
    other = f"{NAMESPACE}/8-5/v9.0.0"
    world.simulation.point(other, head)
    before = world.refs_under("refs/tags")
    if failed:
        world.simulation.fail("fetch_tags", TagFetchError(_FAILED), applied=True)
    check = world.check()
    assert check.fetch_once(world.refusals).satisfied is not failed
    assert len(world.refs_under(OWN)) == (0 if failed else 4)
    assert check.close() == ()
    assert (set(world.refs_under(NAMESPACE)), world.refs_under("refs/tags")) == ({other}, before)


# eof
