"""Working links of a curated file and the archive links curated validation requires.

Step 9 of v0.14.0 changelog-management (design "Curated archive links";
requirement Q13, Q22 and Q23):

- `working_links` (`curated_links`) lists inline links and reference links
  whose definition exists, full, collapsed and shortcut, with the line of
  their text, in both line endings. A link inside inline code, a code span
  over two lines or a fenced block, an unused definition, an image, an
  escaped bracket and a full reference to an undefined label render none.
  Titles, angle brackets, nested brackets, escapes and a link over two lines
  are read; an inline link without its closing parenthesis, or followed by a
  bracket that opens no label, falls back to a shortcut; the first
  definition of a label wins, matched without case or extra whitespace; a
  backtick run without its closer is plain text; bytes that are not UTF-8
  are replaced. Deeply nested brackets stay linear.
- Blocks, as CommonMark reads them (round 1 of code review): indented code
  after a blank line, in a list item or a block quote, HTML blocks of every
  kind and inline HTML comments render no link; a definition never
  interrupts a paragraph, a code span over lines included, but starts a list
  item; list items end code spans, nest by their content column and hold
  fences of their own; a lazy line continues a quoted paragraph; setext
  underlines and thematic breaks end a paragraph; an empty item or one
  numbered other than 1 does not interrupt one; list items nest at most 32
  deep. A link inside an image description is alternative text unless the
  image never closes; a linked image is a link. Character references are
  decoded in destinations, an unknown one kept, an invalid code point
  replaced.
- Round 2 of code review: a backslash is literal inside a code span, so the
  backtick after it closes the span, while an escaped backtick opens none;
  raw HTML (tags and their attributes, comments, processing instructions,
  declarations, CDATA) and autolinks render no link from their text, an
  unclosed one being plain text, and stay linear; a definition's destination
  or title may sit on the next line, a title followed by text dropping
  out; a fence in a list item closes with an indented fence or with its
  item.
- Round 3 of code review: a fenced or HTML block strips only its own
  container's prefix, so `> ~~~` inside a top-level fence, or an extra quote
  marker inside a quoted one, closes nothing, a quoted fence left open with
  such a line still fails, a line holding only `>` inside a top-level HTML
  block is not blank, and an HTML block ends with its block quote or list
  item.
- `resolve` refuses an absolute URL, `/`, a backslash and a drive such as `C:`,
  removes a `#fragment`, percent-decodes `%20` and normalizes `.` and `..`
  from the linking file's directory.
- In validation, the root needs a working link to each archive holding a
  release and each archive one back: an archive linked only inside inline
  code, only by an unused definition, or by an absolute destination fails;
  `[archive][old]` with its definition, a fragment and a percent-encoded dot
  pass, as do a character reference with a trailing fragment, inline and in a
  definition, and a stale extra mention is ignored; an indented, commented,
  HTML-wrapped or never-defined link fails, and so do a link in a code span
  closed after a backslash, in an HTML attribute, in a list item's fence,
  in a top-level fence holding `> ~~~`, or defined over two lines but never
  used, while the link right after each, or the definition used, passes. A file kept at an empty declared
  range is checked both ways; an empty range without a file needs nothing.
  The suggested link back starts from the archive's folder.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.changelog_support import (
    CuratedProject,
    curated_inputs,
    curated_settings,
    encoded,
)
from tools.release_workflow.changelog.curated import CuratedReport, validate
from tools.release_workflow.changelog.curated_links import Link, resolve, working_links
from tools.release_workflow.changelog.text import ChangelogError, LineEnding

if TYPE_CHECKING:
    from pathlib import Path

    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

_ROOT = "CHANGELOG.md"
_A = "docs/a.md"
_ARCHIVE = "docs/CHANGELOG.v0.0.1-v0.0.21.md"
_EMPTY = "docs/CHANGELOG.v0.0.1-v0.0.9.md"
_ARCHIVED = curated_settings(("0.0.1", "0.0.21"), recent_from="0.0.22")
_SPLIT = curated_settings(("0.0.1", "0.0.9"), ("0.0.10", "0.0.21"), recent_from="0.0.22")
_SPLIT_ARCHIVE = "docs/CHANGELOG.v0.0.10-v0.0.21.md"
_BACK = "Newer releases: [CHANGELOG.md](../CHANGELOG.md)"
_TARGET_NOTICE = "the section for 0.0.25 is still to write: add a heading such as '## 0.0.25' before its release"
_LINKS = "the root and its archives need a working relative Markdown link to each other, outside code"
_NO_ROOT_LINK = (f"CHANGELOG.md has no working link to {_ARCHIVE}; add one, such as: [v0.0.1 to v0.0.21]({_ARCHIVE})")
_NO_BACK_LINK = f"{_ARCHIVE} has no working link back to CHANGELOG.md; add one, such as: [CHANGELOG.md](../CHANGELOG.md)"


@pytest.mark.parametrize(("text", "expected"), [
    ("See [old](docs/a.md).\n", [Link(1, _A)]),
    ("Text\n\nSee [archive][old].\n\n[old]: docs/a.md\n", [Link(3, _A)]),
    ('[Old][]\n\n[old]: <docs/a b.md> "Title"\n', [Link(1, "docs/a b.md")]),
    ("[ OLD  releases ]\n\n[old releases]: docs/a.md 'title'\n", [Link(1, _A)]),
    ("[old]: docs/a.md\n", []),
    ("`[old](docs/a.md)`\n", []),
    ("``a\n[old](docs/a.md) b``\n", []),
    ("`a ``b`` c` ``[old](docs/a.md)``\n", []),
    ("```\n[old](docs/a.md)\n```\n", []),
    ("![old](docs/a.md)\n", []),
    ("\\[old](docs/a.md)\n", []),
    ("[old][none]\n\n[old]: docs/a.md\n", []),
    ('[a](docs/a.md "t") [b](<docs/b.md> (t)) [c](docs/(c).md)\n', [Link(1, _A), Link(1, "docs/b.md"), Link(1, "docs/(c).md")]),
    ("[a [b] c](docs/a.md)\n", [Link(1, _A)]),
    ("[a [b](docs/b.md) c](docs/a.md)\n", [Link(1, "docs/b.md")]),
    ("[a](docs/\\_a.md)\n", [Link(1, "docs/_a.md")]),
    ("[old]\n\n[old]: docs/a.md\n[OLD]: docs/b.md\n", [Link(1, _A)]),
    ("Intro\n[old\nreleases](docs/a.md)\n", [Link(2, _A)]),
    ("## [0.0.24](docs/a.md)\nText [b](docs/b.md)\n", [Link(1, _A), Link(2, "docs/b.md")]),
    ("a ` b [old](docs/a.md)\n", [Link(1, _A)]),
    ("[ ]: docs/a.md\n", []),
    ("[old](docs/a.md\n\n[old]: docs/b.md\n", [Link(1, "docs/b.md")]),
    ("[old][x[y]\n\n[old]: docs/a.md\n", [Link(1, _A)]),
    ("[x [old](docs/a.md) ] ] [y](docs/b.md)\n", [Link(1, _A), Link(1, "docs/b.md")]),
], ids=["inline", "full", "collapsed", "shortcut", "unused", "code", "code-over-lines", "code-after-code", "fenced", "image",
        "escaped", "undefined-label", "titles", "nested", "link-in-link", "escape", "first-definition", "over-lines",
        "heading-alone", "unclosed-backtick", "blank-label", "unclosed-inline", "unclosed-label", "bracket-after-link"])
@pytest.mark.parametrize("ending", list(LineEnding))
def test_working_links_are_the_links_a_file_renders(text: str, expected: list[Link], ending: LineEnding) -> None:
    """Each link with the line of its text and its destination, escapes and angle brackets removed."""
    assert list(working_links(_ROOT, encoded(text, ending))) == expected


@pytest.mark.parametrize(("text", "expected"), [
    ("Text\n\n    [old](docs/a.md)\n", []),
    ("\t[old](docs/a.md)\n", []),
    ("Text\n    [old](docs/a.md)\n", [Link(2, _A)]),
    ("- `one [old](docs/a.md)\n- two` three\n", [Link(1, _A)]),
    ("- a\n\n  [old](docs/a.md)\n", [Link(3, _A)]),
    ("- a\n\n    - [old](docs/a.md)\n", [Link(3, _A)]),
    ("- a\n\n      [old](docs/a.md)\n", []),
    ("-     [old](docs/a.md)\n", []),
    ("- [old]: docs/a.md\n\n[old]\n", [Link(3, _A)]),
    ("- " * 40 + "[old](docs/a.md)\n", [Link(1, _A)]),
    ("-\n  [old](docs/a.md)\n", [Link(2, _A)]),
    ("1. a\n\n    ```\n    [old](docs/a.md)\n    ```\n", []),
    ("  - a\n\n    ```\n    [b](docs/b.md)\n    ```\n    [old](docs/a.md)\n", [Link(6, _A)]),
    ("> ```\n> [b](docs/b.md)\n[old](docs/a.md)\n", [Link(3, _A)]),
    ("``` a`b\n[old](docs/a.md)\n", [Link(2, _A)]),
    ("> [old](docs/a.md)\n", [Link(1, _A)]),
    ("> a\n>\n>     [old](docs/a.md)\n", []),
    ("> a `x\nb` [old](docs/a.md)\n", [Link(2, _A)]),
    ("- a\n> [old](docs/a.md)\n", [Link(2, _A)]),
    ("See [old].\n[old]: docs/a.md\n", []),
    ("`start\n[old]: docs/a.md\nend`\n\n[old]\n", []),
    ("a `x\n---\ny` [old](docs/a.md)\n", [Link(3, _A)]),
    ("a `x\n===\ny` [old](docs/a.md)\n", [Link(3, _A)]),
    ("a `x\n***\ny` [old](docs/a.md)\n", [Link(3, _A)]),
    ("a `x\n*\n[old](docs/a.md) `y\n", []),
    ("a `x\n2. [old](docs/a.md) `y\n", []),
    ("a `x\n1. [old](docs/a.md) `y\n", [Link(2, _A)]),
    ("<!--\n[old](docs/a.md)\n-->\n[b](docs/b.md)\n", [Link(4, "docs/b.md")]),
    ("<!-- c -->\n[old](docs/a.md)\n", [Link(2, _A)]),
    ("See <!-- [old](docs/a.md) --> and [b](docs/b.md) <!-- open\n", [Link(1, "docs/b.md")]),
    ("a --> [old](docs/a.md)\n", [Link(1, _A)]),
    ("<pre>\n[old](docs/a.md)\n</pre>\n", []),
    ("<?php [old](docs/a.md) ?>\n", []),
    ("<!DOCTYPE [old](docs/a.md)>\n", []),
    ("<![CDATA[ [old](docs/a.md) ]]>\n", []),
    ("<div>[old](docs/a.md)</div>\n", []),
    ("Text\n<div>\n[old](docs/a.md)\n", []),
    ('<span class="x">\n[old](docs/a.md)\n\n[b](docs/b.md)\n', [Link(4, "docs/b.md")]),
    ("Text\n<span>\n[old](docs/a.md)\n", [Link(3, _A)]),
    ("![[old](docs/a.md)](cover.png)\n", []),
    ("[![badge](img.png)](docs/a.md)\n", [Link(1, _A)]),
    ("![ [old](docs/a.md) and more\n", [Link(1, _A)]),
    ("![ [old](docs/a.md) ] text\n", [Link(1, _A)]),
    ("![ ![ [old](docs/a.md) [b](docs/b.md)\n", [Link(1, _A), Link(1, "docs/b.md")]),
], ids=["indented-code", "tab-code", "indented-continuation", "item-ends-code-span", "item-paragraph", "nested-item",
        "item-indented-code", "item-starting-code", "item-definition", "deep-items", "empty-item", "item-fence", "item-fence-closed",
        "quoted-fence-ends", "backtick-info", "quote", "quoted-code", "lazy-line", "quote-after-item",
        "definition-continues", "definition-in-code-span", "setext-dash", "setext-equals", "thematic-break",
        "empty-item-continues", "item-two-continues", "item-one-interrupts", "html-comment-block", "html-comment-line",
        "inline-comment", "stray-comment-end", "html-pre", "html-instruction", "html-declaration", "html-cdata", "html-div",
        "html-div-interrupts", "html-tag-line", "html-tag-continues", "link-in-image", "linked-image",
        "unclosed-image", "image-without-destination", "unclosed-images"])
@pytest.mark.parametrize("ending", list(LineEnding))
def test_links_follow_the_blocks_commonmark_reads(text: str, expected: list[Link], ending: LineEnding) -> None:
    """Round 1 of code review: code, HTML and image text render no link; containers bound paragraphs and spans."""
    assert list(working_links(_ROOT, encoded(text, ending))) == expected


@pytest.mark.parametrize(("destination", "decoded"), [
    ("docs/a&#46;md", _A),
    ("docs/a&#x2E;md", _A),
    ("docs/a&period;md", _A),
    ("docs/a&nosuch;md", "docs/a&nosuch;md"),
    ("docs/a&#0;md", "docs/a\ufffdmd"),
    ("docs/a&#xD800;md", "docs/a\ufffdmd"),
    ("docs/a\\&#46;md", "docs/a&#46;md"),
])
def test_character_references_are_decoded_in_destinations(destination: str, decoded: str) -> None:
    """Decimal, hexadecimal and named references, in one pass with escapes; an unknown name stays as written."""
    assert working_links(_ROOT, f"[old]({destination})\n".encode()) == (Link(1, decoded),)


@pytest.mark.parametrize(("text", "expected"), [
    ("`[old](docs/a.md)\\`\n", []),
    ("`code\\`[old](docs/a.md)\n", [Link(1, _A)]),
    ("\\`[old](docs/a.md)`\n", [Link(1, _A)]),
    ("\\``[old](docs/a.md)`\n", []),
    ("\\\\`[old](docs/a.md)`\n", []),
    ('See <span title="[old](docs/a.md)">archive</span>\n', []),
    ('<span title="x">[old](docs/a.md)</span>\n', [Link(1, _A)]),
    ('See <a\ntitle="[old](docs/a.md)">x</a> [b](docs/b.md)\n', [Link(2, "docs/b.md")]),
    ("See <a href=[old](docs/a.md)>x</a>\n", []),
    ("See <a title='[old](docs/a.md)' />\n", []),
    ('[a <b c="](x)">](docs/a.md)\n', [Link(1, _A)]),
    ("See <?php [old](docs/a.md) ?> here\n", []),
    ("See <!DOCTYPE [old](docs/a.md)> here\n", []),
    ("See <![CDATA[ [old](docs/a.md) ]]> here\n", []),
    ("See <!--> [old](docs/a.md)\n", [Link(1, _A)]),
    ("See <? [old](docs/a.md)\n", [Link(1, _A)]),
    ("See <span [old](docs/a.md)\n", [Link(1, _A)]),
    ("a < b [old](docs/a.md)\n", [Link(1, _A)]),
    ("\\<span title='[old](docs/a.md)'>\n", [Link(1, _A)]),
    ("<https://example.com/[old](docs/a.md)> here\n", []),
    ("<foo`bar@example.com>`[old](docs/a.md)`\n", []),
    ("<me@example.com> [old](docs/a.md)\n", [Link(1, _A)]),
], ids=["span-closed-after-backslash", "link-after-span", "escaped-backtick", "escaped-run-opens", "escaped-backslash",
        "attribute", "link-inside-tags", "attribute-over-lines", "unquoted-attribute", "self-closing-tag",
        "html-in-link-text", "inline-instruction", "inline-declaration", "inline-cdata", "empty-comment",
        "unclosed-instruction", "unclosed-tag", "lone-angle", "escaped-angle", "autolink", "email-autolink-hides-code",
        "email-autolink"])
@pytest.mark.parametrize("ending", list(LineEnding))
def test_inline_content_renders_links_as_commonmark_reads_it(text: str, expected: list[Link], ending: LineEnding) -> None:
    """Round 2 of code review: code spans keep their backslashes; raw HTML and autolinks hide the links in their text."""
    assert list(working_links(_ROOT, encoded(text, ending))) == expected


@pytest.mark.parametrize(("text", "expected"), [
    ("[older][old]\n\n[old]:\n  docs/a.md\n", [Link(1, _A)]),
    ("[old]:\n  docs/a.md\n", []),
    ('[old]\n\n[old]: docs/a.md\n  "Title"\n', [Link(1, _A)]),
    ('[old]: docs/a.md\n"t" x [old]\n', [Link(2, _A)]),
    ('[old]: docs/a.md "t" x\n\n[old]\n', []),
    ("[old]: docs/a.md\nSee [old].\n", [Link(2, _A)]),
    ("[old]: docs/a.md\n    [old]\n", [Link(2, _A)]),
    ("[old\nreleases]: docs/a.md\n\n[old releases]\n", [Link(4, _A)]),
    ("[a]: docs/b.md\n[old]: docs/a.md\n\n[old] [a]\n", [Link(4, _A), Link(4, "docs/b.md")]),
    ("- ~~~\n  [old](docs/a.md)\n  ~~~\n\n[b](docs/b.md)\n", [Link(5, "docs/b.md")]),
    ("- ~~~\n  [old](docs/a.md)\n[b](docs/b.md)\n", [Link(3, "docs/b.md")]),
], ids=["definition-over-lines", "definition-over-lines-unused", "title-next-line", "title-then-text",
        "title-then-text-same-line", "definition-then-text", "definition-then-indented-text", "label-over-lines",
        "definitions-in-a-row", "item-fence-indented-close", "item-fence-ends-with-item"])
@pytest.mark.parametrize("ending", list(LineEnding))
def test_definitions_and_list_fences_follow_commonmark(text: str, expected: list[Link], ending: LineEnding) -> None:
    """Round 2 of code review: definitions read from a paragraph's start, over lines; a list item's fence and its end."""
    assert list(working_links(_ROOT, encoded(text, ending))) == expected


@pytest.mark.parametrize(("text", "expected"), [
    ("~~~\n> ~~~\n[old](docs/a.md)\n~~~\n[b](docs/b.md)\n", [Link(5, "docs/b.md")]),
    ("> ~~~\n> > ~~~\n> [old](docs/a.md)\n> ~~~\n> [b](docs/b.md)\n", [Link(5, "docs/b.md")]),
    ("- ~~~\n  > ~~~\n  [old](docs/a.md)\n  ~~~\n\n[b](docs/b.md)\n", [Link(6, "docs/b.md")]),
    ("<div>\n>\n[old](docs/a.md)\n</div>\n", []),
    ("> <div>\n> [old](docs/a.md)\n[b](docs/b.md)\n", [Link(3, "docs/b.md")]),
    ("> <!--\n>\n> [old](docs/a.md)\n> -->\n> [b](docs/b.md)\n", [Link(5, "docs/b.md")]),
    ("- <div>\n  [old](docs/a.md)\n[b](docs/b.md)\n", [Link(3, "docs/b.md")]),
], ids=["quote-in-fence", "extra-quote-in-quoted-fence", "quote-in-item-fence", "quote-marker-in-html",
        "quoted-html-ends-with-quote", "quoted-comment-over-blank", "item-html-ends-with-item"])
@pytest.mark.parametrize("ending", list(LineEnding))
def test_a_block_strips_only_its_containers_prefix(text: str, expected: list[Link], ending: LineEnding) -> None:
    """Round 3 of code review: a fenced or HTML block looks for its end after its own container's markers alone."""
    assert list(working_links(_ROOT, encoded(text, ending))) == expected


