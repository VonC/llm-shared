"""Classify release tags, select release ranges and check release versions.

Step 8 of v0.14.0 version-sources. Range readers used an unfiltered last-tag
query that cannot tell stable, snapshot, engine and validated tags apart, and
split its output; this module is the one classifier, range
selector and release-version rule every reader shares (umbrella decisions 33
and 34).

- Names: `vX.Y.Z` and `X.Y.Z` are stable releases; `-SNAPSHOT` in any case
  marks a development marker; every other name is ignored.
- Eligibility, by whole annotation lines: a lightweight tag, or an annotation
  without a `Release tooling: <value>` trailer line, is historical; a trailer
  as the last nonempty line is an unvalidated engine release, and followed
  only by `[valid]` a validated one; a trailer elsewhere, several trailers or
  `[valid]` before the trailer are ambiguous (design decision Q01).
- Boundaries: stable tags of one version on one commit are one release, its
  aliases; one version on two commits, or two versions on one commit,
  conflict and fail. A boundary takes the most restrictive class of its
  aliases, ambiguous then not eligible then eligible (design decision Q18),
  and is named by its `vX.Y.Z` alias when it has one, otherwise by its
  `X.Y.Z` alias (Q19).
- `select_range` applies the design's seven-step ancestry rule with at most
  four Git calls: the tag records reachable from the target, the independent
  tips of several candidates, the tag names between the baseline and the
  target, and the commit count. Git revisions are `HEAD` or
  `refs/tags/<name>`; the printed range uses plain names. Without a
  candidate, the range is the full history through the target, and its
  boundaries are still checked as those after a baseline are.
- `check_release_version` exposes umbrella decision 33 with two calls: every
  tag record, and the records reachable from `main`. A version any stable tag
  already names is reserved; otherwise it must be higher, numerically, than
  every eligible boundary on `main`.

Grouping and checks use dictionaries and sets keyed by version, commit and
name: each selection is linear in the reachable tags.

Step 1 of v0.14.0 changelog-management (plan decision Q13): the selector
reads Git through `RangeObservations`, which `GitExecutionContext` satisfies
and `GraphObservations` answers from one tag listing, one commit graph and
the HEAD commit, its tag refs indexed once and its last three walks kept.
`release_history` runs `select_range` for HEAD, then once per eligible
release HEAD reaches, newest first, so any refusal is the selector's own: at
most three walks and two record scans each, O((R + 1) (V + E + T)) in all,
O(V) memory, nothing kept after the call. `version_reservation` lists every
stable tag naming a version, in either spelling, reachable or not.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import StrEnum
from typing import TYPE_CHECKING, Protocol

from tools.release_workflow.git import (
    GitRevisionNotFoundError,
    missing_revision,
    parse_commit_graph,
)
from tools.release_workflow.git_environment import GitPolicyError
from tools.release_workflow.sources.model import VersionToken

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping, Sequence
    from pathlib import Path

    from tools.release_workflow.git import CommitGraph, GitExecutionContext, TagRecord

_NAME = re.compile(r"(v?)(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(-(?i:snapshot))?")
_TRAILER = "Release tooling: "
_VALID = "[valid]"
_HEAD = "HEAD"
_MAIN = "main"
_TAG_REF = "refs/tags/"
_KEPT_WALKS = 3


class RangeError(ValueError):
    """A target, history or release version the selector refuses: status 2."""

    exit_code = 2


class RangeObservations(Protocol):
    """The four Git observations the selector makes; `GitExecutionContext` answers them from Git."""

    def tag_records(self, *, cwd: Path, merged: str | None = None) -> tuple[TagRecord, ...]:
        """List every tag record, or those reachable from one revision."""
        ...

    def independent_commits(self, commits: Sequence[str], *, cwd: Path) -> tuple[str, ...]:
        """Return the commits that are not ancestors of another."""
        ...

    def tag_names(self, *, cwd: Path, merged: str, not_merged: str) -> tuple[str, ...]:
        """Name the tags reachable from one revision and not from another."""
        ...

    def commit_count(self, revision_range: str, *, cwd: Path) -> int:
        """Count the commits of `end` or of `start..end`."""
        ...


@dataclass(frozen=True)
class StableName:
    """A stable release tag name: its spelling, its token and whether it carries `v`."""

    name: str
    token: VersionToken
    prefixed: bool


@dataclass(frozen=True)
class SnapshotName:
    """A development marker name: never a baseline, target or recovery target."""

    name: str
    token: VersionToken
    prefixed: bool


def parse_name(name: str) -> StableName | SnapshotName | None:
    """Read a tag name as a stable release, a snapshot marker, or nothing."""
    match = _NAME.fullmatch(name)
    if match is None:
        return None
    token = VersionToken(int(match[2]), int(match[3]), int(match[4]))
    return (SnapshotName if match[5] else StableName)(name, token, bool(match[1]))


class Eligibility(StrEnum):
    """The class of one stable tag, read from its annotation."""

    HISTORICAL = "historical"
    VALIDATED = "validated"
    UNVALIDATED = "unvalidated"
    AMBIGUOUS = "ambiguous"


def _trailer(line: str) -> bool:
    """Tell whether a line is a tooling trailer: the exact prefix and a nonempty value."""
    return line.startswith(_TRAILER) and bool(line[len(_TRAILER):].strip())


def _engine(lines: Sequence[str], trailers: Sequence[int]) -> Eligibility:
    """Classify nonblank lines holding trailers: one trailer, no `[valid]` before it, then nothing or `[valid]`."""
    position = trailers[0]
    if len(trailers) > 1 or _VALID in lines[:position]:
        return Eligibility.AMBIGUOUS
    after = lines[position + 1:]
    if not after:
        return Eligibility.UNVALIDATED
    return Eligibility.VALIDATED if after == [_VALID] else Eligibility.AMBIGUOUS


def eligibility(annotation: str | None) -> Eligibility:
    """Classify an annotation by whole lines; a lightweight tag (`None`) is historical."""
    if annotation is None:
        return Eligibility.HISTORICAL
    lines = [line for line in annotation.splitlines() if line.strip()]
    trailers = [index for index, line in enumerate(lines) if _trailer(line)]
    return _engine(lines, trailers) if trailers else Eligibility.HISTORICAL


@dataclass(frozen=True)
class ClassifiedTag:
    """A stable tag record with its parsed name and its class."""

    record: TagRecord
    name: StableName
    eligibility: Eligibility


def classify(record: TagRecord) -> ClassifiedTag | None:
    """Classify a stable tag record; a snapshot marker or any other name gives `None`."""
    name = parse_name(record.name)
    if not isinstance(name, StableName):
        return None
    return ClassifiedTag(record, name, eligibility(record.annotation))


class BoundaryClass(StrEnum):
    """The class of one release boundary, the most restrictive of its aliases."""

    ELIGIBLE = "eligible"
    INELIGIBLE = "ineligible"
    AMBIGUOUS = "ambiguous"


def _spell(names: Iterable[str]) -> str:
    """Join names in sorted order for a diagnostic."""
    return " and ".join(sorted(names))


@dataclass(frozen=True)
class Boundary:
    """The stable tags of one version on one commit: one release and its aliases."""

    version: VersionToken
    commit: str
    aliases: tuple[ClassifiedTag, ...]

    @property
    def names(self) -> frozenset[str]:
        """Return the alias tag names."""
        return frozenset(alias.record.name for alias in self.aliases)

    @property
    def status(self) -> BoundaryClass:
        """Ambiguous when any alias is, otherwise not eligible when any alias is unvalidated, otherwise eligible."""
        classes = {alias.eligibility for alias in self.aliases}
        if Eligibility.AMBIGUOUS in classes:
            return BoundaryClass.AMBIGUOUS
        return BoundaryClass.INELIGIBLE if Eligibility.UNVALIDATED in classes else BoundaryClass.ELIGIBLE

    @property
    def name(self) -> str:
        """Return the `vX.Y.Z` alias when there is one, otherwise the `X.Y.Z` alias."""
        return next((alias.record.name for alias in self.aliases if alias.name.prefixed), self.aliases[0].record.name)

    @property
    def spelled(self) -> str:
        """Name every alias, for diagnostics."""
        return _spell(self.names)


def _one_commit_per_version(by_version: Mapping[tuple[int, int, int], Sequence[ClassifiedTag]]) -> None:
    """Fail when one version is tagged on several commits, naming the tags."""
    for key, group in by_version.items():
        commits = sorted({tag.record.commit for tag in group})
        if len(commits) > 1:
            msg = (f"conflicting tags {_spell(tag.record.name for tag in group)}: version {VersionToken(*key)} is tagged on commits "
                   f"{' and '.join(commits)}; keep one release commit per version")
            raise RangeError(msg)


def _one_version_per_commit(by_commit: Mapping[str, Sequence[ClassifiedTag]]) -> None:
    """Fail when one commit carries several versions, naming the tags."""
    for commit, group in by_commit.items():
        versions = sorted({tag.name.token.key for tag in group})
        if len(versions) > 1:
            msg = (f"conflicting tags {_spell(tag.record.name for tag in group)}: commit {commit} carries versions "
                   f"{' and '.join(str(VersionToken(*key)) for key in versions)}; keep one version per release commit")
            raise RangeError(msg)


def boundaries(tags: Iterable[ClassifiedTag]) -> tuple[Boundary, ...]:
    """Group stable tags by version and commit, in first-appearance order; conflicting tags fail."""
    by_version: dict[tuple[int, int, int], list[ClassifiedTag]] = {}
    by_commit: dict[str, list[ClassifiedTag]] = {}
    for tag in tags:
        by_version.setdefault(tag.name.token.key, []).append(tag)
        by_commit.setdefault(tag.record.commit, []).append(tag)
    _one_commit_per_version(by_version)
    _one_version_per_commit(by_commit)
    return tuple(Boundary(VersionToken(*key), group[0].record.commit, tuple(group)) for key, group in by_version.items())


@dataclass(frozen=True)
class RangeSelection:
    """The target, the baseline release (or `None`), the printed range, its commit count and any warnings."""

    target: str
    baseline: str | None
    range: str
    commits: int
    warnings: tuple[str, ...] = ()


def _target(target: str | None) -> tuple[str, str]:
    """Return the Git revision and the printed name of the target; only a stable name is a tag target."""
    if target is None:
        return _HEAD, _HEAD
    if not isinstance(parse_name(target), StableName):
        msg = (f"{target!r} is not a stable release tag name: expected vX.Y.Z or X.Y.Z; snapshot and other prerelease tags "
               "are never range targets")
        raise RangeError(msg)
    return f"{_TAG_REF}{target}", target


def _boundaries(git: RangeObservations, cwd: Path, revision: str, shown: str) -> tuple[Boundary, ...]:
    """Read and group the stable tags reachable from the target, in one call; a missing tag target is status 2."""
    try:
        records = git.tag_records(cwd=cwd, merged=revision)
    except GitRevisionNotFoundError as exc:
        msg = f"tag {shown} does not exist; name an existing stable release tag"
        raise RangeError(msg) from exc
    return boundaries(_stable(records))


def _without_target(found: Sequence[Boundary], target: str | None) -> list[Boundary]:
    """Remove a tag target's whole boundary, which must be eligible; HEAD keeps every boundary."""
    if target is None:
        return list(found)
    own = next(boundary for boundary in found if target in boundary.names)
    if own.status is not BoundaryClass.ELIGIBLE:
        state = "ambiguous" if own.status is BoundaryClass.AMBIGUOUS else "not eligible (an unvalidated engine release)"
        msg = f"tag {target} cannot be a range target: its release {own.spelled} is {state}"
        raise RangeError(msg)
    return [boundary for boundary in found if boundary is not own]


