"""Put managed files back from what the disk holds, never over bytes the engine did not write.

Step 2 of v0.14.0 build-release-lifecycle (design section "Restoration rebuilt
from persisted evidence"). The process that restores a release is often not the
one that wrote it, so nothing here needs a live handle: a transaction's record
gives, for each file, the digest it held before, the digest the engine wrote and
the place it wrote to (`ExpectedFile`), and the evidence directories the
transaction owns give the original bytes.

`plan_restoration` reads everything first and changes nothing. It checks each
file's evidence against the record, then compares the file: at its baseline it
needs nothing, with the engine's bytes it gets a step, and with anything else
it is a conflict. So is a path that a link now leads somewhere else, whatever
that place holds. One conflict leaves the plan without any step. The steps run
in the reverse of the write order.

`restore_file` runs one step. The file is compared again immediately before the
write, so an edit made after the plan stops the restoration with
`RestorationConflictError` and keeps its content. A file already back is left
alone, so running a restoration again is safe.

`put_back` is that comparison and its write. The rollback inside a shared
managed transition uses it as well, with the bytes it still holds in memory.

Step 7 gives the checked restoration of a transaction two more things:
`read_file`, the comparison alone, for a file the engine never started to write,
and the steps a conflict `withheld`, so a report can name every file that is
not back yet.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from enum import Enum
from typing import TYPE_CHECKING, Protocol

from tools.release_workflow.managed_evidence import content_digest, file_digest
from tools.release_workflow.managed_files import ManagedWriteError, authorize_write

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping, Sequence
    from pathlib import Path

    from tools.release_workflow.managed_evidence import (
        EvidenceDomain,
        EvidenceEntry,
        EvidenceFile,
    )
    from tools.release_workflow.managed_files import ManagedTarget
    from tools.release_workflow.paths import ProjectIdentity

_ABSENT = "absent"


class FileState(Enum):
    """What a file holds, compared with what the engine wrote and what was there before."""

    WRITTEN = "the engine's content"
    BASELINE = "its original content"
    OTHER = "other content"


class RestorationPorts(Protocol):
    """The three managed writes a restoration needs, as `TransitionPorts` holds them."""

    @property
    def replace(self) -> Callable[[ManagedTarget, bytes], None]:
        """Return the atomic replacement of an existing file."""
        ...

    @property
    def create(self) -> Callable[[ManagedTarget, bytes], None]:
        """Return the publication that refuses an existing file."""
        ...

    @property
    def remove(self) -> Callable[[ManagedTarget], None]:
        """Return the removal of one file."""
        ...


@dataclass(frozen=True)
class ExpectedFile:
    """What a transaction's record says of one file it wrote: its digest before and after, `None` for absence.

    `physical` is where the engine wrote it, relative to the project root like
    `path`: `ManagedTarget.path`, with any link of the project followed.
    """

    path: str
    physical: str
    domain: EvidenceDomain
    baseline: str | None
    written: str | None


@dataclass(frozen=True)
class FileConflict:
    """A file the restoration must not touch: why, what the engine wrote, what is there, and the retained original."""

    path: Path
    reason: str
    expected: str
    found: str
    retained: Path | None

    def __str__(self) -> str:
        """Name the file, both values and what a person can put back."""
        original = "no verified original is retained" if self.retained is None else f"its original is retained at {self.retained}"
        return f"{self.path}: {self.reason} (expected {self.expected}, found {self.found}); {original}"


class RestorationConflictError(ValueError):
    """A file changed after the plan: nothing was written over it and no further step may run."""

    def __init__(self, conflict: FileConflict) -> None:
        """Keep the conflict for the report."""
        self.conflict = conflict
        super().__init__(str(conflict))


@dataclass(frozen=True)
class RestorationStep:
    """One file to put back: its place, what it must still hold and the evidence of its original."""

    project: ProjectIdentity
    expected: ExpectedFile
    evidence: EvidenceEntry
    copy: str | None

    @property
    def path(self) -> Path:
        """Return the file to put back."""
        return self.project.root / self.expected.path

    @property
    def retained(self) -> Path | None:
        """Return the retained copy, `None` when the file did not exist."""
        return None if self.copy is None else self.evidence.path / self.copy


@dataclass(frozen=True)
class RestorationPlan:
    """The first pass over every file: the steps in their order, the files already back and the conflicts.

    `steps` is empty as soon as there is one conflict; `withheld` then holds
    the steps the conflict stopped.
    """

    steps: tuple[RestorationStep, ...]
    at_baseline: tuple[Path, ...]
    conflicts: tuple[FileConflict, ...]
    withheld: tuple[RestorationStep, ...] = ()


def _compare(found: str | None, written: str | None, baseline: str | None) -> FileState:
    """Classify a digest; a file already at its baseline needs nothing, whatever the engine wrote."""
    if found == baseline:
        return FileState.BASELINE
    return FileState.WRITTEN if found == written else FileState.OTHER


def put_back(target: ManagedTarget, *, written: str | None, original: bytes | None, ports: RestorationPorts) -> FileState:
    """Put one file back if it still holds the `written` digest; return what it held just before.

    Only `FileState.WRITTEN` leads to a write: the original replaces the file,
    comes back while the path is still absent, or is an absence and the file is
    removed.
    """
    state = _compare(file_digest(target), written, content_digest(original))
    if state is not FileState.WRITTEN:
        return state
    if original is None:
        ports.remove(target)
    elif written is None:
        ports.create(target, original)
    else:
        ports.replace(target, original)
    return state


def _shown(digest: str | None) -> str:
    """Show a digest or an absence."""
    return _ABSENT if digest is None else f"SHA-256 {digest}"


@dataclass(frozen=True)
class FileReading:
    """What the disk holds for one file: how it compares, and its value or why it cannot be read."""

    state: FileState
    found: str
    readable: bool = True

    def __str__(self) -> str:
        """Show the value found, or the failure."""
        return self.found


def _authorize(project: ProjectIdentity, file: ExpectedFile) -> ManagedTarget:
    """Authorize a file only while its path still leads where the engine wrote it."""
    target = authorize_write(project, file.path)
    if target.path != project.root / file.physical:
        msg = f"its path now leads to {target.path}"
        raise ManagedWriteError(msg)
    return target


def read_file(project: ProjectIdentity, file: ExpectedFile) -> FileReading:
    """Compare one file where the engine writes it; a file that cannot be read holds other content, with the failure kept."""
    try:
        digest = file_digest(_authorize(project, file))
    except (ManagedWriteError, OSError) as exc:
        return FileReading(FileState.OTHER, f"unreadable: {exc}", readable=False)
    return FileReading(_compare(digest, file.written, file.baseline), _shown(digest))


@dataclass(frozen=True)
class _Source:
    """The evidence of one domain: its entry and its rows by path, Windows capitals included."""

    entry: EvidenceEntry
    files: Mapping[Path, Sequence[EvidenceFile]]


def _rows(project: ProjectIdentity, files: Sequence[EvidenceFile]) -> dict[Path, list[EvidenceFile]]:
    """Group the rows of a manifest by path, so a path recorded twice stays visible."""
    rows: dict[Path, list[EvidenceFile]] = {}
    for item in files:
        rows.setdefault(project.root / item.path, []).append(item)
    return rows


def _sources(project: ProjectIdentity, entries: Sequence[EvidenceEntry]) -> tuple[dict[EvidenceDomain, _Source], frozenset[EvidenceDomain]]:
    """Index each domain's readable evidence once, and name the domains with more than one, whose original is ambiguous."""
    readable = [(entry, entry.manifest) for entry in entries if entry.manifest is not None]
    counts = Counter(entry.domain for entry, _manifest in readable)
    sources = {entry.domain: _Source(entry, _rows(project, manifest.files)) for entry, manifest in readable}
    return sources, frozenset(domain for domain, count in counts.items() if count > 1)


