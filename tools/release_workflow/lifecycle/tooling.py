"""Fingerprint the tooling that runs a release, and decide whether a modified one may run it.

Step 4 of v0.14.0 build-release-lifecycle (design decisions Q15, Q16 and Q29).
A fingerprint holds the tooling's HEAD, every tracked path that differs from
it, the untracked files Python or a launcher would load, and what Python would
load instead of the two bound review modules. The description written in a
release tag is captured with it but never compared: a tag another project
fetches changes it without changing the code. `recapture` therefore reuses it.

Each differing file is kept twice: its bytes, and the blob Git would store for
them. When the tooling releases itself, the second comparison is made as Git
sees the files, so another line ending of the same content is no change. A link
is kept by its target. A submodule is kept by its commit and its own differing
files, since Git reports the same status for any other commit.

An untracked input or an alternative refuses every release, since the
description cannot show it. A tracked difference needs a consumer's consent.
When the tooling releases itself, a difference in an executable input refuses,
whatever the consent; its other differences belong to the dirty policy.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field, replace
from types import MappingProxyType
from typing import TYPE_CHECKING

from tools.release_workflow.executable_inputs import (
    alternatives,
    inventory,
    is_executable_input,
)

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping, Sequence
    from pathlib import Path

    from tools.release_workflow.git_index import IndexEntry
    from tools.release_workflow.git_queries import GitQueries, StatusRecord

_NOT_A_FILE = "not a regular file"
_LINK_MODE = "120000"
_OPTION = "--allow-modified-tooling"


class ToolingRefusedError(ValueError):
    """The tooling is modified in a way this release does not accept: status 2."""

    exit_code = 2


@dataclass(frozen=True)
class SubmoduleState:
    """What a differing submodule holds: Git's flags for it, its commit, and its own differing files.

    The commit is `None` when the submodule is not checked out.
    """

    flags: str
    head: str | None
    tracked: Mapping[str, TrackedDifference]


@dataclass(frozen=True)
class TrackedDifference:
    """One tracked path that differs from HEAD, in the index, on disk or both.

    Attributes:
        code: Its porcelain status code.
        index: Its index entry, `None` when unmerged or removed.
        digest: The SHA-256 of its bytes on disk, `None` when absent.
        content: The blob Git would store for it, or the target of a link; `None` for anything else.
        original: The other side of a rename.
        submodule: Its state when it is a submodule.
    """

    code: str
    index: IndexEntry | None
    digest: str | None
    content: str | None
    original: str | None = None
    submodule: SubmoduleState | None = None


def working_digest(path: Path) -> str | None:
    """Hash a file's bytes, or tell an absent path from one that is no regular file, such as a linked folder."""
    if path.is_file():
        return hashlib.sha256(path.read_bytes()).hexdigest()
    return _NOT_A_FILE if path.exists() or path.is_symlink() else None


def _changes[T](kind: str, mine: Mapping[str, T], other: Mapping[str, T]) -> list[str]:
    """Name each path whose state differs from the other fingerprint's."""
    words = {(True, False): "appeared", (False, True): "disappeared", (True, True): "changed"}
    return [f"{path}: {kind} {words[path in mine, path in other]}"
            for path in sorted(mine.keys() | other.keys()) if mine.get(path) != other.get(path)]


def _contents(queries: GitQueries, records: Sequence[StatusRecord]) -> dict[str, str]:
    """Return what Git would store for each differing path: a link's target, or a file's blob id from one call.

    A link the index knows and the disk holds as a plain file, as Git writes it without link support, is left out:
    Git stores its bytes unfiltered, so its raw digest is exact.
    """
    found: dict[str, str] = {}
    files: list[str] = []
    for record in records:
        path = queries.cwd / record.path
        if path.is_symlink() or path.is_junction():
            found[record.path] = f"link to {path.readlink()}"
        elif path.is_file() and (record.index is None or record.index.mode != _LINK_MODE):
            files.append(record.path)
    return found | queries.content_ids(files)


def _submodule(queries: GitQueries, record: StatusRecord) -> SubmoduleState | None:
    """Read a differing submodule from its own checkout."""
    if record.submodule is None:
        return None
    inside = queries.submodule(record.path)
    if inside is None:
        return SubmoduleState(record.submodule, None, MappingProxyType({}))
    return SubmoduleState(record.submodule, inside.git.head_commit(cwd=inside.cwd), _tracked(inside))


def _tracked(queries: GitQueries) -> Mapping[str, TrackedDifference]:
    """Read every tracked path of a checkout that differs from its HEAD, with one status and at most one hash."""
    records = [record for record in queries.status() if not record.untracked]
    contents = _contents(queries, records)
    return MappingProxyType({
        record.path: TrackedDifference(record.code, record.index, working_digest(queries.cwd / record.path), contents.get(record.path), record.original,
                                       _submodule(queries, record))
        for record in records})