def _baseline(git: RangeObservations, cwd: Path, candidates: Sequence[Boundary]) -> Boundary:
    """Return the one candidate no other candidate descends from; parallel tips or an inversion fail."""
    if len(candidates) == 1:
        return candidates[0]
    tips = frozenset(git.independent_commits([boundary.commit for boundary in candidates], cwd=cwd))
    independent = [boundary for boundary in candidates if boundary.commit in tips]
    if len(independent) != 1:
        msg = (f"several independent eligible releases: {_spell(boundary.name for boundary in independent)}; versions range "
               "cannot choose a baseline from merged parallel histories")
        raise RangeError(msg)
    baseline = independent[0]
    higher = next((boundary for boundary in candidates if boundary.version.key > baseline.version.key), None)
    if higher is not None:
        msg = f"version inversion: baseline {baseline.name} is lower than the earlier release {higher.name}; correct the release tags"
        raise RangeError(msg)
    return baseline


def _checked(remaining: Sequence[Boundary], between: frozenset[str] | None, where: str) -> tuple[str, ...]:
    """Fail on an ambiguous boundary in the range and warn about each unvalidated one; `None` means every boundary."""
    warnings: list[str] = []
    for boundary in remaining:
        if between is not None and not boundary.names & between:
            continue
        if boundary.status is BoundaryClass.AMBIGUOUS:
            msg = f"ambiguous release {boundary.spelled} {where}; correct its annotation"
            raise RangeError(msg)
        if boundary.status is BoundaryClass.INELIGIBLE:
            warnings.append(f"excluded unvalidated engine release {boundary.spelled} {where}")
    return tuple(warnings)


