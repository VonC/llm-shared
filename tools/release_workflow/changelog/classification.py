"""Classify the version.txt version and check released sections against the release history.

Step 4 of v0.14.0 changelog-management (design "Classifying the version.txt
version" and "Releases and sections must agree"; design decision Q08;
requirement Q02, Q05 and Q08). The module reads no repository: it works on
the release history and the version reservation the shared selector returns
(`tags.release_history`, `tags.version_reservation`) and on parsed sections.

- `classify` takes the core `X.Y.Z` of the token and returns the first
  matching case, in the requirement's order: `ON_HEAD`, an eligible release
  HEAD reaches whose tag is on HEAD; `BELOW_HEAD`, the same with commits
  after its tag; `RESERVED`, a version reserved only by an unvalidated
  engine release or by a tag HEAD does not reach; `TARGET`, a version no
  stable tag reserves, whose unreleased heading keeps the token's spelling.
  A tag of an ambiguous release naming the version fails in every case. The
  baseline stays the HEAD selection's eligible release, whatever tag
  reserves the version.
- `refusal` follows the design's two columns: cases 2 and 3 refuse a
  generated refresh, case 3 fails curated validation, each with status 2,
  naming the tag and its state and pointing to `uver`, or to `crel` for an
  unvalidated release HEAD reaches. `notice` gives curated validation's two
  notices: commits after the version's tag, and the target's section still
  to write.
- `check_agreement` lists, in one failure, every eligible release HEAD
  reaches without a released section and every released section no such
  release names, saying when only an unvalidated engine release does.
  Released sections are the generated released form, or each curated
  heading naming a version. The target is exempt from the missing-tag
  direction, and required at release. `check_released_sections` (Step 9)
  runs the second direction alone, for curated validation when a file
  cannot be read whole: each section shown that no release names fails,
  and no release is said to lack a section.
- `check_duplicates` refuses two released sections of one version, naming
  every place, even when their bytes are equal: the engine never chooses.
- `check_target_heading` refuses a released-form heading for the untagged
  target, naming both causes and both ways out.

Each check is one pass over the sections and the history, with sets and
dictionaries keyed by version: O(S + R) for S sections and R releases.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import TYPE_CHECKING

from tools.release_workflow.changelog.headings import SectionKind, parse_generated
from tools.release_workflow.changelog.settings import Mode
from tools.release_workflow.changelog.text import ChangelogError, line_text, located
from tools.release_workflow.sources.model import VersionToken
from tools.release_workflow.tags import BoundaryClass

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping, Sequence

    from tools.release_workflow.changelog.document import Section
    from tools.release_workflow.changelog.headings import VersionKey
    from tools.release_workflow.tags import Boundary, ReleaseHistoryResult, Reservation

_RELEASED = {Mode.GENERATED: SectionKind.RELEASED, Mode.CURATED: SectionKind.CURATED}
_RELEASED_KINDS = frozenset(_RELEASED.values())
_UVER = "run uver to start the next version"
_ELSEWHERE = "the version is taken elsewhere: run uver to choose another version"
_RECOVER = "recover that release with crel before refreshing the changelog"
_DISAGREE = ("the released sections disagree with the releases HEAD reaches: each eligible release needs its section, "
             "and each released section an eligible release tag HEAD reaches")
_DUPLICATES = ("several released sections name one version, and the engine never chooses between them, even identical "
               "ones: keep one section per version")


class Case(StrEnum):
    """The case of the version.txt version, in the order of requirement Q02."""

    ON_HEAD = "on HEAD"
    BELOW_HEAD = "below HEAD"
    RESERVED = "reserved"
    TARGET = "target"


@dataclass(frozen=True)
class Classification:
    """The case, the core version, the token as written, the tags reserving the version and the range baseline."""

    case: Case
    version: VersionToken
    token: VersionToken
    reserving: tuple[Reservation, ...]
    baseline: str | None

    def heading(self, title: str = "") -> str:
        """Write the target's unreleased heading in the token's spelling, the title after one space when given."""
        tail = f" {title}" if title else ""
        return f"## [v{self.token} unreleased]{tail}"


def _tags(names: Iterable[str]) -> str:
    """Name one tag, or several sorted, for a message."""
    ordered = sorted(names)
    noun = "tags" if len(ordered) > 1 else "tag"
    return f"{noun} {' and '.join(ordered)}"


def _case(reservations: Sequence[Reservation]) -> Case:
    """Return the first matching case from the tags reserving one version, all of one release."""
    if not reservations:
        return Case.TARGET
    if all(item.boundary_class is BoundaryClass.ELIGIBLE and item.reachable for item in reservations):
        return Case.ON_HEAD if any(item.on_head for item in reservations) else Case.BELOW_HEAD
    return Case.RESERVED


def classify(token: VersionToken, reservations: Sequence[Reservation], history: ReleaseHistoryResult) -> Classification:
    """Classify the version.txt token from the tags reserving its `X.Y.Z` and the release history.

    Args:
        token: The version.txt token, snapshot or not.
        reservations: Every stable tag naming the token's `X.Y.Z`, as `tags.version_reservation` lists them.
        history: The release history; its HEAD selection gives the range baseline.

    Raises:
        ChangelogError: A tag naming the version belongs to an ambiguous release: status 2, in every case.
    """
    version = token.core
    ambiguous = [item.tag.name for item in reservations if item.boundary_class is BoundaryClass.AMBIGUOUS]
    if ambiguous:
        message = (f"version.txt holds {token}, but {version} is named by {_tags(ambiguous)}, an ambiguous release: "
                   "correct its annotation before refreshing the changelog")
        raise ChangelogError(message)
    return Classification(_case(reservations), version, token, tuple(reservations), history.head.baseline)


def _reserving(classification: Classification) -> str:
    """Name the tags reserving the classified version."""
    return _tags(item.tag.name for item in classification.reserving)


def _reserved(classification: Classification) -> str:
    """Explain a reserved version: its tags, their state and the way out, `crel` or `uver`."""
    if all(item.reachable for item in classification.reserving):
        state, way = "an unvalidated engine release", _RECOVER
    elif any(item.boundary_class is BoundaryClass.INELIGIBLE for item in classification.reserving):
        state, way = "an unvalidated engine release HEAD does not reach", _ELSEWHERE
    else:
        state, way = "which HEAD does not reach", _ELSEWHERE
    return (f"version.txt holds {classification.token}, but {classification.version} is reserved by "
            f"{_reserving(classification)}, {state}; {way}")


def refusal(classification: Classification, mode: Mode) -> ChangelogError | None:
    """Return the status 2 failure of a case the mode refuses, or `None`.

    A generated refresh refuses cases 2 and 3; curated validation fails case
    3 only, case 2 being a notice. An explicit revision never asks.
    """
    if classification.case is Case.RESERVED:
        return ChangelogError(_reserved(classification))
    if classification.case is Case.BELOW_HEAD and mode is Mode.GENERATED:
        message = (f"version.txt holds {classification.token}, already released by {_reserving(classification)} below HEAD, "
                   f"with commits after it: a refresh would rewrite a released version and stops before any write; {_UVER}")
        return ChangelogError(message)
    return None


def notice(classification: Classification, mode: Mode, sections: Sequence[Section]) -> str | None:
    """Return curated validation's notice for the case, or `None`; a generated changelog has none.

    Args:
        classification: The version.txt version's case.
        mode: The changelog mode.
        sections: Every section of the curated files, to find the target's.
    """
    if mode is not Mode.CURATED:
        return None
    if classification.case is Case.BELOW_HEAD:
        return (f"version.txt holds {classification.token}, released by {_reserving(classification)} below HEAD, with "
                f"commits after it; {_UVER}")
    key = classification.version.key
    if classification.case is Case.TARGET and not any(section.kind is SectionKind.CURATED and section.key == key for section in sections):
        return (f"the section for {classification.version} is still to write: add a heading such as "
                f"'## {classification.version}' before its release")
    return None


def _listed(lead: str, problems: Sequence[str]) -> str:
    """Put each problem on its own line under the lead."""
    return "\n".join([f"{lead}:", *(f"- {problem}" for problem in problems)])


def _untagged(section: Section, key: VersionKey, unvalidated: Mapping[VersionKey, Boundary]) -> str:
    """Explain a released section no eligible release HEAD reaches names."""
    version = VersionToken(*key)
    only = unvalidated.get(key)
    if only is None:
        detail = f"section {version}: no eligible release HEAD reaches names this version"
    else:
        detail = f"section {version} is named only by {_tags(only.names)}, an unvalidated engine release"
    return located(section.path, section.line, detail)


def _released(sections: Sequence[Section], mode: Mode) -> list[tuple[Section, VersionKey]]:
    """Keep the released sections of the mode, each with its version key."""
    kind = _RELEASED[mode]
    return [(section, section.key) for section in sections if section.kind is kind and section.key is not None]


def _without_section(history: ReleaseHistoryResult, present: set[VersionKey], releases: set[VersionKey],
                     required: VersionToken | None) -> list[str]:
    """Name each eligible release HEAD reaches without a released section, then the required target without one."""
    problems = [f"release {entry.boundary.name} has no section" for entry in history.entries if entry.boundary.version.key not in present]
    if required is not None and required.key not in present and required.key not in releases:
        problems.append(f"release {required.core} being released has no section")
    return problems


def _without_release(released: Sequence[tuple[Section, VersionKey]], releases: set[VersionKey], history: ReleaseHistoryResult,
                     exempt: VersionKey | None) -> list[str]:
    """Name each released section, the exempt target's aside, that no eligible release HEAD reaches names."""
    unvalidated = {boundary.version.key: boundary for boundary in history.excluded}
    return [_untagged(section, key, unvalidated) for section, key in released if key not in releases and key != exempt]


