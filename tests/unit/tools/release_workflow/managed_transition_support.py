"""Write sets, recording ports and evidence builders for the shared transition tests.

Step 2 of v0.14.0 changelog-management: `managed_project` writes a temporary
project with its prepared artifact home and declaration; `Recorder` gives
transition ports that log every project write, creation and removal in call
order, restorations included, fail the call at a chosen position or any call
a predicate accepts, run a hook after each project call and another just
before each creation, and fail chosen evidence writes or removals, logging
only the evidence calls that succeed;
`design_order` plans a changelog write set in the design's class order
(create the new archive, replace the root and the provenance record, delete
the old archive) and `changelog_call` binds it to a changelog-domain call;
`changelog_manifest` encodes the manifest of a changelog transition that
creates, replaces and deletes one file each. Nothing here starts a process.

Step 7 of v0.14.0 build-release-lifecycle: `write_plainly` replaces the atomic
writer of a `Recorder` in a case that proves something else and writes much.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from tests.unit.tools.release_workflow.version_support import (
    FIXED_NOW,
    TRANSITION_PID,
    project_identity,
    write_file,
)
from tools.release_workflow.artifacts import ArtifactDeclaration, PreparedArtifacts
from tools.release_workflow.managed_evidence import (
    CHANGELOG_DOMAIN,
    STANDALONE,
    EvidenceFile,
    EvidenceManifest,
    EvidenceState,
    FileAction,
    remove_managed,
)
from tools.release_workflow.managed_files import (
    ManagedWriteError,
    authorize_write,
    create_bytes,
    replace_bytes,
)
from tools.release_workflow.managed_transition import (
    ManagedDomain,
    PlannedWrite,
    TransitionCall,
    TransitionPorts,
)

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping
    from pathlib import Path

    from tools.release_workflow.managed_files import ManagedTarget
    from tools.release_workflow.sources.model import FileView

CHANGELOG_EVIDENCE = "a.changelog-transition.20261109T120000+0100-4242"
NEW_ARCHIVE = "docs/CHANGELOG.v0.1.0-v0.9.9.md"
ROOT_CHANGELOG = "CHANGELOG.md"
OLD_ARCHIVE = "docs/CHANGELOG.v0.1.0-v0.13.9.md"
PROVENANCE = "docs/CHANGELOG.provenance.json"
CHANGELOG_WRITE_SET = (NEW_ARCHIVE, ROOT_CHANGELOG, OLD_ARCHIVE)
ROOT_BEFORE = b"# Changelog\n\n## v0.13.0\n"
OLD_BEFORE = b"# Changelog v0.1.0 to v0.13.9\n"
BEFORE = {ROOT_CHANGELOG: ROOT_BEFORE, PROVENANCE: b"{}\n", OLD_ARCHIVE: OLD_BEFORE}
AFTER = {NEW_ARCHIVE: b"# Changelog v0.1.0 to v0.9.9\n", ROOT_CHANGELOG: b"# Changelog\n\n## v0.14.0\n", PROVENANCE: b'{"v": 2}\n'}
RESTORED = "every written file was restored ({count} files); the changelog is unchanged"
DOMAIN = ManagedDomain(CHANGELOG_DOMAIN, restored=RESTORED, applied="the changelog is written")


def digest(content: bytes) -> str:
    """Return the lowercase SHA-256 of some bytes."""
    return hashlib.sha256(content).hexdigest()


@dataclass(frozen=True)
class ManagedProject:
    """A temporary project with a prepared artifact home and the declaration that resolves it."""

    prepared: PreparedArtifacts
    declaration: ArtifactDeclaration

    @property
    def root(self) -> Path:
        """Return the project root."""
        return self.prepared.project.root

    @property
    def home(self) -> Path:
        """Return the artifact home."""
        return self.prepared.home


def managed_project(root: Path, files: Mapping[str, bytes]) -> ManagedProject:
    """Write the files below the root, prepare `.reviews` with its ignore file and declare it."""
    for relative, content in files.items():
        write_file(root, relative, content)
    home = root / ".reviews"
    home.mkdir(parents=True, exist_ok=True)
    (home / ".gitignore").write_bytes(b"*\n")
    project = project_identity(root)
    destination = authorize_write(project, home)
    declaration = ArtifactDeclaration(project, authorize_write(project, ".review-artifacts.ini"), destination, declared=False)
    return ManagedProject(PreparedArtifacts(project, destination), declaration)


def write_plainly(target: ManagedTarget, content: bytes) -> None:
    """Write an authorized file in place, without the temporary file and its checks."""
    target.path.write_bytes(content)


@dataclass
class Recorder:
    """Transition ports that log each project write and removal in order and fail the chosen ones.

    `events` holds `("write", name)` or `("remove", name)` for each call on a
    project path, the failed one included. `fail_at` fails the call at that
    position, `fail_when` any call it accepts, and `after` runs with the
    position after each successful call. Evidence calls (inside the artifact
    home) are logged in `evidence` as the name and the bytes, `None` for a
    removal, and `fail_evidence` fails the ones it accepts. A creation is
    logged as a write; `before_create` runs with its path after the
    comparison, just before the create-only publication.
    """

    home: Path
    fail_at: int | None = None
    fail_when: Callable[[str, str], bool] | None = None
    after: Callable[[int], None] | None = None
    fail_evidence: Callable[[str, bytes | None], bool] | None = None
    before_create: Callable[[Path], None] | None = None
    writer: Callable[[ManagedTarget, bytes], None] = replace_bytes
    events: list[tuple[str, str]] = field(default_factory=list[tuple[str, str]])
    evidence: list[tuple[str, bytes | None]] = field(default_factory=list[tuple[str, bytes | None]])

    def replace(self, target: ManagedTarget, content: bytes) -> None:
        """Record and perform one managed replacement, or fail it when chosen."""
        if self._evidence_call(target, content):
            self.writer(target, content)
            return
        self._project_call("write", target)
        self.writer(target, content)
        self._after()

    def create(self, target: ManagedTarget, content: bytes) -> None:
        """Record as a write and perform one create-only publication, or fail it when chosen."""
        self._project_call("write", target)
        if self.before_create is not None:
            self.before_create(target.path)
        create_bytes(target, content)
        self._after()

    def remove(self, target: ManagedTarget) -> None:
        """Record and perform one managed removal, or fail it when chosen."""
        if self._evidence_call(target, None):
            remove_managed(target)
            return
        self._project_call("remove", target)
        remove_managed(target)
        self._after()

    def ports(self) -> TransitionPorts:
        """Return transition ports with these calls, a fixed clock and a fixed process id."""
        return TransitionPorts(replace=self.replace, remove=self.remove, clock=lambda: FIXED_NOW, pid=lambda: TRANSITION_PID, create=self.create)

    def manifests(self) -> list[EvidenceManifest]:
        """Return each manifest written, in order."""
        return [EvidenceManifest.decode(content) for name, content in self.evidence if name == "manifest.json" and content is not None]

    def states(self) -> list[EvidenceState]:
        """Return the state of each manifest written, in order."""
        return [manifest.state for manifest in self.manifests()]

    def _evidence_call(self, target: ManagedTarget, content: bytes | None) -> bool:
        """Log an evidence call and fail it when chosen; tell whether the target is evidence."""
        path = target.path
        if not path.is_relative_to(self.home):
            return False
        if self.fail_evidence is not None and self.fail_evidence(path.name, content):
            msg = f"injected evidence failure on {path.name}"
            raise ManagedWriteError(msg)
        self.evidence.append((path.name, content))
        return True

    def _project_call(self, kind: str, target: ManagedTarget) -> None:
        """Log a project call and fail it when chosen."""
        position = len(self.events)
        name = target.path.name
        self.events.append((kind, name))
        if position == self.fail_at or (self.fail_when is not None and self.fail_when(kind, name)):
            msg = f"injected failure at {kind} {name}"
            raise ManagedWriteError(msg)

    def _after(self) -> None:
        """Run the hook with the position of the call that just succeeded."""
        if self.after is not None:
            self.after(len(self.events) - 1)


def design_order(root: Path) -> tuple[PlannedWrite, ...]:
    """Create the new archive, replace the root and the provenance record, delete the old archive."""
    return (PlannedWrite(root / NEW_ARCHIVE, FileAction.CREATE, None, AFTER[NEW_ARCHIVE]),
            PlannedWrite(root / ROOT_CHANGELOG, FileAction.REPLACE, BEFORE[ROOT_CHANGELOG], AFTER[ROOT_CHANGELOG]),
            PlannedWrite(root / PROVENANCE, FileAction.REPLACE, BEFORE[PROVENANCE], AFTER[PROVENANCE]),
            PlannedWrite(root / OLD_ARCHIVE, FileAction.DELETE, BEFORE[OLD_ARCHIVE], None))


def changelog_call(project: ManagedProject, recorder: Recorder, owner: str = STANDALONE) -> TransitionCall:
    """Build a changelog-domain call for target 0.14.0 with the recorder's ports."""
    return TransitionCall(project.prepared, DOMAIN, owner, "0.14.0", recorder.ports())


def no_check(view: FileView) -> None:
    """Accept every read-back."""
    del view


def tree(root: Path, names: tuple[str, ...] = (NEW_ARCHIVE, ROOT_CHANGELOG, PROVENANCE, OLD_ARCHIVE)) -> dict[str, bytes | None]:
    """Read each named file below the root, `None` when absent."""
    return {name: (root / name).read_bytes() if (root / name).exists() else None for name in names}


def changelog_manifest(owner: str = STANDALONE, state: EvidenceState = EvidenceState.WRITING) -> bytes:
    """Encode a changelog-transition manifest creating, replacing and deleting one file each."""
    files = (
        EvidenceFile(NEW_ARCHIVE, None, exists=False, copy=None, action=FileAction.CREATE),
        EvidenceFile(ROOT_CHANGELOG, digest(ROOT_BEFORE), exists=True, copy="original.1"),
        EvidenceFile(OLD_ARCHIVE, digest(OLD_BEFORE), exists=True, copy="original.2", action=FileAction.DELETE),
    )
    return EvidenceManifest(owner, "0.14.0", state, FIXED_NOW.isoformat(), files).encode()


# eof
