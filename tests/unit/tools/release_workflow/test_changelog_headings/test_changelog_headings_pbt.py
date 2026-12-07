"""Properties of the generated heading grammar.

Step 3 of v0.14.0 changelog-management. Every generated form written from a
random version, title, date and hash (its letters in either case), with or
without `v`, parses back to the same parts. Titles hold no digit and no
hexadecimal letter, so a title can neither read as a date nor end as a hash.
"""

from __future__ import annotations

from datetime import date

from hypothesis import given, settings
from hypothesis import strategies as st

from tools.release_workflow.changelog.headings import (
    GeneratedHeading,
    SectionKind,
    parse_generated,
)

_NUMBER = st.integers(min_value=0, max_value=999)
_KEY = st.tuples(_NUMBER, _NUMBER, _NUMBER)
_TITLE = st.text(alphabet="ghijklmnopqrstuvwxyzGHIJ -_.!'é", max_size=24)
_HASH = st.text(alphabet="0123456789abcdefABCDEF", min_size=40, max_size=40)
_DATE = st.dates(min_value=date(1000, 1, 1)).map(date.isoformat)


def _version(key: tuple[int, int, int], *, prefixed: bool) -> str:
    """Spell the key as a heading does, with or without `v`."""
    return ("v" if prefixed else "") + ".".join(str(part) for part in key)


@settings(max_examples=25)
@given(key=_KEY, prefixed=st.booleans(), title=_TITLE, stamp=st.none() | _DATE)
def test_released_headings_parse_back(key: tuple[int, int, int], *, prefixed: bool, title: str, stamp: str | None) -> None:
    """`## [vX.Y.Z] - YYYY-MM-DD - <title>` and `## [vX.Y.Z] - <title>`."""
    dated = "" if stamp is None else f" - {stamp}"
    line = f"## [{_version(key, prefixed=prefixed)}]{dated} - {title}"
    assert parse_generated(line) == GeneratedHeading(SectionKind.RELEASED, key, prefixed=prefixed, snapshot=False,
                                                     title=title, date=stamp)


@settings(max_examples=25)
@given(key=_KEY, prefixed=st.booleans(), snapshot=st.booleans(), title=_TITLE, commit=st.none() | _HASH)
def test_unreleased_headings_parse_back(key: tuple[int, int, int], *, prefixed: bool, snapshot: bool, title: str,
                                        commit: str | None) -> None:
    """`## [vX.Y.Z-SNAPSHOT unreleased] <title>` and `## [vX.Y.Z unreleased] <title>`, hash or not."""
    suffix = "" if commit is None else f" - {commit}"
    line = f"## [{_version(key, prefixed=prefixed)}{'-SNAPSHOT' if snapshot else ''} unreleased] {title}{suffix}"
    assert parse_generated(line) == GeneratedHeading(SectionKind.UNRELEASED, key, prefixed=prefixed, snapshot=snapshot,
                                                     title=title, hash=commit)


# eof
