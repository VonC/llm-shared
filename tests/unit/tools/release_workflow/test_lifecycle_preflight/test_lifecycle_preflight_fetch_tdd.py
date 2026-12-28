"""The single fetch of the preflight, what comes before and after it, and the second plan under the lock.

Step 8 of v0.14.0 build-release-lifecycle. The tooling is a linked worktree of
the project, so what it fetches stays in private refs, or a separate checkout.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.lifecycle_support import ID, first_record
from tests.unit.tools.release_workflow.minimum_support import NAMESPACE, VALID
from tests.unit.tools.release_workflow.preflight_support import (
    CURATED_INI,
    SNAPSHOT_TEXT,
    Preflights,
    releasable_project,
)
from tools.release_workflow.artifacts import prepare_artifacts
from tools.release_workflow.git import GitPolicyError
from tools.release_workflow.git_queries import SigningReadiness
from tools.release_workflow.invocation import InvocationRequest
from tools.release_workflow.lifecycle.transaction import RECORD_NAME, directory_name
from tools.release_workflow.operation_lock import OperationLock
from tools.release_workflow.windows_process import MutexBusyError

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

_TAGGER = "Release User <user@example.invalid> 1731400000 +0100"
_CURATED = CURATED_INI.decode()


def _minimum(version: str, mode: str = _CURATED) -> bytes:
    """Declare a tooling minimum, in curated mode unless another is given."""
    return f"[tooling]\nminimum-version = {version}\n{mode}".encode()


def _below(preflights: Preflights, *, remote: bool = True, mode: str = _CURATED) -> Preflights:
    """Require 0.14.5, which only the remote of the tooling has, when `remote`."""
    project, simulation = preflights.project, preflights.project.simulation
    project.commit({".release.ini": _minimum("0.14.5", mode)})
    simulation.facts.upstream = "origin"
    simulation.facts.remote_tags["origin"] = {}
    if remote:
        head = simulation.facts.refs["refs/heads/main"]
        tag = simulation.objects(project.root).tag(head, "v0.14.5", _TAGGER, VALID)
        simulation.facts.remote_tags["origin"]["v0.14.5"] = tag
    project.calls.clear()
    return preflights


@pytest.fixture
def shared(git_sandbox: GitSandbox, lock_facts: LockFacts) -> Preflights:
    """A project below its minimum, released by a linked worktree of its own repository."""
    return _below(Preflights(releasable_project(git_sandbox, curated=True, tooling=git_sandbox.linked_worktree()), lock_facts))


def _private(preflights: Preflights) -> list[str]:
    """Return the private tags that exist now."""
    return [name for name in preflights.project.simulation.facts.refs if name.startswith(NAMESPACE)]


def test_order_around_the_fetch(shared: Preflights) -> None:
    """Checks 2, 3, 4 and 10 run before the fetch, everything else after it, and check 10 only once."""
    with shared.start() as preflight:
        assert str(preflight.run().target) == "0.15.0"
    names = shared.names()
    fetched = names.index("fetch_tags")
    assert names.count("fetch_tags") == 1
    for early in ("operation_in_progress", "symbolic_head", "identities", "signing_readiness", "tag_signing_setting"):
        assert names.count(early) == 1
        assert names.index(early) < fetched
    for late in ("describe", "status", "index_entries"):
        assert names.index(late) > fetched
    assert shared.project.calls.index(("tag_records", "main")) > fetched


def test_mutex_is_free_when_the_lock_is_requested(shared: Preflights) -> None:
    """The fetch gives the repository mutex back before `run` returns, and the lock can then be taken."""
    calls = shared.project.calls
    with shared.start() as preflight:
        preflight.run()
        assert shared.names().count("mutex") == shared.names().count("released") == 1
        assert not (shared.project.root / ".reviews").exists()
        context = preflight.context
        lock = OperationLock(prepare_artifacts(context.artifacts, context.git), probe=shared.facts.probe).acquire()
        calls.clear()
        plan = preflight.replan()
        lock.release()
    assert "fetch_tags" not in shared.names()
    assert str(plan.target) == "0.15.0"


def test_replan_uses_the_private_tags_then_deletes_them(shared: Preflights) -> None:
    """The second comparison still holds without a fetch; the project's own tags never change."""
    before = {name for name in shared.project.simulation.facts.refs if name.startswith("refs/tags/")}
    with shared.start() as preflight:
        first = preflight.run()
        assert _private(shared) == [f"{NAMESPACE}/7-99/v0.14.5"]
        second = preflight.replan()
        assert _private(shared) == []
    assert second == first
    assert {name for name in shared.project.simulation.facts.refs if name.startswith("refs/tags/")} == before
    assert preflight.diagnostics == ()


