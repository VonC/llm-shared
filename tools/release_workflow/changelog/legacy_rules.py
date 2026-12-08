r"""Conversion of a legacy `.changelog.fixes` into fix rules, and the transition reader for releases.

Step 5 of v0.14.0 changelog-management (design "Conversion from
.changelog.fixes" and "The transition reader for brel"; design decisions Q19
to Q21; requirement Q14 to Q16 and Q20). `fixes convert`, `fixes init` and
the transition reader share one parser:

- A file with a line that is exactly `# PERL_CODE` is Perl. Before it, only
  blank and comment lines are allowed, as the legacy runner never read them.
  After it, blank and comment lines, `push @patterns, qr/<pattern>/<flags>;`
  and `push @replacements, '"<replacement>"';`, either optionally followed by
  spaces and a `#` comment, which the converter drops. Patterns and
  replacements pair by position, as Perl paired them, so their counts must be
  equal.
- Otherwise each non-blank, non-comment line holds `=>`, split at the first
  one with both sides trimmed. The left side is the author's regex, without
  the quotes and backslash doubling `update-changelog.sh` added; the right
  side is a replacement with its group references. Each such line converts to
  what it says, with a notice naming it as a behavior change (Q15).
- A pattern converts only within a closed subset that reads the same in Perl
  and in Python on bytes: literals, escaped punctuation, `.`, `^`, `$`, `\A`,
  `\d`, `\D`, `\w`, `\W`, `\s`, `\S`, `\b`, `\B`, `\n`, `\r`, `\t`, `\f`,
  `\xHH`, classes of those with ranges and negation, groups `( )`, `(?: )`
  and the four lookarounds, back-references `\1` to `\9`, alternation and
  the quantifiers `*`, `+`, `?`, `{n}`, `{n,}`, `{n,m}` with their lazy forms.
  The flags `i`, `m`, `s` and `x` become an inline `(?imsx)` prefix; a
  repeated `i`, `m` or `s` means the flag once, as in Perl, and `xx` fails,
  since Perl's `xx` also ignores spaces and tabs inside classes.
  Everything else fails naming the line and the construct, among them `\Z`,
  `\z`, `\v`, `\h`, `\K`, `\G`, `\Q`, case modifiers, POSIX classes, named or
  atomic groups, possessive quantifiers, an unescaped `{`, and a `$` or `@`
  Perl would interpolate. The converted pattern must then pass the runner's
  own checks (`rules.compile_pattern`), so a lookbehind Python rejects fails
  too.
- The differential corpus showed one more divergence: under the `m` flag,
  Perl's `^` never matches after the newline that ends the text, and
  Python's does. With the `m` flag, each `^` outside classes and escapes
  therefore converts to `(?:\A|^(?!\Z))`, which states Perl's exception, so
  `\n^` no longer matches the newline that ends the text.
- A replacement is one double-quoted Perl string of literal text, `$N`,
  `${N}` or `\N` and the escapes `\n`, `\t`, `\\`, `\"`, `\$` and `\@`; it
  becomes the rule format's replacement with `\g<N>` group references,
  checked against the pattern. Perl evaluated `\1` to `\7` inside that string
  as octal control characters, so each converted `\N` gets a notice naming
  its line as a behavior change (Q20); `\8`, `\9` and longer digit runs are
  refused, as they are no group reference there. Perl interpolates every
  other `$` in a string, `$)`, `$|` and a final `$` included, and an `@`
  before a name, `'`, `+` or `-`, so those are refused; so are `$0`, a group
  number with a leading 0, and `$N` followed by `[`, `{`, `->[` or `->{`,
  which Perl reads as an element lookup, while `${N}` keeps that text after
  the group.
- `write_toml` writes one `[[rule]]` table per rule, each value a literal
  string unless it holds `'` or a control character, then a basic string with
  TOML escapes, and reads its own output back with `tomllib`, requiring the
  same rules. The comment lines directly above a rule's `push @patterns` line
  or `=>` line are copied literally above its table (Q21); a blank line and
  the `# PERL_CODE` marker stop that carrying, and other comments are
  dropped.
- `release_rules` is the transition reader of a release: the rules file when
  it exists, with a one-line notice for a legacy file beside it; otherwise
  the legacy file converted in memory, with a notice that the next
  `/prepare-release` converts it and the conversion's own notices; otherwise
  no rule. It writes nothing.

Each function is one pass over the lines of the file or over the text of
one pattern or replacement. Only `release_rules` reads files; nothing here
writes one or starts a process.
"""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass
from typing import TYPE_CHECKING, cast

