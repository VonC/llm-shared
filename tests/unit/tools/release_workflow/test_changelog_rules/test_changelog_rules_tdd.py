r"""Fix rules on bytes: the rules file, the replacement grammar, the built-ins, `apply` and the dry run.

Step 5 of v0.14.0 changelog-management (design "The .changelog-fixes.toml
format and matching on bytes", "The built-in cleanups" and "fixes init,
convert and dry-run"; design decision Q19; requirement Q16 and Q17):

- A rules file holds only `[[rule]]` tables with exactly `pattern` and
  `replace`; anything else fails naming the file or the rule, and the rules
  keep their file order after the built-ins.
- llm-shared's draft-name rule works on non-ASCII text; `é+`, `é{,2}` and
  `[é]` are refused naming the rule and the construct, read as Python reads
  them: verbose spacing and comments only where a verbose flag holds, up to
  the end of its scoped group, and `(?#...)` comments everywhere; an empty
  pattern and one Python rejects or warns about fail, a repeat count past
  Python's limit and a nesting too deep included.
- A replacement escape outside the grammar, group 0, or `\3` with two groups
  fails before any write, even when the rule matches nothing; a result that
  is not UTF-8 fails naming the rule.
- The built-ins wrap a bare URL, strip one trailing space or tab and turn a
  leading `*` into `-`.
- The dry run reports per rule and per file the match count and each changed
  line before and after with its number, preambles included, numbering
  lines in the file as the earlier rules left it; a removed newline shows the
  line it joins on both sides, and an empty match at the end of a last line
  without a newline stays on that line.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from tools.release_workflow.changelog.rules import (
    BUILT_IN_RULES,
    RULES_FILE,
    LineChange,
    Replacement,
    Rule,
    apply,
    compile_pattern,
    dry_run,
    parse_replacement,
    read_rules,
    run_order,
)
from tools.release_workflow.changelog.text import ChangelogError

_ROOT = Path(__file__).resolve().parents[5]
_USAGE = 2
_DRAFT = b"""[[rule]]
pattern = ' _main '
replace = ' `_main` '

[[rule]]
pattern = '(?<!`)draft\\.vX\\.Y\\.Z\\.<slug>\\.md'
replace = '`draft.vX.Y.Z.<slug>.md`'
"""


def _rule(pattern: str, replace: str) -> Rule:
    """Read one project rule written in the rules file format."""
    return read_rules(f"[[rule]]\npattern = '{pattern}'\nreplace = '{replace}'\n".encode(), path=RULES_FILE)[0]


def _refused(content: bytes) -> str:
    """Return the message a rules file fails with."""
    with pytest.raises(ChangelogError) as caught:
        read_rules(content, path=RULES_FILE)
    assert caught.value.exit_code == _USAGE
    return str(caught.value)


def test_the_two_llm_shared_rules_run_in_file_order_after_the_built_ins_on_non_ascii_text() -> None:
    """llm-shared's rules read back in order, numbered from 1, and change only what they name."""
    project = read_rules(_DRAFT, path=RULES_FILE)
    assert [(rule.number, rule.name) for rule in project] == [(1, "rule 1 of .changelog-fixes.toml"),
                                                              (2, "rule 2 of .changelog-fixes.toml")]
    assert run_order(project) == (*BUILT_IN_RULES, *project)
    text = "née in the _main worktree: draft.vX.Y.Z.<slug>.md, `draft.vX.Y.Z.<slug>.md` déjà\n".encode()
    assert apply(text, run_order(project)).decode() == (
        "née in the `_main` worktree: `draft.vX.Y.Z.<slug>.md`, `draft.vX.Y.Z.<slug>.md` déjà\n")