def test_unclosed_raw_html_stays_linear() -> None:
    """Thousands of tags, comments, instructions, declarations and quoted values that never close scan in linear time."""
    text = ('<a b="' * 2000 + "<a b='" * 2000 + "<!--" * 2000 + "<?" * 2000 + "<!A" * 2000 + "<![CDATA[" * 2000
            + "<ab:" * 2000 + "[old](docs/a.md)\n")
    assert working_links(_ROOT, text.encode()) == (Link(1, _A),)


def test_bytes_that_are_not_utf8_are_replaced() -> None:
    """The scan never fails on bytes; a broken one cannot resolve to an expected file."""
    assert working_links(_ROOT, b"[old](docs/\xff.md)\n") == (Link(1, "docs/\ufffd.md"),)


@pytest.mark.parametrize(("content", "line"), [
    (b"Text\n~~~\n[old](docs/a.md)\n", 2),
    (b"> ~~~\n> > ~~~\n> [old](docs/a.md)\n", 1),
], ids=["top-level", "quoted-with-extra-marker"])
def test_an_open_fence_fails_the_scan(content: bytes, line: int) -> None:
    """The scan needs to know which lines are fenced; a line with an extra quote marker does not close a quoted fence."""
    with pytest.raises(ChangelogError, match=rf"^CHANGELOG\.md:{line}: a fenced code block opens here"):
        working_links(_ROOT, content)


