"""Check a release and plan it, before the operation lock and again under it, without writing in the project.

Step 8 of v0.14.0 build-release-lifecycle (design decisions Q02, Q03, Q13 and
Q14). The checks are numbered as in the design: 1 the tooling minimum, 2 Git's
branch and operations, 3 pending work, 4 `version.txt`, 5 the target version,
6 the tooling, 7 the dirty policy, 8 the version sources, 9 the changelog, 10
who commits and signs, 11 the paths to write.

`run` is called before any lock. When the tooling is below the project's minimum,
checks 2, 3, 4 and 10 come first: they read no tag, no declaration of a domain
and nothing remote. Only when they pass does `MinimumCheck` fetch the tooling's
tags, once, under the repository mutex, which it releases before returning.

`replan` is called under the operation lock. It reads everything again, the
declarations included, never fetches and never asks a question. A tooling that
did not change since `run` keeps its description and the consent it was given;
a changed one is described again and needs `--allow-modified-tooling`. Its plan
is the only one a release writes. The private tags of a fetch are deleted after
its comparison, or on leaving the `with` block when it never ran.

Each pass lists the worktree once, before git-cliff is provisioned, so a dirty
tree costs no download. The version sources are read before that listing. The
changelog files are read after it, so their digests are taken just before it and
compared once the changelog is planned: a file edited meanwhile is never taken
for a committed one.

Every refusal is status 2, a failure of Git or git-cliff included, since nothing
is written yet. Only a repository another run keeps busy is status 1.

Step 12 shares with the snapshot what both check: `read_branch`,
`check_pending`, `check_identity`, `check_invocation`, `refusing` and `own_paths`.
The minimum and its one fetch are in `trusted_context.py`.
"""

from __future__ import annotations

import hashlib
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Self

from tools.release_workflow import tags
from tools.release_workflow.artifacts import resolve_artifacts
from tools.release_workflow.changelog.commands import production_starter
from tools.release_workflow.changelog.legacy_rules import LEGACY_FILE
from tools.release_workflow.changelog.placement import ROOT
from tools.release_workflow.changelog.provenance import RECORD
from tools.release_workflow.changelog.rules import RULES_FILE
from tools.release_workflow.changelog.settings import Mode, settings_from
from tools.release_workflow.changelog.transition import (
    ChangelogPorts,
    plan_release_changelog,
    release_rules,
    validate_curated_release,
)
from tools.release_workflow.git_queries import GitQueries
from tools.release_workflow.inputs import confirm
from tools.release_workflow.lifecycle import annotation
from tools.release_workflow.lifecycle.dirty import KeptWork, assess, read_exemptions
from tools.release_workflow.lifecycle.handoff import HandoffError, check_size
from tools.release_workflow.lifecycle.pending import scan
from tools.release_workflow.lifecycle.record import Kind, OwnedPath, PathState
from tools.release_workflow.lifecycle.tooling import ToolingFingerprint, accept_tooling
from tools.release_workflow.lifecycle.tooling_minimum import (
    PRODUCTION,
    MinimumPorts,
)
from tools.release_workflow.lifecycle.trusted_context import TrustedContext
from tools.release_workflow.managed_evidence import (
    CHANGELOG_DOMAIN,
    VERSION_DOMAIN,
    EvidenceKind,
    find_all_evidence,
)
from tools.release_workflow.managed_files import authorize_write
from tools.release_workflow.paths import validate_project
from tools.release_workflow.sources.anchor import read_document
from tools.release_workflow.sources.model import FileView, VersionInputs
from tools.release_workflow.version_transition import plan_transition
from tools.release_workflow.windows_process import MutexBusyError, process_state

if TYPE_CHECKING:
    import re
    from collections.abc import Callable, Generator, Iterable
    from pathlib import Path

    from tools.release_workflow.changelog.planning import ChangelogPlan
    from tools.release_workflow.changelog.render import GitCliffStarter
    from tools.release_workflow.git import GitExecutionContext
    from tools.release_workflow.git_index import IndexEntry
    from tools.release_workflow.git_queries import StatusRecord
    from tools.release_workflow.invocation import InvocationContext
    from tools.release_workflow.paths import ProjectIdentity
    from tools.release_workflow.sources.anchor import VersionDocument
    from tools.release_workflow.sources.model import Plan, VersionToken
    from tools.release_workflow.windows_process import ProcessIdentity, ProcessState

