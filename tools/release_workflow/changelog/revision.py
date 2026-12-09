"""Explicit revision of a released section: its commit list located from evidence and replaced in place.

Step 8 of v0.14.0 changelog-management (design "Explicit revision of a
released section"; design decisions Q15 and Q16; requirement Q01):

- Regions are line numbers of the file holding the section, `start`
  included and `end` excluded, so `40:40` is the empty region before line
  40. `parse_lines_option` reads `--commit-list-lines <start>:<end>`, and an
  author's region must lie below the heading, within the section.
- `locate` takes the author's region when one is named. Otherwise, while the
  section digest still matches its provenance baseline, the section is
  exactly as the engine wrote it, wherever a byte-preserving move put it, so
  the list sits at the recorded offset: the recorded run must lie below the
  heading, wholly within the section, before the list digest is checked
  there, since a slice past the end of the section would be cut short
  without a word. Any other case writes nothing and raises
  `RevisionNeedsRegionError`, status 2, with the candidates the engine can
  see, each a suggested range within the section with its line numbers and
  the change replacing it would make: for a changed section, a recorded run
  outside the section, or a recorded list digest that does not match, the
  lines at the recorded position, brought within the section, and every run
  matching the recorded list digest; for a section without a baseline, as
  every section dev_workflow wrote, one candidate from the first level-three
  heading outside fenced blocks that matches a group heading of the fresh
  list to the end of the section's content. A recorded empty list is never
  searched for, since every empty run would match it.
- `fresh_list` cuts the fresh commit list out of a section composed from the
  fresh rendering, labeled and passed through the built-ins and project
  rules. `replace_region` puts it in place of the region and keeps every
  other byte, in the file's line ending: a last line without line ending
  that the list follows is ended first, and a list a project rule left
  without a final line ending is ended before the lines that follow it, or
  whenever the section itself ends with one, so no line ever joins another.
  An identical result is the section unchanged. `line_differences` gives the
  removed lines, then the added ones, between the common first and last
  lines, numbered as lines of the file, for the preview and the candidates.
- `new_baseline` records the revised section's baseline from its span as
  assembled, the list at the region's offset counted over every line of
  the span, its trailing blank lines included, so a list removed after a
  blank line keeps that insertion point and a later revision puts the list
  back where it was. `check_no_repartition` refuses a revision while a
  repartition is pending (Q16), so each preview shows one kind of change.

Every digest is taken with `provenance.normalized_sha256`, so a CRLF set and
an LF set agree, and no message shows one. Locating a matching section and
the line differences are linear in the section; the candidate search scans
the section once per recorded list length, O(n x k) for a section of n lines
and a recorded list of k lines, the bound the plan states for it.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING, cast

from tools.release_workflow.changelog.document import same_as_generated
from tools.release_workflow.changelog.placement import is_repartition
from tools.release_workflow.changelog.provenance import (
    RECORD,
    SectionBaseline,
    normalized_sha256,
)
from tools.release_workflow.changelog.text import (
    ChangelogError,
    FenceTracker,
    ending_of,
    located,
    shown,
    split_lines,
    strip_ending,
)
from tools.release_workflow.sources.model import VersionToken

if TYPE_CHECKING:
    from collections.abc import Sequence

    from tools.release_workflow.changelog.compose import ComposedSection
    from tools.release_workflow.changelog.document import Section
    from tools.release_workflow.changelog.headings import VersionKey
    from tools.release_workflow.changelog.placement import Placement
    from tools.release_workflow.changelog.settings import ArchiveRange
    from tools.release_workflow.changelog.text import LineEnding

_OPTION = "--commit-list-lines"
_LINES = re.compile(r"([1-9][0-9]{0,8}):([1-9][0-9]{0,8})")
_GROUP = b"### "
_AT = "at the recorded position"
_MATCHING = "matching the recorded commit list"
_FROM_GROUP = "from the first group heading the fresh list also has"
_NO_RANGE = ("No suggested range: no level-three heading of the section outside fenced blocks matches a group heading of "
             "the fresh list")
_NO_BASELINE = ("section {version} has no commit-list baseline in {record}: the engine did not write its commit list, so it "
                "cannot tell where that list is, and writes nothing")
_CHANGED = ("section {version} changed since the engine wrote its commit list: the engine cannot tell an edit inside that "
            "list from an edit elsewhere, so it writes nothing")
_OUTSIDE = ("section {version} is as the engine wrote it, but the commit-list position recorded for it in {record} does "
            "not lie below its heading within the section, so the engine writes nothing")
_STALE = ("section {version} is as the engine wrote it, but the commit-list digest recorded for it in {record} does not "
          "match the lines at its recorded position, so the engine writes nothing")


@dataclass(frozen=True)
class CommitListRegion:
    """The lines of a section's commit list: the file holding it, its first line and the line after its last."""

    path: str
    start: int
    end: int