def select_range(git: RangeObservations, *, cwd: Path, target: str | None = None) -> RangeSelection:
    """Select the release range ending at HEAD or at a stable tag, by the design's ancestry rule."""
    revision, shown = _target(target)
    remaining = _without_target(_boundaries(git, cwd, revision, shown), target)
    candidates = [boundary for boundary in remaining if boundary.status is BoundaryClass.ELIGIBLE]
    if not candidates:
        warnings = _checked(remaining, None, f"before {shown}")
        return RangeSelection(shown, None, shown, git.commit_count(revision, cwd=cwd), warnings)
    baseline = _baseline(git, cwd, candidates)
    start = f"{_TAG_REF}{baseline.name}"
    between = frozenset(git.tag_names(cwd=cwd, merged=revision, not_merged=start))
    warnings = _checked(remaining, between, f"between {baseline.name} and {shown}")
    return RangeSelection(shown, baseline.name, f"{baseline.name}..{shown}", git.commit_count(f"{start}..{revision}", cwd=cwd), warnings)


def _stable(records: Iterable[TagRecord]) -> list[ClassifiedTag]:
    """Classify the stable tags among records, dropping every other name."""
    return [tag for record in records if (tag := classify(record)) is not None]


def _highest_eligible(found: Iterable[Boundary]) -> Boundary | None:
    """Return the eligible boundary of the highest version, or `None`."""
    eligible = [boundary for boundary in found if boundary.status is BoundaryClass.ELIGIBLE]
    return max(eligible, key=lambda boundary: boundary.version.key, default=None)


