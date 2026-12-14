"""Changelog files as a preamble and sections of exact bytes, and their arrangement.

Step 3 of v0.14.0 changelog-management (design "Preambles of generated files"
and "Sections as byte spans"; decisions Q04 to Q07; requirement Q04, Q13 and
Q21):

- Parsing splits a file into its preamble, every byte before the first
  level-two heading outside fenced blocks, and its sections: each the exact
  bytes from its heading to the byte before the next heading or the end of
  the file, trailing blank and space-only lines included. A generated file
  uses one line ending, the set's when given (an archive gets its root's),
  and accepts only the generated heading forms. A curated file is never
  written: it keeps its first line ending, reads a heading naming no version
  as a plain boundary and refuses a versioned-looking heading outside its
  forms. A fence left open fails in both modes. Step 9 adds
  `read_curated_file`, curated validation's lenient read: it names every
  heading outside the curated forms, in file order, reads each as a boundary
  naming no version, and, above a fence left open, still reads every line
  before it, returning the fence's failure beside them. Its fences are those
  `curated_blocks` reads, inside list items and block quotes too, so its
  headings and the links curated validation reads agree on them.
- The root preamble is the header of `changelog-header.md`, its endings
  normalized and its trailing blank lines removed, one empty line, then,
  when an archive is linked, `Older releases:`, one empty line, one link per
  archive, newest range first, and one empty line. The archive preamble is
  its range title, one empty line, the link back and one empty line. An
  existing root preamble of another shape, a link whose first version is
  higher than its last or that is not wholly older than the one above it
  included, fails naming the line, what the grammar expects there and the
  header, since the engine owns those lines;
  an archive preamble that differs fails naming each line to insert, replace
  or remove and showing both lines ready to type. Neither is rewritten.
- `arrange` copies every existing span verbatim: one ending with its line
  ending is followed directly by the next heading, one without that must be
  followed is refused naming its file and last line. Only `Generated`
  material takes the canonical layout: one empty line before another
  section, its last line ending at the end of the file.
- `same_as_generated` compares a present span with generated content, both
  without their trailing blank lines.

Spans are compared and copied as bytes; text is decoded only for the heading
grammar and for messages. Each pass is linear in the bytes of the file; the
archive preamble comparison aligns its lines with the four expected ones.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from difflib import SequenceMatcher
from itertools import zip_longest
from typing import TYPE_CHECKING

from tools.release_workflow.changelog.curated_blocks import read_blocks
from tools.release_workflow.changelog.headings import (
    HeadingError,
    SectionKind,
    VersionKey,
    is_level_two,
    parse_curated,
    parse_generated,
    version_number,
)
from tools.release_workflow.changelog.settings import ArchiveRange
from tools.release_workflow.changelog.text import (
    ChangelogError,
    FenceTracker,
    LineEnding,
    ending_of,
    line_ending,
    line_text,
    located,
    shown,
    split_lines,
    strip_ending,
)
from tools.release_workflow.sources.model import VersionToken

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

    from tools.release_workflow.changelog.curated_blocks import Blocks

type _Classify = Callable[[str, int, bytes], tuple[SectionKind, VersionKey | None]]

_OLDER = b"Older releases:"
_NEWER = b"Newer releases: [CHANGELOG.md](../CHANGELOG.md)"
_LINK = re.compile(rb"- \[v([0-9.]+) to v([0-9.]+)\]\((docs/CHANGELOG\.v[0-9.]+-v[0-9.]+\.md)\)")
_RELEASE = re.compile(rb"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
_LINK_FORM = "a link like '- [vA.B.C to vD.E.F](docs/CHANGELOG.vA.B.C-vD.E.F.md)'"
_FORWARD = "a link to a range whose first version is not higher than its last, as a declared archive range"
_EMPTY = "an empty line"
_ROOT_OWNED = ("the engine owns every line before the first section (the header of changelog-header.md, one empty "
               "line, then the archive links) and never rewrites them: make the file agree with changelog-header.md")


@dataclass(frozen=True)
class Section:
    """One section: its file, heading line (1-based), kind, version key and exact bytes."""

    path: str
    line: int
    kind: SectionKind
    key: VersionKey | None
    span: bytes


@dataclass(frozen=True)
class ParsedFile:
    """One changelog file: its path, line ending, preamble bytes and sections in file order."""

    path: str
    ending: LineEnding
    preamble: bytes
    sections: tuple[Section, ...]


@dataclass(frozen=True)
class CuratedRead:
    """A curated file as validation reads it: the lines parsed, each heading refused, a fence left open, its blocks."""

    parsed: ParsedFile
    refused: tuple[str, ...]
    unclosed: str | None
    blocks: Blocks


@dataclass(frozen=True)
class Generated:
    """Newly generated section bytes in the set's line ending, which `arrange` lays out canonically."""

    content: bytes


