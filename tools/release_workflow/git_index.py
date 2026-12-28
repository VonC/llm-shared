"""Read index entries, and replace the owned ones under Git's own index lock.

Step 3 of v0.14.0 build-release-lifecycle (design decision Q01). `IndexUpdate`
creates `index.lock` as Git does, so no other command can write the index
meanwhile. It compares each owned entry with its expected value on a private
copy, applies the changes there, writes the result into the lock file and
renames it over the index. Every other entry stays as it was.

A path cannot be a file and a directory at once, and `update-index` silently
drops the entries a new one displaces. An unrelated entry in the way is
therefore a conflict, unless the same update removes it.

An exception removes the lock this call created. A process killed in between
leaves it: the next call finds a lock, never deletes it, since nothing proves
whose it is, and names it with the remedy.
"""

from __future__ import annotations

import os
from contextlib import contextmanager, suppress
from dataclasses import dataclass
from typing import TYPE_CHECKING

from tools.release_workflow.git_calls import checked_id, private_index
from tools.release_workflow.git_environment import GitPolicyError

if TYPE_CHECKING:
    from collections.abc import Generator, Iterable, Mapping, Sequence
    from pathlib import Path
    from typing import BinaryIO

    from tools.release_workflow.git import GitExecutionContext
    from tools.release_workflow.git_calls import PrivateIndex

LIST_ENTRIES = ("ls-files", "--stage", "-z", "--")
_ENTRY_FIELDS = 3
_MODES = frozenset({"100644", "100755", "120000", "160000"})


@dataclass(frozen=True)
class IndexEntry:
    """The mode and object of one index entry; a stage above 0 is one side of an unmerged path."""

    mode: str
    object_id: str
    stage: int = 0


@dataclass(frozen=True)
class IndexChange:
    """One owned path with the entry it must hold and the one it takes; `None` is an absent entry."""

    path: str
    expected: IndexEntry | None
    intended: IndexEntry | None


@dataclass(frozen=True)
class IndexConflict:
    """One owned path whose entry is not the expected one, or an unrelated entry in the way of a new one."""

    path: str
    expected: IndexEntry | None
    found: IndexEntry | None


class IndexLockedError(GitPolicyError):
    """The index lock already exists: another Git command runs, or a stopped one left it."""

    exit_code = 1

    def __init__(self, lock: Path) -> None:
        """Name the lock file and what the person can do."""
        self.lock = lock
        super().__init__(
            f"The Git index is locked by {lock}. Another Git command may be running; if none is, a stopped one left "
            "this file: delete it, then try again",
        )


class IndexConflictError(GitPolicyError):
    """Owned entries differ from their expected values, or others are in the way, so no entry was changed."""

    exit_code = 1

    def __init__(self, conflicts: tuple[IndexConflict, ...]) -> None:
        """Keep every differing path for the caller's report."""
        self.conflicts = conflicts
        super().__init__(f"Index entries changed since they were recorded, or stand where a new one goes: {', '.join(item.path for item in conflicts)}")


def parse_listing(output: str) -> dict[str, IndexEntry]:
    """Read every `ls-files --stage -z` record; an unmerged path keeps its lowest stage, never equal to a merged entry."""
    found: dict[str, IndexEntry] = {}
    for record in filter(None, output.split("\0")):
        details, separator, path = record.partition("\t")
        fields = details.split(" ")
        if not separator or len(fields) != _ENTRY_FIELDS or not fields[2].isdigit():
            msg = f"Git did not report a valid index entry: {record[:80]!r}"
            raise GitPolicyError(msg)
        found.setdefault(path, IndexEntry(fields[0], checked_id(fields[1]), int(fields[2])))
    return found


def parse_entries(paths: Sequence[str], output: str) -> dict[str, IndexEntry | None]:
    """Read the records of exact paths, an absent path giving `None` and the content of a directory being left out."""
    found = parse_listing(output)
    return {path: found.get(path) for path in paths}


def _directories(path: str) -> set[str]:
    """Return every directory above a path."""
    return {path[:position] for position, character in enumerate(path) if character == "/"}


def displaced(names: Iterable[str], entries: Mapping[str, IndexEntry | None]) -> list[str]:
    """Return the names outside `entries` that Git would drop to write them: below a new file, or a file above one."""
    written = {path for path, entry in entries.items() if entry is not None}
    above = {directory for path in written for directory in _directories(path)}
    return [name for name in names if name not in entries and (name in above or not written.isdisjoint(_directories(name)))]


def _record(path: str, entry: IndexEntry | None, width: int) -> str:
    """Write one record, refusing a name, stage, mode or id Git could read as something else."""
    if not path or "\0" in path:
        msg = f"Not an index path: {path!r}"
        raise GitPolicyError(msg)
    if entry is None:
        return f"0 {'0' * width}\t{path}\0"
    if entry.stage or entry.mode not in _MODES:
        msg = f"Not a writable index entry of {path}: {entry.mode} at stage {entry.stage}"
        raise GitPolicyError(msg)
    if len(checked_id(entry.object_id)) != width:
        msg = f"Not an object id of this repository for {path}: {entry.object_id}"
        raise GitPolicyError(msg)
    return f"{entry.mode} {entry.object_id}\t{path}\0"


