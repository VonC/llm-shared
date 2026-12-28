"""Run `recover` through the dispatcher on a released project, without a process.

Step 7 of v0.14.0 build-release-lifecycle. `Recovery` binds the shipped handler
to the simulated repository, the declared processes and an answer to the one
question the command can ask.
"""

from __future__ import annotations

import io
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.launcher_simulation import patch_git
from tests.unit.tools.release_workflow.lifecycle_support import (
    OWNER,
    released_project,
)
from tools.release_workflow import cli
from tools.release_workflow.lifecycle.recover import RecoverCommand, RecoverPorts
from tools.release_workflow.runtime_identity import RuntimeIdentity
from tools.release_workflow.windows_process import ProcessState

if TYPE_CHECKING:
    from collections.abc import Callable

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tests.unit.tools.release_workflow.lifecycle_support import ReleasedProject
    from tools.release_workflow.artifacts import ArtifactDeclaration
    from tools.release_workflow.git import GitExecutionContext
    from tools.release_workflow.lifecycle.restoration import ProjectAccess


@dataclass
class Recovery:
    """One project and the command that settles it; `answer` replies to a question, which `questions` keeps."""

    sandbox: GitSandbox
    facts: LockFacts
    project: ReleasedProject
    answer: Callable[[], bool] | None = None
    questions: list[str] = field(default_factory=list[str])

    def build(self, state: ProcessState) -> None:
        """Declare what the process that ran the build is now."""
        self.facts.states[OWNER.pid] = state

    def _access(self, _declaration: ArtifactDeclaration, _git: GitExecutionContext) -> ProjectAccess:
        """Return the simulated adapters of the project."""
        return self.project.access()

    def _confirm(self, question: str) -> bool:
        """Keep the question and answer it; one nobody expected fails the test."""
        self.questions.append(question)
        assert self.answer is not None
        return self.answer()

    def run(self, *arguments: str) -> tuple[int, str]:
        """Run the command and return its status and its messages; it never prints data."""
        ports = RecoverPorts(self._access, self.project.ports(), self._confirm)
        handler = replace(cli.SHIPPED_HANDLERS["recover"], execute=RecoverCommand(ports))
        out, err = io.StringIO(), io.StringIO()
        with pytest.MonkeyPatch.context() as patch, redirect_stdout(out), redirect_stderr(err):
            patch_git(patch, self.sandbox)
            patch.setattr(cli, "stdin_is_console", lambda: self.answer is not None)
            status = cli.main(["recover", *arguments, "--project-root", str(self.project.root)], entry_kind="explicit-native",
                              original_cwd=self.sandbox.home, runtime=RuntimeIdentity(self.sandbox.home, "venvs/prepared"),
                              environment=self.sandbox.environment, handlers={"recover": handler})
        assert out.getvalue() == ""
        return status, err.getvalue()


def recovery(sandbox: GitSandbox, facts: LockFacts) -> Recovery:
    """Declare a project at its original state, and a build that has ended."""
    found = Recovery(sandbox, facts, released_project(sandbox, facts))
    found.build(ProcessState.DEAD)
    return found


# eof
