"""The level-two headings of generated and curated changelog files.

Step 3 of v0.14.0 changelog-management (design "Headings recognized in
generated files" and "Headings recognized in curated files"; requirement Q04
and Q09). Grammar only: the document parser skips fenced blocks, decodes the
heading line and adds the file and line to a `HeadingError`.

- A level-two heading is a line starting, after at most three spaces, with
  `##` and then a space, a tab or the end of the line; `##text` and `###` are
  none.
- A generated heading is released, `## [vX.Y.Z] - YYYY-MM-DD - <title>` or
  `## [vX.Y.Z] - <title>`, or unreleased, `## [vX.Y.Z-SNAPSHOT unreleased]
  <title>` or `## [vX.Y.Z unreleased] <title>`, which may end with a hyphen
  between two spaces and a 40-character hexadecimal hash; each form also
  without the `v`. The hash digits are `0-9`, `a-f` or `A-F`. The title is
  everything after the fixed part and may be empty, its leading space then
  optional. Any other level-two heading, an indented one included, is refused
  naming the forms.
- A curated heading names a version as `## X.Y.Z`, `## vX.Y.Z`, `## [X.Y.Z]`
  or `## [vX.Y.Z]`, after one or more spaces or tabs: the token complete, its
  bracket closed right after it, any free text after whitespace. A heading
  without an `N.N.N` digit sequence anywhere, such as `## Unreleased`, does
  not look versioned and names no version; one that looks versioned and fits
  no form is refused naming the four forms.

The version key is the numeric `X.Y.Z` triple; a version number has no
leading zero, and one longer than Python converts to an integer
(`sys.get_int_max_str_digits()`) is refused. One match per line, each
pattern linear in the line: the looks-versioned search starts only where a
digit run starts and never gives back the digits of a run.
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from enum import StrEnum

type VersionKey = tuple[int, int, int]

_NUMBER = r"(0|[1-9][0-9]*)"
_VERSION = rf"{_NUMBER}\.{_NUMBER}\.{_NUMBER}"
_LEVEL_TWO = re.compile(rb" {0,3}##(?:[ \t]|\r?\n|\Z)")
_RELEASED = re.compile(rf"## \[(v?){_VERSION}\] -(?: ([0-9]{{4}}-[0-9]{{2}}-[0-9]{{2}}) -)?(?: (.*))?")
_UNRELEASED = re.compile(rf"## \[(v?){_VERSION}(-SNAPSHOT)? unreleased\](?: (.*?))??(?: - ([0-9a-fA-F]{{40}}))?")
_CURATED = re.compile(rf"##[ \t]+(\[)?v?{_VERSION}(?(1)\])(?:[ \t].*)?")
_LOOKS_VERSIONED = re.compile(r"(?<![0-9])[0-9]++\.[0-9]++\.[0-9]")
_GENERATED_FORMS = ("not a generated changelog heading; a generated file accepts only, starting the line, "
                    "## [vX.Y.Z] - YYYY-MM-DD - <title>, ## [vX.Y.Z] - <title>, "
                    "## [vX.Y.Z-SNAPSHOT unreleased] <title> or ## [vX.Y.Z unreleased] <title>, each also without "
                    "the v, the unreleased ones optionally ending with ' - <40-character hash>'")
_CURATED_FORMS = ("looks versioned but fits none of the four curated forms, starting the line: "
                  "## X.Y.Z, ## vX.Y.Z, ## [X.Y.Z] or ## [vX.Y.Z], optionally followed by whitespace and free text")


class HeadingError(ValueError):
    """A level-two heading outside the accepted forms, or a version number too long to read: status 2.

    The grammar knows no file or line; the document parser adds them.
    """

    exit_code = 2


class SectionKind(StrEnum):
    """What a section's heading says about its version.

    `RELEASED` and `UNRELEASED` are the generated forms, kept byte for byte
    and rebuilt by the engine. `CURATED` is a curated heading naming a
    version, which the release history tells released or not; `NO_VERSION`
    is a curated heading naming none, such as `## Unreleased`, a boundary left
    out of every version check.
    """

    RELEASED = "released"
    UNRELEASED = "unreleased"
    CURATED = "curated"
    NO_VERSION = "no version"


@dataclass(frozen=True)
class GeneratedHeading:
    """The parts of a generated heading: kind, version key, `v` and suffix, title, hash and date."""

    kind: SectionKind
    key: VersionKey
    prefixed: bool
    snapshot: bool
    title: str
    hash: str | None = None
    date: str | None = None


@dataclass(frozen=True)
class CuratedHeading:
    """The version key a curated heading names, or `None` when it names none."""

    key: VersionKey | None


def is_level_two(line: bytes) -> bool:
    """Tell whether a raw line, terminator included, is a level-two heading, indented or not."""
    return _LEVEL_TWO.match(line) is not None


def looks_versioned(text: str) -> bool:
    """Tell whether the text holds an `N.N.N` digit sequence anywhere, in time linear in the text."""
    return _LOOKS_VERSIONED.search(text) is not None


def version_number(digits: str | bytes) -> int:
    """Read one version number of decimal digits, refusing more digits than Python converts to an integer.

    Raises:
        HeadingError: The number has more digits than `sys.get_int_max_str_digits()` allows.
    """
    try:
        return int(digits)
    except ValueError:
        limit = sys.get_int_max_str_digits()
        message = f"a version number of {len(digits)} digits is longer than the {limit} digits Python reads as a number"
        raise HeadingError(message) from None


def _key(match: re.Match[str]) -> VersionKey:
    """Read the version triple of a heading match, groups 2 to 4."""
    return version_number(match[2]), version_number(match[3]), version_number(match[4])


def parse_generated(line: str) -> GeneratedHeading:
    """Parse a generated heading, given without its line ending, or refuse it naming the forms."""
    released = _RELEASED.fullmatch(line)
    if released is not None:
        return GeneratedHeading(SectionKind.RELEASED, _key(released), prefixed=bool(released[1]), snapshot=False,
                                title=released[6] or "", date=released[5])
    unreleased = _UNRELEASED.fullmatch(line)
    if unreleased is not None:
        return GeneratedHeading(SectionKind.UNRELEASED, _key(unreleased), prefixed=bool(unreleased[1]),
                                snapshot=unreleased[5] is not None, title=unreleased[6] or "", hash=unreleased[7])
    raise HeadingError(_GENERATED_FORMS)


def parse_curated(line: str) -> CuratedHeading:
    """Parse a curated heading, given without its line ending: its version, none, or a refusal naming the forms."""
    match = _CURATED.fullmatch(line)
    if match is not None:
        return CuratedHeading(_key(match))
    if looks_versioned(line):
        raise HeadingError(_CURATED_FORMS)
    return CuratedHeading(None)


# eof