def test_private_tags_go_when_the_release_stops_between_both_plans(shared: Preflights) -> None:
    """Leaving the block deletes them although nothing was planned again."""
    with shared.start() as preflight:
        preflight.run()
    assert _private(shared) == []


def test_private_tags_go_after_a_refusal(shared: Preflights) -> None:
    """A check that refuses after the fetch leaves no private tag, and the fetch ran once."""
    (shared.project.root / "version.txt").write_bytes(SNAPSHOT_TEXT + b"more\n")
    assert "version.txt (.M); prepare and commit them first" in shared.refused()
    assert shared.names().count("fetch_tags") == 1
    assert _private(shared) == []


def test_moved_head_is_compared_again(shared: Preflights) -> None:
    """The second plan refuses when the private tag is no longer reachable, without another fetch."""
    simulation = shared.project.simulation
    with shared.start() as preflight:
        preflight.run()
        parent = simulation.facts.commits[simulation.facts.refs["refs/heads/main"]].parent
        simulation.point("refs/heads/main", parent)
        message = shared_refusal(preflight.replan)
    assert "is version 0.14.0" in message
    assert shared.names().count("fetch_tags") == 1
    assert _private(shared) == []


def shared_refusal(attempt: Callable[[], object]) -> str:
    """Return the message of a refusal that also deletes private tags."""
    with pytest.raises(ValueError, match=r"(?s).") as caught:
        attempt()
    assert getattr(caught.value, "exit_code", None) == 2  # noqa: PLR2004 - the status of a refusal
    return str(caught.value)


