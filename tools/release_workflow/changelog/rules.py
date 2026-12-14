r"""Fix rules applied on bytes to the changelog text the engine generates, without Perl.

Step 5 of v0.14.0 changelog-management (design "Fix rules without Perl", "The
.changelog-fixes.toml format and matching on bytes", "The built-in cleanups"
and "fixes init, convert and dry-run"; design decision Q19; requirement Q16
and Q17):

- A rule is a pattern and a replacement. `read_rules` reads
  `.changelog-fixes.toml`, which holds only `[[rule]]` tables with exactly the
  keys `pattern` and `replace`, and fails naming anything else.
- `compile_pattern` compiles a Python `re` pattern as a bytes pattern on its
  UTF-8 text, as Perl matched the legacy rules on the changelog's bytes: `.`
  is one byte, and `\s`, `\w`, `\d`, `\b` and case folding are ASCII. Two
  constructs mean something other than they show on bytes, so every rule
  refuses them, naming the rule and the construct: a quantifier directly
  after a non-ASCII character (`é+` repeats the last byte of `é`) and a
  non-ASCII character in a class (`[é]` holds its two bytes); `(?:é)+` or
  `(?:é|è)` states the intent. An empty pattern, which would match between
  every two bytes, and a pattern Python rejects or warns about fail too, a
  repeat count past Python's limit and a nesting too deep to compile among
  them. The check reads the same UTF-8 bytes, a non-ASCII character as one
  token, so its digits and spaces are the ASCII ones Python's bytes patterns
  read, and it reads them as Python does: `(?#...)` comments count as
  nothing, and so do whitespace and `#` comments wherever the verbose flag
  holds, for the whole pattern or inside a scoped group such as `(?x:...)`
  or `(?-x:...)`; `{,n}` is a quantifier.
- A replacement is literal text with `\1` to `\99` and `\g<N>` for groups and
  the escapes `\n`, `\t` and `\\`, its digits ASCII. `parse_replacement`
  reads its UTF-8 bytes with that grammar and checks every group against the compiled pattern when the file
  is read, so an invalid rule fails with its number before any file is
  written, even when it would match nothing. A group that took no part in a
  match gives nothing, as Perl gave an empty string.
- `BUILT_IN_RULES` are the three cleanups of the Perl template, run first as
  rules of the same format: bare URLs wrapped in angle brackets, one trailing
  space or tab after a non-space character dropped, and a leading `* ` list
  marker turned into `- `. `run_order` puts them before the project rules.
- `apply` runs the rules in order, each over the whole content, and fails
  naming the rule whose result is not UTF-8. `dry_run` runs them in memory on
  whole files, preambles included, and reports per rule and per file the
  match count and each changed line, before and after, with its number (a
  match that removes a line's newline shows the line it joins on both
  sides); `DryRunReport.lines` renders it with the reminder that released sections
  change only through an explicit revision and that a zero count does not
  prove a rule unused.

Each rule is one pass of the regular expression engine over the content, and
the dry run adds one forward pass to number the changed lines: O(n) per rule
in the bytes of the content. Nothing here reads a file or starts a process.
"""

from __future__ import annotations

import re
import tomllib
import warnings
from dataclasses import dataclass
from typing import TYPE_CHECKING, cast

from tools.release_workflow.changelog.text import ChangelogError, shown, split_lines

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

RULES_FILE = ".changelog-fixes.toml"
BUILT_IN = "built-in"
_KEYS = ("pattern", "replace")
_ESCAPES = {"n": b"\n", "t": b"\t", "\\": b"\\"}
_GRAMMAR = r"use \1 to \99 or \g<N> for a group, \n, \t or \\ for a backslash"
_REPLACEMENT = re.compile(rb"([^\\]+)|\\(?:(\d{1,2})|g<(\d+)>|((?:[\xc0-\xff][\x80-\xbf]*|.)?))", re.DOTALL)
_TOKEN = re.compile(rb"""
    (?P<escape>\\(?:[\xc0-\xff][\x80-\xbf]*|.)?)
  | (?P<klass>\[\^?\]?(?:\\.|[^\]\\])*\]?)
  | (?P<comment>\(\?\#(?:\\.|[^\\)])*\)?)
  | (?P<flags>\(\?[a-zA-Z]*(?:-[a-zA-Z]*)?[:)])
  | (?P<open>\((?:\?(?:P<[^>]*>|P=[^)]*|<[=!]|[=!>]|\([^)]*\)))?)
  | (?P<close>\))
  | (?P<quantifier>[*+?]|\{(?:\d+(?:,\d*)?|,\d*)\})
  | (?P<space>\s+)
  | (?P<hash>\#)
  | (?P<char>[\xc0-\xff][\x80-\xbf]*|.)
""", re.VERBOSE | re.DOTALL)
_VERBOSE_COMMENT = re.compile(rb"(?:\\.?|[^\\\n])*\n?", re.DOTALL)
_INVALID =(re.error, Warning, OverflowError, RecursionError)
_DESCRIPTIONS = ("wrap bare URLs in angle brackets", "drop one trailing space or tab after a non-space character",
                 "turn a leading * list marker into -")