def test_the_starter_template_holds_no_rule_and_its_commented_example_reads_once_uncommented() -> None:
    """The commented starter reads as no project rule; removing `# ` from its example gives one valid rule."""
    template = (_ROOT / "templates" / "changelog-fixes.template.toml").read_bytes()
    assert read_rules(template, path=RULES_FILE) == ()
    example = b"".join(line.removeprefix(b"# ") for line in template.splitlines(keepends=True)[-4:])
    (rule,) = read_rules(example, path=RULES_FILE)
    assert apply(b"the _main worktree", (rule,)) == b"the `_main` worktree"


@pytest.mark.parametrize(("content", "message"), [
    (b"title = 'x'\n", "'title' is not a rule; the file holds only [[rule]] tables with pattern and replace"),
    (b"[rule]\npattern = 'a'\nreplace = 'b'\n", "write each rule as a [[rule]] table"),
    (b"rule = ['a']\n", "rule 1 of .changelog-fixes.toml: write it as a [[rule]] table"),
    (b"[[rule]]\npattern = 'a'\n", "rule 1 of .changelog-fixes.toml: a rule holds exactly the keys pattern and replace, found pattern"),
    (b"[[rule]]\n", "found no key"),
    (b"[[rule]]\npattern = 'a'\nreplace = 'b'\nflags = 'i'\n", "found flags, pattern, replace"),
    (b"[[rule]]\npattern = 1\nreplace = 'b'\n", "rule 1 of .changelog-fixes.toml: pattern and replace are strings"),
    (b"[[rule]]\npattern = 'a'\n[[rule]\n", ".changelog-fixes.toml: not valid TOML"),
    (b"# \xff\n", ".changelog-fixes.toml: not UTF-8 at byte 3; a rules file is UTF-8"),
])
def test_a_rules_file_holds_only_rule_tables_with_exactly_pattern_and_replace(content: bytes, message: str) -> None:
    """Any other key, shape or encoding fails, naming the file or the rule."""
    assert message in _refused(content)


@pytest.mark.parametrize(("pattern", "construct"), [
    ("é+", "'é+' repeats only the last byte of 'é'; write (?:é)+ to repeat the whole character"),
    ("caf[éè]", "'é' inside the character class '[éè]' stands for its separate bytes, not the character"),
    ("x\\é{2}", "'é{2}' repeats only the last byte of 'é'"),
    ("(?x)é +", "'é+' repeats only the last byte"),
    ("a(?x: é # comment\n *)", "'é*' repeats only the last byte"),
    ("(?x:é +)", "'é+' repeats only the last byte"),
    ("é(?#note)+", "'é+' repeats only the last byte"),
    ("é(?#\\))+", "'é+' repeats only the last byte"),
    ("é{,2}", "'é{,2}' repeats only the last byte of 'é'; write (?:é){,2} to repeat the whole character"),
    ("#[é]", "'é' inside the character class '[é]' stands for its separate bytes"),
    ("(?x)(?-x:#[é])", "'é' inside the character class '[é]' stands for its separate bytes"),
])
def test_the_two_misleading_byte_constructs_are_refused_naming_the_rule_and_the_construct(pattern: str, construct: str) -> None:
    """A quantifier after a non-ASCII character, and a non-ASCII class member, read as Python reads them.

    Verbose spacing and `(?#...)` comments sit between a character and its quantifier; `{,2}` is a quantifier;
    `#` starts a comment only where the verbose flag holds, so `#[é]` is a class after a literal `#`.
    """
    with pytest.raises(ChangelogError) as caught:
        compile_pattern(pattern, rule="rule 2 of .changelog-fixes.toml")
    assert str(caught.value).startswith(f"rule 2 of .changelog-fixes.toml: {construct}")


@pytest.mark.parametrize("pattern", ["(?:é)+", "(?:é|è)", "é a+", "[a-z]é", "é\\+", "é{\u0661}",
                                     "(?x:a)é +", "(?x)(?-x:é +)", "(?x)a # [é] é+ note\n", "(?P<n>é)(?P=n)+",
                                     "(a)?(?(1)é|b)+", "(?<=é)(?>b)+", "(?#x\\))a", "(?x)a #\\\né+\n"])
