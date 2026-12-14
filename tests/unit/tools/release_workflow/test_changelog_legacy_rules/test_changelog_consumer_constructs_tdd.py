r"""The synthetic constructs of the 32-rule consumer convert without refusal and give Perl's bytes.

Step 5 of v0.14.0 changelog-management (requirement Q18; design decisions Q19
and Q20). Synthetic `push` rules use each construct the requirement lists
for that consumer: a lookbehind, `\S`, `[\r\n]`, `\s*?`, a non-capturing
group, and `$1` and `\1` replacements with `\n`, in its three rule kinds: a
typo fix, an empty old release heading filled in, and backticks added around
an identifier. Their Perl results come from `perl_corpus.v1.json`, recorded
with the real Perl. Two expectations, kept apart:

- Equivalence: every construct with `$1`, never `\1`, alone and together in
  one consumer-shaped file with its comments, gives exactly Perl's bytes on
  non-ASCII changelog text.
- Intended difference (Q20): `qr/(beta)/` with `'"<\1>"'` on `beta`. Perl
  wrote `<`, the byte 0x01 and `>`; the converted rule `<\g<1>>` writes
  `<beta>`, and the conversion says so on the replacement's line. The test
  states both outputs, so the difference is expected, not tolerated.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import cast

import pytest

from tools.release_workflow.changelog.legacy_rules import convert
from tools.release_workflow.changelog.rules import RULES_FILE, apply, read_rules

_CASES = cast("list[dict[str, str]]", json.loads(
    (Path(__file__).parents[1] / "test_changelog_rules" / "perl_corpus.v1.json").read_text(encoding="utf-8"))["cases"])
_CONSUMER = [case for case in _CASES if case["name"].startswith("consumer-")]


def _case(name: str) -> dict[str, str]:
    """Return one recorded case by name."""
    return next(case for case in _CASES if case["name"] == name)


def _converted(rules: str, text: str) -> bytes:
    """Convert legacy rules written after the marker and apply them to a text."""
    conversion = convert(f"# PERL_CODE\n{rules}".encode())
    return apply(text.encode(), read_rules(conversion.toml, path=RULES_FILE))


def test_the_consumer_cases_cover_each_listed_construct_with_dollar_groups_only() -> None:
    r"""A lookbehind, `\S`, `[\r\n]`, `\s*?`, a non-capturing group and `$1` with `\n`; no `\1`."""
    rules = "".join(case["rules"] for case in _CONSUMER)
    for construct in ("(?<=", "\\S", "[\\r\\n]", "\\s*?", "(?:", "$1", "\\n\"'"):
        assert construct in rules, construct
    assert "\\1" not in rules


@pytest.mark.parametrize("case", _CONSUMER, ids=lambda case: case["name"])
def test_each_consumer_construct_gives_the_bytes_perl_printed(case: dict[str, str]) -> None:
    """Alone or together, the converted rules give Perl's recorded bytes on non-ASCII text."""
    assert _converted(case["rules"], case["input"]) == case["perl"].encode()


def test_the_consumer_shaped_file_converts_without_refusal_or_notice_and_keeps_its_comments() -> None:
    """Four rules, each under the comment written directly above it, and no behavior change to report."""
    conversion = convert(f"# PERL_CODE\n{_case('consumer-file')['rules']}".encode())
    assert conversion.notices == ()
    assert [rule.comments for rule in conversion.rules] == [
        ("# Typo fix: one space between words.",), ("# Fill in the empty old heading.",),
        ("# Backticks around the identifier.",), ("# One prefix for both spellings.",)]
    assert conversion.toml.decode().startswith(
        "# Typo fix: one space between words.\n[[rule]]\npattern = '(?<=\\S) {2,}(?=\\S)'\nreplace = ' '\n\n")


def test_the_backreference_conversion_differs_from_perl_exactly_as_intended() -> None:
    r"""Perl wrote U+0001 for `\1`; the converted rule writes the captured text, and the notice says so."""
    case = _case("backreference-octal")
    assert case["perl"] == "<\x01>"
    assert _converted(case["rules"], case["input"]) == b"<beta>"
    assert convert(f"# PERL_CODE\n{case['rules']}".encode()).notices == (
        ".changelog.fixes:3: behavior change: \\1 in the replacement becomes \\g<1>, the text group 1 captured; "
        "the legacy Perl runner wrote the control character U+0001 there instead",)


# eof