_REMINDER = ("Released sections change only through an explicit revision, and a zero count does not prove a rule "
             "unused: it only says the rule matches nothing in these files today.")


@dataclass(frozen=True)
class Replacement:
    """A replacement: literal bytes, and the numbers of the groups placed between them."""

    parts: tuple[bytes | int, ...]

    def expand(self, match: re.Match[bytes]) -> bytes:
        """Build the bytes that replace one match; a group that took no part in it gives nothing, as in Perl."""
        return b"".join(part if isinstance(part, bytes) else (match.group(part) or b"") for part in self.parts)


@dataclass(frozen=True)
class Rule:
    """One fix rule: its number in its origin, that origin (a file, or `built-in`), its bytes pattern and replacement."""

    number: int
    origin: str
    pattern: re.Pattern[bytes]
    replacement: Replacement

    @property
    def name(self) -> str:
        """Name the rule in a message: `built-in rule 2`, or `rule 3 of .changelog-fixes.toml`."""
        return f"{BUILT_IN} rule {self.number}" if self.origin == BUILT_IN else f"rule {self.number} of {self.origin}"


@dataclass(frozen=True)
class LineChange:
    """Lines one rule changes in one file: the first one's number, then the lines before and after, unterminated."""

    line: int
    before: tuple[str, ...]
    after: tuple[str, ...]


@dataclass(frozen=True)
class FileCount:
    """What one rule does to one file: how many times it matches, and the lines it changes."""

    path: str
    matches: int
    changes: tuple[LineChange, ...]


@dataclass(frozen=True)
class RuleCount:
    """What one rule does to each file of a dry run, in the order the files were given."""

    rule: Rule
    files: tuple[FileCount, ...]


@dataclass(frozen=True)
class DryRunReport:
    """The dry run of a rule set: one entry per rule, in run order."""

    rules: tuple[RuleCount, ...]

    def lines(self) -> tuple[str, ...]:
        """Render the report: each rule and its pattern, then per file its match count and each changed line."""
        rendered: list[str] = []
        for count in self.rules:
            rendered.append(_title(count.rule))
            for file in count.files:
                rendered.append(f"  {file.path}: {_matches(file.matches)}")
                rendered.extend(_change_lines(file.changes))
        rendered.append(_REMINDER)
        return tuple(rendered)


def _title(rule: Rule) -> str:
    """Name a rule and show its pattern as written, with what a built-in does."""
    pattern = rule.pattern.pattern.decode()
    if rule.origin == BUILT_IN:
        return f"{rule.name}, {_DESCRIPTIONS[rule.number - 1]}: {pattern}"
    return f"{rule.name}: {pattern}"


def _matches(count: int) -> str:
    """Say a match count in words."""
    return "1 match" if count == 1 else f"{count} matches"


def _change_lines(changes: Sequence[LineChange]) -> list[str]:
    """Render each change as its line number, the lines before with `-` and the lines after with `+`."""
    rendered: list[str] = []
    for change in changes:
        rendered.append(f"    line {change.line}:")
        rendered.extend(f"      - {line}" for line in change.before)
        rendered.extend(f"      + {line}" for line in change.after)
    return rendered


def compile_pattern(text: str, *, rule: str) -> re.Pattern[bytes]:
    """Compile a rule's pattern as a bytes pattern on its UTF-8 text, refusing what would mislead on bytes.

    Raises:
        ChangelogError: An empty pattern, one Python rejects or warns about (a repeat count past its limit
            and a nesting too deep to compile included), or one of the two byte-level constructs, naming
            `rule`.
    """
    if not text:
        message = f"{rule}: the pattern is empty, so it would match between every two bytes"
        raise ChangelogError(message)
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        try:
            compiled = re.compile(text.encode())
        except _INVALID as exc:
            reason = "it nests too deeply to compile" if isinstance(exc, RecursionError) else str(exc)
            message = f"{rule}: the pattern '{text}' is not a valid Python pattern: {reason}"
            raise ChangelogError(message) from exc
    construct = _byte_construct(text, verbose=bool(compiled.flags & re.VERBOSE))
    if construct is not None:
        message = f"{rule}: {construct}"
        raise ChangelogError(message)
    return compiled


