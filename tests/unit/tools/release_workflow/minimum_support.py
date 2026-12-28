"""A project, its tooling and the tooling's remote tags, for the minimum checks, without a process.

Step 4 of v0.14.0 build-release-lifecycle. The tooling has its own Git
directory (`separate_world`) or is a linked worktree of the project
(`shared_world`). Calls of the refs adapter, the mutex and the caller's
refusals share one ordered list, so a test sees what ran before what.
"""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from tests.unit.tools.release_workflow.git_write_simulation import (
    MAIN,
    SimulatedCommit,
    WriteSimulation,
)
from tools.release_workflow import configuration
from tools.release_workflow.lifecycle.tooling_minimum import MinimumCheck, MinimumPorts
from tools.release_workflow.paths import validate_project
from tools.release_workflow.sources.model import VersionToken
from tools.release_workflow.windows_process import (
    MutexBusyError,
    ProcessIdentity,
    ProcessState,
)

if TYPE_CHECKING:
    from collections.abc import Callable, Generator
    from pathlib import Path

    import pytest

    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow.git_refs import GitRefs

NAMESPACE = "refs/release-workflow/tooling-tags"
OWNER = ProcessIdentity(7, 99)
OWN = f"{NAMESPACE}/7-99"
VALID = "Release\n\nRelease tooling: llm-shared v1.0.0-0-gabc1234\n[valid]\n"
UNVALIDATED = "Release\n\nRelease tooling: llm-shared v1.0.0-0-gabc1234\n"
AMBIGUOUS = "Release\n\nRelease tooling: one\nmore text\n"
_TAGGER = "Release User <user@example.invalid> 1731400000 +0100"


@dataclass
class MinimumWorld:
    """The declared facts of one project and its tooling."""

    simulation: WriteSimulation
    project: Path
    tooling: Path
    owner: ProcessIdentity = OWNER
    states: dict[ProcessIdentity, ProcessState] = field(default_factory=dict[ProcessIdentity, ProcessState])
    busy: bool = False

    @property
    def calls(self) -> list[tuple[str, ...]]:
        """Return the ordered calls of the refs adapter, the mutex and the refusals."""
        return self.simulation.facts.calls

    @property
    def names(self) -> list[str]:
        """Return the names of those calls."""
        return [call[0] for call in self.calls]

    def commit(self, message: str) -> str:
        """Add one commit to the tooling's `main`, where its HEAD is."""
        facts = self.simulation.facts
        commit = self.simulation.store_commit(SimulatedCommit(self.simulation.store_tree({}), facts.refs.get(MAIN), message))
        self.simulation.point(MAIN, commit)
        return commit

    def tag(self, name: str, commit: str, message: str = VALID, *, local: bool = False, remote: bool = False) -> str:
        """Store an annotated tag, named locally, on the remote, or both."""
        tag = self.simulation.objects(self.tooling).tag(commit, name, _TAGGER, message)
        if local:
            self.simulation.point(f"refs/tags/{name}", tag)
        if remote:
            self.simulation.facts.remote_tags["origin"][name] = tag
        self.calls.clear()
        return tag

    def refs_under(self, prefix: str) -> dict[str, str]:
        """Return the refs below a prefix, without recording a call."""
        return {name: held for name, held in self.simulation.facts.refs.items() if name.startswith(f"{prefix}/")}

    def refusals(self) -> None:
        """Record that the caller's cheap refusals ran."""
        self.calls.append(("refusals",))

    @contextmanager
    def _mutex(self, common_directory: Path) -> Generator[None]:
        """Record the mutex of one common Git directory, or fail as when another run keeps it."""
        if self.busy:
            message = "another run holds the repository"
            raise MutexBusyError(message)
        self.calls.append(("mutex", str(common_directory)))
        try:
            yield
        finally:
            self.calls.append(("released",))

    def _refs(self, _git: object, cwd: Path) -> GitRefs:
        """Return the simulated refs of the tooling."""
        return self.simulation.refs(cwd)

    def _probe(self, owner: ProcessIdentity) -> ProcessState:
        """Answer the declared state of a process, unknown by default."""
        return self.states.get(owner, ProcessState.UNKNOWN)

    @property
    def ports(self) -> MinimumPorts:
        """Return the boundaries of a check, on these declared facts."""
        return MinimumPorts(refs=self._refs, mutex=self._mutex, owner=lambda: self.owner, probe=self._probe)

    def check(self, required: str | None = "1.2.0") -> MinimumCheck:
        """Start one invocation that requires this version."""
        minimum = None if required is None else VersionToken.parse(required)
        return MinimumCheck(validate_project(self.project, self.simulation.git), minimum, self.tooling, self.simulation.git, ports=self.ports)


def replaced_after_reading(monkeypatch: pytest.MonkeyPatch, path: Path, text: str) -> list[Path]:
    """Write another `.release.ini` as soon as the engine has read it, and list the readings."""
    parse: Callable[[Path], dict[str, dict[str, str]]] = vars(configuration)["_parse"]
    readings: list[Path] = []

    def parse_then_replace(source: Path) -> dict[str, dict[str, str]]:
        found = parse(source)
        readings.append(source)
        path.write_text(text, encoding="utf-8")
        return found

    monkeypatch.setattr(configuration, "_parse", parse_then_replace)
    return readings


def _world(sandbox: GitSandbox, project: Path, tooling: Path) -> MinimumWorld:
    """Declare a tooling whose remote is known and holds no tag yet."""
    simulation = WriteSimulation(sandbox.context())
    simulation.facts.upstream = "origin"
    simulation.facts.remote_tags["origin"] = {}
    return MinimumWorld(simulation, project, tooling)


def separate_world(sandbox: GitSandbox) -> MinimumWorld:
    """Return a consumer project B whose tooling A has its own Git directory."""
    return _world(sandbox, sandbox.home / "B", sandbox.home / "A")


def shared_world(sandbox: GitSandbox) -> MinimumWorld:
    """Return project A whose tooling is a linked worktree of it."""
    return _world(sandbox, sandbox.home / "A", sandbox.linked_worktree())


# eof
