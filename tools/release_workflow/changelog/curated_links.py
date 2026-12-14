"""The Markdown links a curated changelog file renders, and where they lead.

Step 9 of v0.14.0 changelog-management (design "Curated archive links";
requirement Q22 and Q23), split from `curated` as the plan's split guidance
asks once the link reading outgrew it. A working link is an inline link, or a
full, collapsed or shortcut reference link whose label is defined, in a
paragraph or a heading as `curated_blocks` reads them: never in a fenced or
indented code block, an HTML block, an inline code span, raw HTML, an
autolink or the description of an image.

- `block_links` reads each paragraph or heading of a file's blocks once,
  left to right: backslash escapes; code spans, paired by backtick run
  length, a backslash staying literal inside one, so a run after it can
  close it while an escaped run cannot open one; raw HTML (comments,
  processing instructions, declarations, CDATA, open tags with their
  attributes and closing tags) and autolinks, whose text renders no link;
  then the brackets. A link closed inside an image description is
  alternative text, kept only when the image never closes; a link found
  makes the link brackets still open plain text, as links never nest. A
  destination loses its angle brackets, and its backslash escapes and
  character references are decoded in one pass.
- `working_links` reads a file's blocks from its bytes, failing on a fenced
  block left open, then lists their links.
- `resolve` refuses an absolute URL, a destination starting with `/` or a
  backslash, and a drive such as `C:`; it removes the `#` fragment,
  percent-decodes the rest and resolves it from the linking file's folder.

Every token is visited once, its pairs found through pointers or searches
that only move forward; patterns use possessive quantifiers and labels are
bounded by the 999 characters CommonMark allows, so the scan is linear in the
bytes of the file.
"""

from __future__ import annotations

import posixpath
import re
from dataclasses import dataclass, field
from typing import TYPE_CHECKING
from urllib.parse import unquote

from tools.release_workflow.changelog.curated_blocks import (
    ANGLED,
    LABEL_LIMIT,
    TITLE,
    decoded,
    normal_label,
    read_blocks,
)
from tools.release_workflow.changelog.text import ChangelogError, split_lines

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

    from tools.release_workflow.changelog.curated_blocks import Blocks, Paragraph

type _Pending = list[tuple[int, str] | _Pending]

_TOKEN = re.compile(r"\\`++|\\[!-/:-@\[-`{-~]|`++|<|!?\[|\]")
_INLINE = re.compile(rf"\([ \t\n]*+(?:{ANGLED}|(?P<plain>(?:[^\s()\\]|\\.|\((?:[^\s()\\]|\\.)*+\))*+))"
                     rf"(?:[ \t\n]++{TITLE})?[ \t\n]*+\)", re.DOTALL)
_LABEL = re.compile(r"\[((?:[^\[\]\\]|\\.){0,999}+)\]", re.DOTALL)
_SCHEME = re.compile(r"[A-Za-z][A-Za-z0-9+.\-]*:")
_MARKED = ((re.compile(r"<!--"), 2, "-->"), (re.compile(r"<\?"), 2, "?>"), (re.compile(r"<!\[CDATA\["), 9, "]]>"),
           (re.compile(r"<![A-Za-z]"), 2, ">"))
_LABEL_PART = r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
_TAG = re.compile(r"<(?:[A-Za-z][A-Za-z0-9-]*+(?:[ \t\n]++[A-Za-z_:][A-Za-z0-9_.:-]*+(?:[ \t\n]*+=[ \t\n]*+"
                  r"(?:[^ \t\n\"'=<>`]++|'[^']*+'|\"[^\"]*+\"))?+)*+[ \t\n]*+/?>"
                  r"|/[A-Za-z][A-Za-z0-9-]*+[ \t\n]*+>"
                  r"|[A-Za-z][A-Za-z0-9+.-]{1,31}+:[^\x00-\x20<>]*+>"
                  rf"|[A-Za-z0-9.!#$%&'*+/=?^_`{{|}}~-]++@{_LABEL_PART}(?:\.{_LABEL_PART})*+>)")


@dataclass(frozen=True)
class Link:
    """A link a file renders: the 1-based line of its text and its destination, decoded."""

    line: int
    destination: str


