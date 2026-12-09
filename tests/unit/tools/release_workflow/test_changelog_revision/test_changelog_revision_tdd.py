"""Explicit revision of a released section: the commit list located from its baseline and replaced in place.

Step 8 of v0.14.0 changelog-management (design "Explicit revision of a
released section"; design decisions Q15 and Q16; requirement Q01). Each
section is composed and written as the engine writes it, its baseline taken
from its span as assembled, in both line endings:

- While the section digest matches, the list at the recorded offset is the
  region, also after a byte-preserving move to an archive. A renamed group
  is replaced with the whole region; blank lines between groups and in the
  notes, and a bullet repeated in the notes, cause no false refusal; an
  empty fresh list removes the region; an identical list leaves the section
  unchanged, with no line difference.
- `--commit-list-lines` reads `<start>:<end>`, `40:40` inserting before line
  40; a range outside the section below its heading is refused with status
  2, as is any other spelling of the option.
- A pending repartition refuses the revision; a placement that already
  agrees lets it go.
- The new baseline binds the revised span as assembled and locates the
  replaced list again; a span that is not the revised section is refused.
- `fresh_list` cuts the commit list out of a composed released section;
  `line_differences` numbers the removed lines, then the added ones, as
  lines of the file; an insertion after a last line without line ending
  ends that line first.

Code review round 1 of Step 8 added the round trips its findings asked for,
in both line endings:

- A list removed after its blank line, at the end of the file or before
  another section, is recorded at its insertion point and comes back byte
  for byte through the new baseline.
- A project rule that ends the section without line ending leaves the
  fresh list unended: the replacement still ends it before an editorial
  paragraph, the new baseline locates the list without that paragraph, and
  the next revision keeps it.
- A list inserted after a last section reduced to its heading, without line
  ending, takes the file's line ending, and the file parses again.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.changelog_support import (
    HEADER,
    archive_range,
    archive_text,
    changelog_settings,
    encoded,
    parsed,
    released,
    root_text,
)
from tools.release_workflow.changelog.compose import compose
from tools.release_workflow.changelog.document import (
    parse_generated_file,
    root_preamble,
)
from tools.release_workflow.changelog.placement import ROOT, place
from tools.release_workflow.changelog.provenance import (
    SectionBaseline,
    baseline_of,
    normalized_sha256,
)
from tools.release_workflow.changelog.revision import (
    CommitListRegion,
    check_no_repartition,
    fresh_list,
    line_differences,
    locate,
    new_baseline,
    parse_lines_option,
    replace_region,
)
from tools.release_workflow.changelog.rules import Replacement, Rule
from tools.release_workflow.changelog.text import ChangelogError, LineEnding
from tools.release_workflow.sources.model import VersionToken

if TYPE_CHECKING:
    from tools.release_workflow.changelog.compose import ComposedSection
    from tools.release_workflow.changelog.document import Section

_REFUSED = 2
_ENDINGS = pytest.mark.parametrize("ending", [LineEnding.LF, LineEnding.CRLF])
_VERSION = VersionToken.parse("0.9.0")
_HEADING = "## [v0.9.0] - 2026-11-12 - Groundhog Shares the Stopwatch"
_NOTES = "\nConsumer runs choose their budgets.\n"
_RECORDED = "### Old\n\n- feat: old\n\n### Features\n\n- feat: share the stopwatch\n"
_RENAMED = "### New\n\n- feat: new\n\n### Features\n\n- feat: share the stopwatch\n"
_LABELED = "### New (v0.9.0)\n\n- feat: new\n\n### Features (v0.9.0)\n\n- feat: share the stopwatch\n"
_OPTION = ("expected <start>:<end>, line numbers of the file holding the section, start included and end excluded, start "
           "not after end, such as 40:52, or 40:40 for the empty region before line 40")
_UNENDED = Rule(1, ".changelog-fixes.toml", re.compile(rb"\r?\n\Z"), Replacement(()))
_PARAGRAPH = "\nSee the migration notes.\n"


def _composed(commit_list: str, ending: LineEnding, notes: str = _NOTES) -> ComposedSection:
    """Compose the v0.9.0 section as the engine does, with the built-ins only."""
    return compose(_HEADING, notes, commit_list, version=_VERSION, rules=(), ending=ending)


def _root(section: bytes, ending: LineEnding) -> bytes:
    """Write the root as the engine does: the header, v0.10.0, then the v0.9.0 section last."""
    return root_preamble(HEADER.encode(), (), ending) + encoded(released("0.10.0"), ending) + section


def _written(ending: LineEnding, notes: str = _NOTES) -> tuple[Section, SectionBaseline]:
    """Write v0.9.0 with groups Old and Features, and return it as read back with its baseline."""
    composed = _composed(_RECORDED, ending, notes)
    section = parse_generated_file(ROOT, _root(composed.content, ending)).sections[1]
    return section, baseline_of(_VERSION, composed, section.span)


@_ENDINGS
def test_a_renamed_group_replaces_the_whole_recorded_region(ending: LineEnding) -> None:
    """Groups Old and Features recorded, Old renamed New with another bullet: the region holding both is replaced."""
    section, baseline = _written(ending)
    fresh = fresh_list(_composed(_RENAMED, ending))
    region = locate(section, baseline, fresh)
    revised = replace_region(section, region, fresh, ending=ending)
    assert (section.line, region) == (15, CommitListRegion(ROOT, 19, 26))
    assert revised == encoded(f"{_HEADING}\n{_NOTES}\n{_LABELED}", ending)
    assert line_differences(section.span, revised, first=section.line) == (
        "- line 19: ### Old (v0.9.0)", "- line 20:", "- line 21: - feat: old",
        "+ line 19: ### New (v0.9.0)", "+ line 20:", "+ line 21: - feat: new")


def test_a_byte_preserving_move_keeps_the_recorded_offset() -> None:
    """The section copied verbatim into an archive still matches its digest: the region moves with it."""
    section, baseline = _written(LineEnding.LF)
    archive = archive_range("0.1.0", "0.9.9")
    moved = parsed(archive.file, archive_text(archive, [section.span.decode()])).sections[0]
    assert locate(moved, baseline, b"") == CommitListRegion(archive.file, 9, 16)


@_ENDINGS
def test_blank_lines_and_a_bullet_repeated_in_the_notes_cause_no_false_refusal(ending: LineEnding) -> None:
    """Blank lines in the notes and between groups, one bullet both in the notes and the list: only the list changes."""
    notes = "\nConsumer runs choose their budgets.\n\n- feat: share the stopwatch\n\n\nMore notes.\n"
    section, baseline = _written(ending, notes)
    fresh = fresh_list(_composed(_RENAMED, ending))
    revised = replace_region(section, locate(section, baseline, fresh), fresh, ending=ending)
    assert revised == encoded(f"{_HEADING}\n{notes}\n{_LABELED}", ending)


@_ENDINGS
def test_an_empty_fresh_list_removes_the_region(ending: LineEnding) -> None:
    """A fresh rendering with no commit removes the recorded list and keeps the lines around it."""
    section, baseline = _written(ending)
    fresh = fresh_list(_composed("", ending))
    revised = replace_region(section, locate(section, baseline, fresh), fresh, ending=ending)
    assert (fresh, revised) == (b"", encoded(f"{_HEADING}\n{_NOTES}\n", ending))


@_ENDINGS
def test_an_identical_list_leaves_the_section_unchanged(ending: LineEnding) -> None:
    """The same list rendered again: the same bytes and no line difference, so nothing to preview."""
    section, baseline = _written(ending)
    fresh = fresh_list(_composed(_RECORDED, ending))
    revised = replace_region(section, locate(section, baseline, fresh), fresh, ending=ending)
    assert revised == section.span
    assert line_differences(section.span, revised, first=section.line) == ()


@_ENDINGS
def test_the_new_baseline_binds_the_revised_span_and_locates_the_list_again(ending: LineEnding) -> None:
    """The baseline returned for the write records the revised span, the list's offset, its line count and its digest."""
    section, baseline = _written(ending)
    fresh = fresh_list(_composed(_RENAMED, ending))
    region = locate(section, baseline, fresh)
    revised = replace_region(section, region, fresh, ending=ending)
    recorded = new_baseline(section, region, fresh, revised, ending=ending)
    assert recorded == SectionBaseline(_VERSION, normalized_sha256(revised), 4, 7, normalized_sha256(fresh))
    again = parse_generated_file(ROOT, _root(revised, ending)).sections[1]
    assert locate(again, recorded, fresh) == region


