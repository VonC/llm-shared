"""Compare the executing tooling with the minimum version a project declares, fetching its tags at most once.

Step 4 of v0.14.0 build-release-lifecycle (design decisions Q13, Q14 and Q25).
The version of a tooling is the highest validated release its HEAD reaches,
as the range selector of `tags` chooses it. A history the selector refuses, or
one without such a release, is an unknown version, which satisfies no minimum.

`MinimumCheck` serves one invocation. `compare` only reads. `fetch_once` runs
the caller's cheap refusals, then makes the invocation's single attempt under
the repository mutex. A failed attempt stops the command even when the tags it
did add would be enough.

A tooling with its own Git directory receives ordinary tags. One that shares
the project's gets `PrivateTags` instead, so the project's tags never change.
They are read for the minimum only, checked again at each comparison, and
deleted by `close`. Another run's private tags are named, never read or deleted.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Self

from tools.release_workflow import tags
from tools.release_workflow.configuration import UntrustedConfigurationError
from tools.release_workflow.git_environment import GitPolicyError
from tools.release_workflow.git_refs import GitRefs, RefRefusedError
from tools.release_workflow.paths import ProjectPathError, validate_project
from tools.release_workflow.repository_mutex import repository_mutex
from tools.release_workflow.windows_process import (
    ProcessIdentity,
    ProcessState,
    current_identity,
    process_state,
)

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence
    from contextlib import AbstractContextManager
    from pathlib import Path

    from tools.release_workflow.git import GitExecutionContext, TagRecord
    from tools.release_workflow.paths import ProjectIdentity
    from tools.release_workflow.sources.model import VersionToken

NAMESPACE = "refs/release-workflow/tooling-tags"
_OWNER = re.compile(r"([1-9][0-9]{0,9})-([1-9][0-9]{0,18})")
_STATES = {
    ProcessState.ALIVE: "that run is still running",
    ProcessState.DEAD: "that run has ended, so they can be deleted by hand",
    ProcessState.UNKNOWN: "the state of that run cannot be determined",
}
_UPDATE = "To update the tooling, pull its `main` branch with its tags, then run its setup"


@dataclass(frozen=True)
class ToolingVersion:
    """The version of a tooling checkout, or why it is unknown."""

    version: VersionToken | None
    problem: str = ""

    @classmethod
    def read(cls, git: GitExecutionContext, root: Path, private: Sequence[TagRecord] = ()) -> ToolingVersion:
        """Select the last validated release HEAD reaches, among the local tags and the given private ones."""
        try:
            head = git.head_commit(cwd=root)
            graph = git.commit_graph(head, cwd=root)
            records = tuple(record for record in (*git.tag_records(cwd=root), *private) if record.commit in graph.parents)
            baseline = tags.select_range(tags.GraphObservations(records, graph, head), cwd=root).baseline
        except (GitPolicyError, tags.RangeError) as exc:
            return cls(None, str(exc))
        name = None if baseline is None else tags.parse_name(baseline)
        return cls(None, "no validated release is reachable from its HEAD") if name is None else cls(name.token)


@dataclass(frozen=True)
class FetchAttempt:
    """What the invocation's single fetch attempt gave, in words for a message."""

    summary: str
    failed: bool


@dataclass(frozen=True)
class MinimumVerdict:
    """One comparison: the project's `.release.ini`, what it requires and what the tooling is."""

    source: Path
    required: VersionToken | None
    root: Path
    tooling: ToolingVersion
    attempt: FetchAttempt | None = None

    @property
    def satisfied(self) -> bool:
        """Tell whether the declarations can be trusted: no minimum, or a known version that reaches it without a failed fetch."""
        if self.required is None:
            return True
        version = self.tooling.version
        return version is not None and version.key >= self.required.key and not (self.attempt is not None and self.attempt.failed)

    def explain(self) -> str:
        """Name the tooling, both versions, the fetch result and the update."""
        version = self.tooling.version
        found = f"version is unknown: {self.tooling.problem}" if version is None else f"is version {version}"
        fetched = "its tags may not be fetched" if self.attempt is None else self.attempt.summary
        return (f"{self.source} declares [tooling] minimum-version = {self.required}, and the release tooling at {self.root} "
                f"{found}; {fetched}. {_UPDATE}")

    def refusal(self) -> UntrustedConfigurationError:
        """Build the error of a command that stops."""
        return UntrustedConfigurationError(self.explain())


