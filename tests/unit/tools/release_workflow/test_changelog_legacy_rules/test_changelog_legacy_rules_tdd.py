r"""The legacy parser and the Perl pattern subset of the conversion.

Step 5 of v0.14.0 changelog-management (design "Conversion from
.changelog.fixes"; design decision Q19; requirement Q15 and Q16):

- The `# PERL_CODE` form: comment lines before the marker, patterns and
  replacements paired by position, trailing `#` comments dropped, unequal
  counts refused, any other statement or a non-comment line before the
  marker refused naming its line.
- The `=>` form: each line split at the first `=>` and both sides trimmed;
  a line without `=>` refused.
- The pattern subset: `\Z` refused naming the line and `\Z`, and every other
  construct of the design's list refused; the flags become `(?imsx)`, `xx`
  refused; a lookbehind Python rejects is refused; with the `m` flag, a `^`
  outside classes and escapes becomes Perl's `(?:\A|^(?!\Z))`, which never
  matches after the text's final newline, the one divergence the Perl corpus
  showed.
"""

from __future__ import annotations

import re

import pytest

from tools.release_workflow.changelog.legacy_rules import (
    LegacyRule,
    convert_pattern,
    parse_legacy,
)
from tools.release_workflow.changelog.text import ChangelogError

_USAGE = 2
_SUBSET = "is outside the subset that reads the same in Perl and Python"


def _refusal(content: str) -> str:
    """Return the message a legacy file fails with."""
    with pytest.raises(ChangelogError) as caught:
        parse_legacy(content.encode())
    assert caught.value.exit_code == _USAGE
    return str(caught.value)


def _pattern_refusal(source: str, flags: str = "") -> str:
    """Return the message a Perl pattern fails to convert with."""
    with pytest.raises(ChangelogError) as caught:
        convert_pattern(source, flags, line=7)
    return str(caught.value)


def test_the_perl_form_pairs_patterns_and_replacements_by_position_dropping_trailing_comments() -> None:
    """Comments before the marker are allowed, `#` comments after a statement are dropped, CRLF lines read."""
    content = ("#!/bin/perl\r\n# .changelog.fixes\r\n\r\n# PERL_CODE\r\n"
               "push @patterns, qr/one/;   # first\r\n"
               "push @patterns,qr/two/i;\r\n"
               "  push @replacements, '\"1\"'; # the first replacement\r\n"
               "push @replacements , '\"2\"' ;\r\n")
    assert parse_legacy(content.encode()) == (LegacyRule(5, "one", "1", (), ()), LegacyRule(6, "(?i)two", "2", (), ()))


@pytest.mark.parametrize(("content", "message"), [
    ("push @patterns, qr/a/;\n# PERL_CODE\n",
     ".changelog.fixes:1: before # PERL_CODE only blank and comment lines are allowed, as the legacy runner never read them"),
    ("# PERL_CODE\nmy $x = 1;\n",
     ".changelog.fixes:2: only push @patterns, qr/.../; and push @replacements, '\"...\"'; lines convert"),
    ("# PERL_CODE\npush @patterns, qr/a/; push @replacements, '\"b\"';\n", ".changelog.fixes:2: only push @patterns"),
    ("# PERL_CODE\npush @patterns, m{a};\n", ".changelog.fixes:2: only push @patterns"),
    ("# PERL_CODE\npush @patterns, qr/a/;\npush @patterns, qr/b/;\npush @replacements, '\"c\"';\n",
     ".changelog.fixes: 2 push @patterns lines and 1 push @replacements lines; Perl paired them by position, so each "
     "pattern needs its replacement"),
    ("# PERL_CODE\npush @patterns, qr/a/;\npush @replacements, 'b';\n",
     ".changelog.fixes:3: the replacement is not one double-quoted string inside the single quotes"),
    ("# PERL_CODE\npush @patterns, qr/a/;\npush @replacements, '\"';\n", ".changelog.fixes:3: the replacement is not one"),
    ("# PERL_CODE\npush @patterns, qr/(a)/;\npush @replacements, '\"$2\"';\n",
     ".changelog.fixes:3: the replacement names group 2, but the pattern defines only 1"),
    ("# PERL_CODE\npush @patterns, qr/a/g;\npush @replacements, '\"b\"';\n",
     ".changelog.fixes:2: the flag g does not convert; only i, m, s and x do"),
])
def test_the_perl_form_refuses_any_other_line_naming_it(content: str, message: str) -> None:
    """A statement before the marker, another statement, two on one line, unequal counts or a bad replacement."""
    assert _refusal(content).startswith(message)