def test_the_new_baseline_refuses_a_span_that_is_not_the_revised_section() -> None:
    """The span as assembled must be the revised section: the section before the revision is refused."""
    section, baseline = _written(LineEnding.LF)
    fresh = fresh_list(_composed(_RENAMED, LineEnding.LF))
    region = locate(section, baseline, fresh)
    with pytest.raises(ValueError, match="the span is not the section"):
        new_baseline(section, region, fresh, section.span, ending=LineEnding.LF)


def test_named_lines_40_40_insert_the_fresh_list_before_line_40() -> None:
    """A section whose list is empty, its last line 39: `40:40` inserts the fresh list before line 40."""
    notes = "".join(f"Note {number}.\n" for number in range(1, 23))
    section = parsed(ROOT, root_text([released("0.10.0"), f"{_HEADING}\n\n{notes}\n"])).sections[1]
    fresh = fresh_list(_composed(_RENAMED, LineEnding.LF))
    region = locate(section, None, fresh, lines=parse_lines_option("40:40"))
    revised = replace_region(section, region, fresh, ending=LineEnding.LF)
    assert region == CommitListRegion(ROOT, 40, 40)
    assert revised == section.span + fresh
    assert line_differences(section.span, revised, first=section.line)[:2] == ("+ line 40: ### New (v0.9.0)", "+ line 41:")


