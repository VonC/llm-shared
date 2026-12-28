"""The shared managed-file transition: evidence, ordered writes, read-back and restoration.

Step 4 of v0.14.0 version-sources built this mechanism inside the version
transition. Step 2 of v0.14.0 changelog-management extracts it (design
decision Q23): one code path for every domain, extended from replacement to
creation and deletion. A domain plans its `PlannedWrite` set in its own order
and calls `apply_writes` under the operation lock with a `TransitionCall`: the
prepared artifact home, its `ManagedDomain` (evidence prefix and messages),
the owner, the target and the ports. `apply_writes` first requires exactly one
capture per write, holding the bytes or absence the write was planned from,
then allocates the evidence directory and records a copy of every existing
captured file, the absence of each file to create and a `writing` manifest.
For each write in order it then compares the path with its captured bytes or
absence just before touching it, so another writer's file stops the run and
keeps its content, and creates, replaces or deletes it through item 1's
managed-write boundary; a creation publishes only while the path is still
absent, so a file appearing after the comparison also keeps its content. It
reads every
path back in one fresh view, requiring the planned bytes or the absence, runs
the domain's verification over that same view, and durably marks the evidence
`complete`: the completion boundary (design decision Q28).

Before that boundary, any failure restores the written paths in reverse
order, writing back the original of a replaced or deleted file and removing a
created one, each only while it still holds what this transition wrote: a file
someone changed since, or a path that now leads elsewhere, is left alone (Step
2 of v0.14.0 build-release-lifecycle; the later `RestoreHandle` is unchanged).
The paths are then verified in a fresh view: status 1 with the domain's
restored message when every path is back, status 3 otherwise, naming each
unrestored path with its retained copy or as a file this transition created,
the manifest then marked `restoration-incomplete`. After the boundary, a
standalone call deletes its evidence, a failure there giving status 1 with the
domain's applied message, while a lifecycle call keeps it `complete` and
returns a `RestoreHandle` that reapplies the same restoration later.

`check_leftover` is every standalone writer's check under the lock (design
decision Q31): it lists the evidence of both prefixes once, removes completed
standalone residue with a notice, and stops with status 2 on `writing`,
`restoration-incomplete` or unreadable evidence of either domain and on
evidence another lifecycle transaction owns, unless the caller names that
transaction as finished: its evidence then stays in place. The diagnostic names
the directory, its owner and state, each path of its write set with its action
and, for `restoration-incomplete`, each path still unrestored with its retained
copy; an unreadable manifest is reported with the files its directory holds.
`TransitionPorts`, `TransitionOutcome`, `TransitionError` and
`LifecycleOwnership` moved here from `version_transition`, which re-exports
them.
"""

from __future__ import annotations

import contextlib
import os
from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum
from types import MappingProxyType
from typing import TYPE_CHECKING, Protocol

from tools.release_workflow.managed_evidence import (
    STANDALONE,
    Capture,
    EvidenceError,
    EvidenceKind,
    EvidenceManifest,
    EvidenceState,
    FileAction,
    allocate,
    content_digest,
    evidence_files,
    file_digest,
    find_all_evidence,
    remove_managed,
    write_evidence,
)
from tools.release_workflow.managed_files import (
    DestinationExistsError,
    ManagedWriteError,
    authorize_write,
    create_bytes,
    replace_bytes,
)
from tools.release_workflow.managed_restoration import FileState, put_back
from tools.release_workflow.operation_lock import OperationLock
from tools.release_workflow.sources.model import FileView
from tools.release_workflow.windows_process import process_state

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping, Sequence
    from pathlib import Path

    from tools.release_workflow.artifacts import ArtifactDeclaration, PreparedArtifacts
    from tools.release_workflow.managed_evidence import (
        Captured,
        EvidenceDirectory,
        EvidenceDomain,
        EvidenceEntry,
        EvidenceFile,
    )
    from tools.release_workflow.managed_files import ManagedTarget
    from tools.release_workflow.paths import ProjectIdentity
    from tools.release_workflow.windows_process import ProcessIdentity, ProcessState


class TransitionOutcome(StrEnum):
    """The five results a transition reports, each with its public status."""

    APPLIED = "applied"
    UNCHANGED = "unchanged"
    RESTORED = "restored"
    RESTORATION_INCOMPLETE = "restoration incomplete"
    APPLIED_CLEANUP_FAILED = "applied with cleanup failed"

    @property
    def status(self) -> int:
        """Return 0 for applied or unchanged, 3 for an incomplete restoration, 1 otherwise."""
        return _STATUSES[self]

    @property
    def applied(self) -> bool:
        """Tell whether the planned writes are in place."""
        return self in (TransitionOutcome.APPLIED, TransitionOutcome.APPLIED_CLEANUP_FAILED)


