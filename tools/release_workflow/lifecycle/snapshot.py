"""Move a project to its next snapshot: choose the version, write it with a new title and notes if any, and commit.

Step 12 of v0.14.0 build-release-lifecycle (design decisions Q12, Q17, Q18, Q20
and Q26). A snapshot is one transaction without a gate, for the `snapshot`
command and for `build.bat snap` alike, on any attached branch. It starts from
`X.Y.Z-SNAPSHOT`, or from a release `X.Y.Z` whose own tag HEAD reaches and which
is validated or historical. A level counts from the highest eligible release HEAD
reaches, or from `0.0.0`.

`run` works in this order:

1. what needs no tag and no declaration: branch, pending work, identity and commit
   signature, `version.txt`, then the inputs, asked at most once, then the title a
   build will be given, new or kept;
2. the tooling minimum, whose fetch attempt comes only after those refusals;
3. the target from the project's own tags, the dirty managed paths and the plan;
4. the operation lock, then 1 to 3 again, without a question or a fetch: only
   this second plan is written;
5. the record, the versions and the text in one owned write of each file, then the
   commit. The repository mutex is held from a last reading of the tags through
   the move of the branch.

Unrelated work needs no option: it stays as it is, out of the commit. No tag is
created, moved or deleted. A failure after the first write is undone at once by the
restoration of a release: status 1, or 3 when something could not be put back.
"""

from __future__ import annotations

import contextlib
from dataclasses import dataclass, field, replace
from functools import partial
from typing import TYPE_CHECKING

from tools.release_workflow import tags
from tools.release_workflow.artifacts import prepare_artifacts
from tools.release_workflow.lifecycle import messages
from tools.release_workflow.lifecycle.admission import take_lock
from tools.release_workflow.lifecycle.committer import CommitRequest, require_files
from tools.release_workflow.lifecycle.dirty import KeptWork, assess, captured
from tools.release_workflow.lifecycle.handoff import check_size
from tools.release_workflow.lifecycle.preflight import (
    PreflightError,
    PreflightPorts,
    check_identity,
    check_invocation,
    check_pending,
    describe_versions,
    own_paths,
    planned_contents,
    read_branch,
    refusing,
    relative,
    with_physical,
)
from tools.release_workflow.lifecycle.preparation import (
    PreparationError,
    PreparationPorts,
    admission_target,
    admit,
    failure,
    text_digest,
    undo,
    write_domain,
)
from tools.release_workflow.lifecycle.record import (
    Kind,
    Original,
    Outcome,
    State,
    Step,
    Target,
    TransactionRecord,
)
from tools.release_workflow.lifecycle.snapshot_inputs import Asker, collect
from tools.release_workflow.lifecycle.tooling import ToolingFingerprint
from tools.release_workflow.lifecycle.transaction import (
    Transaction,
    TransactionError,
    new_id,
)
from tools.release_workflow.lifecycle.trusted_context import TrustedContext
from tools.release_workflow.managed_evidence import VERSION_DOMAIN
from tools.release_workflow.managed_restoration import FileState
from tools.release_workflow.managed_transition import LifecycleOwnership
from tools.release_workflow.operation_lock import OperationLockError
from tools.release_workflow.paths import validate_project
from tools.release_workflow.results import OperationResult
from tools.release_workflow.sources.anchor import parse_document, read_document
from tools.release_workflow.sources.model import FileView, VersionInputs, VersionToken
from tools.release_workflow.version_transition import (
    apply_version_plan,
    plan_transition,
)

if TYPE_CHECKING:
    from collections.abc import Callable, Generator
    from pathlib import Path

    from tools.release_workflow.git import GitExecutionContext
    from tools.release_workflow.invocation import InvocationContext
    from tools.release_workflow.lifecycle.record import OwnedPath
    from tools.release_workflow.lifecycle.snapshot_inputs import SnapshotInputs
    from tools.release_workflow.operation_lock import OperationLock
    from tools.release_workflow.sources.anchor import VersionDocument
    from tools.release_workflow.sources.model import Plan
    from tools.release_workflow.version_transition import ReplacedText
    from tools.release_workflow.windows_process import ProcessIdentity

_VERSION = "version.txt"
_HEADS = "refs/heads/"
_FAILURES = (ValueError, OSError)


# The version of the next snapshot, from the tags of the project alone.


def _raised(base: VersionToken, level: str) -> VersionToken:
    """Raise one number of the base, and put the smaller ones back to zero; an explicit version is taken as it is."""
    major, minor, patch = base.key
    levels = {"patch": (major, minor, patch + 1), "minor": (major, minor + 1, 0), "major": (major + 1, 0, 0)}
    return VersionToken(*levels[level], snapshot=True) if level in levels else VersionToken.parse(level)


