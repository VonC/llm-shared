"""Lines, line endings and fenced blocks of a changelog file.

Step 3 of v0.14.0 changelog-management (design "Lines, line endings and
fenced blocks"; decisions Q05 and Q06). LF, CRLF and a last line without
terminator split and join back to the same bytes, a lone carriage return
staying inside its line. A file uses one line ending: a mixed file fails
naming its first differing line, and so does an archive whose ending differs
from its root's; a file without a terminated line takes the expected ending,
or LF. Backtick and tilde fences of three or more, indented up to three
spaces, hide their lines, fences included, until a fence of the same
character, at least as long and followed only by spaces or tabs, closes them;
a backtick fence whose info string holds a backtick is inline code. A fence
still open at the end fails naming its opening line and the closing fence,
worded by `fence_never_closes`, which curated reading shares (Step 9). A
heading line that is not UTF-8 fails naming its line; every failure has
status 2 unless stated.
"""

from __future__ import annotations

import pytest

from tools.release_workflow.changelog.text import (
    ChangelogError,
    FenceTracker,
    LineEnding,
    ending_of,
    fence_never_closes,
    line_ending,
    line_text,
    located,
    shown,
    split_lines,
    strip_ending,
)

_INVALID = 2


def _inside(text: str) -> list[bool]:
    """Track the fences of LF text and return, per line, whether it sits inside a block."""
    lines = split_lines(text.encode("utf-8"))
    fences = FenceTracker("CHANGELOG.md", lines)
    return [fences.inside(index) for index in range(len(lines))]


def test_lf_crlf_and_an_unterminated_last_line_split_and_join_back() -> None:
    """Each line keeps its own terminator; the last one may have none."""
    content = b"# Title\n\r\n## [v0.1.0] - T\r\nlast"
    lines = split_lines(content)
    assert lines == (b"# Title\n", b"\r\n", b"## [v0.1.0] - T\r\n", b"last")
    assert b"".join(lines) == content


def test_empty_content_has_no_line() -> None:
    """Nothing to split gives no line, and a final line feed opens no empty line."""
    assert split_lines(b"") == ()
    assert split_lines(b"a\n") == (b"a\n",)


def test_a_lone_carriage_return_stays_inside_its_line() -> None:
    """Only a line feed ends a line."""
    assert split_lines(b"a\rb\nc") == (b"a\rb\n", b"c")


@pytest.mark.parametrize(("line", "ending"), [(b"a\n", LineEnding.LF), (b"a\r\n", LineEnding.CRLF), (b"a", None), (b"\r", None)])
def test_ending_of_each_line(line: bytes, ending: LineEnding | None) -> None:
    """LF, CRLF, or none for a last line without line feed."""
    assert ending_of(line) is ending


@pytest.mark.parametrize(("line", "stripped"), [(b"a\n", b"a"), (b"a\r\n", b"a"), (b"a", b"a"), (b"a\r", b"a\r")])
def test_strip_ending_removes_only_the_terminator(line: bytes, stripped: bytes) -> None:
    """A lone carriage return is content, not a terminator."""
    assert strip_ending(line) == stripped


@pytest.mark.parametrize("ending", list(LineEnding))
def test_a_consistent_file_gives_its_line_ending(ending: LineEnding) -> None:
    """Every terminated line ends the same way; a last line without terminator is fine."""
    end = ending.terminator
    assert line_ending("CHANGELOG.md", (b"# Title" + end, end, b"## [v0.1.0] - T" + end, b"last")) is ending


@pytest.mark.parametrize("lines", [(), (b"only line",)])
def test_a_file_without_terminated_line_uses_lf(lines: tuple[bytes, ...]) -> None:
    """With nothing to observe and nothing expected, LF, the ending of a new root."""
    assert line_ending("CHANGELOG.md", lines) is LineEnding.LF


def test_a_file_without_terminated_line_keeps_the_expected_ending() -> None:
    """An archive with nothing to observe takes its root's ending."""
    assert line_ending("docs/CHANGELOG.v0.1.0-v0.13.9.md", (b"x",), LineEnding.CRLF) is LineEnding.CRLF


def test_a_mixed_file_fails_naming_its_first_differing_line() -> None:
    """Line 3 is the first CRLF of a file whose first line ends with LF."""
    with pytest.raises(ChangelogError) as caught:
        line_ending("CHANGELOG.md", (b"a\n", b"b\n", b"c\r\n", b"d\n", b"e\r\n"))
    assert str(caught.value) == "CHANGELOG.md:3: ends with CRLF, but line 1 ends with LF; a changelog file uses one line ending"
    assert caught.value.exit_code == _INVALID