_MAIN = "refs/heads/main"
_VERSION = "version.txt"
_PREPARE = "run /prepare-release first"
_INVALID = 2
_REGULAR = "100"


class PreflightError(ValueError):
    """A release stopped before its first write."""

    def __init__(self, message: str, *, exit_code: int = _INVALID) -> None:
        """Keep the status, 2 unless another run is only in the way."""
        self.exit_code = exit_code
        super().__init__(message)


def _local_now() -> datetime:
    """Read the local clock with its offset."""
    return datetime.now(UTC).astimezone()


@dataclass(frozen=True)
class PreflightPorts:
    """The boundaries of a preflight, with their production defaults."""

    queries: Callable[[GitExecutionContext, Path], GitQueries] = GitQueries
    minimum: MinimumPorts = PRODUCTION
    starter: Callable[[InvocationContext], GitCliffStarter] = production_starter
    confirm: Callable[[str], bool] = confirm
    clock: Callable[[], datetime] = _local_now
    probe: Callable[[ProcessIdentity], ProcessState] = process_state


@dataclass(frozen=True)
class ReleasePlan:
    """Everything a release writes, and what it was planned from.

    `context` holds the declarations this plan was made with, which the writes
    must use too. `head` is the commit HEAD named before anything else was read, so a branch
    that moves afterwards is seen when the release moves it. `message` is the
    tag's prepared annotation. `changelog` is `None` for a curated one.
    """

    context: InvocationContext
    target: VersionToken
    date: str
    title: str
    head: str
    trailer: str
    message: bytes
    versions: Plan
    changelog: ChangelogPlan | None
    owned: tuple[OwnedPath, ...]
    kept: KeptWork
    tooling: ToolingFingerprint
    notices: tuple[str, ...]

    def describe(self, root: Path) -> tuple[str, ...]:
        """List each version that changes, each other file to write, then the work left as it is."""
        writes = () if self.changelog is None else self.changelog.writes
        return (*describe_versions(root, self.versions), *(f"{write.action} {write.path}" for write in writes), *self.kept.describe())

    def contents(self) -> dict[str, bytes | None]:
        """Return the planned bytes of each owned path, `None` for one the release deletes."""
        return planned_contents(self.context.project.root, self.versions, self.changelog)


@dataclass(frozen=True)
class _Start:
    """What checks 2 to 4 read: the commit of HEAD, the view of the files and the document of `version.txt`."""

    head: str
    view: FileView
    document: VersionDocument


@dataclass(frozen=True)
class _Listed:
    """The one listing of a pass, the managed paths and exemptions it was sorted by, and the changelog files it vouches for."""

    status: tuple[StatusRecord, ...]
    managed: frozenset[str]
    exempt: tuple[re.Pattern[str], ...]
    contents: dict[str, str | None]


def relative(root: Path, path: Path) -> str:
    """Spell a path of the project as Git does."""
    return path.relative_to(root).as_posix()


def describe_versions(root: Path, versions: Plan) -> tuple[str, ...]:
    """List each version that changes, on its own line."""
    return tuple(f"{relative(root, change.path)} {change.field}: {change.old} -> {change.new}" for edit in versions.edits for change in edit.changes)


def _digest(content: bytes | None) -> str | None:
    """Return the SHA-256 of a content, `None` for absence."""
    return None if content is None else hashlib.sha256(content).hexdigest()


@contextmanager
def refusing(kind: Kind) -> Generator[None]:
    """Give every failure of a preflight the status of a refusal, or of contention for a busy repository."""
    try:
        yield
    except MutexBusyError as exc:
        msg = f"the tooling's tags cannot be fetched now, so nothing is written: {exc}"
        raise PreflightError(msg, exit_code=1) from exc
    except (ValueError, OSError) as exc:
        if getattr(exc, "exit_code", 1) == _INVALID:
            raise
        msg = f"the {kind} cannot be prepared, so nothing is written: {exc}"
        raise PreflightError(msg) from exc


def read_branch(queries: GitQueries) -> tuple[str, str | None]:
    """Require that no Git operation is under way, and return the commit HEAD names and its branch, `None` when detached."""
    head = queries.git.head_commit(cwd=queries.cwd)
    operation = queries.operation_in_progress()
    if operation is not None:
        msg = f"a {operation} is in progress in {queries.cwd}; finish or abort it first"
        raise PreflightError(msg)
    return head, queries.symbolic_head()


