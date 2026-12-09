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

Step 7 adds the placement inputs: `changelog_settings` declares
generated-mode archives and `recent-from`, `parsed` parses a file written
with `encoded`, `released_sections` writes the sections of several versions
newest first, and `release_history` observes one eligible `v<version>` tag
per commit through the repository simulation.

Step 9 adds the curated project: `curated_settings` declares curated-mode
archives and `recent-from`, `write_project` writes `version.txt` and the
changelog files under a folder, and `curated_inputs` writes a
`CuratedProject`, declares its tags (workspace-halo's by default, HEAD one
commit after `v0.0.24`) and reads its inputs as curated mode does.
"""

from __future__ import annotations

import hashlib
import sys
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING

from tests.unit.tools.release_workflow.changelog_history_support import (
    WORKSPACE_HALO,
    Tag,
    repository,
)
from tools.release_workflow.changelog.curated import read_inputs
from tools.release_workflow.changelog.document import parse_generated_file
from tools.release_workflow.changelog.settings import (
    ArchiveRange,
    ChangelogSettings,
    Mode,
)
from tools.release_workflow.changelog.text import LineEnding
from tools.release_workflow.sources.model import VersionToken

if TYPE_CHECKING:
    from collections.abc import Generator, Mapping, Sequence
    from pathlib import Path

    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow.changelog.curated import CuratedInputs
    from tools.release_workflow.changelog.document import ParsedFile
    from tools.release_workflow.tags import ReleaseHistoryResult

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


def changelog_settings(*ranges: tuple[str, str], recent_from: str | None = None) -> ChangelogSettings:
    """Declare generated-mode settings: the archives of the ranges, sorted as the loader sorts them, and `recent-from`."""
    recent = None if recent_from is None else VersionToken.parse(recent_from)
    archives = sorted((archive_range(first, last) for first, last in ranges), key=lambda archive: archive.first.key)
    return ChangelogSettings(Mode.GENERATED, recent, tuple(archives))


def parsed(path: str, text: str, ending: LineEnding = LineEnding.LF) -> ParsedFile:
    """Parse LF text, encoded with the line ending, as a generated root or archive."""
    return parse_generated_file(path, encoded(text, ending))


def released_sections(versions: Sequence[str]) -> list[str]:
    """Write the released sections of the versions, newest first as a generated file holds them."""
    return [released(version) for version in sorted(versions, key=lambda version: VersionToken.parse(version).key, reverse=True)]


def release_history(sandbox: GitSandbox, cwd: Path, versions: Sequence[str]) -> ReleaseHistoryResult:
    """Observe a history with one eligible `v<version>` tag per commit, in the order given, HEAD one commit later."""
    declared = [Tag(f"v{version}", f"c{number}") for number, version in enumerate(versions, 1)]
    history, _ = repository(sandbox, cwd, len(versions) + 1, declared).observe(VersionToken.parse("99.0.0"))
    return history


def curated_settings(*ranges: tuple[str, str], recent_from: str | None = None) -> ChangelogSettings:
    """Declare curated-mode settings: the archives of the ranges and `recent-from`."""
    return replace(changelog_settings(*ranges, recent_from=recent_from), mode=Mode.CURATED)


def write_project(root: Path, files: Mapping[str, str], *, version: str, ending: LineEnding = LineEnding.LF) -> None:
    """Write `version.txt` with the version and a title, then each file's LF text in the line ending, folders created."""
    (root / "version.txt").write_bytes(f"{version} -- Next Steps\n".encode())
    for path, text in files.items():
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(encoded(text, ending))


@dataclass(frozen=True)
class CuratedProject:
    """A curated project to write: its files, settings, `version.txt` version, tags and history length."""

    files: Mapping[str, str]
    settings: ChangelogSettings = field(default_factory=curated_settings)
    version: str = "0.0.25-SNAPSHOT"
    declared: Sequence[Tag] = WORKSPACE_HALO
    length: int = 6
    side: Mapping[str, str] | None = None
    ending: LineEnding = LineEnding.LF


def curated_inputs(sandbox: GitSandbox, root: Path, project: CuratedProject) -> CuratedInputs:
    """Write the project under `root`, declare its history, then read its inputs as curated mode does."""
    write_project(root, project.files, version=project.version, ending=project.ending)
    git = repository(sandbox, root, project.length, project.declared, side=project.side).git
    return read_inputs(root, project.settings, git)


# eof