from tools.release_workflow.changelog.rules import (
    RULES_FILE,
    Rule,
    compile_pattern,
    parse_replacement,
    read_rules,
)
from tools.release_workflow.changelog.text import ChangelogError, located

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence
    from pathlib import Path

LEGACY_FILE = ".changelog.fixes"
MARKER = "# PERL_CODE"
_FLAGS = "imsx"
_PATTERN_LINE = re.compile(r"\s*push\s+@patterns\s*,\s*qr/((?:\\.|[^/\\])*)/([A-Za-z]*)\s*;\s*(?:#.*)?")
_REPLACEMENT_LINE = re.compile(r"\s*push\s+@replacements\s*,\s*'((?:\\.|[^'\\])*)'\s*;\s*(?:#.*)?")
_SINGLE_QUOTED = re.compile(r"\\([\\'])")
_INTERPOLATED = re.compile(r"[\w{$:']")
_STRING_ARRAY = re.compile(r"[\w{$:'+-]")
_DOLLAR = "a $ Perl would interpolate (write \\$)"
_AT = "an @ Perl would interpolate (write \\@)"
_OUTSIDE = frozenset("AdDwWsSbBnrtf")
_INSIDE = frozenset("dDwWsSnrtf")
_SET_OPERATORS = ("--", "&&", "~~", "||")
_PERL_TOKEN = re.compile(r"""
    (?P<escape>\\(?:x[0-9A-Fa-f]{2}|.?)(?=(?P<following>\d?)))
  | (?P<klass>\[\^?\]?(?:\\.|\[:[^\]]*:\]|[^\]\\])*\]?)
  | (?P<group>\((?:\?(?:<[=!]|[:=!]|.?))?)
  | (?P<quantifier>(?:[*+?]|\{\d+(?:,\d*)?\})(?=(?P<possessive>\+?)))
  | (?P<brace>\{)
  | (?P<sigil>[$@](?=(?P<after>.?)))
  | (?P<char>.)
""", re.VERBOSE | re.DOTALL)
_CLASS_TOKEN = re.compile(r"\\(?:x[0-9A-Fa-f]{2}|.?)|\[:[^\]]*:\]|--|&&|~~|\|\||[$@](?=(?P<after>.?))|.", re.DOTALL)
_GROUPS = frozenset(("(", "(?:", "(?=", "(?!", "(?<=", "(?<!"))
_STRING_TOKEN = re.compile(r"""
    (?P<escape>\\(.?)(?=(?P<following>\d?)))
  | (?P<group>\$(?:(?P<number>\d+)(?=(?P<subscript>\[|\{|->[\[{])?)|\{(?P<braced>\d+)\}))
  | (?P<sigil>[$@](?=(?P<after>.?)))
  | (?P<quote>")
  | (?P<text>[^\\$@"]+)
""", re.VERBOSE | re.DOTALL)
_STRING_ESCAPES = {"n": "\\n", "t": "\\t", "\\": "\\\\", '"': '"', "$": "$", "@": "@"}
_CONTROL = re.compile(r"[\x00-\x1f\x7f]")
_BASIC_ESCAPES = {"\\": "\\\\", '"': '\\"', "\b": "\\b", "\t": "\\t", "\n": "\\n", "\f": "\\f", "\r": "\\r"}
_MULTILINE_CARET = r"(?:\A|^(?!\Z))"
_EXTENDED = ("the flag xx does not convert: Perl's xx also ignores spaces and tabs inside classes, and Python's x "
             "does not; write x and remove those spaces")


@dataclass(frozen=True)
class LegacyRule:
    """One converted legacy rule: its line, its pattern and replacement in the rule format, comments and notices."""

    line: int
    pattern_source: str
    replacement_source: str
    comments: tuple[str, ...]
    notices: tuple[str, ...]


@dataclass(frozen=True)
class Conversion:
    """A converted legacy file: its rules, the TOML text to write, and the behavior-change notices."""

    rules: tuple[LegacyRule, ...]
    toml: bytes
    notices: tuple[str, ...]