def _parse(path: str, lines: Sequence[bytes], ending: LineEnding, classify: _Classify,
           fenced: Sequence[bool] | None = None) -> ParsedFile:
    """Cut the lines, which join back to the content, at each level-two heading outside fenced blocks, classifying each.

    `fenced` tells, per line, whether a fenced block holds it, as curated reading finds them; without it,
    `FenceTracker` finds them.
    """
    content = b"".join(lines)
    if fenced is None:
        fences = FenceTracker(path, lines)
        fenced = [fences.inside(index) for index in range(len(lines))]
    starts: list[tuple[int, int, SectionKind, VersionKey | None]] = []
    offset = 0
    for index, line in enumerate(lines):
        if not fenced[index] and is_level_two(line):
            starts.append((offset, index + 1, *classify(path, index + 1, line)))
        offset += len(line)
    bounds = [start[0] for start in starts] + [len(content)]
    sections = tuple(Section(path, number, kind, key, content[begin:end])
                     for (begin, number, kind, key), end in zip(starts, bounds[1:], strict=True))
    return ParsedFile(path, ending, content[: bounds[0]], sections)


def _generated(path: str, number: int, line: bytes) -> tuple[SectionKind, VersionKey | None]:
    """Classify a heading of a generated file, refusing any other form."""
    text = line_text(path, number, line)
    try:
        heading = parse_generated(text)
    except HeadingError as exc:
        raise ChangelogError(located(path, number, f"{text!r}: {exc}")) from exc
    return heading.kind, heading.key


def _curated(path: str, number: int, line: bytes) -> tuple[SectionKind, VersionKey | None]:
    """Classify a heading of a curated file, a heading naming no version included."""
    text = line_text(path, number, line)
    try:
        heading = parse_curated(text)
    except HeadingError as exc:
        raise ChangelogError(located(path, number, f"{text!r}: {exc}")) from exc
    return (SectionKind.NO_VERSION, None) if heading.key is None else (SectionKind.CURATED, heading.key)


def parse_generated_file(path: str, content: bytes, ending: LineEnding | None = None) -> ParsedFile:
    """Parse a generated root or archive; `ending` is the set's, the root's, when the file must use it."""
    lines = split_lines(content)
    return _parse(path, lines, line_ending(path, lines, ending), _generated)


def _first_ending(lines: Sequence[bytes]) -> LineEnding:
    """Return the ending of the first terminated line, LF without one."""
    return next((found for found in map(ending_of, lines) if found is not None), LineEnding.LF)


def parse_curated_file(path: str, content: bytes) -> ParsedFile:
    """Parse a curated root or archive, keeping its first line ending, LF without one."""
    lines = split_lines(content)
    return _parse(path, lines, _first_ending(lines), _curated)


def read_curated_file(path: str, content: bytes) -> CuratedRead:
    """Parse a curated root or archive, reading each heading outside the curated forms as a boundary naming no version.

    Curated validation names every such heading at once, where `parse_curated_file` stops at the first. Fenced
    blocks are those `curated_blocks.read_blocks` reads, inside list items and block quotes too. One left open hides
    every line from its opening fence: the lines before it are still parsed, the last section ending there, and the
    failure is returned beside them rather than raised.

    Returns:
        The file parsed, up to a fence left open; the refusal of each heading outside the forms, in file order, as
        `parse_curated_file` words it; the failure of the fence left open, or `None`; and the blocks read.
    """
    lines = split_lines(content)
    ending = _first_ending(lines)
    blocks = read_blocks(path, lines)
    if blocks.unclosed is not None:
        lines = lines[:blocks.unclosed[0]]
    refused: list[str] = []

    def lenient(file: str, number: int, line: bytes) -> tuple[SectionKind, VersionKey | None]:
        try:
            return _curated(file, number, line)
        except ChangelogError as error:
            refused.append(str(error))
            return SectionKind.NO_VERSION, None

    parsed = _parse(path, lines, ending, lenient, blocks.fenced)
    return CuratedRead(parsed, tuple(refused), None if blocks.unclosed is None else blocks.unclosed[1], blocks)


def _header_lines(header: bytes) -> list[bytes]:
    """Return the header's lines without terminators, its trailing blank lines removed."""
    lines = [strip_ending(line) for line in split_lines(header)]
    while lines and not lines[-1].strip(b" \t"):
        lines.pop()
    return lines


def _link(archive: ArchiveRange) -> bytes:
    """Write the root's link to one archive."""
    return f"- [v{archive.first} to v{archive.last}]({archive.file})".encode()


def _title(archive: ArchiveRange) -> bytes:
    """Write an archive's range title."""
    return f"# Changelog v{archive.first} to v{archive.last}".encode()


