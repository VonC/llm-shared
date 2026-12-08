r"""Replay of the Perl differential corpus: the converted rules and the built-ins give Perl's recorded bytes.

Step 5 of v0.14.0 changelog-management (design "Parity with dev_workflow on
frozen inputs", the differential corpus paragraph; design decisions Q19 and
Q20; requirement Q16). `perl_corpus.v1.json` was recorded by hand with
`changelog_perl_corpus.py` and the real Perl; it is read once per module:

- Each equivalence case, converted from its legacy rules, gives exactly the
  bytes Perl printed, and the built-ins give what the Perl template's three
  rules printed. `test_changelog_consumer_constructs_tdd.py` states the
  consumer cases and the intended `\1` difference on their own.
- The record must hold the current digest of `rules.py` and
  `legacy_rules.py`: a stale record is refused, so a change to either
  source asks for a new recording. A digest reads CRLF as LF, so a clean LF
  checkout and a clean CRLF checkout of one source agree.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import cast

import pytest

from tests.unit.tools.release_workflow.changelog_support import (
    CORPUS_SOURCES,
    source_digest,
)
from tools.release_workflow.changelog.legacy_rules import convert
from tools.release_workflow.changelog.rules import (
    BUILT_IN_RULES,
    RULES_FILE,
    apply,
    read_rules,
)

_ROOT = Path(__file__).resolve().parents[5]
_RECORD = cast("dict[str, object]", json.loads((Path(__file__).parent / "perl_corpus.v1.json").read_text(encoding="utf-8")))
_CASES = cast("list[dict[str, str]]", _RECORD["cases"])
_RERECORD = "rerun changelog_perl_corpus.py and commit the new perl_corpus.v1.json"


def _cases(kind: str) -> list[dict[str, str]]:
    """Return the recorded cases of one kind."""
    return [case for case in _CASES if case["kind"] == kind]


def _converted(case: dict[str, str]) -> bytes:
    """Convert a case's legacy rules and apply them to its input."""
    conversion = convert(f"# PERL_CODE\n{case['rules']}".encode())
    return apply(case["input"].encode(), read_rules(conversion.toml, path=RULES_FILE))


def _stale(record: dict[str, object], root: Path) -> list[str]:
    """Return the sources whose recorded digest differs from the current file, or that the record lacks."""
    recorded = cast("dict[str, str]", record["sources"])
    return [source for source in CORPUS_SOURCES if recorded.get(source) != source_digest((root / source).read_bytes())]


@pytest.mark.parametrize("case", _cases("equivalence"), ids=lambda case: case["name"])
def test_each_converted_rule_gives_the_bytes_perl_printed(case: dict[str, str]) -> None:
    """Every construct of the accepted subset, non-ASCII text included, matches Perl byte for byte."""
    assert _converted(case) == case["perl"].encode()


def test_the_built_ins_give_what_the_perl_template_printed() -> None:
    """Wrapped URLs, one trailing blank dropped and a star marker turned into a dash, as Perl did."""
    (case,) = _cases("built-in")
    assert apply(case["input"].encode(), BUILT_IN_RULES) == case["perl"].encode()


def test_the_record_lists_each_kind_once_per_name() -> None:
    """Equivalence cases, one built-in case and one backreference case, each name recorded once."""
    names = [case["name"] for case in _CASES]
    assert len(names) == len(set(names))
    assert {case["kind"] for case in _CASES} == {"equivalence", "built-in", "backreference"}


def test_the_record_holds_the_current_source_digests() -> None:
    """The recorded Perl results stand for the current runner and converter."""
    assert _stale(_RECORD, _ROOT) == [], _RERECORD


def test_a_record_with_another_digest_or_none_is_stale() -> None:
    """A changed source, or one the record does not name, asks for a new recording."""
    sources = dict(cast("dict[str, str]", _RECORD["sources"]))
    sources[CORPUS_SOURCES[0]] = "0" * 64
    del sources[CORPUS_SOURCES[1]]
    assert _stale({**_RECORD, "sources": sources}, _ROOT) == list(CORPUS_SOURCES)


def test_a_source_digest_reads_crlf_as_lf() -> None:
    """A clean LF checkout and a clean CRLF checkout of one source give one digest, another text another."""
    source = (_ROOT / CORPUS_SOURCES[0]).read_bytes().replace(b"\r\n", b"\n")
    assert source_digest(source) == source_digest(source.replace(b"\n", b"\r\n"))
    assert source_digest(source) != source_digest(source + b"\n")


# eof