def check_branch(queries: GitQueries) -> str:
    """Require `main` with no Git operation under way, and return the commit HEAD names (check 2)."""
    head, branch = read_branch(queries)
    if branch != _MAIN:
        found = "HEAD is detached" if branch is None else f"the current branch is `{branch.removeprefix('refs/heads/')}`"
        msg = f"{found} in {queries.cwd}, and a release is made from `main`; switch to `main` first"
        raise PreflightError(msg)
    return head


def check_pending(context: InvocationContext, probe: Callable[[ProcessIdentity], ProcessState]) -> None:
    """Refuse any unfinished transaction, any file one may own, and an interrupted `versions set` or `changelog` (check 3)."""
    lines = (*scan(context.artifacts, probe=probe).describe(),
             *(f"{entry.path}: {entry.kind} {entry.domain.name}-transition evidence; inspect it, restore what is needed and remove it"
               for entry in find_all_evidence(context.artifacts) if entry.kind is EvidenceKind.INTERRUPTED))
    if lines:
        msg = f"earlier work of this project is not finished: {'; '.join(lines)}"
        raise PreflightError(msg)


def check_invocation(context: InvocationContext, probe: Callable[[ProcessIdentity], ProcessState]) -> None:
    """Refuse an invocation identifier that a record of this project already holds."""
    identifier = context.request.invocation
    if identifier is None:
        return
    state = scan(context.artifacts, probe=probe)
    for known in (*state.pending, *state.finished):
        if known.record.invocation == identifier:
            msg = f"the invocation identifier {identifier} already belongs to {known.identifier}; use a new one for each attempt"
            raise PreflightError(msg)


def check_document(root: Path, view: FileView) -> VersionDocument:
    """Require a snapshot version, a title a build can be given, and notes (check 4)."""
    document = read_document(root, view)
    path = root / _VERSION
    if not document.token.snapshot:
        msg = f"{path} holds {document.token}, not a snapshot such as {document.token}-SNAPSHOT; start the next snapshot first"
        raise PreflightError(msg)
    if not document.title:
        msg = f"{path} has no title after `{document.token} --`; {_PREPARE}"
        raise PreflightError(msg)
    if not document.notes.strip():
        msg = f"{path} has no release notes below its title; {_PREPARE}"
        raise PreflightError(msg)
    try:
        check_size(f"the title in {path}", document.title)
    except HandoffError as exc:
        msg = f"{exc}; shorten or correct that title"
        raise PreflightError(msg) from exc
    return document


def check_identity(queries: GitQueries) -> None:
    """Require an author, a committer and, when commits are signed, a key that is ready (check 10)."""
    queries.identities()
    problem = queries.signing_readiness().problem
    if problem is not None:
        msg = f"commits must be signed here (commit.gpgSign), and {problem}"
        raise PreflightError(msg)


def check_tag_signing(queries: GitQueries) -> None:
    """Refuse a configuration that asks for signed tags: a signature after the trailer would hide it (check 10)."""
    setting = queries.tag_signing_setting()
    if setting is not None:
        msg = f"{setting} asks for signed tags, and a release tag is written unsigned; set {setting} to false in this repository"
        raise PreflightError(msg)


def _changelog_names(context: InvocationContext) -> tuple[str, ...]:
    """Name the changelog files a release reads or writes, its rules included."""
    settings = settings_from(context.configuration.sections)
    names = (ROOT, *(archive.file for archive in settings.archives))
    if settings.mode is Mode.CURATED:
        return names
    return (*names, RECORD, RULES_FILE) if (context.project.root / RULES_FILE).is_file() else (*names, RECORD, RULES_FILE, LEGACY_FILE)


def _contents(root: Path, names: Iterable[str]) -> dict[str, str | None]:
    """Return the digest of each file now, `None` for a missing one."""
    return {name: _digest((root / name).read_bytes() if (root / name).is_file() else None) for name in names}


def with_physical(context: InvocationContext, names: Iterable[str]) -> frozenset[str]:
    """Add where each path leads when a link of the project redirects it, since Git reports the change there."""
    root, listed = context.project.root, tuple(names)
    return frozenset((*listed, *(relative(root, authorize_write(context.project, root / name).path) for name in listed)))


@dataclass(frozen=True)
class _Write:
    """One path a domain writes: its content now and planned, `None` for absence."""

    path: str
    domain: str
    original: bytes | None
    new: bytes | None


