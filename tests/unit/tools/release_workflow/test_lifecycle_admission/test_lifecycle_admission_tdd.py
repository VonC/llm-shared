"""The four standalone writers beside a pending or finished transaction, and below the project's tooling minimum.

Step 6 of v0.14.0 build-release-lifecycle (design decisions Q08, Q09 and Q13).
`versions set`, `changelog`, `fixes init` and `fixes convert` run through
`cli.main` on repository `A`. Below the minimum, the tooling is a linked
worktree of `A`, so the one fetch writes private tags only; `Below` lists the
fetches and can act on the project just before or after one.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.changelog_command_support import Commands, tree
from tests.unit.tools.release_workflow.changelog_transition_support import (
    STANDARD,
    release_fails,
)
from tests.unit.tools.release_workflow.git_write_simulation import MAIN
from tests.unit.tools.release_workflow.lifecycle_support import (
    ID,
    Home,
    lifecycle_home,
)
from tests.unit.tools.release_workflow.managed_transition_support import (
    CHANGELOG_EVIDENCE,
    changelog_manifest,
)
from tests.unit.tools.release_workflow.minimum_support import (
    MinimumWorld,
    shared_world,
)
from tests.unit.tools.release_workflow.version_support import (
    CommandRun,
    declare_evidence,
)
from tools.release_workflow.changelog.legacy_rules import LEGACY_FILE
from tools.release_workflow.changelog.rules import RULES_FILE
from tools.release_workflow.lifecycle import admission
from tools.release_workflow.lifecycle.record import State
from tools.release_workflow.managed_evidence import EvidenceState
from tools.release_workflow.operation_lock import OperationLockError
from tools.release_workflow.versions import VersionsCommand

if TYPE_CHECKING:
    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow import cli
    from tools.release_workflow.artifacts import ArtifactDeclaration
    from tools.release_workflow.invocation import InvocationContext
    from tools.release_workflow.managed_transition import TransitionPorts

_EXECUTION, _INVALID = 1, 2
_WRITERS = {"set": ("versions", "set", "0.0.26-SNAPSHOT"), "changelog": ("changelog",), "init": ("fixes", "init"), "convert": ("fixes", "convert")}
_LOCK = "a.release-operation.lock"


@dataclass
class Writers(Commands):
    """The commands of `Commands`, with `versions set` on the same ports."""

    def registry(self) -> dict[str, cli.Handler]:
        """Return the registry with every writer on this case's ports."""
        registry = super().registry()
        return {**registry, "versions": replace(registry["versions"], execute=VersionsCommand(self.ports()))}


@dataclass
class Case:
    """One project whose every writer has something to write."""

    writers: Writers
    home: Home
    before: dict[str, bytes] = field(default_factory=dict[str, bytes])

    def run(self, writer: str) -> CommandRun:
        """Run one writer, keeping what the project held before; `fixes` finds no rules file, and a conversion the legacy one."""
        if writer in ("init", "convert"):
            (self.writers.root / RULES_FILE).unlink()
        if writer == "convert":
            (self.writers.root / LEGACY_FILE).write_bytes(b"v1\\.2 => version 1.2\n")
        self.before = tree(self.writers.root)
        return self.writers.run(*_WRITERS[writer])

    @property
    def unchanged(self) -> bool:
        """Tell whether the project's files are those before the last run."""
        return tree(self.writers.root) == self.before


@pytest.fixture
def case(git_sandbox: GitSandbox, lock_facts: LockFacts) -> Case:
    """Prepare repository `A` with its artifact home."""
    writers = Writers(git_sandbox, lock_facts)
    home = lifecycle_home(writers.root, lock_facts)
    writers.write(STANDARD)
    return Case(writers, home)


@pytest.mark.parametrize("writer", list(_WRITERS))
def test_a_pending_record_stops_each_writer_after_a_crash(case: Case, writer: str) -> None:
    """The crash freed the lock: status 2 naming the transaction, nothing written, and the lock released again."""
    case.home.record(State.PREPARING)
    case.home.lock().acquire()
    case.home.crash()
    run = case.run(writer)
    assert (run.status, run.out, case.unchanged) == (_INVALID, "", True)
    assert f"the release {ID} of v0.15.0 is pending (preparing)" in run.err
    assert not (case.home.path / _LOCK).exists()


@pytest.mark.parametrize("writer", list(_WRITERS))
def test_a_finished_transaction_stops_no_writer(case: Case, writer: str) -> None:
    """Its record, evidence and handoff stay as they are."""
    kept = (case.home.record(State.VALIDATED), case.home.evidence(), case.home.handoff())
    run = case.run(writer)
    assert (run.status, run.err.count(ID), case.unchanged) == (0, 0, False)
    assert all(path.exists() for path in kept)