def _byte_construct(text: str, *, verbose: bool) -> str | None:
    """Explain the first construct that means something else on bytes than it shows, or return `None`.

    The pattern is read as Python reads it: a `(?#...)` comment counts as nothing, and so do whitespace and a
    `#` comment to the end of the line where the verbose flag holds, which `verbose` gives for the whole
    pattern and each scoped group sets or clears up to its closing parenthesis.
    """
    previous: str | None = None
    for kind, value in _tokens(text.encode(), verbose=verbose):
        construct = _token_construct(kind, value, previous)
        if construct is not None:
            return construct
        previous = value[-1] if kind in ("escape", "char") and not value[-1:].isascii() else None
    return None


def _tokens(data: bytes, *, verbose: bool) -> Iterator[tuple[str | None, str]]:
    r"""Yield the kind and text of each token of a compiled pattern's bytes that Python does not ignore.

    Python reads a backslash and the byte after it as one unit inside comments too, so `(?#x\))` ends at its
    second `)` and a verbose `#` comment runs past an escaped newline to the next one.
    """
    scopes: list[bool] = []
    position = 0
    while position < len(data):
        token = cast("re.Match[bytes]", _TOKEN.match(data, position))
        kind, value = token.lastgroup, token.group().decode()
        position = token.end()
        if kind == "hash" and verbose:
            position = cast("re.Match[bytes]", _VERBOSE_COMMENT.match(data, position)).end()
        elif kind != "comment" and not (kind == "space" and verbose):
            yield kind, value
            verbose = _scope(kind, value, scopes, verbose=verbose)


def _scope(kind: str | None, value: str, scopes: list[bool], *, verbose: bool) -> bool:
    """Return whether the verbose flag holds after a token, keeping the enclosing groups' flag in `scopes`.

    The pattern compiled, so its parentheses balance and a global flag group stands at its start, where
    `compile_pattern` already read it from the compiled flags.
    """
    if kind == "close":
        return scopes.pop()
    if kind == "open":
        scopes.append(verbose)
    elif kind == "flags" and value.endswith(":"):
        scopes.append(verbose)
        added, _, removed = value[2:-1].partition("-")
        return (verbose or "x" in added) and "x" not in removed
    return verbose


def _token_construct(kind: str | None, value: str, previous: str | None) -> str | None:
    """Explain one token that means something else on bytes, `previous` being the non-ASCII character before it."""
    if kind == "klass":
        outside = next((char for char in value if not char.isascii()), None)
        if outside is not None:
            return (f"'{outside}' inside the character class '{value}' stands for its separate bytes, not "
                    f"the character; write an alternation such as (?:{outside}|...) instead")
    if kind == "quantifier" and previous is not None:
        return (f"'{previous}{value}' repeats only the last byte of '{previous}'; write (?:{previous}){value} "
                "to repeat the whole character")
    return None


def parse_replacement(text: str, groups: int, *, rule: str) -> Replacement:
    r"""Read a replacement with the format's grammar, checking each group against the pattern's `groups`.

    Raises:
        ChangelogError: An escape outside `\1` to `\99`, `\g<N>`, `\n`, `\t` and `\\`, or a group the
            pattern does not define, naming `rule`.
    """
    parts: list[bytes | int] = []
    literal = bytearray()
    for token in _REPLACEMENT.finditer(text.encode()):
        run, number, named, escape = cast("tuple[bytes | None, bytes | None, bytes | None, bytes | None]", token.groups())
        if run is not None:
            literal += run
        elif escape is not None:
            literal += _escape(escape.decode(), rule)
        else:
            parts.extend(_flush(literal))
            parts.append(_group(int(cast("bytes", number or named)), groups, rule))
    parts.extend(_flush(literal))
    return Replacement(tuple(parts))


def _escape(escape: str, rule: str) -> bytes:
    """Return the byte of one escape, or fail naming it."""
    if escape in _ESCAPES:
        return _ESCAPES[escape]
    found = f"the escape \\{escape}" if escape else "a lone backslash at its end"
    message = f"{rule}: the replacement holds {found}, which the format does not have; {_GRAMMAR}"
    raise ChangelogError(message)