@dataclass(frozen=True)
class RegionCandidate:
    """A suggested region, why the engine suggests it, and the line differences replacing it would make."""

    region: CommitListRegion
    reason: str
    differences: tuple[str, ...]


class RevisionNeedsRegionError(ChangelogError):
    """The commit list cannot be located from evidence: status 2, nothing written, with the candidates in sight."""

    def __init__(self, message: str, candidates: tuple[RegionCandidate, ...]) -> None:
        """Keep the candidates for the caller, the message for the person."""
        self.candidates = candidates
        super().__init__(message)


def parse_lines_option(text: str) -> tuple[int, int]:
    """Read `--commit-list-lines <start>:<end>`: two line numbers from 1, start included and end excluded.

    Raises:
        ChangelogError: Status 2: another spelling, a zero, a leading zero, more than nine digits, or a start after
            the end.
    """
    match = _LINES.fullmatch(text)
    if match is not None and int(match[1]) <= int(match[2]):
        return int(match[1]), int(match[2])
    msg = (f"{_OPTION} {text!r}: expected <start>:<end>, line numbers of the file holding the section, start included "
           "and end excluded, start not after end, such as 40:52, or 40:40 for the empty region before line 40")
    raise ChangelogError(msg)


def fresh_list(composed: ComposedSection) -> bytes:
    """Return the commit list of a section composed from the fresh rendering, as the revision writes it.

    Raises:
        ValueError: The section is not released, so it has no commit-list position.
    """
    if composed.commit_list_offset is None:
        msg = f"the section {composed.heading!r} has no commit-list position: only a released section is revised"
        raise ValueError(msg)
    start = composed.commit_list_offset
    return b"".join(split_lines(composed.content)[start : start + composed.commit_list_lines])


def _version(section: Section) -> VersionToken:
    """Return the version a released section names."""
    return VersionToken(*cast("VersionKey", section.key))


def _content(lines: Sequence[bytes]) -> int:
    """Count a section's lines before its trailing blank and space-only ones: its content, without the separator."""
    count = len(lines)
    while count and not lines[count - 1].strip(b" \t\r\n"):
        count -= 1
    return count


def _region(section: Section, begin: int, finish: int) -> CommitListRegion:
    """Turn a run of the section's lines, counted from its heading, into lines of its file."""
    return CommitListRegion(section.path, section.line + begin, section.line + finish)


def _named(section: Section, lines: tuple[int, int]) -> CommitListRegion:
    """Check an author's region: below the heading, within the section, its start not after its end."""
    start, end = lines
    last = section.line + len(split_lines(section.span))
    if section.line < start <= end <= last:
        return CommitListRegion(section.path, start, end)
    detail = (f"{_OPTION} {start}:{end} does not lie below the heading of section {_version(section)}: the section holds "
              f"lines {section.line} to {last - 1}, its heading first, so a range runs from line {section.line + 1} to "
              f"line {last} at most, its start not after its end")
    raise ChangelogError(located(section.path, section.line, detail))


def _numbered(sign: str, lines: Sequence[bytes], first: int) -> list[str]:
    """Show lines with their sign and their line numbers from `first`, an empty line without text."""
    return [f"{sign} line {first + index}:" + (f" {shown(line)}" if strip_ending(line) else "") for index, line in enumerate(lines)]