_STATUSES = {
    TransitionOutcome.APPLIED: 0, TransitionOutcome.UNCHANGED: 0, TransitionOutcome.RESTORED: 1,
    TransitionOutcome.RESTORATION_INCOMPLETE: 3, TransitionOutcome.APPLIED_CLEANUP_FAILED: 1,
}


class TransitionError(ValueError):
    """A transition that stops before writing a project file, with its public status."""

    def __init__(self, message: str, *, exit_code: int) -> None:
        """Keep the status for the handler that renders the failure."""
        self.exit_code = exit_code
        super().__init__(message)


class TransitionLock(Protocol):
    """The operation lock as a standalone transition uses it."""

    def acquire(self) -> TransitionLock:
        """Take the lock or fail with `OperationLockError`."""
        ...

    def release(self) -> None:
        """Release the lock or fail with `OperationLockError`."""

    def verify_held(self, declaration: ArtifactDeclaration) -> PreparedArtifacts:
        """Prove the lock is held for this artifact home, or fail with `OperationLockError`."""
        ...


class LockFactory(Protocol):
    """Build a lock for prepared artifacts with an explicit process probe."""

    def __call__(self, artifacts: PreparedArtifacts, *, probe: Callable[[ProcessIdentity], ProcessState]) -> TransitionLock:
        """Return an unacquired lock."""
        ...


def _local_now() -> datetime:
    """Return the local time with its offset."""
    return datetime.now(UTC).astimezone()


@dataclass(frozen=True)
class TransitionPorts:
    """Every side effect of a transition, with its production default."""

    replace: Callable[[ManagedTarget, bytes], None] = replace_bytes
    remove: Callable[[ManagedTarget], None] = remove_managed
    lock_factory: LockFactory = OperationLock
    probe: Callable[[ProcessIdentity], ProcessState] = process_state
    clock: Callable[[], datetime] = _local_now
    pid: Callable[[], int] = os.getpid
    view: Callable[[], FileView] = FileView
    create: Callable[[ManagedTarget, bytes], None] = create_bytes


DEFAULT_PORTS = TransitionPorts()
_CHANGED = "it changed since this transition wrote it and keeps that content"
_REDIRECTED = "its path no longer leads where this transition wrote it"
_NOTHING_LEFT: Mapping[Path, str] = MappingProxyType({})


@dataclass(frozen=True)
class LifecycleOwnership:
    """The held operation lock and transaction identity a lifecycle caller supplies."""

    lock: OperationLock
    transaction: str


@dataclass(frozen=True)
class ManagedDomain:
    """What a domain gives the shared transition: its evidence domain and its two result messages.

    `restored` receives the number of restored paths as `{count}`; `applied`
    opens the diagnostic of a cleanup or release failure after the completion
    boundary, stating that the domain's files are written.
    """

    evidence: EvidenceDomain
    restored: str
    applied: str


@dataclass(frozen=True)
class PlannedWrite:
    """One path of a write set: its action, its captured bytes or absence and its new bytes or absence."""

    path: Path
    action: FileAction
    captured: bytes | None
    new: bytes | None

    def __post_init__(self) -> None:
        """Refuse bytes that contradict the action: a create has only new bytes, a delete only captured ones."""
        shape = (self.captured is not None, self.new is not None)
        expected = {FileAction.CREATE: (False, True), FileAction.REPLACE: (True, True), FileAction.DELETE: (True, False)}[self.action]
        if shape != expected or self.captured == self.new:
            msg = f"{self.path}: inconsistent {self.action} write (captured {_presence(self.captured)}, new {_presence(self.new)})"
            raise ValueError(msg)


def _presence(content: bytes | None) -> str:
    """Name a side of a write: absent or present."""
    return "absent" if content is None else "present"


@dataclass(frozen=True)
class TransitionCall:
    """One call of the shared transition: the prepared artifact home, the domain, the owner, the target and the ports."""

    prepared: PreparedArtifacts
    domain: ManagedDomain
    owner: str
    target: str
    ports: TransitionPorts = DEFAULT_PORTS

    @property
    def project(self) -> ProjectIdentity:
        """Return the project whose files the call writes."""
        return self.prepared.project

    @property
    def standalone(self) -> bool:
        """Tell whether this call owns its lock and its evidence."""
        return self.owner == STANDALONE