def next_target(current: VersionToken, highest: VersionToken | None, level: str) -> VersionToken:
    """Return the snapshot a level leads to, counted from the highest eligible release HEAD reaches, or from `0.0.0`.

    Raises:
        PreflightError: It is not higher than the current version, or than that release.
    """
    target = _raised(VersionToken(0, 0, 0) if highest is None else highest, level)
    for known, name in ((current, "the current version"), (highest, "the release")):
        if known is not None and target.key <= known.key:
            msg = f"{target} is not higher than {name} {known}; choose a higher level or an explicit X.Y.Z-SNAPSHOT"
            raise PreflightError(msg)
    return target


@dataclass(frozen=True)
class Choice:
    """The version of the next snapshot, and the tag of the release it was counted from, `None` for `0.0.0`."""

    target: VersionToken
    base: str | None

    def __str__(self) -> str:
        """Name both, since either may be all that changed."""
        return f"{self.target} after {self.base or 'no release'}"


def _check_start(current: VersionToken, reached: tuple[tags.Boundary, ...], root: Path) -> None:
    """Require of a project at a release form that this release is finished: its own tag, eligible, reachable from HEAD."""
    if current.snapshot:
        return
    own = next((boundary for boundary in reached if boundary.version == current), None)
    found = "HEAD reaches no such tag" if own is None else f"{own.spelled} is {'unvalidated' if own.status is tags.BoundaryClass.INELIGIBLE else own.status}"
    if own is None or own.status is not tags.BoundaryClass.ELIGIBLE:
        msg = f"{root / _VERSION} holds {current}, so the next snapshot needs the validated release v{current} or {current}, and {found}"
        raise PreflightError(msg)


def choose(git: GitExecutionContext, root: Path, head: str, current: VersionToken, level: str) -> Choice:
    """Choose the target from the tags as they are now.

    Raises:
        PreflightError: The project cannot leave its current version, or the target is too low or reserved.
        RangeError: Two tags contradict each other.
    """
    reached = tags.boundaries(tags.stable(git.tag_records(cwd=root, merged=head)))
    _check_start(current, reached, root)
    highest = tags.highest_eligible(reached)
    target = next_target(current, None if highest is None else highest.version, level)
    reserving = sorted(tag.record.name for tag in tags.stable(git.tag_records(cwd=root)) if tag.name.token.key == target.key)
    if reserving:
        msg = f"version {target.core} is reserved: tag {' and '.join(reserving)} already names it; choose another version"
        raise PreflightError(msg)
    return Choice(target, None if highest is None else highest.name)


# The two checks, before the lock and under it.


@dataclass(frozen=True)
class SnapshotPorts:
    """The boundaries of a snapshot, with their production defaults; those of a changelog are never used."""

    preflight: PreflightPorts = field(default_factory=PreflightPorts)
    preparation: Callable[[InvocationContext, ProcessIdentity | None], PreparationPorts] = PreparationPorts.of
    ask: Asker = field(default_factory=Asker)


@dataclass(frozen=True)
class _Start:
    """What needs no tag and no declaration: the commit of HEAD, its branch, the view of the files, and `version.txt`."""

    head: str
    branch: str
    view: FileView
    document: VersionDocument


@dataclass(frozen=True)
class SnapshotPlan:
    """Everything a snapshot writes, and what it was planned from."""

    context: InvocationContext
    head: str
    branch: str
    current: VersionToken
    level: str
    choice: Choice
    text: ReplacedText | None
    versions: Plan
    owned: tuple[OwnedPath, ...]
    kept: KeptWork
    tooling: ToolingFingerprint

    @property
    def contents(self) -> dict[str, bytes | None]:
        """Return the planned bytes of each owned path."""
        return planned_contents(self.context.project.root, self.versions)

    @property
    def document(self) -> bytes:
        """Return the planned `version.txt`, which every snapshot writes."""
        return self.contents[_VERSION] or b""

    def describe(self) -> tuple[str, ...]:
        """List each version that changes, what else `version.txt` gets, then the work left as it is."""
        text = self.text
        replaced = () if text is None else (*(("title",) if text.title is not None else ()), *(("notes",) if text.notes is not None else ()))
        return (*describe_versions(self.context.project.root, self.versions), *(f"{_VERSION}: new {name}" for name in replaced),
                *self.kept.describe(Kind.SNAPSHOT))