def test_an_archive_ending_differs_from_the_root() -> None:
    """The first line of a CRLF archive differs from an LF root."""
    path = "docs/CHANGELOG.v0.1.0-v0.13.9.md"
    with pytest.raises(ChangelogError) as caught:
        line_ending(path, (b"# Changelog\r\n", b"\r\n"), LineEnding.LF)
    assert str(caught.value) == (f"{path}:1: ends with CRLF, but the set uses LF, the line ending of its root "
                                 "CHANGELOG.md; every file of a generated set uses the root's line ending")


def test_an_archive_with_the_root_ending_passes() -> None:
    """The expected ending is returned when every line follows it."""
    assert line_ending("docs/CHANGELOG.v0.1.0-v0.13.9.md", (b"a\r\n", b"b"), LineEnding.CRLF) is LineEnding.CRLF


def test_line_text_decodes_without_terminator() -> None:
    """A heading line is read as UTF-8 text without its line ending."""
    assert line_text("CHANGELOG.md", 9, "## [v0.14.0] - Café\r\n".encode()) == "## [v0.14.0] - Café"


def test_a_line_that_is_not_utf8_fails_naming_it() -> None:
    """The file, the line and the byte of the line are named."""
    with pytest.raises(ChangelogError) as caught:
        line_text("CHANGELOG.md", 9, b"## [v0.14.0] - \xff\n")
    assert str(caught.value) == "CHANGELOG.md:9: not UTF-8 at byte 16 of the line; a changelog file is UTF-8"
    assert caught.value.exit_code == _INVALID


def test_shown_escapes_bytes_for_a_message() -> None:
    """A message never fails on a line it quotes."""
    assert shown(b"a\xffb\r\n") == "a\\xffb"


def test_changelog_error_keeps_a_stated_status() -> None:
    """Status 2 by default, another when the caller states it."""
    assert ChangelogError("x").exit_code == _INVALID
    assert ChangelogError("x", exit_code=1).exit_code == 1
    assert located("CHANGELOG.md", 4, "detail") == "CHANGELOG.md:4: detail"


@pytest.mark.parametrize(("fence", "closing"), [("```", "```"), ("~~~", "~~~"), ("````text", "````"),
                                               ("~~~ python", "   ~~~"), ("   ```", "```")])
def test_a_fence_hides_its_lines_until_it_closes(fence: str, closing: str) -> None:
    """The opening fence, the content and the closing fence are inside; lines around are not."""
    text = f"before\n{fence}\n## 0.0.25\n{closing}\nafter\n"
    assert _inside(text) == [False, True, True, True, False]


def test_a_fence_indented_four_spaces_is_not_a_fence() -> None:
    """Four spaces make an indented code line, not a fence."""
    assert _inside("    ```\n## 0.0.25\n") == [False, False]


@pytest.mark.parametrize("closing", ["```", "~~~~", "```` text", "    ````"])
def test_only_a_matching_fence_closes(closing: str) -> None:
    """A shorter run, the other character, an info string or four spaces leave a block open."""
    text = f"````\n{closing}\n## hidden\n````\nafter\n"
    assert _inside(text) == [True, True, True, True, False]


def test_a_longer_fence_with_trailing_spaces_closes() -> None:
    """At least the same length, then only spaces or tabs."""
    assert _inside("```\nx\n`````  \t\nafter\n") == [True, True, True, False]


def test_two_backticks_open_nothing() -> None:
    """A fence takes three characters at least."""
    assert _inside("``\n## 0.0.25\n") == [False, False]


def test_a_backtick_info_string_with_a_backtick_is_inline_code() -> None:
    """```` ```a``` ```` is a code span, not a fence; a tilde fence may hold backticks."""
    assert _inside("```a```\nafter\n") == [False, False]
    assert _inside("~~~ a`b\nx\n~~~\n") == [True, True, True]


def test_a_fence_open_at_the_end_fails_naming_its_opening_line() -> None:
    """The opening line is named with the fence that would close it."""
    lines = split_lines(b"# Title\n\n````text\n## 0.0.25\n```\n")
    with pytest.raises(ChangelogError) as caught:
        FenceTracker("CHANGELOG.md", lines)
    assert str(caught.value) == ("CHANGELOG.md:3: a fenced code block opens here and never closes, hiding every "
                                 "heading after it; close it with a line '````'")
    assert caught.value.exit_code == _INVALID


def test_the_open_fence_failure_is_worded_from_its_line_and_run() -> None:
    """Step 9: the 0-based opening line, named 1-based, and the fence that would close it, as `FenceTracker` words it."""
    assert fence_never_closes("docs/a.md", 6, "~~~") == ("docs/a.md:7: a fenced code block opens here and never "
                                                       "closes, hiding every heading after it; close it with a line '~~~'")


def test_a_crlf_fence_is_tracked_like_an_lf_one() -> None:
    """The terminator is not part of the fence or of its info string."""
    lines = split_lines(b"```\r\nx\r\n```\r\nafter\r\n")
    fences = FenceTracker("CHANGELOG.md", lines)
    assert [fences.inside(index) for index in range(len(lines))] == [True, True, True, False]


# eof