@dataclass(frozen=True)
class _Written:
    """A written path and what it held just before: its bytes, or `None` for a created file."""

    write: PlannedWrite
    before: bytes | None
    target: ManagedTarget


def add_problem(outcome: TransitionOutcome, diagnostics: tuple[str, ...], problem: str, applied: str) -> tuple[TransitionOutcome, tuple[str, ...]]:
    """Add a cleanup or release failure; applied writes stay applied, with status 1, under the domain's applied message."""
    if outcome.applied:
        return TransitionOutcome.APPLIED_CLEANUP_FAILED, (*diagnostics, f"{applied}; {problem}")
    return outcome, (*diagnostics, problem)


@dataclass(frozen=True)
class RestoreHandle:
    """The later in-process restoration of a completed lifecycle transition, over whatever the paths then hold.

    It does not compare first, so a caller can go back past its own later
    transitions. A restoration that must respect someone else's edit, or that
    runs in another process, uses `managed_restoration`.
    """

    call: TransitionCall
    evidence: EvidenceDirectory
    written: tuple[_Written, ...]

    def restore(self) -> ManagedResult:
        """Put every written path back and verify it; the evidence stays for item 5."""
        for item in reversed(self.written):
            _overwrite(self.call, item)
        return _restored(self.call, self.evidence, self.written, ())

    def discard(self) -> None:
        """Delete the transaction's evidence once item 5 no longer needs it."""
        self.evidence.delete(self.call.ports.remove)


@dataclass(frozen=True)
class ManagedResult:
    """The outcome, the diagnostics and, for a lifecycle call, the restore handle."""

    outcome: TransitionOutcome
    diagnostics: tuple[str, ...] = ()
    restore: RestoreHandle | None = None

    @property
    def status(self) -> int:
        """Return the public status of the outcome."""
        return self.outcome.status

    def with_problem(self, problem: str, applied: str) -> ManagedResult:
        """Add a cleanup or release failure, as `add_problem` does."""
        outcome, diagnostics = add_problem(self.outcome, self.diagnostics, problem, applied)
        return ManagedResult(outcome, diagnostics, self.restore)


def apply_writes(call: TransitionCall, writes: Sequence[PlannedWrite], *, verify: Callable[[FileView], None],
                 captures: Sequence[Captured] | None = None) -> ManagedResult:
    """Write evidence, then each planned write in order, read back, verify and mark complete; restore on failure.

    `captures` lists the files the evidence records, in their recorded order:
    the writes themselves by default. The version domain records every
    participating file it captured, changed or not, as item 2 did. A write set
    or captures that would leave a path without its recorded original raise
    `ValueError` before any evidence; evidence that cannot be written raises
    `EvidenceError` before any project write.
    """
    recorded = _recorded(writes, captures)
    ports = call.ports
    now = ports.clock()
    directory = allocate(call.prepared, now, ports.pid(), domain=call.domain.evidence)
    files = evidence_files(call.project.root, recorded, {write.path: write.action for write in writes})
    evidence = write_evidence(directory, EvidenceManifest.of(call.owner, call.target, now, files), recorded, replace=ports.replace, remove=ports.remove)
    written: list[_Written] = []
    try:
        _write(call, writes, written)
        _read_back(call, writes, verify)
        evidence = evidence.mark(EvidenceState.COMPLETE, ports.replace)
    except (ValueError, OSError) as exc:
        left = {item.write.path: reason for item in reversed(written) if (reason := _put_back(call, item)) is not None}
        return _restored(call, evidence, tuple(written), (str(exc),), left)
    if not call.standalone:
        return ManagedResult(TransitionOutcome.APPLIED, (), RestoreHandle(call, evidence, tuple(written)))
    try:
        evidence.delete(ports.remove)
    except EvidenceError as exc:
        return ManagedResult(TransitionOutcome.APPLIED).with_problem(f"cleanup failed: {exc}", call.domain.applied)
    return ManagedResult(TransitionOutcome.APPLIED)


