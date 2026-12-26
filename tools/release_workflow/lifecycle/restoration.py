"""Undo what one transaction wrote, element by element, and nothing else.

Step 7 of v0.14.0 build-release-lifecycle (design section "Checked restoration
of the owned state"; decisions Q06, Q07 and Q22). A failed `pre`, a red gate and
`recover` all come here. Nothing needs the process that wrote: the record gives
what each element held and what the engine meant to write, the evidence gives
the original files.

`classify` compares every element before anything changes. The state of the
intent decides what a value means (`_decide`): a write never issued is never
undone, and a value that is neither the original nor the engine's own stops
everything when the engine did write there. The release tag has one rule more:
its creation must be confirmed, or the tag stays, since another process could
have created the same object.

`run` then undoes the tag, the branch, the files and the index entries, in that
order. Each step is an intent of the transaction and compares the element again
as it writes. The first failure stops the later steps. A new reading, never the
list of steps done, decides whether everything is back.

`completed` tells the one case where nothing is undone: the release's own valid
tag is in place. Step 11 shares it between `recover` and `post`.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from functools import partial
from typing import TYPE_CHECKING, Self

from tools.release_workflow.git_index import IndexChange, IndexUpdate
from tools.release_workflow.git_queries import GitQueries
from tools.release_workflow.git_refs import GitRefs
from tools.release_workflow.lifecycle import messages
from tools.release_workflow.lifecycle.record import (
    CHANGES,
    EVIDENCE_DOMAINS,
    Intent,
    IntentKind,
    IntentState,
    Outcome,
    State,
)
from tools.release_workflow.lifecycle.transaction import REFUSALS
from tools.release_workflow.managed_evidence import find_all_evidence
from tools.release_workflow.managed_restoration import (
    ExpectedFile,
    FileState,
    RestorationConflictError,
    plan_restoration,
    read_file,
    restore_file,
)
from tools.release_workflow.managed_transition import DEFAULT_PORTS
from tools.release_workflow.repository_mutex import repository_mutex

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping, Sequence
    from contextlib import AbstractContextManager
    from pathlib import Path

    from tools.release_workflow.artifacts import ArtifactDeclaration
    from tools.release_workflow.git import GitExecutionContext
    from tools.release_workflow.git_index import IndexEntry
    from tools.release_workflow.lifecycle.record import OwnedPath, TransactionRecord
    from tools.release_workflow.lifecycle.transaction import Transaction
    from tools.release_workflow.managed_evidence import EvidenceEntry
    from tools.release_workflow.managed_restoration import (
        FileConflict,
        RestorationPorts,
        RestorationStep,
    )
    from tools.release_workflow.paths import ProjectIdentity

# The element all owned index entries share: they are written together, or not at all.
INDEX_ELEMENT = "index"
WRITTEN_STATES = frozenset({IntentState.POSSIBLY_APPLIED, IntentState.APPLIED})
_FOREIGN = "the engine never wrote it, so it is left as it is"
_UNEXPLAINED = "it holds what the engine meant to write, and the record says the engine never wrote it"
_CHANGED = "it changed since the engine wrote it"
_UNCONFIRMED = "the engine tried to create this exact tag and no result was recorded, so another process may have created it"
_FAILURES = (ValueError, OSError)


def branch_ref(record: TransactionRecord) -> str:
    """Return the full name of the transaction's branch."""
    return f"refs/heads/{record.original.branch}"


def tag_ref(record: TransactionRecord) -> str | None:
    """Return the full name of the release tag; a snapshot has none."""
    return None if record.target.tag is None else f"refs/tags/{record.target.tag}"


def completed(record: TransactionRecord, found: str | None) -> bool:
    """Tell whether the ref of the release tag holds the release's own valid tag; a state that may end validated has a green gate result."""
    tag = tag_ref(record)
    final = None if tag is None else record.intent(IntentKind.FINALIZATION, tag)
    return (final is not None and final.state in WRITTEN_STATES and found is not None and found == final.intended
            and State.VALIDATED in CHANGES[record.state])


