"""Records, homes, clocks, ids and a stoppable run for the lifecycle tests, without a process or a Git call.

Step 6 of v0.14.0 build-release-lifecycle. `first_record` is what a release or a
snapshot captures before its first write, and `reach` continues a record to any
state through allowed changes only. `Home` holds one project whose artifact
home a test fills with records, handoffs and evidence.

`Writes` replaces the record writer of a transaction. It keeps every version it
wrote and can stop the run just before or just after a chosen write, as a
killed process would: `Stopped` is no `Exception`, so no handler of the engine
takes it for a failure. `Home.crash` then declares that process dead.

Step 7 adds `ReleasedProject`: a release that wrote its files, commit, branch,
index entries and tag on a simulated repository. A test puts any part of it at
its original, written or another value, gives each intent any state, and
restores through the production adapters.

Step 11 lets that project hold more committed files, which a tooling that
releases itself needs, and choose the message of its tag.
"""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta, timezone
from types import MappingProxyType
from typing import TYPE_CHECKING

from tests.unit.tools.release_workflow.git_write_simulation import (
    FILE_MODE,
    MAIN,
    SimulatedCommit,
    WriteSimulation,
)
from tests.unit.tools.release_workflow.managed_transition_support import (
    Recorder,
    digest,
    managed_project,
    write_plainly,
)
from tests.unit.tools.release_workflow.version_support import declare_evidence
from tools.release_workflow.git_index import IndexEntry
from tools.release_workflow.lifecycle.handoff import Handoff, handoff_name
from tools.release_workflow.lifecycle.record import (
    GateResult,
    Intent,
    IntentKind,
    IntentState,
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
from tools.release_workflow.lifecycle.restoration import (
    INDEX_ELEMENT,
    Assessment,
    ProjectAccess,
    Restoration,
    classify,
    run,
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
    CHANGELOG_DOMAIN,
    VERSION_DOMAIN,
    EvidenceFile,
    EvidenceManifest,
    EvidenceState,
)
from tools.release_workflow.managed_files import replace_bytes
from tools.release_workflow.operation_lock import OperationLock, inspect_lock
from tools.release_workflow.windows_process import (
    MutexBusyError,
    ProcessIdentity,
    ProcessState,
)

if TYPE_CHECKING:
    from collections.abc import Generator, Mapping
    from pathlib import Path

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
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


TAG = "refs/tags/v0.15.0"
VERSION, ROOT, CREATED, DELETED = "version.txt", "CHANGELOG.md", "docs/CHANGELOG.new.md", "docs/CHANGELOG.old.md"
ORIGINAL: Mapping[str, bytes | None] = MappingProxyType({VERSION: b"0.15.0-SNAPSHOT -- Title\n", CREATED: None, ROOT: b"# Changelog\n", DELETED: b"# Old\n"})
WRITTEN: Mapping[str, bytes | None] = MappingProxyType({VERSION: b"0.15.0 -- Title\n", CREATED: b"# New\n", ROOT: b"# Changelog\n\n## v0.15.0\n", DELETED: None})
UNRELATED = "notes.txt"
_DOMAINS = MappingProxyType({VERSION: VERSION_DOMAIN, CREATED: CHANGELOG_DOMAIN, ROOT: CHANGELOG_DOMAIN, DELETED: CHANGELOG_DOMAIN})
_TAGGER = "Release User <user@example.invalid> 1731400000 +0100"


@dataclass
class ReleasedProject:
    """A project at its original state, everything its release may write, and the record that says so."""

    home: Home
    simulation: WriteSimulation
    recorder: Recorder
    head: str
    commit: str
    tag: str
    record: TransactionRecord
    busy: bool = False

    @property
    def root(self) -> Path:
        """Return the project root."""
        return self.home.project.root

    @contextmanager
    def _mutex(self, _common: Path) -> Generator[None]:
        """Record the repository mutex, or fail as when another run keeps it."""
        if self.busy:
            message = "another release operation still holds the repository"
            raise MutexBusyError(message)
        self.simulation.facts.calls.append(("mutex",))
        try:
            yield
        finally:
            self.simulation.facts.calls.append(("released",))

    def access(self) -> ProjectAccess:
        """Return the adapters of the project, on the simulated repository and the recorded file writes."""
        simulation, root = self.simulation, self.root
        return ProjectAccess(self.home.project.declaration, simulation.refs(root), simulation.queries(root), simulation.index_update(root),
                             self.recorder.ports(), self._mutex)

    def entry(self, content: bytes | None) -> IndexEntry | None:
        """Return the index entry of a file with this content."""
        return None if content is None else IndexEntry(FILE_MODE, self.simulation.hashed("any", content))

    def write(self, name: str, content: bytes | None) -> None:
        """Write or remove one file."""
        path = self.root / name
        if content is None:
            path.unlink(missing_ok=True)
        else:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(content)

    def stage(self, name: str, entry: IndexEntry | None) -> None:
        """Set or remove one index entry."""
        entries = self.simulation.index(self.root)
        entries.pop(name, None)
        self.simulation.stage(self.root, entries if entry is None else {**entries, name: entry})

    def keep_evidence(self, domain: EvidenceDomain, state: EvidenceState = EvidenceState.COMPLETE) -> Path:
        """Declare what a domain kept before its first write."""
        names = [name for name in ORIGINAL if _DOMAINS[name] is domain]
        copies = {name: f"original.{position}" for position, name in enumerate(names, 1) if ORIGINAL[name] is not None}
        files = tuple(EvidenceFile(name, _digest(ORIGINAL[name]), exists=name in copies, copy=copies.get(name)) for name in names)
        manifest = EvidenceManifest(ID, "0.15.0", state, AT, files)
        return declare_evidence(self.home.path, f"{domain.prefix}20261216T101503+0100-1", manifest.encode(),
                                {copy: ORIGINAL[name] or b"" for name, copy in copies.items()})

    def release(self) -> None:
        """Write everything, as a release that awaits its gate has done."""
        for domain in (VERSION_DOMAIN, CHANGELOG_DOMAIN):
            self.keep_evidence(domain)
        for name, content in WRITTEN.items():
            self.write(name, content)
        entries = {**self.simulation.index(self.root), **{name: self.entry(content) for name, content in WRITTEN.items()}}
        self.simulation.stage(self.root, {name: entry for name, entry in entries.items() if entry is not None})
        self.simulation.point(MAIN, self.commit)
        self.simulation.point(TAG, self.tag)

    def user_commit(self, parent: str) -> str:
        """Store a commit someone made on top of another one."""
        return self.simulation.store_commit(SimulatedCommit(self.simulation.facts.commits[parent].tree, parent, "user work\n"))

    def intents(self, states: Mapping[IntentKind, IntentState]) -> TransactionRecord:
        """Return the record with only these intents, each in its state."""
        kept = [replace(intent, state=states[intent.kind]) for intent in self.record.intents if intent.kind in states]
        return replace(self.record, intents=tuple(kept))

    def save(self, record: TransactionRecord | None = None) -> None:
        """Put the record on disk, and keep the lock for it as `pre` does."""
        saved = self.record if record is None else record
        self.home.directory(files={RECORD_NAME: saved.encode()})
        secret = saved.capability
        self.home.lock().acquire().retain(ID, secret=secret)

    def ports(self) -> TransactionPorts:
        """Return the ports of a transaction whose record is stored by a plain write.

        A restoration writes its record more than twenty times. The tests of
        the transaction prove the atomic writer, which these need not repeat.
        """
        return replace(self.home.ports(), replace=write_plainly)

    def resume(self) -> Transaction:
        """Take the transaction back in the current process."""
        return Transaction.resume(self.home.project.prepared, ID, ports=self.ports())

    def disk(self) -> TransactionRecord:
        """Read the record as another process would."""
        return TransactionRecord.decode((self.home.path / directory_name(ID) / RECORD_NAME).read_bytes())

    def assess(self, record: TransactionRecord | None = None) -> Assessment:
        """Run the first pass alone."""
        used = self.record if record is None else record
        return classify(used, self.access().observe(used))

    def restore(self, transaction: Transaction) -> Restoration:
        """Run a whole restoration."""
        access = self.access()
        return run(transaction, classify(transaction.record, access.observe(transaction.record)), access)

    def state(self) -> tuple[dict[str, str], dict[str, IndexEntry], dict[str, bytes | None]]:
        """Read the refs, the index and the files."""
        names = (*ORIGINAL, UNRELATED)
        return (dict(self.simulation.facts.refs), self.simulation.index(self.root),
                {name: (self.root / name).read_bytes() if (self.root / name).exists() else None for name in names})


def _digest(content: bytes | None) -> str | None:
    """Return a digest as a record holds it."""
    return None if content is None else digest(content)


def _path_state(project: WriteSimulation, content: bytes | None) -> PathState:
    """Return one side of an owned path."""
    return PathState(_digest(content), None if content is None else IndexEntry(FILE_MODE, project.hashed("any", content)))


def released_project(sandbox: GitSandbox, facts: LockFacts, extra: Mapping[str, bytes] = MappingProxyType({}), message: str = "Title\n") -> ReleasedProject:
    """Declare a project at its original state, with the commit and the tag of its release already stored; `extra` files are committed with it."""
    root, simulation = sandbox.home / "A", WriteSimulation(sandbox.context())
    files = {name: content for name, content in ORIGINAL.items() if content is not None} | {UNRELATED: b"mine\n", **extra}
    head = simulation.declare_commit(root, files)
    home = Home(managed_project(root, files), facts)
    entries = {**simulation.index(root), **{name: IndexEntry(FILE_MODE, simulation.hashed(name, content))
                                            for name, content in WRITTEN.items() if content is not None}}
    del entries[DELETED]
    commit = simulation.store_commit(SimulatedCommit(simulation.store_tree(entries), head, "chore(release): set new 'v0.15.0'\n"))
    tag = simulation.objects(root).tag(commit, "v0.15.0", _TAGGER, message)
    paths = tuple(OwnedPath(name, _DOMAINS[name].name, _path_state(simulation, ORIGINAL[name]), _path_state(simulation, WRITTEN[name])) for name in ORIGINAL)
    applied = IntentState.APPLIED
    intents = (Intent(IntentKind.DOMAIN, "version", state=applied), Intent(IntentKind.DOMAIN, "changelog", state=applied),
               Intent(IntentKind.BRANCH, MAIN, head, commit, applied), Intent(IntentKind.INDEX, INDEX_ELEMENT, state=applied),
               Intent(IntentKind.TAG, TAG, None, tag, applied))
    record = replace(first_record(root), original=Original("main", head, ("v0.15.0", "0.15.0")), paths=paths, intents=intents,
                     owner=OWNER, capability="ab" * 32)
    simulation.facts.calls.clear()
    return ReleasedProject(home, simulation, Recorder(home.path, writer=write_plainly), head, commit, tag, reach(record, State.AWAITING_GATE))


def finding_names(state: RootState) -> dict[str | None, list[str]]:
    """Name what no record explains, by transaction id."""
    return {orphan.identifier: [finding.path.name for finding in orphan.findings] for orphan in state.orphans}


# eof