def test_deeply_nested_brackets_stay_linear() -> None:
    """Five thousand nested pairs around one link, then many unclosed titles, scan in linear time."""
    nested = "[" * 5000 + "[old](docs/a.md)" + "]" * 5000 + '[a](x "' * 2000 + "\n"
    assert working_links(_ROOT, nested.encode()) == (Link(1, _A),)


@pytest.mark.parametrize(("path", "destination", "expected"), [
    (_ROOT, "https://example.com/docs/a.md", None),
    (_ROOT, "mailto:someone@example.com", None),
    (_ROOT, "/docs/a.md", None),
    (_ROOT, "\\docs\\a.md", None),
    (_ROOT, "C:/docs/a.md", None),
    (_ROOT, "c:docs", None),
    (_ROOT, "docs/a.md#v0.0.20", _A),
    (_ROOT, "docs/my%20file.md", "docs/my file.md"),
    (_ROOT, "./docs/../docs/a.md", _A),
    (_ROOT, "docs%2Fa.md", _A),
    (_ROOT, "../CHANGELOG.md", "../CHANGELOG.md"),
    (_A, "../CHANGELOG.md#top", _ROOT),
    (_A, "#top", _A),
    (_A, "CHANGELOG.md", "docs/CHANGELOG.md"),
])
def test_a_destination_resolves_from_the_linking_file(path: str, destination: str, expected: str | None) -> None:
    """Absolute destinations resolve to nothing; relative ones lose their fragment, then are decoded and normalized."""
    assert resolve(path, destination) == expected


