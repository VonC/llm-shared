"""A project ready for its release, and its preflight with every boundary replaced by declared facts.

Step 8 of v0.14.0 build-release-lifecycle. `releasable_project` declares a clean
project, in generated or curated mode, with a tooling checkout of its own
repository. All Git calls of both, the release history's included, share one
ordered list.

`Preflights` holds one project, the
options of its command and the answer a console gives. `refused` proves with the
message that a refusal left the project files, the index, the refs and the
artifact home as they were, whichever check made it.

Step 14 adds the other runs around a fetch: `busy` keeps the repository mutex, and
`owners` tells what the processes that left private tags are now.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta, timezone
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.acceptance_support import snapshot
from tests.unit.tools.release_workflow.changelog_cliff_fake import FakeStarter
from tests.unit.tools.release_workflow.changelog_support import (
    HEADER,
    released,
    root_text,
    unreleased,
)
from tests.unit.tools.release_workflow.git_write_simulation import WriteSimulation
from tests.unit.tools.release_workflow.minimum_support import VALID, MinimumWorld
from tests.unit.tools.release_workflow.repository_simulation import RepositoryFacts
from tests.unit.tools.release_workflow.version_support import project_identity
from tools.release_workflow.artifacts import resolve_artifacts
from tools.release_workflow.changelog.inputs import HEADER_FILE, STARTER
from tools.release_workflow.changelog.placement import ROOT
from tools.release_workflow.changelog.rules import RULES_FILE
from tools.release_workflow.configuration import load_configuration
from tools.release_workflow.invocation import InvocationContext, InvocationRequest
from tools.release_workflow.lifecycle.preflight import PreflightPorts, ReleasePreflight
from tools.release_workflow.runtime_identity import RuntimeIdentity

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping
    from pathlib import Path

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow.changelog.render import GitCliffStarter
    from tools.release_workflow.git import GitExecutionContext
    from tools.release_workflow.git_cliff.invocation import GitCliffInvocation
    from tools.release_workflow.git_queries import GitQueries
    from tools.release_workflow.lifecycle.preflight import ReleasePlan
    from tools.release_workflow.windows_process import ProcessIdentity, ProcessState

INVALID = 2
# One hour before midnight in UTC, already the next day where the release is made.
NOW = datetime(2026, 12, 16, 0, 30, tzinfo=timezone(timedelta(hours=1)))


RELEASED_TAG = "refs/tags/v0.14.0"
SNAPSHOT_TEXT = b"0.15.0-SNAPSHOT -- Groundhog Signs the Ledger\n\nThe ledger is signed.\n"
_TAGGER = "Release User <user@example.invalid> 1731400000 +0100"
CURATED_INI = b"[changelog]\nmode = curated\n"


@dataclass
class ReleasableProject:
    """A clean project whose 0.15.0 can be released, and the tooling that would do it."""

    sandbox: GitSandbox
    simulation: WriteSimulation
    tooling: Path
    tooling_simulation: WriteSimulation
    starter: FakeStarter = field(default_factory=FakeStarter)

    @property
    def root(self) -> Path:
        """Return the project root."""
        return self.sandbox.home / "A"

    @property
    def calls(self) -> list[tuple[str, ...]]:
        """Return every Git call in order."""
        return self.simulation.facts.calls

    def commit(self, files: Mapping[str, bytes]) -> str:
        """Commit these files beside the others, and leave the worktree clean."""
        current = {name: (self.root / name).read_bytes() for name in self.simulation.index(self.root)}
        commit = self.simulation.declare_commit(self.root, {**current, **files})
        self.calls.clear()
        return commit

    def context(self, request: InvocationRequest, *, console: bool = False) -> InvocationContext:
        """Return the validated invocation of a command on the project."""
        project, git = project_identity(self.root), self.simulation.git
        return InvocationContext(project, RuntimeIdentity(self.tooling, "venvs/prepared"), git, load_configuration(project),
                                 resolve_artifacts(project, git), "explicit-native", (), self.sandbox.home, not console, None, "", None, (),
                                 request=request)


def releasable_project(sandbox: GitSandbox, *, curated: bool = False, tooling: Path | None = None) -> ReleasableProject:
    """Declare a project with `v0.14.0` released and 0.15.0 prepared; its tooling is repository `B` unless given."""
    root, simulation = sandbox.home / "A", WriteSimulation(sandbox.context())
    for name in ("A.txt", "B.txt"):
        (root / name).unlink()
    simulation.facts.calls = simulation.git.facts.history.calls
    simulation.facts.ignored.add(".reviews")
    first = simulation.declare_commit(root, {"version.txt": b"0.14.0 -- Lantern\n"})
    simulation.point(RELEASED_TAG, simulation.objects(root).tag(first, "v0.14.0", _TAGGER, VALID))
    changelog = b"# Changelog\n\n## 0.15.0\n\n- Signed.\n\n## 0.14.0\n\n- Lit.\n" if curated else root_text(
        [unreleased("0.15.0-SNAPSHOT"), released("0.14.0")]).encode()
    configured = {".release.ini": CURATED_INI} if curated else {HEADER_FILE: HEADER.encode(), RULES_FILE: STARTER.read_bytes()}
    simulation.declare_commit(root, {"version.txt": SNAPSHOT_TEXT, ROOT: changelog, "notes.txt": b"mine\n", **configured})
    checkout = sandbox.home / "B" if tooling is None else tooling
    own = WriteSimulation(replace(simulation.git, facts=RepositoryFacts(indexes={checkout.resolve(): ()})))
    own.facts.calls = simulation.facts.calls
    own.facts.description = "v0.14.0-4-gabc1234"
    for name in ("A.txt", "B.txt"):
        (checkout / name).unlink(missing_ok=True)
    own.declare_commit(checkout, {"tools/release_workflow/cli.py": b"", "docs/notes.md": b"notes\n"})
    simulation.facts.calls.clear()
    return ReleasableProject(sandbox, simulation, checkout, own)


@dataclass(repr=False)
class Preflights:
    """One project and what its release command was given; `answer` replies to a question, which `questions` keeps."""

    project: ReleasableProject
    facts: LockFacts
    request: InvocationRequest = field(default_factory=InvocationRequest)
    answer: bool | None = None
    questions: list[str] = field(default_factory=list[str])
    clock: datetime = NOW
    busy: bool = False
    owners: dict[ProcessIdentity, ProcessState] = field(default_factory=dict["ProcessIdentity", "ProcessState"])

    @property
    def world(self) -> MinimumWorld:
        """Return the boundaries of the minimum check, on the same Git facts; `owners` are the processes of other fetches."""
        return MinimumWorld(self.project.simulation, self.project.root, self.project.tooling, states=self.owners, busy=self.busy)

    def _queries(self, _git: GitExecutionContext, cwd: Path) -> GitQueries:
        """Return the queries of the project or of its tooling."""
        tooling = cwd.samefile(self.project.tooling)
        return (self.project.tooling_simulation if tooling else self.project.simulation).queries(cwd)

    def _starter(self, _context: InvocationContext) -> GitCliffStarter:
        """Return the fake git-cliff, each provisioning recorded among the Git calls."""

        def start() -> GitCliffInvocation:
            self.project.calls.append(("provision",))
            return self.project.starter()

        return start

    def _confirm(self, question: str) -> bool:
        """Keep the question and answer it; one nobody expected fails the test."""
        self.questions.append(question)
        assert self.answer is not None
        return self.answer

    @property
    def ports(self) -> PreflightPorts:
        """Return the boundaries of a preflight, on the declared facts."""
        return PreflightPorts(self._queries, self.world.ports, self._starter, self._confirm, lambda: self.clock, self.facts.probe)

    def start(self) -> ReleasePreflight:
        """Return a preflight of this command, not run yet."""
        return ReleasePreflight(self.project.context(self.request, console=self.answer is not None), self.ports)

    def run(self) -> ReleasePlan:
        """Run one preflight that must pass."""
        with self.start() as preflight:
            return preflight.run()

    def state(self) -> tuple[object, ...]:
        """Read everything a preflight may not change: the files, the artifact home, the indexed entries and the refs."""
        simulation = self.project.simulation
        return snapshot(self.project.root), simulation.index(self.project.root), dict(simulation.facts.refs)

    def refused(self, attempt: Callable[[], object] | None = None, *, status: int = INVALID) -> str:
        """Return the message of a refusal, and prove that it changed nothing."""
        before = self.state()
        with pytest.raises(ValueError, match=r"(?s).") as caught:
            (self.run if attempt is None else attempt)()
        assert getattr(caught.value, "exit_code", None) == status
        assert self.state() == before
        return str(caught.value)

    def names(self) -> list[str]:
        """Return the names of the recorded calls."""
        return [call[0] for call in self.project.calls]


# eof
