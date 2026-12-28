"""Every lifecycle command on one project, each through the dispatcher, without a process.

Step 14 of v0.14.0 build-release-lifecycle. A `World` holds one releasable
project and what stands around it: the build that owns a release, its tooling,
the processes that hold a lock and the answers of a console. Each command runs
as it ships, through `cli.main`, on the same simulated repository, so a test
releases, gives the result of the gate, recovers, reports and cleans up as a
person or a build does.

`refused` and `kept` prove what a run left alone. `stage` classifies the
annotation of the release as every reader of tags does, which is how each test
that writes one checks it.
"""

from __future__ import annotations

import io
import json
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, cast

import pytest

from tests.unit.tools.release_workflow.git_write_simulation import MAIN
from tests.unit.tools.release_workflow.launcher_simulation import patch_git
from tests.unit.tools.release_workflow.lifecycle_support import (
    ID,
    ORIGINAL,
    OWNER,
    TOKEN,
    Clock,
    Stopped,
    released_project,
)
from tests.unit.tools.release_workflow.post_support import MESSAGE, posts
from tests.unit.tools.release_workflow.pre_support import BUILD_PROCESS, Builds
from tests.unit.tools.release_workflow.preflight_support import (
    SNAPSHOT_TEXT,
    Preflights,
    ReleasableProject,
    releasable_project,
)
from tests.unit.tools.release_workflow.preparation_support import (
    RELEASE_TAG,
    Preparations,
)
from tests.unit.tools.release_workflow.version_support import (
    CommandRun,
    project_identity,
)
from tools.release_workflow import cli
from tools.release_workflow.artifacts import resolve_artifacts
from tools.release_workflow.changelog.commands import ChangelogCommand
from tools.release_workflow.lifecycle.build_route import BuildRoute
from tools.release_workflow.lifecycle.cleanup import CleanupCommand, CleanupPorts
from tools.release_workflow.lifecycle.handoff import Handoff, handoff_name
from tools.release_workflow.lifecycle.post import PostCommand, PostPorts
from tools.release_workflow.lifecycle.pre import PreCommand
from tools.release_workflow.lifecycle.preparation import TAG_MESSAGE
from tools.release_workflow.lifecycle.recover import RecoverCommand, RecoverPorts
from tools.release_workflow.lifecycle.snapshot import SnapshotCommand, SnapshotPorts
from tools.release_workflow.lifecycle.snapshot_inputs import Asker
from tools.release_workflow.lifecycle.status import StatusCommand, StatusPorts
from tools.release_workflow.lifecycle.transaction import directory_name
from tools.release_workflow.managed_evidence import remove_managed
from tools.release_workflow.runtime_identity import RuntimeIdentity
from tools.release_workflow.tags import eligibility
from tools.release_workflow.versions import VersionsCommand
from tools.release_workflow.windows_process import ProcessState

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping
    from pathlib import Path

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tests.unit.tools.release_workflow.git_write_simulation import WriteSimulation
    from tests.unit.tools.release_workflow.lifecycle_support import ReleasedProject
    from tools.release_workflow.invocation import InvocationContext
    from tools.release_workflow.lifecycle.preparation import PreparationPorts
    from tools.release_workflow.lifecycle.record import TransactionRecord
    from tools.release_workflow.managed_files import ManagedTarget
    from tools.release_workflow.results import OperationResult
    from tools.release_workflow.tags import Eligibility
    from tools.release_workflow.windows_process import ProcessIdentity

    type Command = Callable[[InvocationContext], OperationResult]

VERSION, CHANGELOG, NOTES = "version.txt", "CHANGELOG.md", "notes.txt"
EXECUTION, INVALID, INCOMPLETE = 1, 2, 3
MODIFIED, UNRELATED = "--allow-modified-tooling", "--allow-unrelated-dirty"
SHARED_MODULES = ("tools/review_exchange_models.py", "tools/review_artifact_configuration.py")


def _nothing(_path: Path) -> None:
    """Let a deletion go on."""