@dataclass(frozen=True)
class RulesSource:
    """The project rules a release applies: the file they come from, if any, the rules and the notices to print."""

    path: str | None
    rules: tuple[Rule, ...]
    notices: tuple[str, ...]


def convert_pattern(source: str, flags: str, *, line: int, path: str = LEGACY_FILE) -> str:
    """Convert a Perl pattern and its flags to a rule pattern, within the subset that reads the same on bytes.

    Raises:
        ChangelogError: A flag, a construct or a `^` outside the subset, or a pattern the runner refuses,
            naming the file and line.
    """
    unknown = next((flag for flag in flags if flag not in _FLAGS), None)
    if unknown is not None:
        raise ChangelogError(located(path, line, f"the flag {unknown} does not convert; only i, m, s and x do"))
    if flags.count("x") > 1:
        raise ChangelogError(located(path, line, _EXTENDED))
    problem = _pattern_problem(source)
    if problem is not None:
        detail = f"{problem} in the pattern '{source}' is outside the subset that reads the same in Perl and Python"
        raise ChangelogError(located(path, line, detail))
    prefix = "".join(flag for flag in _FLAGS if flag in flags)
    body = _anchored(source) if "m" in prefix else source
    converted = f"(?{prefix}){body}" if prefix else body
    compile_pattern(converted, rule=f"{path}:{line}")
    return converted


def _anchored(source: str) -> str:
    r"""Write each `^` outside classes and escapes as Perl's `^` under the `m` flag, `(?:\A|^(?!\Z))`.

    Perl's `^` there matches at the start of the text and after every newline but the one ending the text;
    Python's also matches after that last newline, so the pattern states the exception.
    """
    return "".join(_MULTILINE_CARET if token.lastgroup == "char" and token.group() == "^" else token.group()
                   for token in _PERL_TOKEN.finditer(source))


def _pattern_problem(source: str) -> str | None:
    """Name the first construct of a Perl pattern outside the subset, or return `None`."""
    for token in _PERL_TOKEN.finditer(source):
        check = _CHECKS.get(cast("str", token.lastgroup))
        problem = check(token) if check is not None else None
        if problem is not None:
            return problem
    return None


def _escape_problem(escape: str, following: str, allowed: frozenset[str]) -> str | None:
    """Name an escape outside the subset, `allowed` giving the letters accepted where it stands, or return `None`."""
    letter = escape[1:2]
    if escape.startswith("\\x"):
        return None if len(escape) == len("\\xHH") else "\\x without two hexadecimal digits"
    if letter.isdigit():
        return _digit_problem(escape, following, outside=allowed is _OUTSIDE)
    refused = not letter or not letter.isascii() or (letter.isalpha() and letter not in allowed)
    return f"the escape {escape}" if refused else None


def _digit_problem(escape: str, following: str, *, outside: bool) -> str | None:
    """Name a digit escape other than a one-digit back-reference outside a class, or return `None`."""
    accepted = outside and escape[1:2] != "0" and not following
    return None if accepted else f"the escape {escape}{following}, an octal code or an ambiguous back-reference"


def _class_problem(value: str) -> str | None:
    """Name the first construct inside a character class outside the subset, or return `None`."""
    body = value[1:].removeprefix("^")
    body = body[:1] + body[1:].removesuffix("]")
    for token in _CLASS_TOKEN.finditer(body):
        problem = _class_token_problem(token)
        if problem is not None:
            return problem
    return None


def _class_token_problem(token: re.Match[str]) -> str | None:
    """Name one construct of a class outside the subset, or return `None`."""
    text = token.group()
    if text.startswith("\\"):
        return _escape_problem(text, "", _INSIDE)
    if text.startswith("[:"):
        return f"the POSIX class {text}"
    if text in _SET_OPERATORS:
        return f"'{text}' inside a class, which Python may read as a set operation"
    if text == "[":
        return "an unescaped [ inside a class (write \\[)"
    if text in ("$", "@"):
        return _sigil_problem(text, token.group("after"), in_class=True)
    return None


