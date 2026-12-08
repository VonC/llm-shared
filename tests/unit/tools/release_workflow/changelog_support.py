"""Shared changelog builders: file sets with LF or CRLF and llm-shared-shaped sections.

Step 3 of v0.14.0 changelog-management (plan decision Q09: file sets, settings
and planning inputs, extended by Steps 7 and 10). A test writes its text once
with LF and `encoded` turns it into UTF-8 bytes with the line ending under
test, so every case runs with both endings:

- `HEADER` is a shortened llm-shared `changelog-header.md`.
- `released` and `unreleased` write sections as the engine does: the heading,
  one empty line, the notes and a commit list, then one empty line.
- `root_text` and `archive_text` assemble a root (header, empty line, optional
  link block) and an archive (range title, link back) around sections.
- `archive_range` declares the archive of a range with its file.
- `digit_limit` pins Python's integer digit limit to its smallest value, 640,
  and yields a version number one digit longer, whatever the interpreter's
  own setting.

Step 5 adds what the Perl differential corpus and its replay test share:
`CORPUS_SOURCES`, the project-relative source files whose behavior the
recorded Perl results stand for, and `source_digest`, the SHA-256 of a
source read with CRLF as LF, so a clean LF checkout and a clean CRLF
checkout give the same digest.
"""

from __future__ import annotations

import hashlib
import sys
from contextlib import contextmanager
from typing import TYPE_CHECKING

from tools.release_workflow.changelog.settings import ArchiveRange
from tools.release_workflow.changelog.text import LineEnding
from tools.release_workflow.sources.model import VersionToken

if TYPE_CHECKING:
    from collections.abc import Generator, Sequence

HEADER = (
    "# LLM-Shared workflow tools\n"
    "\n"
    "Shared instructions, skills, scripts, and Python tools that drive an LLM\n"
    "project from a raw idea through requirement, design, plan, and a tagged\n"
    "release.\n"
)
HASH = "0123456789abcdef0123456789abcdef01234567"
CORPUS_SOURCES = ("tools/release_workflow/changelog/rules.py", "tools/release_workflow/changelog/legacy_rules.py")
BODY = "Consumer runs choose their budgets.\n\n### Features\n\n- feat: share the stopwatch\n"
DIGIT_LIMIT = 640


@contextmanager
def digit_limit() -> Generator[str]:
    """Pin the integer digit limit to `DIGIT_LIMIT`, yield a number of one digit more, then restore the limit."""
    previous = sys.get_int_max_str_digits()
    sys.set_int_max_str_digits(DIGIT_LIMIT)
    try:
        yield "1" * (DIGIT_LIMIT + 1)
    finally:
        sys.set_int_max_str_digits(previous)


def encoded(text: str, ending: LineEnding = LineEnding.LF) -> bytes:
    """Encode LF text as UTF-8 with the requested line ending."""
    return text.replace("\n", ending.terminator.decode("ascii")).encode("utf-8")


def archive_range(first: str, last: str) -> ArchiveRange:
    """Declare the archive of `first` to `last` with its `docs/CHANGELOG.v<first>-v<last>.md` file."""
    low, high = VersionToken.parse(first), VersionToken.parse(last)
    return ArchiveRange(low, high, f"docs/CHANGELOG.v{low}-v{high}.md")


def released(version: str, title: str = "Groundhog Shares the Stopwatch", *, date: str | None = "2026-11-12",
             body: str = BODY) -> str:
    """Write a released section: its heading, an empty line, the body and one empty separator line."""
    stamp = "" if date is None else f" - {date}"
    return f"## [v{version}]{stamp} - {title}\n\n{body}\n"


def unreleased(version: str, title: str = "Next Steps", *, commit: str | None = None, body: str = BODY) -> str:
    """Write the unreleased section of `version` (`X.Y.Z` or `X.Y.Z-SNAPSHOT`), with a hash when given."""
    suffix = "" if commit is None else f" - {commit}"
    return f"## [v{version} unreleased] {title}{suffix}\n\n{body}\n"


def link_block(links: Sequence[ArchiveRange]) -> str:
    """Write the root's link block for `links`, in the order given, or nothing without links."""
    if not links:
        return ""
    return "Older releases:\n\n" + "".join(f"- [v{link.first} to v{link.last}]({link.file})\n" for link in links) + "\n"


def root_text(sections: Sequence[str], links: Sequence[ArchiveRange] = (), header: str = HEADER) -> str:
    """Assemble a generated root: the header, one empty line, the link block, then the sections."""
    return header + "\n" + link_block(links) + "".join(sections)


def archive_text(archive: ArchiveRange, sections: Sequence[str]) -> str:
    """Assemble a generated archive: its range title, the link back, then the sections."""
    preamble = f"# Changelog v{archive.first} to v{archive.last}\n\nNewer releases: [CHANGELOG.md](../CHANGELOG.md)\n\n"
    return preamble + "".join(sections)


def source_digest(content: bytes) -> str:
    """Return the SHA-256 of a source file's bytes read with CRLF as LF."""
    return hashlib.sha256(content.replace(b"\r\n", b"\n")).hexdigest()


# eof
