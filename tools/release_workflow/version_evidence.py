"""Per-transition recovery evidence of the version domain in the project's artifact home.

Step 4 of v0.14.0 version-sources. Before its first overwrite, a transition
writes an evidence directory named with the version prefix, a timestamp and
its process id, holding one copy of each captured participating file and a
manifest written last: owner (`standalone` or a lifecycle transaction),
target, state, creation time with offset, and each file's root-relative path,
SHA-256, existence and copy name. Allocation never enters an existing
directory (plan decision Q17), the manifest decodes strictly, removal never
leaves the evidence directory, and the listing classifies residue,
interrupted, unreadable and lifecycle-owned evidence.

Step 2 of v0.14.0 changelog-management moves the format and the directory
handling to `managed_evidence`, shared with the changelog domain (design
decision Q23, implementation plan decision Q01). This module keeps the
version prefix as `EVIDENCE_PREFIX` and re-exports every shared name item 2's
callers and tests import, so a version manifest and every version test stay
unchanged. Two thin wrappers keep their call contract: `allocate(prepared,
now, pid, *, attempts)` passes the version domain and the caller's attempts,
and `find_evidence(declaration)` returns the version entries only, as before.
Those entries keep item 2's `EvidenceEntry(path, manifest, empty=False)`
shape, with its `owner`, `kind` and `delete` computed by the shared entry
(code review, step 2 round 1).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from tools.release_workflow import managed_evidence
from tools.release_workflow.managed_evidence import (
    ATTEMPT_LIMIT,
    MANIFEST_NAME,
    STANDALONE,
    VERSION_DOMAIN,
    EvidenceDirectory,
    EvidenceError,
    EvidenceFile,
    EvidenceKind,
    EvidenceManifest,
    EvidenceState,
    evidence_files,
    remove_managed,
    write_evidence,
)

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import datetime
    from pathlib import Path

    from tools.release_workflow.artifacts import ArtifactDeclaration, PreparedArtifacts
    from tools.release_workflow.managed_evidence import EvidenceDomain
    from tools.release_workflow.managed_files import ManagedTarget
    from tools.release_workflow.paths import ProjectIdentity

EVIDENCE_PREFIX = VERSION_DOMAIN.prefix

__all__ = [
    "ATTEMPT_LIMIT",
    "EVIDENCE_PREFIX",
    "MANIFEST_NAME",
    "STANDALONE",
    "EvidenceDirectory",
    "EvidenceEntry",
    "EvidenceError",
    "EvidenceFile",
    "EvidenceKind",
    "EvidenceManifest",
    "EvidenceState",
    "allocate",
    "evidence_files",
    "find_evidence",
    "remove_managed",
    "write_evidence",
]


@dataclass(frozen=True)
class EvidenceEntry:
    """Version evidence found in the artifact home, with its manifest when readable; `empty` marks an empty directory."""

    path: Path
    manifest: EvidenceManifest | None
    empty: bool = False

    @property
    def domain(self) -> EvidenceDomain:
        """Return the version domain."""
        return VERSION_DOMAIN

    @property
    def owner(self) -> str | None:
        """Return the recorded owner, or `None` when the manifest is unreadable."""
        return self._shared().owner

    @property
    def kind(self) -> EvidenceKind:
        """Classify the evidence for the next transition."""
        return self._shared().kind

    def delete(self, project: ProjectIdentity, remove: Callable[[ManagedTarget], None]) -> None:
        """Remove this residue, whatever part of it a failed cleanup left."""
        self._shared().delete(project, remove)

    def _shared(self) -> managed_evidence.EvidenceEntry:
        """Return the shared entry; an empty directory holds no name."""
        return managed_evidence.EvidenceEntry(self.path, VERSION_DOMAIN, self.manifest, () if self.empty else None)


def allocate(prepared: PreparedArtifacts, now: datetime, pid: int, *, attempts: int = ATTEMPT_LIMIT) -> ManagedTarget:
    """Create a new version evidence directory exclusively, taking the next free suffix."""
    return managed_evidence.allocate(prepared, now, pid, domain=VERSION_DOMAIN, attempts=attempts)


def find_evidence(declaration: ArtifactDeclaration) -> tuple[EvidenceEntry, ...]:
    """List the version evidence directories of the artifact home, by name, reading each manifest once."""
    return tuple(EvidenceEntry(entry.path, entry.manifest, empty=entry.held == ())
                 for entry in managed_evidence.find_all_evidence(declaration, domains=(VERSION_DOMAIN,)))


# eof