@dataclass(frozen=True)
class RestorationView:
    """What one reading found outside the files themselves; `index_lock` is a lock file that exists."""

    project: ProjectIdentity
    head: str | None
    branch: str | None
    tag: str | None
    index: Mapping[str, IndexEntry | None]
    index_lock: Path | None
    evidence: tuple[EvidenceEntry, ...]


@dataclass(frozen=True)
class ProjectAccess:
    """The adapters a restoration reads and writes one project through."""

    declaration: ArtifactDeclaration
    refs: GitRefs
    queries: GitQueries
    index: IndexUpdate
    files: RestorationPorts = DEFAULT_PORTS
    mutex: Callable[[Path], AbstractContextManager[None]] = repository_mutex

    @classmethod
    def of(cls, declaration: ArtifactDeclaration, git: GitExecutionContext) -> Self:
        """Bind the production adapters to the root of a project."""
        root = declaration.project.root
        return cls(declaration, GitRefs(git, root), GitQueries(git, root), IndexUpdate(git, root))

    def observe(self, record: TransactionRecord) -> RestorationView:
        """Read the elements a transaction may have written, changing nothing.

        Raises:
            ValueError: Git refused a question.
            OSError: The artifact home cannot be listed.
        """
        project, tag = self.declaration.project, tag_ref(record)
        lock = project.git_dir / "index.lock"
        return RestorationView(
            project, self.queries.symbolic_head(), self.refs.read(branch_ref(record)), None if tag is None else self.refs.read(tag),
            self.queries.index_entries([owned.path for owned in record.paths]), lock if lock.exists() else None,
            tuple(entry for entry in find_all_evidence(self.declaration) if entry.owner == record.transaction))


@dataclass(frozen=True)
class Difference:
    """One element the restoration does not write: both values, the manual step, the retained copy, and why."""

    element: str
    expected: str
    found: str
    manual: str = ""
    retained: Path | None = None
    reason: str = _FOREIGN

    def __str__(self) -> str:
        """Name everything a person needs to decide."""
        kept = "" if self.retained is None else f"; its original is retained at {self.retained}"
        step = "" if not self.manual else f"; {self.manual}"
        return f"{self.element}: {self.reason} (expected {self.expected}, found {self.found}){kept}{step}"


@dataclass(frozen=True)
class RefStep:
    """The release tag to delete, or the branch to move back, while it still holds the engine's object."""

    ref: str
    written: str
    baseline: str | None

    @property
    def intent(self) -> Intent:
        """Return the write as the record holds it."""
        kind = IntentKind.RESTORE_TAG if self.baseline is None else IntentKind.RESTORE_BRANCH
        return Intent(kind, self.ref, self.written, self.baseline)

    def apply(self, access: ProjectAccess) -> None:
        """Compare and swap the ref."""
        if self.baseline is None:
            access.refs.delete(self.ref, self.written)
        else:
            access.refs.move(self.ref, self.baseline, self.written)

    def __str__(self) -> str:
        """Name the ref, its value and its original one."""
        return f"{self.ref}: still {self.written}, was {self.baseline or messages.ABSENT}"


@dataclass(frozen=True)
class FileStep:
    """One file to put back from the evidence."""

    step: RestorationStep

    @property
    def intent(self) -> Intent:
        """Return the write as the record holds it."""
        expected = self.step.expected
        return Intent(IntentKind.RESTORE_FILE, expected.path, expected.written, expected.baseline)

    def apply(self, access: ProjectAccess) -> None:
        """Compare the file and its copy again, then put it back."""
        restore_file(self.step, ports=access.files)

    def __str__(self) -> str:
        """Name the file and where its original is."""
        retained = self.step.retained
        original = "it did not exist before" if retained is None else f"its original is retained at {retained}"
        return f"{self.step.path}: still holds what the engine wrote; {original}"


