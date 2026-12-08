"""Properties of archive range validation over generated range sets.

Step 1 of v0.14.0 changelog-management. Generated sets of disjoint archive
ranges, declared in reverse order below a `recent-from` above them all, load
and come back sorted by range, each with its file; adding one range that
shares a version with a declared one is refused as an overlap. Ranges are
drawn from distinct minor versions, so gaps of any size occur too.

Step 4 of v0.14.0 changelog-management: the overlap property draws 12
examples instead of 25. Each one writes and loads a configuration file, and
at 25 the test used 0.14 s of CPU under the full suite's load against the
0.1 s lifecycle budget (0.078 s in focus), so it failed the speed walk.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from tests.unit.tools.release_workflow.version_support import (
    project_identity,
    write_release_ini,
)
from tools.release_workflow.changelog.settings import ArchiveRange, settings_from
from tools.release_workflow.configuration import ConfigurationError, load_configuration
from tools.release_workflow.sources.model import VersionToken

if TYPE_CHECKING:
    from pathlib import Path

_POINTS = st.lists(st.integers(min_value=1, max_value=60), min_size=2, max_size=8, unique=True)


def _archive(first: int, last: int) -> str:
    """Declare the archive of `0.<first>.0` to `0.<last>.0` with its matching name and file."""
    low, high = f"0.{first}.0", f"0.{last}.0"
    return f"[changelog-archive:{low}-{high}]\nfrom = {low}\nto = {high}\nfile = docs/CHANGELOG.v{low}-v{high}.md\n"


def _ranges(points: list[int]) -> list[tuple[int, int]]:
    """Pair the sorted points into disjoint ranges: the first two, the next two, and so on."""
    ordered = sorted(points)
    return list(zip(ordered[0::2], ordered[1::2], strict=False))


def _ini(ranges: list[tuple[int, int]]) -> str:
    """Declare the ranges in reverse order below a recent root above every one."""
    top = max(last for _first, last in ranges) + 1
    return f"[changelog]\nrecent-from = 0.{top}.0\n" + "".join(_archive(first, last) for first, last in reversed(ranges))


def test_disjoint_ranges_round_trip_sorted(tmp_path: Path) -> None:
    """Whatever their order in the file, valid ranges come back sorted, each with its own file."""

    @settings(max_examples=25)
    @given(points=_POINTS)
    def check(points: list[int]) -> None:
        ranges = _ranges(points)
        write_release_ini(tmp_path, _ini(ranges))
        found = settings_from(load_configuration(project_identity(tmp_path)).sections)
        assert found.archives == tuple(
            ArchiveRange(VersionToken(0, first, 0), VersionToken(0, last, 0), f"docs/CHANGELOG.v0.{first}.0-v0.{last}.0.md") for first, last in ranges)

    check()


def test_any_overlap_is_refused(tmp_path: Path) -> None:
    """A range from a declared range's first version to one past its last always overlaps it."""

    @settings(max_examples=12)
    @given(points=_POINTS, pick=st.integers(min_value=0, max_value=3))
    def check(points: list[int], pick: int) -> None:
        ranges = _ranges(points)
        first, last = ranges[pick % len(ranges)]
        write_release_ini(tmp_path, _ini([*ranges, (first, last + 1)]))
        with pytest.raises(ConfigurationError, match="overlaps"):
            load_configuration(project_identity(tmp_path))

    check()


# eof
