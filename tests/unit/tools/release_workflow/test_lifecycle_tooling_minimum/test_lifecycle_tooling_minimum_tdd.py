"""The tooling version, its comparison with a project's minimum, and the single tag fetch.

Step 4 of v0.14.0 build-release-lifecycle (design decisions Q13 and Q14). The
tooling has its own Git directory here; `test_tooling_private_namespace_tdd.py`
covers a tooling that shares the project's.
"""

from __future__ import annotations

import subprocess
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.minimum_support import (
    AMBIGUOUS,
    UNVALIDATED,
    MinimumWorld,
    separate_world,
)
from tools.release_workflow.git_refs import GitRefs, TagFetchError
from tools.release_workflow.lifecycle.tooling_minimum import PRODUCTION
from tools.release_workflow.repository_mutex import repository_mutex
from tools.release_workflow.windows_process import (
    MutexBusyError,
    ProcessIdentity,
    ProcessState,
    current_identity,
    process_state,
)

if TYPE_CHECKING:
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

_INVALID = 2
_OTHER = "refs/release-workflow/tooling-tags/8-5"


@pytest.fixture
def world(git_sandbox: GitSandbox) -> MinimumWorld:
    """A consumer project and a tooling with its own Git directory."""
    return separate_world(git_sandbox)


@pytest.mark.parametrize(("required", "satisfied"), [("1.2.0", True), ("1.1.9", True), ("0.99.0", True), ("1.2.1", False), ("1.10.0", False), ("2.0.0", False)])
def test_versions_compare_numerically(world: MinimumWorld, required: str, *, satisfied: bool) -> None:
    """An equal or higher tooling satisfies the minimum, and 1.10 is above 1.2."""
    world.tag("v1.2.0", world.commit("release"), local=True)
    verdict = world.check(required).compare()
    assert verdict.satisfied is satisfied
    assert str(verdict.tooling.version) == "1.2.0"
    assert world.calls == []


def test_the_highest_reachable_release_is_the_version(world: MinimumWorld) -> None:
    """Later commits keep the version of the last release below them."""
    world.tag("v1.1.0", world.commit("first"), local=True)
    world.tag("v1.3.0", world.commit("second"), local=True)
    world.commit("work")
    assert str(world.check().compare().tooling.version) == "1.3.0"


def test_without_a_declaration_nothing_is_compared_or_fetched(world: MinimumWorld) -> None:
    """No minimum means no Git call, even when a fetch is offered."""
    check = world.check(None)
    assert check.compare().satisfied
    assert check.fetch_once(world.refusals).satisfied
    assert check.close() == ()
    assert (world.calls, world.simulation.git.facts.history.calls) == ([], [])


@pytest.mark.parametrize(("name", "message"), [("v1.2.0-SNAPSHOT", "marker\n"), ("v1.2.0", UNVALIDATED)])
def test_an_unfinished_release_is_no_version(world: MinimumWorld, name: str, message: str) -> None:
    """A snapshot marker and an unvalidated release never count."""
    world.tag(name, world.commit("release"), message, local=True)
    verdict = world.check().compare()
    assert (verdict.satisfied, verdict.tooling.version) == (False, None)
    assert "no validated release is reachable from its HEAD" in verdict.tooling.problem


def test_an_unreachable_release_is_no_version(world: MinimumWorld) -> None:
    """A release on another branch than the tooling's does not count."""
    base = world.commit("base")
    world.tag("v1.2.0", world.commit("release"), local=True)
    world.simulation.point("refs/heads/main", base)
    assert world.check().compare().tooling.version is None


@pytest.mark.parametrize("unreadable", ["ambiguous", "unborn", "directory"])
def test_a_refused_history_is_an_unknown_version(world: MinimumWorld, unreadable: str, git_sandbox: GitSandbox) -> None:
    """The reason is kept, and the comparison fails closed."""
    expected = {"ambiguous": "ambiguous release v1.2.0", "unborn": "Git exited 1", "directory": "Cannot validate project root"}[unreadable]
    if unreadable == "ambiguous":
        world.tag("v1.2.0", world.commit("release"), AMBIGUOUS, local=True)
    elif unreadable == "directory":
        world.tooling = git_sandbox.home / "plain"
        world.tooling.mkdir()
    verdict = world.check().compare()
    assert (verdict.satisfied, verdict.tooling.version) == (False, None)
    assert expected in verdict.tooling.problem


def test_a_refusal_names_both_versions_the_place_and_the_update(world: MinimumWorld) -> None:
    """The error is an input failure, status 2, and says what to do."""
    world.tag("v1.1.0", world.commit("release"), local=True)
    error = world.check().compare().refusal()
    assert error.exit_code == _INVALID
    for part in ("version 1.1.0", "minimum-version = 1.2.0", str(world.tooling), str(world.project / ".release.ini"),
                 "tags may not be fetched", "pull its `main` branch", "run its setup"):
        assert part in str(error)


def test_an_unknown_version_is_said_to_be_unknown(world: MinimumWorld) -> None:
    """The message gives the reason instead of a version."""
    world.commit("work")
    assert "version is unknown: no validated release" in str(world.check().compare().refusal())


def test_one_fetch_makes_a_missing_release_sufficient(world: MinimumWorld) -> None:
    """The refusals run first, then one fetch under the tooling's mutex, into its own tags."""
    world.tag("v1.2.0", world.commit("release"), remote=True)
    check = world.check()
    assert not check.compare().satisfied
    assert check.fetch_once(world.refusals).satisfied
    assert world.names == ["refusals", "upstream_of_main", "mutex", "under", "fetch_tags", "released"]
    assert world.calls[2] == ("mutex", str((world.tooling / ".git").resolve()))
    assert world.calls[4] == ("fetch_tags", "origin", "refs/tags/*")
    assert check.diagnostics == ()