class _Preflight:
    """The checks of one snapshot: `run` before the lock, `replan` under it, both inside one `with` block."""

    def __init__(self, context: InvocationContext, inputs: Callable[[], SnapshotInputs], ports: PreflightPorts) -> None:
        """Keep the way to the inputs, called once; the declared minimum alone is read."""
        self._context = context
        self._collect = inputs
        self._ports = ports
        self._queries = ports.queries(context.git, context.project.root)
        self.trusted = TrustedContext(context, ports.minimum)

    def run(self) -> tuple[SnapshotPlan, SnapshotInputs]:
        """Check and plan the snapshot; the inputs are complete before the tooling's tags may be fetched."""
        with refusing(Kind.SNAPSHOT):
            early: list[tuple[_Start, SnapshotInputs]] = []

            def before_fetch() -> None:
                start, inputs = self._start(), self._collect()
                self._check_title(start, inputs)
                early.append((start, inputs))

            self.trusted.compare(before_fetch)
            if not early:
                before_fetch()
            start, inputs = early[0]
            return self._plan(start, inputs), inputs

    def replan(self, inputs: SnapshotInputs) -> SnapshotPlan:
        """Check and plan again from a fresh read, with the same inputs, under the caller's operation lock."""
        with refusing(Kind.SNAPSHOT):
            self.trusted.compare_again()
            start = self._start()
            self._check_title(start, inputs)
            return self._plan(start, inputs)

    def _start(self) -> _Start:
        """Require an attached HEAD with no operation under way, no pending work, a new invocation, a commit that can be made and a version."""
        head, branch = read_branch(self._queries)
        if branch is None:
            msg = f"HEAD is detached in {self._queries.cwd}, and a snapshot is committed on a branch; switch to one first"
            raise PreflightError(msg)
        check_pending(self._context, self._ports.probe)
        check_invocation(self._context, self._ports.probe)
        check_identity(self._queries)
        view = FileView()
        return _Start(head, branch, view, read_document(self._queries.cwd, view))

    def _check_title(self, start: _Start, inputs: SnapshotInputs) -> None:
        """Require that a handoff can carry the title `version.txt` will have, new or kept."""
        path, text = self._queries.cwd / _VERSION, inputs.text
        title = start.document.title if text is None else parse_document(text.apply(start.view.read(path) or b"")).title
        check_size(f"the title of {path}", title)

    def _plan(self, start: _Start, inputs: SnapshotInputs) -> SnapshotPlan:
        """Load the declarations, choose the target, refuse dirty managed paths and plan the writes."""
        context = self.trusted.load()
        root = context.project.root
        choice = choose(context.git, root, start.head, start.document.token, inputs.level)
        versions = plan_transition(VersionInputs.from_context(context), choice.target, start.view, inputs.text)
        managed = with_physical(context, (relative(root, capture.path) for capture in versions.inventory.captures))
        kept = assess(tuple(self._queries.status()), managed, (), allowed=True, kind=Kind.SNAPSHOT)
        owned = own_paths(context, self._queries, versions)
        tooling = ToolingFingerprint.capture(self._ports.queries(context.git, validate_project(context.runtime.root, context.git).root))
        return SnapshotPlan(context, start.head, start.branch, start.document.token, inputs.level, choice, inputs.text, versions, owned, kept, tooling)


# The writes, in one transaction.


@dataclass(frozen=True)
class CommittedSnapshot:
    """A snapshot that is in place: its transaction, the commit and what `version.txt` says now."""

    record: TransactionRecord
    commit: str
    title: str

    @property
    def outcome(self) -> str:
        """Return the outcome line of the command."""
        return messages.outcome_line(self.record, Outcome.COMMITTED)


def _begin(lock: OperationLock, plan: SnapshotPlan, ports: PreparationPorts) -> Transaction:
    """Write the first record under the lock the plan was made under."""
    context, now = plan.context, ports.transaction.clock()
    at = now.isoformat(timespec="seconds")
    admission_target(context)
    record = TransactionRecord(
        plan.tooling.description, new_id(lambda: now), Kind.SNAPSHOT, str(context.project.root), str(context.artifacts.home), at,
        context.request.invocation, Original(plan.branch.removeprefix(_HEADS), plan.head, ()),
        Target(str(plan.choice.target), None, None, text_digest(plan.document)), plan.owned,
        captured(context.project.root, plan.kept.unrelated), plan.tooling, (Step.to(State.PREPARING, at),), owner=ports.owner)
    return Transaction.begin(lock, context.artifacts, record, ports=ports.transaction)


