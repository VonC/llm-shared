"""Replay of the recorded membership check: git-cliff renders exactly the selector's commits, in any accepted order.

Step 12 of v0.14.0 changelog-management (design "Testing approach under the
process-free policy", the recorded membership check of the full argument
vector). `changelog_parity_recorder.py` rendered, with the pinned binary,
each range of the membership fixture's release history with a project
configuration made from the shipped default, writing one commit ID per entry,
once with the default ordering and once with each accepted ordering key:

- Fixture: snapshot markers on both sides of the HEAD range's baseline, an
  unvalidated engine release the selector left out, a merged branch, and a
  configuration setting the four tag keys; each range's commit count is the
  selector's.
- Membership: after the configuration's commit-group and skip policy (an
  unconventional commit is filtered, then the first parser matching the
  message decides), each recording's commit IDs equal the range's `git log`
  IDs with multiplicity, a count per commit rather than a set, for the
  default and each ordering key. `test_duplicated_entry_fails`: an output
  with one entry repeated has the range's set and still fails, naming the
  commit.
- Order: checked apart, each recording against the default's; on this
  fixture only `sort_commits` changes it, to newest first.
- Arguments: replayed through the renderer and the fake starter, each render
  requests exactly the recorded argument vector over the recorded
  configuration's bytes.
"""

from __future__ import annotations

import re
import tomllib
from collections import Counter
from typing import TYPE_CHECKING, Any

import pytest

from tests.unit.tools.release_workflow.changelog_cliff_fake import (
    FakeStarter,
    Run,
)
from tests.unit.tools.release_workflow.changelog_parity_support import (
    RECORDED,
    MembershipRange,
    MembershipRun,
    load_index,
    placeholders,
)
from tools.release_workflow.changelog.cliff_config import (
    private_copy,
    select_and_validate,
)
from tools.release_workflow.changelog.render import Renderer, RenderRequest

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence
    from pathlib import Path

_MEMBERSHIP = load_index()["membership"]
_RANGES = {span["name"]: span for span in _MEMBERSHIP["ranges"]}
_ORDERINGS = ("default", "topo_order", "topo_order_commits", "sort_commits")
_CONVENTIONAL = re.compile(r"[a-z]+(\([^)]*\))?!?: \S")
_PIN = "2.14.2"


def _read(relative: str) -> bytes:
    """Read one recorded file."""
    return (RECORDED / relative).read_bytes()


def _ids(run: MembershipRun) -> list[str]:
    """Return the commit IDs a render wrote, one per entry, in its order."""
    return [line.removeprefix("- ") for line in _read(run["output"]).decode().splitlines() if line.startswith("- ")]


def _configuration(run: MembershipRun) -> dict[str, Any]:
    """Parse the project configuration a render used."""
    return tomllib.loads(_read(run["configuration"]).decode())


def _runs(*, ordering: str | None = None, span: str | None = None) -> list[MembershipRun]:
    """Return the recorded renders of one ordering, of one range, or both, in recording order."""
    return [run for run in _MEMBERSHIP["runs"] if ordering in {None, run["ordering"]} and span in {None, run["range"]}]


def _skipped(subject: str, parsers: Sequence[Mapping[str, object]]) -> bool:
    """Apply the commit-group policy to one subject: filtered when unconventional, else as the first matching parser says."""
    if not _CONVENTIONAL.match(subject):
        return True
    for parser in parsers:
        pattern = parser.get("message")
        if isinstance(pattern, str) and re.search(pattern, subject):
            return parser.get("skip") is True
    return False


def _expected(span: MembershipRange, configuration: Mapping[str, Any]) -> list[str]:
    """Return the range's `git log` IDs the commit-group policy keeps."""
    parsers = configuration["git"]["commit_parsers"]
    return [commit for commit, subject in span["commits"] if not _skipped(subject, parsers)]


def membership_errors(rendered: Sequence[str], expected: Sequence[str]) -> list[str]:
    """Compare commit IDs as a count per commit, naming each commit rendered another number of times than expected."""
    have, want = Counter(rendered), Counter(expected)
    return [f"{commit} rendered {have[commit]} times, expected {want[commit]}" for commit in sorted(have.keys() | want.keys())
            if have[commit] != want[commit]]