def test_the_locked_replan_compares_again_without_a_fetch(world: MinimumWorld) -> None:
    """The fetched tags are ordinary tags, and closing has nothing to delete."""
    world.tag("v1.2.0", world.commit("release"), remote=True)
    check = world.check()
    check.fetch_once(world.refusals)
    world.calls.clear()
    assert check.compare().satisfied
    assert check.fetch_once(world.refusals).satisfied
    assert check.close() == ()
    assert world.calls == []
    assert set(world.refs_under("refs/tags")) == {"refs/tags/v1.2.0"}


def test_a_satisfied_minimum_never_fetches(world: MinimumWorld) -> None:
    """The caller's refusals then keep their usual order, outside this check."""
    world.tag("v1.2.0", world.commit("release"), local=True)
    assert world.check().fetch_once(world.refusals).satisfied
    assert world.calls == []


@pytest.mark.parametrize("fetched", ["below", "unvalidated", "unreachable", "nothing"])
def test_an_insufficient_fetch_stops_and_is_not_repeated(world: MinimumWorld, fetched: str) -> None:
    """A lower, unvalidated or unreachable tag does not help; the message names the fetch, which runs once."""
    base = world.commit("base")
    if fetched == "below":
        world.tag("v1.1.0", base, remote=True)
    elif fetched == "unvalidated":
        world.tag("v1.2.0", base, UNVALIDATED, remote=True)
    elif fetched == "unreachable":
        world.tag("v1.2.0", world.commit("release"), remote=True)
        world.simulation.point("refs/heads/main", base)
    check = world.check()
    verdict = check.fetch_once(world.refusals)
    assert not verdict.satisfied
    assert "its tags were fetched from 'origin'" in str(verdict.refusal())
    assert not check.fetch_once(world.refusals).satisfied
    assert (world.names.count("fetch_tags"), world.names.count("refusals")) == (1, 1)


def test_an_earlier_refusal_prevents_the_fetch(world: MinimumWorld) -> None:
    """The caller's refusal propagates, and the attempt stays available."""
    world.tag("v1.2.0", world.commit("release"), remote=True)
    check = world.check()

    def refuse() -> None:
        message = "a release is pending"
        raise ValueError(message)

    with pytest.raises(ValueError, match="a release is pending"):
        check.fetch_once(refuse)
    assert world.calls == []
    assert check.fetch_once(world.refusals).satisfied


def test_a_tooling_without_an_upstream_is_not_fetched(world: MinimumWorld) -> None:
    """The remote is never guessed; the message names what is missing."""
    world.simulation.facts.upstream = None
    world.commit("work")
    verdict = world.check().fetch_once(world.refusals)
    assert not verdict.satisfied
    assert "no tag fetch ran: the branch `main` follows" in str(verdict.refusal())
    assert world.names == ["refusals", "upstream_of_main"]


def test_an_unreadable_tooling_is_not_fetched(world: MinimumWorld, git_sandbox: GitSandbox) -> None:
    """A folder that is no worktree has no remote to ask."""
    world.tooling = git_sandbox.home / "plain"
    world.tooling.mkdir()
    assert "no tag fetch ran" in str(world.check().fetch_once(world.refusals).refusal())
    assert world.names == ["refusals"]


def test_a_failed_transport_stops(world: MinimumWorld) -> None:
    """Git's reason reaches the message, and the mutex is released."""
    world.commit("work")
    world.simulation.fail("fetch_tags", TagFetchError(subprocess.CompletedProcess(["fetch"], 128, "", "fatal: could not read Username")))
    verdict = world.check().fetch_once(world.refusals)
    assert not verdict.satisfied
    assert "the fetch of its tags from 'origin' failed: Git exited 128: fatal: could not read Username" in str(verdict.refusal())
    assert world.names[-1] == "released"


def test_a_refused_tag_update_stops_even_when_other_tags_suffice(world: MinimumWorld) -> None:
    """An existing tag keeps its object, and a failed attempt is never a success."""
    first = world.commit("first")
    kept = world.tag("v1.0.0", first, local=True)
    world.tag("v1.0.0", first, "another\n", remote=True)
    world.tag("v1.2.0", world.commit("release"), remote=True)
    check = world.check()
    verdict = check.fetch_once(world.refusals)
    assert (str(verdict.tooling.version), verdict.satisfied, check.compare().satisfied) == ("1.2.0", False, False)
    assert "would clobber existing tag" in str(verdict.refusal())
    assert world.refs_under("refs/tags")["refs/tags/v1.0.0"] == kept


def test_a_busy_repository_is_not_a_fetch_result(world: MinimumWorld) -> None:
    """The caller reports contention with its own status."""
    world.commit("work")
    world.busy = True
    with pytest.raises(MutexBusyError):
        world.check().fetch_once(world.refusals)


def test_a_fetch_names_another_runs_private_tags(world: MinimumWorld) -> None:
    """Residue in the tooling's own repository is named there too, and stays."""
    commit = world.commit("release")
    world.simulation.point(f"{_OTHER}/v9.0.0", world.tag("v9.0.0", commit))
    world.states[ProcessIdentity(8, 5)] = ProcessState.DEAD
    check = world.check()
    assert not check.fetch_once(world.refusals).satisfied
    (line,) = check.diagnostics
    assert _OTHER in line
    assert "has ended" in line
    assert set(world.refs_under(_OTHER)) == {f"{_OTHER}/v9.0.0"}


def test_production_uses_the_real_refs_mutex_and_processes() -> None:
    """No simulated part is bound outside the tests."""
    assert (PRODUCTION.refs, PRODUCTION.mutex, PRODUCTION.owner, PRODUCTION.probe) == (GitRefs, repository_mutex, current_identity, process_state)


# eof