def _started(context: InvocationContext, inputs: Callable[[], SnapshotInputs], notices: list[str], ports: SnapshotPorts,
             preparation: PreparationPorts) -> tuple[Transaction, SnapshotPlan]:
    """Check the snapshot, take the lock, check it again and write the first record; only the second plan is kept."""
    preflight = _Preflight(context, inputs, ports.preflight)
    try:
        with preflight.trusted:
            _, given = preflight.run()
            lock = take_lock(prepare_artifacts(context.artifacts, context.git), ports.preflight.probe)
            try:
                plan = preflight.replan(given)
                transaction = _begin(lock, plan, preparation)
            except BaseException:
                with contextlib.suppress(OperationLockError):
                    lock.release()
                raise
    finally:
        notices += preflight.trusted.diagnostics
    notices += plan.describe()
    return transaction, plan


@contextlib.contextmanager
def _still_chosen(plan: SnapshotPlan, ports: PreparationPorts) -> Generator[None]:
    """Hold the repository, and require that its tags still lead to this target from this release."""
    context = plan.context
    with ports.access.mutex(context.project.common_dir):
        now = choose(context.git, context.project.root, plan.head, plan.current, plan.level)
        if now != plan.choice:
            msg = f"the tags changed while the snapshot was prepared: {plan.level} now gives {now}, not {plan.choice}"
            raise TransactionError(msg)
        yield


def _write(transaction: Transaction, plan: SnapshotPlan, ports: PreparationPorts, notices: list[str]) -> str:
    """Write the versions with their text, commit them alone, and enter `committed`."""
    context, transition = plan.context, ports.transition
    admit(context, transaction, transition.create)
    sign = ports.access.queries.signing_readiness().required
    # A file edited since the plan is found while nothing of it is written, so it stays the user's.
    require_files(transaction.record, context.project, FileState.BASELINE)
    ownership = LifecycleOwnership(transaction.lock, transaction.identifier)
    notices += write_domain(transaction, VERSION_DOMAIN, lambda: apply_version_plan(
        VersionInputs.from_context(context), plan.versions, lifecycle=ownership, ports=transition, text=plan.text))
    subject = f"chore(release): prepare for new '{plan.choice.target}'"
    commit = ports.committer.commit(transaction, CommitRequest(plan.head, plan.contents, subject, sign, partial(_still_chosen, plan, ports)))
    transaction.advance(State.COMMITTED)
    return commit


def run(context: InvocationContext, inputs: Callable[[], SnapshotInputs], notices: list[str], *, owner: ProcessIdentity | None = None,
        ports: SnapshotPorts | None = None) -> CommittedSnapshot:
    """Make the next snapshot, and return it once it is committed and the lock is free.

    Args:
        context: The invocation; its payload and tokens were left to `inputs`.
        inputs: Returns what the snapshot is given. It is called once, after the
            refusals that must come before any question.
        notices: Receives what a person should read, also when the snapshot fails.
        owner: The build that asked for it, `None` for a direct command.
        ports: The boundaries, those of production unless given.

    Raises:
        PreparationError: A write failed: status 1 once the project is restored, 3 when the report names what is not,
            and 1 for an interruption, which leaves everything to `recover`.
        ValueError: The snapshot is refused, with its `exit_code`; nothing was written in the project.
    """
    active = SnapshotPorts() if ports is None else ports
    preparation = active.preparation(context, owner)
    transaction, plan = _started(context, inputs, notices, active, preparation)
    try:
        commit = _write(transaction, plan, preparation, notices)
    except _FAILURES as exc:
        raise undo(transaction, exc, preparation.access) from exc
    except KeyboardInterrupt as exc:
        raise PreparationError(1, (f"the snapshot {transaction.identifier} was interrupted and is not finished; {messages.RECOVER}",)) from exc
    notices += transaction.leave()
    return CommittedSnapshot(transaction.record, commit, parse_document(plan.document).title)


@dataclass(frozen=True)
class SnapshotCommand:
    """The `snapshot` handler."""

    ports: SnapshotPorts = field(default_factory=SnapshotPorts)

    def __call__(self, context: InvocationContext) -> OperationResult:
        """Make the next snapshot, and end with its outcome."""
        notices: list[str] = []
        try:
            snapshot = run(context, partial(collect, context, self.ports.ask), notices, ports=self.ports)
        except _FAILURES as exc:
            return failure("snapshot", notices, exc)
        return OperationResult(diagnostics=(*notices, snapshot.outcome))


def from_build(context: InvocationContext, level: str | None) -> InvocationContext:
    """Return the invocation `snapshot` would have had for the words `snap [level]` of a build."""
    return replace(context, operation=() if level is None else (level,))


# eof