@dataclass(frozen=True)
class MinimumPorts:
    """The boundaries of a check: the tooling's refs, the repository mutex and process identities."""

    refs: Callable[[GitExecutionContext, Path], GitRefs] = GitRefs
    mutex: Callable[[Path], AbstractContextManager[None]] = repository_mutex
    owner: Callable[[], ProcessIdentity] = current_identity
    probe: Callable[[ProcessIdentity], ProcessState] = process_state


PRODUCTION = MinimumPorts()


def _owner_name(owner: ProcessIdentity) -> str:
    """Spell a process as the namespace of its private tags."""
    return f"{owner.pid}-{owner.created}"


def foreign_namespaces(refs: GitRefs, own: ProcessIdentity, probe: Callable[[ProcessIdentity], ProcessState]) -> tuple[str, ...]:
    """Name each other run's private tags in this repository, saying whether that run is still there."""
    prefix = f"{NAMESPACE}/"
    owners = dict.fromkeys(name.removeprefix(prefix).partition("/")[0] for name in refs.under(NAMESPACE))
    lines: list[str] = []
    for owner in owners:
        if owner == _owner_name(own):
            continue
        match = _OWNER.fullmatch(owner)
        state = ProcessState.UNKNOWN if match is None else probe(ProcessIdentity(int(match[1]), int(match[2])))
        lines.append(f"warning: {prefix}{owner} holds private tags of another release run; {_STATES[state]}")
    return tuple(lines)


@dataclass
class PrivateTags:
    """The tags one invocation fetched under its own name, kept by name and object id."""

    refs: GitRefs
    namespace: str
    _written: bool = field(default=False, init=False)
    _kept: dict[str, str] | None = field(default=None, init=False)

    def fetch(self, remote: str) -> None:
        """Fetch the remote's tags into the namespace, which must be new."""
        if self.refs.under(self.namespace):
            msg = f"{self.namespace} already holds tags this run did not fetch"
            raise GitPolicyError(msg)
        self._written = True
        self.refs.fetch_tags(remote, f"{self.namespace}/*")
        self._kept = self.refs.under(self.namespace)

    def records(self) -> tuple[TagRecord, ...]:
        """Read the tags again, refusing them when any one is not the object that was fetched."""
        records = self.refs.git.tag_records(cwd=self.refs.cwd, namespace=self.namespace)
        if {f"{self.namespace}/{record.name}": record.tag_object or record.commit for record in records} != self._kept:
            msg = f"the private tags {self.namespace} changed since they were fetched"
            raise GitPolicyError(msg)
        return records

    def delete(self) -> tuple[str, ...]:
        """Delete the tags still holding their fetched object, and name what could not be deleted."""
        if not self._written:
            return ()
        try:
            kept = self.refs.under(self.namespace) if self._kept is None else self._kept
            remaining = self._delete(kept)
        except GitPolicyError as exc:
            return (self.remains(exc),)
        self._written = False
        return tuple(self.remains(error) for error in remaining)

    def _delete(self, kept: dict[str, str]) -> list[RefRefusedError]:
        """Delete everything in one transaction, or one by one when a changed tag refuses it."""
        try:
            self.refs.delete_all(kept)
        except RefRefusedError:
            refused: list[RefRefusedError] = []
            for ref, held in kept.items():
                try:
                    self.refs.delete(ref, held)
                except RefRefusedError as exc:
                    refused.append(exc)
            return refused
        return []

    def remains(self, reason: Exception) -> str:
        """Say that tags may be left, and why."""
        return f"warning: the private tags {self.namespace} may remain and can be deleted by hand once this run has ended: {reason}"


