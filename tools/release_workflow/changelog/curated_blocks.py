"""The blocks of a curated changelog file as CommonMark reads them: where links render, and which lines fences hold.

Step 9 of v0.14.0 changelog-management (design "Curated archive links" and
"Lines, line endings and fenced blocks"; requirement Q22 and Q23). Curated
validation reads a file's headings (`document.read_curated_file`) and its
links (`curated_links`) through this one reading, so both agree on where a
fenced block starts and ends (round 2 of code review).

- `read_blocks` follows the blocks one line at a time: block quotes and lazy
  paragraph lines, list items and the column their content starts at, ATX
  and setext headings, thematic breaks, fenced blocks inside their
  container, the seven kinds of HTML block, and indented code. List items
  nest at most 32 deep; a deeper marker reads as text.
- A fence inside a list item or a block quote ends with its container, and
  closes with a fence indented from the container's content column, so
  `- ~~~`, a line indented two spaces and a `~~~` indented two spaces make
  one block. Each line of a fenced or HTML block is stripped of exactly its
  container's prefix, its block quote markers and its list item indentation,
  before its end is looked for (round 3 of code review): `> ~~~` inside a
  top-level fence is a line of code, not its closing fence, and a line
  holding only `>` inside a top-level HTML block is not blank. A fenced
  block still open at the end of the file fails, worded as `FenceTracker`
  words it, its opening line given so the lines above it can still be read.
- Link reference definitions are read from the start of each paragraph when
  it ends, as CommonMark reads them: a label, a colon, the destination on the
  same line or the next, and an optional title; one never interrupts a
  paragraph. The first definition of a label wins, labels compared with
  whitespace collapsed and case folded, destinations without angle brackets,
  their backslash escapes and character references decoded in one pass.

Every line is classified once against a container stack of bounded depth,
and each paragraph's definitions are matched once from its start with
possessive patterns: the reading is linear in the bytes of the file.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from html.entities import html5
from typing import TYPE_CHECKING

from tools.release_workflow.changelog.text import fence_never_closes, strip_ending

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

type Paragraph = tuple[tuple[int, str], ...]
type _Block = list[tuple[int, str]]

LABEL_LIMIT = 999
ANGLED = r"<(?P<angled>(?:[^<>\n\\]|\\.)*+)>"
TITLE = r"(?:\"(?:[^\"\\]|\\.)*+\"|'(?:[^'\\]|\\.)*+'|\((?:[^()\\]|\\.)*+\))"
_NESTING_LIMIT = 32
_CODE_INDENT = 4
_LAST_CODE_POINT = 0x10FFFF
_SURROGATES = range(0xD800, 0xE000)
_DEFINITION = re.compile(rf"\[(?P<label>(?:[^\[\]\\]|\\.){{1,{LABEL_LIMIT}}}+)\]:[ \t]*+\n?[ \t]*+"
                         rf"(?:{ANGLED}|(?P<plain>(?:[^\s\\]|\\.)++))"
                         rf"(?:(?:[ \t]++|[ \t]*+\n[ \t]*+){TITLE}(?=[ \t]*+(?:\n|\Z)))?[ \t]*+(?:\n|\Z)", re.DOTALL)
_CHARACTER = re.compile(r"\\([!-/:-@\[-`{-~])|&(#[0-9]{1,7}|#[xX][0-9a-fA-F]{1,6}|[A-Za-z][A-Za-z0-9]{1,31});")
_QUOTE = re.compile(r" {0,3}>[ \t]?")
_ITEM = re.compile(r"(?:[-+*]|(?P<number>[0-9]{1,9})[.)])(?=[ \t]|$)")
_ATX = re.compile(r"#{1,6}(?:[ \t]|$)")
_BREAK = re.compile(r"(?:(?:\*[ \t]*+){3,}+|(?:-[ \t]*+){3,}+|(?:_[ \t]*+){3,}+)$")
_UNDERLINE = re.compile(r"(?:=++|-++)[ \t]*+$")
_FENCE = re.compile(r"(?P<run>`{3,}+|~{3,}+)(?P<info>.*)")
_CLOSING = re.compile(r"(?P<run>`{3,}+|~{3,}+)[ \t]*+$")
_HTML_NAMES = ("address|article|aside|base|basefont|blockquote|body|caption|center|col|colgroup|dd|details|dialog|dir|"
               "div|dl|dt|fieldset|figcaption|figure|footer|form|frame|frameset|h[1-6]|head|header|hr|html|iframe|"
               "legend|li|link|main|menu|menuitem|nav|noframes|ol|optgroup|option|p|param|search|section|summary|"
               "table|tbody|td|tfoot|th|thead|title|tr|track|ul")
_HTML_BLOCKS: tuple[tuple[re.Pattern[str], re.Pattern[str] | None], ...] = (
    (re.compile(r"<(?:pre|script|style|textarea)(?:[ \t>]|$)", re.IGNORECASE),
     re.compile(r"</(?:pre|script|style|textarea)>", re.IGNORECASE)),
    (re.compile(r"<!--"), re.compile(r"-->")),
    (re.compile(r"<\?"), re.compile(r"\?>")),
    (re.compile(r"<![A-Za-z]"), re.compile(r">")),
    (re.compile(r"<!\[CDATA\["), re.compile(r"\]\]>")),
    (re.compile(rf"</?(?:{_HTML_NAMES})(?:[ \t]|/?>|$)", re.IGNORECASE), None),
)
_ATTRIBUTE = r"[ \t]++[A-Za-z_:][A-Za-z0-9_.:-]*+(?:[ \t]*+=[ \t]*+(?:[^ \t\"'=<>`]++|'[^']*+'|\"[^\"]*+\"))?+"
_HTML_TAG = re.compile(rf"(?:<[A-Za-z][A-Za-z0-9-]*+(?:{_ATTRIBUTE})*+[ \t]*+/?>|</[A-Za-z][A-Za-z0-9-]*+[ \t]*+>)[ \t]*+$")


@dataclass(frozen=True)
class Blocks:
    """A file's blocks: the paragraphs and headings links render in, the definitions, and the lines fences hold.

    Each paragraph or heading holds its lines, each with its 1-based number and its text after the container markers
    and indentation. `fenced` tells, per line, whether a fenced block holds it, its fences included; `unclosed` gives
    the 0-based opening line of a fenced block still open at the end of the file and its failure.
    """

    paragraphs: tuple[Paragraph, ...]
    definitions: Mapping[str, str]
    fenced: tuple[bool, ...]
    unclosed: tuple[int, str] | None


def normal_label(label: str) -> str:
    """Normalize a link label as CommonMark matches it: whitespace collapsed, case folded."""
    return " ".join(label.split()).casefold()


def _character(match: re.Match[str]) -> str:
    """Decode one backslash escape or character reference; an unknown entity stays as written."""
    escaped, reference = match[1], match[2]
    if escaped is not None:
        return escaped
    if not reference.startswith("#"):
        return html5.get(f"{reference};", match[0])
    code = int(reference.lstrip("#xX"), 16) if reference[1] in "xX" else int(reference[1:])
    return chr(code) if 0 < code <= _LAST_CODE_POINT and code not in _SURROGATES else "\ufffd"


def decoded(match: re.Match[str]) -> str:
    """Return the destination a link or definition matched: no angle brackets, escapes and references decoded."""
    angled = match["angled"]
    return _CHARACTER.sub(_character, match["plain"] if angled is None else angled)


def _defined(block: _Block, definitions: dict[str, str]) -> int:
    """Read the definitions a paragraph starts with, the first of a label winning; return how many lines they take."""
    text = "\n".join(line for _number, line in block)
    offset = 0
    while (match := _DEFINITION.match(text, offset)) is not None and match["label"].strip():
        definitions.setdefault(normal_label(match["label"]), decoded(match))
        offset = match.end()
    return len(block) if offset == len(text) else text.count("\n", 0, offset)


def _unquoted(line: str) -> tuple[int, int]:
    """Return the block quote depth of a line and the position after its markers."""
    depth = position = 0
    while (match := _QUOTE.match(line, position)) is not None:
        depth, position = depth + 1, match.end()
    return depth, position


def _indent(line: str, position: int) -> tuple[int, int]:
    """Return the width of the spaces and tabs from `position`, a tab reaching the next multiple of four, and their end."""
    column = 0
    while position < len(line) and line[position] in " \t":
        column += 4 - column % 4 if line[position] == "\t" else 1
        position += 1
    return column, position


def _within(line: str, depth: int, base: int) -> tuple[int, int] | None:
    """Return the column and the position after a container's prefix in a line, or `None` when the line leaves it.

    The prefix is `depth` block quote markers, then the indentation, which must reach the list item content column
    `base` unless the line is blank.
    """
    position = 0
    for _ in range(depth):
        match = _QUOTE.match(line, position)
        if match is None:
            return None
        position = match.end()
    column, position = _indent(line, position)
    return None if position < len(line) and column < base else (column, position)


def _html_start(line: str, position: int, *, paragraph: bool) -> tuple[re.Match[str], re.Pattern[str] | None] | None:
    """Return the start of an HTML block and the pattern that ends it, `None` ending it at a blank line.

    A lone tag, the seventh kind, never interrupts a paragraph.
    """
    for start, end in _HTML_BLOCKS:
        match = start.match(line, position)
        if match is not None:
            return match, end
    tag = None if paragraph else _HTML_TAG.match(line, position)
    return None if tag is None else (tag, None)


@dataclass
class _Fence:
    """An open fenced block: its run, its container's content column and quote depth, and its 0-based opening line."""

    run: str
    base: int
    depth: int
    line: int


