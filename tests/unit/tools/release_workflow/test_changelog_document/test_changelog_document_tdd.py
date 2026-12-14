"""Changelog files as a preamble and sections of exact bytes, and their arrangement.

Step 3 of v0.14.0 changelog-management (design "Sections as byte spans" and
"Lines, line endings and fenced blocks"; decision Q05). A section runs from
the first byte of its heading to the byte before the next heading, trailing
blank and space-only lines included, and the preamble holds every byte
before the first one. A fenced `## 0.0.25` is no heading. A generated file
refuses any other heading, an indented one included, mixed endings and an
ending that differs from its root's, each naming the line; a curated file
reads `## Unreleased` as a boundary naming no version, accepts mixed endings
and refuses a versioned-looking heading outside its forms. An open fence
and a heading version number longer than Python reads fail in both modes.

Arrangement: a generated section inserted above an archive's final section
that ends with a space-only line and two empty lines keeps those bytes; a
former last section ending with its line ending moved ahead of another keeps
its span, the next heading following directly; a span without a final line
ending that must be followed is refused naming its file and last line; a
generated section ends with one empty line before another section and with
its last line ending at the end of a file. A present span equals generated
content when both match without their trailing blank lines.

Step 9 adds the lenient read of curated validation: every heading outside the
curated forms is named, in file order, and read as a boundary naming no
version; above a fence left open, every line before it is still read, the
fence's failure given beside them. Its fences are those the link reading
finds (round 2 of code review): `- ~~~` and an indented closing fence hold
the indented heading between them, and a fence a list item leaves open at
the end of the file fails.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.changelog_support import (
    DIGIT_LIMIT,
    HASH,
    HEADER,
    archive_range,
    archive_text,
    digit_limit,
    encoded,
    released,
    root_text,
    unreleased,
)
from tools.release_workflow.changelog.document import (
    Generated,
    arrange,
    parse_curated_file,
    parse_generated_file,
    read_curated_file,
    same_as_generated,
)
from tools.release_workflow.changelog.headings import SectionKind
from tools.release_workflow.changelog.text import ChangelogError, LineEnding

if TYPE_CHECKING:
    from collections.abc import Callable

    from tools.release_workflow.changelog.document import ParsedFile

_ROOT = "CHANGELOG.md"
_ARCHIVE = archive_range("0.1.0", "0.13.9")
_INVALID = 2
_CURATED = "# Changelog\n\n## Unreleased\n\n## 0.0.24\n\n- Stop windows from taking turns.\n\n## 0.0.23\n"


@pytest.mark.parametrize("ending", list(LineEnding))
def test_sections_run_from_their_heading_to_the_next(ending: LineEnding) -> None:
    """Each span is exact, trailing blank and space-only lines included; nothing is lost."""
    sections = [unreleased("0.15.0-SNAPSHOT", commit=HASH), released("0.14.0"),
                released("0.13.0", "Groundhog Gets a Receipt", body="Notes.\n  \n\n")]
    content = encoded(root_text(sections), ending)
    parsed = parse_generated_file(_ROOT, content)
    assert (parsed.path, parsed.ending, parsed.preamble) == (_ROOT, ending, encoded(HEADER + "\n", ending))
    assert [section.span for section in parsed.sections] == [encoded(text, ending) for text in sections]
    assert [(section.path, section.line, section.kind, section.key) for section in parsed.sections] == [
        (_ROOT, 7, SectionKind.UNRELEASED, (0, 15, 0)), (_ROOT, 15, SectionKind.RELEASED, (0, 14, 0)),
        (_ROOT, 23, SectionKind.RELEASED, (0, 13, 0))]
    assert parsed.preamble + b"".join(section.span for section in parsed.sections) == content


def test_a_file_without_section_is_all_preamble() -> None:
    """No heading: every byte is preamble."""
    parsed = parse_generated_file(_ROOT, encoded(HEADER))
    assert (parsed.preamble, parsed.sections) == (encoded(HEADER), ())


def test_a_fenced_heading_is_no_section() -> None:
    """A level-two line inside a fence is content, even one no form accepts."""
    body = "Notes.\n\n```text\n## 0.0.25\n## [v0.13.0] notes\n```\n"
    parsed = parse_generated_file(_ROOT, encoded(root_text([released("0.14.0", body=body)])))
    assert len(parsed.sections) == 1


@pytest.mark.parametrize("heading", ["## [v0.13.0] notes", "  ## [v0.13.0] - T"])
def test_a_generated_file_refuses_another_heading_naming_its_line(heading: str) -> None:
    """Line 11 holds the heading; the refusal quotes it and lists the forms."""
    with pytest.raises(ChangelogError) as caught:
        parse_generated_file(_ROOT, encoded(root_text([released("0.14.0", body=f"Notes.\n\n{heading}\n")])))
    assert str(caught.value).startswith(f"{_ROOT}:11: {heading!r}: not a generated changelog heading; ")
    assert "## [vX.Y.Z] - YYYY-MM-DD - <title>" in str(caught.value)
    assert caught.value.exit_code == _INVALID


@pytest.mark.parametrize(("parse", "heading"), [
    (parse_generated_file, "## [v0.{n}.0] - T"),
    (parse_curated_file, "## {n}.0.0"),
])
def test_a_heading_version_number_too_long_to_read_fails_naming_its_line(parse: Callable[[str, bytes], ParsedFile],
                                                                         heading: str) -> None:
    """Both parsers name the file and line 3 of a number past Python's digit limit, with status 2."""
    with digit_limit() as digits, pytest.raises(ChangelogError) as caught:
        parse(_ROOT, encoded(f"# Title\n\n{heading.format(n=digits)}\n"))
    detail = f"a version number of {DIGIT_LIMIT + 1} digits is longer than the {DIGIT_LIMIT} digits"
    assert str(caught.value).startswith(f"{_ROOT}:3: '## ")
    assert detail in str(caught.value)
    assert caught.value.exit_code == _INVALID