def root_preamble(header: bytes, archives: Sequence[ArchiveRange], ending: LineEnding) -> bytes:
    """Build the root preamble: header, empty line, then the link block when an archive is linked."""
    end = ending.terminator
    parts = [line + end for line in _header_lines(header)]
    parts.append(end)
    if archives:
        newest = sorted(archives, key=lambda archive: archive.first.key, reverse=True)
        parts.extend((_OLDER + end, end, *(_link(archive) + end for archive in newest), end))
    return b"".join(parts)


def archive_preamble(archive: ArchiveRange, ending: LineEnding) -> bytes:
    """Build an archive preamble: range title, empty line, link back, empty line."""
    end = ending.terminator
    return b"".join((_title(archive), end, end, _NEWER, end, end))


def _say(line: bytes) -> str:
    """Name a line in a message: quoted, or as an empty line."""
    return repr(shown(line)) if strip_ending(line) else _EMPTY


def _root_refusal(parsed: ParsedFile, lines: Sequence[bytes], index: int, expected: str, header: Sequence[bytes]) -> ChangelogError:
    """Refuse the root preamble at line `index`: what is there, what the grammar expects, the header."""
    if index < len(lines):
        found = _say(lines[index])
    elif parsed.sections:
        found = _say(parsed.sections[0].span.split(b"\n", 1)[0] + b"\n")
    else:
        found = "the end of the file"
    shown_header = "\n".join(shown(line) for line in header)
    detail = f"found {found} where the generated root expects {expected}; {_ROOT_OWNED}. Expected header:\n{shown_header}"
    return ChangelogError(located(parsed.path, index + 1, detail))


def _token(raw: bytes) -> VersionToken | None:
    """Read a plain `X.Y.Z` release version of a link, or `None`; a number too long raises `HeadingError`."""
    match = _RELEASE.fullmatch(raw)
    if match is None:
        return None
    return VersionToken(version_number(match[1]), version_number(match[2]), version_number(match[3]))


def _linked(line: bytes) -> ArchiveRange | None:
    """Read one link of the root's link block, its title and path naming the same range."""
    match = _LINK.fullmatch(strip_ending(line))
    if match is None:
        return None
    first, last = _token(match[1]), _token(match[2])
    if first is None or last is None:
        return None
    file = f"docs/CHANGELOG.v{first}-v{last}.md"
    return ArchiveRange(first, last, file) if match[3] == file.encode() else None


def _link_at(parsed: ParsedFile, lines: Sequence[bytes], index: int, head: Sequence[bytes],
             newer: ArchiveRange | None) -> ArchiveRange:
    """Read the link of line `index`: a forward range, wholly older than the `newer` link above it when there is one."""
    try:
        archive = _linked(lines[index])
    except HeadingError as exc:
        raise ChangelogError(located(parsed.path, index + 1, f"{_say(lines[index])}: {exc}")) from None
    if archive is None:
        raise _root_refusal(parsed, lines, index, _LINK_FORM, head)
    if archive.first.key > archive.last.key:
        raise _root_refusal(parsed, lines, index, _FORWARD, head)
    if newer is not None and archive.last.key >= newer.first.key:
        expected = (f"a link to a range older than v{newer.first} to v{newer.last}, the one above it, "
                    "since the links go newest range first")
        raise _root_refusal(parsed, lines, index, expected, head)
    return archive


def _links(parsed: ParsedFile, lines: Sequence[bytes], index: int, head: Sequence[bytes]) -> tuple[list[ArchiveRange], int]:
    """Read the link lines from `index` up to the next empty line, newest range first; return them and that index."""
    end = parsed.ending.terminator
    links: list[ArchiveRange] = []
    while index < len(lines) and lines[index] != end:
        links.append(_link_at(parsed, lines, index, head, links[-1] if links else None))
        index += 1
    if not links:
        raise _root_refusal(parsed, lines, index, _LINK_FORM, head)
    return links, index


def _link_block(parsed: ParsedFile, lines: Sequence[bytes], index: int, head: Sequence[bytes]) -> tuple[ArchiveRange, ...]:
    """Read the optional link block from `index`: `Older releases:`, an empty line, links, an empty line."""
    end = parsed.ending.terminator
    if index == len(lines):
        return ()
    if lines[index] != _OLDER + end:
        raise _root_refusal(parsed, lines, index, repr(_OLDER.decode()), head)
    if index + 1 == len(lines) or lines[index + 1] != end:
        raise _root_refusal(parsed, lines, index + 1, _EMPTY, head)
    links, index = _links(parsed, lines, index + 2, head)
    if index == len(lines):
        raise _root_refusal(parsed, lines, index, _EMPTY, head)
    if index + 1 < len(lines):
        raise _root_refusal(parsed, lines, index + 1, "the first section", head)
    return tuple(links)