def check_release_version(git: RangeObservations, *, cwd: Path, version: str) -> None:
    """Refuse a release version a stable tag already names, or one not above every eligible release on `main`."""
    token = VersionToken.parse(version)
    if token.snapshot:
        msg = f"{version} is not a release version: a release carries no -SNAPSHOT suffix"
        raise RangeError(msg)
    every = _stable(git.tag_records(cwd=cwd))
    highest = _highest_eligible(boundaries(_stable(git.tag_records(cwd=cwd, merged=_MAIN))))
    reserved = [tag.record.name for tag in every if tag.name.token.key == token.key]
    if reserved:
        msg = f"version {token} is reserved: tag {_spell(reserved)} already names it; choose another version"
        raise RangeError(msg)
    if highest is not None and token.key <= highest.version.key:
        msg = f"version {token} is not higher than release {highest.name}, reachable from main; choose a higher version"
        raise RangeError(msg)


@dataclass(frozen=True)
class GraphObservations:
    """Answer the selector's observations from one tag listing, one commit graph and the HEAD commit.

    Only `HEAD` and `refs/tags/<name>` of a listed tag resolve, as missing
    revisions otherwise; a resolved commit outside the graph is untrusted.
    """

    records: tuple[TagRecord, ...]
    graph: CommitGraph
    head: str | None
    _named: dict[str, str] = field(init=False, compare=False, repr=False)
    _walks: dict[str, frozenset[str]] = field(default_factory=dict[str, frozenset[str]], init=False, compare=False, repr=False)

    def __post_init__(self) -> None:
        """Index HEAD and every listed tag ref by revision, in one scan of the records."""
        named = {f"{_TAG_REF}{record.name}": record.commit for record in self.records}
        if self.head is not None:
            named[_HEAD] = self.head
        object.__setattr__(self, "_named", named)

    def _resolve(self, revision: str) -> str:
        """Return the commit of HEAD or of a listed tag ref, inside the graph."""
        commit = self._named.get(revision)
        if commit is None:
            raise missing_revision(revision)
        if commit not in self.graph.parents:
            msg = f"commit {commit} of {revision} is outside the observed history"
            raise GitPolicyError(msg)
        return commit

    def _walk(self, starts: Iterable[str]) -> set[str]:
        """Visit every commit reachable from the starts once."""
        pending, seen = list(starts), set[str]()
        while pending:
            commit = pending.pop()
            if commit not in seen:
                seen.add(commit)
                pending.extend(self.graph.parents[commit])
        return seen

    def _reached(self, revision: str) -> frozenset[str]:
        """Return the commits a revision reaches, keeping the last walks for a target and its baseline."""
        commit = self._resolve(revision)
        found = self._walks.pop(commit, None)
        if found is None:
            found = frozenset(self._walk([commit]))
        self._walks[commit] = found
        while len(self._walks) > _KEPT_WALKS:
            del self._walks[next(iter(self._walks))]
        return found

    def tag_records(self, *, cwd: Path, merged: str | None = None) -> tuple[TagRecord, ...]:
        """List every record, or those whose commit the revision reaches."""
        del cwd
        if merged is None:
            return self.records
        reached = self._reached(merged)
        return tuple(record for record in self.records if record.commit in reached)

    def independent_commits(self, commits: Sequence[str], *, cwd: Path) -> tuple[str, ...]:
        """Keep the commits no other one reaches, in one walk from all their parents."""
        del cwd
        unique = tuple(dict.fromkeys(commits))
        outside = next((commit for commit in unique if commit not in self.graph.parents), None)
        if outside is not None:
            msg = f"commit {outside} is outside the observed history"
            raise GitPolicyError(msg)
        ancestors = self._walk(parent for commit in unique for parent in self.graph.parents[commit])
        return tuple(commit for commit in unique if commit not in ancestors)

    def tag_names(self, *, cwd: Path, merged: str, not_merged: str) -> tuple[str, ...]:
        """Name the records reachable from one revision and not from the other."""
        del cwd
        included, excluded = self._reached(merged), self._reached(not_merged)
        return tuple(record.name for record in self.records if record.commit in included and record.commit not in excluded)

    def commit_count(self, revision_range: str, *, cwd: Path) -> int:
        """Count the commits of `end` or of `start..end`."""
        del cwd
        start, separator, end = revision_range.partition("..")
        if not separator:
            return len(self._reached(start))
        return len(self._reached(end) - self._reached(start))