@dataclass(frozen=True)
class IndexStep:
    """Every owned index entry to put back, in one update."""

    changes: tuple[IndexChange, ...]

    @property
    def intent(self) -> Intent:
        """Return the write as the record holds it; the owned paths give its values."""
        return Intent(IntentKind.RESTORE_INDEX, INDEX_ELEMENT)

    def apply(self, access: ProjectAccess) -> None:
        """Replace the entries under Git's own lock."""
        access.index.apply(self.changes)

    def __str__(self) -> str:
        """Name each entry and its original value."""
        entries = ", ".join(f"{change.path} (was {messages.shown_entry(change.intended)})" for change in self.changes)
        return f"index entries still as the engine wrote them: {entries}"


type RestoreStep = RefStep | FileStep | IndexStep


@dataclass(frozen=True)
class Assessment:
    """Every element classified: the steps in their order, what is at its baseline, what is not the engine's, and the conflicts.

    One conflict forbids every step. `restore` still names them, for the report.
    """

    restore: tuple[RestoreStep, ...]
    at_baseline: tuple[str, ...]
    foreign: tuple[Difference, ...]
    conflicts: tuple[Difference, ...]

    @property
    def settled(self) -> bool:
        """Tell whether nothing the engine wrote remains."""
        return not self.restore and not self.conflicts


def _decide(state: IntentState, value: FileState, *, tag: bool = False) -> str | None:
    """Read a value that is not the baseline against its intent: a reason to stop, or `None` to go on.

    Going on means to restore the engine's own value, or to leave alone another
    one the engine never wrote.
    """
    if state not in WRITTEN_STATES:
        return _UNEXPLAINED if value is FileState.WRITTEN else None
    if value is FileState.OTHER:
        return _CHANGED
    return _UNCONFIRMED if tag and state is IntentState.POSSIBLY_APPLIED else None