def test_the_stated_intent_of_a_non_ascii_pattern_compiles(pattern: str) -> None:
    """A grouped or alternated character, a quantifier on ASCII after a space, an escaped `+`, a literal brace.

    Braces around a non-ASCII digit, U+0661 here, are no quantifier on bytes, so they match as text. A scoped
    verbose flag ends with its group and `(?-x:...)` clears it, so the `+` repeats a literal space; a verbose
    `#` comment holds anything, an escaped newline included; a `(?#...)` comment ends at its first unescaped
    `)`; a quantifier after a group repeats the group.
    """
    assert compile_pattern(pattern, rule="rule 1").pattern == pattern.encode()


@pytest.mark.parametrize(("pattern", "message"), [
    ("", "rule 1: the pattern is empty, so it would match between every two bytes"),
    ("a(", "rule 1: the pattern 'a(' is not a valid Python pattern: missing ), unterminated subpattern"),
    ("[[a]", "rule 1: the pattern '[[a]' is not a valid Python pattern: Possible nested set"),
    ("a{4294967296}", "rule 1: the pattern 'a{4294967296}' is not a valid Python pattern: the repetition number "
     "is too large"),
])
def test_an_empty_pattern_and_one_python_rejects_or_warns_about_fail(pattern: str, message: str) -> None:
    """The message shows the pattern as written, then Python's reason."""
    with pytest.raises(ChangelogError, match=re.escape(message)):
        compile_pattern(pattern, rule="rule 1")


def test_a_repeat_count_past_pythons_limit_fails_naming_the_rule_when_the_file_is_read() -> None:
    """`re.compile` raises `OverflowError` there, not `re.error`; the rule's number still leads the message."""
    message = _refused(b"[[rule]]\npattern = 'a{4294967296}'\nreplace = 'b'\n")
    assert message == ("rule 1 of .changelog-fixes.toml: the pattern 'a{4294967296}' is not a valid Python pattern: "
                       "the repetition number is too large")


def test_a_pattern_nested_too_deeply_to_compile_fails_naming_the_rule() -> None:
    """`re.compile` recurses once per group and raises `RecursionError` past Python's limit."""
    with pytest.raises(ChangelogError) as caught:
        compile_pattern("(" * 5000 + "a" + ")" * 5000, rule="rule 1")
    assert str(caught.value).startswith("rule 1: the pattern '(((")
    assert str(caught.value).endswith("is not a valid Python pattern: it nests too deeply to compile")


def test_a_missing_group_fails_before_any_write_even_when_the_rule_matches_nothing() -> None:
    r"""`\3` with two groups fails when the file is read, not when the rule first matches."""
    message = _refused(b"[[rule]]\npattern = '(never)(here)'\nreplace = '\\3'\n")
    assert message == "rule 1 of .changelog-fixes.toml: the replacement names group 3, but the pattern defines only 2"


@pytest.mark.parametrize(("replace", "message"), [
    ("\\g<0>", "the replacement names group 0, but groups count from 1"),
    ("x\\1", "the replacement names group 1, but the pattern defines none"),
    ("\\q", "the replacement holds the escape \\q, which the format does not have; use \\1 to \\99 or \\g<N> for a group"),
    ("\\g<name>", "the replacement holds the escape \\g, which the format does not have"),
    ("end\\", "the replacement holds a lone backslash at its end, which the format does not have"),
    ("\\é", "the replacement holds the escape \\é, which the format does not have"),
    ("\\\u0661", "the replacement holds the escape \\\u0661, which the format does not have"),
])
def test_a_replacement_outside_the_grammar_fails_naming_the_rule(replace: str, message: str) -> None:
    r"""Only groups the pattern defines, `\n`, `\t` and `\\` are escapes."""
    with pytest.raises(ChangelogError) as caught:
        parse_replacement(replace, 0, rule="rule 4 of .changelog-fixes.toml")
    assert str(caught.value).startswith(f"rule 4 of .changelog-fixes.toml: {message}")


