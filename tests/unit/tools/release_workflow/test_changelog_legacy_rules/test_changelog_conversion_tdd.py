r"""Conversion of replacements, comments carried to the TOML, the TOML writer and the transition reader.

Step 5 of v0.14.0 changelog-management (design "Conversion from
.changelog.fixes" and "The transition reader for brel"; design decisions Q19
to Q21; requirement Q14, Q15 and Q20):

- `'"<\1>"'` and `'"<$1>"'` both become `<\g<1>>`, only the first with a
  notice; `v1\.2 => version 1.2` matches a literal dot, with a notice.
- A replacement keeps only what Perl reads the same: every other `$`, an
  `@` before a name, `'`, `+` or `-`, `$0`, a group number with a leading 0,
  `$N` before a subscript and the escapes outside the list are refused.
- The comments directly above a rule stay with it, a `# cSpell:` comment
  copied literally; `# PERL_CODE`, the comments above it and the comments
  cut off by a blank line are dropped; the TOML reads back as the rules, or
  nothing is written.
- llm-shared's `.changelog.fixes` and the starter template convert, the
  starter's lines 15 and 21 with their notices.
- The transition reader: only the legacy file read in memory with a notice
  and no file written; both files, the TOML read with a one-line notice.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from tools.release_workflow.changelog.legacy_rules import (
    LEGACY_FILE,
    LegacyRule,
    RulesSource,
    convert,
    convert_replacement,
    release_rules,
    rules_source,
    write_toml,
)
from tools.release_workflow.changelog.rules import RULES_FILE, apply, read_rules
from tools.release_workflow.changelog.text import ChangelogError

_ROOT = Path(__file__).resolve().parents[5]
_ROOT_FILES = (".changelog.fixes", "tools/dev_workflow/templates/.changelog.tpl.fixes")
_NOTICE_1 = ("behavior change: \\1 in the replacement becomes \\g<1>, the text group 1 captured; the legacy Perl "
             "runner wrote the control character U+0001 there instead")
_PERL = """# A legacy file.

# PERL_CODE
# Wrap the identifier.
    # cSpell: disable-next-line
push @patterns, qr/(updte)/;
# between the two lines: dropped
push @replacements, '"<$1>"';

# cut off by the blank line below

