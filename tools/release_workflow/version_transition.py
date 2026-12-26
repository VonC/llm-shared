"""The recoverable version transition behind `versions set` and item 5.

Step 4 of v0.14.0 version-sources. A standalone call first plans without any
side effect, so a well-formed target that fails source validation (status 2)
leaves no artifact home, lock record or evidence. It then prepares the
artifact home and takes the operation lock (a held lock: status 1). Under the
lock it removes completed standalone residue with a warning and stops, with
status 2, on interrupted, unreadable or another transaction's evidence, even
when nothing would change. It plans again in a fresh view; only this plan is
authoritative, and an empty one reports `unchanged`. Otherwise it writes
recovery evidence (a failure there: status 1, no source written), compares
each file with its captured original just before replacing it, replaces the
files in path order with `version.txt` last, verifies every source in a fresh
view and durably marks the evidence `complete`. Before that marker any failure
restores the replaced files and verifies them: status 1 when every file is
back, status 3 with each unrestored source and its retained copy otherwise.
After it, a failed cleanup or lock release keeps the new versions and only
adds a diagnostic. The outcome is fixed before cleanup and release run, except
that an `unchanged` run whose lock release fails stops with status 1: its lock
record remains, so it cannot report success (code review, step 4 round 1).

A lifecycle caller (design decision Q07) supplies its held lock and its
transaction identity: the lock is verified before any read and is neither
acquired nor released, the evidence is owned by the transaction and kept
`complete`, and a restore handle reapplies the same restoration later. Every
side effect goes through the injected `TransitionPorts` (plan decision Q07),
which also opens each phase's file view.

Step 2 of v0.14.0 changelog-management moves the evidence, the compared
writes, the read-back, the completion marker and the restoration to
`managed_transition`, shared with the changelog domain (design decision Q23).
This module keeps what is the version domain's own: the plan, the order of
its edits (path order, `version.txt` last), its evidence prefix, its messages
and its source verification, which runs over the shared read-back view after
every file is read back with its planned bytes. The evidence still records
every participating file captured, changed or not, so a version manifest is
unchanged. `TransitionPorts`, `TransitionOutcome`, `TransitionError`,
`LifecycleOwnership`, `TransitionLock`, `LockFactory` and `DEFAULT_PORTS` are
re-exported unchanged; `RestoreHandle` wraps the shared handle so its
`restore` still returns a `TransitionResult`. The evidence check under the lock
now looks for both prefixes (design decision Q31): `writing`,
`restoration-incomplete` or unreadable changelog evidence, and changelog
evidence another lifecycle transaction owns, stop `versions set` with status
2, and completed standalone changelog residue is removed with a notice.

Step 6 of v0.14.0 build-release-lifecycle: a standalone call is admitted under
its lock before that check, so a pending release or snapshot stops it with
status 2 even after a crash freed the lock. The kept evidence of a finished
transaction stops neither a standalone call nor a later release.

Step 9 of that effort adds `apply_version_plan` for a caller that recorded its
plan first: the sources read again under the lock must still give that very
plan, or nothing is written.

Step 12 adds `ReplacedText`: a snapshot may give `version.txt` a new title and
new notes. They are part of the plan, so the token and the text change in one
owned write, or not at all.
"""

from __future__ import annotations

import contextlib
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING

from tools.release_workflow.artifacts import prepare_artifacts
from tools.release_workflow.lifecycle.admission import admit_writer, finished_owners
from tools.release_workflow.managed_evidence import (
    STANDALONE,
    VERSION_DOMAIN,
    FileAction,
)
from tools.release_workflow.managed_transition import (
    DEFAULT_PORTS,
    LifecycleOwnership,
    LockFactory,
    ManagedDomain,
    PlannedWrite,
    TransitionCall,
    TransitionError,
    TransitionLock,
    TransitionOutcome,
    TransitionPorts,
    add_problem,
    apply_writes,
    check_leftover,
)
from tools.release_workflow.operation_lock import OperationLockError
from tools.release_workflow.sources import anchor
from tools.release_workflow.sources.detection import detect, plan_edits
from tools.release_workflow.sources.model import FileView, Plan, SourceError

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

    from tools.release_workflow import managed_transition
    from tools.release_workflow.managed_evidence import EvidenceDirectory
    from tools.release_workflow.sources.model import (
        Claim,
        FileCapture,
        FileEdit,
        LocatedSource,
        SourceChange,
        VersionInputs,
        VersionToken,
        VisibleRecord,
    )

__all__ = [
    "DEFAULT_PORTS",
    "LifecycleOwnership",
    "LockFactory",
    "ReplacedText",
    "RestoreHandle",
    "TransitionError",
    "TransitionLock",
    "TransitionOutcome",
    "TransitionPorts",
    "TransitionResult",
    "apply_version_plan",
    "plan_transition",
    "set_versions",
]

