"""Compose a generated section from scratch: heading, notes, commit list, labels, then the built-ins and project rules.

Step 6 of v0.14.0 changelog-management (design "Composing a generated
section"; decision Q06):

- `released_heading` writes `## [vX.Y.Z] - YYYY-MM-DD - <title>` with the
  core version, always with `v`; the unreleased form is
  `Classification.heading`, in the token's spelling.
- `compose` builds the section in the set's line ending: the heading, the
  notes as written with their trailing blank lines removed, then one blank
  line and the commit list, its blank lines trimmed at both ends. A
  level-two heading or a fenced block left open in the notes or in the
  commit list fails with status 2, naming its source and line; the notes
  are numbered as lines of their file (`version.txt`, or a tag message),
  whose first line they follow.
- Labels: every line starting with `### ` outside fenced blocks, notes
  included, that holds no `(vX.Y.Z)` label gets ` (vX.Y.Z)` with the core
  version before its line ending, as dev_workflow's labeler does.
- Rules: the built-ins, then the project rules, each over the section's
  bytes. After each one, the section must still start with the same heading
  line, end every line with the set's line ending (decision Q05: a rule
  writing an LF line ending in a CRLF set, or a CRLF in an LF set, fails at
  the first differing line), hold no other level-two heading outside fenced blocks
  and close every block, or the run fails with status 2 naming the rule.
- Position: for a released section, the start of the commit list is
  followed through each rule's matches on the whole section, so a match
  that depends on the text above the list still counts. A match before the
  start moves it; a match at or after it, an insertion at the start
  included, belongs to the list; a match across it keeps it when the
  replacement keeps the text before the start, or the list's part of the
  match, unchanged at its end. The list runs from that start to the end of
  the section: its offset in lines from the heading and its line count are
  the position Step 7 records as the version's baseline. A rule whose match
  erases the start, or that leaves it inside a line, fails with status 2
  naming the rule, since no line range would hold the list a later revision
  must find. An unreleased section has no position.

The same inputs give the same bytes. Each rule costs a pass of the regular
expression engine over the section, one more over the matches before the
list for a released section, and one fence pass: O(r * n) for r rules over n
bytes.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING

from tools.release_workflow.changelog.headings import (
    SectionKind,
    is_level_two,
    parse_generated,
)
from tools.release_workflow.changelog.rules import apply, run_order
from tools.release_workflow.changelog.text import (
    ChangelogError,
    FenceTracker,
    ending_of,
    line_ending,
    located,
    shown,
    split_lines,
    strip_ending,
)

if TYPE_CHECKING:
    from collections.abc import Sequence

    from tools.release_workflow.changelog.rules import Rule
    from tools.release_workflow.changelog.text import LineEnding
    from tools.release_workflow.sources.model import VersionToken

VERSION_NOTES = "version.txt"
COMMIT_LIST = "the git-cliff commit list"
_LEVEL_THREE = b"### "
_LABEL = re.compile(rb"\(v[0-9]+\.[0-9]+\.[0-9]+\)")


@dataclass(frozen=True)
class ComposedSection:
    """A composed section: its heading, its bytes, and its commit list's line offset and count (released only)."""

    heading: str
    content: bytes
    commit_list_offset: int | None
    commit_list_lines: int


def released_heading(version: VersionToken, date: str, title: str) -> str:
    """Write the released heading with the core version, always with `v`, the date and the title when given."""
    tail = f" {title}" if title else ""
    return f"## [v{version.core}] - {date} -{tail}"


def _blank(line: bytes) -> bool:
    """Tell whether a line holds only spaces, tabs and its terminator."""
    return not line.strip(b" \t\r\n")


def _lines(text: str, end: bytes) -> list[bytes]:
    """Encode the text's lines with the set's line ending, its trailing blank lines removed."""
    lines = [strip_ending(line) + end for line in split_lines(text.encode())]
    while lines and _blank(lines[-1]):
        lines.pop()
    return lines


def _check_part(source: str, lines: list[bytes], first: int, what: str) -> None:
    """Fail on a fenced block left open or a level-two heading in the notes or the list, numbered from line `first`."""
    numbered = [b"\n"] * (first - 1) + lines
    fences = FenceTracker(source, numbered)
    for index in range(first - 1, len(numbered)):
        if not fences.inside(index) and is_level_two(numbered[index]):
            detail = (f"a level-two heading in {what} would start another section: {shown(numbered[index])!r}; "
                      "use ### or a deeper level")
            raise ChangelogError(located(source, index + 1, detail))


def _label(line: bytes, label: bytes) -> bytes:
    """Append the label to an unlabeled level-three heading line, before its line ending."""
    if not line.startswith(_LEVEL_THREE) or _LABEL.search(line) is not None:
        return line
    text = strip_ending(line)
    return text + label + line[len(text):]