class _Lines:
    """Turn offsets of a paragraph's text into file line numbers, for offsets that only grow."""

    def __init__(self, paragraph: Paragraph) -> None:
        """Record where each line of the paragraph starts in its text, joined with line feeds."""
        self._numbers = [number for number, _text in paragraph]
        self._starts: list[int] = []
        offset = 0
        for _number, text in paragraph:
            self._starts.append(offset)
            offset += len(text) + 1
        self._at = 0

    def number(self, offset: int) -> int:
        """Return the file line holding the offset, moving forward from the previous answer."""
        while self._at + 1 < len(self._starts) and self._starts[self._at + 1] <= offset:
            self._at += 1
        return self._numbers[self._at]


def _referenced(text: str, start: int, end: int, definitions: Mapping[str, str]) -> str | None:
    """Return the destination the label from `start` to `end` refers to, or `None`.

    A label longer than CommonMark allows refers to none and is never copied, so nested brackets stay linear.
    """
    return definitions.get(normal_label(text[start:end])) if end - start <= LABEL_LIMIT else None


def _closed(text: str, start: int, end: int, definitions: Mapping[str, str]) -> tuple[str, int] | None:
    """Return the destination and end of the link whose text runs from `start` to the bracket at `end`, or `None`.

    An inline link comes first; a full or collapsed reference needs its label defined; a shortcut needs the text
    defined and is tried when no inline link closes and no label follows.
    """
    after = end + 1
    if text.startswith("(", after):
        inline = _INLINE.match(text, after)
        if inline is not None:
            return decoded(inline), inline.end()
    if text.startswith("[", after):
        label = _LABEL.match(text, after)
        if label is not None:
            bounds = label.span(1) if label[1] else (start, end)
            found = _referenced(text, *bounds, definitions)
            return None if found is None else (found, label.end())
    found = _referenced(text, start, end, definitions)
    return None if found is None else (found, after)


def _pending() -> _Pending:
    """Return an empty list of links found in an image's text."""
    return []


@dataclass
class _Opener:
    """An open bracket: where its text starts, whether it opens an image, and the links found in an image's text."""

    start: int
    image: bool
    pending: _Pending = field(default_factory=_pending)


def _closing_length(kind: str) -> int:
    """Return the length of a backtick run as it closes a code span: a backslash before it is literal there."""
    return len(kind) - 1 if kind.startswith("\\") else len(kind)


class _Inline:
    """Read the links of one paragraph or heading, visiting each token once."""

    def __init__(self, text: str, tokens: Sequence[re.Match[str]], definitions: Mapping[str, str]) -> None:
        """Index the backtick runs by the length they close a code span with, for pairing them forward."""
        self._text, self._tokens, self._definitions = text, tokens, definitions
        self._runs: dict[int, list[int]] = {}
        for index, token in enumerate(tokens):
            if token[0].endswith("`"):
                self._runs.setdefault(_closing_length(token[0]), []).append(index)
        self._pointers = dict.fromkeys(self._runs, 0)
        self._searched: dict[str, int] = {}
        self._openers: list[_Opener] = []
        self._images: list[_Opener] = []
        self._floor = 0
        self._found: _Pending = []

    def links(self) -> list[tuple[int, str]]:
        """Return the offset of each link's text and its destination, in text order."""
        index = 0
        while index < len(self._tokens):
            kind = self._tokens[index][0]
            if kind.endswith("`"):
                index = self._paired(index)
            elif kind == "<":
                index = self._after_html(index)
            elif kind == "]":
                index = self._close(index)
            else:
                self._open(index)
                index += 1
        for inner, outer in zip(reversed(self._images[1:]), reversed(self._images[:-1]), strict=True):
            outer.pending.append(inner.pending)
        if self._images:
            self._found.append(self._images[0].pending)
        return _flat(self._found)

    def _paired(self, index: int) -> int:
        """Skip a code span to after its closing run of the same length; an unmatched run is plain text.

        A run after a backslash opens with its other backticks, the first one escaped.
        """
        kind = self._tokens[index][0]
        length = len(kind) - 2 if kind.startswith("\\") else len(kind)
        runs = self._runs.get(length)
        if runs is None:
            return index + 1
        pointer = self._pointers[length]
        while pointer < len(runs) and runs[pointer] <= index:
            pointer += 1
        self._pointers[length] = pointer
        return runs[pointer] + 1 if pointer < len(runs) else index + 1

    def _next(self, marker: str, start: int) -> int:
        """Return where the marker next occurs from `start`, or -1.

        The starts of one marker only grow, so a search resumes where the previous one ended, and none follows -1.
        """
        found = self._searched.get(marker)
        if found is None or 0 <= found < start:
            found = self._text.find(marker, start)
            self._searched[marker] = found
        return found

    def _html_end(self, start: int) -> int | None:
        """Return the end of the raw HTML or autolink starting at `start`, or `None` when none starts there."""
        for opening, skip, marker in _MARKED:
            if opening.match(self._text, start) is not None:
                found = self._next(marker, start + skip)
                return None if found < 0 else found + len(marker)
        tag = _TAG.match(self._text, start)
        return None if tag is None else tag.end()

    def _after_html(self, index: int) -> int:
        """Skip raw HTML or an autolink to the first token after it; a `<` starting neither is plain text."""
        end = self._html_end(self._tokens[index].start())
        index += 1
        while end is not None and index < len(self._tokens) and self._tokens[index].start() < end:
            index += 1
        return index

    def _open(self, index: int) -> None:
        """Open a link or an image."""
        opener = _Opener(self._tokens[index].end(), self._tokens[index][0] == "![")
        self._openers.append(opener)
        if opener.image:
            self._images.append(opener)

    def _target(self) -> _Pending:
        """Return where a link found now goes: the text of the innermost open image, or the result."""
        return self._images[-1].pending if self._images else self._found

    def _close(self, index: int) -> int:
        """Close the latest bracket: a link, an image, or plain text; return the next token to read."""
        if not self._openers:
            return index + 1
        opener = self._openers.pop()
        position = len(self._openers)
        inactive = not opener.image and position < self._floor
        self._floor = min(self._floor, position)
        if opener.image:
            self._images.pop()
        closed = None if inactive else _closed(self._text, opener.start, self._tokens[index].start(), self._definitions)
        if closed is None:
            if opener.image:
                self._target().append(opener.pending)
            return index + 1
        if not opener.image:
            self._floor = position
            self._target().append((opener.start, closed[0]))
        while index + 1 < len(self._tokens) and self._tokens[index + 1].start() < closed[1]:
            index += 1
        return index + 1


