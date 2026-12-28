"""The minimum compared before the lock and under it, and the declarations read only once it holds.

Step 12 of v0.14.0 build-release-lifecycle. The fetch itself is tested with
`tooling_minimum.py`; here are the two comparisons, what is loaded after them,
and when the private tags go.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.git_write_simulation import (
    MAIN,
    SimulatedCommit,
)
from tests.unit.tools.release_workflow.minimum_support import (
    OWN,
    MinimumWorld,
    separate_world,
    shared_world,
)
from tools.release_workflow.artifacts import resolve_artifacts
from tools.release_workflow.configuration import (
    ConfigurationError,
    UntrustedConfigurationError,
    load_configuration,
)
from tools.release_workflow.invocation import InvocationContext
from tools.release_workflow.lifecycle.trusted_context import TrustedContext
from tools.release_workflow.paths import validate_project
from tools.release_workflow.runtime_identity import RuntimeIdentity

if TYPE_CHECKING:
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

_UNKNOWN = "[unknown]\nkey = value\n"


def _declare(world: MinimumWorld, minimum: str | None, more: str = "") -> None:
    """Write the `.release.ini` of the project."""
    tooling = "" if minimum is None else f"[tooling]\nminimum-version = {minimum}\n"
    (world.project / ".release.ini").write_text(tooling + more, encoding="utf-8")


def _trusted(world: MinimumWorld, minimum: str | None = "1.2.0", more: str = "") -> TrustedContext:
    """Start the reading of a project whose declarations changed after its invocation was read."""
    git = world.simulation.git
    project = validate_project(world.project, git)
    context = InvocationContext(project, RuntimeIdentity(world.tooling, "venvs/prepared"), git, load_configuration(project),
                                resolve_artifacts(project, git), "explicit-native", (), world.project, True, None, "", None, ())  # noqa: FBT003 - no console
    _declare(world, minimum, more)
    return TrustedContext(context, world.ports)


@pytest.fixture
def world(git_sandbox: GitSandbox) -> MinimumWorld:
    """A project and a tooling at 1.2.0, with its own Git directory."""
    found = separate_world(git_sandbox)
    found.tag("v1.2.0", found.commit("release"), local=True)
    return found


@pytest.fixture
def below(git_sandbox: GitSandbox) -> MinimumWorld:
    """A project whose tooling is a worktree of it, and has 1.2.0 on its remote only."""
    found = shared_world(git_sandbox)
    found.tag("v1.2.0", found.commit("release"), remote=True)
    return found


def test_the_declarations_are_loaded_once_the_minimum_holds(world: MinimumWorld) -> None:
    """The invocation gets those that were compared, and nothing remote is asked."""
    with _trusted(world) as trusted:
        trusted.compare(world.refusals)
        minimum = trusted.load().configuration.minimum
    assert (str(minimum), world.calls, trusted.diagnostics) == ("1.2.0", [], ())


def test_nothing_else_is_validated_below_the_minimum(world: MinimumWorld) -> None:
    """A newer tooling may know the section this one does not, so the minimum is what is reported."""
    world.simulation.facts.remote_tags["origin"] = {}
    with _trusted(world, "1.3.0", _UNKNOWN) as trusted, pytest.raises(UntrustedConfigurationError, match=r"minimum-version = 1\.3\.0"):
        trusted.compare(world.refusals)


def test_an_invalid_declaration_is_reported_at_the_minimum(world: MinimumWorld) -> None:
    """The comparison passes, and loading names the section."""
    with _trusted(world, more=_UNKNOWN) as trusted:
        trusted.compare(world.refusals)
        with pytest.raises(ConfigurationError, match="unknown") as refusal:
            trusted.load()
    assert not isinstance(refusal.value, UntrustedConfigurationError)


def test_a_refusal_of_the_caller_prevents_the_fetch(below: MinimumWorld) -> None:
    """It leaves as it is."""

    def refuse() -> None:
        message = "a release is pending"
        raise ValueError(message)

    with _trusted(below) as trusted, pytest.raises(ValueError, match="a release is pending"):
        trusted.compare(refuse)
    assert "fetch_tags" not in below.names


def test_the_private_tags_go_after_the_second_comparison(below: MinimumWorld) -> None:
    """It still uses them, makes no fetch, and deletes them before the caller goes on."""
    with _trusted(below) as trusted:
        trusted.compare(below.refusals)
        assert below.refs_under(OWN)
        below.calls.clear()
        trusted.compare_again()
        assert (below.refs_under(OWN), "fetch_tags" in below.names) == ({}, False)


def test_the_private_tags_go_without_a_second_comparison(below: MinimumWorld) -> None:
    """Leaving the block is enough."""
    with _trusted(below) as trusted:
        trusted.compare(below.refusals)
        assert below.refs_under(OWN)
    assert below.refs_under(OWN) == {}


@pytest.mark.parametrize(("first", "second"), [("1.2.0", "1.2.1"), (None, "1.0.0")])
def test_a_higher_minimum_under_the_lock_is_refused(world: MinimumWorld, first: str | None, second: str) -> None:
    """Even one the tooling reaches: this run compared nothing with it."""
    with _trusted(world, first) as trusted:
        trusted.compare(world.refusals)
        _declare(world, second)
        with pytest.raises(UntrustedConfigurationError, match=rf"now requires tooling {second}.*run the command again"):
            trusted.compare_again()


@pytest.mark.parametrize("second", ["1.2.0", "1.1.0", None])
def test_another_declaration_under_the_lock_is_the_one_loaded(world: MinimumWorld, second: str | None) -> None:
    """An equal, lower or absent minimum asks for nothing new."""
    with _trusted(world) as trusted:
        trusted.compare(world.refusals)
        _declare(world, second)
        trusted.compare_again()
        minimum = trusted.load().configuration.minimum
    assert (None if minimum is None else str(minimum)) == second


def test_a_tooling_that_went_back_under_the_lock_is_refused(world: MinimumWorld) -> None:
    """The second comparison reads its version again, and does not fetch."""
    with _trusted(world) as trusted:
        trusted.compare(world.refusals)
        simulation = world.simulation
        simulation.point(MAIN, simulation.store_commit(SimulatedCommit(simulation.store_tree({}), None, "elsewhere\n")))
        with pytest.raises(UntrustedConfigurationError, match="no validated release"):
            trusted.compare_again()
    assert "fetch_tags" not in world.names


# eof
