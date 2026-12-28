"""Run `post` through the dispatcher on a release that awaits its gate, without a process.

Step 11 of v0.14.0 build-release-lifecycle. `Posts` holds a `ReleasedProject`
whose record names its build, the digest of its token, the differences its gate
starts from and a real fingerprint of its tooling: a repository beside it, or the
project itself. `environment` is what the build gives to `post`; a test takes a
value away, changes it, or leaves everything out as a fresh shell does.

Step 13 adds the console: `answer` replies to the offer to delete the files of
the release, which `questions` keeps.
"""

from __future__ import annotations

import hashlib
import io
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.git_write_simulation import WriteSimulation
from tests.unit.tools.release_workflow.launcher_simulation import patch_git
from tests.unit.tools.release_workflow.lifecycle_support import (
    ID,
    TAG,
    TOKEN,
    released_project,
)
from tests.unit.tools.release_workflow.pre_support import BUILD_PROCESS
from tests.unit.tools.release_workflow.repository_simulation import RepositoryFacts
from tests.unit.tools.release_workflow.version_support import CommandRun
from tools.release_workflow import cli
from tools.release_workflow.invocation import InvocationRequest
from tools.release_workflow.lifecycle.cleanup import CleanupPorts
from tools.release_workflow.lifecycle.dirty import captured
from tools.release_workflow.lifecycle.post import PostCommand, PostPorts
from tools.release_workflow.lifecycle.tooling import ToolingFingerprint
from tools.release_workflow.lifecycle.validation import ReleaseView, observe
from tools.release_workflow.runtime_identity import RuntimeIdentity

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping, Sequence
    from pathlib import Path

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tests.unit.tools.release_workflow.lifecycle_support import ReleasedProject
    from tests.unit.tools.release_workflow.pre_support import Builds
    from tools.release_workflow.git import GitExecutionContext
    from tools.release_workflow.git_queries import GitQueries
    from tools.release_workflow.lifecycle.record import TransactionRecord
    from tools.release_workflow.process_ancestry import Ancestor

ENGINE, TEMPLATE, NOTES = "tools/release_workflow/cli.py", "templates/changelog-fixes.template.toml", "docs/notes.md"
TOOLING_FILES = {ENGINE: b"MAIN = 1\n", TEMPLATE: b"# rules\n", NOTES: b"notes\n"}
MESSAGE = "2026-12-16 -- Title\n\nNotes\n\nRelease tooling: llm-shared v0.14.0-4-gabc1234\n"
TOKEN_DIGEST = hashlib.sha256(TOKEN.encode()).hexdigest()


def _unchanged(ports: PostPorts) -> PostPorts:
    """Keep the boundaries as they are."""
    return ports


def run_post(sandbox: GitSandbox, command: PostCommand, place: tuple[Path, Path], arguments: Sequence[str],  # noqa: PLR0913 - one call of the entry
             environment: Mapping[str, str], *, console: bool = False) -> CommandRun:
    """Run the shipped `post` entry on these boundaries; `place` holds the project and the tooling."""
    root, tooling = place
    out, err = io.StringIO(), io.StringIO()
    handler = replace(cli.SHIPPED_HANDLERS["post"], execute=command)
    with pytest.MonkeyPatch.context() as patch, redirect_stdout(out), redirect_stderr(err):
        patch_git(patch, sandbox)
        patch.setattr(cli, "stdin_is_console", lambda: console)
        status = cli.main(["post", "--project-root", str(root), *arguments], entry_kind="explicit-native", original_cwd=sandbox.home,
                          runtime=RuntimeIdentity(tooling, "venvs/prepared"), environment={**sandbox.environment, **environment},
                          handlers={"post": handler})
    assert out.getvalue() == ""
    return CommandRun(status, "", err.getvalue())