def _root(links: str) -> str:
    """Write a curated root: a title, the link text, then the sections of `0.0.24` to `0.0.22`."""
    sections = "".join(f"## 0.0.{patch}\n\n- Notes.\n\n" for patch in (24, 23, 22))
    return f"# Changelog\n\n{links}\n\n{sections}"


def _archive(title: str, back: str, *patches: int) -> str:
    """Write a curated archive: its title, the link text back, then one section per patch of `0.0.<patch>`."""
    return f"# {title}\n\n{back}\n\n" + "".join(f"## 0.0.{patch}\n\n- Notes.\n\n" for patch in patches)


@pytest.mark.parametrize(("links", "back", "problems"), [
    (f"Older releases: [v0.0.1 to v0.0.21]({_ARCHIVE})", _BACK, []),
    (f"See [archive][old].\n\n[old]: {_ARCHIVE}", _BACK, []),
    ("Older: [archive](docs/CHANGELOG%2Ev0.0.1-v0.0.21.md#v0.0.21)", "[Back](<../CHANGELOG.md#top>)", []),
    (f"[old]({_ARCHIVE}) and [stale](docs/CHANGELOG.v0.0.1-v0.0.9.md)", _BACK, []),
    ("[older](docs/CHANGELOG&#46;v0.0.1-v0.0.21.md#v0.0.21)", _BACK, []),
    ("[older][old]\n\n[old]: docs/CHANGELOG&#x2E;v0.0.1-v0.0.21.md#top", _BACK, []),
    (f"Older releases:\n\n    [old]({_ARCHIVE})", _BACK, [_NO_ROOT_LINK]),
    (f"<!--\n[old]({_ARCHIVE})\n-->", _BACK, [_NO_ROOT_LINK]),
    (f"See <!-- [old]({_ARCHIVE}) --> below.", _BACK, [_NO_ROOT_LINK]),
    (f"<div>[old]({_ARCHIVE})</div>", _BACK, [_NO_ROOT_LINK]),
    (f"See [old].\n[old]: {_ARCHIVE}", _BACK, [_NO_ROOT_LINK]),
    (f"`start\n[old]: {_ARCHIVE}\nend`\n\nSee [old].", _BACK, [_NO_ROOT_LINK]),
    (f"![[old]({_ARCHIVE})](cover.png)", _BACK, [_NO_ROOT_LINK]),
    (f"[![badge](cover.png)]({_ARCHIVE})", _BACK, []),
    (f"`[old]({_ARCHIVE})\\`", _BACK, [_NO_ROOT_LINK]),
    (f"`code\\`[old]({_ARCHIVE})", _BACK, []),
    (f'See <span title="[older]({_ARCHIVE})">archive</span>', _BACK, [_NO_ROOT_LINK]),
    (f'See <span title="older">[older]({_ARCHIVE})</span>', _BACK, []),
    (f"[old]:\n  {_ARCHIVE}", _BACK, [_NO_ROOT_LINK]),
    (f"[older][old]\n\n[old]:\n  {_ARCHIVE}", _BACK, []),
    (f"- ~~~\n  [old]({_ARCHIVE})\n  ~~~", _BACK, [_NO_ROOT_LINK]),
    (f"- ~~~\n  [old]({_ARCHIVE})\n  ~~~\n\n[older]({_ARCHIVE})", _BACK, []),
    (f"~~~markdown\n> ~~~\n[old]({_ARCHIVE})\n~~~", _BACK, [_NO_ROOT_LINK]),
    (f"~~~markdown\n> ~~~\n[old]({_ARCHIVE})\n~~~\n\n[older]({_ARCHIVE})", _BACK, []),
    (f"Older: `[x]({_ARCHIVE})`", _BACK, [_NO_ROOT_LINK]),
    (f"[old]: {_ARCHIVE}", _BACK, [_NO_ROOT_LINK]),
    (f"[x](https://example.com/{_ARCHIVE})", _BACK, [_NO_ROOT_LINK]),
    (f"[x](/{_ARCHIVE})", _BACK, [_NO_ROOT_LINK]),
    (f"[x](\\{_ARCHIVE})", _BACK, [_NO_ROOT_LINK]),
    (f"[x](C:/{_ARCHIVE})", _BACK, [_NO_ROOT_LINK]),
    (f"[x]({_ARCHIVE})", "Newer releases: CHANGELOG.md", [_NO_BACK_LINK]),
    ("No link.", "```\n[CHANGELOG.md](../CHANGELOG.md)\n```", [_NO_ROOT_LINK, _NO_BACK_LINK]),
], ids=["inline", "reference", "fragment-and-encoding", "stale-mention", "reference-inline", "reference-definition",
        "indented-code", "comment-block", "inline-comment", "html-block", "definition-continues", "definition-in-code-span",
        "link-in-image", "linked-image", "span-closed-after-backslash", "link-after-span", "attribute",
        "link-inside-tags", "definition-over-lines-unused", "definition-over-lines", "item-fence-only",
        "item-fence-then-link", "quote-in-fence-only", "quote-in-fence-then-link", "inside-code", "unused-definition", "url", "slash", "backslash", "drive",
        "no-back-link", "neither"])
