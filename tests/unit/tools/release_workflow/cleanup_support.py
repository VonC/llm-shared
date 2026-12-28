"""Finished transactions with all their files, and `cleanup` run on them, without a process or a Git call.

Step 13 of v0.14.0 build-release-lifecycle. `EngineFiles` declares what a
release leaves in the artifact home of a lifecycle `Home`, and deletes it
through the production `Cleaner`. `removed` keeps each removal in order, and
`after` runs once a removal is done: a test adds a file there, or stops the run.
"""

from __future__ import annotations

import io
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.launcher_simulation import patch_git
from tests.unit.tools.release_workflow.lifecycle_support import (
    ID,
    OWNER,
    lifecycle_home,
    record_at,
)
from tests.unit.tools.release_workflow.version_support import CommandRun
from tools.release_workflow import cli
from tools.release_workflow.lifecycle.cleanup import (
    Cleaner,
    CleanupCommand,
    CleanupPorts,
)
from tools.release_workflow.lifecycle.pending import scan
from tools.release_workflow.lifecycle.record import State
from tools.release_workflow.lifecycle.transaction import RECORD_NAME
from tools.release_workflow.managed_evidence import CHANGELOG_DOMAIN, remove_managed
from tools.release_workflow.runtime_identity import RuntimeIdentity
from tools.release_workflow.windows_process import ProcessState

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tests.unit.tools.release_workflow.lifecycle_support import Home
    from tools.release_workflow.lifecycle.pending import RootState
    from tools.release_workflow.managed_files import ManagedTarget
    from tools.release_workflow.windows_process import ProcessIdentity

TAG_FILE = "tag-message.txt"


def _nothing(_path: Path) -> None:
    """Let the deletion go on."""


@dataclass
class EngineFiles:
    """The engine files of one project; every build named by a record has ended unless a test says otherwise."""

    home: Home
    after: Callable[[Path], None] = _nothing
    removed: list[str] = field(default_factory=list[str])

    @property
    def path(self) -> Path:
        """Return the artifact home."""
        return self.home.path

    def release(self, identifier: str = ID, *, state: State = State.VALIDATED, owner: ProcessIdentity | None = OWNER,
                suffix: str = "1") -> Path:
        """Declare a transaction with its record, tag message, handoff and evidence of both domains, and return its directory."""
        record = replace(record_at(self.home.project.root, state, identifier=identifier), owner=owner)
        self.home.handoff(identifier)
        self.home.evidence(identifier, suffix=suffix)
        self.home.evidence(identifier, CHANGELOG_DOMAIN, suffix=suffix)
        return self.home.directory(identifier, {RECORD_NAME: record.encode(), TAG_FILE: b"Release\n"})

    def build(self, state: ProcessState) -> None:
        """Declare what the process that ran the builds is now."""
        self.home.facts.states[OWNER.pid] = state

    def _remove(self, target: ManagedTarget) -> None:
        """Remove for real, keep the name, then let the test act."""
        remove_managed(target)
        self.removed.append(target.path.relative_to(self.path).as_posix())
        self.after(target.path)

    def ports(self, confirm: Callable[[str], bool] | None = None) -> CleanupPorts:
        """Return the boundaries of a cleanup; a question nobody expected fails the test."""
        def unexpected(question: str) -> bool:
            raise AssertionError(question)

        return CleanupPorts(self.home.facts.probe, unexpected if confirm is None else confirm, self._remove, self.home.clock)

    def cleaner(self) -> Cleaner:
        """Return the production cleaner on these files."""
        return Cleaner(self.home.project.declaration, self.ports())

    def state(self) -> RootState:
        """Scan the home as the engine does."""
        return scan(self.home.project.declaration, probe=self.home.facts.probe)

    def names(self) -> set[str]:
        """Name every file and directory of the home, its ignore file apart."""
        return {path.relative_to(self.path).as_posix() for path in self.path.rglob("*")} - {".gitignore"}


def engine_files(root: Path, facts: LockFacts) -> EngineFiles:
    """Prepare a project below `root` whose builds have ended."""
    found = EngineFiles(lifecycle_home(root, facts))
    found.build(ProcessState.DEAD)
    return found


@dataclass
class Cleanups:
    """The `cleanup` command on one project; `answer` replies to its question in a console."""

    sandbox: GitSandbox
    files: EngineFiles
    answer: Callable[[], bool] | None = None
    questions: list[str] = field(default_factory=list[str])

    def _confirm(self, question: str) -> bool:
        """Keep the question and answer it."""
        self.questions.append(question)
        assert self.answer is not None
        return self.answer()

    def run(self, *arguments: str) -> CommandRun:
        """Run the command through the dispatcher."""
        handler = replace(cli.SHIPPED_HANDLERS["cleanup"], execute=CleanupCommand(self.files.ports(self._confirm)))
        out, err = io.StringIO(), io.StringIO()
        with pytest.MonkeyPatch.context() as patch, redirect_stdout(out), redirect_stderr(err):
            patch_git(patch, self.sandbox)
            patch.setattr(cli, "stdin_is_console", lambda: self.answer is not None)
            status = cli.main(["cleanup", *arguments, "--project-root", str(self.files.home.project.root)], entry_kind="explicit-native",
                              original_cwd=self.sandbox.home, runtime=RuntimeIdentity(self.sandbox.home, "venvs/prepared"),
                              environment=self.sandbox.environment, handlers={"cleanup": handler})
        return CommandRun(status, out.getvalue(), err.getvalue())


def cleanups(sandbox: GitSandbox, facts: LockFacts) -> Cleanups:
    """Declare a project of the sandbox whose builds have ended."""
    return Cleanups(sandbox, engine_files(sandbox.home / "A", facts))


# eof