def check_root_preamble(parsed: ParsedFile, header: bytes) -> tuple[ArchiveRange, ...]:
    """Read a generated root's preamble as header, empty line and optional link block; return its links in order.

    Args:
        parsed: The root, as `parse_generated_file` returns it.
        header: The bytes of `changelog-header.md`, in any line ending.

    Returns:
        The linked archive ranges in file order, newest first, empty without a link block.

    Raises:
        ChangelogError: A line outside that grammar, a stale header line or a link out of newest-first order
            included, named with the expected text; a link version number too long to read.
    """
    end = parsed.ending.terminator
    lines = split_lines(parsed.preamble)
    head = _header_lines(header)
    expected = [*(line + end for line in head), end]
    for index, want in enumerate(expected):
        if index >= len(lines) or lines[index] != want:
            raise _root_refusal(parsed, lines, index, _say(want), head)
    return _link_block(parsed, lines, len(expected), head)


def _edits(present: list[bytes], wanted: list[bytes]) -> tuple[int, list[str]]:
    """Align the present preamble lines with the wanted ones; return the first line to change and every edit."""
    first = 0
    edits: list[str] = []
    for tag, low, high, start, stop in SequenceMatcher(None, present, wanted, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        first = first or low + 1
        for offset, (old, new) in enumerate(zip_longest(present[low:high], wanted[start:stop])):
            if old is None:
                edits.append(f"- before line {high + 1}: insert {_say(new)}")
            elif new is None:
                edits.append(f"- line {low + offset + 1}: remove {_say(old)}")
            else:
                edits.append(f"- line {low + offset + 1}: replace {_say(old)} with {_say(new)}")
    return first, edits


def check_archive_preamble(parsed: ParsedFile, archive: ArchiveRange) -> None:
    """Require a generated archive's preamble to equal its two lines exactly, naming every edit otherwise."""
    expected = archive_preamble(archive, parsed.ending)
    if parsed.preamble == expected:
        return
    wanted = [strip_ending(line) for line in split_lines(expected)]
    first, edits = _edits([strip_ending(line) for line in split_lines(parsed.preamble)], wanted)
    detail = (f"the engine cannot prove this file is its archive of v{archive.first} to v{archive.last}: the lines "
              "before its first section differ from the ones it writes, and it never rewrites them. Edit the file:\n"
              + "\n".join(edits) + "\nThe two lines, ready to type, each followed by an empty line:\n"
              + f"{shown(wanted[0])}\n{shown(wanted[2])}")
    raise ChangelogError(located(parsed.path, first, detail))


def _trimmed(content: bytes) -> list[bytes]:
    """Return the content's lines without its trailing blank and space-only lines."""
    lines = list(split_lines(content))
    while lines and not strip_ending(lines[-1]).strip(b" \t"):
        lines.pop()
    return lines


def _canonical(content: bytes, end: bytes) -> bytes:
    """Lay generated content out canonically: no trailing blank line, its last line ending kept or added."""
    lines = _trimmed(content)
    if lines and ending_of(lines[-1]) is None:
        lines[-1] += end
    return b"".join(lines)


def _unterminated(section: Section, ending: LineEnding) -> ChangelogError:
    """Refuse to follow a span that ends without a line ending, naming its file and last line."""
    detail = (f"the section of line {section.line} ends without a line ending, as the last of its file, and must now "
              "be followed by another section; the engine never changes an existing section: add the line ending "
              f"({ending.name}) at the end of {section.path}")
    return ChangelogError(located(section.path, section.line + section.span.count(b"\n"), detail))


def arrange(preamble: bytes, sections: Sequence[Section | Generated], ending: LineEnding) -> bytes:
    """Assemble a file: the preamble, then each existing span verbatim and each generated section laid out.

    Args:
        preamble: The file's preamble bytes, ending with its empty line.
        sections: The file's sections in their final order, existing ones as parsed, new ones as `Generated`.
        ending: The set's line ending, the separator a generated section gets before another one.

    Returns:
        The file's bytes.

    Raises:
        ChangelogError: An existing span without a final line ending that another section must follow.
    """
    end = ending.terminator
    parts = [preamble]
    for position, piece in enumerate(sections):
        followed = position + 1 < len(sections)
        if isinstance(piece, Generated):
            parts.append(_canonical(piece.content, end) + (end if followed else b""))
        elif followed and ending_of(piece.span) is None:
            raise _unterminated(piece, ending)
        else:
            parts.append(piece.span)
    return b"".join(parts)


def same_as_generated(span: bytes, content: bytes) -> bool:
    """Tell whether a present span equals the generated content, both without their trailing blank lines."""
    return _trimmed(span) == _trimmed(content)


# eof
