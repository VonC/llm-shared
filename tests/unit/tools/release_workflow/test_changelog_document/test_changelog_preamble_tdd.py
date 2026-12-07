"""The root and archive preambles of a generated changelog set.

Step 3 of v0.14.0 changelog-management (design "Preambles of generated
files"; decisions Q04 and Q07; requirement Q04, Q13 and Q21). Built bytes
follow the design's grammar: the header of `changelog-header.md` with its
endings normalized and its trailing blank lines removed, one empty line,
then `Older releases:`, one empty line, one link per archive newest range
first and one empty line; an archive gets its range title, one empty line,
the link back and one empty line. An existing root preamble reads as the
header, one empty line and an optional link block, its links returned in
file order, newest range first; any other line, a backwards link (first
version higher than last, first or later in the block) or one not wholly
older than the one above it included, fails naming it, the expected text and
the header, saying the engine owns those lines; a one-version link is valid. A link version number longer
than Python reads fails naming its line. An archive preamble must equal
its two lines exactly; otherwise the failure names each line to insert,
replace or remove and shows both lines ready to type.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.changelog_support import (
    DIGIT_LIMIT,
    HEADER,
    archive_range,
    archive_text,
    digit_limit,
    encoded,
    link_block,
    released,
    root_text,
)
from tools.release_workflow.changelog.document import (
    archive_preamble,
    check_archive_preamble,
    check_root_preamble,
    parse_generated_file,
    root_preamble,
)
from tools.release_workflow.changelog.text import ChangelogError, LineEnding

if TYPE_CHECKING:
    from tools.release_workflow.changelog.settings import ArchiveRange

_ROOT = "CHANGELOG.md"
_INVALID = 2
_OLD = archive_range("0.1.0", "0.9.9")
_NEW = archive_range("0.10.0", "0.13.9")
_OVERLAP = archive_range("0.9.0", "0.10.0")
_SINGLE = archive_range("0.9.9", "0.9.9")
_BACKWARD = archive_range("2.0.0", "1.0.0")
_BACKWARD_LOW = archive_range("0.9.9", "0.1.0")
_FORWARD = "a link to a range whose first version is not higher than its last, as a declared archive range"
_HEADING = released("0.14.0").split("\n", 1)[0]
_LINK_FORM = "a link like '- [vA.B.C to vD.E.F](docs/CHANGELOG.vA.B.C-vD.E.F.md)'"
_OWNED = ("; the engine owns every line before the first section (the header of changelog-header.md, one empty "
          "line, then the archive links) and never rewrites them: make the file agree with changelog-header.md. "
          "Expected header:\n")


def _link(archive: ArchiveRange) -> str:
    """Spell the link line of `archive`, without its line ending."""
    return f"- [v{archive.first} to v{archive.last}]({archive.file})"


def _older_than(newer: ArchiveRange) -> str:
    """What the grammar expects below the link of `newer`."""
    return (f"a link to a range older than v{newer.first} to v{newer.last}, the one above it, since the links go "
            "newest range first")


def _check_root(text: str, header: str = HEADER, ending: LineEnding = LineEnding.LF) -> tuple[ArchiveRange, ...]:
    """Parse a root written as LF text with `ending` and check its preamble against `header`."""
    return check_root_preamble(parse_generated_file(_ROOT, encoded(text, ending)), encoded(header))


def _root_refusal(text: str, header: str = HEADER) -> str:
    """Expect the root preamble check to fail with status 2 and return its message."""
    with pytest.raises(ChangelogError) as caught:
        _check_root(text, header)
    assert caught.value.exit_code == _INVALID
    return str(caught.value)


@pytest.mark.parametrize("ending", list(LineEnding))
def test_root_preamble_bytes_follow_the_grammar(ending: LineEnding) -> None:
    """Header, empty line, `Older releases:`, empty line, links newest first, empty line."""
    built = root_preamble(encoded(HEADER), [_OLD, _NEW], ending)
    assert built == encoded(HEADER + "\n" + link_block([_NEW, _OLD]), ending)
    assert root_preamble(encoded(HEADER), [], ending) == encoded(HEADER + "\n", ending)


@pytest.mark.parametrize(("header", "ending", "expected"), [
    (b"# T\r\n\r\nText\r\n\r\n  \r\n", LineEnding.LF, b"# T\n\nText\n\n"),
    (b"# T", LineEnding.CRLF, b"# T\r\n\r\n"),
    (b"", LineEnding.LF, b"\n"),
])
def test_the_header_is_normalized_and_trimmed(header: bytes, ending: LineEnding, expected: bytes) -> None:
    """The root's line ending, no trailing blank line, then the one empty line."""
    assert root_preamble(header, [], ending) == expected


@pytest.mark.parametrize("ending", list(LineEnding))
def test_archive_preamble_bytes_follow_the_grammar(ending: LineEnding) -> None:
    """Range title, empty line, link back, empty line."""
    expected = "# Changelog v0.10.0 to v0.13.9\n\nNewer releases: [CHANGELOG.md](../CHANGELOG.md)\n\n"
    assert archive_preamble(_NEW, ending) == encoded(expected, ending)


