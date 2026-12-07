"""The level-two headings of generated and curated changelog files.

Step 3 of v0.14.0 changelog-management (design "Headings recognized in
generated files" and "Headings recognized in curated files"; requirement Q04
and Q09). A level-two heading starts, after at most three spaces, with `##`
and a space, a tab or the end of the line. Each released and unreleased
generated form parses, with and without `v`, with an empty title and with
the 40-character hash, its letters in either case; `## [v0.13.0] notes`, an
indented heading and every other level-two heading are refused naming the
forms, while `##text` and `###` are no level-two heading at all. Curated
`## X.Y.Z`, `## vX.Y.Z`, `## [X.Y.Z]` and `## [vX.Y.Z]` parse with free text
after whitespace; `## [0.0.25 notes` and `## 0.0.25x` fail naming the four
forms; `## Unreleased` names no version. A version number longer than Python
reads as a number is refused in both grammars, and a 20,000-digit run is
scanned for a version in linear time.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.changelog_support import (
    DIGIT_LIMIT,
    HASH,
    digit_limit,
)
from tools.release_workflow.changelog.headings import (
    CuratedHeading,
    GeneratedHeading,
    HeadingError,
    SectionKind,
    is_level_two,
    looks_versioned,
    parse_curated,
    parse_generated,
)

if TYPE_CHECKING:
    from collections.abc import Callable

_INVALID = 2
_RELEASED, _UNRELEASED = SectionKind.RELEASED, SectionKind.UNRELEASED
_KEY = (0, 14, 0)
_NEXT = (0, 15, 0)
_MIXED = "0123456789ABCDEF0123456789abcdefABCDEF01"
_LONG_RUN = "1" * 20_000


@pytest.mark.parametrize(("line", "heading"), [
    ("## [v0.14.0] - 2026-11-12 - Groundhog Shares the Stopwatch",
     GeneratedHeading(_RELEASED, _KEY, prefixed=True, snapshot=False, title="Groundhog Shares the Stopwatch",
                      date="2026-11-12")),
    ("## [0.14.0] - 2026-11-12 - T", GeneratedHeading(_RELEASED, _KEY, prefixed=False, snapshot=False, title="T",
                                                      date="2026-11-12")),
    ("## [v0.14.0] - T - with - hyphens", GeneratedHeading(_RELEASED, _KEY, prefixed=True, snapshot=False,
                                                           title="T - with - hyphens")),
    ("## [v0.14.0] - 2026-11-12", GeneratedHeading(_RELEASED, _KEY, prefixed=True, snapshot=False, title="2026-11-12")),
    ("## [v0.14.0] - ", GeneratedHeading(_RELEASED, _KEY, prefixed=True, snapshot=False, title="")),
    ("## [v0.14.0] -", GeneratedHeading(_RELEASED, _KEY, prefixed=True, snapshot=False, title="")),
    ("## [v0.14.0] - 2026-11-12 - ", GeneratedHeading(_RELEASED, _KEY, prefixed=True, snapshot=False, title="",
                                                      date="2026-11-12")),
    ("## [v0.14.0] - 2026-11-12 -", GeneratedHeading(_RELEASED, _KEY, prefixed=True, snapshot=False, title="",
                                                     date="2026-11-12")),
])
def test_released_forms_parse(line: str, heading: GeneratedHeading) -> None:
    """Dated and undated, with or without `v`; the title is everything after the fixed part."""
    assert parse_generated(line) == heading


@pytest.mark.parametrize(("line", "heading"), [
    ("## [v0.15.0-SNAPSHOT unreleased] Next Steps",
     GeneratedHeading(_UNRELEASED, _NEXT, prefixed=True, snapshot=True, title="Next Steps")),
    ("## [v0.15.0 unreleased] Next Steps", GeneratedHeading(_UNRELEASED, _NEXT, prefixed=True, snapshot=False,
                                                            title="Next Steps")),
    ("## [0.15.0-SNAPSHOT unreleased] T", GeneratedHeading(_UNRELEASED, _NEXT, prefixed=False, snapshot=True, title="T")),
    ("## [v0.15.0-SNAPSHOT unreleased]", GeneratedHeading(_UNRELEASED, _NEXT, prefixed=True, snapshot=True, title="")),
    ("## [v0.15.0-SNAPSHOT unreleased] ", GeneratedHeading(_UNRELEASED, _NEXT, prefixed=True, snapshot=True, title="")),
    (f"## [v0.15.0-SNAPSHOT unreleased] Next - {HASH}",
     GeneratedHeading(_UNRELEASED, _NEXT, prefixed=True, snapshot=True, title="Next", hash=HASH)),
    (f"## [v0.15.0 unreleased] - {HASH}", GeneratedHeading(_UNRELEASED, _NEXT, prefixed=True, snapshot=False, title="",
                                                           hash=HASH)),
    (f"## [v0.15.0 unreleased]  - {HASH}", GeneratedHeading(_UNRELEASED, _NEXT, prefixed=True, snapshot=False, title="",
                                                            hash=HASH)),
    (f"## [v0.15.0 unreleased] T - {HASH[:39]}", GeneratedHeading(_UNRELEASED, _NEXT, prefixed=True, snapshot=False,
                                                                  title=f"T - {HASH[:39]}")),
    (f"## [v0.15.0 unreleased] Next - {_MIXED}", GeneratedHeading(_UNRELEASED, _NEXT, prefixed=True, snapshot=False,
                                                                  title="Next", hash=_MIXED)),
    (f"## [v0.15.0 unreleased] T - {_MIXED.upper()}", GeneratedHeading(_UNRELEASED, _NEXT, prefixed=True,
                                                                       snapshot=False, title="T", hash=_MIXED.upper())),
])
def test_unreleased_forms_parse(line: str, heading: GeneratedHeading) -> None:
    """Snapshot or stable, an optional title, and an optional trailing hexadecimal hash of 40 characters."""
    assert parse_generated(line) == heading


@pytest.mark.parametrize(("parse", "line"), [
    (parse_generated, "## [v{n}.0.0] - T"),
    (parse_generated, "## [0.{n}.0-SNAPSHOT unreleased] T"),
    (parse_curated, "## {n}.0.0"),
    (parse_curated, "## [v0.0.{n}] notes"),
])
def test_a_version_number_too_long_to_read_is_refused(parse: Callable[[str], object], line: str) -> None:
    """The heading fits its form, but Python reads no number of more digits than its limit: status 2."""
    with digit_limit() as digits, pytest.raises(HeadingError) as caught:
        parse(line.format(n=digits))
    assert str(caught.value) == (f"a version number of {DIGIT_LIMIT + 1} digits is longer than the {DIGIT_LIMIT} "
                                 "digits Python reads as a number")
    assert caught.value.exit_code == _INVALID


@pytest.mark.parametrize("line", [
    "## [v0.13.0] notes",
    "  ## [v0.13.0] - T",
    "## [v0.13.0]",
    "## [v0.13.0] -T",
    "## v0.13.0 - T",
    "## [v0.13] - T",
    "## [v01.13.0] - T",
    "## [v0.13.0-SNAPSHOT] - T",
    "## [v0.15.0-SNAPSHOT unreleased]x",
    "##  [v0.13.0] - T",
    "## Unreleased",
    "##",
])
def test_other_level_two_headings_are_refused_naming_the_forms(line: str) -> None:
    """Every accepted form is listed in the refusal, with status 2."""
    with pytest.raises(HeadingError) as caught:
        parse_generated(line)
    message = str(caught.value)
    for form in ("## [vX.Y.Z] - YYYY-MM-DD - <title>", "## [vX.Y.Z] - <title>",
                 "## [vX.Y.Z-SNAPSHOT unreleased] <title>", "## [vX.Y.Z unreleased] <title>", "40-character hash"):
        assert form in message
    assert caught.value.exit_code == _INVALID


@pytest.mark.parametrize(("line", "expected"), [
    (b"## x\n", True), (b"##\n", True), (b"##", True), (b"##\tx", True), (b"##\r\n", True), (b"   ## x", True),
    (b"    ## x", False), (b"##text", False), (b"### x", False), (b"# x", False), (b"\t## x", False), (b"##\rx", False),
])
def test_level_two_headings_are_recognized(line: bytes, *, expected: bool) -> None:
    """At most three spaces, `##`, then a space, a tab or the end of the line."""
    assert is_level_two(line) is expected


@pytest.mark.parametrize(("line", "key"), [
    ("## 0.0.24", (0, 0, 24)),
    ("## v0.0.24", (0, 0, 24)),
    ("## [0.0.24]", (0, 0, 24)),
    ("## [v0.0.24]", (0, 0, 24)),
    ("## 0.0.24 - 2024-05-01", (0, 0, 24)),
    ("## [v0.0.24] notes", (0, 0, 24)),
    ("## [v0.0.24]\tnotes", (0, 0, 24)),
    ("##\t0.0.24", (0, 0, 24)),
    ("## [v0.14.0] - 2026-11-12 - Groundhog", (0, 14, 0)),
])
def test_curated_forms_name_their_version(line: str, key: tuple[int, int, int]) -> None:
    """The four forms, with free text after whitespace."""
    assert parse_curated(line) == CuratedHeading(key)


@pytest.mark.parametrize("line", ["## Unreleased", "## Notes", "##", "## Version 1.2", f"## {_LONG_RUN}",
                                  f"## {_LONG_RUN}.{_LONG_RUN}"])
def test_a_curated_heading_that_does_not_look_versioned_names_no_version(line: str) -> None:
    """A plain section boundary, left out of every version check."""
    assert parse_curated(line) == CuratedHeading(None)


@pytest.mark.parametrize("line", [
    "## [0.0.25 notes", "## 0.0.25x", "## [0.0.25]x", "## 0.0.25]", "## 0.0.25-SNAPSHOT", "## Release 0.0.25",
    "  ## 0.0.25", "## 0.01.25", "## 1.2.3.4", f"## {_LONG_RUN} notes 1.2.3",
])
def test_a_versioned_looking_curated_heading_outside_the_forms_fails(line: str) -> None:
    """The refusal names the four forms."""
    with pytest.raises(HeadingError) as caught:
        parse_curated(line)
    assert "## X.Y.Z, ## vX.Y.Z, ## [X.Y.Z] or ## [vX.Y.Z]" in str(caught.value)


@pytest.mark.parametrize(("text", "expected"), [
    ("## 0.0.25", True), ("## a 10.200.3000 b", True), ("## 1.2", False), ("## Unreleased", False), ("x12.3.4", True),
    (_LONG_RUN, False), (f"{_LONG_RUN}.{_LONG_RUN}", False), (f"{_LONG_RUN} then 1.2.3", True),
    (f"{_LONG_RUN}.{_LONG_RUN}.7", True),
])
def test_looks_versioned_finds_a_digit_triple_anywhere(text: str, *, expected: bool) -> None:
    """`N.N.N` anywhere in the text; 20,000-digit runs stay inside the per-test time budget, as a linear scan does."""
    assert looks_versioned(text) is expected


# eof