def index_records(entries: Mapping[str, IndexEntry | None], *, width: int) -> bytes:
    """Write `update-index -z --index-info` records, removals first so that a file can replace a directory.

    `width` is the length of the repository's object ids: Git checks it on a
    removal too.
    """
    written = {path for path, entry in entries.items() if entry is not None}
    nested = [path for path in written if not written.isdisjoint(_directories(path))]
    if nested:
        msg = f"An index path cannot be a file and a directory: {', '.join(sorted(nested))}"
        raise GitPolicyError(msg)
    ordered = sorted(entries.items(), key=lambda item: item[1] is not None)
    return "".join(_record(path, entry, width) for path, entry in ordered).encode("utf-8")


@dataclass(frozen=True)
class _HeldLock:
    """The lock file this call created, recognized by its file identity."""

    path: Path
    stream: BinaryIO
    identity: tuple[int, int]


@contextmanager
def _index_lock(path: Path) -> Generator[_HeldLock]:
    """Create the lock file exclusively and remove it on the way out, unless it was renamed over the index.

    The identity check keeps the removal away from a lock another command
    created right after that rename.
    """
    try:
        descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_BINARY)
    except FileExistsError as exc:
        raise IndexLockedError(path) from exc
    try:
        identity = _identity(os.fstat(descriptor))
        held = _HeldLock(path, os.fdopen(descriptor, "wb"), identity)
    except BaseException:
        _abandon(path, descriptor)
        raise
    try:
        yield held
    finally:
        held.stream.close()
        _remove(path, held.identity)


def _identity(status: os.stat_result) -> tuple[int, int]:
    """Return what tells one file from another that takes its name."""
    return status.st_dev, status.st_ino


def _abandon(path: Path, descriptor: int) -> None:
    """Close and delete a lock file whose setup failed.

    Windows lets nobody replace a file that is open this way, so until the
    descriptor closes, the path still leads to the file this call created.
    """
    try:
        identity = _identity(path.stat())
    finally:
        with suppress(OSError):
            os.close(descriptor)
    _remove(path, identity)


def _remove(path: Path, identity: tuple[int, int]) -> None:
    """Delete the lock file only while it is the one this call created."""
    try:
        current = _identity(path.stat())
    except FileNotFoundError:
        return
    if current == identity:
        path.unlink()


def _publish(held: _HeldLock, content: bytes, index: Path) -> None:
    """Write the prepared index into the lock file, flush it to disk and rename it over the index."""
    with held.stream as stream:
        stream.write(content)
        stream.flush()
        os.fsync(stream.fileno())
    held.path.replace(index)


@dataclass(frozen=True)
class IndexUpdate:
    """Replace owned index entries of one worktree, all of them or none."""

    git: GitExecutionContext
    cwd: Path

    def _read(self, private: PrivateIndex) -> dict[str, IndexEntry]:
        """Return every entry of the private copy, from one call."""
        return parse_listing(private.run(LIST_ENTRIES, cwd=self.cwd))

    def _write(self, private: PrivateIndex, entries: Mapping[str, IndexEntry | None], width: int) -> None:
        """Apply the intended entries to the private copy, in one call."""
        private.run(["update-index", "-z", "--index-info"], cwd=self.cwd, stream=index_records(entries, width=width))

    def apply(self, changes: Sequence[IndexChange]) -> None:
        """Compare every owned entry with its expected value, then replace them together.

        Raises:
            IndexLockedError: `index.lock` exists; it is left in place.
            IndexConflictError: An entry differs from its expected value, or an
                unrelated one would be displaced; none changed.
            GitPolicyError: Git refused the change; the index is unchanged.
            OSError: The index cannot be read or replaced; it is unchanged.
        """
        if not changes:
            return
        _, git_directory, _ = self.git.metadata(cwd=self.cwd)
        index = git_directory / "index"
        with _index_lock(git_directory / "index.lock") as held, private_index(self.git, index) as private:
            found = self._read(private)
            intended = {change.path: change.intended for change in changes}
            conflicts = (*(IndexConflict(change.path, change.expected, found.get(change.path))
                           for change in changes if found.get(change.path) != change.expected),
                         *(IndexConflict(path, None, found[path]) for path in displaced(found, intended)))
            if conflicts:
                raise IndexConflictError(conflicts)
            known = next((entry for entry in (*found.values(), *intended.values()) if entry is not None), None)
            if known is None:
                return  # Nothing can be removed from an empty index, whose object format nothing tells.
            self._write(private, intended, len(known.object_id))
            _publish(held, private.path.read_bytes(), index)


# eof