def test_a_legacy_file_that_is_not_utf8_is_refused_naming_the_byte() -> None:
    """The conversion reads UTF-8 only, as the rules file does."""
    with pytest.raises(ChangelogError) as caught:
        parse_legacy(b"# \xff\n", path="sub/.changelog.fixes")
    assert str(caught.value) == "sub/.changelog.fixes: not UTF-8 at byte 3"


def test_the_arrow_form_splits_each_line_at_its_first_arrow_and_trims_both_sides() -> None:
    """Without the marker, `pattern => replacement` lines convert, the second `=>` staying in the replacement."""
    rules = parse_legacy(b"# comment\n\n  v1\\.2   =>  version 1.2  \nx => a => b\n")
    assert [(rule.line, rule.pattern_source, rule.replacement_source) for rule in rules] == [
        (3, "v1\\.2", "version 1.2"), (4, "x", "a => b")]


def test_the_arrow_form_refuses_a_line_without_an_arrow() -> None:
    """Legacy only warned and skipped it; the conversion names it instead of guessing."""
    message = _refusal("a => b\npush @patterns, qr/c/;\n")
    assert message == ".changelog.fixes:2: without a # PERL_CODE line, each rule line holds 'pattern => replacement'"


def test_the_flags_become_an_inline_prefix_in_a_fixed_order() -> None:
    """`i`, `m`, `s` and `x`, whatever their order or repetition, become one `(?imsx)` group."""
    assert convert_pattern("a.b", "xsmii", line=1) == "(?imsx)a.b"
    assert convert_pattern("a", "", line=1) == "a"


def test_a_doubled_x_flag_is_refused_since_perl_then_ignores_spaces_inside_classes() -> None:
    """Perl's `qr/[ a]/xx` does not match a space; Python's `(?x)[ a]` does."""
    assert _pattern_refusal("[ a]", "ixx") == (".changelog.fixes:7: the flag xx does not convert: Perl's xx also "
                                               "ignores spaces and tabs inside classes, and Python's x does not; "
                                               "write x and remove those spaces")


@pytest.mark.parametrize(("source", "construct"), [
    ("end\\Z", "the escape \\Z"),
    ("end\\z", "the escape \\z"),
    ("\\v", "the escape \\v"),
    ("\\h+", "the escape \\h"),
    ("a\\Kb", "the escape \\K"),
    ("\\Ga", "the escape \\G"),
    ("\\Qa.b\\E", "the escape \\Q"),
    ("\\u$1", "the escape \\u"),
    ("\\p{L}", "the escape \\p"),
    ("\\x{e9}", "\\x without two hexadecimal digits"),
    ("a\\0", "the escape \\0, an octal code or an ambiguous back-reference"),
    ("(a)\\12", "the escape \\12, an octal code or an ambiguous back-reference"),
    ("\\é", "the escape \\é"),
    ("[[:alpha:]]", "the POSIX class [:alpha:]"),
    ("[\\b]", "the escape \\b"),
    ("[\\1]", "the escape \\1, an octal code or an ambiguous back-reference"),
    ("[a[b]", "an unescaped [ inside a class (write \\[)"),
    ("[a-z--b]", "'--' inside a class, which Python may read as a set operation"),
    ("[$]", "a $ Perl would interpolate (write \\$)"),
    ("[@x]", "an @ Perl would interpolate (write \\@)"),
    ("(?<name>a)", "the group (?<"),
    ("(?>a)", "the group (?>"),
    ("(?i)a", "the group (?i"),
    ("(?#note)a", "the group (?#"),
    ("a++", "the possessive quantifier ++"),
    ("a{2}+", "the possessive quantifier {2}+"),
    ("a{,2}", "an unescaped { that starts no quantifier (write \\{)"),
    ("a{b", "an unescaped { that starts no quantifier (write \\{)"),
    ("$version", "a $ Perl would interpolate (write \\$)"),
    ("v@list", "an @ Perl would interpolate (write \\@)"),
    ("a@'b", "an @ Perl would interpolate (write \\@)"),
])
def test_every_construct_outside_the_subset_is_refused_naming_the_line_and_the_construct(source: str, construct: str) -> None:
    """The design's list and the forms Perl and Python read differently."""
    assert _pattern_refusal(source) == f".changelog.fixes:7: {construct} in the pattern '{source}' {_SUBSET}"