def _group(number: int, groups: int, rule: str) -> int:
    """Return a group number the pattern defines, or fail naming it."""
    if number == 0:
        message = f"{rule}: the replacement names group 0, but groups count from 1"
        raise ChangelogError(message)
    if number > groups:
        defined = f"defines only {groups}" if groups else "defines none"
        message = f"{rule}: the replacement names group {number}, but the pattern {defined}"
        raise ChangelogError(message)
    return number


def _flush(literal: bytearray) -> list[bytes]:
    """Hand over the literal bytes gathered so far as one part, and empty the buffer."""
    if not literal:
        return []
    run = bytes(literal)
    literal.clear()
    return [run]


def _built_in(number: int, pattern: bytes, parts: tuple[bytes | int, ...]) -> Rule:
    """Build one built-in rule from the Perl template's pattern, its `m` flag written inline."""
    return Rule(number, BUILT_IN, re.compile(pattern), Replacement(parts))


BUILT_IN_RULES: tuple[Rule, ...] = (
    _built_in(1, rb"(?m)(?<!<)(https?:\S+)(?<!>)\b", (b"<", 1, b">")),
    _built_in(2, rb"(?m)(\S)(?: |\t)(?=\r|\n)", (1,)),
    _built_in(3, rb"(?m)^\* ", (b"- ",)),
)


def run_order(project: Sequence[Rule]) -> tuple[Rule, ...]:
    """Return the rules a generated run applies: the built-ins, then the project rules in file order."""
    return (*BUILT_IN_RULES, *project)


def read_rules(content: bytes, *, path: str) -> tuple[Rule, ...]:
    """Read the project rules of a rules file, in file order; the built-ins are not among them.

    Raises:
        ChangelogError: Bytes that are not UTF-8 or not TOML, a key other than the `[[rule]]` tables, a rule
            without exactly `pattern` and `replace`, or an invalid rule, naming the file or the rule.
    """
    document = _document(content, path)
    unknown = [key for key in document if key != "rule"]
    if unknown:
        message = f"{path}: '{unknown[0]}' is not a rule; the file holds only [[rule]] tables with pattern and replace"
        raise ChangelogError(message)
    tables = document.get("rule", [])
    if not isinstance(tables, list):
        message = f"{path}: write each rule as a [[rule]] table"
        raise ChangelogError(message)
    return tuple(_rule(number, table, path) for number, table in enumerate(cast("list[object]", tables), start=1))


def _document(content: bytes, path: str) -> dict[str, object]:
    """Decode and parse a rules file."""
    try:
        return tomllib.loads(content.decode())
    except UnicodeDecodeError as exc:
        message = f"{path}: not UTF-8 at byte {exc.start + 1}; a rules file is UTF-8"
        raise ChangelogError(message) from exc
    except tomllib.TOMLDecodeError as exc:
        message = f"{path}: not valid TOML: {exc}"
        raise ChangelogError(message) from exc


def _rule(number: int, table: object, path: str) -> Rule:
    """Read one `[[rule]]` table: exactly a string `pattern` and a string `replace`."""
    name = f"rule {number} of {path}"
    if not isinstance(table, dict):
        message = f"{name}: write it as a [[rule]] table"
        raise ChangelogError(message)
    entries = cast("dict[str, object]", table)
    if tuple(sorted(entries)) != _KEYS:
        found = ", ".join(sorted(entries)) or "no key"
        message = f"{name}: a rule holds exactly the keys pattern and replace, found {found}"
        raise ChangelogError(message)
    pattern, replace = entries["pattern"], entries["replace"]
    if not isinstance(pattern, str) or not isinstance(replace, str):
        message = f"{name}: pattern and replace are strings"
        raise ChangelogError(message)
    compiled = compile_pattern(pattern, rule=name)
    return Rule(number, path, compiled, parse_replacement(replace, compiled.groups, rule=name))


def apply(content: bytes, rules: Sequence[Rule]) -> bytes:
    """Run the rules in order, each over the whole content, as the legacy runner ran its rules.

    Raises:
        ChangelogError: A rule's result is not UTF-8, naming the rule.
    """
    for rule in rules:
        content, count = rule.pattern.subn(rule.replacement.expand, content)
        if count:
            _require_utf8(content, rule)
    return content


def _require_utf8(content: bytes, rule: Rule) -> None:
    """Fail naming the rule when its result is not UTF-8."""
    try:
        content.decode()
    except UnicodeDecodeError as exc:
        message = (f"{rule.name}: its result is not UTF-8 at byte {exc.start + 1}, since it splits a character; "
                   "match whole characters")
        raise ChangelogError(message) from exc


@dataclass
class _Region:
    """Lines changed by adjacent matches: the first one's number, their span before, and how much they moved."""

    line: int
    start: int
    stop: int
    shift: int
    growth: int = 0


