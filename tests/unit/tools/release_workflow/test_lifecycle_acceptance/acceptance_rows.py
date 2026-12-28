"""Tie each acceptance test to the rows of the design's table it proves.

Step 14 of v0.14.0 build-release-lifecycle. A row is cited by the beginning of
its scenario, long enough to name one row only: `rows` marks a test, and `case`
makes one parameter set of a table of cases. `NATIVE` names the native check that
proves a row no engine command can answer: what a console, a batch file, a
signing program or a missing tooling does. The matrix test reads both, and
refuses a row of the design that has neither.
"""

from __future__ import annotations

import re
from types import MappingProxyType
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

    from _pytest.mark import ParameterSet

_WIDTH = 60


def rows[Test: Callable[..., None]](*scenarios: str) -> Callable[[Test], Test]:
    """Mark a test with the rows it proves; the matrix reads them in the source."""
    assert scenarios

    def mark(test: Test) -> Test:
        return test

    return mark


def case(scenario: str, *values: object) -> ParameterSet:
    """Return the parameters of one row, whose scenario names the case."""
    return pytest.param(*values, id=re.sub(r"[^A-Za-z0-9.]+", "-", scenario).strip("-")[:_WIDTH])


NATIVE: Mapping[str, str] = MappingProxyType({
    # The build that stops before, or after, an engine command.
    "Representative consuming gate": "release-gate",
    "`b`, green gate, `post` fails": "launcher-post-status",
    "`b`, gate returns 2, `post` fails with 1": "launcher-post-status",
    "`b`, gate returns 2, the launcher cannot run `post`": "post-unavailable",
    "`pre` fails in preflight": "build-owner",
    "Direct `build.bat rel` interrupted at its prompt": "release-interrupted",
    # The launchers and their aliases.
    "`br` and `brel`": "typed-aliases",
    "`b` from a project subfolder": "typed-aliases",
    "`b` outside any worktree": "typed-aliases",
    "`b` at a worktree root without `build.bat`": "alias-root-channel",
    '`b -k "x y"` through the alias': "typed-aliases",
    "A later `b` in the same console after `b snap`": "typed-aliases",
    # No engine runs without its tooling.
    "Missing tooling, `build.bat -k x rel`": "missing-tooling",
    "Missing tooling, direct `build.bat` |": "missing-tooling",
    "Missing tooling, direct `build.bat`, gate status 4": "missing-tooling",
    "Missing tooling, direct `build.bat rel`": "missing-tooling",
    # What a batch file reads back.
    "Handoff with a title holding `%PATH%`": "batch-title",
    # Git's own part of a fetch.
    "A fetch whose remote configures `tagOpt = --tags`": "tooling-fetch",
})


# eof
