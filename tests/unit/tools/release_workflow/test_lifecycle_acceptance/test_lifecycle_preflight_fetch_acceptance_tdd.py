"""A release below the minimum tooling version: its one fetch, the private tags, and what no fetch can change.

Step 14 of v0.14.0 build-release-lifecycle, the rows of acceptance criterion AC1
about the tooling's tags. A release may fetch once, and only when nothing else
would refuse it; an ordinary build never does.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.git_write_simulation import (
    MAIN,
    SimulatedCommit,
)
from tests.unit.tools.release_workflow.lifecycle_acceptance_support import (
    CHANGELOG,
    EXECUTION,
    INVALID,
    RELEASE_TAG,
    SNAPSHOT_TEXT,
    VERSION,
    World,
    awaiting,
    world,
)
from tests.unit.tools.release_workflow.lifecycle_support import first_record
from tests.unit.tools.release_workflow.minimum_support import (
    NAMESPACE,
    UNVALIDATED,
    VALID,
)
from tests.unit.tools.release_workflow.preflight_support import RELEASED_TAG
from tests.unit.tools.release_workflow.test_lifecycle_acceptance.acceptance_rows import (
    case,
    rows,
)
from tools.release_workflow.git import GitPolicyError
from tools.release_workflow.git_queries import SigningReadiness
from tools.release_workflow.lifecycle import admission
from tools.release_workflow.lifecycle.record import State
from tools.release_workflow.lifecycle.transaction import RECORD_NAME, directory_name
from tools.release_workflow.operation_lock import OperationLock
from tools.release_workflow.windows_process import ProcessIdentity, ProcessState

if TYPE_CHECKING:
    from collections.abc import Callable

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

_TAGGER = "Release User <user@example.invalid> 1731400000 +0100"
_CURATED = "[changelog]\nmode = curated\n"
_NEWER = "v0.14.5"
_PENDING = "20261216T101502-8f3c2a91d04e7b65"
_OTHER = ProcessIdentity(8, 1)
_OTHER_TAG = f"{NAMESPACE}/{_OTHER.pid}-{_OTHER.created}/{_NEWER}"


@pytest.fixture
def project(git_sandbox: GitSandbox, lock_facts: LockFacts) -> World:
    """A project whose changelog a person writes."""
    return world(git_sandbox, lock_facts)


def _as_it_is(_project: World) -> None:
    """Change nothing more."""


def _signed_tags(project: World) -> None:
    """Ask for signed tags."""
    project.simulation.facts.tag_signing = "tag.gpgSign"


def _nobody(project: World) -> None:
    """Leave the committer unknown."""
    project.simulation.fail("identities", GitPolicyError("Please tell me who you are"))


def _signing(project: World) -> None:
    """Ask for a signature by a key the agent does not hold."""
    project.simulation.facts.signing = SigningReadiness(required=True, problem="the SSH agent does not hold the configured signing key")


def _requires(project: World, *, generated: bool = False) -> None:
    """Require a version no local tag of the tooling reaches, and give it a remote without that version."""
    declared = "" if generated else _CURATED
    project.release.project.commit({".release.ini": f"[tooling]\nminimum-version = {_NEWER.removeprefix('v')}\n{declared}".encode()})
    facts = project.simulation.facts
    facts.upstream, facts.remote_tags["origin"] = "origin", {}
    facts.calls.clear()


def _offers(project: World, message: str = VALID, *, on: str | None = None) -> None:
    """Put the required version on the remote, on HEAD unless told otherwise."""
    facts = project.simulation.facts
    commit = facts.refs[MAIN] if on is None else on
    facts.remote_tags["origin"][_NEWER] = project.simulation.objects(project.root).tag(commit, _NEWER, _TAGGER, message)
    facts.calls.clear()


def _private(project: World) -> list[str]:
    """Return the private tags that exist now."""
    return [name for name in project.simulation.facts.refs if name.startswith(NAMESPACE)]


def _tags(project: World) -> dict[str, str]:
    """Return the ordinary tags."""
    return {name: held for name, held in project.simulation.facts.refs.items() if name.startswith("refs/tags/")}


def _unreachable(project: World) -> None:
    """Offer the version on another line of commits."""
    _offers(project, on=project.simulation.store_commit(SimulatedCommit(project.simulation.store_tree({}), None, "elsewhere\n")))


def _ineligible(project: World) -> None:
    """Offer a version nobody validated."""
    _offers(project, UNVALIDATED)


def _no_remote(project: World) -> None:
    """Leave `main` without an upstream, and the tooling without a version."""
    project.simulation.point(RELEASED_TAG, None)
    project.simulation.facts.upstream = None


def _clobbers(project: World) -> None:
    """Offer another object under the name of a local tag."""
    project.simulation.facts.remote_tags["origin"]["v0.14.0"] = project.simulation.facts.refs[MAIN]


def _credentials(project: World) -> None:
    """Need credentials nobody can type."""
    _offers(project)
    project.simulation.fail("fetch_tags", GitPolicyError("could not read Username: terminal prompts disabled"))


@pytest.mark.parametrize(("arrange", "said", "fetches"), [
    case("Tooling below `minimum-version`, still below after the fetch attempt", _as_it_is, "its tags were fetched from 'origin'", 1),
    case("Fetched tags unreachable from the tooling's HEAD, or ineligible", _ineligible, "its tags were fetched from 'origin'", 1),
    case("Tooling `main` without a configured remote, version unknown", _no_remote, "not a configured remote", 0),
    case("A fetch whose tag update would replace an existing tooling tag", _clobbers, "would clobber existing tag", 1),
    case("Non-interactive `brel` whose fetch needs credentials", _credentials, "terminal prompts disabled", 1),
])
def test_a_tooling_that_stays_below_the_minimum(project: World, arrange: Callable[[World], object], said: str, fetches: int) -> None:
    """Both versions, the tooling and the result of the only fetch; an existing tag never changes, and an ordinary build only warns."""
    _requires(project)
    arrange(project)
    before = _tags(project)
    run = project.run("pre", "rel")
    assert (run.status, run.out, project.names().count("fetch_tags")) == (INVALID, "", fetches)
    for part in ("minimum-version = 0.14.5", str(project.tooling), said):
        assert part in run.err
    assert (before.items() <= _tags(project).items(), project.stage(), _private(project)) == (True, None, [])
    project.simulation.facts.calls.clear()
    ordinary = project.run("pre")
    project.handoff = project.build.handoff(ordinary)
    after = project.gate(0)
    (project.root / "build.bat").write_bytes(b"")
    routed = project.run("build", entry="alias-batch")
    assert [(run.status, run.err.count("warning: ")) for run in (ordinary, after, routed)] == [(0, 1)] * 3
    assert "fetch_tags" not in project.names()


@rows("Fetched tags unreachable from the tooling's HEAD, or ineligible")
def test_a_fetched_version_head_does_not_reach(project: World) -> None:
    """The refusal names the fetch, and the tag it added stays."""
    _requires(project)
    _unreachable(project)
    assert "its tags were fetched from 'origin'" in project.run("pre", "rel").err
    assert f"refs/tags/{_NEWER}" in _tags(project)


@rows("Tooling below `minimum-version`, still below after the fetch attempt")
def test_a_pending_release_is_recovered_below_the_minimum(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """`crel` reads the record alone, whatever the project requires now."""
    project = awaiting(git_sandbox, lock_facts)
    project.end()
    (project.root / ".release.ini").write_bytes(b"[tooling]\nminimum-version = 9.0.0\n[future]\nx = 1\n" + _CURATED.encode())
    run = project.run("recover")
    assert (run.status, project.stage(), project.record().state) == (EXECUTION, None, State.RESTORED)


@rows("Tooling below the minimum locally, a satisfying release reachable after the fetch",
      "Same, the locked replan of a tooling with its own Git directory", "Tooling clone without any reachable release tag")
@pytest.mark.parametrize("known", [True, False])
def test_a_tooling_raised_by_the_fetch(project: World, *, known: bool) -> None:
    """One fetch, although the plan is made twice; the trailer is the description of the tooling, whichever tag it names."""
    _requires(project)
    # The simulation gives both repositories the same tags, so the version fetched for the tooling is a release of the project too.
    sections = b"# Changelog\n\n## 0.15.0\n\n- Signed.\n\n## 0.14.5\n\n- Raised.\n"
    project.release.project.commit({CHANGELOG: sections + (b"\n## 0.14.0\n\n- Lit.\n" if known else b"")})
    if not known:
        project.simulation.point(RELEASED_TAG, None)
    _offers(project)
    project.release.project.tooling_simulation.facts.description = "v0.14.5-2-gdef5678"
    project.prepare("rel")
    names = project.names()
    assert (names.count("fetch_tags"), names.count("describe") >= 1, names.index("describe") > names.index("fetch_tags")) == (1, True, True)
    tag = project.simulation.objects(project.root).read_tag(project.simulation.facts.refs[RELEASE_TAG])
    assert tag.message.endswith("Release tooling: llm-shared v0.14.5-2-gdef5678\n")


@rows("Tooling below the minimum locally and satisfied after the fetch, a dirty managed path")
def test_a_dirty_source_is_found_after_the_fetch(project: World) -> None:
    """The declarations that name the managed paths are trusted only then."""
    _requires(project)
    _offers(project)
    (project.root / VERSION).write_bytes(SNAPSHOT_TEXT + b"more\n")
    run = project.run("pre", "rel")
    assert (run.status, "version.txt (.M); prepare and commit them first" in run.err) == (INVALID, True)
    assert project.names().count("fetch_tags") == 1


@pytest.fixture
def linked(git_sandbox: GitSandbox, lock_facts: LockFacts) -> World:
    """A project released by a linked worktree of its own repository, below its minimum until a fetch."""
    found = world(git_sandbox, lock_facts, linked=True)
    _requires(found)
    _offers(found)
    return found


@rows("llm-shared's own `brel`, local tags below the minimum, a satisfying tag only upstream")
def test_a_shared_repository_gets_private_tags(linked: World) -> None:
    """Both plans pass on them after one fetch; they are gone afterwards, and only the release is new among the tags."""
    before = _tags(linked)
    linked.prepare("rel")
    assert (linked.names().count("fetch_tags"), linked.names().count("delete_all"), _private(linked)) == (1, 1, [])
    assert {name for name in _tags(linked) if name not in before} == {RELEASE_TAG}


@rows("Same, the tooling HEAD moved between the preflight and the locked replan")
def test_a_head_that_moved_is_compared_again(linked: World, monkeypatch: pytest.MonkeyPatch) -> None:
    """The private tag is no longer reached: refused without another fetch, and the private tags are gone."""
    acquire, facts = OperationLock.acquire, linked.simulation.facts

    def move(lock: OperationLock) -> OperationLock:
        linked.simulation.point(MAIN, facts.commits[facts.refs[MAIN]].parent)
        return acquire(lock)

    monkeypatch.setattr(OperationLock, "acquire", move)
    run = linked.run("pre", "rel")
    assert (run.status, "is version 0.14.0" in run.err, linked.stage()) == (INVALID, True, None)
    assert (linked.names().count("fetch_tags"), _private(linked)) == (1, [])


@rows("A private namespace left by a crashed invocation", "Two invocations fetching into one shared common directory")
@pytest.mark.parametrize("state", [ProcessState.DEAD, ProcessState.ALIVE])
def test_the_private_tags_of_another_run_are_never_used(linked: World, state: ProcessState) -> None:
    """The version they hold is gone upstream, so this run is refused; it names them, and leaves them."""
    held = linked.simulation.facts.remote_tags["origin"].pop(_NEWER)
    linked.simulation.point(_OTHER_TAG, held)
    linked.preflights.owners[_OTHER] = state
    run = linked.run("pre", "rel")
    assert (run.status, "minimum-version = 0.14.5" in run.err) == (INVALID, True)
    assert f"{NAMESPACE}/{_OTHER.pid}-{_OTHER.created}" in run.err
    assert _private(linked) == [_OTHER_TAG]


@rows("Two invocations fetching into one shared common directory")
def test_two_fetches_never_overlap(linked: World) -> None:
    """The mutex is taken before the fetch; a run that does not get it ends with status 1 and changes nothing."""
    linked.preflights.busy = True
    assert "another run holds the repository" in linked.refused("pre", "rel", status=EXECUTION)
    linked.preflights.busy = False
    linked.simulation.facts.calls.clear()
    linked.prepare("rel")
    assert linked.names().index("mutex") < linked.names().index("fetch_tags") < linked.names().index("released")


@rows("`status` in a linked checkout while another checkout's invocation holds a live namespace")
def test_status_names_a_live_namespace(linked: World) -> None:
    """With its owner, and without deleting anything."""
    linked.simulation.point(_OTHER_TAG, linked.simulation.facts.remote_tags["origin"][_NEWER])
    linked.release.facts.states[_OTHER.pid] = ProcessState.ALIVE
    run = linked.run("status")
    assert (run.status, f"{_OTHER.pid}-{_OTHER.created}" in run.err, _private(linked)) == (0, True, [_OTHER_TAG])


@rows("A refused run or a failed attempt after private refs were written")
@pytest.mark.parametrize("failure", ["refused", "failed"])
def test_private_tags_go_whatever_happens(linked: World, failure: str) -> None:
    """The ordinary tags are those from before."""
    before = _tags(linked)
    if failure == "refused":
        (linked.root / VERSION).write_bytes(SNAPSHOT_TEXT + b"more\n")
    else:
        linked.simulation.fail("commit", GitPolicyError("no commit today"))
    assert linked.run("pre", "rel").status == (INVALID if failure == "refused" else EXECUTION)
    assert (linked.names().count("fetch_tags"), _private(linked), _tags(linked)) == (1, [], before)


@rows("Tooling below the minimum, a generated release whose git-cliff is not cached")
@pytest.mark.parametrize("offered", [True, False])
def test_git_cliff_is_downloaded_only_once_the_minimum_holds(git_sandbox: GitSandbox, lock_facts: LockFacts, *, offered: bool) -> None:
    """After the fetch and the comparison, and never when that one fails."""
    generated = world(git_sandbox, lock_facts, curated=False, linked=True)
    _requires(generated, generated=True)
    if offered:
        _offers(generated)
        generated.prepare("rel")
        assert generated.names().index("fetch_tags") < generated.names().index("provision")
    else:
        assert generated.run("pre", "rel").status == INVALID
        assert ("fetch_tags" in generated.names(), "provision" in generated.names()) == (True, False)


@rows("Tooling already satisfying the minimum, or no `minimum-version` declared")
@pytest.mark.parametrize("declared", ["[tooling]\nminimum-version = 0.14.0\n", ""])
def test_a_sufficient_tooling_never_fetches(project: World, declared: str) -> None:
    """The release needs no remote."""
    project.release.project.commit({".release.ini": f"{declared}{_CURATED}".encode()})
    project.prepare("rel")
    assert "fetch_tags" not in project.names()


def _pending(project: World) -> None:
    """Leave a release pending."""
    directory = project.home / directory_name(_PENDING)
    directory.mkdir(parents=True)
    (directory / RECORD_NAME).write_bytes(first_record(project.root).encode())


@rows("Tooling below the minimum and a pending release, `tag.gpgSign` true, an unresolvable identity")
@pytest.mark.parametrize(("arrange", "said"), [
    (_pending, "is pending"), (_signed_tags, "signed tags"), (_nobody, "who you are"), (_signing, "signing key")])
def test_what_no_fetch_can_change_is_refused_first(project: World, arrange: Callable[[World], None], said: str) -> None:
    """The tooling is left as it is."""
    _requires(project)
    _offers(project)
    arrange(project)
    assert said in project.refused("pre", "rel")
    assert "fetch_tags" not in project.names()


@rows("Tooling below the minimum, then `uver patch` with a pending transaction", "Tooling below the minimum, then `versions set` with a retained lock")
@pytest.mark.parametrize(("command", "said"), [(("snapshot", "patch"), "is pending"), (("versions", "set", "0.15.1-SNAPSHOT"), "which is not finished")])
def test_another_writer_beside_a_pending_release_fetches_nothing(git_sandbox: GitSandbox, lock_facts: LockFacts, monkeypatch: pytest.MonkeyPatch,  # noqa: PLR0913 - one row
                                                                 command: tuple[str, ...], said: str) -> None:
    """The release awaits its gate and keeps the lock: status 2 on admission."""
    project = awaiting(git_sandbox, lock_facts)
    declared = f"[tooling]\nminimum-version = {_NEWER.removeprefix('v')}\n{_CURATED}"
    (project.root / ".release.ini").write_text(declared, encoding="utf-8")
    monkeypatch.setattr(admission, "PRODUCTION", project.preflights.world.ports)
    project.simulation.facts.calls.clear()
    assert said in project.refused(*command)
    assert "fetch_tags" not in project.names()


# eof