@dataclass(repr=False)
class World:
    """One project, its tooling and its build; `agree` and `typed` are the answers of a console."""

    build: Builds
    preflights: Preflights
    agree: Callable[[], bool] | None = None
    typed: list[str | tuple[str, ...]] | None = None
    questions: list[str] = field(default_factory=list[str])
    removing: Callable[[Path], None] = _nothing
    removed: Callable[[Path], None] = _nothing
    handoff: Handoff | None = None
    source: ReleasedProject | None = None

    @property
    def root(self) -> Path:
        """Return the project root."""
        return self.build.root

    @property
    def home(self) -> Path:
        """Return the artifact home."""
        return self.build.home

    @property
    def release(self) -> Preparations:
        """Return the writes of the project, each of which can fail."""
        return self.build.release

    @property
    def simulation(self) -> WriteSimulation:
        """Return the simulated repository."""
        return self.build.release.simulation

    @property
    def tooling(self) -> Path:
        """Return the tooling checkout."""
        return self.build.release.project.tooling

    @property
    def declared(self) -> ReleasedProject:
        """Return the release this world was declared with, whose values a test puts in place by hand."""
        assert self.source is not None
        return self.source

    # What the commands are given.

    def _confirm(self, question: str) -> bool:
        """Keep the question and answer it; one nobody expected fails the test."""
        self.questions.append(question)
        assert self.agree is not None
        return self.agree()

    def _type(self, question: str) -> str | tuple[str, ...]:
        """Keep the question and give the next typed answer."""
        self.questions.append(question)
        assert self.typed
        return self.typed.pop(0)

    def _preparation(self, context: InvocationContext, owner: ProcessIdentity | None) -> PreparationPorts:
        """Return the simulated writes, for the owner the command found."""
        return replace(self.release.ports(context.artifacts), owner=owner)

    def _remove(self, target: ManagedTarget) -> None:
        """Remove for real, and let the test act before and after."""
        self.removing(target.path)
        remove_managed(target)
        self.removed(target.path)

    def commands(self) -> dict[str, Command]:
        """Return the production commands on these boundaries."""
        release, preflight = self.release, self.preflights.ports
        project, facts = release.project, release.facts
        ports = release.ports(resolve_artifacts(project_identity(project.root), project.simulation.git))
        cleanup = CleanupPorts(facts.probe, self._confirm, self._remove, Clock())
        ask = Asker(lambda question: cast("str", self._type(question)), lambda question: cast("tuple[str, ...]", self._type(question)))
        return {
            "pre": PreCommand(replace(self.build.command().ports, preflight=preflight)),
            "snapshot": SnapshotCommand(SnapshotPorts(preflight, self._preparation, ask)),
            "post": PostCommand(PostPorts(lambda _declaration, _git: ports.access, lambda _git, _cwd: ports.committer.objects,
                                          lambda _git, cwd: project.tooling_simulation.queries(cwd), lambda: self.build.ancestors, ports.transaction, cleanup)),
            "recover": RecoverCommand(RecoverPorts(lambda _declaration, _git: ports.access, ports.transaction, self._confirm)),
            "status": StatusCommand(StatusPorts(lambda _git, cwd: self.simulation.refs(cwd), facts.identity, facts.probe)),
            "cleanup": CleanupCommand(cleanup),
            "changelog": ChangelogCommand(lambda _context: project.starter, self._confirm, replace(release.recorder.ports(), probe=facts.probe)),
            "versions": VersionsCommand(replace(release.recorder.ports(), probe=facts.probe)),
            "build": BuildRoute(),
        }

    # One command, and a whole build.

    def run(self, command: str, *arguments: str, environment: Mapping[str, str] | None = None, entry: str = "explicit-native") -> CommandRun:
        """Run one command as its caller does, and return its status and both streams."""
        out, err = io.StringIO(), io.StringIO()
        execute = self.commands().get(command)
        shipped = cli.SHIPPED_HANDLERS[command]
        handler = shipped if execute is None else replace(shipped, execute=execute)
        root = () if entry == "alias-batch" else ("--project-root-env", "release_build_root")
        given = {**self.build.sandbox.environment, "release_build_root": f"{self.root}\\", **(environment or {})}
        with pytest.MonkeyPatch.context() as patch, redirect_stdout(out), redirect_stderr(err):
            patch_git(patch, self.build.sandbox)
            patch.setattr(cli, "stdin_is_console", lambda: any(answer is not None for answer in (self.agree, self.typed, self.preflights.answer)))
            status = cli.main([command, *arguments, *root], entry_kind=entry, original_cwd=self.root if entry == "alias-batch" else self.build.sandbox.home,
                              runtime=RuntimeIdentity(self.tooling, "venvs/prepared"), environment=given, handlers={command: handler})
        return CommandRun(status, out.getvalue(), err.getvalue())

    def payload(self, content: bytes) -> tuple[str, str]:
        """Write a payload outside the project, and return the option that gives it."""
        path = self.build.sandbox.home / "payload.txt"
        path.write_bytes(content)
        return "--input-file", str(path)

    def prepare(self, *words: str) -> None:
        """Prepare a build that must go on to its gate; the annotation of a release is unvalidated until then."""
        self.handoff = self.build.handoff(self.run("pre", *words))
        assert self.stage() == ("unvalidated" if words[:1] == ("rel",) else None)

    @property
    def variables(self) -> dict[str, str]:
        """Return the variables the build has once it called its handoff."""
        handoff = self.handoff
        assert handoff is not None
        return {"release_transaction": handoff.identifier if handoff.gate_token else "", "release_gate_token": handoff.gate_token,
                "release_non_interactive": "1" if handoff.non_interactive else ""}

    def gate(self, raw: int) -> CommandRun:
        """Give the result of the gate as the build does."""
        return self.run("post", str(raw), environment=self.variables)

    def retry(self, raw: int) -> CommandRun:
        """Continue the release by its id, from a shell without the variables of its build."""
        return self.run("post", "--transaction", self.record().transaction, str(raw))

    def end(self) -> None:
        """End the build, whose process and variables are gone."""
        self.release.facts.states[OWNER.pid] = ProcessState.DEAD
        self.build.ancestors = ()

    def another_build(self) -> None:
        """Start the next build of the project, in a command processor of its own."""
        self.build.ancestors = (replace(BUILD_PROCESS, identity=replace(OWNER, pid=OWNER.pid + 1)),)

    def stops(self, command: str, *arguments: str, environment: Mapping[str, str] | None = None) -> None:
        """Run a command whose process ends in the middle, with the build it belongs to."""
        with pytest.raises(Stopped):
            self.run(command, *arguments, environment=environment)
        facts = self.release.facts
        facts.states[facts.pid] = ProcessState.DEAD
        facts.pid += 1
        self.end()

    def answer(self, invocation: str | None = None) -> dict[str, object]:
        """Return what `status` reports, about one attempt when it is named."""
        run = self.run("status", *(() if invocation is None else ("--invocation", invocation)))
        assert run.status == 0, run.err
        return json.loads(run.out)

    # What is there now.

    def stage(self, ref: str = RELEASE_TAG) -> str | None:
        """Classify the annotation of a tag as a reader of releases does, `None` without a tag."""
        held = self.simulation.facts.refs.get(ref)
        return None if held is None else str(self.eligibility(held))

    def original(self) -> bool:
        """Tell whether a declared release left nothing: the branch, the tag, and each owned file with its index entry."""
        refs, index, files = self.declared.state()
        return refs == {MAIN: self.declared.head} and all(
            files[name] == content and index.get(name) == self.declared.entry(content) for name, content in ORIGINAL.items())

    def eligibility(self, tag: str) -> Eligibility:
        """Classify one tag object."""
        return eligibility(self.simulation.objects(self.root).read_tag(tag).message)

    def files(self) -> set[str]:
        """Name every file of the artifact home, its ignore file apart."""
        return {path.relative_to(self.home).as_posix() for path in self.home.rglob("*") if path.is_file()} - {".gitignore"}

    def record(self) -> TransactionRecord:
        """Read the record of the last transaction as another process would."""
        return self.release.disk()

    def names(self) -> list[str]:
        """Return the names of the Git calls since the last commit of the project."""
        return [call[0] for call in self.release.project.calls]

    def refused(self, command: str, *arguments: str, status: int = INVALID) -> str:
        """Return why a command refused, and prove that it changed nothing and began no transaction."""
        before, files, versions = self.release.state(), self.files(), len(self.release.writes.versions)
        run = self.run(command, *arguments)
        assert (run.status, run.out) == (status, ""), run.err
        assert (self.release.state(), self.files(), len(self.release.writes.versions)) == (before, files, versions)
        return run.err


