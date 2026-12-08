"""The version.txt version's case, refusal and notice, over the shared selector's answers.

Step 4 of v0.14.0 changelog-management (design "Classifying the version.txt
version"; requirement Q02 and Q08). Each history is declared on the
repository simulation and read through `release_history` and
`version_reservation`, as the engine reads them:

- Case 1: the tag of the version, two refs to one tag object, is on HEAD:
  nothing is refused and nothing is noticed, in either mode.
- Case 2: `0.14.0` with `v0.14.0`, a validated engine release, below HEAD
  and commits after it: a generated refresh is refused with status 2 naming
  the tag and pointing to `uver`; curated validation passes it with a notice
  pointing to `uver`.
- Case 3: `0.15.0-SNAPSHOT` with `v0.15.0` on a branch HEAD does not reach,
  or an unvalidated engine `v0.15.0` on, below or beside HEAD: refused in both
  modes with status 2, naming the tag and its state, and pointing to `crel`
  for an unvalidated release HEAD reaches, to `uver` otherwise.
- Case 4: no stable tag reserves the version, a snapshot marker on HEAD
  included: the unreleased heading takes the token's spelling, snapshot or
  untagged stable, and parses as the generated unreleased form; a curated
  section still to write is a notice, one already written is none.
- An ambiguous tag naming the version fails in every position: through the
  selector when HEAD reaches it, through the classification otherwise.
- The range baseline stays the eligible release, whatever tag reserves the
  version, and is `None` without one.
- Every combination of release class, reachability and HEAD position is
  classified in the requirement's order: only an eligible release HEAD
  reaches is case 1 or 2.
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.changelog_history_support import (
    AMBIGUOUS,
    HISTORICAL,
    UNVALIDATED,
    VALID,
    WORKSPACE_HALO,
    Repository,
    Tag,
    aliases,
    repository,
    tagger,
)
from tools.release_workflow.changelog.classification import (
    Case,
    Classification,
    classify,
    notice,
    refusal,
)
from tools.release_workflow.changelog.document import parse_curated_file
from tools.release_workflow.changelog.headings import SectionKind, parse_generated
from tools.release_workflow.changelog.settings import Mode
from tools.release_workflow.changelog.text import ChangelogError
from tools.release_workflow.git import TagRecord
from tools.release_workflow.sources.model import VersionToken
from tools.release_workflow.tags import BoundaryClass, RangeError, Reservation

if TYPE_CHECKING:
    from pathlib import Path

    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

_INVALID = 2
_RELEASE = VersionToken.parse("0.14.0")
_SNAPSHOT = VersionToken.parse("0.15.0-SNAPSHOT")
_NEXT = VersionToken(0, 15, 0)
_SIDE = {"s1": "c3"}
_UVER = "run uver to start the next version"
_ELSEWHERE = "the version is taken elsewhere: run uver to choose another version"
_RECOVER = "recover that release with crel before refreshing the changelog"


def _classified(repo: Repository, token: VersionToken) -> Classification:
    """Read the history and the reservation through the selector, then classify the token."""
    history, reservations = repo.observe(token)
    return classify(token, reservations, history)


def test_a_tag_on_head_is_case_1_with_nothing_refused(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """`v0.14.0` and `0.14.0`, one tag object on HEAD: case 1, its own baseline, no refusal and no notice."""
    tagged = aliases(["v0.14.0", "0.14.0"], "c3", date=tagger("2026-11-12T18:30"))
    repo = repository(git_sandbox, tmp_path, 3, [Tag("v0.13.0", "c1"), *tagged])
    found = _classified(repo, _RELEASE)
    assert (found.case, found.version, found.token, found.baseline) == (Case.ON_HEAD, _RELEASE, _RELEASE, "v0.14.0")
    assert [(item.tag.name, item.tag.tag_object, item.on_head) for item in found.reserving] == [
        ("v0.14.0", "t:v0.14.0", True), ("0.14.0", "t:v0.14.0", True)]
    stamp = found.reserving[0].tag.tagger_date
    assert stamp is not None
    assert stamp.calendar_date() == date(2026, 11, 12)
    for mode in Mode:
        assert (refusal(found, mode), notice(found, mode, ())) == (None, None)


def test_a_release_below_head_refuses_a_generated_refresh_and_notifies_curated(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """`0.14.0` with the validated `v0.14.0` three commits below HEAD: generated refused naming the tag; curated notified."""
    repo = repository(git_sandbox, tmp_path, 5, [Tag("v0.14.0", "c2", VALID)])
    found = _classified(repo, _RELEASE)
    assert (found.case, found.baseline) == (Case.BELOW_HEAD, "v0.14.0")
    refused = refusal(found, Mode.GENERATED)
    assert refused is not None
    assert (str(refused), refused.exit_code) == (
        "version.txt holds 0.14.0, already released by tag v0.14.0 below HEAD, with commits after it: a refresh would "
        f"rewrite a released version and stops before any write; {_UVER}", _INVALID)
    assert refusal(found, Mode.CURATED) is None
    assert notice(found, Mode.CURATED, ()) == f"version.txt holds 0.14.0, released by tag v0.14.0 below HEAD, with commits after it; {_UVER}"
    assert notice(found, Mode.GENERATED, ()) is None


@pytest.mark.parametrize(("declared", "state"), [
    (Tag("v0.15.0", "s1"), f"which HEAD does not reach; {_ELSEWHERE}"),
    (Tag("v0.15.0", "c4", UNVALIDATED), f"an unvalidated engine release; {_RECOVER}"),
    (Tag("v0.15.0", "c3", UNVALIDATED), f"an unvalidated engine release; {_RECOVER}"),
    (Tag("v0.15.0", "s1", UNVALIDATED), f"an unvalidated engine release HEAD does not reach; {_ELSEWHERE}"),
])
def test_a_version_reserved_elsewhere_is_refused_in_both_modes(git_sandbox: GitSandbox, tmp_path: Path, declared: Tag, state: str) -> None:
    """Case 3 names the tag and its state in both modes, and keeps `v0.14.0` as the range baseline."""
    repo = repository(git_sandbox, tmp_path, 4, [Tag("v0.14.0", "c2"), declared], side=_SIDE)
    found = _classified(repo, _SNAPSHOT)
    assert (found.case, found.version, found.token, found.baseline) == (Case.RESERVED, _NEXT, _SNAPSHOT, "v0.14.0")
    for mode in Mode:
        refused = refusal(found, mode)
        assert refused is not None
        assert (str(refused), refused.exit_code) == (f"version.txt holds 0.15.0-SNAPSHOT, but 0.15.0 is reserved by tag v0.15.0, {state}", _INVALID)
        assert notice(found, mode, ()) is None


def test_two_aliases_on_another_branch_are_named_together(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """Both refs of the release HEAD does not reach are named, sorted."""
    repo = repository(git_sandbox, tmp_path, 4, [Tag("v0.14.0", "c2"), *aliases(["v0.15.0", "0.15.0"], "s1", shared=False)], side=_SIDE)
    found = _classified(repo, _SNAPSHOT)
    assert [item.tag.tag_object for item in found.reserving] == ["t:v0.15.0", "t:0.15.0"]
    refused = refusal(found, Mode.GENERATED)
    assert refused is not None
    assert str(refused) == f"version.txt holds 0.15.0-SNAPSHOT, but 0.15.0 is reserved by tags 0.15.0 and v0.15.0, which HEAD does not reach; {_ELSEWHERE}"


@pytest.mark.parametrize(("written", "heading"), [
    ("0.15.0-SNAPSHOT", "## [v0.15.0-SNAPSHOT unreleased] Next Steps"),
    ("0.15.0", "## [v0.15.0 unreleased] Next Steps"),
])
def test_an_unreserved_version_is_the_target_with_the_token_spelling(git_sandbox: GitSandbox, tmp_path: Path, written: str, heading: str) -> None:
    """Case 4: the marker on HEAD reserves nothing; the heading keeps the token's spelling and parses as unreleased."""
    repo = repository(git_sandbox, tmp_path, 4, [Tag("v0.14.0", "c2"), Tag("v0.15.0-SNAPSHOT", "c4", None)])
    token = VersionToken.parse(written)
    found = _classified(repo, token)
    assert (found.case, found.version, found.reserving, found.baseline) == (Case.TARGET, _NEXT, (), "v0.14.0")
    assert found.heading("Next Steps") == heading
    parsed = parse_generated(found.heading())
    assert (parsed.kind, parsed.key, parsed.snapshot, parsed.title) == (SectionKind.UNRELEASED, _NEXT.key, token.snapshot, "")
    for mode in Mode:
        assert refusal(found, mode) is None
    assert notice(found, Mode.GENERATED, ()) is None