def check_agreement(sections: Sequence[Section], history: ReleaseHistoryResult, *, target: VersionToken | None,
                    mode: Mode, at_release: bool) -> None:
    """Refuse released sections and releases that disagree, listing every mismatch in one failure.

    Args:
        sections: Every section of the source files, root and archives.
        history: The eligible releases HEAD reaches and the unvalidated ones it excludes.
        target: The version being prepared or released, exempt from the missing-tag direction, or `None`.
        mode: The changelog mode, which says what a released section is.
        at_release: Whether the target's section must already exist, as at release.

    Raises:
        ChangelogError: At least one mismatch, status 2.
    """
    released = _released(sections, mode)
    present = {key for _section, key in released}
    releases = {entry.boundary.version.key for entry in history.entries}
    exempt = None if target is None else target.key
    problems = [*_without_section(history, present, releases, target if at_release else None),
                *_without_release(released, releases, history, exempt)]
    if problems:
        raise ChangelogError(_listed(_DISAGREE, problems))


def check_released_sections(sections: Sequence[Section], history: ReleaseHistoryResult, *, target: VersionToken | None,
                            mode: Mode) -> None:
    """Refuse each released section no eligible release names, the target's aside, saying no release lacks one.

    Curated validation runs this direction alone when a file cannot be read whole, as the sections it hides could be
    the ones a release lacks (Step 9).

    Raises:
        ChangelogError: At least one released section without release, status 2, worded as `check_agreement` words it.
    """
    releases = {entry.boundary.version.key for entry in history.entries}
    problems = _without_release(_released(sections, mode), releases, history, None if target is None else target.key)
    if problems:
        raise ChangelogError(_listed(_DISAGREE, problems))