@pytest.mark.parametrize("source", ["a\\.b\\/c", "[^a-z\\d\\s.]+", "(?:x|y)(?=z)(?!w)(?<=a)(?<!b)", "(a)\\1",
                                    "\\A\\d\\D\\w\\W\\s\\S\\bx\\B", "\\n\\r\\t\\f\\x2d", "a*?b+?c??d{2}e{2,}f{1,3}?",
                                    "end$", "(end$|x)", "a @ b", "x\\@y", "x\\$y", "[]a]", "[^]a]", "é"])
def test_the_subset_converts_as_written(source: str) -> None:
    """Every accepted construct passes unchanged, a `$` before `)`, `|` or the end staying an anchor."""
    assert convert_pattern(source, "", line=1) == source


def test_a_lookbehind_python_rejects_is_refused_naming_the_line() -> None:
    """Perl 5.30 accepts a variable-length lookbehind that Python does not."""
    assert _pattern_refusal("(?<=ab?)c") == (".changelog.fixes:7: the pattern '(?<=ab?)c' is not a valid Python pattern: "
                                             "look-behind requires fixed-width pattern")


def test_a_non_ascii_quantified_character_is_refused_by_the_converter_as_by_the_runner() -> None:
    """`é+` converts to nothing: the runner's own check names it."""
    assert _pattern_refusal("é+").startswith(".changelog.fixes:7: 'é+' repeats only the last byte of 'é'")


@pytest.mark.parametrize(("source", "converted"), [
    ("^", r"(?m)(?:\A|^(?!\Z))"),
    (r"\n^x|^", r"(?m)\n(?:\A|^(?!\Z))x|(?:\A|^(?!\Z))"),
    (r"(?<=\n)^\* ", r"(?m)(?<=\n)(?:\A|^(?!\Z))\* "),
    (r"[^a]\^$", r"(?m)[^a]\^$"),
])
def test_a_caret_under_m_becomes_perls_caret_outside_classes_and_escapes(source: str, converted: str) -> None:
    r"""Each `^` anchor states the exception Perl makes after the newline that ends the text; `[^` and `\^` stay."""
    assert convert_pattern(source, "m", line=1) == converted


@pytest.mark.parametrize(("text", "result"), [
    (b"a\n", b"a\n"),
    (b"a\nb", b"a|b"),
    (b"a\n\n", b"a|\n"),
])
def test_a_converted_caret_never_matches_after_the_final_newline(text: bytes, result: bytes) -> None:
    r"""`\n^` takes an internal newline, never the one ending the text, as Perl's `qr/\n^/m` does."""
    pattern = convert_pattern("\\n^", "m", line=1).encode()
    assert re.sub(pattern, b"|", text) == result


def test_a_caret_without_m_converts_as_written() -> None:
    """Without `m`, Perl's and Python's `^` both match only at the start of the text."""
    assert convert_pattern("^\\s*", "", line=1) == "^\\s*"


# eof