def test_a_curated_target_without_its_section_is_a_notice(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """workspace-halo at `0.0.25-SNAPSHOT`: a notice until `## 0.0.25` is written, none after."""
    found = _classified(repository(git_sandbox, tmp_path, 5, WORKSPACE_HALO), VersionToken.parse("0.0.25-SNAPSHOT"))
    assert (found.case, found.baseline) == (Case.TARGET, "v0.0.24")
    pending = parse_curated_file("CHANGELOG.md", b"# Changelog\n\n## Unreleased\n\n## 0.0.24\n\n- Stop windows from taking turns.\n")
    assert notice(found, Mode.CURATED, pending.sections) == (
        "the section for 0.0.25 is still to write: add a heading such as '## 0.0.25' before its release")
    written = parse_curated_file("CHANGELOG.md", b"# Changelog\n\n## 0.0.25\n\n- Next.\n\n## 0.0.24\n")
    assert notice(found, Mode.CURATED, written.sections) is None


@pytest.mark.parametrize("commit", ["c4", "c3", "s1"])
def test_an_ambiguous_tag_fails_in_every_position(git_sandbox: GitSandbox, tmp_path: Path, commit: str) -> None:
    """On HEAD, below it or beside it, an ambiguous `v0.15.0` fails with status 2, naming it."""
    repo = repository(git_sandbox, tmp_path, 4, [Tag("v0.14.0", "c2"), Tag("v0.15.0", commit, AMBIGUOUS)], side=_SIDE)
    with pytest.raises((RangeError, ChangelogError), match=r"ambiguous release.*correct its annotation") as caught:
        _classified(repo, _SNAPSHOT)
    assert ("v0.15.0" in str(caught.value), caught.value.exit_code) == (True, _INVALID)


def test_the_classification_names_an_ambiguous_tag_beside_head(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """The selector passes a history HEAD's ambiguous neighbor is not part of; the classification refuses it."""
    repo = repository(git_sandbox, tmp_path, 4, [Tag("v0.14.0", "c2"), Tag("v0.15.0", "s1", AMBIGUOUS)], side=_SIDE)
    with pytest.raises(ChangelogError) as caught:
        _classified(repo, _SNAPSHOT)
    assert str(caught.value) == ("version.txt holds 0.15.0-SNAPSHOT, but 0.15.0 is named by tag v0.15.0, an ambiguous release: "
                                 "correct its annotation before refreshing the changelog")


@pytest.mark.parametrize(("position", "case"), [
    ((BoundaryClass.ELIGIBLE, True, True), Case.ON_HEAD),
    ((BoundaryClass.ELIGIBLE, True, False), Case.BELOW_HEAD),
    ((BoundaryClass.ELIGIBLE, False, False), Case.RESERVED),
    ((BoundaryClass.INELIGIBLE, True, True), Case.RESERVED),
    ((BoundaryClass.INELIGIBLE, True, False), Case.RESERVED),
    ((BoundaryClass.INELIGIBLE, False, False), Case.RESERVED),
])
def test_the_first_matching_case_decides(git_sandbox: GitSandbox, tmp_path: Path, position: tuple[BoundaryClass, bool, bool], case: Case) -> None:
    """Class, reachability and HEAD position: only an eligible release HEAD reaches is case 1 or 2; no eligible release, no baseline."""
    history, nothing = repository(git_sandbox, tmp_path, 2, []).observe(_SNAPSHOT)
    record = TagRecord("v0.15.0", "tag", "c2", HISTORICAL, None, "t:v0.15.0")
    found = classify(_SNAPSHOT, [Reservation(record, *position)], history)
    assert (nothing, found.case, found.baseline) == ((), case, None)


# eof