def test_tooling_still_below_after_the_fetch(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """A separate tooling names both versions, its path and the fetch, and nothing after check 1 ran."""
    preflights = _below(Preflights(releasable_project(git_sandbox, curated=True), lock_facts), remote=False)
    message = preflights.refused()
    for expected in ("minimum-version = 0.14.5", "is version 0.14.0", str(preflights.project.tooling), "its tags were fetched from 'origin'"):
        assert expected in message
    assert "describe" not in preflights.names()


@pytest.mark.parametrize("remote", [True, False], ids=["satisfied", "still below"])
def test_git_cliff_is_provisioned_only_once_the_minimum_holds(git_sandbox: GitSandbox, lock_facts: LockFacts, *, remote: bool) -> None:
    """A generated release downloads git-cliff after the fetch and the passing comparison, and never when that one fails."""
    project = releasable_project(git_sandbox, tooling=git_sandbox.linked_worktree())
    preflights = _below(Preflights(project, lock_facts), remote=remote, mode="")
    if remote:
        preflights.run()
        names = preflights.names()
        assert names.index("fetch_tags") < names.index("provision")
    else:
        assert "minimum-version = 0.14.5" in preflights.refused()
        assert "fetch_tags" in preflights.names()
        assert "provision" not in preflights.names()


def test_satisfied_minimum_never_fetches(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """A tooling at the minimum is released without a remote operation."""
    preflights = Preflights(releasable_project(git_sandbox, curated=True), lock_facts)
    preflights.project.commit({".release.ini": _minimum("0.14.0")})
    preflights.run()
    assert "fetch_tags" not in preflights.names()


def _operation(preflights: Preflights) -> None:
    """Leave a merge in progress."""
    preflights.project.simulation.facts.operations[preflights.project.root.resolve()] = "merge"


def _pending(preflights: Preflights) -> None:
    """Leave a release pending."""
    root: Path = preflights.project.root
    directory = root / ".reviews" / directory_name(ID)
    directory.mkdir(parents=True)
    (directory / RECORD_NAME).write_bytes(first_record(root).encode())


def _notes(preflights: Preflights) -> None:
    """Put the validation line in the notes."""
    preflights.project.commit({"version.txt": SNAPSHOT_TEXT + b"[valid]\n"})


def _title(preflights: Preflights) -> None:
    """Give a title no handoff can carry."""
    preflights.project.commit({"version.txt": b"0.15.0-SNAPSHOT -- " + b"t" * 7001 + b"\n\nNotes\n"})


def _identity(preflights: Preflights) -> None:
    """Leave the committer unknown."""
    preflights.project.simulation.fail("identities", GitPolicyError("Please tell me who you are"))


def _signing(preflights: Preflights) -> None:
    """Lose the signing key."""
    preflights.project.simulation.facts.signing = SigningReadiness(required=True, problem="the key is missing")


def _tag_signing(preflights: Preflights) -> None:
    """Ask for signed tags."""
    preflights.project.simulation.facts.tag_signing = "tag.forceSignAnnotated"


@pytest.mark.parametrize(("arrange", "expected"), [
    (_operation, "a merge is in progress"), (_pending, "is pending"), (_notes, "'[valid]'"), (_title, "7001 UTF-16 code units"),
    (_identity, "Please tell me who you are"), (_signing, "the key is missing"), (_tag_signing, "tag.forceSignAnnotated asks for signed tags"),
], ids=["operation", "pending", "notes", "title", "identity", "signing", "tag signing"])
def test_early_refusal_prevents_the_fetch(shared: Preflights, arrange: Callable[[Preflights], None], expected: str) -> None:
    """Whatever checks 2, 3, 4 and 10 refuse stops the release before anything remote."""
    arrange(shared)
    assert expected in shared.refused()
    assert "fetch_tags" not in shared.names()


def test_busy_repository_is_contention(shared: Preflights, monkeypatch: pytest.MonkeyPatch) -> None:
    """Another run that keeps the repository is status 1, since the same command can pass later."""

    def busy(_self: object, _refusals: object) -> None:
        message = "another run holds the repository"
        raise MutexBusyError(message)

    preflight = shared.start()
    monkeypatch.setattr("tools.release_workflow.lifecycle.tooling_minimum.MinimumCheck.fetch_once", busy)
    assert "cannot be fetched now, so nothing is written: another run holds the repository" in shared.refused(preflight.run, status=1)


@pytest.fixture
def plain(git_sandbox: GitSandbox, lock_facts: LockFacts) -> Preflights:
    """A curated project that declares no minimum."""
    return Preflights(releasable_project(git_sandbox, curated=True), lock_facts)


@pytest.mark.parametrize(("text", "expected"), [
    (b"0.15.0-SNAPSHOT -- " + b"t" * 7001 + b"\n\nNotes\n", "7001 UTF-16 code units"),
    (SNAPSHOT_TEXT + b"[valid]\n", "'[valid]'"),
], ids=["title", "notes"])
def test_text_that_changed_is_refused_by_the_replan(plain: Preflights, text: bytes, expected: str) -> None:
    """A title that grew, or notes that now mislead the reader, stop the release with nothing written."""
    with plain.start() as preflight:
        preflight.run()
        plain.project.commit({"version.txt": text})
        assert expected in plain.refused(preflight.replan)


def test_replan_reads_the_declarations_again(plain: Preflights) -> None:
    """A minimum declared meanwhile was compared with nothing; another valid declaration is used."""
    with plain.start() as preflight:
        preflight.run()
        plain.project.commit({"package.json": b'{\n  "name": "a",\n  "version": "0.15.0-SNAPSHOT"\n}\n',
                              ".release.ini": CURATED_INI + b"[source:npm]\nform = snapshot\n"})
        assert [owned.path for owned in preflight.replan().owned] == ["version.txt", "package.json"]
        plain.project.commit({".release.ini": _minimum("0.14.0")})
        assert "now requires tooling 0.14.0" in plain.refused(preflight.replan)


def test_date_is_captured_once(plain: Preflights) -> None:
    """A release that passes midnight keeps the date it started with."""
    with plain.start() as preflight:
        first = preflight.run()
        plain.clock = plain.clock.replace(day=17)
        assert preflight.replan().date == first.date == "2026-12-16"


def test_unchanged_tooling_keeps_its_description_and_consent(plain: Preflights) -> None:
    """A tag fetched meanwhile changes nothing, and nobody is asked again under the lock."""
    project = plain.project
    (project.tooling / "docs/notes.md").write_bytes(b"edited\n")
    plain.answer = True
    with plain.start() as preflight:
        first = preflight.run()
        project.tooling_simulation.facts.description = "v0.14.1-0-gabc1234"
        assert preflight.replan() == first
        assert preflight.replan().trailer == "llm-shared v0.14.0-4-gabc1234"
        assert len(plain.questions) == 1
        (project.tooling / "docs/notes.md").write_bytes(b"edited again\n")
        assert "--allow-modified-tooling" in plain.refused(preflight.replan)


def test_changed_tooling_is_described_again(plain: Preflights) -> None:
    """A tooling edited between both plans needs the option, and its new description goes into the trailer."""
    project = plain.project
    plain.request = InvocationRequest(allow_modified_tooling=True)
    with plain.start() as preflight:
        preflight.run()
        (project.tooling / "docs/notes.md").write_bytes(b"edited\n")
        project.tooling_simulation.facts.description = "v0.14.0-4-gabc1234-dirty"
        assert preflight.replan().trailer == "llm-shared v0.14.0-4-gabc1234-dirty"


# eof
