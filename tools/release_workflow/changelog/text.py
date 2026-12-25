"""Lines, line endings and fenced blocks of a changelog file, on bytes.

Step 3 of v0.14.0 changelog-management (design "Lines, line endings and
fenced blocks"; decisions Q05 and Q06):

- `split_lines` cuts the bytes after each line feed, so every line keeps its
  terminator, LF or CRLF, and the lines join back to the same bytes. A lone
  carriage return stays inside its line; the last line may have no
  terminator.
- `line_ending` reads the one line ending of a file. A file that mixes LF and
  CRLF fails naming its first differing line, and so does a file that must
  use the set's ending, an archive against its root. A file without a
  terminated line takes the expected ending, or LF, the ending of a new root.
- `FenceTracker` follows CommonMark fenced code blocks: three or more
  backticks or tildes, indented by at most three spaces, open a block that a
  fence of the same character, at least as long and followed only by spaces
  or tabs, closes. A backtick fence whose info string holds a backtick is an
  inline code span, not a fence. The lines of a block, its fences included,
  are never headings or links. A block still open at the end of the file
  fails naming its opening line and the fence that would close it, worded by
  `fence_never_closes`, which curated reading shares (Step 9).
- `ChangelogError` carries the status, 2 unless stated; `located` starts its
  message with the file and the line it names. `line_text` decodes one line
  for a grammar check, failing on bytes that are not UTF-8; `shown` renders a
  line for a message and never fails.

Every function is one pass over the lines: O(n) in the bytes of the file.
"""

from __future__ import annotations

import re
from enum import Enum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence

_FENCE = re.compile(rb" {0,3}(`{3,}|~{3,})(.*)")
_CLOSING_TAIL = re.compile(rb"[ \t]*")


class ChangelogError(ValueError):
    """A changelog that cannot be read or arranged, named by file and line: status 2 unless stated."""

    def __init__(self, message: str, *, exit_code: int = 2) -> None:
        """Keep the status for the handler that renders the failure."""
        self.exit_code = exit_code
        super().__init__(message)


class LineEnding(Enum):
    """The line ending of a changelog set, the root's: LF or CRLF."""

    _value_: bytes
    LF = b"\n"
    CRLF = b"\r\n"

    @property
    def terminator(self) -> bytes:
        """Return the bytes that end each line."""
        return self.value


def located(path: str, number: int, detail: str) -> str:
    """Start a message with the project-relative file and the 1-based line it names."""
    return f"{path}:{number}: {detail}"


def split_lines(content: bytes) -> tuple[bytes, ...]:
    """Cut the content after each line feed; the lines keep their terminators and join back to the content."""
    parts = content.split(b"\n")
    lines = [part + b"\n" for part in parts[:-1]]
    if parts[-1]:
        lines.append(parts[-1])
    return tuple(lines)


def ending_of(line: bytes) -> LineEnding | None:
    """Return the terminator of one line, or `None` for a last line without one."""
    if not line.endswith(b"\n"):
        return None
    return LineEnding.CRLF if line.endswith(b"\r\n") else LineEnding.LF


def strip_ending(line: bytes) -> bytes:
    """Return the line without its terminator; a lone carriage return is content and stays."""
    ending = ending_of(line)
    return line if ending is None else line[: -len(ending.terminator)]


def _differing(found: LineEnding, first: int, *, expected: bool) -> str:
    """Explain which ending the line should have had and why."""
    if expected:
        return (f"the set uses {found.name}, the line ending of its root CHANGELOG.md; every file of a generated set "
                "uses the root's line ending")
    return f"line {first} ends with {found.name}; a changelog file uses one line ending"


def line_ending(path: str, lines: Sequence[bytes], expected: LineEnding | None = None) -> LineEnding:
    """Return the one line ending of a file, failing at the first line that ends otherwise.

    Args:
        path: The project-relative file, named by a failure.
        lines: The file's lines, as `split_lines` returns them.
        expected: The set's line ending, the root's, when the file must use it, as an archive does.

    Returns:
        The expected ending, else the first terminated line's, else LF for a file without one.
    """
    found, first = expected, 0
    for index, line in enumerate(lines):
        ending = ending_of(line)
        if ending is None:
            continue
        if found is None:
            found, first = ending, index + 1
        elif ending is not found:
            reason = _differing(found, first, expected=expected is not None)
            raise ChangelogError(located(path, index + 1, f"ends with {ending.name}, but {reason}"))
    return LineEnding.LF if found is None else found


def line_text(path: str, number: int, line: bytes) -> str:
    """Decode one line without its terminator for a grammar check, failing on bytes that are not UTF-8."""
    try:
        return strip_ending(line).decode("utf-8")
    except UnicodeDecodeError as exc:
        detail = f"not UTF-8 at byte {exc.start + 1} of the line; a changelog file is UTF-8"
        raise ChangelogError(located(path, number, detail)) from exc


def shown(line: bytes) -> str:
    """Render a line for a message: without its terminator, bytes that are not UTF-8 escaped."""
    return strip_ending(line).decode("utf-8", errors="backslashreplace")


def _opening(text: bytes) -> bytes | None:
    """Return the run of backticks or tildes that opens a block on this line, or `None`."""
    match = _FENCE.fullmatch(text)
    if match is None:
        return None
    run: bytes = match[1]
    if run.startswith(b"`") and b"`" in match[2]:
        return None
    return run


def _closes(text: bytes, run: bytes) -> bool:
    """Tell whether this line closes the block opened by `run`: same character, as long at least, no info."""
    match = _FENCE.fullmatch(text)
    if match is None:
        return False
    fence: bytes = match[1]
    return fence[:1] == run[:1] and len(fence) >= len(run) and _CLOSING_TAIL.fullmatch(match[2]) is not None


def fence_never_closes(path: str, index: int, run: str) -> str:
    """Word the failure of a block still open at the end: its opening line, 0-based, and the fence that would close it."""
    detail = f"a fenced code block opens here and never closes, hiding every heading after it; close it with a line {run!r}"
    return located(path, index + 1, detail)


def _followed(path: str, lines: Sequence[bytes]) -> tuple[bool, ...]:
    """Tell for each line whether a fenced block holds it, failing on a block still open at the end of the file."""
    inside: list[bool] = []
    opened: tuple[int, bytes] | None = None
    for index, line in enumerate(lines):
        if opened is None and b"```" not in line and b"~~~" not in line:
            # Most lines hold no run a fence could open with: no pattern to match.
            inside.append(False)
            continue
        text = strip_ending(line)
        if opened is None:
            run = _opening(text)
            opened = None if run is None else (index, run)
            inside.append(run is not None)
        else:
            inside.append(True)
            opened = None if _closes(text, opened[1]) else opened
    if opened is not None:
        raise ChangelogError(fence_never_closes(path, opened[0], opened[1].decode("ascii")))
    return tuple(inside)


class FenceTracker:
    """Which lines of a file sit inside a fenced code block, its fences included, computed once."""

    __slots__ = ("_inside",)

    def __init__(self, path: str, lines: Sequence[bytes]) -> None:
        """Follow the fences over the lines, unless no line holds a run a fence could open with."""
        content = b"".join(lines)
        marked = b"```" in content or b"~~~" in content
        self._inside = _followed(path, lines) if marked else (False,) * len(lines)

    def inside(self, index: int) -> bool:
        """Tell whether the line at this 0-based index belongs to a fenced block."""
        return self._inside[index]


# eof