@pytest.mark.parametrize("ending", list(LineEnding))
def test_a_root_without_links_reads_no_archive(ending: LineEnding) -> None:
    """Header and empty line only."""
    assert _check_root(root_text([released("0.14.0")]), ending=ending) == ()


def test_a_root_reads_its_links_newest_first() -> None:
    """The link block is read in file order, newest range first; placement compares it with the settings later."""
    assert _check_root(root_text([released("0.14.0")], [_NEW, _OLD])) == (_NEW, _OLD)


@pytest.mark.parametrize("links", [[_SINGLE], [_NEW, _SINGLE]])
def test_a_one_version_range_is_a_valid_link(links: list[ArchiveRange]) -> None:
    """A range whose first and last versions are equal is forward, alone or below a newer one."""
    assert _check_root(root_text([released("0.14.0")], links)) == tuple(links)


def test_a_link_version_number_too_long_to_read_fails_naming_its_line() -> None:
    """Line 9 fits the link form, but Python reads no number past its digit limit: status 2, file unchanged."""
    with digit_limit() as digits:
        link = f"- [v0.{digits}.0 to v0.{digits}.1](docs/CHANGELOG.v0.{digits}.0-v0.{digits}.1.md)"
        message = _root_refusal(HEADER + "\nOlder releases:\n\n" + link + "\n\n" + released("0.14.0"))
    assert message == (f"{_ROOT}:9: '{link}': a version number of {DIGIT_LIMIT + 1} digits is longer than the "
                       f"{DIGIT_LIMIT} digits Python reads as a number")


@pytest.mark.parametrize("ending", list(LineEnding))
def test_a_built_root_preamble_reads_back(ending: LineEnding) -> None:
    """An LF `changelog-header.md` fits a root of either ending once normalized."""
    content = root_preamble(encoded(HEADER), [_OLD, _NEW], ending) + encoded(released("0.14.0"), ending)
    assert check_root_preamble(parse_generated_file(_ROOT, content), encoded(HEADER)) == (_NEW, _OLD)


def test_a_stale_header_line_fails_naming_it_and_the_expected_header() -> None:
    """Line 3 differs from `changelog-header.md`; the engine never rewrites it."""
    header = "# LLM-Shared workflow tools\n\nNew paragraph.\n"
    message = _root_refusal(root_text([released("0.14.0")]), header)
    assert message == (f"{_ROOT}:3: found 'Shared instructions, skills, scripts, and Python tools that drive an LLM' "
                       f"where the generated root expects 'New paragraph.'{_OWNED}"
                       "# LLM-Shared workflow tools\n\nNew paragraph.")


@pytest.mark.parametrize(("text", "named"), [
    (HEADER + released("0.14.0"), f"{_ROOT}:6: found '{_HEADING}' where the generated root expects an empty line"),
    (released("0.14.0"), f"{_ROOT}:1: found '{_HEADING}' where the generated root expects '# LLM-Shared workflow tools'"),
    ("", f"{_ROOT}:1: found the end of the file where the generated root expects '# LLM-Shared workflow tools'"),
    (HEADER + "\nSome text\n", f"{_ROOT}:7: found 'Some text' where the generated root expects 'Older releases:'"),
    (HEADER + "\nOlder releases:\n" + f"- [v0.1.0 to v0.9.9]({_OLD.file})\n\n",
     f"{_ROOT}:8: found '- [v0.1.0 to v0.9.9]({_OLD.file})' where the generated root expects an empty line"),
    (HEADER + "\nOlder releases:\n\n- [v0.1.0 to v0.9.9](docs/CHANGELOG.v0.1.0-v0.9.8.md)\n\n",
     f"{_ROOT}:9: found '- [v0.1.0 to v0.9.9](docs/CHANGELOG.v0.1.0-v0.9.8.md)' where the generated root expects {_LINK_FORM}"),
    (HEADER + "\nOlder releases:\n\n- [v0.01.0 to v0.9.9](docs/CHANGELOG.v0.01.0-v0.9.9.md)\n\n",
     f"{_ROOT}:9: found '- [v0.01.0 to v0.9.9](docs/CHANGELOG.v0.01.0-v0.9.9.md)' where the generated root expects {_LINK_FORM}"),
    (HEADER + "\nOlder releases:\n\nSee the archives.\n\n",
     f"{_ROOT}:9: found 'See the archives.' where the generated root expects {_LINK_FORM}"),
    (HEADER + "\nOlder releases:\n" + released("0.14.0"),
     f"{_ROOT}:8: found '{_HEADING}' where the generated root expects an empty line"),
    (HEADER + "\nOlder releases:\n\n\n" + released("0.14.0"),
     f"{_ROOT}:9: found an empty line where the generated root expects {_LINK_FORM}"),
    (HEADER + "\nOlder releases:\n\n" + released("0.14.0"),
     f"{_ROOT}:9: found '{_HEADING}' where the generated root expects {_LINK_FORM}"),
    (HEADER + "\n" + link_block([_OLD]).rstrip("\n") + "\n" + released("0.14.0"),
     f"{_ROOT}:10: found '{_HEADING}' where the generated root expects an empty line"),
    (HEADER + "\n" + link_block([_OLD]) + "extra\n" + released("0.14.0"),
     f"{_ROOT}:11: found 'extra' where the generated root expects the first section"),
    (root_text([released("0.14.0")], [_OLD, _NEW]),
     f"{_ROOT}:10: found '{_link(_NEW)}' where the generated root expects {_older_than(_OLD)}"),
    (root_text([released("0.14.0")], [_NEW, _NEW]),
     f"{_ROOT}:10: found '{_link(_NEW)}' where the generated root expects {_older_than(_NEW)}"),
    (root_text([released("0.14.0")], [_NEW, _OVERLAP]),
     f"{_ROOT}:10: found '{_link(_OVERLAP)}' where the generated root expects {_older_than(_NEW)}"),
    (root_text([released("0.14.0")], [_NEW, _OLD, _NEW]),
     f"{_ROOT}:11: found '{_link(_NEW)}' where the generated root expects {_older_than(_OLD)}"),
    (root_text([released("0.14.0")], [_BACKWARD]),
     f"{_ROOT}:9: found '{_link(_BACKWARD)}' where the generated root expects {_FORWARD}"),
    (root_text([released("0.14.0")], [_NEW, _BACKWARD_LOW]),
     f"{_ROOT}:10: found '{_link(_BACKWARD_LOW)}' where the generated root expects {_FORWARD}"),
])
def test_any_other_root_preamble_line_fails_naming_it(text: str, named: str) -> None:
    """The line, what was found, what the grammar expects there, and the header."""
    message = _root_refusal(text)
    assert message.startswith(named + _OWNED), message
    assert message.endswith(HEADER.rstrip("\n"))