@pytest.mark.parametrize("writer", list(_WRITERS))
def test_an_orphan_stops_each_writer(case: Case, writer: str) -> None:
    """Evidence naming a transaction without a record."""
    evidence = case.home.evidence()
    run = case.run(writer)
    assert (run.status, case.unchanged) == (_INVALID, True)
    assert f"{evidence}: may belong to the transaction {ID} and counts as pending" in run.err


@pytest.mark.parametrize("writer", list(_WRITERS))
def test_a_kept_lock_stops_each_writer(case: Case, writer: str) -> None:
    """The operation lock's own check comes first, before any admission."""
    case.home.record(State.AWAITING_GATE)
    case.home.retained()
    run = case.run(writer)
    assert (run.status, case.unchanged) == (_EXECUTION, True)
    assert "retained owner requires validated transfer" in run.err


@dataclass(frozen=True)
class _Declared:
    """The one thing an admission needs of a writer."""

    artifacts: ArtifactDeclaration


def test_an_admission_needs_the_lock(case: Case) -> None:
    """Without it, something could become pending just after the answer."""
    with pytest.raises(OperationLockError):
        admission.admit_writer(_Declared(case.home.project.declaration), case.home.lock())


def test_a_release_learns_the_finished_transactions_without_an_admission(case: Case) -> None:
    """It checked the pending ones itself, its own record among them."""
    case.home.record(State.VALIDATED)
    assert admission.finished_owners(_Declared(case.home.project.declaration)) == {ID}


@dataclass
class Below:
    """Repository `A` requires tooling 1.2.0, while its linked tooling reaches no validated release before a fetch."""

    case: Case
    world: MinimumWorld

    def offer(self, version: str) -> None:
        """Put a validated release of the tooling's HEAD on its remote, one commit after the project's history."""
        head = self.world.simulation.git.facts.history.head
        assert head is not None
        self.world.simulation.facts.refs[MAIN] = head
        self.world.tag(version, self.world.commit("release"), remote=True)

    @property
    def fetches(self) -> int:
        """Count the fetches so far."""
        return self.world.names.count("fetch_tags")


@pytest.fixture
def below(case: Case, git_sandbox: GitSandbox, monkeypatch: pytest.MonkeyPatch) -> Below:
    """Declare the minimum and the simulated boundaries of its check."""
    world = shared_world(git_sandbox)
    case.writers.tooling = world.tooling
    ini = case.writers.root / ".release.ini"
    declared = ini.read_text(encoding="utf-8") if ini.exists() else ""
    ini.write_text(f"{declared}\n[tooling]\nminimum-version = 1.2.0\n", encoding="utf-8")
    monkeypatch.setattr(admission, "PRODUCTION", world.ports)
    return Below(case, world)


@pytest.mark.parametrize("writer", list(_WRITERS))
def test_a_writer_below_the_minimum_fetches_once_then_writes(below: Below, writer: str) -> None:
    """The private tags make the declarations usable, and are deleted before the writer starts."""
    below.offer("v1.2.0")
    run = below.case.run(writer)
    assert (run.status, below.fetches, below.case.unchanged) == (0, 1, False)
    assert below.world.refs_under("refs/release-workflow") == {}
    assert not (below.case.home.path / _LOCK).exists()


@pytest.mark.parametrize("writer", list(_WRITERS))
def test_a_writer_that_stays_below_the_minimum_stops(below: Below, writer: str) -> None:
    """Status 2 after the one fetch, naming both versions and its result; the lock is released."""
    below.offer("v1.1.0")
    run = below.case.run(writer)
    assert (run.status, run.out, below.fetches, below.case.unchanged) == (_INVALID, "", 1, True)
    assert "minimum-version = 1.2.0" in run.err
    assert "is version 1.1.0; its tags were fetched from 'origin'" in run.err
    assert not (below.case.home.path / _LOCK).exists()


@pytest.mark.parametrize("writer", list(_WRITERS))
def test_nothing_is_fetched_beside_a_pending_transaction(below: Below, writer: str) -> None:
    """The admission is the refusal that runs before the attempt."""
    below.offer("v1.2.0")
    below.case.home.record(State.PREPARING)
    run = below.case.run(writer)
    assert (run.status, below.fetches, below.case.unchanged) == (_INVALID, 0, True)
    assert f"the release {ID} of v0.15.0 is pending" in run.err