def _check_rule(rule: Rule, content: bytes, heading_line: bytes, heading: str) -> None:
    """Fail naming the rule when the section no longer parses as one section with the same heading."""
    lines = split_lines(content)
    if not lines or lines[0] != heading_line:
        msg = f"{rule.name} changes the section heading {heading!r}; a fix rule may change only the lines below it"
        raise ChangelogError(msg)
    try:
        line_ending("section", lines, ending_of(heading_line))
    except ChangelogError as error:
        msg = (f"{rule.name} writes a line ending other than the set's in the section {heading!r}; {error}; "
               "make the replacement reuse the line ending its pattern matched, such as \\1 for a captured (\\r?\\n)")
        raise ChangelogError(msg) from error
    try:
        fences = FenceTracker("section", lines)
    except ChangelogError as error:
        msg = f"{rule.name} leaves a fenced code block open in the section {heading!r}; {error}"
        raise ChangelogError(msg) from error
    for index in range(1, len(lines)):
        if not fences.inside(index) and is_level_two(lines[index]):
            msg = (f"{rule.name} adds a level-two heading at line {index + 1} of the section {heading!r}: "
                   f"{shown(lines[index])!r}; a fix rule must not start another section")
            raise ChangelogError(msg)


def _moved(content: bytes, start: int, rule: Rule) -> int | None:
    """Return where the commit list starts once the rule ran over the section, or `None` when a match erases its start.

    The rule's matches are those of its substitution: a match before the start shifts it, a match at or after it
    belongs to the list, and a match across it keeps the start when the replacement keeps the text before the
    start, or the list's part of the match, unchanged at its end.
    """
    shift = 0
    for match in rule.pattern.finditer(content):
        begin, end = match.span()
        if begin >= start:
            break
        replacement = rule.replacement.expand(match)
        if end <= start:
            shift += len(replacement) - (end - begin)
            continue
        if replacement.startswith(content[begin:start]):
            return start + shift
        if replacement.endswith(content[start:end]):
            return begin + shift + len(replacement) - (end - start)
        return None
    return start + shift


def _list_start(before: bytes, after: bytes, start: int, rule: Rule, heading: str) -> int:
    """Follow the start of a released section's commit list through one rule, failing naming a rule that loses it."""
    moved = _moved(before, start, rule)
    if moved is None or (moved < len(after) and after[moved - 1 : moved] != b"\n"):
        msg = (f"{rule.name} rewrites the text across the start of the commit list in the released section {heading!r}, "
               "so no line range holds the list a later revision must find; make the rule match above the list or "
               "within it")
        raise ChangelogError(msg)
    return moved


def _run_rules(content: bytes, start: int | None, rules: Sequence[Rule], heading: str, heading_line: bytes) -> tuple[bytes, int | None]:
    """Run the built-ins, then the project rules, one at a time, checking the section and following the list's start."""
    for rule in run_order(rules):
        changed = apply(content, (rule,))
        _check_rule(rule, changed, heading_line, heading)
        if start is not None:
            start = _list_start(content, changed, start, rule, heading)
        content = changed
    return content, start


def compose(heading: str, notes: str, commit_list: str, *, version: VersionToken, rules: Sequence[Rule],  # noqa: PLR0913 - the planned signature: every input of a section
            ending: LineEnding, notes_source: str = VERSION_NOTES) -> ComposedSection:
    """Build one generated section from its heading, notes and commit list, then run the built-ins and project rules.

    Args:
        heading: A generated heading, unreleased or released, without its line ending.
        notes: The release notes: the `version.txt` body below its first line, or a tag message's.
        commit_list: The rendered commit list, LF lines.
        version: The version whose core labels the level-three headings.
        rules: The project rules, run after the built-ins.
        ending: The set's line ending.
        notes_source: The file the notes come from, named when they leave a block open or hold a level-two heading.

    Returns:
        The section's bytes, with the commit list's position when the heading is released.

    Raises:
        HeadingError: The heading is not a generated heading.
        ChangelogError: Status 2: the notes, the list or a rule leaves a fenced block open or adds a level-two
            heading, a rule changes the heading, writes a line ending other than the set's or loses the start of
            a released section's commit list, or a rule's result is not UTF-8.
    """
    released = parse_generated(heading).kind is SectionKind.RELEASED
    end = ending.terminator
    notes_lines = _lines(notes, end)
    listed = _lines(commit_list, end)
    list_lines = listed[next((index for index, line in enumerate(listed) if not _blank(line)), len(listed)):]
    _check_part(notes_source, notes_lines, 2, "the notes")
    _check_part(COMMIT_LIST, list_lines, 1, "the commit list")
    heading_line = heading.encode() + end
    lines = [heading_line, *notes_lines, *([end, *list_lines] if list_lines else [])]
    fences = FenceTracker(COMMIT_LIST, lines)
    label = f" (v{version.core})".encode()
    lines = [line if index == 0 or fences.inside(index) else _label(line, label) for index, line in enumerate(lines)]
    content = b"".join(lines)
    start = len(content) - sum(map(len, lines[len(lines) - len(list_lines):])) if released else None
    content, start = _run_rules(content, start, rules, heading, heading_line)
    if start is None:
        return ComposedSection(heading, content, None, 0)
    return ComposedSection(heading, content, len(split_lines(content[:start])), len(split_lines(content[start:])))


# eof
