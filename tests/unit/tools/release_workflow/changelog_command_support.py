"""Run `changelog` and `fixes` through `cli.main` over the repository simulation, the fake starter and recorded writes.

Step 13 of v0.14.0 changelog-management (plan decision Q08: every
acceptance row runs through `cli.main`, process-free, with the repository
simulation, the fake starter and temporary directories). Parsing, token and
option validation, preflight, dispatch and rendering are production code;
only Git is the launcher's simulated port, git-cliff the fake starter, and
the transition's writes go through a `Recorder` with a fixed clock and the
case's lock probe.

- `Commands` binds one case: its sandbox, lock facts, fake starter, prompt
  and recorder, and optionally a lock factory and a file view for the
  transition's ports, and the checkout that runs as the tooling. `registry()` is the shipped registry whose `changelog` and
  `fixes` handlers use those seams, with their shipped validators and
  options; `run(*arguments, console=...)` runs one command for repository
  `A`, stdin a console or not, and returns its status and both streams.
- `write(project)` writes a `PlanningProject` in repository `A` and declares
  its history, as the transition tests do, and returns the root.
- `tree(root)` reads every file below the root but the artifact home and
  `.git`, so a case can show that a failed or read-only command writes
  nothing; `home_files(root)` lists the artifact home's files.
- `curated_project(files)` declares curated mode in `.release.ini` over
  workspace-halo's tags, HEAD one commit after `v0.0.24`, and
  `curated_root(*versions)` writes a curated root with one section per
  version, workspace-halo's five by default.
- `opened(monkeypatch)` records the name of every file opened from then on,
  so a case can show a file was never read.
"""

from __future__ import annotations

import builtins
import io
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import TYPE_CHECKING, cast

import pytest

from tests.unit.tools.release_workflow.changelog_cliff_fake import FakeStarter
from tests.unit.tools.release_workflow.changelog_history_support import WORKSPACE_HALO
from tests.unit.tools.release_workflow.changelog_support import (
    PlanningProject,
    planning_context,
)
from tests.unit.tools.release_workflow.changelog_transition_support import never
from tests.unit.tools.release_workflow.launcher_simulation import patch_git
from tests.unit.tools.release_workflow.managed_transition_support import Recorder
from tests.unit.tools.release_workflow.version_support import CommandRun
from tools.release_workflow import cli
from tools.release_workflow.changelog.commands import ChangelogCommand
from tools.release_workflow.changelog.fixes_command import FixesCommand
from tools.release_workflow.runtime_identity import RuntimeIdentity

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow.managed_transition import LockFactory, TransitionPorts
    from tools.release_workflow.sources.model import FileView

HOME = ".reviews"
CURATED = "[changelog]\nmode = curated\n"
HALO = ("0.0.24", "0.0.23", "0.0.22", "0.0.21", "0.0.20")
_SKIPPED = frozenset({HOME, ".git"})


@dataclass
class Commands:
    """One case's seams: sandbox, lock facts, fake starter, prompt and recorded writes."""

    sandbox: GitSandbox
    lock_facts: LockFacts
    starter: FakeStarter = field(default_factory=FakeStarter)
    confirm: Callable[[str], bool] = never
    recorder: Recorder | None = None
    lock_factory: LockFactory | None = None
    view: Callable[[], FileView] | None = None
    tooling: Path | None = None

    @property
    def root(self) -> Path:
        """Return repository `A`, the project every command runs on."""
        return self.sandbox.home / "A"

    def ports(self) -> TransitionPorts:
        """Return the recorder's ports with the case's lock probe, and its lock factory and file view when given."""
        recorder = Recorder(self.root / HOME) if self.recorder is None else self.recorder
        ports = replace(recorder.ports(), probe=self.lock_facts.probe)
        if self.lock_factory is not None:
            ports = replace(ports, lock_factory=self.lock_factory)
        return ports if self.view is None else replace(ports, view=self.view)

    def registry(self) -> dict[str, cli.Handler]:
        """Return the shipped registry whose `changelog` and `fixes` handlers use this case's seams."""
        ports = self.ports()
        shipped = cli.SHIPPED_HANDLERS
        return {**shipped,
                "changelog": replace(shipped["changelog"], execute=ChangelogCommand(lambda _context: self.starter,
                                                                                     self.confirm, ports)),
                "fixes": replace(shipped["fixes"], execute=FixesCommand(ports))}

    def write(self, project: PlanningProject) -> Path:
        """Write the project in repository `A` and declare its history; return its root."""
        planning_context(self.sandbox, self.root, project)
        return self.root

    def run(self, *arguments: str, console: bool = False) -> CommandRun:
        """Run one command for repository `A` through `cli.main` with this case's registry."""
        out, err = io.StringIO(), io.StringIO()
        with pytest.MonkeyPatch.context() as patch, redirect_stdout(out), redirect_stderr(err):
            patch_git(patch, self.sandbox)
            patch.setattr(cli, "stdin_is_console", lambda: console)
            status = cli.main([*arguments, "--project-root", str(self.root)], entry_kind="explicit-native",
                              original_cwd=self.sandbox.home, runtime=RuntimeIdentity(self.tooling or self.sandbox.home, "venvs/prepared"),
                              environment=self.sandbox.environment, handlers=self.registry())
        return CommandRun(status, out.getvalue(), err.getvalue())


def tree(root: Path) -> dict[str, bytes]:
    """Read every file below the root, outside the artifact home and `.git`, by root-relative path."""
    return {path.relative_to(root).as_posix(): path.read_bytes() for path in root.rglob("*")
            if path.is_file() and not _SKIPPED.intersection(path.relative_to(root).parts)}


def home_files(root: Path) -> list[str]:
    """List the artifact home's files by name, sorted; empty when it does not exist."""
    home = root / HOME
    return sorted(path.name for path in home.iterdir()) if home.is_dir() else []


def curated_root(*versions: str) -> str:
    """Write a curated root: a title, then one section per version, workspace-halo's five by default."""
    return "# Changelog\n\n" + "".join(f"## {version}\n\n- Notes for {version}.\n\n" for version in versions or HALO)


def curated_project(project_files: Mapping[str, str], *, version: str = "0.0.25-SNAPSHOT") -> PlanningProject:
    """Declare a curated project over workspace-halo's tags, HEAD one commit after `v0.0.24`."""
    return PlanningProject(project_files, CURATED, version=version, notes="", declared=WORKSPACE_HALO)


def opened(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Record the name of every file opened through `open` from now on; the opens still happen."""
    names: list[str] = []
    reader = cast("Callable[..., object]", io.open)

    def recording(file: object, *arguments: object, **keywords: object) -> object:
        names.append(Path(str(file)).name)
        return reader(file, *arguments, **keywords)

    monkeypatch.setattr(io, "open", recording)
    monkeypatch.setattr(builtins, "open", recording)
    return names


# eof
