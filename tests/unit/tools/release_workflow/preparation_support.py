"""A release whose writes are recorded, and which fails at one chosen place, without a process.

Step 9 of v0.14.0 build-release-lifecycle. `Preparations` plans a release of a
`ReleasableProject` with the real preflight, begins its transaction and prepares
it through the production code. Each boundary can fail once: a file write by its
position, a record write by its number, a Git write by its name.

`with_archives` adds an archive the release creates and one it deletes to the
plan, and `with_package` a second version source, so the failures cover both. `state` reads the files, the index and the
refs, which a restored release leaves as they were.
"""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.lifecycle_support import OWNER, TOKEN, Clock
from tests.unit.tools.release_workflow.managed_transition_support import (
    Recorder,
    digest,
    write_plainly,
)
from tests.unit.tools.release_workflow.preflight_support import (
    CURATED_INI,
    Preflights,
)
from tools.release_workflow.artifacts import PreparedArtifacts, prepare_artifacts
from tools.release_workflow.changelog.planning import PlannedWrite, WriteAction
from tools.release_workflow.invocation import InvocationRequest
from tools.release_workflow.lifecycle.committer import Committer
from tools.release_workflow.lifecycle.preparation import (
    PreparationError,
    PreparationPorts,
    begin_release,
    prepare_release,
)
from tools.release_workflow.lifecycle.record import (
    OwnedPath,
    PathState,
    TransactionRecord,
)
from tools.release_workflow.lifecycle.restoration import ProjectAccess
from tools.release_workflow.lifecycle.transaction import (
    TransactionPorts,
    record_path,
)
from tools.release_workflow.managed_files import ManagedWriteError
from tools.release_workflow.operation_lock import OperationLock, inspect_lock
from tools.release_workflow.windows_process import MutexBusyError

if TYPE_CHECKING:
    from collections.abc import Callable, Generator
    from pathlib import Path

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_write_simulation import WriteSimulation
    from tests.unit.tools.release_workflow.preflight_support import ReleasableProject
    from tools.release_workflow.artifacts import ArtifactDeclaration
    from tools.release_workflow.git_index import IndexEntry
    from tools.release_workflow.lifecycle.preflight import ReleasePlan
    from tools.release_workflow.lifecycle.preparation import PreparedRelease
    from tools.release_workflow.lifecycle.transaction import Transaction
    from tools.release_workflow.managed_files import ManagedTarget
    from tools.release_workflow.operation_lock import LockView

RELEASE_TAG = "refs/tags/v0.15.0"
NEW_ARCHIVE, OLD_ARCHIVE = "docs/CHANGELOG.new.md", "docs/CHANGELOG.old.md"
PACKAGE = b'{\n  "name": "a",\n  "version": "0.15.0-SNAPSHOT"\n}\n'
_CREATED, _DELETED = b"# New\n", b"# Old\n"


@dataclass
class RecordWrites:
    """The record writer of a preparation: `fail_at` names the write, from 1, that fails once, and `failures` how many next ones do.

    `after` runs with each version written.
    """

    fail_at: int | None = None
    failures: int = 0
    versions: list[bytes] = field(default_factory=list[bytes])
    after: Callable[[TransactionRecord], None] | None = None

    def __call__(self, target: ManagedTarget, content: bytes) -> None:
        """Write one version of the record in place, or fail."""
        if len(self.versions) + 1 == self.fail_at:
            self.fail_at, self.failures = None, 1
        if self.failures:
            self.failures -= 1
            message = "injected failure of the record"
            raise ManagedWriteError(message)
        write_plainly(target, content)
        self.versions.append(content)
        if self.after is not None:
            self.after(TransactionRecord.decode(content))