class _Lines:
    """Numbers and spans the lines holding increasing offsets of one content, in one forward pass."""

    def __init__(self, content: bytes) -> None:
        """Start at the first line."""
        self.content = content
        self.cursor = 0
        self.number = 1
        self.start = 0

    def locate(self, offset: int) -> tuple[int, int]:
        """Return the number and the start offset of the line holding `offset`, never before the last asked."""
        newline = self.content.rfind(b"\n", self.cursor, offset)
        if newline >= 0:
            self.number += self.content.count(b"\n", self.cursor, offset)
            self.start = newline + 1
        self.cursor = offset
        return self.number, self.start

    def stop(self, offset: int) -> int:
        """Return the offset after the line holding `offset`, its terminator included."""
        newline = self.content.find(b"\n", offset)
        return len(self.content) if newline < 0 else newline + 1

    def reaches(self, stop: int, offset: int) -> bool:
        """Tell whether `offset` falls on the lines ending at `stop`, the end of an unterminated last line included."""
        return offset < stop or (offset == stop == len(self.content) and not self.content.endswith(b"\n"))


def dry_run(files: Sequence[tuple[str, bytes]], rules: Sequence[Rule]) -> DryRunReport:
    """Run the rules in memory on each whole file and report what each rule does to each file.

    Line numbers count in the file as it stands when the rule runs, after the earlier rules. Nothing is written.

    Raises:
        ChangelogError: A rule's result is not UTF-8, naming the rule.
    """
    counts: list[list[FileCount]] = [[] for _rule in rules]
    for path, content in files:
        current = content
        for index, rule in enumerate(rules):
            current, count = _trace(rule, path, current)
            counts[index].append(count)
    return DryRunReport(tuple(RuleCount(rule, tuple(per_file)) for rule, per_file in zip(rules, counts, strict=True)))


def _trace(rule: Rule, path: str, content: bytes) -> tuple[bytes, FileCount]:
    """Apply one rule to one file as `apply` does, gathering the lines its matches change."""
    lines = _Lines(content)
    built = bytearray()
    regions: list[_Region] = []
    shift = previous = matches = 0
    for match in rule.pattern.finditer(content):
        start, end = match.span()
        replacement = rule.replacement.expand(match)
        built += content[previous:start]
        built += replacement
        previous, matches = end, matches + 1
        if replacement != content[start:end]:
            region = _region(regions, lines, (start, end), shift)
            growth = len(replacement) - (end - start)
            region.growth += growth
            shift += growth
            _join(region, lines, end, built)
    built += content[previous:]
    result = bytes(built)
    if matches:
        _require_utf8(result, rule)
    changes = (_change(region, content, result) for region in regions)
    return result, FileCount(path, matches, tuple(change for change in changes if change is not None))


def _region(regions: list[_Region], lines: _Lines, span: tuple[int, int], shift: int) -> _Region:
    """Return the region a changing match belongs to, opening one when it starts on a line after the last region.

    An empty match at the end of a last line without a newline, as `$` gives after `a` in `a`, stays on that line.
    """
    start, end = span
    if regions and lines.reaches(regions[-1].stop, start):
        region = regions[-1]
    else:
        number, line_start = lines.locate(start)
        region = _Region(number, line_start, lines.stop(start), shift)
        regions.append(region)
    last = max(start, end - 1)
    if last >= region.stop:
        region.stop = lines.stop(last)
    return region


def _join(region: _Region, lines: _Lines, end: int, built: bytearray) -> None:
    """Take the next line into a region whose match ended its last line and left that line unterminated.

    The region's lines after the change are the last `region.stop - region.start + region.growth` bytes
    `built` holds. When a match removes the newline ending the region, those lines run on into the next
    line, which then shows on both sides: removing the first newline of `a`, `b` shows `a` and `b` before
    and `ab` after.
    """
    if region.stop == end and region.stop - region.start + region.growth and not built.endswith(b"\n"):
        region.stop = lines.stop(end)


def _change(region: _Region, before: bytes, after: bytes) -> LineChange | None:
    """Show a region's lines before and after, or `None` when its matches changed nothing in the end."""
    old = before[region.start:region.stop]
    new = after[region.start + region.shift:region.stop + region.shift + region.growth]
    if old == new:
        return None
    return LineChange(region.line, _texts(old), _texts(new))


def _texts(span: bytes) -> tuple[str, ...]:
    """Show the lines of a span, without their terminators."""
    return tuple(shown(line) for line in split_lines(span))


# eof