def _flat(pending: _Pending) -> list[tuple[int, str]]:
    """Flatten the links found and the image texts handed down, in order, without recursion."""
    found: list[tuple[int, str]] = []
    stack = [iter(pending)]
    while stack:
        item = next(stack[-1], None)
        if item is None:
            stack.pop()
        elif isinstance(item, list):
            stack.append(iter(item))
        else:
            found.append(item)
    return found


def _paragraph_links(paragraph: Paragraph, definitions: Mapping[str, str]) -> list[Link]:
    """List the links of one paragraph or heading; an escape other than of a backtick only hides its character."""
    text = "\n".join(line for _number, line in paragraph)
    tokens = [token for token in _TOKEN.finditer(text) if not token[0].startswith("\\") or token[0].endswith("`")]
    lines = _Lines(paragraph)
    return [Link(lines.number(offset), destination) for offset, destination in _Inline(text, tokens, definitions).links()]


def block_links(blocks: Blocks) -> tuple[Link, ...]:
    """List the links the paragraphs and headings of a file's blocks render, in file order."""
    return tuple(link for paragraph in blocks.paragraphs for link in _paragraph_links(paragraph, blocks.definitions))


def working_links(path: str, content: bytes) -> tuple[Link, ...]:
    """List the links a curated file renders, in file order.

    Args:
        path: The project-relative file, named by a failure.
        content: Its bytes; bytes that are not UTF-8 are replaced and cannot resolve to an expected file.

    Raises:
        ChangelogError: A fenced block left open, naming its opening line, as when the file's headings are read.
    """
    blocks = read_blocks(path, split_lines(content))
    if blocks.unclosed is not None:
        raise ChangelogError(blocks.unclosed[1])
    return block_links(blocks)


def resolve(path: str, destination: str) -> str | None:
    """Return the project-relative path a destination reaches from the linking file, or `None` when it is not relative.

    An absolute URL, a destination starting with `/` or a backslash, and a drive such as `C:` are not relative. The
    `#` fragment is removed, then the rest percent-decoded and resolved from the linking file's directory.
    """
    if destination.startswith(("/", "\\")) or _SCHEME.match(destination) is not None:
        return None
    target = unquote(destination.partition("#")[0])
    return posixpath.normpath(posixpath.join(posixpath.dirname(path), target)) if target else path


# eof
