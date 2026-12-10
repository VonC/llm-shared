"""The release history and the version reservation, over the shared selector.

Step 1 of v0.14.0 changelog-management (design "Release history from the
shared selector"; plan decision Q13). On every selector fixture of
`test_release_ranges_tdd.py`, the history agrees with `select_range` run
against the repository simulation: the HEAD selection first, then each
eligible release reachable from HEAD, newest first, with its range, count
and predecessor; the first selection that fails makes the history fail with
the same message. The long mixed history keeps its tag mix over 30 commits,
the snapshot on `c15`, instead of the selector test's 99: the history runs
the selector once per release and the reference once more, so 99 commits
went over the CPU budget (Step 10 of changelog-management). Snapshot markers
never appear; unvalidated engine releases are returned as excluded data with
the selector's warnings. New fixtures: a
chain `v1.0.0`, `v1.1.0`, `v1.2.0`; a tagged merge of the parallel `v1.0.0`
and `v1.1.0` by `v1.2.0`, which fails naming both; an untagged HEAD merging
those parallel tips, where each tip's own range is valid and the history
fails with the HEAD selection's message; untagged commits before, between and
after releases. Whatever the tag count, the history makes three Git calls
(the tag listing, HEAD and the commit graph), its failures included, and two
for an unborn HEAD. The in-memory adapter refuses a revision it cannot
resolve as Git does, and a commit outside the observed graph as untrusted.

The version reservation lists every stable tag naming a version, in either
spelling, reachable or not, with its boundary class, reachability and HEAD
position, in at most three Git calls.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.version_support import (
    ENGINE_TRAILER,
    annotation,
    chain,
    tagged_history,
)
from tools.release_workflow import tags
from tools.release_workflow.git import CommitGraph, GitRevisionNotFoundError
from tools.release_workflow.git_environment import GitPolicyError
from tools.release_workflow.sources.model import VersionToken
from tools.release_workflow.tags import (
    BoundaryClass,
    GraphObservations,
    RangeError,
    RangeSelection,
    Reservation,
)

if TYPE_CHECKING:
    from pathlib import Path

    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tests.unit.tools.release_workflow.repository_simulation import (
        ReleaseHistory,
        RepositoryObservations,
    )

type Declared = dict[str, tuple[int, str | None]]

_VALID = annotation(trailer=True, valid=True)
_UNVALIDATED = annotation(trailer=True)
_AMBIGUOUS = f"Notes\n{ENGINE_TRAILER}\nMore notes\n"
_VERSION = VersionToken(0, 15, 0)

# Every linear fixture of test_release_ranges_tdd.py: chain length and tags by name.
_LINEAR: list[tuple[int, Declared]] = [
    (3, {"v0.13.0": (2, annotation()), "v0.14.0-SNAPSHOT": (3, None)}),
    (5, {"v0.13.0": (2, annotation()), "v0.14.0": (4, _UNVALIDATED)}),
    (4, {"v0.12.0": (1, None), "v0.13.0": (3, annotation())}),
    (3, {"v0.12.0": (1, None), "v0.13.0": (3, _VALID)}),
    (4, {}),
    (4, {"v0.14.0-SNAPSHOT": (4, None), "nightly": (2, None)}),
    (4, {"v0.1.0": (3, None)}),
    (4, {"v0.2.0": (2, _UNVALIDATED)}),
    (6, {"v0.1.0": (1, None), "0.2.0": (2, annotation(valid=True)), "v0.3.0": (3, _VALID)}),
    (3, {"v0.3.0": (1, None), "v0.2.0": (2, None)}),
    (4, {"0.13.0": (2, None), "v0.13.0": (3, None)}),
    (4, {"1.0.0": (1, None), "v1.0.0": (3, None)}),
    (4, {"v1.0.0": (2, None), "v1.1.0": (2, None)}),
    (4, {"v0.13.0": (1, None), "v0.14.0": (3, _AMBIGUOUS)}),
    (3, {"v0.12.0": (1, None), "0.13.0": (2, None), "v0.13.0": (2, _UNVALIDATED)}),
    (3, {"v0.12.0": (1, None), "v0.13.0": (2, _VALID), "0.13.0": (2, _UNVALIDATED)}),
    (3, {"v0.12.0": (1, None), "v0.13.0": (2, _UNVALIDATED), "0.13.0": (2, _UNVALIDATED)}),
    (3, {"v0.12.0": (1, None), "v0.13.0": (2, _VALID), "0.13.0": (2, _AMBIGUOUS)}),
    (3, {"v0.12.0": (1, None), "v0.13.0": (2, _AMBIGUOUS), "0.13.0": (2, _AMBIGUOUS)}),
    (3, {"0.13.0": (2, None), "v0.13.0": (2, _VALID)}),
    (3, {"v0.12.0": (1, None), "v0.13.0": (2, _AMBIGUOUS)}),
    (3, {"v0.13.0": (2, None), "0.14.0": (3, None), "v0.14.0": (3, _VALID)}),
    (3, {"v0.13.0": (2, _UNVALIDATED)}),
    (14, {f"v0.{minor}.0": (minor - 1, annotation(f"0.{minor}.0 -- Release", valid=True)) for minor in range(2, 14)}),
    (30, {f"v0.{position // 10}.{position % 10}" + ("-SNAPSHOT" if position == 15 else ""):  # noqa: PLR2004 - c15 holds the snapshot
          (position, None if position % 7 == 0 else annotation(valid=position % 3 != 0)) for position in range(1, 31)}),
    (5, {name: (position, annotation()) for position, name in enumerate(["v0.0.20", "0.0.21", "0.0.22", "v0.0.23", "v0.0.24"], 1)}),
    (8, {"v1.0.0": (2, None), "v1.1.0": (5, None)}),
    (4, {"v1.0.0": (1, None), "v1.1.0": (2, None), "v1.2.0": (3, None)}),
]


def _parallel(sandbox: GitSandbox, *, tagged_merge: bool) -> tuple[RepositoryObservations, ReleaseHistory]:
    """Declare `v1.0.0` and `v1.1.0` on parallel commits from c1, merged by m1 (HEAD), tagged `v1.2.0` or not."""
    git = sandbox.context()
    history = git.facts.history
    root = history.commit("c1")
    first, second = history.commit("a1", root), history.commit("b1", root)
    history.head = history.main = history.commit("m1", first, second)
    history.tag("v1.0.0", first)
    history.tag("v1.1.0", second)
    if tagged_merge:
        history.tag("v1.2.0", "m1")
    return git, history


def _reference(git: RepositoryObservations, tmp_path: Path) -> tuple[RangeSelection, list[RangeSelection]]:
    """Select HEAD, then each eligible boundary reachable from HEAD, newest first, against the simulation; the first failure propagates."""
    head = tags.select_range(git, cwd=tmp_path)
    found = tags.boundaries(tag for record in git.tag_records(cwd=tmp_path, merged="HEAD") if (tag := tags.classify(record)) is not None)
    eligible = sorted((boundary for boundary in found if boundary.status is BoundaryClass.ELIGIBLE), key=lambda boundary: boundary.version.key, reverse=True)
    return head, [tags.select_range(git, cwd=tmp_path, target=boundary.name) for boundary in eligible]


def _outcome(git: RepositoryObservations, tmp_path: Path) -> tuple[RangeSelection, list[RangeSelection]] | RangeError:
    """Return the reference selections, or the selector's first refusal."""
    try:
        return _reference(git, tmp_path)
    except RangeError as refused:
        return refused