def check_duplicates(sections: Sequence[Section]) -> None:
    """Refuse two released sections of one version anywhere in the source files, naming every place.

    Raises:
        ChangelogError: At least one version has several released sections, status 2; equal bytes included.
    """
    places: dict[VersionKey, list[Section]] = {}
    for section in sections:
        if section.kind in _RELEASED_KINDS and section.key is not None:
            places.setdefault(section.key, []).append(section)
    problems = [f"{VersionToken(*key)}: {', '.join(f'{section.path}:{section.line}' for section in group)}"
                for key, group in places.items() if len(group) > 1]
    if problems:
        raise ChangelogError(_listed(_DUPLICATES, problems))


def _released_target(section: Section, classification: Classification) -> str:
    r"""Explain a released heading for the untagged target, the unreleased heading alone on the last line to copy.

    Both headings appear as written, never as Python literals, so a title such as `C:\SDK` keeps its one backslash.
    """
    first, ending, _rest = section.span.partition(b"\n")
    text = line_text(section.path, section.line, first + ending)
    unreleased = classification.heading(parse_generated(text).title)
    detail = (f"'{text}' is a released heading for {classification.version}, which no tag names yet: a release was "
              "interrupted after writing it, or the heading was edited by hand; restore version.txt and CHANGELOG.md "
              f"from the last commit, or change the heading back to this line:\n{unreleased}")
    return located(section.path, section.line, detail)


def check_target_heading(sections: Sequence[Section], classification: Classification) -> None:
    """Refuse a released-form heading for the target no tag names yet, in an ordinary refresh or a revision.

    Raises:
        ChangelogError: Such a heading exists, status 2, each one named with both causes and both ways out.
    """
    if classification.case is not Case.TARGET:
        return
    key = classification.version.key
    problems = [_released_target(section, classification) for section in sections
                if section.kind is SectionKind.RELEASED and section.key == key]
    if problems:
        raise ChangelogError("\n".join(problems))


# eof