@pytest.mark.parametrize("writer", list(_WRITERS))
def test_nothing_is_fetched_under_a_kept_lock(below: Below, writer: str) -> None:
    """Status 2, since waiting changes nothing: the release must be finished first."""
    below.offer("v1.2.0")
    below.case.home.retained()
    run = below.case.run(writer)
    assert (run.status, below.fetches, below.case.unchanged) == (_INVALID, 0, True)
    assert f"kept for the release or snapshot {ID}" in run.err


def test_nothing_is_fetched_while_another_operation_runs(below: Below) -> None:
    """Status 1: the same command can work later."""
    below.offer("v1.2.0")
    below.case.home.lock().acquire()
    below.case.home.facts.pid += 1
    run = below.case.run("set")
    assert (run.status, below.fetches, below.case.unchanged) == (_EXECUTION, 0, True)
    assert "another operation holds this project" in run.err


def test_unfinished_standalone_evidence_prevents_the_fetch(below: Below) -> None:
    """The writers' own rule for evidence left by a stopped command applies before the attempt."""
    below.offer("v1.2.0")
    declare_evidence(below.case.home.path, CHANGELOG_EVIDENCE, changelog_manifest(state=EvidenceState.RESTORATION_INCOMPLETE))
    run = below.case.run("set")
    assert (run.status != 0, below.fetches, below.case.unchanged) == (True, 0, True)
    assert CHANGELOG_EVIDENCE in run.err


def test_another_run_keeps_the_repository(below: Below) -> None:
    """Status 1, the lock released."""
    below.offer("v1.2.0")
    below.world.busy = True
    run = below.case.run("set")
    assert (run.status, below.fetches, below.case.unchanged) == (_EXECUTION, 0, True)
    assert "tags cannot be fetched now" in run.err
    assert not (below.case.home.path / _LOCK).exists()


def test_what_becomes_pending_after_the_fetch_stops_the_writer(below: Below, monkeypatch: pytest.MonkeyPatch) -> None:
    """The writer takes the lock again for its own run, and admits itself again."""
    below.offer("v1.2.0")
    prepare = admission.prepare_minimum

    def then_pending(context: InvocationContext, ports: TransitionPorts | None = None) -> admission.PreparedWriter:
        prepared = prepare(context, ports)
        below.case.home.record(State.PREPARING)
        return prepared

    monkeypatch.setattr(admission, "prepare_minimum", then_pending)
    run = below.case.run("set")
    assert (run.status, below.fetches, below.case.unchanged) == (_INVALID, 1, True)
    assert f"the release {ID} of v0.15.0 is pending" in run.err


@pytest.mark.parametrize(("version", "status"), [("v1.2.0", 0), ("v1.1.0", _INVALID)])
def test_the_notices_of_the_fetch_are_printed_once(below: Below, version: str, status: int) -> None:
    """Another run's private tags are named, whether the writer then runs or stops."""
    below.offer(version)
    tag = below.world.simulation.facts.remote_tags["origin"][version]
    below.world.simulation.point("refs/release-workflow/tooling-tags/11-22/v1.0.0", tag)
    run = below.case.run("set")
    assert (run.status, run.err.count("tooling-tags/11-22 holds private tags of another release run")) == (status, 1)


def test_the_notices_survive_a_writer_that_fails(below: Below, monkeypatch: pytest.MonkeyPatch) -> None:
    """They stay with the error of the writer's own run."""
    below.offer("v1.2.0")
    tag = below.world.simulation.facts.remote_tags["origin"]["v1.2.0"]
    below.world.simulation.point("refs/release-workflow/tooling-tags/11-22/v1.0.0", tag)

    def refused(*_arguments: object, **_named: object) -> frozenset[str]:
        message = "something is pending"
        raise admission.TransitionError(message, exit_code=_INVALID)

    prepare = admission.prepare_minimum

    def then_refused(context: InvocationContext, ports: TransitionPorts | None = None) -> admission.PreparedWriter:
        prepared = prepare(context, ports)
        monkeypatch.setattr(admission, "admit_writer", refused)
        return prepared

    monkeypatch.setattr(admission, "prepare_minimum", then_refused)
    run = below.case.run("init")
    assert (run.status, run.err.count("holds private tags"), "something is pending" in run.err) == (_INVALID, 1, True)


def test_a_failed_release_of_the_first_lock_stops_the_writer(below: Below) -> None:
    """Its record would refuse the writer's own run anyway."""
    below.offer("v1.2.0")
    below.case.writers.lock_factory = release_fails
    run = below.case.run("set")
    assert (run.status, below.case.unchanged) == (_EXECUTION, True)
    assert "nothing is written; releasing the operation lock failed" in run.err


# eof