def planned_contents(root: Path, versions: Plan, changelog: ChangelogPlan | None = None) -> dict[str, bytes | None]:
    """Return the planned bytes of each path both domains write, `None` for one they delete."""
    return {write.path: write.new for write in _planned_writes(root, versions, changelog)}


def _planned_writes(root: Path, versions: Plan, changelog: ChangelogPlan | None) -> tuple[_Write, ...]:
    """Gather the writes of both domains, the versions first."""
    planned = () if changelog is None else changelog.writes
    return (*(_Write(relative(root, edit.capture.path), VERSION_DOMAIN.name, edit.capture.original, edit.new) for edit in versions.edits),
            *(_Write(write.path, CHANGELOG_DOMAIN.name, write.captured, write.new) for write in planned))


def _owned_path(project: ProjectIdentity, write: _Write, entry: IndexEntry | None) -> OwnedPath:
    """Authorize one path, and require Git to track as a file what the plan replaces or deletes."""
    target = authorize_write(project, project.root / write.path).path
    if write.original is not None and (entry is None or not entry.mode.startswith(_REGULAR)):
        msg = f"Git does not track {write.path} as a regular file, ignored or a link perhaps, so it cannot be committed"
        raise PreflightError(msg)
    physical = None if target == project.root / write.path else relative(project.root, target)
    return OwnedPath(write.path, write.domain, PathState(_digest(write.original), entry),
                     PathState(_digest(write.new), None, indexed=write.new is None), physical)


def own_paths(context: InvocationContext, queries: GitQueries, versions: Plan, changelog: ChangelogPlan | None = None) -> tuple[OwnedPath, ...]:
    """Authorize each planned path and the artifact home, and record what each path holds (check 11)."""
    writes = _planned_writes(context.project.root, versions, changelog)
    entries = queries.index_entries([write.path for write in writes])
    if len(entries) != len(writes):
        shared = ", ".join(write.path for write in writes if write.domain == VERSION_DOMAIN.name)
        msg = f"a version source lies in a changelog file the release writes: {shared}"
        raise PreflightError(msg)
    owned = tuple(_owned_path(context.project, write, entries[write.path]) for write in writes)
    resolve_artifacts(context.project, context.git)
    return owned


