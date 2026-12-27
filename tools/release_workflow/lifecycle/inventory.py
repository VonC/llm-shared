"""Say which engine files of an artifact home can be deleted, with the size and digest of each.

Step 13 of v0.14.0 build-release-lifecycle (design section "Engine files in the
artifact home and their confirmed cleanup"; decisions Q04, Q11 and Q28). The
engine files are recognized by their name and their owner alone, as the pending
scan joined them:

- the files of a finished transaction, once the build its record names is
  proved ended: until then its launcher may still have to read the handoff;
- the handoff of an ordinary build, once the build its first line names is
  proved ended;
- an empty transaction directory, which a stop around the first or the last
  write of a record leaves.

Whatever is pending, unreadable or without a known owner is named and never
listed. Every other file of the home is ignored: the records of the cleanup
itself, admission files, notes and the evidence of a standalone writer.

`post` ends a release while its build still runs, but after the build read the
handoff. `consumed` names that one transaction, and the listing then holds its
files alone.

The files of a transaction are listed in the order they are deleted, so the
record, which proves the transaction finished, comes last.
"""

from __future__ import annotations

import contextlib
import hashlib
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING

from tools.release_workflow.lifecycle.preparation import TAG_MESSAGE
from tools.release_workflow.lifecycle.transaction import RECORD_NAME
from tools.release_workflow.managed_evidence import MANIFEST_NAME
from tools.release_workflow.windows_process import ProcessState

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping
    from pathlib import Path

    from tools.release_workflow.lifecycle.pending import KnownTransaction, RootState
    from tools.release_workflow.managed_evidence import EvidenceEntry
    from tools.release_workflow.windows_process import ProcessIdentity

    type Probe = Callable[[ProcessIdentity], ProcessState]


@dataclass(frozen=True)
class ListedFile:
    """One file as it was shown: its name in the artifact home, its size and its SHA-256."""

    name: str
    size: int
    sha256: str

    @classmethod
    def read(cls, home: Path, path: Path) -> ListedFile:
        """Read a file of the home as it is now."""
        content = path.read_bytes()
        return cls(path.relative_to(home).as_posix(), len(content), hashlib.sha256(content).hexdigest())


@dataclass(frozen=True)
class ListedTransaction:
    """The files of one finished transaction."""

    identifier: str
    files: tuple[ListedFile, ...]


@dataclass(frozen=True)
class EmptyDirectory:
    """An empty transaction directory, known by its name and its file-system identity."""

    name: str
    device: int
    inode: int

    @classmethod
    def read(cls, path: Path) -> EmptyDirectory:
        """Read the identity of a directory as it is now."""
        stat = path.stat()
        return cls(path.name, stat.st_dev, stat.st_ino)


def total(files: int, size: int, empties: int) -> str:
    """Count engine files with their total size, and empty directories when there are some."""
    counted = f"{files} engine {'file' if files == 1 else 'files'}, {size} bytes in all"
    return counted if not empties else f"{counted}, and {empties} empty {'directory' if empties == 1 else 'directories'}"


@dataclass(frozen=True)
class Listing:
    """What can be deleted, as it was shown; `kept` says what is not listed and why, for a person only."""

    transactions: tuple[ListedTransaction, ...] = ()
    builds: tuple[ListedFile, ...] = ()
    empties: tuple[EmptyDirectory, ...] = ()
    kept: tuple[str, ...] = ()

    @property
    def files(self) -> tuple[ListedFile, ...]:
        """Return every listed file."""
        return (*(item for listed in self.transactions for item in listed.files), *self.builds)

    @property
    def empty(self) -> bool:
        """Tell whether nothing can be deleted."""
        return not (self.transactions or self.builds or self.empties)

    def describe(self, home: Path) -> tuple[str, ...]:
        """Name each file by its path with its size, each empty directory with its identity, then the total."""
        files = self.files
        return (*(f"{home / item.name}: {item.size} bytes" for item in files),
                *(f"{home / item.name}: an empty directory, {item.device:x}-{item.inode:x}" for item in self.empties),
                total(len(files), sum(item.size for item in files), len(self.empties)))


@dataclass(frozen=True)
class Settled:
    """What a scan shows to be finished and no longer needed by any build, by name, before a file is read."""

    transactions: Mapping[str, KnownTransaction]
    builds: tuple[Path, ...] = ()
    empties: tuple[Path, ...] = ()
    kept: tuple[str, ...] = ()


def _needed(owner: ProcessIdentity | None, probe: Probe) -> str | None:
    """Say why a recorded build may still need its files; without one, or once it is proved ended, nothing does."""
    if owner is None:
        return None
    state = probe(owner)
    if state is ProcessState.DEAD:
        return None
    return f"its build, process {owner.pid}, {'still runs' if state is ProcessState.ALIVE else 'may still run'}"