_DOMAIN = ManagedDomain(VERSION_DOMAIN, restored="every replaced source was restored and verified ({count} files); no version changed",
                        applied="the new versions are applied")


@dataclass(frozen=True)
class RestoreHandle:
    """Item 5's later restoration of a lifecycle version transition, reporting a `TransitionResult` as item 2 did.

    It wraps the shared handle (code review, step 2 round 1): `restore`
    returns the version result, with no changed field, and the evidence stays
    for item 5 until `discard`.
    """

    handle: managed_transition.RestoreHandle

    @property
    def evidence(self) -> EvidenceDirectory:
        """Return the kept evidence directory of the transaction."""
        return self.handle.evidence

    def restore(self) -> TransitionResult:
        """Restore every replaced source and verify it; the evidence stays for item 5."""
        result = self.handle.restore()
        return TransitionResult(result.outcome, (), result.diagnostics)

    def discard(self) -> None:
        """Delete the transaction's evidence once item 5 no longer needs it."""
        self.handle.discard()


@dataclass(frozen=True)
class TransitionResult:
    """The outcome, the changed fields, diagnostics and, for a lifecycle call, the restore handle."""

    outcome: TransitionOutcome
    changes: tuple[SourceChange, ...] = ()
    diagnostics: tuple[str, ...] = ()
    restore: RestoreHandle | None = None

    @property
    def status(self) -> int:
        """Return the public status of the outcome."""
        return self.outcome.status


@dataclass(frozen=True)
class ReplacedText:
    """What follows the version token in `version.txt`: a new title, new note lines, or both; `None` keeps what the file holds."""

    title: str | None = None
    notes: tuple[str, ...] | None = None

    def apply(self, content: bytes) -> bytes:
        """Return the document with this text; its token, its byte-order mark and its line ending stay."""
        document = anchor.parse_document(content)
        text = content[len(document.bom):].decode("utf-8")
        first, newline, _ = text.partition("\n")
        ending = "\r\n" if newline and first.endswith("\r") else "\n"
        line = first.removesuffix("\r") if newline else first
        head = line if self.title is None else f"{document.token} -- {self.title}"
        tail = text[len(line):] if self.notes is None else "".join((ending, *(f"{note}{ending}" for note in self.notes)))
        return document.bom + f"{head}{tail}".encode()


def plan_transition(inputs: VersionInputs, target: VersionToken, view: FileView | None = None, text: ReplacedText | None = None) -> Plan:
    """Detect every participating source and plan the edits, `version.txt` with its new text if any, without any side effect."""
    inventory = detect(inputs, FileView() if view is None else view)
    edits = plan_edits(inventory, target)
    if text is not None:
        if not any(map(_of_anchor, edits)):
            msg = f"a new title or new notes need a new version, and version.txt already holds {target}"
            raise TransitionError(msg, exit_code=2)
        edits = tuple(replace(edit, new=text.apply(edit.new)) if _of_anchor(edit) else edit for edit in edits)
    return Plan(target, inventory, edits)


def set_versions(inputs: VersionInputs, target: VersionToken, *, lifecycle: LifecycleOwnership | None = None,
                 ports: TransitionPorts = DEFAULT_PORTS, text: ReplacedText | None = None) -> TransitionResult:
    """Run one transition, standalone under its own lock or inside a lifecycle caller's lock; `text` goes into the same write."""

    def plan(view: FileView) -> Plan:
        return plan_transition(inputs, target, view, text)

    if lifecycle is not None:
        return _transition(inputs, _owned_call(inputs, target, lifecycle, ports), finished_owners(inputs), plan)
    plan(ports.view())
    prepared = prepare_artifacts(inputs.artifacts, inputs.git)
    try:
        lock = ports.lock_factory(prepared, probe=ports.probe).acquire()
    except OperationLockError as exc:
        msg = f"another operation holds this project: {exc}"
        raise TransitionError(msg, exit_code=1) from exc
    try:
        finished = admit_writer(inputs, lock, probe=ports.probe)
        result = _transition(inputs, TransitionCall(prepared, _DOMAIN, STANDALONE, str(target), ports), finished, plan)
    except BaseException:
        with contextlib.suppress(OperationLockError):
            lock.release()
        raise
    try:
        lock.release()
    except OperationLockError as exc:
        problem = f"releasing the operation lock failed and its record remains until this process ends: {exc}"
        if result.outcome is TransitionOutcome.UNCHANGED:
            msg = f"no source changed; {problem}"
            raise TransitionError(msg, exit_code=1) from exc
        outcome, diagnostics = add_problem(result.outcome, result.diagnostics, problem, _DOMAIN.applied)
        return TransitionResult(outcome, result.changes, diagnostics, result.restore)
    return result