@dataclass(frozen=True)
class ReleaseEntry:
    """One eligible release reachable from HEAD: its boundary, range, commit count and the release before it."""

    boundary: Boundary
    range: str
    commits: int
    predecessor: str | None

    @property
    def records(self) -> tuple[TagRecord, ...]:
        """Return the tag record of each alias of the release."""
        return tuple(alias.record for alias in self.boundary.aliases)


@dataclass(frozen=True)
class ReleaseHistoryResult:
    """The HEAD selection, the eligible releases newest first, the excluded unvalidated ones and every warning once."""

    head: RangeSelection
    entries: tuple[ReleaseEntry, ...]
    excluded: tuple[Boundary, ...]
    warnings: tuple[str, ...]


def _head(git: GitExecutionContext, cwd: Path) -> str | None:
    """Return the HEAD commit, or `None` when HEAD is unborn."""
    try:
        return git.head_commit(cwd=cwd)
    except GitRevisionNotFoundError:
        return None


def release_history(git: GitExecutionContext, *, cwd: Path) -> ReleaseHistoryResult:
    """Select HEAD's range, then each eligible release's, newest first, from the tag listing, HEAD and its commit graph.

    An unborn HEAD costs no graph call: the HEAD selection then fails with
    the selector's missing-target message. The first refusal propagates.
    """
    records = git.tag_records(cwd=cwd)
    head = _head(git, cwd)
    graph = parse_commit_graph("") if head is None else git.commit_graph(head, cwd=cwd)
    observed = GraphObservations(records, graph, head)
    selections = [select_range(observed, cwd=cwd)]
    newest = sorted(boundaries(_stable(observed.tag_records(cwd=cwd, merged=_HEAD))), key=lambda boundary: boundary.version.key, reverse=True)
    entries: list[ReleaseEntry] = []
    for boundary in newest:
        if boundary.status is BoundaryClass.ELIGIBLE:
            chosen = select_range(observed, cwd=cwd, target=boundary.name)
            selections.append(chosen)
            entries.append(ReleaseEntry(boundary, chosen.range, chosen.commits, chosen.baseline))
    excluded = tuple(boundary for boundary in newest if boundary.status is BoundaryClass.INELIGIBLE)
    warnings = tuple(dict.fromkeys(warning for selection in selections for warning in selection.warnings))
    return ReleaseHistoryResult(selections[0], tuple(entries), excluded, warnings)


@dataclass(frozen=True)
class Reservation:
    """A stable tag naming a version: the class of its release, whether HEAD reaches it and whether it is on HEAD."""

    tag: TagRecord
    boundary_class: BoundaryClass
    reachable: bool
    on_head: bool


def version_reservation(git: GitExecutionContext, *, cwd: Path, version: VersionToken) -> tuple[Reservation, ...]:
    """List every stable tag naming the version, in either spelling; one version on two commits fails as a conflict.

    Without such a tag, only the listing is read; otherwise HEAD and, when
    HEAD names a commit, the tags it reaches.
    """
    named = [tag for tag in _stable(git.tag_records(cwd=cwd)) if tag.name.token.key == version.key]
    if not named:
        return ()
    (release,) = boundaries(named)
    head = _head(git, cwd)
    reached = frozenset[str]() if head is None else frozenset(record.name for record in git.tag_records(cwd=cwd, merged=head))
    return tuple(Reservation(tag.record, release.status, tag.record.name in reached, tag.record.commit == head) for tag in release.aliases)


# eof