class MinimumCheck:
    """The minimum of one invocation: comparisons, one fetch attempt and the cleanup of its private tags."""

    def __init__(self, project: ProjectIdentity, required: VersionToken | None, tooling_root: Path, git: GitExecutionContext, *,
                 ports: MinimumPorts = PRODUCTION) -> None:
        """Keep the declared minimum and the tooling checkout; nothing is read yet."""
        self._project = project
        self._required = required
        self._root = tooling_root
        self._git = git
        self._ports = ports
        self._attempt: FetchAttempt | None = None
        self._private: PrivateTags | None = None
        self._diagnostics: list[str] = []

    def __enter__(self) -> Self:
        """Return the check, whose private tags are deleted on leaving."""
        return self

    def __exit__(self, *_error: object) -> None:
        """Delete the private tags, keeping what could not be deleted among the diagnostics."""
        self._diagnostics.extend(self.close())

    @property
    def diagnostics(self) -> tuple[str, ...]:
        """Return what the attempt found besides its result, for stderr."""
        return tuple(self._diagnostics)

    def _tooling(self) -> ProjectIdentity:
        """Validate the tooling as a worktree, its Git configuration inspected first."""
        return validate_project(self._root, self._git)

    def compare(self) -> MinimumVerdict:
        """Compare the minimum with the tooling as it is now, without a fetch; no declared minimum makes no Git call."""
        found = ToolingVersion(None) if self._required is None else self._version()
        return MinimumVerdict(self._project.root / ".release.ini", self._required, self._root, found, self._attempt)

    def _version(self) -> ToolingVersion:
        """Read the tooling's version, private tags included when this run fetched some."""
        try:
            root = self._tooling().root
            private = () if self._private is None else self._private.records()
        except (GitPolicyError, ProjectPathError) as exc:
            return ToolingVersion(None, str(exc))
        return ToolingVersion.read(self._git, root, private)

    def fetch_once(self, refusals: Callable[[], None]) -> MinimumVerdict:
        """Compare, and when that would stop the command, fetch the tooling's tags and compare again.

        Args:
            refusals: The caller's refusals that read no tag, no declaration and
                nothing remote. They run only before an attempt, and one that
                raises prevents it.

        Raises:
            MutexBusyError: Another run kept the repository for the whole wait.
        """
        verdict = self.compare()
        if verdict.satisfied or self._attempt is not None:
            return verdict
        refusals()
        self._attempt = self._fetch()
        return self.compare()

    def _fetch(self) -> FetchAttempt:
        """Make the attempt under the tooling's repository mutex, once its upstream is known."""
        try:
            tooling = self._tooling()
            refs = self._ports.refs(self._git, tooling.root)
            remote = refs.upstream_of_main()
        except (GitPolicyError, ProjectPathError) as exc:
            return FetchAttempt(f"no tag fetch ran: {exc}", failed=True)
        with self._ports.mutex(tooling.common_dir):
            try:
                owner = self._ports.owner()
                self._diagnostics.extend(foreign_namespaces(refs, owner, self._ports.probe))
                if tooling.common_dir.samefile(self._project.common_dir):
                    self._fetch_private(PrivateTags(refs, f"{NAMESPACE}/{_owner_name(owner)}"), remote)
                else:
                    refs.fetch_tags(remote, "refs/tags/*")
            except GitPolicyError as exc:
                return FetchAttempt(f"the fetch of its tags from {remote!r} failed: {exc}", failed=True)
        return FetchAttempt(f"its tags were fetched from {remote!r}", failed=False)

    def _fetch_private(self, private: PrivateTags, remote: str) -> None:
        """Keep the fetched tags, or delete at once what a failed or interrupted fetch wrote."""
        try:
            private.fetch(remote)
        except BaseException:
            self._diagnostics.extend(private.delete())
            raise
        self._private = private

    def close(self) -> tuple[str, ...]:
        """Delete this run's private tags after its last comparison, and name any that may remain."""
        private, self._private = self._private, None
        if private is None:
            return ()
        try:
            with self._ports.mutex(self._project.common_dir):
                return private.delete()
        except OSError as exc:
            return (private.remains(exc),)


# eof