def apply_version_plan(inputs: VersionInputs, plan: Plan, *, lifecycle: LifecycleOwnership,
                       ports: TransitionPorts = DEFAULT_PORTS, text: ReplacedText | None = None) -> TransitionResult:
    """Apply the plan a lifecycle caller recorded with this text, and nothing else, inside its lock.

    The sources are read again first. One that appeared, disappeared or changed
    since the plan stops the call before any evidence or write, so the files
    written are always those the caller owns.

    Raises:
        TransitionError: The transaction has no own identity (2), the lock is not held for this project (1),
            leftover evidence stops the write (2), or the sources are no longer those of the plan (1).
    """
    return _transition(inputs, _owned_call(inputs, plan.target, lifecycle, ports), finished_owners(inputs),
                       lambda view: _still_planned(inputs, plan, view, text))


def _owned_call(inputs: VersionInputs, target: VersionToken, lifecycle: LifecycleOwnership, ports: TransitionPorts) -> TransitionCall:
    """Describe a call inside a lifecycle caller's lock, which must be held for this project."""
    owner = _transaction(lifecycle)
    try:
        prepared = lifecycle.lock.verify_held(inputs.artifacts)
    except OperationLockError as exc:
        msg = f"the lifecycle lock cannot be used for this project: {exc}"
        raise TransitionError(msg, exit_code=1) from exc
    return TransitionCall(prepared, _DOMAIN, owner, str(target), ports)


def _facts(plan: Plan) -> set[LocatedSource | VisibleRecord | Claim | FileCapture]:
    """Gather all a plan knows of its files, those that take no part included."""
    inventory = plan.inventory
    return {*inventory.sources, *inventory.visible, *inventory.claims, *inventory.captures}


def _still_planned(inputs: VersionInputs, locked: Plan, view: FileView, text: ReplacedText | None) -> Plan:
    """Read the sources again, and refuse any that is not what the locked plan holds, naming it."""
    try:
        plan = plan_transition(inputs, locked.target, view, text)
    except (ValueError, OSError) as exc:
        msg = f"the version sources changed since they were planned: {exc}"
        raise TransitionError(msg, exit_code=1) from exc
    if plan != locked:
        changed = {fact.path for fact in _facts(locked) ^ _facts(plan)}
        # Equal sources and another plan leave the text alone as the difference.
        named = ", ".join(sorted(map(str, changed))) or "the plan holds another text for version.txt"
        msg = f"the version sources changed since they were planned: {named}"
        raise TransitionError(msg, exit_code=1)
    return plan


def _transaction(lifecycle: LifecycleOwnership) -> str:
    """Require a transaction identity distinct from standalone evidence."""
    if not lifecycle.transaction or lifecycle.transaction == STANDALONE:
        msg = f"a lifecycle transaction needs its own identity, not {lifecycle.transaction!r}"
        raise TransitionError(msg, exit_code=2)
    return lifecycle.transaction


def _transition(inputs: VersionInputs, call: TransitionCall, finished: frozenset[str], planned: Callable[[FileView], Plan]) -> TransitionResult:
    """Check the evidence of both domains, plan under the lock, then apply the ordered edits through the shared transition."""
    warnings = check_leftover(inputs.artifacts, call.owner, call.ports, finished=finished)
    plan = planned(call.ports.view())
    if not plan.edits:
        return TransitionResult(TransitionOutcome.UNCHANGED, (), warnings)
    edits = _ordered(plan.edits)
    writes = tuple(PlannedWrite(edit.capture.path, FileAction.REPLACE, edit.capture.original, edit.new) for edit in edits)

    def verify(view: FileView) -> None:
        _verify(inputs, plan.target, view)

    result = apply_writes(call, writes, verify=verify, captures=plan.inventory.captures)
    changes = tuple(change for edit in edits for change in edit.changes) if result.outcome.applied else ()
    restore = None if result.restore is None else RestoreHandle(result.restore)
    return TransitionResult(result.outcome, changes, (*warnings, *result.diagnostics), restore)


def _of_anchor(edit: FileEdit) -> bool:
    """Tell the edit of the project's `version.txt` from every other one."""
    return any(change.adapter == anchor.ADAPTER.name for change in edit.changes)


def _ordered(edits: Sequence[FileEdit]) -> list[FileEdit]:
    """Order the files by path, the anchor last, so it changes after every other source."""
    return sorted(edits, key=lambda edit: (_of_anchor(edit), str(edit.capture.path)))


def _verify(inputs: VersionInputs, target: VersionToken, view: FileView) -> None:
    """Read every participating source in the read-back view; each must hold its expected value."""
    for source in detect(inputs, view).sources:
        expected = source.form.expected(target)
        if source.value != expected:
            msg = f"verification failed: {source.path} {source.field} holds {source.value}, expected {expected}"
            raise SourceError(msg)


# eof