@pytest.mark.parametrize("lines", [(15, 15), (14, 20), (20, 24), (21, 20)])
def test_named_lines_outside_the_section_below_its_heading_are_refused(lines: tuple[int, int]) -> None:
    """The heading, a line above it, a line past the section's end, or a start after the end: status 2."""
    section = parsed(ROOT, root_text([released("0.10.0"), released("0.9.0")])).sections[1]
    with pytest.raises(ChangelogError) as caught:
        locate(section, None, b"", lines=lines)
    assert caught.value.exit_code == _REFUSED
    assert str(caught.value) == (f"CHANGELOG.md:15: --commit-list-lines {lines[0]}:{lines[1]} does not lie below the heading "
                                 "of section 0.9.0: the section holds lines 15 to 22, its heading first, so a range runs "
                                 "from line 16 to line 23 at most, its start not after its end")


@pytest.mark.parametrize(("text", "lines"), [("40:52", (40, 52)), ("40:40", (40, 40)), ("1:999999999", (1, 999999999))])
def test_the_lines_option_reads_start_and_end(text: str, lines: tuple[int, int]) -> None:
    """Two line numbers from 1, start included and end excluded, the start not after the end."""
    assert parse_lines_option(text) == lines


@pytest.mark.parametrize("text", ["40", "0:3", "5:4", "a:b", "40-52", " 40:52", "40:52 ", "040:52", "1:1000000000", ""])
def test_the_lines_option_refuses_any_other_spelling(text: str) -> None:
    """A single number, a zero, a reversed range, letters, another separator, spaces, a leading zero, ten digits: status 2."""
    with pytest.raises(ChangelogError) as caught:
        parse_lines_option(text)
    assert caught.value.exit_code == _REFUSED
    assert str(caught.value) == f"--commit-list-lines {text!r}: {_OPTION}"


def test_a_pending_repartition_refuses_the_revision() -> None:
    """A declared archive the root still holds sections of: the revision waits for an ordinary run; without it, it goes."""
    sections = parsed(ROOT, root_text([released("0.10.0"), released("0.9.0")])).sections
    pending = place(sections, changelog_settings(("0.1.0", "0.9.9")), {ROOT})
    with pytest.raises(ChangelogError) as caught:
        check_no_repartition((), pending, _VERSION)
    assert caught.value.exit_code == _REFUSED
    assert str(caught.value) == ("the revision of 0.9.0 waits: the changelog files do not follow the archive ranges of "
                                 ".release.ini yet, so a repartition is pending; run the changelog command without a version "
                                 "first and accept its preview, then revise, so that each preview shows one kind of change")
    check_no_repartition((), place(sections, changelog_settings(), {ROOT}), _VERSION)


def test_fresh_list_cuts_the_commit_list_of_a_released_section() -> None:
    """The fresh list is the composed section's commit list, labeled; an unreleased section has none."""
    assert fresh_list(_composed(_RENAMED, LineEnding.LF)) == _LABELED.encode()
    unreleased = compose("## [v0.10.0 unreleased] Next", "", _RENAMED, version=_VERSION, rules=(), ending=LineEnding.LF)
    with pytest.raises(ValueError, match="has no commit-list position"):
        fresh_list(unreleased)