def _recorded(writes: Sequence[PlannedWrite], captures: Sequence[Captured] | None) -> Sequence[Captured]:
    """Return the captures to record, refusing any write without exactly one capture holding its captured bytes.

    Each write's original then has its copy in the evidence, so a failed
    restoration can always name it (code review, step 2 round 1). The captures
    keep their order, files the domain records without writing them included.
    """
    recorded = tuple(Capture(write.path, write.captured) for write in writes) if captures is None else tuple(captures)
    originals = {capture.path: capture.original for capture in recorded}
    if len(originals) != len(recorded) or len({write.path for write in writes}) != len(writes):
        msg = "a path appears twice in the write set or in its captures"
        raise ValueError(msg)
    for write in writes:
        if write.path not in originals or originals[write.path] != write.captured:
            msg = f"{write.path}: no capture holds the bytes or absence its write was planned from"
            raise ValueError(msg)
    return recorded


def _write(call: TransitionCall, writes: Sequence[PlannedWrite], written: list[_Written]) -> None:
    """Create, replace or delete each path after checking that it still holds its captured bytes or absence."""
    view = call.ports.view()
    for write in writes:
        current = view.read(write.path)
        if current != write.captured:
            raise ManagedWriteError(_collision(write))
        try:
            target = _publish(call, write)
        except DestinationExistsError as exc:
            raise ManagedWriteError(_collision(write)) from exc
        except (ManagedWriteError, OSError) as exc:
            msg = f"{'deleting' if write.new is None else 'writing'} {write.path} failed: {exc}"
            raise ManagedWriteError(msg) from exc
        written.append(_Written(write, current, target))


def _collision(write: PlannedWrite) -> str:
    """Describe another writer's file found where a write expected its captured bytes or absence."""
    change = "changed since it was captured" if write.captured is not None else "appeared since it was captured as absent"
    return f"{write.path} {change}; it keeps the other writer's content"


def _publish(call: TransitionCall, write: PlannedWrite) -> ManagedTarget:
    """Delete, create only while still absent, or replace one path through the managed-write boundary; return where it wrote."""
    target = authorize_write(call.project, write.path)
    if write.new is None:
        call.ports.remove(target)
    elif write.captured is None:
        call.ports.create(target, write.new)
    else:
        call.ports.replace(target, write.new)
    return target


def _read_back(call: TransitionCall, writes: Sequence[PlannedWrite], verify: Callable[[FileView], None]) -> None:
    """Read every path in one fresh view: each holds its planned bytes or is absent; the domain then verifies that view."""
    view = call.ports.view()
    for write in writes:
        if view.read(write.path) != write.new:
            expected = "exists, expected absent" if write.new is None else "does not hold its planned bytes"
            msg = f"verification failed: {write.path} {expected}"
            raise ManagedWriteError(msg)
    verify(view)


def _holds(view: FileView, path: Path, content: bytes | None) -> bool:
    """Tell whether a path reads back as the given bytes or absence; an unreadable path does not."""
    try:
        return view.read(path) == content
    except OSError:
        return False


def _overwrite(call: TransitionCall, item: _Written) -> None:
    """Write back the original of a replaced or deleted file, or remove a created one; a failure is checked afterwards."""
    with contextlib.suppress(ManagedWriteError, OSError):
        target = authorize_write(call.project, item.write.path)
        if item.before is None:
            call.ports.remove(target)
        else:
            call.ports.replace(target, item.before)


def _put_back(call: TransitionCall, item: _Written) -> str | None:
    """Put one path back while it is the file this transition wrote; say why it was left alone, `None` otherwise.

    A failed write is found by the verification that follows.
    """
    try:
        item.target.revalidate()
    except (ManagedWriteError, OSError):
        return _REDIRECTED
    try:
        state = put_back(item.target, written=content_digest(item.write.new), original=item.before, ports=call.ports)
    except DestinationExistsError:
        return _CHANGED
    except (ManagedWriteError, OSError):
        return None
    return _CHANGED if state is FileState.OTHER else None


def _unrestored(call: TransitionCall, evidence: EvidenceDirectory, items: Sequence[_Written], left: Mapping[Path, str]) -> tuple[str, ...]:
    """Name each unrestored path with its retained copy, or as a file this transition created; one lookup per path.

    `left` gives the reason of each path left alone.

    A path written over existing bytes always has a copy: the write compared
    those bytes with the captured ones, which `_recorded` requires the
    evidence to copy. The copies are keyed by path, as `_recorded` matches a
    write with its capture, so a Windows capture spelled `CHANGELOG.md` still
    names the copy of a write spelled `changelog.md` (code review, step 2
    round 2).
    """
    root = call.project.root
    copies = {root / item.path: item.copy for item in evidence.manifest.files if item.copy is not None}
    problems: list[str] = []
    for item in items:
        path = item.write.path
        since = f"; {left[path]}" if path in left else ""
        if item.before is None:
            problems.append(f"{path} was created by this transition and {'was not' if since else 'could not be'} removed{since}")
        else:
            problems.append(f"{path} was not restored; its original is retained at {evidence.path / copies[path]}{since}")
    return tuple(problems)