def _sigil_problem(sigil: str, after: str, *, in_class: bool) -> str | None:
    """Name a `$` or `@` Perl would interpolate, or return `None` for one it reads as itself."""
    if sigil == "$":
        return None if not in_class and after in ("", ")", "|") else _DOLLAR
    return _AT if _INTERPOLATED.match(after) else None


_CHECKS: dict[str, Callable[[re.Match[str]], str | None]] = {
    "escape": lambda token: _escape_problem(token.group("escape"), token.group("following"), _OUTSIDE),
    "klass": lambda token: _class_problem(token.group()),
    "group": lambda token: None if token.group() in _GROUPS else f"the group {token.group()}",
    "quantifier": lambda token: f"the possessive quantifier {token.group()}+" if token.group("possessive") else None,
    "brace": lambda _token: "an unescaped { that starts no quantifier (write \\{)",
    "sigil": lambda token: _sigil_problem(token.group("sigil"), token.group("after"), in_class=False),
}


def convert_replacement(source: str, *, line: int, path: str = LEGACY_FILE) -> tuple[str, tuple[str, ...]]:
    r"""Convert the inside of a double-quoted Perl replacement to a rule replacement, with its notices.

    `$N`, `${N}` and `\1` to `\7` become `\g<N>`; each `\N` gets a behavior-change notice, since Perl wrote
    the control character U+000N there.

    Raises:
        ChangelogError: Any other escape, `$` or `@` Perl would interpolate, a `$N` Perl reads as no group or
            as an element lookup, or an unescaped `"`, naming the line.
    """
    converted: list[str] = []
    notices: list[str] = []
    for token in _STRING_TOKEN.finditer(source):
        kind = token.lastgroup
        if kind == "text":
            converted.append(token.group())
        elif kind == "escape":
            converted.append(_string_escape(token.group(2), token.group("following"), (path, line), notices))
        elif kind == "group":
            converted.append(_string_group(token, path, line))
        elif kind == "quote":
            raise ChangelogError(located(path, line, 'an unescaped " ends the Perl string; the replacement is one string'))
        else:
            converted.append(_string_sigil(token.group("sigil"), token.group("after"), path, line))
    return "".join(converted), tuple(notices)


def _string_escape(letter: str, following: str, where: tuple[str, int], notices: list[str]) -> str:
    r"""Convert one escape of a Perl string, recording the notice of a `\N`."""
    path, line = where
    if letter in _STRING_ESCAPES:
        return _STRING_ESCAPES[letter]
    if letter in "1234567" and letter and not following:
        notices.append(located(path, line, (
            f"behavior change: \\{letter} in the replacement becomes \\g<{letter}>, the text group {letter} "
            f"captured; the legacy Perl runner wrote the control character U+000{letter} there instead")))
        return f"\\g<{letter}>"
    found = f"the escape \\{letter}{following}" if letter else "a lone backslash"
    detail = f'{found} in the replacement does not convert; use $N for a group, \\n, \\t, \\\\, \\", \\$ or \\@'
    raise ChangelogError(located(path, line, detail))


def _string_group(token: re.Match[str], path: str, line: int) -> str:
    r"""Convert `$N` or `${N}` to `\g<N>`, refusing one Perl reads as no group or as an element lookup."""
    written, digits, subscript = token.group("group"), token.group("number") or token.group("braced"), token.group("subscript")
    detail = None
    if digits == "0":
        detail = "$0 in the replacement is Perl's program name, not a group"
    elif digits.startswith("0"):
        detail = f"{written} in the replacement is no group for Perl; write the group number without a leading 0"
    elif subscript:
        detail = (f"{written}{subscript} in the replacement is an element Perl looks up, not group {digits}; write "
                  f"${{{digits}}}{subscript} to keep the text after the group")
    if detail is not None:
        raise ChangelogError(located(path, line, detail))
    return f"\\g<{digits}>"


def _string_sigil(sigil: str, after: str, path: str, line: int) -> str:
    """Keep an `@` Perl reads as itself; in a string Perl interpolates every other `$`, and `@` before a name, `+` or `-`."""
    if sigil == "@" and _STRING_ARRAY.match(after) is None:
        return sigil
    raise ChangelogError(located(path, line, f"{_DOLLAR if sigil == '$' else _AT} in the replacement"))