def test_a_replacement_reads_literal_text_groups_and_escapes() -> None:
    r"""Two-digit groups, `\g<N>`, `\n`, `\t` and `\\` read as the format says."""
    replacement = parse_replacement("<\\1|\\g<12>|\\n\\t\\\\>", 12, rule="rule 1")
    assert replacement == Replacement((b"<", 1, b"|", 12, b"|\n\t\\>"))


def test_a_group_that_took_no_part_in_the_match_gives_nothing() -> None:
    """As Perl gave an empty string for an unset group."""
    assert apply(b"ab axb", (_rule("a(x)?b", "[\\1]"),)) == b"[] [x]"


def test_a_result_that_is_not_utf8_fails_naming_the_rule() -> None:
    """A dot matches one byte, so replacing it can split a character."""
    with pytest.raises(ChangelogError) as caught:
        apply("café".encode(), (_rule("f.", "F"),))
    assert str(caught.value) == ("rule 1 of .changelog-fixes.toml: its result is not UTF-8 at byte 4, since it "
                                 "splits a character; match whole characters")


@pytest.mark.parametrize(("text", "expected"), [
    ("see https://example.org/a now\n", "see <https://example.org/a> now\n"),
    ("see <https://example.org/a> now\n", "see <https://example.org/a> now\n"),
    ("one space \ntwo spaces  \ntab\t\r\n", "one space\ntwo spaces  \ntab\r\n"),
    ("* item\n  * nested\n*bold*\n", "- item\n  * nested\n*bold*\n"),
])
def test_the_built_ins_wrap_urls_strip_one_trailing_blank_and_turn_a_star_marker_into_a_dash(text: str, expected: str) -> None:
    """The three rules of the Perl template, with their `m` flag."""
    assert apply(text.encode(), BUILT_IN_RULES).decode() == expected
    assert [rule.name for rule in BUILT_IN_RULES] == ["built-in rule 1", "built-in rule 2", "built-in rule 3"]


def test_the_dry_run_reports_each_rule_per_file_with_counts_and_changed_lines() -> None:
    """Preambles included, line numbers as the earlier rules left the file, each rule over every file."""
    root = b"# Changelog\n\nOlder releases: http://x.org \n\n## [v1.0.0] - _main\n\n* a _main item\n"
    archive = b"# Changelog v0.1.0 to v0.3.0\n\nNothing here.\n"
    project = read_rules(_DRAFT, path=RULES_FILE)
    report = dry_run([("CHANGELOG.md", root), ("docs/CHANGELOG.v0.1.0-v0.3.0.md", archive)], run_order(project))
    assert report.lines() == (
        "built-in rule 1, wrap bare URLs in angle brackets: (?m)(?<!<)(https?:\\S+)(?<!>)\\b",
        "  CHANGELOG.md: 1 match",
        "    line 3:",
        "      - Older releases: http://x.org ",
        "      + Older releases: <http://x.org> ",
        "  docs/CHANGELOG.v0.1.0-v0.3.0.md: 0 matches",
        "built-in rule 2, drop one trailing space or tab after a non-space character: (?m)(\\S)(?: |\\t)(?=\\r|\\n)",
        "  CHANGELOG.md: 1 match",
        "    line 3:",
        "      - Older releases: <http://x.org> ",
        "      + Older releases: <http://x.org>",
        "  docs/CHANGELOG.v0.1.0-v0.3.0.md: 0 matches",
        "built-in rule 3, turn a leading * list marker into -: (?m)^\\* ",
        "  CHANGELOG.md: 1 match",
        "    line 7:",
        "      - * a _main item",
        "      + - a _main item",
        "  docs/CHANGELOG.v0.1.0-v0.3.0.md: 0 matches",
        "rule 1 of .changelog-fixes.toml:  _main ",
        "  CHANGELOG.md: 1 match",
        "    line 7:",
        "      - - a _main item",
        "      + - a `_main` item",
        "  docs/CHANGELOG.v0.1.0-v0.3.0.md: 0 matches",
        "rule 2 of .changelog-fixes.toml: (?<!`)draft\\.vX\\.Y\\.Z\\.<slug>\\.md",
        "  CHANGELOG.md: 0 matches",
        "  docs/CHANGELOG.v0.1.0-v0.3.0.md: 0 matches",
        "Released sections change only through an explicit revision, and a zero count does not prove a rule "
        "unused: it only says the rule matches nothing in these files today.",
    )


