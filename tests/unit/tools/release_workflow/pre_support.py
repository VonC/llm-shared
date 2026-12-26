"""Run `pre` through the dispatcher on a releasable project, without a process.

Step 10 of v0.14.0 build-release-lifecycle. `Builds` binds the production command
to the simulated repository of `Preparations`, a declared owner and the kinds of
build it may prepare, those of the shipped command unless a test says otherwise.
`publish` stands before the real publication of the handoff, so a test can fail
or stop there.
"""

from __future__ import annotations

import io
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.launcher_simulation import patch_git
from tests.unit.tools.release_workflow.lifecycle_support import BUILD, OWNER
from tests.unit.tools.release_workflow.preflight_support import (
    Preflights,
    releasable_project,
)
from tests.unit.tools.release_workflow.preparation_support import Preparations
from tests.unit.tools.release_workflow.version_support import CommandRun
from tools.release_workflow import cli
from tools.release_workflow.lifecycle.handoff import Handoff
from tools.release_workflow.lifecycle.pre import PreCommand, PrePorts
from tools.release_workflow.lifecycle.words import BuildKind
from tools.release_workflow.process_ancestry import Ancestor
from tools.release_workflow.runtime_identity import RuntimeIdentity

if TYPE_CHECKING:
    from collections.abc import Callable

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow.artifacts import PreparedArtifacts
    from tools.release_workflow.invocation import InvocationContext
    from tools.release_workflow.lifecycle.preparation import PreparationPorts
    from tools.release_workflow.windows_process import ProcessIdentity

_CMD = "C:\\Windows\\System32\\cmd.exe"
BUILD_PROCESS = Ancestor(OWNER, _CMD, f'"{_CMD}" /d /v:on /s /c "!_release_owner_self! !_release_owner_args!"')
PREPARED = frozenset({BuildKind.ORDINARY, BuildKind.RELEASE})


def _pass(_handoff: Handoff) -> None:
    """Let the publication go on."""


@dataclass
class Builds:
    """One project, the build that runs `pre` on it and what stands before the publication of its handoff."""

    sandbox: GitSandbox
    release: Preparations
    ancestors: tuple[Ancestor, ...] = (BUILD_PROCESS,)
    available: frozenset[BuildKind] = PREPARED
    publish: Callable[[Handoff], None] = _pass
    published: list[Path] = field(default_factory=list[Path])

    @property
    def root(self) -> Path:
        """Return the project root."""
        return self.release.root

    @property
    def home(self) -> Path:
        """Return the artifact home."""
        return self.release.home

    def _preparation(self, context: InvocationContext, owner: ProcessIdentity) -> PreparationPorts:
        """Return the simulated writes, for the owner `pre` found."""
        return replace(self.release.ports(context.artifacts), owner=owner)

    def _publish(self, handoff: Handoff, prepared: PreparedArtifacts) -> Path:
        """Publish the handoff after what the test does first."""
        self.publish(handoff)
        self.published.append(handoff.publish(prepared))
        return self.published[-1]

    def command(self) -> PreCommand:
        """Return the production command on these boundaries."""
        preflight = Preflights(self.release.project, self.release.facts).ports
        return PreCommand(PrePorts(preflight, self._preparation, lambda: self.ancestors, lambda: BUILD, self._publish), self.available)

    def run(self, *arguments: str, entry: str = "explicit-native") -> CommandRun:
        """Run `pre` with these arguments, and return its status and both streams."""
        out, err = io.StringIO(), io.StringIO()
        handler = replace(cli.SHIPPED_HANDLERS["pre"], execute=self.command())
        with pytest.MonkeyPatch.context() as patch, redirect_stdout(out), redirect_stderr(err):
            patch_git(patch, self.sandbox)
            patch.setattr(cli, "stdin_is_console", lambda: False)
            status = cli.main(["pre", *arguments, "--project-root-env", "release_build_root"], entry_kind=entry, original_cwd=self.sandbox.home,
                              runtime=RuntimeIdentity(self.release.project.tooling, "venvs/prepared"),
                              environment={**self.sandbox.environment, "release_build_root": f"{self.root}\\"}, handlers={"pre": handler})
        return CommandRun(status, out.getvalue(), err.getvalue())

    def handoff(self, run: CommandRun) -> Handoff:
        """Read the handoff that the only line of stdout names."""
        assert run.status == 0, run.err
        path = Path(run.out.removesuffix("\r\n"))
        assert run.out == f"{path}\r\n"
        assert path.parent == self.home
        return Handoff.decode(path.read_bytes())


def builds(sandbox: GitSandbox, facts: LockFacts, *, curated: bool = True) -> Builds:
    """Declare a project whose 0.15.0 can be released, its changelog written by hand unless said otherwise."""
    return Builds(sandbox, Preparations(releasable_project(sandbox, curated=curated), facts))


# eof