@dataclass
class ReleasePreflight:
    """The checks of one release: `run` before the lock, `replan` under it, both inside one `with` block."""

    context: InvocationContext
    ports: PreflightPorts = field(default_factory=PreflightPorts)

    def __post_init__(self) -> None:
        """Capture the release date and read the declared minimum; nothing is compared yet."""
        self._date = self.ports.clock().date().isoformat()
        self._trusted = TrustedContext(self.context, self.ports.minimum)
        self._queries = self.ports.queries(self.context.git, self.context.project.root)
        self._tooling: tuple[ToolingFingerprint, tuple[str, ...]] | None = None

    def __enter__(self) -> Self:
        """Return the preflight, whose private tags are deleted on leaving."""
        return self

    def __exit__(self, *_error: object) -> None:
        """Delete the private tags of a fetch that `replan` did not follow."""
        self._trusted.__exit__()

    @property
    def diagnostics(self) -> tuple[str, ...]:
        """Return what the fetch and its cleanup had to say, for stderr, after a refusal too."""
        return self._trusted.diagnostics

    def run(self) -> ReleasePlan:
        """Check and plan the release, fetching the tooling's tags at most once; no lock may be held.

        Raises:
            ValueError: The release is refused, with its `exit_code`; nothing was written in the project.
        """
        with refusing(Kind.RELEASE):
            early: list[_Start] = []

            def before_fetch() -> None:
                early.append(self._start())
                self._check_commits()

            self._trusted.compare(before_fetch)
            start = early[0] if early else self._start()
            return self._plan(self._trusted.load(), start, commits=not early, ask=not self.context.non_interactive)

    def replan(self) -> ReleasePlan:
        """Check and plan again from a fresh read, under the caller's operation lock, without a fetch or a question.

        Raises:
            ValueError: The release is refused, with its `exit_code`; nothing was written in the project.
        """
        with refusing(Kind.RELEASE):
            self._trusted.compare_again()
            return self._plan(self._trusted.load(), self._start(), commits=True, ask=False)

    def _start(self) -> _Start:
        """Run checks 2, 3 and 4, the notes against a trailer of the usual form."""
        head = check_branch(self._queries)
        check_pending(self.context, self.ports.probe)
        view = FileView()
        start = _Start(head, view, check_document(self._queries.cwd, view))
        self._message(start, annotation.REPRESENTATIVE)
        return start

    def _message(self, start: _Start, trailer: str) -> bytes:
        """Build the tag's message and require that it reads as a release."""
        message = annotation.prepared(start.view.read(self._queries.cwd / _VERSION) or b"", self._date, trailer)
        annotation.check_verbatim(message)
        return message

    def _check_commits(self) -> None:
        """Run check 10."""
        check_identity(self._queries)
        check_tag_signing(self._queries)

    def _plan(self, context: InvocationContext, start: _Start, *, commits: bool, ask: bool) -> ReleasePlan:
        """Run checks 5 to 11, without check 10 when it passed before a fetch, and build the plan."""
        root, target = context.project.root, start.document.token.core
        tags.check_release_version(context.git, cwd=root, version=str(target))
        fingerprint, accepted = self._accepted(ask=ask)
        trailer = annotation.tooling_trailer(fingerprint.description)
        message = self._message(start, trailer)
        listed = self._check_clean(context, start)
        versions = plan_transition(VersionInputs.from_context(context), target, start.view)
        changelog, notices = self._changelog(context, target)
        now = _contents(root, listed.contents)
        if now != listed.contents:
            msg = f"files changed while the changelog was planned: {', '.join(name for name in now if now[name] != listed.contents[name])}; release again"
            raise PreflightError(msg)
        if commits:
            self._check_commits()
        writes = () if changelog is None else changelog.writes
        kept = assess(listed.status, listed.managed | with_physical(context, (write.path for write in writes)), listed.exempt,
                      allowed=context.request.allow_unrelated_dirty)
        owned = own_paths(context, self._queries, versions, changelog)
        return ReleasePlan(context, target, self._date, start.document.title, start.head, trailer, message, versions, changelog, owned, kept,
                           fingerprint, (*accepted, *notices))

    def _accepted(self, *, ask: bool) -> tuple[ToolingFingerprint, tuple[str, ...]]:
        """Run check 6; a tooling accepted before and unchanged since stays accepted, with its first description."""
        tooling = validate_project(self.context.runtime.root, self.context.git).root
        queries = self.ports.queries(self.context.git, tooling)
        if self._tooling is None or self._tooling[0].recapture(queries) != self._tooling[0]:
            fingerprint = ToolingFingerprint.capture(queries)
            notices = accept_tooling(fingerprint, self_release=tooling.samefile(self.context.project.root),
                                     opted_in=self.context.request.allow_modified_tooling, confirm=self.ports.confirm if ask else None)
            self._tooling = fingerprint, notices
        return self._tooling

    def _check_clean(self, context: InvocationContext, start: _Start) -> _Listed:
        """Run check 7 on the one listing of this pass, then require each source to hold the snapshot's own form (check 8)."""
        root = context.project.root
        current = plan_transition(VersionInputs.from_context(context), start.document.token, start.view)
        names = _changelog_names(context)
        managed = with_physical(context, (*names, *(relative(root, capture.path) for capture in current.inventory.captures)))
        contents = _contents(root, names)
        listed = _Listed(tuple(self._queries.status()), managed, tuple(read_exemptions(root)), contents)
        assess(listed.status, managed, listed.exempt, allowed=context.request.allow_unrelated_dirty)
        if current.edits:
            drift = ", ".join(f"{relative(root, change.path)} {change.field} is {change.old}, not {change.new}"
                              for edit in current.edits for change in edit.changes)
            msg = f"version sources do not follow {_VERSION}: {drift}; run versions set {start.document.token} and commit it first"
            raise PreflightError(msg)
        return listed

    def _changelog(self, context: InvocationContext, target: VersionToken) -> tuple[ChangelogPlan | None, tuple[str, ...]]:
        """Run check 9: validate a curated changelog, or plan a generated one, its rules read before git-cliff is provisioned."""
        if settings_from(context.configuration.sections).mode is Mode.CURATED:
            return None, validate_curated_release(context, target).notices
        release_rules(context)
        plan = plan_release_changelog(context, version=target, release_date=self._date,
                                      ports=ChangelogPorts(self.ports.starter(context), self.ports.confirm))
        return plan, plan.notices


# eof