def test_the_root_and_its_archive_link_each_other(git_sandbox: GitSandbox, tmp_path: Path, links: str, back: str,
                                                  problems: list[str]) -> None:
    """Only a working relative link, outside code, counts in each direction."""
    files = {_ROOT: _root(links), _ARCHIVE: _archive("Changelog v0.0.1 to v0.0.21", back, 21, 20)}
    inputs = curated_inputs(git_sandbox, tmp_path, CuratedProject(files, _ARCHIVED))
    if not problems:
        assert validate(inputs) == CuratedReport(5, (_TARGET_NOTICE,))
        return
    with pytest.raises(ChangelogError) as caught:
        validate(inputs)
    assert str(caught.value) == "\n".join([f"{_LINKS}:", *(f"- {problem}" for problem in problems)])


@pytest.mark.parametrize(("kept", "links", "problems"), [
    (None, f"[v0.0.10 to v0.0.21]({_SPLIT_ARCHIVE})", []),
    (_archive("Old notes", _BACK), f"[v0.0.10 to v0.0.21]({_SPLIT_ARCHIVE}) and [older]({_EMPTY})", []),
    (_archive("Old notes", "No way back."), f"[v0.0.10 to v0.0.21]({_SPLIT_ARCHIVE})",
     [f"CHANGELOG.md has no working link to {_EMPTY}; add one, such as: [v0.0.1 to v0.0.9]({_EMPTY})",
      f"{_EMPTY} has no working link back to CHANGELOG.md; add one, such as: [CHANGELOG.md](../CHANGELOG.md)"]),
], ids=["no-file", "kept-and-linked", "kept-unlinked"])
def test_a_file_kept_at_an_empty_range_is_checked_both_ways(git_sandbox: GitSandbox, tmp_path: Path, kept: str | None,
                                                            links: str, problems: list[str]) -> None:
    """The `0.0.1` to `0.0.9` range holds no release: no file needs no link; a kept file needs both."""
    files = {_ROOT: _root(links), _SPLIT_ARCHIVE: _archive("Changelog v0.0.10 to v0.0.21", _BACK, 21, 20)}
    if kept is not None:
        files[_EMPTY] = kept
    inputs = curated_inputs(git_sandbox, tmp_path, CuratedProject(files, _SPLIT))
    if not problems:
        assert validate(inputs) == CuratedReport(5, (_TARGET_NOTICE,))
        return
    with pytest.raises(ChangelogError) as caught:
        validate(inputs)
    assert str(caught.value) == "\n".join([f"{_LINKS}:", *(f"- {problem}" for problem in problems)])


def test_the_suggested_link_back_starts_from_the_archive_folder(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """An archive beside the root is told to link `CHANGELOG.md` itself, not a parent folder."""
    beside = "CHANGELOG.old.md"
    settings = replace(_ARCHIVED, archives=tuple(replace(archive, file=beside) for archive in _ARCHIVED.archives))
    files = {_ROOT: _root(f"[old]({beside})"), beside: _archive("Old notes", "No way back.", 21, 20)}
    with pytest.raises(ChangelogError) as caught:
        validate(curated_inputs(git_sandbox, tmp_path, CuratedProject(files, settings)))
    assert str(caught.value) == (f"{_LINKS}:\n- {beside} has no working link back to CHANGELOG.md; add one, such as: "
                                 "[CHANGELOG.md](CHANGELOG.md)")


# eof