def parse_legacy(content: bytes, *, path: str = LEGACY_FILE) -> tuple[LegacyRule, ...]:
    """Read and convert every rule of a legacy file, Perl or `=>` lines, with its comments and notices.

    Raises:
        ChangelogError: Bytes that are not UTF-8, an unsupported line or construct, unequal pattern and
            replacement counts, or a replacement naming a group the pattern lacks, naming the file and line.
    """
    try:
        lines = [line.removesuffix("\r") for line in content.decode().split("\n")]
    except UnicodeDecodeError as exc:
        message = f"{path}: not UTF-8 at byte {exc.start + 1}"
        raise ChangelogError(message) from exc
    if MARKER in lines:
        return _push_rules(lines, path)
    return _arrow_rules(lines, path)


def _blank(line: str) -> bool:
    """Tell whether a line is empty or only whitespace."""
    return not line.strip()


def _comment(line: str) -> bool:
    """Tell whether a line is a `#` comment, indented or not."""
    return line.lstrip().startswith("#")


def _check_preamble(lines: Sequence[str], path: str) -> None:
    """Allow only blank and comment lines before the marker, the lines the legacy runner never read."""
    for number, line in enumerate(lines, start=1):
        if not (_blank(line) or _comment(line)):
            detail = f"before {MARKER} only blank and comment lines are allowed, as the legacy runner never read them"
            raise ChangelogError(located(path, number, detail))


def _push_rules(lines: Sequence[str], path: str) -> tuple[LegacyRule, ...]:
    """Read the `push` pairs after the marker, carrying the comments directly above each pattern line."""
    marker = lines.index(MARKER)
    _check_preamble(lines[:marker], path)
    patterns: list[tuple[int, str, str, tuple[str, ...]]] = []
    replacements: list[tuple[int, str]] = []
    comments: list[str] = []
    for number, line in enumerate(lines[marker + 1:], start=marker + 2):
        pattern, replacement = _PATTERN_LINE.fullmatch(line), _REPLACEMENT_LINE.fullmatch(line)
        if _comment(line):
            comments.append(line)
            continue
        if pattern is not None:
            patterns.append((number, pattern[1], pattern[2], tuple(comments)))
        elif replacement is not None:
            replacements.append((number, _SINGLE_QUOTED.sub(r"\1", replacement[1])))
        elif not _blank(line):
            detail = "only push @patterns, qr/.../; and push @replacements, '\"...\"'; lines convert"
            raise ChangelogError(located(path, number, detail))
        comments.clear()
    if len(patterns) != len(replacements):
        message = (f"{path}: {len(patterns)} push @patterns lines and {len(replacements)} push @replacements lines; "
                   "Perl paired them by position, so each pattern needs its replacement")
        raise ChangelogError(message)
    return tuple(_push_rule(path, pattern, replacement) for pattern, replacement in zip(patterns, replacements, strict=True))


def _push_rule(path: str, pattern: tuple[int, str, str, tuple[str, ...]], replacement: tuple[int, str]) -> LegacyRule:
    """Convert one `push` pair: the pattern with its flags, the replacement inside its double quotes."""
    line, source, flags, comments = pattern
    replacement_line, quoted = replacement
    if len(quoted) < len('""') or not (quoted.startswith('"') and quoted.endswith('"')):
        detail = "the replacement is not one double-quoted string inside the single quotes"
        raise ChangelogError(located(path, replacement_line, detail))
    converted = convert_pattern(source, flags, line=line, path=path)
    text, notices = convert_replacement(quoted[1:-1], line=replacement_line, path=path)
    _check_groups(converted, text, path, replacement_line)
    return LegacyRule(line, converted, text, comments, notices)


def _arrow_rules(lines: Sequence[str], path: str) -> tuple[LegacyRule, ...]:
    """Read `pattern => replacement` lines, carrying the comments directly above each one."""
    rules: list[LegacyRule] = []
    comments: list[str] = []
    for number, line in enumerate(lines, start=1):
        if _comment(line):
            comments.append(line)
            continue
        if "=>" in line:
            rules.append(_arrow_rule(path, number, line, tuple(comments)))
        elif not _blank(line):
            detail = f"without a {MARKER} line, each rule line holds 'pattern => replacement'"
            raise ChangelogError(located(path, number, detail))
        comments.clear()
    return tuple(rules)