def test_a_heading_that_is_not_utf8_fails_naming_its_line() -> None:
    """The heading is decoded for its grammar only, strictly."""
    with pytest.raises(ChangelogError, match=r"^CHANGELOG\.md:7: not UTF-8"):
        parse_generated_file(_ROOT, encoded(HEADER + "\n") + b"## [v0.14.0] - \xff\n")


def test_a_mixed_generated_file_fails_naming_its_first_differing_line() -> None:
    """Line 3 is the first CRLF line of an LF root."""
    with pytest.raises(ChangelogError, match=r"^CHANGELOG\.md:3: ends with CRLF"):
        parse_generated_file(_ROOT, b"# Title\n\n\r\n## [v0.14.0] - T\n")


def test_an_archive_ending_differing_from_its_root_fails() -> None:
    """An archive parsed with its root's ending must use it."""
    content = encoded(archive_text(_ARCHIVE, [released("0.13.0")]), LineEnding.CRLF)
    with pytest.raises(ChangelogError, match=r"^docs/CHANGELOG\.v0\.1\.0-v0\.13\.9\.md:1: ends with CRLF, but the set uses LF"):
        parse_generated_file(_ARCHIVE.file, content, LineEnding.LF)


def test_an_archive_with_its_root_ending_parses() -> None:
    """The given ending is the file's."""
    content = encoded(archive_text(_ARCHIVE, [released("0.13.0")]), LineEnding.CRLF)
    assert parse_generated_file(_ARCHIVE.file, content, LineEnding.CRLF).ending is LineEnding.CRLF


@pytest.mark.parametrize("parse", [parse_generated_file, parse_curated_file])
def test_an_open_fence_fails_in_both_modes(parse: Callable[[str, bytes], ParsedFile]) -> None:
    """The opening line is named."""
    with pytest.raises(ChangelogError, match=r"^CHANGELOG\.md:3: a fenced code block opens here"):
        parse(_ROOT, b"# Title\n\n```\n## 0.0.25\n")


def test_curated_sections_name_their_version_or_none() -> None:
    """`## Unreleased` is a boundary naming no version; the versioned ones carry their key."""
    parsed = parse_curated_file(_ROOT, encoded(_CURATED))
    assert parsed.preamble == b"# Changelog\n\n"
    assert [(section.line, section.kind, section.key) for section in parsed.sections] == [
        (3, SectionKind.NO_VERSION, None), (5, SectionKind.CURATED, (0, 0, 24)), (9, SectionKind.CURATED, (0, 0, 23))]
    assert parsed.sections[0].span == b"## Unreleased\n\n"


def test_a_fenced_curated_heading_is_no_section() -> None:
    """A `## 0.0.25` example inside a fence is not the target."""
    parsed = parse_curated_file(_ROOT, b"## 0.0.24\n\n```text\n## 0.0.25\n```\n")
    assert [section.key for section in parsed.sections] == [(0, 0, 24)]