@dataclass
class Preparations:
    """One project, the options of its release and the places where it fails."""

    project: ReleasableProject
    facts: LockFacts
    recorder: Recorder = field(init=False)
    writes: RecordWrites = field(default_factory=RecordWrites)
    busy: bool = False
    in_mutex: Callable[[], None] | None = None
    _plan: ReleasePlan | None = None

    def __post_init__(self) -> None:
        """Record the file writes of the project, its artifact home apart."""
        self.recorder = Recorder(self.home, writer=write_plainly)

    @property
    def root(self) -> Path:
        """Return the project root."""
        return self.project.root

    @property
    def home(self) -> Path:
        """Return the artifact home."""
        return self.root / ".reviews"

    @property
    def simulation(self) -> WriteSimulation:
        """Return the simulated repository."""
        return self.project.simulation

    @property
    def plan(self) -> ReleasePlan:
        """Return the plan of the release, made once."""
        return self.planned() if self._plan is None else self._plan

    def planned(self, request: InvocationRequest | None = None) -> ReleasePlan:
        """Plan the release, with these options."""
        preflights = Preflights(self.project, self.facts)
        self._plan = (preflights if request is None else replace(preflights, request=request)).run()
        self.project.calls.clear()
        return self._plan

    def with_package(self) -> None:
        """Release two version sources, the package first, beside a curated changelog."""
        self.project.commit({"package.json": PACKAGE, ".release.ini": CURATED_INI + b"[source:npm]\nform = snapshot\n"})

    def with_archives(self) -> None:
        """Make the generated changelog create one archive and delete another."""
        self.project.commit({OLD_ARCHIVE: _DELETED})
        plan = self.planned()
        assert plan.changelog is not None
        entry = self.simulation.index(self.root)[OLD_ARCHIVE]
        writes = (PlannedWrite(NEW_ARCHIVE, WriteAction.CREATE, None, _CREATED), PlannedWrite(OLD_ARCHIVE, WriteAction.DELETE, _DELETED, None))
        owned = (OwnedPath(NEW_ARCHIVE, "changelog", PathState(None, None), PathState(digest(_CREATED), None, indexed=False)),
                 OwnedPath(OLD_ARCHIVE, "changelog", PathState(digest(_DELETED), entry), PathState(None, None)))
        self._plan = replace(plan, changelog=replace(plan.changelog, writes=(*plan.changelog.writes, *writes)), owned=(*plan.owned, *owned))

    @contextmanager
    def _mutex(self, _common: Path) -> Generator[None]:
        """Record the repository mutex among the Git calls, or fail as when another run keeps it."""
        if self.busy:
            message = "another release operation still holds the repository"
            raise MutexBusyError(message)
        self.project.calls.append(("mutex",))
        if self.in_mutex is not None:
            self.in_mutex()
        try:
            yield
        finally:
            self.project.calls.append(("released",))

    def ports(self, artifacts: ArtifactDeclaration | None = None) -> PreparationPorts:
        """Return the boundaries of one preparation, with the artifact home of the plan unless given."""
        simulation, root, transition = self.simulation, self.root, self.recorder.ports()
        declared = self.plan.context.artifacts if artifacts is None else artifacts
        access = ProjectAccess(declared, simulation.refs(root), simulation.queries(root), simulation.index_update(root),
                               transition, self._mutex)
        return PreparationPorts(Committer(access, simulation.objects(root)), OWNER, transition, lambda: TOKEN,
                                TransactionPorts(replace=self.writes, clock=Clock(), probe=self.facts.probe))

    def begin(self) -> Transaction:
        """Take the lock and write the first record."""
        context = self.plan.context
        lock = OperationLock(prepare_artifacts(context.artifacts, context.git), probe=self.facts.probe).acquire()
        return begin_release(lock, self.plan, self.ports())

    def prepare(self) -> tuple[Transaction, PreparedRelease]:
        """Prepare a release that must succeed."""
        transaction = self.begin()
        return transaction, prepare_release(transaction, self.plan, self.ports())

    def fails(self) -> PreparationError:
        """Prepare a release that must fail, and return its error."""
        transaction = self.begin()
        with pytest.raises(PreparationError) as caught:
            prepare_release(transaction, self.plan, self.ports())
        return caught.value

    def disk(self) -> TransactionRecord:
        """Read the record of the last transaction as another process would."""
        identifier = TransactionRecord.decode(self.writes.versions[-1]).transaction
        return TransactionRecord.decode(record_path(self.home, identifier).read_bytes())

    def lock(self) -> LockView:
        """Return the lock record as it is now."""
        artifacts = self.project.context(InvocationRequest()).artifacts
        return inspect_lock(PreparedArtifacts(artifacts.project, artifacts.destination))

    def state(self) -> tuple[dict[str, bytes], dict[str, IndexEntry], dict[str, str]]:
        """Read the files outside the artifact home, the index and the refs."""
        files = {name: path.read_bytes() for name, path in self.simulation.disk_files(self.root).items() if not name.startswith(".reviews/")}
        return files, self.simulation.index(self.root), dict(self.simulation.facts.refs)


# eof