def test_the_dry_run_groups_matches_by_line_and_shows_multi_line_and_end_of_file_changes() -> None:
    """Two matches on one line make one change; a match across a newline shows both lines; an insertion at the end."""
    content = b"a a\nb\nc\nd\n"
    report = dry_run([("CHANGELOG.md", content)], (_rule("a", "A"), _rule("b\\nc", "bc"), _rule("\\Z", "end")))
    changes = [file.changes for count in report.rules for file in count.files]
    assert changes == [
        (LineChange(1, ("a a",), ("A A",)),),
        (LineChange(2, ("b", "c"), ("bc",)),),
        (LineChange(4, (), ("end",)),),
    ]


def test_the_dry_run_shows_the_line_a_removed_newline_joins_on_both_sides() -> None:
    """Removing a line's newline runs the line into the next, shown before and after; a deleted line has no after."""
    report = dry_run([("CHANGELOG.md", b"a\nb\nc\nd\n")], (_rule("a\\n", "a"), _rule("c\\n", ""), _rule("\\n", "")))
    assert [file.changes for count in report.rules for file in count.files] == [
        (LineChange(1, ("a", "b"), ("ab",)),),
        (LineChange(2, ("c",), ()),),
        (LineChange(1, ("ab", "d"), ("abd",)),),
    ]
    assert report.lines()[:6] == ("rule 1 of .changelog-fixes.toml: a\\n", "  CHANGELOG.md: 1 match", "    line 1:",
                                  "      - a", "      - b", "      + ab")


def test_the_dry_run_keeps_an_empty_match_at_the_end_of_an_unterminated_last_line_on_that_line() -> None:
    """`a|$` matches `a` and the end of `a`: two matches, one change to `xx`; after a final newline, a new line."""
    report = dry_run([("CHANGELOG.md", b"a"), ("CHANGELOG.v0.1.0.md", b"a\n")], (_rule("a|$", "x"),))
    assert [(file.matches, file.changes) for count in report.rules for file in count.files] == [
        (2, (LineChange(1, ("a",), ("xx",)),)),
        (3, (LineChange(1, ("a",), ("xx",)), LineChange(2, (), ("x",)))),
    ]
    assert report.lines()[1:5] == ("  CHANGELOG.md: 2 matches", "    line 1:", "      - a", "      + xx")


def test_the_dry_run_omits_a_line_whose_changes_cancel_out_and_fails_on_a_split_character() -> None:
    """A deletion and an insertion of the same byte leave the line as it was; a split character fails as in `apply`."""
    cancel = read_rules(b"[[rule]]\npattern = 'x(?=y)|(?<=(x))'\nreplace = '\\1'\n", path=RULES_FILE)
    report = dry_run([("CHANGELOG.md", b"xy\n")], cancel)
    assert [(file.matches, file.changes) for count in report.rules for file in count.files] == [(2, ())]
    with pytest.raises(ChangelogError, match=r"^rule 1 of \.changelog-fixes\.toml: its result is not UTF-8"):
        dry_run([("CHANGELOG.md", "café\n".encode())], (_rule("f.", "F"),))


# eof