def _arrow_rule(path: str, number: int, line: str, comments: tuple[str, ...]) -> LegacyRule:
    """Convert one `=>` line to what it says, with the notice of its behavior change."""
    left, right = (side.strip() for side in line.split("=>", 1))
    converted = convert_pattern(left, "", line=number, path=path)
    text, notices = convert_replacement(right, line=number, path=path)
    _check_groups(converted, text, path, number)
    notice = located(path, number, (
        f"behavior change: '{left} => {right}' now does what it says, the regex {left} replaced by {right}; the "
        "legacy script quoted both sides and doubled their backslashes, so its Perl rule matched something else"))
    return LegacyRule(number, converted, text, comments, (notice, *notices))


def _check_groups(pattern: str, replacement: str, path: str, line: int) -> None:
    """Check the converted replacement's groups against the converted pattern."""
    parse_replacement(replacement, compile_pattern(pattern, rule=f"{path}:{line}").groups, rule=f"{path}:{line}")


def write_toml(rules: Sequence[LegacyRule]) -> bytes:
    """Write converted rules as `.changelog-fixes.toml` text, each table under its carried comments.

    Raises:
        ChangelogError: The text does not read back with `tomllib` as the same rules, so nothing is written.
    """
    blocks = ["\n".join((*rule.comments, "[[rule]]", f"pattern = {_toml_string(rule.pattern_source)}",
                         f"replace = {_toml_string(rule.replacement_source)}")) + "\n" for rule in rules]
    text = "\n".join(blocks)
    expected = [{"pattern": rule.pattern_source, "replace": rule.replacement_source} for rule in rules]
    if _read_back(text) != expected:
        message = "the converted rules do not read back as the same TOML rules, so nothing is written"
        raise ChangelogError(message)
    return text.encode()


def _toml_string(value: str) -> str:
    """Write a TOML string: literal when it can be, otherwise basic with escapes."""
    if "'" not in value and _CONTROL.search(value) is None:
        return f"'{value}'"
    escaped = "".join(_BASIC_ESCAPES.get(char) or (f"\\u{ord(char):04x}" if _CONTROL.match(char) else char)
                      for char in value)
    return f'"{escaped}"'


def _read_back(text: str) -> object:
    """Read written rules back, or `None` when the text is not TOML."""
    try:
        return tomllib.loads(text).get("rule", [])
    except tomllib.TOMLDecodeError:
        return None


def convert(content: bytes, *, path: str = LEGACY_FILE) -> Conversion:
    """Convert a whole legacy file: its rules, the TOML text and every notice, or fail before anything is written.

    Raises:
        ChangelogError: Any line or construct the conversion refuses, naming it.
    """
    rules = parse_legacy(content, path=path)
    notices = tuple(notice for rule in rules for notice in rule.notices)
    return Conversion(rules, write_toml(rules), notices)


def rules_source(toml: bytes | None, legacy: bytes | None) -> RulesSource:
    """Choose the rules of a release from the contents of the two files, `None` for a missing one.

    Raises:
        ChangelogError: The file read holds an invalid rule, or the legacy file does not convert.
    """
    if toml is not None:
        notices = (f"{LEGACY_FILE} is ignored, since {RULES_FILE} holds the fix rules; it can be deleted",)
        return RulesSource(RULES_FILE, read_rules(toml, path=RULES_FILE), notices if legacy is not None else ())
    if legacy is not None:
        conversion = convert(legacy)
        notice = (f"{LEGACY_FILE} was read in memory and no file was written; the next /prepare-release "
                  f"converts it to {RULES_FILE}")
        return RulesSource(LEGACY_FILE, read_rules(conversion.toml, path=LEGACY_FILE), (notice, *conversion.notices))
    return RulesSource(None, (), ())


def release_rules(root: Path) -> RulesSource:
    """Read the rules of a release at the project root: the transition reader, which never writes.

    Raises:
        ChangelogError: The file read holds an invalid rule, or the legacy file does not convert.
    """
    return rules_source(_read(root / RULES_FILE), _read(root / LEGACY_FILE))


def _read(path: Path) -> bytes | None:
    """Read a file's bytes, or `None` when it does not exist."""
    return path.read_bytes() if path.is_file() else None


# eof