def test_a_curated_heading_outside_the_forms_fails_naming_its_line() -> None:
    """Line 3 looks versioned and fits none of the four forms."""
    with pytest.raises(ChangelogError) as caught:
        parse_curated_file(_ROOT, b"# Changelog\n\n## [0.0.25 notes\n")
    assert str(caught.value).startswith(f"{_ROOT}:3: '## [0.0.25 notes': looks versioned but fits none of ")
    assert caught.value.exit_code == _INVALID


def test_reading_a_curated_file_names_every_heading_outside_the_forms() -> None:
    """Step 9: lines 3 and 7 are named in order and read as boundaries naming no version; the parse names line 3."""
    content = b"# Changelog\n\n## [0.0.25 notes\n\n## 0.0.24\n\n## v0.0.23]\n"
    read = read_curated_file(_ROOT, content)
    parsed, refused = read.parsed, read.refused
    assert read.unclosed is None
    assert [(section.line, section.kind, section.key) for section in parsed.sections] == [
        (3, SectionKind.NO_VERSION, None), (5, SectionKind.CURATED, (0, 0, 24)), (7, SectionKind.NO_VERSION, None)]
    assert [problem.split(": ", 2)[:2] for problem in refused] == [[f"{_ROOT}:3", "'## [0.0.25 notes'"],
                                                                   [f"{_ROOT}:7", "'## v0.0.23]'"]]
    assert parsed.preamble + b"".join(section.span for section in parsed.sections) == content
    with pytest.raises(ChangelogError) as caught:
        parse_curated_file(_ROOT, content)
    assert str(caught.value) == refused[0]


def test_a_heading_inside_a_list_items_fence_names_no_section() -> None:
    """Round 2: the indented `## 0.0.25` sits in the item's fenced block; `## 0.0.24` after it is the only section."""
    read = read_curated_file(_ROOT, b"# Title\n\n- ~~~\n  ## 0.0.25\n  ~~~\n\n## 0.0.24\n")
    assert ([(section.line, section.key) for section in read.parsed.sections], read.unclosed) == ([(7, (0, 0, 24))], None)


def test_a_fence_a_list_item_leaves_open_stops_the_read() -> None:
    """Round 2: the item's fence still open at the end hides the indented heading; the section above it is read."""
    read = read_curated_file(_ROOT, b"# Title\n\n## 0.0.25\n\n- ~~~\n  ## 0.0.24\n")
    assert [(section.line, section.key) for section in read.parsed.sections] == [(3, (0, 0, 25))]
    assert read.unclosed == (f"{_ROOT}:5: a fenced code block opens here and never closes, hiding every heading after "
                             "it; close it with a line '~~~'")


@pytest.mark.parametrize("ending", list(LineEnding))
def test_reading_a_curated_file_stops_at_an_open_fence_and_names_it(ending: LineEnding) -> None:
    """Step 9: the headings above the fence are read and named, the last section ending at the fence; then its failure."""
    content = encoded("# Title\n\n## [0.0.26 notes\n\n## 0.0.25\n\n~~~\n## 0.0.24\n", ending)
    read = read_curated_file(_ROOT, content)
    end = ending.terminator
    assert [(section.line, section.key, section.span) for section in read.parsed.sections] == [
        (3, None, b"## [0.0.26 notes" + end + end), (5, (0, 0, 25), b"## 0.0.25" + end + end)]
    assert (read.parsed.ending, [problem.split(": ", 1)[0] for problem in read.refused]) == (ending, [f"{_ROOT}:3"])
    assert read.unclosed == (f"{_ROOT}:7: a fenced code block opens here and never closes, hiding every heading after "
                             "it; close it with a line '~~~'")


def test_a_curated_file_may_mix_endings() -> None:
    """Curated files are never written: their endings matter only to parsing, the first one is kept."""
    parsed = parse_curated_file(_ROOT, b"# Changelog\r\n\n## 0.0.24\r\n")
    assert parsed.ending is LineEnding.CRLF
    assert parsed.sections[0].span == b"## 0.0.24\r\n"


def test_a_curated_file_without_terminated_line_is_lf() -> None:
    """Nothing to observe: LF."""
    assert parse_curated_file(_ROOT, b"## 0.0.24").ending is LineEnding.LF