@dataclass
class Posts:
    """One release that awaits its gate, its tooling and the build that calls `post`."""

    sandbox: GitSandbox
    facts: LockFacts
    project: ReleasedProject
    tooling: Path
    tooling_simulation: WriteSimulation
    ancestors: tuple[Ancestor, ...] = (BUILD_PROCESS,)
    environment: dict[str, str] = field(default_factory=dict[str, str])
    adjust: Callable[[PostPorts], PostPorts] = _unchanged
    answer: Callable[[], bool] | None = None
    questions: list[str] = field(default_factory=list[str])

    def _confirm(self, question: str) -> bool:
        """Keep the question and answer it; one nobody expected fails the test."""
        self.questions.append(question)
        assert self.answer is not None
        return self.answer()

    def queries(self, _git: GitExecutionContext, cwd: Path) -> GitQueries:
        """Return the queries of the tooling."""
        return self.tooling_simulation.queries(cwd)

    def command(self) -> PostCommand:
        """Return the production command on these boundaries, as the test adjusts them."""
        project = self.project
        return PostCommand(self.adjust(PostPorts(lambda _declaration, _git: project.access(), lambda _git, cwd: project.simulation.objects(cwd),
                                                 self.queries, lambda: self.ancestors, project.ports(),
                                                 CleanupPorts(self.facts.probe, self._confirm))))

    def run(self, *arguments: str) -> CommandRun:
        """Run `post` with the environment of the build."""
        return run_post(self.sandbox, self.command(), (self.project.root, self.tooling), arguments, self.environment, console=self.answer is not None)

    def retry(self, status: int, identifier: str = ID) -> CommandRun:
        """Run the retry form from a fresh shell, where no variable of the handoff and no build owner exists."""
        self.environment, self.ancestors = {}, ()
        return self.run("--transaction", identifier, str(status))

    def save(self, record: TransactionRecord) -> None:
        """Put this version of the record on disk, with the lock kept for it."""
        self.project.record = record
        self.project.save()

    def view(self) -> ReleaseView:
        """Read the release as `post` does."""
        return observe(self.project.record, self.project.access(), self.tooling_simulation.queries(self.tooling))

    def edit_tooling(self, path: str, content: bytes) -> None:
        """Change or add one file of the tooling."""
        (self.tooling / path).parent.mkdir(parents=True, exist_ok=True)
        (self.tooling / path).write_bytes(content)

    def message(self) -> str:
        """Return the message of the tag as it is now."""
        simulation = self.project.simulation
        return simulation.objects(self.project.root).read_tag(simulation.facts.refs[TAG]).message


def posts(sandbox: GitSandbox, facts: LockFacts, *, own: bool = False, saved: bool = True) -> Posts:
    """Release a project up to its gate, with its own tooling when `own`, and keep its record unless told otherwise."""
    project = released_project(sandbox, facts, TOOLING_FILES if own else {}, MESSAGE)
    tooling, simulation = project.root, project.simulation
    if not own:
        tooling = sandbox.home / "B"
        simulation = WriteSimulation(replace(simulation.git, facts=RepositoryFacts(indexes={tooling.resolve(): ()})))
        simulation.declare_commit(tooling, TOOLING_FILES)
    fingerprint = ToolingFingerprint.capture(simulation.queries(tooling.resolve()))
    project.release()
    tracked = (difference for difference in project.access().queries.status() if not difference.untracked)
    project.record = replace(project.record, fingerprint=fingerprint, gate_entry=captured(project.root, tracked), token_digest=TOKEN_DIGEST)
    found = Posts(sandbox, facts, project, tooling, simulation, environment={
        "release_build_root": f"{project.root}\\", "release_transaction": ID, "release_gate_token": TOKEN})
    if saved:
        project.save()
    project.simulation.facts.calls.clear()
    simulation.facts.calls.clear()
    return found


def post_after(build: Builds, *arguments: str, environment: Mapping[str, str] | None = None) -> CommandRun:
    """Run `post` on what `pre` just released, from a fresh shell unless given the environment of the build."""
    release, tooling = build.release, build.release.project.tooling
    context = release.project.context(InvocationRequest())
    ports = release.ports(context.artifacts)
    command = PostCommand(PostPorts(lambda _declaration, _git: ports.access, lambda _git, _cwd: ports.committer.objects,
                                    lambda _git, cwd: release.project.tooling_simulation.queries(cwd), lambda: build.ancestors, ports.transaction))
    return run_post(build.sandbox, command, (build.root, tooling), arguments, environment or {})


# eof