class _Assessor:
    """One pass over the elements of a record, each compared once."""

    def __init__(self, record: TransactionRecord, view: RestorationView) -> None:
        """Start with nothing classified, reading the intents once: a later one for the same element replaces the earlier."""
        self._record = record
        self._intents = {(intent.kind, intent.element): intent for intent in record.intents}
        self._view = view
        self._restore: list[RestoreStep] = []
        self._at_baseline: list[str] = []
        self._foreign: list[Difference] = []
        self._conflicts: list[Difference] = []

    def _state(self, kind: IntentKind, element: str) -> IntentState:
        """Return how far a write went; one the record does not plan was never attempted."""
        intent = self._intents.get((kind, element))
        return IntentState.UNATTEMPTED if intent is None else intent.state

    def _refuse(self, reason: str | None, difference: Difference) -> None:
        """Keep a difference as a conflict with its reason, or as somebody else's value, which needs no manual step."""
        if reason is None:
            self._foreign.append(replace(difference, manual=""))
        else:
            self._conflicts.append(replace(difference, reason=reason))

    def head(self) -> None:
        """Require HEAD on the branch of the transaction: the index and the files belong to what HEAD names."""
        branch = branch_ref(self._record)
        if self._view.head != branch:
            self._refuse("it is not attached to the branch of the transaction", Difference(
                "HEAD", branch, self._view.head or "a detached commit", messages.attach_head(self._record.original.branch)))
        if self._view.index_lock is not None:
            self._refuse("the Git index is locked, by a running Git command or by one that was stopped", Difference(
                "index lock", messages.ABSENT, str(self._view.index_lock), messages.free_index(self._view.index_lock)))

    def ref(self, kind: IntentKind, ref: str, found: str | None, baseline: str | None) -> None:
        """Classify the release tag or the branch."""
        if found == baseline:
            self._at_baseline.append(ref)
            return
        intent = self._intents.get((kind, ref))
        written = None if intent is None else intent.intended
        step = RefStep(ref, written, baseline) if written is not None and found == written else None
        reason = _decide(self._state(kind, ref), FileState.OTHER if step is None else FileState.WRITTEN, tag=kind is IntentKind.TAG)
        if reason is None and step is not None:
            self._restore.append(step)
        else:
            self._refuse(reason, _ref_difference(ref, written, baseline, found))

    def files(self) -> None:
        """Classify the files: against the evidence where their domain started, against the record alone elsewhere."""
        started: list[ExpectedFile] = []
        for owned in self._record.paths:
            file = expected_file(owned)
            if self._state(IntentKind.DOMAIN, owned.domain) in WRITTEN_STATES:
                started.append(file)
            else:
                self._untouched(file)
        baselines = {self._view.project.root / file.path: file.baseline for file in started}
        plan = plan_restoration(self._view.project, self._view.evidence, started)
        self._restore += [FileStep(step) for step in (*plan.steps, *plan.withheld)]
        self._at_baseline += [str(path) for path in plan.at_baseline]
        self._conflicts += [_file_conflict(conflict, baselines[conflict.path]) for conflict in plan.conflicts]

    def _untouched(self, file: ExpectedFile) -> None:
        """Classify a file whose domain never started: it is never written, whatever it holds."""
        path = self._view.project.root / file.path
        reading = read_file(self._view.project, file)
        if reading.state is FileState.BASELINE:
            self._at_baseline.append(str(path))
            return
        # A file that cannot be read may hold anything, the engine's own value included.
        reason = _decide(IntentState.UNATTEMPTED, reading.state) if reading.readable else "it cannot be read"
        self._refuse(reason, Difference(str(path), _shown(file.baseline), str(reading), messages.return_file(path, file.baseline, None)))

    def index(self) -> None:
        """Classify each owned index entry; those to put back make one step."""
        state = self._state(IntentKind.INDEX, INDEX_ELEMENT)
        changes: list[IndexChange] = []
        for owned in self._record.paths:
            found, element = self._view.index.get(owned.path), f"index entry of {owned.path}"
            if found == owned.baseline.index:
                self._at_baseline.append(element)
                continue
            value = FileState.WRITTEN if owned.planned.indexed and found == owned.planned.index else FileState.OTHER
            reason = _decide(state, value)
            if reason is None and value is FileState.WRITTEN:
                changes.append(IndexChange(owned.path, found, owned.baseline.index))
                continue
            wanted = owned.planned.index if state in WRITTEN_STATES else owned.baseline.index
            self._refuse(reason, Difference(element, messages.shown_entry(wanted), messages.shown_entry(found),
                                            messages.return_entry(owned.path, owned.baseline.index)))
        if changes:
            self._restore.append(IndexStep(tuple(changes)))

    def result(self) -> Assessment:
        """Return the finished classification."""
        return Assessment(tuple(self._restore), tuple(self._at_baseline), tuple(self._foreign), tuple(self._conflicts))


def _shown(digest: str | None) -> str:
    """Show a digest or an absence as the comparison of files does."""
    return messages.ABSENT if digest is None else f"SHA-256 {digest}"


def _ref_difference(ref: str, written: str | None, baseline: str | None, found: str | None) -> Difference:
    """Describe a ref the restoration does not write, with the command that brings back its original value."""
    manual = messages.free_tag(ref, found or "") if baseline is None else messages.return_branch(ref, baseline, found)
    return Difference(ref, written or baseline or messages.ABSENT, found or messages.ABSENT, manual)


def expected_file(owned: OwnedPath) -> ExpectedFile:
    """Describe one owned file to the managed restoration."""
    return ExpectedFile(owned.path, owned.physical or owned.path, EVIDENCE_DOMAINS[owned.domain], owned.baseline.sha256, owned.planned.sha256)


def _file_conflict(conflict: FileConflict, baseline: str | None) -> Difference:
    """Add the manual step to a file the restoration must not touch."""
    return Difference(str(conflict.path), conflict.expected, conflict.found,
                      messages.return_file(conflict.path, baseline, conflict.retained), conflict.retained, conflict.reason)


