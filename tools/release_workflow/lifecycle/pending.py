"""Find what is pending in a project's artifact home, what is finished, and what nothing explains.

Step 6 of v0.14.0 build-release-lifecycle (design decisions Q09, Q27 and Q28).
`scan` lists the home's top level once and joins transaction directories,
handoffs and evidence by transaction id. An evidence directory names its owner
in its manifest, and a handoff says by its own assignments whether it belongs
to a transaction.

A transaction is pending or finished by its readable record. Everything else
that could belong to one is an orphan: a record that cannot be trusted,
evidence or a transaction handoff without a readable record, a handoff that
cannot be decoded, files beside a missing record, a retained lock naming no
readable record. An orphan counts as pending, since nothing proves it
finished, and is only ever named.

An empty transaction directory is what a stop leaves around the first or the
last write of a record. It is residue and blocks nothing, unless evidence, a
handoff or a retained lock says otherwise. Nothing below another directory is
read, so a set a person moved into `a.release-archive/` is out of sight.

Step 13 adds the handoffs of ordinary builds to what a scan returns. They say
nothing about a transaction, but the inventory lists them once their build ended.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import TYPE_CHECKING

from tools.release_workflow.artifacts import PreparedArtifacts
from tools.release_workflow.lifecycle.handoff import Handoff, HandoffError
from tools.release_workflow.lifecycle.messages import RECOVER, finish
from tools.release_workflow.lifecycle.record import RecordError, State
from tools.release_workflow.lifecycle.transaction import (
    DIRECTORY_PREFIX,
    RECORD_NAME,
    read_record,
)
from tools.release_workflow.managed_evidence import EvidenceKind, evidence_among
from tools.release_workflow.operation_lock import LockState, inspect_lock
from tools.release_workflow.windows_process import ProcessState, process_state

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping
    from pathlib import Path

    from tools.release_workflow.artifacts import ArtifactDeclaration
    from tools.release_workflow.lifecycle.record import TransactionRecord
    from tools.release_workflow.managed_evidence import EvidenceEntry
    from tools.release_workflow.operation_lock import LockView
    from tools.release_workflow.windows_process import ProcessIdentity

_HANDOFF_PREFIX = "a.release-handoff."
_HANDOFF_SUFFIX = ".bat"
_NO_RECORD = "no readable record of that transaction exists"


@dataclass(frozen=True)
class KnownTransaction:
    """A transaction with a readable record, and its files besides its own directory."""

    record: TransactionRecord
    directory: Path
    evidence: tuple[EvidenceEntry, ...] = ()
    handoff: Path | None = None
    build: ProcessState | None = None

    @property
    def identifier(self) -> str:
        """Return the transaction id."""
        return self.record.transaction

    @property
    def way(self) -> str:
        """Name the command that ends a pending transaction; `build` is the build that may still run its gate."""
        if self.record.state in (State.FINALIZING, State.UNVALIDATED, State.UNRESOLVED):
            return finish(self.identifier)
        if self.build is None or self.build is ProcessState.DEAD:
            return RECOVER
        why = "still runs" if self.build is ProcessState.ALIVE else "may still run"
        return f"its build {why}: once it has ended, {RECOVER}"

    def describe(self) -> str:
        """Name a pending transaction, its state, its record and the ways on."""
        target = self.record.target.tag or self.record.target.version
        return (f"the {self.record.kind} {self.identifier} of {target} is pending ({self.record.state}), "
                f"recorded in {self.directory / RECORD_NAME}; {self.way}")


@dataclass(frozen=True)
class BuildHandoff:
    """The handoff of an ordinary build, and that build when its first line names one."""

    path: Path
    owner: ProcessIdentity | None


@dataclass(frozen=True)
class Finding:
    """One file or directory nothing explains, and why."""

    path: Path
    reason: str


@dataclass(frozen=True)
class Orphan:
    """What was found of one transaction without a readable record; `identifier` is `None` when no id is known."""

    identifier: str | None
    findings: tuple[Finding, ...]

    def describe(self) -> tuple[str, ...]:
        """Name each file on its own line."""
        owner = "an unknown transaction" if self.identifier is None else f"the transaction {self.identifier}"
        return tuple(f"{finding.path}: may belong to {owner} and counts as pending: {finding.reason}" for finding in self.findings)


@dataclass(frozen=True)
class RootState:
    """What one scan of an artifact home found."""

    pending: tuple[KnownTransaction, ...] = ()
    finished: tuple[KnownTransaction, ...] = ()
    residue: tuple[Path, ...] = ()
    orphans: tuple[Orphan, ...] = ()
    builds: tuple[BuildHandoff, ...] = ()

    @property
    def finished_owners(self) -> frozenset[str]:
        """Return the transactions whose kept evidence stops no writer."""
        return frozenset(known.identifier for known in self.finished)

    @property
    def blocked(self) -> bool:
        """Tell whether anything is pending."""
        return bool(self.pending or self.orphans)

    def describe(self) -> tuple[str, ...]:
        """Name every pending transaction, then every file nothing explains."""
        return (*(known.describe() for known in self.pending), *(line for orphan in self.orphans for line in orphan.describe()))


class _Scan:
    """One listing of an artifact home, joined by transaction id."""

    def __init__(self, declaration: ArtifactDeclaration, entries: list[Path], lock: LockView) -> None:
        """Sort the entries by what their names say; every decision waits until all of them are known."""
        self._declaration = declaration
        self._lock = lock
        self._findings: defaultdict[str | None, list[Finding]] = defaultdict(list)
        self._evidence: defaultdict[str, list[EvidenceEntry]] = defaultdict(list)
        self._handoffs: dict[str, Path] = {}
        self._records: dict[str, tuple[Path, TransactionRecord]] = {}
        self._empty: dict[str, Path] = {}
        self._builds: list[BuildHandoff] = []
        for path in entries:
            if path.name.startswith(DIRECTORY_PREFIX):
                self._directory(path, path.name.removeprefix(DIRECTORY_PREFIX))
            elif path.name.startswith(_HANDOFF_PREFIX) and path.name.endswith(_HANDOFF_SUFFIX):
                self._handoff(path, path.name.removeprefix(_HANDOFF_PREFIX).removesuffix(_HANDOFF_SUFFIX))
        for entry in evidence_among(entries):
            self._evidence_directory(entry)

    def _directory(self, path: Path, identifier: str) -> None:
        """Read the record of a transaction directory; without one, name what the directory holds."""
        try:
            held = sorted(path.iterdir())
        except OSError as exc:
            self._findings[identifier].append(Finding(path, f"it cannot be listed: {exc.strerror}"))
            return
        if not held:
            self._empty[identifier] = path
            return
        try:
            self._records[identifier] = path, read_record(self._declaration, identifier)
        except RecordError as exc:
            unread = path / RECORD_NAME
            self._findings[identifier] += [
                Finding(child, str(exc) if child == unread else f"the record beside it cannot be used: {exc}") for child in held]

    def _handoff(self, path: Path, identifier: str) -> None:
        """Keep a transaction's handoff under the id in its name; an ordinary build's belongs to no transaction."""
        try:
            handoff = Handoff.decode(path.read_bytes())
        except (HandoffError, OSError) as exc:
            self._findings[identifier].append(Finding(path, f"its assignments cannot be read: {exc}"))
            return
        if handoff.belongs_to_transaction and handoff.identifier != identifier:
            self._findings[identifier].append(Finding(path, f"it assigns another transaction, {handoff.identifier}"))
        elif handoff.belongs_to_transaction:
            self._handoffs[identifier] = path
        elif handoff.identifier == identifier:
            self._builds.append(BuildHandoff(path, handoff.owner))

    def _evidence_directory(self, entry: EvidenceEntry) -> None:
        """Keep a transaction's evidence under its owner, and name a directory whose owner cannot be read."""
        if entry.kind is EvidenceKind.LIFECYCLE and entry.owner is not None:
            self._evidence[entry.owner].append(entry)
        elif entry.kind is EvidenceKind.UNREADABLE:
            self._findings[None].append(Finding(entry.path, "its manifest cannot be read, so its owner is unknown"))

    def _join(self) -> None:
        """Turn evidence, handoffs and a retained lock without a readable record into findings of their transaction."""
        for identifier, entries in self._evidence.items():
            if identifier not in self._records:
                self._findings[identifier] += [Finding(entry.path, f"{_NO_RECORD}, and its manifest names it as owner") for entry in entries]
        for identifier, path in self._handoffs.items():
            if identifier not in self._records:
                self._findings[identifier].append(Finding(path, f"{_NO_RECORD}, and this handoff names it"))
        if self._lock.state is LockState.RETAINED and self._lock.handoff not in self._records:
            self._findings[self._lock.handoff].append(Finding(self._lock.path, f"{_NO_RECORD}, and the operation lock is kept for it"))
        elif self._lock.state is LockState.UNREADABLE:
            self._findings[None].append(Finding(self._lock.path, "the lock record cannot be read, so it may be kept for a release"))

    def _empties(self) -> tuple[Path, ...]:
        """Return the empty directories that block nothing, and name the others with what stands beside them."""
        kept = self._lock.state in (LockState.RETAINED, LockState.UNREADABLE)
        residue: list[Path] = []
        for identifier, path in self._empty.items():
            if kept or identifier in self._findings:
                self._findings[identifier].append(Finding(path, "it is empty, beside files or a kept lock that may be its own"))
            else:
                residue.append(path)
        return tuple(residue)

    def state(self, probe: Callable[[ProcessIdentity], ProcessState]) -> RootState:
        """Classify everything once it is joined."""
        self._join()
        residue = self._empties()
        known = [self._known(identifier, path, record, probe) for identifier, (path, record) in self._records.items()]
        return RootState(tuple(item for item in known if item.record.state.pending),
                         tuple(item for item in known if not item.record.state.pending),
                         residue, _orphans(self._findings), tuple(self._builds))

    def _known(self, identifier: str, path: Path, record: TransactionRecord, probe: Callable[[ProcessIdentity], ProcessState]) -> KnownTransaction:
        """Gather the files of a transaction, and ask about its build only while that build may run the gate."""
        awaiting = record.state is State.AWAITING_GATE and record.gate is None
        build = None if not awaiting else ProcessState.UNKNOWN if record.owner is None else probe(record.owner)
        return KnownTransaction(record, path, tuple(self._evidence.get(identifier, ())), self._handoffs.get(identifier), build)


def _orphans(findings: Mapping[str | None, list[Finding]]) -> tuple[Orphan, ...]:
    """Order the findings by transaction, the unknown one last."""
    ordered = sorted(findings, key=lambda identifier: (identifier is None, identifier or ""))
    return tuple(Orphan(identifier, tuple(findings[identifier])) for identifier in ordered)


def scan(declaration: ArtifactDeclaration, *, probe: Callable[[ProcessIdentity], ProcessState] = process_state) -> RootState:
    """Read the state of a project's transactions, changing nothing; an artifact home that does not exist holds none."""
    home = declaration.home
    if not home.is_dir():
        return RootState()
    lock = inspect_lock(PreparedArtifacts(declaration.project, declaration.destination))
    return _Scan(declaration, sorted(home.iterdir()), lock).state(probe)


# eof