def _defect(project: ProjectIdentity, source: _Source, expected: ExpectedFile) -> tuple[str | None, str | None]:
    """Cross-check one file's evidence with the record; return why it cannot be used, or the name of its copy."""
    rows = source.files.get(project.root / expected.path, ())
    if len(rows) != 1:
        return ("its evidence records it more than once" if rows else "its evidence does not record it"), None
    item, existed = rows[0], expected.baseline is not None
    if (item.exists, item.sha256) != (existed, expected.baseline):
        return "its evidence and the transaction's record disagree on its original", None
    if item.copy is None:
        return ("its evidence holds no copy of its original" if existed else None), None
    if not existed:
        return "its evidence holds a copy of a file it records as absent", None
    try:
        kept = content_digest(source.entry.read_copy(project, item.copy))
    except (ManagedWriteError, OSError) as exc:
        return f"its retained copy cannot be read: {exc}", None
    return (None, item.copy) if kept == expected.baseline else ("its retained copy does not hold its original", None)


def _refusal(file: ExpectedFile, reading: FileReading, source: _Source | None) -> str | None:
    """Say why a file with sound evidence, or none, still cannot be restored; `None` when it can or is already back."""
    if not reading.readable:
        return "it cannot be read where the engine wrote it"
    if reading.state is FileState.OTHER:
        return "it holds neither its original content nor what the engine wrote"
    if reading.state is FileState.WRITTEN and source is None:
        return f"its {file.domain.name}-transition evidence is missing"
    return None