# Octal in Perl.
push @patterns, qr/(beta)/i;
push @replacements, '"<\\1>"';
"""


def test_dollar_and_backslash_groups_both_become_g_groups_only_the_backslash_with_a_notice() -> None:
    """The comments directly above each pattern line stay; the others are dropped."""
    conversion = convert(_PERL.encode())
    assert conversion.toml.decode() == (
        "# Wrap the identifier.\n    # cSpell: disable-next-line\n[[rule]]\npattern = '(updte)'\nreplace = '<\\g<1>>'\n"
        "\n# Octal in Perl.\n[[rule]]\npattern = '(?i)(beta)'\nreplace = '<\\g<1>>'\n")
    assert conversion.notices == (f".changelog.fixes:14: {_NOTICE_1}",)
    rules = read_rules(conversion.toml, path=RULES_FILE)
    assert apply(b"updte BETA", rules) == b"<updte> <BETA>"


def test_an_arrow_line_converts_to_what_it_says_with_a_notice() -> None:
    r"""`v1\.2 => version 1.2` matches a literal dot only, where legacy quoting matched something else."""
    conversion = convert(b"# Name the version.\nv1\\.2 => version 1.2\n")
    assert conversion.toml == b"# Name the version.\n[[rule]]\npattern = 'v1\\.2'\nreplace = 'version 1.2'\n"
    assert conversion.notices == (".changelog.fixes:2: behavior change: 'v1\\.2 => version 1.2' now does what it says, "
                                  "the regex v1\\.2 replaced by version 1.2; the legacy script quoted both sides and "
                                  "doubled their backslashes, so its Perl rule matched something else",)
    assert apply(b"v1.2 v132", read_rules(conversion.toml, path=RULES_FILE)) == b"version 1.2 v132"


@pytest.mark.parametrize(("source", "expected"), [
    ("<$1> and ${2}", "<\\g<1>> and \\g<2>"),
    ("${1}[0] ${1}{a} ${1}->[0] $1->x $1's $1::a $10", "\\g<1>[0] \\g<1>{a} \\g<1>->[0] \\g<1>->x \\g<1>'s \\g<1>::a \\g<10>"),
    ('a\\n\\t\\\\\\"\\$\\@b', 'a\\n\\t\\\\"$@b'),
    ("a @ b, x@.y, end@", "a @ b, x@.y, end@"),
])
def test_a_replacement_keeps_what_perl_reads_the_same(source: str, expected: str) -> None:
    """Groups, braced groups before a subscript, the listed escapes and an `@` Perl does not interpolate."""
    assert convert_replacement(source, line=4) == (expected, ())


def test_each_backslash_group_gets_its_own_notice() -> None:
    r"""`\1` and `\7` convert, each named; Perl wrote U+0001 and U+0007."""
    converted, notices = convert_replacement("\\1-\\7", line=4)
    assert converted == "\\g<1>-\\g<7>"
    assert [notice.split(": ", 2)[1] for notice in notices] == ["behavior change", "behavior change"]
    assert "U+0007" in notices[1]


@pytest.mark.parametrize(("source", "message"), [
    ("\\8", 'the escape \\8 in the replacement does not convert; use $N for a group, \\n, \\t, \\\\, \\", \\$ or \\@'),
    ("\\12", "the escape \\12 in the replacement does not convert"),
    ("\\0", "the escape \\0 in the replacement does not convert"),
    ("\\r", "the escape \\r in the replacement does not convert"),
    ("a\\", "a lone backslash in the replacement does not convert"),
    ('a"b', 'an unescaped " ends the Perl string; the replacement is one string'),
    ("$0", "$0 in the replacement is Perl's program name, not a group"),
    ("${0}", "$0 in the replacement is Perl's program name, not a group"),
    ("$01", "$01 in the replacement is no group for Perl; write the group number without a leading 0"),
    ("${01}", "${01} in the replacement is no group for Perl"),
    ("$1[0]", "$1[ in the replacement is an element Perl looks up, not group 1; write ${1}[ to keep the text after the group"),
    ("$1{a}", "$1{ in the replacement is an element Perl looks up, not group 1; write ${1}{"),
    ("$12->[0]", "$12->[ in the replacement is an element Perl looks up, not group 12; write ${12}->["),
    ("$1->{a}", "$1->{ in the replacement is an element Perl looks up"),
    ("a$)b", "a $ Perl would interpolate (write \\$) in the replacement"),
    ("a$|b", "a $ Perl would interpolate (write \\$) in the replacement"),
    ("a$", "a $ Perl would interpolate (write \\$) in the replacement"),
    ("$x", "a $ Perl would interpolate (write \\$) in the replacement"),
    ("@x", "an @ Perl would interpolate (write \\@) in the replacement"),
    ("a@-b", "an @ Perl would interpolate (write \\@) in the replacement"),
    ("a@+b", "an @ Perl would interpolate (write \\@) in the replacement"),
    ("a@'b", "an @ Perl would interpolate (write \\@) in the replacement"),
])
def test_a_replacement_perl_reads_otherwise_is_refused_naming_the_line(source: str, message: str) -> None:
    """Perl interpolates every other `$`, these `@` forms and a `$N` before a subscript; the rest are no group."""
    with pytest.raises(ChangelogError) as caught:
        convert_replacement(source, line=4)
    assert str(caught.value).startswith(f".changelog.fixes:4: {message}")


def test_the_toml_writer_uses_basic_strings_for_quotes_and_control_characters() -> None:
    """A `'` or a control character makes a basic string with TOML escapes; the rest stay literal."""
    rules = [LegacyRule(1, "it's\\.\t\x7f\"\x01", "x", (), ()), LegacyRule(2, "a", "it's", (), ())]
    assert write_toml(rules).decode().splitlines() == [
        "[[rule]]", "pattern = \"it's\\\\.\\t\\u007f\\\"\\u0001\"", "replace = 'x'", "",
        "[[rule]]", "pattern = 'a'", "replace = \"it's\""]


def test_a_comment_toml_cannot_hold_stops_the_conversion_before_anything_is_written() -> None:
    """A control character in a carried comment would not read back, so the conversion fails."""
    with pytest.raises(ChangelogError, match=r"^the converted rules do not read back as the same TOML rules, so nothing is written$"):
        convert(b"# PERL_CODE\n# bell \x07\npush @patterns, qr/a/;\npush @replacements, '\"b\"';\n")


@pytest.mark.parametrize(("source", "rules", "notice_lines"), [(_ROOT_FILES[0], 2, ()), (_ROOT_FILES[1], 3, (15, 21))])
def test_llm_shared_fixes_and_the_starter_template_convert(source: str, rules: int, notice_lines: tuple[int, ...]) -> None:
    r"""The project's own file and the template its consumers copied, the template's `\1` lines with notices."""
    conversion = convert((_ROOT / source).read_bytes(), path=source)
    assert len(conversion.rules) == rules
    assert conversion.notices == tuple(f"{source}:{line}: {_NOTICE_1}" for line in notice_lines)


def test_the_transition_reader_converts_a_lone_legacy_file_in_memory_and_writes_nothing(tmp_path: Path) -> None:
    """The rules are named after the legacy file; the notices say what the next /prepare-release does."""
    (tmp_path / LEGACY_FILE).write_bytes(_PERL.encode())
    source = release_rules(tmp_path)
    assert sorted(path.name for path in tmp_path.iterdir()) == [LEGACY_FILE]
    assert source.path == LEGACY_FILE
    assert [rule.name for rule in source.rules] == ["rule 1 of .changelog.fixes", "rule 2 of .changelog.fixes"]
    assert source.notices == (".changelog.fixes was read in memory and no file was written; the next /prepare-release "
                              "converts it to .changelog-fixes.toml", f".changelog.fixes:14: {_NOTICE_1}")


def test_the_transition_reader_prefers_the_rules_file_with_a_notice_for_the_legacy_one(tmp_path: Path) -> None:
    """With both files the TOML is read and the legacy file named as ignored; with the TOML alone, no notice."""
    toml = b"[[rule]]\npattern = 'a'\nreplace = 'b'\n"
    (tmp_path / RULES_FILE).write_bytes(toml)
    assert release_rules(tmp_path) == RulesSource(RULES_FILE, read_rules(toml, path=RULES_FILE), ())
    (tmp_path / LEGACY_FILE).write_bytes(b"not even a rule\n")
    assert release_rules(tmp_path).notices == (
        ".changelog.fixes is ignored, since .changelog-fixes.toml holds the fix rules; it can be deleted",)


def test_the_transition_reader_without_either_file_has_no_rule_and_fails_on_a_bad_one() -> None:
    """No file, no rule; an invalid rules file or a legacy file that does not convert fails."""
    assert rules_source(None, None) == RulesSource(None, (), ())
    with pytest.raises(ChangelogError, match=r"^rule 1 of \.changelog-fixes\.toml: the pattern is empty"):
        rules_source(b"[[rule]]\npattern = ''\nreplace = ''\n", None)
    with pytest.raises(ChangelogError, match=r"^\.changelog\.fixes:1: without a # PERL_CODE line"):
        rules_source(None, b"not a rule\n")


# eof