def _stored(change: TrackedDifference) -> TrackedDifference:
    """Leave out the bytes on disk where the stored content speaks for them, in a submodule too."""
    inside = None if change.submodule is None else replace(change.submodule, tracked=_as_stored(change.submodule.tracked))
    return replace(change, digest=change.digest if change.content is None else None, submodule=inside)


def _as_stored(tracked: Mapping[str, TrackedDifference]) -> Mapping[str, TrackedDifference]:
    """Return the differences as Git would store them."""
    return MappingProxyType({path: _stored(change) for path, change in tracked.items()})


@dataclass(frozen=True)
class ToolingFingerprint:
    """The code of one tooling checkout at one moment."""

    root: Path
    head: str
    description: str = field(compare=False)
    tracked: Mapping[str, TrackedDifference]
    untracked: Mapping[str, str | None]
    alternatives: tuple[str, ...]

    @classmethod
    def capture(cls, queries: GitQueries) -> ToolingFingerprint:
        """Read the checkout whose worktree root is the queries' directory, with one status, one index listing and one hash.

        A differing submodule adds a commit, a status and a hash of its own.
        """
        return cls._observe(queries, queries.describe())

    def recapture(self, queries: GitQueries) -> ToolingFingerprint:
        """Read the checkout again, keeping the description of the first capture instead of asking Git for a new one."""
        return self._observe(queries, self.description)

    @classmethod
    def _observe(cls, queries: GitQueries, description: str) -> ToolingFingerprint:
        """Read everything but the description."""
        root = queries.cwd
        tracked = _tracked(queries)
        indexed = frozenset(queries.git.index(cwd=root))
        loaded = {path: working_digest(root / path) for path in sorted(inventory(root).files - indexed)}
        return cls(root, queries.git.head_commit(cwd=root), description, tracked,
                   MappingProxyType({path: digest for path, digest in loaded.items() if digest is not None}),
                   tuple(path.relative_to(root).as_posix() for path in alternatives(root)))

    @property
    def changed_inputs(self) -> tuple[str, ...]:
        """Return the tracked differences that change an executable input, on either side of a rename."""
        sides = {side: None for path, change in self.tracked.items() for side in (path, change.original) if side is not None}
        return tuple(side for side in sides if is_executable_input(side))

    def differences(self, other: ToolingFingerprint, *, self_release: bool = False) -> tuple[str, ...]:
        """Name what changed since `other` was captured; the description is no part of it.

        For a `self_release`, a file counts as changed when Git would store something else for it, and HEAD is left
        out: the release itself moves it, so the caller checks that move.
        """
        mine, before = (_as_stored(side.tracked) if self_release else side.tracked for side in (self, other))
        moved = [] if self_release or self.head == other.head else [f"HEAD moved from {other.head} to {self.head}"]
        bound = _changes("an alternative of a bound module", dict.fromkeys(self.alternatives, ""), dict.fromkeys(other.alternatives, ""))
        return (*moved, *_changes("a tracked difference", mine, before),
                *_changes("an untracked executable input", self.untracked, other.untracked), *bound)


def accept_tooling(fingerprint: ToolingFingerprint, *, self_release: bool, opted_in: bool,
                   confirm: Callable[[str], bool] | None) -> tuple[str, ...]:
    """Accept the tooling for a release, and return what its report must say.

    Args:
        fingerprint: The tooling, captured after any tag fetch.
        self_release: The tooling is the project being released.
        opted_in: `--allow-modified-tooling` was given.
        confirm: The console prompt, or `None` when nobody can answer.

    Raises:
        ToolingRefusedError: The tooling is refused; the message names each file.
    """
    hidden = (*fingerprint.untracked, *fingerprint.alternatives)
    if hidden:
        msg = (f"the release tooling at {fingerprint.root} would load {', '.join(hidden)}, untracked there: "
               "no release can record such a file; commit or remove it")
        raise ToolingRefusedError(msg)
    if self_release:
        if fingerprint.changed_inputs:
            msg = f"the tooling releases itself, and its own code differs from its commit: {', '.join(fingerprint.changed_inputs)}; commit or undo it"
            raise ToolingRefusedError(msg)
        return ()
    if not fingerprint.tracked:
        return ()
    modified = f"the release tooling at {fingerprint.root} ({fingerprint.description}) is modified: {', '.join(fingerprint.tracked)}"
    if not opted_in:
        if confirm is None:
            msg = f"{modified}; commit or undo it, or pass {_OPTION}"
            raise ToolingRefusedError(msg)
        if not confirm(f"{modified}. Release with it?"):
            msg = f"{modified}; the release was declined"
            raise ToolingRefusedError(msg)
    return (f"warning: {modified}",)


# eof