def classify(record: TransactionRecord, view: RestorationView) -> Assessment:
    """Compare every element of a transaction with its record and its evidence, changing nothing.

    The steps come in the order they run: tag, branch, files in the reverse of
    their write order, then the index entries.
    """
    assessor, tag = _Assessor(record, view), tag_ref(record)
    assessor.head()
    if tag is not None:
        assessor.ref(IntentKind.TAG, tag, view.tag, None)
    assessor.ref(IntentKind.BRANCH, branch_ref(record), view.branch, record.original.head)
    assessor.files()
    assessor.index()
    return assessor.result()


@dataclass(frozen=True)
class Restoration:
    """How a restoration ended: its outcome, the last reading when there is one, and what stopped it."""

    outcome: Outcome
    assessment: Assessment | None
    started: bool = True
    stops: tuple[str, ...] = ()

    def describe(self) -> tuple[str, ...]:
        """Name what stopped the restoration, each element that is not back, those that are, and the values left alone."""
        lines = [f"the restoration stopped: {stop}" for stop in self.stops]
        if not self.started:
            lines.append("the restoration did not start: nothing was changed, and each element below must be settled first")
        if self.assessment is not None:
            lines += [f"conflict: {conflict}" for conflict in self.assessment.conflicts]
            lines += [f"not restored: {step}" for step in self.assessment.restore]
            if self.outcome is Outcome.INCOMPLETE and self.assessment.at_baseline:
                lines.append(f"at its original value: {', '.join(self.assessment.at_baseline)}")
            lines += [f"left alone: {difference}" for difference in self.assessment.foreign]
        return tuple(lines)


def _undo(transaction: Transaction, steps: Sequence[RestoreStep], access: ProjectAccess) -> str | None:
    """Run the steps in order until one fails, and return that failure."""
    refs = [step for step in steps if isinstance(step, RefStep)]
    others = [step for step in steps if not isinstance(step, RefStep)]
    refusals = (*REFUSALS, RestorationConflictError)
    try:
        if transaction.record.state is not State.RESTORING:
            transaction.advance(State.RESTORING)
        if refs:
            with access.mutex(access.declaration.project.common_dir):
                for step in refs:
                    transaction.perform(step.intent, partial(step.apply, access), refusals=refusals)
        for step in others:
            transaction.perform(step.intent, partial(step.apply, access), refusals=refusals)
    except _FAILURES as exc:
        return str(exc)
    return None


def _advance(transaction: Transaction, state: State) -> str | None:
    """Record the last state, or return why the record still says otherwise."""
    try:
        transaction.advance(state)
    except _FAILURES as exc:
        return f"the record still says {transaction.record.state}: {exc}"
    return None


def run(transaction: Transaction, assessment: Assessment, access: ProjectAccess) -> Restoration:
    """Undo what `classify` found, then read everything again to decide the outcome.

    A failure never leaves this function as an error: once a restoration is
    due, it is either complete or incomplete, and the caller reports which.
    """
    if assessment.conflicts:
        stop = _advance(transaction, State.RESTORATION_INCOMPLETE)
        return Restoration(Outcome.INCOMPLETE, assessment, started=False, stops=() if stop is None else (stop,))
    stops = [_undo(transaction, assessment.restore, access)]
    final: Assessment | None = None
    try:
        final = classify(transaction.record, access.observe(transaction.record))
    except _FAILURES as exc:
        stops.append(f"the project cannot be read again, so nothing says that it is restored: {exc}")
    restored = final is not None and final.settled
    unrecorded = _advance(transaction, State.RESTORED if restored else State.RESTORATION_INCOMPLETE)
    outcome = Outcome.RESTORED if restored and unrecorded is None else Outcome.INCOMPLETE
    return Restoration(outcome, final, stops=tuple(stop for stop in (*stops, unrecorded) if stop is not None))


def restore(transaction: Transaction, access: ProjectAccess) -> Restoration:
    """Read the project and undo the transaction, for a caller that has no other use of the reading.

    Raises:
        ValueError: Git refused a question; nothing was changed.
        OSError: The artifact home cannot be listed; nothing was changed.
    """
    return run(transaction, classify(transaction.record, access.observe(transaction.record)), access)


# eof