def _transactions(state: RootState, probe: Probe, kept: list[str]) -> dict[str, KnownTransaction]:
    """Return the finished transactions no build needs, and name the others."""
    orphans = frozenset(orphan.identifier for orphan in state.orphans)
    found: dict[str, KnownTransaction] = {}
    for known in state.finished:
        why = "the files named above may be its own" if known.identifier in orphans else _needed(known.record.owner, probe)
        if why is None:
            found[known.identifier] = known
        else:
            kept.append(f"{known.directory}: the {known.record.kind} {known.identifier} is finished, but its files are not listed: {why}")
    return found


def _builds(state: RootState, probe: Probe, kept: list[str]) -> tuple[Path, ...]:
    """Return the handoffs whose ordinary build ended, and name the others."""
    found: list[Path] = []
    for handoff in state.builds:
        why = "it names no build, so nothing proves that its build ended" if handoff.owner is None else _needed(handoff.owner, probe)
        if why is None:
            found.append(handoff.path)
        else:
            kept.append(f"{handoff.path}: the handoff of an ordinary build is not listed: {why}")
    return tuple(found)


def settled(state: RootState, *, probe: Probe, consumed: str | None = None) -> Settled:
    """Choose what may be listed, and later what may still be deleted, from one scan."""
    kept = list(state.describe())
    if consumed is None:
        return Settled(_transactions(state, probe, kept), _builds(state, probe, kept), state.residue, tuple(kept))
    own = replace(state, finished=tuple(known for known in state.finished if known.identifier == consumed))
    # The build of this transaction still runs, but it has read its handoff.
    found = _transactions(own, lambda _owner: ProcessState.DEAD, kept)
    return Settled(found, kept=() if found else tuple(kept))


def _evidence_files(entry: EvidenceEntry) -> tuple[Path, ...]:
    """Return the copies an evidence directory's manifest names, then the manifest."""
    copies = () if entry.manifest is None else (item.copy for item in entry.manifest.files if item.copy is not None)
    return tuple(entry.path / name for name in dict.fromkeys((*copies, MANIFEST_NAME)))


def transaction_files(known: KnownTransaction) -> tuple[Path, ...]:
    """Return the files of a transaction that exist, in the order they are deleted.

    The handoff, the tag message, the evidence, then the record. The manifest
    of an evidence directory follows its copies: it names their owner.
    """
    evidence = (path for entry in known.evidence for path in _evidence_files(entry))
    handoff = () if known.handoff is None else (known.handoff,)
    return tuple(path for path in (*handoff, known.directory / TAG_MESSAGE, *evidence, known.directory / RECORD_NAME) if path.exists())


def listable(state: RootState, *, probe: Probe, consumed: str | None = None) -> Listing:
    """Read every file that can be deleted; what cannot be read is named instead, with the rest of its transaction."""
    found = settled(state, probe=probe, consumed=consumed)
    kept = list(found.kept)
    transactions: list[ListedTransaction] = []
    for identifier, known in found.transactions.items():
        try:
            files = tuple(ListedFile.read(known.directory.parent, path) for path in transaction_files(known))
        except OSError as exc:
            kept.append(f"{known.directory}: the files of {identifier} are not listed: {exc}")
        else:
            transactions.append(ListedTransaction(identifier, files))
    builds: list[ListedFile] = []
    for path in found.builds:
        try:
            builds.append(ListedFile.read(path.parent, path))
        except OSError as exc:
            kept.append(f"{path}: not listed: {exc}")
    empties: list[EmptyDirectory] = []
    for path in found.empties:
        try:
            empties.append(EmptyDirectory.read(path))
        except OSError as exc:
            kept.append(f"{path}: not listed: {exc}")
    return Listing(tuple(transactions), tuple(builds), tuple(empties), tuple(kept))


def counting_line(state: RootState, *, probe: Probe) -> str | None:
    """Count what can be deleted from the sizes alone, for a build that never asks; nothing to delete gives no line.

    A file that disappears meanwhile is not counted: this line never stops a build.
    """
    found = settled(state, probe=probe)
    sizes: list[int] = []
    for path in (*found.builds, *(path for known in found.transactions.values() for path in transaction_files(known))):
        with contextlib.suppress(OSError):
            sizes.append(path.stat().st_size)
    if not sizes and not found.empties:
        return None
    return f"{total(len(sizes), sum(sizes), len(found.empties))}, can be deleted: cleanup lists them, then asks"


# eof
