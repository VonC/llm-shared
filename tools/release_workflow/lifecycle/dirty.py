r"""Sort the differences of the worktree into managed, exempt and unrelated ones, and refuse what a release cannot keep.

Step 8 of v0.14.0 build-release-lifecycle. A managed path is one the release
plans to read or write as its own: any difference there refuses the release, and
neither a pattern nor the option covers it. An exempt path matches a line of the
project's `.exempt-files`: it is listed and does not count. Everything else is
unrelated, and needs `--allow-unrelated-dirty`.

A rename or a copy has two sides. One managed side makes it a managed
difference. It is exempt only when both sides are, since a pattern about the new
name says nothing about the file that is gone. Even with the option, an unmerged
path refuses: it has no single index entry to keep.

Names of managed paths ignore case, as Windows does: Git may spell a path
otherwise than the project's configuration.

Each line of `.exempt-files` that is neither blank nor a comment is a regular
expression, compiled once as it is written: its flags and comments keep the
meaning Python gives them. It is searched at the end of the root-relative path.

Step 9 adds `captured`, which turns differences into what a transaction records
of them, before its first write and again when its gate starts.

Step 12: a snapshot sorts the same way and keeps unrelated work without an
option; `kind` names what refuses in the messages.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING

from tools.release_workflow.lifecycle.record import KeptPath, Kind
from tools.release_workflow.lifecycle.tooling import working_digest

if TYPE_CHECKING:
    from collections.abc import Collection, Iterable, Sequence
    from pathlib import Path

    from tools.release_workflow.git_queries import StatusRecord

EXEMPT_FILE = ".exempt-files"
OPTION = "--allow-unrelated-dirty"


class DirtyError(ValueError):
    """The worktree holds a difference this release does not accept: status 2."""

    exit_code = 2


@dataclass(frozen=True)
class KeptWork:
    """The differences a release leaves as they are."""

    exempt: tuple[StatusRecord, ...] = ()
    unrelated: tuple[StatusRecord, ...] = ()

    def describe(self, kind: Kind = Kind.RELEASE) -> tuple[str, ...]:
        """Name each difference on its own line, and what leaves it out."""
        return (*(f"exempt by {EXEMPT_FILE}: {_spelled(record)}" for record in self.exempt),
                *(f"left out of the {kind}: {_spelled(record)}" for record in self.unrelated))


def _spelled(record: StatusRecord) -> str:
    """Name a difference with its status code and its other side."""
    return f"{record.path} ({record.code})" if record.original is None else f"{record.path} ({record.code}, from {record.original})"


def _listed(records: Iterable[StatusRecord]) -> str:
    """Join the names of several differences."""
    return ", ".join(_spelled(record) for record in records)


def _compiled(number: int, line: str) -> re.Pattern[str]:
    """Compile one line, unchanged."""
    try:
        return re.compile(line)
    except re.error as exc:
        msg = f"{EXEMPT_FILE} line {number}, {line!r}, is not a regular expression: {exc}; correct it"
        raise DirtyError(msg) from exc


def read_exemptions(root: Path) -> tuple[re.Pattern[str], ...]:
    """Read the project's `.exempt-files`; without one, nothing is exempt.

    Raises:
        DirtyError: The file is not UTF-8, or one of its lines does not compile.
    """
    path = root / EXEMPT_FILE
    if not path.is_file():
        return ()
    try:
        lines = path.read_text(encoding="utf-8-sig").split("\n")
    except UnicodeDecodeError as exc:
        msg = f"{path} is not valid UTF-8: {exc}; save it as UTF-8"
        raise DirtyError(msg) from exc
    return tuple(_compiled(number, line) for number, line in enumerate(lines, 1) if line.strip() and not line.lstrip().startswith("#"))


def _ends_with(path: str, pattern: re.Pattern[str]) -> bool:
    """Tell whether a match of the pattern reaches the end of the path, starting from the leftmost match."""
    found = pattern.search(path)
    return found is not None and any(pattern.fullmatch(path, start) for start in range(found.start(), len(path) + 1))


def assess(status: Sequence[StatusRecord], managed: Collection[str], exempt: Sequence[re.Pattern[str]], *, allowed: bool,
           kind: Kind = Kind.RELEASE) -> KeptWork:
    """Sort one status listing, in one pass, and return what the release keeps as it is.

    Args:
        status: Every difference of the worktree, untracked files included.
        managed: The root-relative paths of the plans.
        exempt: What `read_exemptions` returned.
        allowed: `--allow-unrelated-dirty` was given, or the caller needs no option.
        kind: What the caller makes.

    Raises:
        DirtyError: A difference refuses the release; the message names each one.
    """
    names = {name.casefold() for name in managed}
    touched: list[StatusRecord] = []
    ignored: list[StatusRecord] = []
    unrelated: list[StatusRecord] = []
    for record in status:
        sides = [side for side in (record.path, record.original) if side is not None]
        if any(side.casefold() in names for side in sides):
            touched.append(record)
        elif all(any(_ends_with(side, pattern) for pattern in exempt) for side in sides):
            ignored.append(record)
        else:
            unrelated.append(record)
    _refuse(touched, unrelated, allowed=allowed, kind=kind)
    return KeptWork(tuple(ignored), tuple(unrelated))


def captured(root: Path, records: Iterable[StatusRecord]) -> tuple[KeptPath, ...]:
    """Record each difference with the digest of what the disk holds now, `None` when absent."""
    return tuple(KeptPath(record.path, record.code, record.index, working_digest(root / record.path), record.original) for record in records)


def _refuse(touched: Sequence[StatusRecord], unrelated: Sequence[StatusRecord], *, allowed: bool, kind: Kind) -> None:
    """Refuse managed differences first, then unrelated ones nobody allowed, then those that cannot be kept."""
    if touched:
        msg = f"files the {kind} writes or reads differ from the last commit: {_listed(touched)}; prepare and commit them first"
        raise DirtyError(msg)
    if unrelated and not allowed:
        msg = (f"the worktree holds changes that are not part of the release: {_listed(unrelated)}; commit them, set them aside, "
               f"or pass {OPTION} to leave them as they are")
        raise DirtyError(msg)
    unmerged = [record for record in unrelated if record.unmerged]
    if unmerged:
        msg = f"unmerged paths cannot be left as they are: {_listed(unmerged)}; resolve them first"
        raise DirtyError(msg)


# eof