def test_the_fixture_has_markers_around_the_baseline_an_unvalidated_release_and_a_merge() -> None:
    """The HEAD range starts at `v0.2.0`, holds one marker and the left-out `v0.2.1`; `v0.2.0`'s holds a marker and a merge."""
    commits = {tag["name"]: tag["commit"] for tag in _MEMBERSHIP["tags"]}
    head, release = _RANGES["head"], _RANGES["v0.2.0"]
    assert _MEMBERSHIP["excluded"] == ["v0.2.1"]
    assert head["baseline"] == commits["v0.2.0"]
    assert {commits["v0.3.0-SNAPSHOT"], commits["v0.2.1"]} <= {commit for commit, _subject in head["commits"]}
    assert commits["v0.2.0-SNAPSHOT"] in {commit for commit, _subject in release["commits"]}
    assert any(subject.startswith("Merge branch") for _commit, subject in release["commits"])
    assert [(span["name"], span["count"]) for span in _MEMBERSHIP["ranges"]] == [
        (span["name"], len(span["commits"])) for span in _MEMBERSHIP["ranges"]]
    assert {"tag_pattern", "skip_tags", "ignore_tags", "count_tags"} <= _configuration(_runs()[0])["git"].keys()


def test_the_group_policy_skips_the_wip_dependency_release_unconventional_and_merge_commits() -> None:
    """Across the ranges, the shipped skips and the unconventional filter leave out exactly these six commits."""
    parsers = _configuration(_runs()[0])["git"]["commit_parsers"]
    skipped = {subject for span in _MEMBERSHIP["ranges"] for _commit, subject in span["commits"] if _skipped(subject, parsers)}
    assert skipped == {"wip: half done", "chore(deps): bump the tool", "chore(release): prepare for v0.2.0",
                       "chore(release): set new version", "this commit is not conventional", "Merge branch 'topic'"}


@pytest.mark.parametrize("run", _runs(), ids=lambda run: f"{run['range']}-{run['ordering']}")
def test_each_render_holds_each_kept_commit_of_its_range_exactly_once(run: MembershipRun) -> None:
    """The rendered IDs equal the range's kept IDs, counted per commit, whatever the ordering."""
    assert membership_errors(_ids(run), _expected(_RANGES[run["range"]], _configuration(run))) == []


def test_duplicated_entry_fails() -> None:
    """One entry repeated keeps the range's set of IDs, yet the count per commit fails and names it."""
    run = _runs(ordering="default", span="head")[0]
    rendered = _ids(run)
    repeated = [*rendered, rendered[0]]
    expected = _expected(_RANGES["head"], _configuration(run))
    assert set(repeated) == set(expected)
    assert membership_errors(repeated, expected) == [f"{rendered[0]} rendered 2 times, expected 1"]


@pytest.mark.parametrize("span", list(_RANGES))
def test_only_sort_commits_changes_the_order_on_this_fixture(span: str) -> None:
    """`topo_order` and `topo_order_commits` keep the default's order; `sort_commits = "newest"` reverses it."""
    orders = {run["ordering"]: _ids(run) for run in _runs(span=span)}
    assert tuple(orders) == _ORDERINGS
    assert {ordering for ordering, ids in orders.items() if ids != orders["default"]} == {"sort_commits"}
    assert orders["sort_commits"] == orders["default"][::-1]


@pytest.mark.parametrize("ordering", _ORDERINGS)
def test_each_render_requests_the_recorded_argument_vector(ordering: str, tmp_path: Path) -> None:
    """The renderer asks for each range with the recorded arguments, over the recorded configuration's bytes."""
    runs = _runs(ordering=ordering)
    configuration = _read(runs[0]["configuration"])
    (tmp_path / "cliff.toml").write_bytes(configuration)
    config = select_and_validate(tmp_path, pin=_PIN)
    starter = FakeStarter([Run(_read(run["output"])) for run in runs])
    with private_copy(config) as copy:
        renderer = Renderer(starter, starter.preflight(), copy, {}, root=tmp_path, config=config)
        try:
            for run in runs:
                span = _RANGES[run["range"]]
                renderer.render(RenderRequest(span["range"], span["baseline"], span["target"], span["count"]))
        finally:
            renderer.close()
    assert [placeholders(request.arguments) for request in starter.requests] == [tuple(run["arguments"]) for run in runs]
    assert starter.configs == [configuration] * len(runs)


# eof