def _agree(git: RepositoryObservations, history: ReleaseHistory, tmp_path: Path) -> tags.ReleaseHistoryResult | None:
    """Assert the history equals the reference selections, or fails with the reference's first message, in three calls."""
    expected = _outcome(git, tmp_path)
    history.calls.clear()
    if isinstance(expected, RangeError):
        with pytest.raises(RangeError) as caught:
            tags.release_history(git, cwd=tmp_path)
        assert (str(caught.value), caught.value.exit_code) == (str(expected), expected.exit_code)
        assert [call[0] for call in history.calls] == ["tag_records", "head_commit", "commit_graph"]
        return None
    head, selections = expected
    result = tags.release_history(git, cwd=tmp_path)
    assert result.head == head
    assert [(entry.boundary.name, entry.range, entry.commits, entry.predecessor) for entry in result.entries] == [
        (selection.target, selection.range, selection.commits, selection.baseline) for selection in selections]
    assert result.warnings == tuple(dict.fromkeys(warning for selection in (head, *selections) for warning in selection.warnings))
    assert history.calls == [("tag_records",), ("head_commit",), ("commit_graph", history.head)]
    return result


@pytest.mark.parametrize(("length", "declared"), _LINEAR)
def test_every_linear_selector_fixture_agrees_with_select_range(git_sandbox: GitSandbox, tmp_path: Path, length: int, declared: Declared) -> None:
    """Each entry's range, count and predecessor are `select_range(target=<tag>)`; a refusal is the selector's own."""
    git, history = tagged_history(git_sandbox, length, declared)
    _agree(git, history, tmp_path)


