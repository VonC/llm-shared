"""A project whose next snapshot is made, on declared facts and answers, without a process.

Step 12 of v0.14.0 build-release-lifecycle. `Snapshots` runs the production
`snapshot` command on the simulated repository of `Preparations`, whose file, record
and Git writes can each fail once. `answers` makes the run a console one: the level,
the title and the note lines, given in the order of the questions.

The project starts at 0.15.0-SNAPSHOT with a validated `v0.14.0`. `at` puts another
version in `version.txt`, and `tag` adds a tag, on HEAD unless told otherwise.
`requires` declares a tooling minimum that only the tooling's remote can satisfy.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, cast

from tests.unit.tools.release_workflow.git_write_simulation import SimulatedCommit
from tests.unit.tools.release_workflow.minimum_support import VALID
from tests.unit.tools.release_workflow.preflight_support import (
    CURATED_INI,
    SNAPSHOT_TEXT,
    Preflights,
    releasable_project,
)
from tests.unit.tools.release_workflow.preparation_support import Preparations
from tools.release_workflow.invocation import InvocationRequest
from tools.release_workflow.lifecycle.snapshot import SnapshotCommand, SnapshotPorts
from tools.release_workflow.lifecycle.snapshot_inputs import Asker

if TYPE_CHECKING:
    from pathlib import Path

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tests.unit.tools.release_workflow.git_write_simulation import WriteSimulation
    from tools.release_workflow.invocation import InvocationContext
    from tools.release_workflow.lifecycle.preparation import PreparationPorts
    from tools.release_workflow.results import OperationResult
    from tools.release_workflow.windows_process import ProcessIdentity

type Answer = str | tuple[str, ...]

VERSION = "version.txt"
_TAGGER = "Release User <user@example.invalid> 1731400000 +0100"


@dataclass
class Snapshots:
    """One project, and what its `snapshot` command is given."""

    release: Preparations
    answers: list[Answer] | None = None
    payload: str | None = None
    request: InvocationRequest = field(default_factory=InvocationRequest)
    questions: list[str] = field(default_factory=list[str])

    @property
    def root(self) -> Path:
        """Return the project root."""
        return self.release.root

    @property
    def simulation(self) -> WriteSimulation:
        """Return the simulated repository."""
        return self.release.simulation

    @property
    def text(self) -> bytes:
        """Return `version.txt` as it is now."""
        return (self.root / VERSION).read_bytes()

    def at(self, first_line: str, *files: tuple[str, bytes]) -> str:
        """Commit `version.txt` with this first line and the usual notes, and other files if any."""
        return self.release.project.commit({VERSION: f"{first_line}\n\nNotes.\n".encode(), **dict(files)})

    def tag(self, name: str, message: str = VALID, *, on: str | None = None) -> None:
        """Tag a commit, that of HEAD unless given."""
        facts = self.simulation.facts
        commit = facts.refs[facts.branch] if on is None else on
        self.simulation.point(f"refs/tags/{name}", self.simulation.objects(self.root).tag(commit, name, _TAGGER, message))
        self.release.project.calls.clear()

    def elsewhere(self) -> str:
        """Store a commit HEAD does not reach."""
        return self.simulation.store_commit(SimulatedCommit(self.simulation.store_tree({}), None, "elsewhere\n"))

    def requires(self, version: str) -> None:
        """Require a tooling only its remote has."""
        facts = self.simulation.facts
        self.release.project.commit({".release.ini": f"[tooling]\nminimum-version = {version}\n".encode() + CURATED_INI})
        tag = self.simulation.objects(self.root).tag(facts.refs[facts.branch], f"v{version}", _TAGGER, VALID)
        facts.upstream, facts.remote_tags["origin"] = "origin", {f"v{version}": tag}
        self.release.project.calls.clear()

    def _answer(self, question: str) -> Answer:
        """Keep a question by its field, and give the next answer; one nobody expected fails the test."""
        self.questions.append(next(name for name in ("Level", "title", "notes") if name in question))
        assert self.answers
        return self.answers.pop(0)

    def _preparation(self, context: InvocationContext, owner: ProcessIdentity | None) -> PreparationPorts:
        """Return the simulated writes, for the owner of the snapshot."""
        return replace(self.release.ports(context.artifacts), owner=owner)

    @property
    def ports(self) -> SnapshotPorts:
        """Return the boundaries of the command, on the declared facts."""
        ask = Asker(lambda question: cast("str", self._answer(question)), lambda question: cast("tuple[str, ...]", self._answer(question)))
        return SnapshotPorts(Preflights(self.release.project, self.release.facts).ports, self._preparation, ask)

    def context(self, *level: str) -> InvocationContext:
        """Return the invocation of the command."""
        context = self.release.project.context(self.request, console=self.answers is not None)
        return replace(context, operation=level, payload=self.payload)

    def run(self, *level: str) -> OperationResult:
        """Run the command with these tokens."""
        context = self.context(*level)
        self.release.project.calls.clear()
        return SnapshotCommand(self.ports)(context)

    def names(self) -> list[str]:
        """Return the names of the Git calls of the last run."""
        return [call[0] for call in self.release.project.calls]

    def committed(self, *level: str) -> str:
        """Make a snapshot that must succeed, and return its version."""
        result = self.run(*level)
        assert (result.status, result.data) == (0, ""), result.diagnostics
        version = self.text.split()[0].decode()
        assert result.diagnostics[-1] == f"snapshot outcome: committed {version} (status 0)"
        return version

    def refused(self, *level: str, status: int = 2) -> str:
        """Return the message of a refusal, and prove that it changed nothing and wrote no record."""
        before = self.release.state()
        result = self.run(*level)
        assert (result.status, result.data, self.release.state()) == (status, "", before), result.diagnostics
        assert self.release.writes.versions == []
        return "\n".join(result.diagnostics)


def snapshots(sandbox: GitSandbox, facts: LockFacts, *, shared: bool = False) -> Snapshots:
    """Declare a project at 0.15.0-SNAPSHOT after `v0.14.0`; its tooling is a linked worktree of it when `shared`."""
    tooling = sandbox.linked_worktree() if shared else None
    return Snapshots(Preparations(releasable_project(sandbox, curated=True, tooling=tooling), facts))


__all__ = ["SNAPSHOT_TEXT", "VERSION", "Snapshots", "snapshots"]


# eof