def world(sandbox: GitSandbox, facts: LockFacts, *, curated: bool = True, linked: bool = False) -> World:
    """Declare a project whose 0.15.0 can be released; its tooling is a linked worktree of its own repository when `linked`."""
    project = releasable_project(sandbox, curated=curated, tooling=sandbox.linked_worktree() if linked else None)
    return World(Builds(sandbox, Preparations(project, facts)), Preflights(project, facts))


def own_release(sandbox: GitSandbox, facts: LockFacts) -> World:
    """Declare a project that is its own tooling."""
    found = world(sandbox, facts)
    project = found.release.project
    project.commit({"tools/release_workflow/cli.py": b"", **dict.fromkeys(SHARED_MODULES, b"")})
    project.tooling, project.tooling_simulation = project.root, project.simulation
    project.simulation.facts.description = "v0.14.0-4-gabc1234"
    return found


def awaiting(sandbox: GitSandbox, facts: LockFacts, *, own: bool = False, saved: bool = True, invocation: str | None = None) -> World:
    """Declare a release that awaits its gate, with all its files, as `pre rel` leaves it.

    What each test does next still runs through the dispatcher; only the
    preparation, which the tests of `world` run, is declared instead of repeated.
    The release owns a version, a changelog, an archive it created and one it
    deleted. Unless `saved`, the record and its lock are left to the test.
    """
    declared = posts(sandbox, facts, own=own, saved=False)
    declared.project.record = replace(declared.project.record, invocation=invocation)
    found = _of(sandbox, facts, declared.project, (declared.tooling, declared.tooling_simulation))
    found.handoff = Handoff(ID, "0.15.0", "Title", OWNER, gate_token=TOKEN, non_interactive=True)
    (found.home / handoff_name(ID)).write_bytes(found.handoff.encode())
    if saved:
        found.declared.save()
        (found.home / directory_name(ID) / TAG_MESSAGE).write_bytes(MESSAGE.encode())
        assert found.stage() == "unvalidated"
    return found


def interrupted(sandbox: GitSandbox, facts: LockFacts) -> World:
    """Declare a project at its original state, whose build has ended; each test puts in place what its release had written."""
    project = released_project(sandbox, facts, message=MESSAGE)
    found = _of(sandbox, facts, project, (sandbox.home / "B", project.simulation))
    found.end()
    return found


def _of(sandbox: GitSandbox, facts: LockFacts, source: ReleasedProject, tooling: tuple[Path, WriteSimulation]) -> World:
    """Give the commands a declared release, whose calls are recorded in one list."""
    simulation = source.simulation
    simulation.facts.calls = tooling[1].facts.calls = simulation.git.facts.history.calls
    simulation.facts.calls.clear()
    project = ReleasableProject(sandbox, simulation, *tooling)
    release = Preparations(project, facts)
    release.writes.versions.append(source.record.encode())
    return World(Builds(sandbox, release), Preflights(project, facts), source=source)


__all__ = [
    "CHANGELOG", "EXECUTION", "INCOMPLETE", "INVALID", "MODIFIED", "NOTES", "RELEASE_TAG", "SHARED_MODULES", "SNAPSHOT_TEXT", "UNRELATED",
    "VERSION", "World", "awaiting", "interrupted", "own_release", "world",
]


# eof