def line_differences(old: bytes, new: bytes, *, first: int = 1) -> tuple[str, ...]:
    """Give the removed lines, then the added ones, between the lines both share at their start and their end.

    Args:
        old: The bytes before the change.
        new: The bytes after it.
        first: The line of the file where both start, which numbers every line shown.

    Returns:
        One `- line N: text` per removed line, then one `+ line N: text` per added line; none when they are equal.
    """
    before, after = split_lines(old), split_lines(new)
    shortest = min(len(before), len(after))
    head = 0
    while head < shortest and before[head] == after[head]:
        head += 1
    tail = 0
    while tail < shortest - head and before[-1 - tail] == after[-1 - tail]:
        tail += 1
    return (*_numbered("-", before[head:len(before) - tail], first + head), *_numbered("+", after[head:len(after) - tail], first + head))


def _candidate(section: Section, lines: Sequence[bytes], run: tuple[int, int], reason: str, fresh: bytes) -> RegionCandidate:
    """Suggest a run of the section's lines, with the change replacing it by the fresh list would make."""
    region = _region(section, *run)
    return RegionCandidate(region, reason, line_differences(b"".join(lines[run[0]:run[1]]), fresh, first=region.start))


def _recorded(section: Section, lines: Sequence[bytes], baseline: SectionBaseline, fresh: bytes) -> tuple[RegionCandidate, ...]:
    """Suggest the recorded position, brought below the heading within the section, then every run matching the list."""
    total, size = len(lines), baseline.commit_list_lines
    begin = max(1, min(baseline.commit_list_offset, total))
    found = {(begin, max(begin, min(baseline.commit_list_offset + size, total))): [_AT]}
    for start in range(1, total - size + 1) if size else ():
        if normalized_sha256(b"".join(lines[start : start + size])) == baseline.commit_list_sha256:
            found.setdefault((start, start + size), []).append(_MATCHING)
    return tuple(_candidate(section, lines, run, ", ".join(reasons), fresh) for run, reasons in found.items())


def _from_group(section: Section, lines: Sequence[bytes], fresh: bytes) -> tuple[RegionCandidate, ...]:
    """Suggest the run from the first level-three heading outside fenced blocks that the fresh list also has."""
    listed = split_lines(fresh)
    in_list = FenceTracker("the fresh commit list", listed)
    groups = {strip_ending(line) for index, line in enumerate(listed) if line.startswith(_GROUP) and not in_list.inside(index)}
    fences, count = FenceTracker(section.path, lines), _content(lines)
    first = next((index for index in range(1, count)
                  if strip_ending(lines[index]) in groups and not fences.inside(index)), None)
    return () if first is None else (_candidate(section, lines, (first, count), _FROM_GROUP, fresh),)


def _message(section: Section, why: str, candidates: tuple[RegionCandidate, ...]) -> str:
    """Explain the refusal, the way out, then each suggested range with its line differences."""
    head = located(section.path, section.line, f"{why}; name the list's lines with {_OPTION} <start>:<end>, line numbers "
                   f"of {section.path}, start included and end excluded, or leave the section as it is.")
    if not candidates:
        return f"{head} {_NO_RANGE}"
    noun = "range" if len(candidates) == 1 else "ranges"
    body = [line for candidate in candidates
            for line in (f"- {candidate.region.start}:{candidate.region.end}, {candidate.reason}:",
                         *(f"    {difference}" for difference in candidate.differences or ("no change",)))]
    return "\n".join([f"{head} Suggested {noun}, to correct as needed:", *body])


def _needs_region(section: Section, lines: Sequence[bytes], baseline: SectionBaseline | None, fresh: bytes,
                  why: str) -> RevisionNeedsRegionError:
    """Refuse a revision the evidence cannot locate, with the candidates in sight."""
    candidates = _from_group(section, lines, fresh) if baseline is None else _recorded(section, lines, baseline, fresh)
    explained = why.format(version=_version(section), record=RECORD)
    return RevisionNeedsRegionError(_message(section, explained, candidates), candidates)


def _fits(lines: Sequence[bytes], baseline: SectionBaseline) -> bool:
    """Tell whether the recorded run lies below the heading, wholly within the section's lines."""
    return baseline.commit_list_offset >= 1 and baseline.commit_list_offset + baseline.commit_list_lines <= len(lines)