@pytest.mark.parametrize("ending", list(LineEnding))
def test_inserting_above_a_final_section_keeps_its_trailing_lines(ending: LineEnding) -> None:
    """A space-only line and two empty lines stay at the end of the archive."""
    final = released("0.13.0", body="Notes.\n  \n\n")
    parsed = parse_generated_file(_ARCHIVE.file, encoded(archive_text(_ARCHIVE, [final]), ending), ending)
    fresh = Generated(encoded(released("0.13.1", body="Fix.\n"), ending))
    arranged = arrange(parsed.preamble, [fresh, parsed.sections[0]], ending)
    assert arranged == parsed.preamble + encoded(released("0.13.1", body="Fix.\n"), ending) + encoded(final, ending)
    assert arranged.endswith(encoded("Notes.\n  \n\n\n", ending))


def test_a_former_last_section_moves_ahead_with_the_next_heading_following_directly() -> None:
    """A span ending with its line ending gets no extra empty line."""
    last = "## [v0.13.0] - T\n\n- feat: x\n"
    moved = parse_generated_file(_ARCHIVE.file, encoded(archive_text(_ARCHIVE, [released("0.13.1"), last]))).sections[1]
    other = parse_generated_file(_ROOT, encoded(root_text([released("0.12.0")]))).sections[0]
    arranged = arrange(b"", [moved, other], LineEnding.LF)
    assert arranged == encoded(last + released("0.12.0"))


def test_a_span_without_final_line_ending_that_must_be_followed_is_refused() -> None:
    """The refusal names the span's file, its last line and the missing line ending."""
    content = encoded(archive_text(_ARCHIVE, [released("0.13.1"), "## [v0.13.0] - T\n\n- feat: x"]))
    parsed = parse_generated_file(_ARCHIVE.file, content)
    other = Generated(b"## [v0.12.0] - T\n")
    with pytest.raises(ChangelogError) as caught:
        arrange(b"", [parsed.sections[1], other], LineEnding.LF)
    assert str(caught.value) == (
        f"{_ARCHIVE.file}:15: the section of line 13 ends without a line ending, as the last of its file, and must "
        "now be followed by another section; the engine never changes an existing section: add the line ending "
        f"(LF) at the end of {_ARCHIVE.file}")
    assert caught.value.exit_code == _INVALID


def test_a_span_without_final_line_ending_may_stay_last() -> None:
    """Nothing follows it, so nothing changes."""
    parsed = parse_generated_file(_ROOT, encoded(root_text(["## [v0.13.0] - T\n\n- feat: x"])))
    assert arrange(parsed.preamble, parsed.sections, LineEnding.LF).endswith(b"- feat: x")


@pytest.mark.parametrize("ending", list(LineEnding))
def test_generated_material_takes_the_canonical_layout(ending: LineEnding) -> None:
    """One empty line before another section, its last line ending at the end of the file."""
    end = ending.terminator
    first = Generated(b"## [v0.15.0-SNAPSHOT unreleased] T" + end + end + b"notes" + end + b"  " + end + end)
    last = Generated(b"## [v0.14.0] - T" + end + end + b"- feat: x")
    assert arrange(b"", [first, last], ending) == (b"## [v0.15.0-SNAPSHOT unreleased] T" + end + end + b"notes" + end
                                                   + end + b"## [v0.14.0] - T" + end + end + b"- feat: x" + end)


def test_an_empty_arrangement_is_its_preamble() -> None:
    """No section: the preamble alone."""
    assert arrange(b"# T\n\n", [], LineEnding.LF) == b"# T\n\n"


@pytest.mark.parametrize(("span", "content", "expected"), [
    (b"## [v0.15.0 unreleased] T\n\n- x\n\n", b"## [v0.15.0 unreleased] T\n\n- x\n", True),
    (b"## [v0.15.0 unreleased] T\n\n- x\n  \n\n", b"## [v0.15.0 unreleased] T\n\n- x\n\n", True),
    (b"## [v0.15.0 unreleased] T\n\n- x\n", b"## [v0.15.0 unreleased] T\n\n- y\n", False),
    (b"## [v0.15.0 unreleased] T\n\n- x", b"## [v0.15.0 unreleased] T\n\n- x\n", False),
])
def test_same_as_generated_ignores_trailing_blank_lines_only(span: bytes, content: bytes, *, expected: bool) -> None:
    """The present span is kept, separator included, when its text is the generated one."""
    assert same_as_generated(span, content) is expected


# eof
