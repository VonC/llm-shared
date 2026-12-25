"""Records, homes, clocks, ids and a stoppable run for the lifecycle tests, without a process or a Git call.

Step 6 of v0.14.0 build-release-lifecycle. `first_record` is what a release or a
snapshot captures before its first write, and `reach` continues a record to any
state through allowed changes only. `Home` holds one project whose artifact
home a test fills with records, handoffs and evidence.

`Writes` replaces the record writer of a transaction. It keeps every version it
wrote and can stop the run just before or just after a chosen write, as a
killed process would: `Stopped` is no `Exception`, so no handler of the engine
takes it for a failure. `Home.crash` then declares that process dead.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta, timezone
from types import MappingProxyType
from typing import TYPE_CHECKING

from tests.unit.tools.release_workflow.managed_transition_support import managed_project
from tests.unit.tools.release_workflow.version_support import declare_evidence
from tools.release_workflow.git_index import IndexEntry
from tools.release_workflow.lifecycle.handoff import Handoff, handoff_name
from tools.release_workflow.lifecycle.record import (
    GateResult,
    KeptPath,
    Kind,
    Original,
    OwnedPath,
    PathState,
    State,
    Step,
    Target,
    TransactionRecord,
)
from tools.release_workflow.lifecycle.tooling import (
    SubmoduleState,
    ToolingFingerprint,
    TrackedDifference,
)
from tools.release_workflow.lifecycle.transaction import (
    RECORD_NAME,
    Transaction,
    TransactionPorts,
    directory_name,
)
from tools.release_workflow.managed_evidence import (
    VERSION_DOMAIN,
    EvidenceFile,
    EvidenceManifest,
    EvidenceState,
)
from tools.release_workflow.managed_files import replace_bytes
from tools.release_workflow.operation_lock import OperationLock, inspect_lock
from tools.release_workflow.windows_process import ProcessIdentity, ProcessState

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.managed_transition_support import (
        ManagedProject,
    )
    from tools.release_workflow.lifecycle.pending import RootState
    from tools.release_workflow.managed_evidence import EvidenceDomain
    from tools.release_workflow.managed_files import ManagedTarget
    from tools.release_workflow.operation_lock import LockView

ID = "20261216T101502-8f3c2a91d04e7b65"
OTHER_ID = "20261217T090000-0123456789abcdef"
BUILD = "0123456789abcdef" * 2
INVOCATION = "7f3a9c2e5b1d4e60"
TOKEN = "5a" * 16
OWNER = ProcessIdentity(900, 77)
STARTED = datetime(2026, 12, 16, 10, 15, 2, tzinfo=timezone(timedelta(hours=1)))
AT = STARTED.isoformat()
HEAD = "a" * 40
DIGEST = "1" * 64
PLANNED = "2" * 64
ENTRY = IndexEntry("100644", "b" * 40)
RELEASED_ENTRY = IndexEntry("100644", "c" * 40)
_GREEN = frozenset({State.FINALIZING, State.UNVALIDATED, State.UNRESOLVED, State.VALIDATED})
_WAY: Mapping[State, tuple[State, ...]] = MappingProxyType({
    State.PREPARING: (),
    State.AWAITING_GATE: (State.AWAITING_GATE,),
    State.RESTORING: (State.RESTORING,),
    State.RESTORATION_INCOMPLETE: (State.RESTORING, State.RESTORATION_INCOMPLETE),
    State.FINALIZING: (State.AWAITING_GATE, State.FINALIZING),
    State.UNVALIDATED: (State.AWAITING_GATE, State.UNVALIDATED),
    State.UNRESOLVED: (State.AWAITING_GATE, State.UNRESOLVED),
    State.RESTORED: (State.RESTORING, State.RESTORED),
    State.VALIDATED: (State.AWAITING_GATE, State.FINALIZING, State.VALIDATED),
    State.COMMITTED: (State.COMMITTED,),
})


class Stopped(BaseException):
    """The process ended here."""


def fingerprint(root: Path) -> ToolingFingerprint:
    """Describe a tooling with a changed file, a renamed one, a differing submodule and an untracked input."""
    inside = SubmoduleState("SCM.", "d" * 40, MappingProxyType({"colors.bat": TrackedDifference(".M", ENTRY, DIGEST, "e" * 40)}))
    tracked = {
        "docs/notes.md": TrackedDifference(".M", ENTRY, DIGEST, "f" * 40),
        "docs/new.md": TrackedDifference("R.", ENTRY, None, None, "docs/old.md"),
        "tools/batcolors": TrackedDifference(".M", None, "not a regular file", None, None, inside),
    }
    return ToolingFingerprint(root, HEAD, "v0.13.0-4-gabc1234-dirty", MappingProxyType(tracked), MappingProxyType({"tools/extra.py": DIGEST}),
                              ("tools/review_exchange_models",))


def first_record(root: Path, kind: Kind = Kind.RELEASE, *, identifier: str = ID, invocation: str | None = None) -> TransactionRecord:
    """Return what one transaction of the project at `root` captures before its first write."""
    release = kind is Kind.RELEASE
    paths = [OwnedPath("version.txt", "version", PathState(DIGEST, ENTRY), PathState(PLANNED, None, indexed=False))]
    if release:
        paths.append(OwnedPath("docs/CHANGELOG.old.md", "changelog", PathState(None, None), PathState(PLANNED, None, indexed=False)))
    return TransactionRecord(
        "v0.13.0-4-gabc1234-dirty", identifier, kind, str(root), str(root / ".reviews"), AT, invocation,
        Original("main", HEAD, ("v0.15.0", "0.15.0") if release else ()),
        Target("0.15.0", "v0.15.0", "2026-12-16", DIGEST) if release else Target("0.16.0-SNAPSHOT", None, None, DIGEST),
        tuple(paths), (KeptPath("notes.txt", ".M", ENTRY, DIGEST),), fingerprint(root / "tooling"), (Step.to(State.PREPARING, AT),))


def reach(record: TransactionRecord, state: State) -> TransactionRecord:
    """Continue a first record to a state, with a green gate result where that state needs one."""
    history = (*record.history, *(Step.to(entered, AT) for entered in _WAY[state]))
    return replace(record, history=history, gate=GateResult(0, AT) if state in _GREEN else record.gate)


def record_at(root: Path, state: State, *, identifier: str = ID) -> TransactionRecord:
    """Return the record of a transaction that reached a state; only a snapshot is ever committed."""
    return reach(first_record(root, Kind.SNAPSHOT if state is State.COMMITTED else Kind.RELEASE, identifier=identifier), state)


@dataclass
class Clock:
    """A local clock that moves one second at each reading."""

    now: datetime = STARTED

    def __call__(self) -> datetime:
        """Return the next second."""
        self.now += timedelta(seconds=1)
        return self.now


@dataclass
class Writes:
    """The record writer of a stoppable run: `before` and `after` name the write, from 1, around which the process ends."""

    before: int | None = None
    after: int | None = None
    records: list[TransactionRecord] = field(default_factory=list[TransactionRecord])

    def __call__(self, target: ManagedTarget, content: bytes) -> None:
        """Write one version of the record, or end the process."""
        position = len(self.records) + 1
        if position == self.before:
            raise Stopped
        replace_bytes(target, content)
        self.records.append(TransactionRecord.decode(content))
        if position == self.after:
            raise Stopped


@dataclass
class Home:
    """One project with its artifact home, and the processes that hold its lock."""

    project: ManagedProject
    facts: LockFacts
    clock: Clock = field(default_factory=Clock)

    @property
    def path(self) -> Path:
        """Return the artifact home."""
        return self.project.home

    def ports(self, writes: Writes | None = None) -> TransactionPorts:
        """Return the ports of a transaction whose record writes are recorded and may stop."""
        return TransactionPorts(replace=replace_bytes if writes is None else writes, clock=self.clock, probe=self.facts.probe)

    def lock(self) -> OperationLock:
        """Return an unacquired lock of the project."""
        return OperationLock(self.project.prepared, probe=self.facts.probe)

    def view(self) -> LockView:
        """Return the lock record as it is now."""
        return inspect_lock(self.project.prepared)

    def crash(self) -> None:
        """End the current process and go on in a new one."""
        self.facts.states[self.facts.pid] = ProcessState.DEAD
        self.facts.pid += 1

    def begin(self, writes: Writes | None = None, kind: Kind = Kind.RELEASE) -> Transaction:
        """Start a transaction under a lock acquired here."""
        return Transaction.begin(self.lock().acquire(), self.project.declaration, first_record(self.project.root, kind), ports=self.ports(writes))

    def resume(self, writes: Writes | None = None) -> Transaction:
        """Take the transaction back in the current process."""
        return Transaction.resume(self.project.prepared, ID, ports=self.ports(writes))

    def directory(self, identifier: str = ID, files: Mapping[str, bytes] | None = None) -> Path:
        """Declare a transaction directory with these files."""
        directory = self.path / directory_name(identifier)
        directory.mkdir()
        for name, content in (files or {}).items():
            (directory / name).write_bytes(content)
        return directory

    def record(self, state: State, identifier: str = ID) -> Path:
        """Declare a transaction that reached a state, and return its directory."""
        return self.directory(identifier, {RECORD_NAME: record_at(self.project.root, state, identifier=identifier).encode()})

    def handoff(self, identifier: str = ID, *, name: str | None = None, ordinary: bool = False) -> Path:
        """Declare a release's handoff, or an ordinary build's, under its own name or another."""
        path = self.path / handoff_name(identifier if name is None else name)
        path.write_bytes(Handoff(identifier, "0.15.0", "Title", OWNER, gate_token="" if ordinary else TOKEN).encode())
        return path

    def evidence(self, owner: str = ID, domain: EvidenceDomain = VERSION_DOMAIN, *, suffix: str = "1") -> Path:
        """Declare the complete evidence one owner kept."""
        files = (EvidenceFile("version.txt", DIGEST, exists=True, copy="original.1"),)
        manifest = EvidenceManifest(owner, "0.15.0", EvidenceState.COMPLETE, AT, files)
        return declare_evidence(self.path, f"{domain.prefix}20261216T101503+0100-{suffix}", manifest.encode(), {"original.1": b"old"})

    def retained(self, identifier: str = ID) -> None:
        """Keep the lock for a transaction, as `pre` does before the gate."""
        self.lock().acquire().retain(identifier)


def lifecycle_home(root: Path, facts: LockFacts) -> Home:
    """Prepare a project and its artifact home below `root`."""
    return Home(managed_project(root, {"version.txt": b"0.15.0-SNAPSHOT -- Title\n\nNotes\n"}), facts)


def finding_names(state: RootState) -> dict[str | None, list[str]]:
    """Name what no record explains, by transaction id."""
    return {orphan.identifier: [finding.path.name for finding in orphan.findings] for orphan in state.orphans}


# eof