@dataclass
class _Html:
    """An open HTML block: the pattern ending it, `None` for a blank line, and its container's quote depth and column."""

    end: re.Pattern[str] | None
    depth: int
    base: int


@dataclass
class _Blocks:
    """Split the lines of a file into the paragraphs and headings CommonMark reads links in, with the definitions."""

    blocks: list[_Block] = field(default_factory=lambda: [[]])
    definitions: dict[str, str] = field(default_factory=dict[str, str])
    fenced: list[bool] = field(default_factory=list[bool])
    fence: _Fence | None = None
    _items: list[int] = field(default_factory=list[int])
    _depth: int = 0
    _html: _Html | None = None

    def add(self, number: int, line: str) -> None:
        """Read one line, without its terminator."""
        depth, start = _unquoted(line)
        column, position = _indent(line, start)
        blank = position == len(line)
        fenced = self._fenced(line)
        self.fenced.append(fenced)
        if fenced or self._in_html(line):
            return
        if blank:
            self.end()
            return
        if self._continues(depth, column, line, position):
            self.blocks[-1].append((number, line[position:]))
            return
        paragraph = bool(self.blocks[-1])
        if depth != self._depth:
            self._items.clear()
            self._depth = depth
        while self._items and self._items[-1] > column:
            self._items.pop()
        self.end()
        self._block(number, line, (column, position), paragraph=paragraph)

    def end(self) -> None:
        """End the open paragraph, if any, reading the definitions it starts with."""
        block = self.blocks[-1]
        del block[:_defined(block, self.definitions) if block else 0]
        if block:
            self.blocks.append([])

    def _fenced(self, line: str) -> bool:
        """Tell whether the line belongs to an open fenced block, closing it on its closing fence.

        Only the fence's container prefix is stripped before the closing fence is looked for; a line outside the
        container ends the fence and is read as any other line.
        """
        fence = self.fence
        if fence is None:
            return False
        inside = _within(line, fence.depth, fence.base)
        if inside is None:
            self.fence = None
            return False
        column, position = inside
        closing = _CLOSING.match(line, position)
        if (closing is not None and column - fence.base < _CODE_INDENT and closing["run"][0] == fence.run[0]
                and len(closing["run"]) >= len(fence.run)):
            self.fence = None
        return True

    def _in_html(self, line: str) -> bool:
        """Tell whether the line belongs to an open HTML block, which a blank line or its end pattern closes.

        Only the block's container prefix is stripped first; a line outside the container ends the block and is read
        as any other line.
        """
        html = self._html
        if html is None:
            return False
        inside = _within(line, html.depth, html.base)
        if inside is None or (html.end is None and inside[1] == len(line)):
            self._html = None
            return False
        if html.end is not None and html.end.search(line, inside[1]) is not None:
            self._html = None
        return True

    def _base(self, column: int) -> int:
        """Return the content column of the innermost open list item the column reaches, 0 outside any."""
        return next((item for item in reversed(self._items) if item <= column), 0)

    def _continues(self, depth: int, column: int, line: str, position: int) -> bool:
        """Tell whether the line continues the open paragraph, lazily or not, rather than start a block."""
        if not self.blocks[-1] or depth > self._depth:
            return False
        if column - self._base(column) >= _CODE_INDENT:
            return True
        return not (_FENCE.match(line, position) is not None or _html_start(line, position, paragraph=True) is not None
                    or _ATX.match(line, position) is not None or _UNDERLINE.match(line, position) is not None
                    or _BREAK.match(line, position) is not None
                    or self._item(line, position, column, interrupting=True) is not None)

    def _item(self, line: str, position: int, column: int, *, interrupting: bool) -> re.Match[str] | None:
        """Match a list item marker; an empty item or one numbered other than 1 never interrupts a paragraph."""
        match = _ITEM.match(line, position)
        if match is None or len(self._items) >= _NESTING_LIMIT:
            return None
        if interrupting and (not self._items or column >= self._items[-1]):
            empty = _indent(line, match.end())[1] == len(line)
            if empty or (match["number"] is not None and int(match["number"]) != 1):
                return None
        return match

    def _leaf(self, number: int, line: str, position: int, base: int) -> bool:
        """Start a fenced block, an HTML block, a heading or a thematic break; tell whether the line was one."""
        fence = _FENCE.match(line, position)
        if fence is not None and not (fence["run"][0] == "`" and "`" in fence["info"]):
            self.fence = _Fence(fence["run"], base, self._depth, number - 1)
            self.fenced[-1] = True
            return True
        html = _html_start(line, position, paragraph=False)
        if html is not None:
            start, end = html
            if end is None or end.search(line, start.end()) is None:
                self._html = _Html(end, self._depth, base)
            return True
        if _ATX.match(line, position) is not None:
            self.blocks.extend(([(number, line[position:])], []))
            return True
        return _BREAK.match(line, position) is not None

    def _content(self, number: int, line: str, column: int, position: int) -> int | None:
        """Open the list items a line starts with; return where their content starts, or `None` when none follows.

        Content indented as code, a leaf block or an empty item leaves nothing to read as a paragraph.
        """
        while True:
            base = self._items[-1] if self._items else 0
            if column - base >= _CODE_INDENT or self._leaf(number, line, position, base):
                return None
            match = self._item(line, position, column, interrupting=False)
            if match is None:
                return position
            marker = column + match.end() - position
            spaces, position = _indent(line, match.end())
            self._items.append(marker + (spaces if 1 <= spaces <= _CODE_INDENT else 1))
            column = marker + spaces
            if position == len(line):
                return None

    def _block(self, number: int, line: str, at: tuple[int, int], *, paragraph: bool) -> None:
        """Read a line that starts a block: list item markers first, then what their content starts."""
        column, position = at
        if paragraph and _UNDERLINE.match(line, position) is not None:
            return
        start = self._content(number, line, column, position)
        if start is not None:
            self.blocks[-1].append((number, line[start:]))


def read_blocks(path: str, lines: Sequence[bytes]) -> Blocks:
    """Read the blocks of a curated file's lines, terminators included; bytes that are not UTF-8 are replaced.

    Args:
        path: The project-relative file, named by the failure of a fenced block left open.
        lines: Its lines, as `split_lines` gives them.
    """
    scanner = _Blocks()
    for index, line in enumerate(lines):
        scanner.add(index + 1, strip_ending(line).decode("utf-8", errors="replace"))
    scanner.end()
    fence = scanner.fence
    unclosed = None if fence is None else (fence.line, fence_never_closes(path, fence.line, fence.run))
    paragraphs = tuple(tuple(block) for block in scanner.blocks if block)
    return Blocks(paragraphs, scanner.definitions, tuple(scanner.fenced), unclosed)


# eof