@pytest.mark.parametrize(("old", "new", "differences"), [
    (b"a\nb\nc\n", b"a\nx\nc\n", ("- line 11: b", "+ line 11: x")),
    (b"a\nc\n", b"a\nb\nc\n", ("+ line 11: b",)),
    (b"a\nb\n\nc\n", b"a\nc\n", ("- line 11: b", "- line 12:")),
    (b"a\r\nb\r\n", b"a\r\nb\r\n", ()),
    (b"", b"a\n", ("+ line 10: a",)),
])
def test_line_differences_number_removed_then_added_lines(old: bytes, new: bytes, differences: tuple[str, ...]) -> None:
    """Between the common first and last lines: the removed lines, then the added ones, numbered from line 10."""
    assert line_differences(old, new, first=10) == differences


@_ENDINGS
def test_an_insertion_after_a_last_line_without_line_ending_ends_it_first(ending: LineEnding) -> None:
    """The last section of a file without a final line ending: the inserted list starts on its own line."""
    text = encoded(root_text([released("0.10.0"), f"{_HEADING}\n\nNotes."]), ending)
    section = parse_generated_file(ROOT, text).sections[1]
    fresh = fresh_list(_composed(_RENAMED, ending))
    revised = replace_region(section, locate(section, None, fresh, lines=(18, 18)), fresh, ending=ending)
    assert revised == encoded(f"{_HEADING}\n\nNotes.\n", ending) + fresh


@_ENDINGS
@pytest.mark.parametrize("followed", [False, True])
def test_a_removed_list_goes_back_where_it_was(ending: LineEnding, *, followed: bool) -> None:
    """A list removed after its blank line, last or before another section, then rendered again: byte for byte."""
    composed = _composed(_RECORDED, ending)
    separator, older = (ending.terminator, encoded(released("0.8.0"), ending)) if followed else (b"", b"")
    original = composed.content + separator
    section = parse_generated_file(ROOT, _root(original, ending) + older).sections[1]
    region = locate(section, baseline_of(_VERSION, composed, section.span), b"")
    emptied = replace_region(section, region, b"", ending=ending)
    recorded = new_baseline(section, region, b"", emptied, ending=ending)
    again = parse_generated_file(ROOT, _root(emptied, ending) + older).sections[1]
    fresh = fresh_list(composed)
    restored = replace_region(again, locate(again, recorded, fresh), fresh, ending=ending)
    assert emptied == encoded(f"{_HEADING}\n{_NOTES}\n", ending) + separator
    assert (recorded.commit_list_offset, recorded.commit_list_lines) == (4, 0)
    assert restored == original


@_ENDINGS
def test_a_list_left_unended_by_a_rule_stays_off_the_paragraph_after_it(ending: LineEnding) -> None:
    """A rule removes the section's final line ending; an editorial paragraph after the list keeps its own lines."""
    paragraph = encoded(_PARAGRAPH, ending)
    section = parse_generated_file(ROOT, _root(_composed(_RECORDED, ending).content + paragraph, ending)).sections[1]
    fresh = fresh_list(compose(_HEADING, _NOTES, _RENAMED, version=_VERSION, rules=(_UNENDED,), ending=ending))
    region = locate(section, None, fresh, lines=(19, 26))
    revised = replace_region(section, region, fresh, ending=ending)
    recorded = new_baseline(section, region, fresh, revised, ending=ending)
    again = parse_generated_file(ROOT, _root(revised, ending)).sections[1]
    second = fresh_list(compose(_HEADING, _NOTES, _RECORDED, version=_VERSION, rules=(_UNENDED,), ending=ending))
    assert not fresh.endswith(b"\n")
    assert revised == encoded(f"{_HEADING}\n{_NOTES}\n{_LABELED}{_PARAGRAPH}", ending)
    assert locate(again, recorded, second) == region
    assert replace_region(again, region, second, ending=ending).endswith(paragraph)


@_ENDINGS
def test_an_insertion_after_a_heading_alone_keeps_the_file_line_ending(ending: LineEnding) -> None:
    """A last section reduced to its heading without line ending: the list follows in the file's ending, which parses."""
    before = _root(encoded(_HEADING, ending), ending)
    section = parse_generated_file(ROOT, before).sections[1]
    fresh = fresh_list(_composed(_RENAMED, ending))
    revised = replace_region(section, locate(section, None, fresh, lines=(16, 16)), fresh, ending=ending)
    after = parse_generated_file(ROOT, _root(revised, ending))
    assert revised == encoded(f"{_HEADING}\n{_LABELED}", ending)
    assert (after.ending, after.sections[1].span) == (ending, revised)


# eof