def locate(section: Section, baseline: SectionBaseline | None, fresh: bytes, *,
           lines: tuple[int, int] | None = None) -> CommitListRegion:
    """Locate a released section's commit list: the author's region, or the recorded one while the section matches.

    Args:
        section: The released section as read now, from whatever file holds it.
        baseline: Its commit-list baseline in the provenance record, `None` without one.
        fresh: The fresh commit list, which the candidates compare their lines with.
        lines: The author's region, from `--commit-list-lines`, or `None`.

    Raises:
        ChangelogError: Status 2, the author's region does not lie below the heading within the section.
        RevisionNeedsRegionError: Status 2, the section has no baseline, has changed, its recorded run lies outside it,
            or its recorded list does not match.
    """
    if lines is not None:
        return _named(section, lines)
    content = split_lines(section.span)
    if baseline is None:
        raise _needs_region(section, content, None, fresh, _NO_BASELINE)
    run = (baseline.commit_list_offset, baseline.commit_list_offset + baseline.commit_list_lines)
    if normalized_sha256(section.span) != baseline.section_sha256:
        why = _CHANGED
    elif not _fits(content, baseline):
        why = _OUTSIDE
    elif normalized_sha256(b"".join(content[run[0]:run[1]])) != baseline.commit_list_sha256:
        why = _STALE
    else:
        return _region(section, *run)
    raise _needs_region(section, content, baseline, fresh, why)


def replace_region(section: Section, region: CommitListRegion, fresh: bytes, *, ending: LineEnding) -> bytes:
    """Put the fresh list in place of the region and keep every other byte of the section.

    Args:
        section: The released section as read now.
        region: The lines the fresh list replaces, within the section.
        fresh: The fresh commit list, in the file's line ending.
        ending: The line ending of the file holding the section, which ends a line the list must not join.

    Returns:
        The revised section: a last line without line ending that the list follows is ended first, and the list is
        ended before the lines that follow it, or whenever the section itself ends with a line ending.
    """
    lines = split_lines(section.span)
    begin, finish = region.start - section.line, region.end - section.line
    before, after = list(lines[:begin]), lines[finish:]
    if fresh and before and ending_of(before[-1]) is None:
        before[-1] += ending.terminator
    if fresh and ending_of(fresh) is None and (after or ending_of(section.span) is not None):
        fresh += ending.terminator
    return b"".join([*before, fresh, *after])


def new_baseline(section: Section, region: CommitListRegion, fresh: bytes, span: bytes, *,
                 ending: LineEnding) -> SectionBaseline:
    """Record the revised section's baseline, its list at the region's offset, from its span as assembled.

    The offset and the list are counted over every line of the span, its trailing blank lines included, so a list
    removed after a blank line keeps its insertion point after that line.

    Args:
        section: The released section before the revision.
        region: The region the fresh list replaced.
        fresh: The fresh commit list.
        span: The revised section in the assembled file, its separator included.
        ending: The line ending of the file holding the section.

    Raises:
        ValueError: The span is not the revised section as assembled.
    """
    revised = replace_region(section, region, fresh, ending=ending)
    if not same_as_generated(span, revised):
        msg = f"the span is not the section {shown(split_lines(revised)[0])!r} as revised"
        raise ValueError(msg)
    lines = split_lines(span)
    offset = min(region.start - section.line, len(lines))
    count = min(len(split_lines(fresh)), len(lines) - offset)
    return SectionBaseline(_version(section), normalized_sha256(span), offset, count,
                           normalized_sha256(b"".join(lines[offset : offset + count])))


def check_no_repartition(current: Sequence[ArchiveRange], planned: Placement, version: VersionToken) -> None:
    """Refuse a revision while the placement of an ordinary run would move a section, delete a file or change a link.

    Args:
        current: The archives the root links now.
        planned: The placement of the run.
        version: The version being revised.

    Raises:
        ChangelogError: Status 2, a repartition is pending.
    """
    if is_repartition(current, planned):
        msg = (f"the revision of {version.core} waits: the changelog files do not follow the archive ranges of "
               ".release.ini yet, so a repartition is pending; run the changelog command without a version first and "
               "accept its preview, then revise, so that each preview shows one kind of change")
        raise ChangelogError(msg)


# eof