def _restored(call: TransitionCall, evidence: EvidenceDirectory, written: tuple[_Written, ...], diagnostics: tuple[str, ...],
              left: Mapping[Path, str] = _NOTHING_LEFT) -> ManagedResult:
    """Verify that every written path is back, then delete or keep the evidence; a path in `left`, left alone, is never back."""
    view = call.ports.view()
    unrestored = [item for item in written if item.write.path in left or not _holds(view, item.write.path, item.before)]
    if not unrestored:
        restored = ManagedResult(TransitionOutcome.RESTORED, (*diagnostics, call.domain.restored.format(count=len(written))))
        try:
            if call.standalone:
                evidence.delete(call.ports.remove)
        except EvidenceError as exc:
            return restored.with_problem(f"the restored evidence {evidence.path} could not be deleted: {exc}; inspect it and remove it",
                                         call.domain.applied)
        return restored
    incomplete = ManagedResult(TransitionOutcome.RESTORATION_INCOMPLETE, (*diagnostics, *_unrestored(call, evidence, unrestored, left)))
    try:
        evidence.mark(EvidenceState.RESTORATION_INCOMPLETE, call.ports.replace)
    except EvidenceError as exc:
        return incomplete.with_problem(f"the evidence manifest still says writing: {exc}", call.domain.applied)
    return incomplete


def check_leftover(declaration: ArtifactDeclaration, owner: str, ports: TransitionPorts, *,
                   finished: frozenset[str] = frozenset()) -> tuple[str, ...]:
    """Remove completed standalone residue of either domain with a notice; stop on any other evidence this owner does not hold.

    `finished` names the lifecycle transactions a readable record proves
    finished: their evidence stays in place, for their own cleanup, without
    stopping this writer. Any other transaction, pending or unknown, stops it.
    """
    passing = finished | {owner}
    notices: list[str] = []
    for entry in find_all_evidence(declaration):
        kind = entry.kind
        if kind is EvidenceKind.RESIDUE:
            entry.delete(declaration.project, ports.remove)
            notices.append(f"removed {kind} {entry.path}")
        elif kind is not EvidenceKind.LIFECYCLE or entry.owner not in passing:
            raise TransitionError(_stopping(declaration.project, entry), exit_code=2)
    return tuple(notices)


def _stopping(project: ProjectIdentity, entry: EvidenceEntry) -> str:
    """Describe evidence that stops a writer: its kind, owner and state, then its write set or the files it holds."""
    manifest = entry.manifest
    if manifest is None:
        held = "the directory cannot be listed" if entry.held is None else f"the directory holds {', '.join(entry.held)}"
        recorded, details = "", f"its write set cannot be listed; {held}"
    else:
        listed = ", ".join(f"{item.path} ({item.action})" for item in manifest.files) or "none"
        recorded, details = f" (owner {manifest.owner}, state {manifest.state})", f"write set: {listed}{_still_unrestored(project, entry.path, manifest)}"
    return (f"{entry.path}: {entry.kind} {entry.domain.name}-transition evidence{recorded} stops this transition; {details}; "
            "inspect it, restore what is needed and remove it")


def _still_unrestored(project: ProjectIdentity, directory: Path, manifest: EvidenceManifest) -> str:
    """For `restoration-incomplete` evidence, name each path not back to its original, with its retained copy."""
    if manifest.state is not EvidenceState.RESTORATION_INCOMPLETE:
        return ""
    paths = [f"{item.path} ({_retained(directory, item)})" for item in manifest.files if not _is_original(project, item)]
    return f"; still unrestored: {', '.join(paths) or 'none'}"


def _retained(directory: Path, item: EvidenceFile) -> str:
    """Say where the original of a path is kept, or that the path did not exist."""
    return "absent before the transition" if item.copy is None else f"original retained at {directory / item.copy}"


def _is_original(project: ProjectIdentity, item: EvidenceFile) -> bool:
    """Tell whether a recorded path holds its original bytes or absence again; one that cannot be read does not."""
    try:
        current = file_digest(authorize_write(project, item.path))
    except (ManagedWriteError, OSError):
        return False
    return current == (item.sha256 if item.exists else None)


# eof