@pytest.mark.parametrize("ending", list(LineEnding))
def test_an_exact_archive_preamble_passes(ending: LineEnding) -> None:
    """The file is provably the engine's archive."""
    parsed = parse_generated_file(_NEW.file, encoded(archive_text(_NEW, [released("0.13.0")]), ending), ending)
    check_archive_preamble(parsed, _NEW)


def test_a_wrong_archive_title_names_the_line_to_replace() -> None:
    """The failure explains why and shows the two lines ready to type."""
    content = encoded(archive_text(archive_range("0.10.0", "0.13.8"), [released("0.13.0")]))
    with pytest.raises(ChangelogError) as caught:
        check_archive_preamble(parse_generated_file(_NEW.file, content), _NEW)
    assert str(caught.value) == (
        f"{_NEW.file}:1: the engine cannot prove this file is its archive of v0.10.0 to v0.13.9: the lines before its "
        "first section differ from the ones it writes, and it never rewrites them. Edit the file:\n"
        "- line 1: replace '# Changelog v0.10.0 to v0.13.8' with '# Changelog v0.10.0 to v0.13.9'\n"
        "The two lines, ready to type, each followed by an empty line:\n"
        "# Changelog v0.10.0 to v0.13.9\nNewer releases: [CHANGELOG.md](../CHANGELOG.md)")
    assert caught.value.exit_code == _INVALID


@pytest.mark.parametrize(("preamble", "first", "edits"), [
    ("# Changelog v0.10.0 to v0.13.9\n\n",
     ":3: ", ["- before line 3: insert 'Newer releases: [CHANGELOG.md](../CHANGELOG.md)'", "- before line 3: insert an empty line"]),
    ("# Changelog v0.10.0 to v0.13.9\n\nstray\nNewer releases: [CHANGELOG.md](../CHANGELOG.md)\n\n",
     ":3: ", ["- line 3: remove 'stray'"]),
    ("# Changelog v0.10.0 to v0.13.9\nNewer releases: [CHANGELOG.md](../CHANGELOG.md)\n\n",
     ":2: ", ["- before line 2: insert an empty line"]),
    ("", ":1: ", ["- before line 1: insert '# Changelog v0.10.0 to v0.13.9'", "- before line 1: insert an empty line",
                  "- before line 1: insert 'Newer releases: [CHANGELOG.md](../CHANGELOG.md)'",
                  "- before line 1: insert an empty line"]),
])
def test_each_archive_line_to_insert_or_remove_is_named(preamble: str, first: str, edits: list[str]) -> None:
    """Missing and extra lines are named where they must change."""
    content = encoded(preamble + released("0.13.0"))
    with pytest.raises(ChangelogError) as caught:
        check_archive_preamble(parse_generated_file(_NEW.file, content), _NEW)
    message = str(caught.value)
    assert message.startswith(_NEW.file + first)
    assert message.split("Edit the file:\n", 1)[1].split("\nThe two lines", 1)[0] == "\n".join(edits)


# eof