def _classify(project: ProjectIdentity, source: _Source | None, file: ExpectedFile, *, ambiguous: bool) -> RestorationStep | FileConflict | None:
    """Return the step that puts one file back, the conflict that forbids it, or `None` when it is at its baseline."""
    reading = read_file(project, file)
    reason: str | None = None
    copy: str | None = None
    if ambiguous:
        reason = f"more than one {file.domain.name}-transition evidence claims it"
    elif source is not None:
        reason, copy = _defect(project, source, file)
    reason = reason or _refusal(file, reading, source)
    if reason is not None:
        retained = None if source is None or copy is None else source.entry.path / copy
        return FileConflict(project.root / file.path, reason, _shown(file.written), str(reading), retained)
    return None if reading.state is FileState.BASELINE or source is None else RestorationStep(project, file, source.entry, copy)


def plan_restoration(project: ProjectIdentity, entries: Sequence[EvidenceEntry], expected: Sequence[ExpectedFile]) -> RestorationPlan:
    """Classify every file a transaction wrote, reading each file and each copy once and writing nothing.

    Args:
        project: The project whose files are restored.
        entries: The evidence the transaction owns.
        expected: The files the transaction may have written, in their write
            order. A domain without readable evidence is accepted while all its
            files hold their baseline: it stopped before its first write.
    """
    sources, ambiguous = _sources(project, entries)
    steps: list[RestorationStep] = []
    at_baseline: list[Path] = []
    conflicts: list[FileConflict] = []
    for file in expected:
        result = _classify(project, sources.get(file.domain), file, ambiguous=file.domain in ambiguous)
        if result is None:
            at_baseline.append(project.root / file.path)
        elif isinstance(result, FileConflict):
            conflicts.append(result)
        else:
            steps.append(result)
    ordered = tuple(reversed(steps))
    if conflicts:
        return RestorationPlan((), tuple(at_baseline), tuple(conflicts), ordered)
    return RestorationPlan(ordered, tuple(at_baseline), ())


def restore_file(step: RestorationStep, *, ports: RestorationPorts) -> FileState:
    """Put one planned file back, comparing it and its retained copy again just before the write.

    Returns:
        `WRITTEN` when the file was put back, `BASELINE` when it already was.

    Raises:
        RestorationConflictError: The file or its copy changed since the plan;
            nothing was written.
        ManagedWriteError: The path no longer leads where the engine wrote, in
            which case nothing was written, or the write failed.
        OSError: A file or a copy cannot be read.
    """
    expected = step.expected
    target = _authorize(step.project, expected)
    original = None if step.copy is None else step.evidence.read_copy(step.project, step.copy)
    if content_digest(original) != expected.baseline:
        raise RestorationConflictError(FileConflict(step.path, "its retained copy changed since the restoration was planned",
                                                    _shown(expected.baseline), _shown(content_digest(original)), None))
    state = put_back(target, written=expected.written, original=original, ports=ports)
    if state is FileState.OTHER:
        raise RestorationConflictError(FileConflict(step.path, "it changed since the restoration was planned",
                                                    _shown(expected.written), str(read_file(step.project, expected)), step.retained))
    return state


# eof