@pytest.mark.parametrize("tagged_merge", [True, False])
def test_merged_parallel_releases_fail_as_the_selector_does(git_sandbox: GitSandbox, tmp_path: Path, *, tagged_merge: bool) -> None:
    """A tagged merge fails at `v1.2.0`; an untagged one at HEAD, though each tip's own range stays valid."""
    git, history = _parallel(git_sandbox, tagged_merge=tagged_merge)
    for tip in ("v1.0.0", "v1.1.0"):
        assert tags.select_range(git, cwd=tmp_path, target=tip) == RangeSelection(tip, None, tip, 2, ())
    history.calls.clear()
    with pytest.raises(RangeError, match=r"^several independent eligible releases: v1\.0\.0 and v1\.1\.0;"):
        tags.release_history(git, cwd=tmp_path)
    assert history.calls == [("tag_records",), ("head_commit",), ("commit_graph", "m1")]
    _agree(git, history, tmp_path)


def test_a_chain_names_each_predecessor(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """`v1.2.0` follows `v1.1.0`, which follows `v1.0.0`, which has none; HEAD's baseline is `v1.2.0`."""
    git, history = tagged_history(git_sandbox, 4, {"v1.0.0": (1, None), "v1.1.0": (2, None), "v1.2.0": (3, None)})
    result = _agree(git, history, tmp_path)
    assert result is not None
    assert result.head == RangeSelection("HEAD", "v1.2.0", "v1.2.0..HEAD", 1, ())
    assert [(entry.boundary.name, entry.predecessor) for entry in result.entries] == [("v1.2.0", "v1.1.0"), ("v1.1.0", "v1.0.0"), ("v1.0.0", None)]


def test_untagged_commits_count_before_between_and_after(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """Two commits through `v1.0.0`, three to `v1.1.0`, three after it: the counts add up to the chain."""
    git, history = tagged_history(git_sandbox, 8, {"v1.0.0": (2, None), "v1.1.0": (5, None)})
    result = _agree(git, history, tmp_path)
    assert result is not None
    assert (result.head.commits, *(entry.commits for entry in result.entries)) == (3, 3, 2)


def test_an_aliased_boundary_is_named_by_its_v_alias_with_both_records(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """Historical `0.13.0` with validated `v0.13.0`: one entry named `v0.13.0`, both records attached."""
    git, history = tagged_history(git_sandbox, 3, {"0.13.0": (2, None), "v0.13.0": (2, _VALID)})
    result = _agree(git, history, tmp_path)
    assert result is not None
    (entry,) = result.entries
    assert (entry.boundary.name, [record.name for record in entry.records]) == ("v0.13.0", ["0.13.0", "v0.13.0"])


def test_markers_never_appear_and_unvalidated_releases_are_excluded_as_data(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """The snapshot marker is no release; the unvalidated engine release is returned beside the warning."""
    declared: Declared = {"v0.13.0": (2, annotation()), "v0.14.0": (4, _UNVALIDATED), "v0.15.0-SNAPSHOT": (5, None)}
    git, history = tagged_history(git_sandbox, 5, declared)
    result = _agree(git, history, tmp_path)
    assert result is not None
    assert [entry.boundary.name for entry in result.entries] == ["v0.13.0"]
    assert [boundary.name for boundary in result.excluded] == ["v0.14.0"]
    assert result.warnings == ("excluded unvalidated engine release v0.14.0 between v0.13.0 and HEAD",)


def test_an_unborn_head_fails_as_the_selector_does_in_two_calls(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """No HEAD commit: the selector's own missing-target message, without a graph call."""
    git, history = tagged_history(git_sandbox, 2, {"v0.1.0": (1, None)})
    history.head = None
    with pytest.raises(RangeError) as expected:
        tags.select_range(git, cwd=tmp_path)
    history.calls.clear()
    with pytest.raises(RangeError) as caught:
        tags.release_history(git, cwd=tmp_path)
    assert (str(caught.value), history.calls) == (str(expected.value), [("tag_records",), ("head_commit",)])


def test_the_adapter_resolves_only_head_and_listed_tags_inside_its_graph(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """An unknown revision is missing as Git reports it; a listed tag outside the graph is untrusted."""
    _, history = tagged_history(git_sandbox, 2, {"v0.1.0": (1, None)})
    history.tag("v0.9.0", "elsewhere")
    observations = GraphObservations(tuple(history.tags), CommitGraph({"c2": ("c1",), "c1": ()}), "c2")
    assert observations.tag_records(cwd=tmp_path) == tuple(history.tags)
    assert observations.commit_count("refs/tags/v0.1.0..HEAD", cwd=tmp_path) == 1
    assert observations.independent_commits(["c1", "c2", "c1"], cwd=tmp_path) == ("c2",)
    with pytest.raises(GitPolicyError, match=r"^commit elsewhere is outside the observed history$"):
        observations.independent_commits(["c2", "elsewhere"], cwd=tmp_path)
    for revision in ("main", "refs/tags/v9.9.9", "c1"):
        with pytest.raises(GitRevisionNotFoundError) as caught:
            observations.tag_records(cwd=tmp_path, merged=revision)
        assert caught.value.revision == revision
    with pytest.raises(GitPolicyError, match=r"commit elsewhere of refs/tags/v0\.9\.0 is outside the observed history"):
        observations.commit_count("refs/tags/v0.9.0", cwd=tmp_path)
    assert history.calls == []


def _reserving(sandbox: GitSandbox) -> tuple[RepositoryObservations, ReleaseHistory]:
    """Declare c1 <- c2 <- c3 (HEAD) and a side commit s1 from c2 that HEAD does not reach."""
    git = sandbox.context()
    history = git.facts.history
    chain(history, 3)
    history.commit("s1", "c2")
    history.tag("v0.15.0-SNAPSHOT", "c3")
    return git, history


@pytest.mark.parametrize(("declared", "expected"), [
    ({"v0.15.0": ("s1", None)}, [("v0.15.0", BoundaryClass.ELIGIBLE, False, False)]),
    ({"v0.15.0": ("c3", None)}, [("v0.15.0", BoundaryClass.ELIGIBLE, True, True)]),
    ({"0.15.0": ("c2", None)}, [("0.15.0", BoundaryClass.ELIGIBLE, True, False)]),
    ({"v0.15.0": ("c3", _UNVALIDATED)}, [("v0.15.0", BoundaryClass.INELIGIBLE, True, True)]),
    ({"0.15.0": ("c2", None), "v0.15.0": ("c2", _UNVALIDATED)},
     [("0.15.0", BoundaryClass.INELIGIBLE, True, False), ("v0.15.0", BoundaryClass.INELIGIBLE, True, False)]),
    ({"v0.15.0": ("s1", _AMBIGUOUS)}, [("v0.15.0", BoundaryClass.AMBIGUOUS, False, False)]),
])
def test_every_stable_tag_naming_the_version_is_reported(git_sandbox: GitSandbox, tmp_path: Path,
                                                         declared: dict[str, tuple[str, str | None]], expected: list[tuple[str, BoundaryClass, bool, bool]]) -> None:
    """Either spelling, reachable or not, with the class of its release, its reachability and its HEAD position; the marker never reserves."""
    git, history = _reserving(git_sandbox)
    for name, (commit, text) in declared.items():
        history.tag(name, commit, text)
    found = tags.version_reservation(git, cwd=tmp_path, version=_VERSION)
    assert [(item.tag.name, item.boundary_class, item.reachable, item.on_head) for item in found] == expected
    assert all(isinstance(item, Reservation) for item in found)
    assert history.calls == [("tag_records",), ("head_commit",), ("tag_records", "c3")]


def test_nothing_reserves_an_untagged_version_in_one_call(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """Only the marker and another version exist: no reservation, and only the listing was read."""
    git, history = _reserving(git_sandbox)
    history.tag("v0.14.0", "c2")
    assert tags.version_reservation(git, cwd=tmp_path, version=_VERSION) == ()
    assert history.calls == [("tag_records",)]


def test_two_spellings_on_two_commits_conflict(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """One version on two commits is the selector's conflict, named."""
    git, history = _reserving(git_sandbox)
    history.tag("0.15.0", "c2")
    history.tag("v0.15.0", "s1")
    with pytest.raises(RangeError, match=r"conflicting tags 0\.15\.0 and v0\.15\.0: version 0\.15\.0 is tagged on commits c2 and s1"):
        tags.version_reservation(git, cwd=tmp_path, version=_VERSION)


def test_an_unborn_head_reaches_no_reserving_tag(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """Without a HEAD commit, the tag still reserves the version, unreached and not on HEAD."""
    git, history = _reserving(git_sandbox)
    history.tag("v0.15.0", "c3")
    history.head = None
    (found,) = tags.version_reservation(git, cwd=tmp_path, version=_VERSION)
    assert (found.tag.name, found.reachable, found.on_head) == ("v0.15.0", False, False)
    assert history.calls == [("tag_records",), ("head_commit",)]


# eof
