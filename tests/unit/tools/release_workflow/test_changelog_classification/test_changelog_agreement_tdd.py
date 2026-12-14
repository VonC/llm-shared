"""Releases and sections must agree; duplicates and the released-form target heading stop the run.

Step 4 of v0.14.0 changelog-management (design "Releases and sections must
agree"; design decision Q08; requirement Q05 and Q08). Sections come from
the document model and the history from the shared selector:

- One failure lists every mismatch at once: a release without a section, a
  section no eligible release HEAD reaches names (no tag at all, or only a
  tag HEAD does not reach), and a section named only by an unvalidated
  engine release. Unreleased sections and headings naming no version are
  left out.
- The target's section is the exception for the missing-tag direction: the
  created release section at release, and a curated forthcoming `## 0.0.25`.
  At release the target's section is required. `check_released_sections`
  (Step 9), for sections that may be incomplete, says no release or target
  lacks one, while a section no release names still fails and the target's
  stays exempt.
- workspace-halo's curated sections `0.0.19` to `0.0.1` are all named, while
  its unprefixed `0.0.21` counts as an ordinary release.
- Two released sections of one version, in two files or in one, generated
  or curated, are refused naming every place, even when their bytes are
  equal; unreleased sections and headings naming no version are no
  duplicates.
- A released-form heading for the untagged target names both causes and
  both ways out, with the unreleased heading alone on its last line, as
  written, ready to copy (a backslash in the title stays one backslash);
  the agreement check itself accepts it. An unreleased heading, a curated
  heading and a version that has its tag pass.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.changelog_history_support import (
    UNVALIDATED,
    WORKSPACE_HALO,
    Tag,
    repository,
)
from tests.unit.tools.release_workflow.changelog_support import (
    archive_range,
    archive_text,
    released,
    root_text,
    unreleased,
)
from tools.release_workflow.changelog.classification import (
    Case,
    check_agreement,
    check_duplicates,
    check_released_sections,
    check_target_heading,
    classify,
)
from tools.release_workflow.changelog.document import (
    parse_curated_file,
    parse_generated_file,
)
from tools.release_workflow.changelog.settings import Mode
from tools.release_workflow.changelog.text import ChangelogError
from tools.release_workflow.sources.model import VersionToken

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from tests.unit.tools.release_workflow.changelog_history_support import Repository
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow.changelog.document import Section
    from tools.release_workflow.changelog.headings import VersionKey
    from tools.release_workflow.tags import ReleaseHistoryResult

_ROOT = "CHANGELOG.md"
_ARCHIVE = archive_range("0.1.0", "0.13.9")
_TARGET = VersionToken.parse("0.15.0-SNAPSHOT")
_DISAGREE = ("the released sections disagree with the releases HEAD reaches: each eligible release needs its section, "
             "and each released section an eligible release tag HEAD reaches:")
_DUPLICATES = ("several released sections name one version, and the engine never chooses between them, even identical "
               "ones: keep one section per version:")
_UNTAGGED = "no eligible release HEAD reaches names this version"


def _generated(*sections: str) -> tuple[Section, ...]:
    """Parse a generated root holding the sections, in order."""
    return parse_generated_file(_ROOT, root_text(sections).encode()).sections


def _curated(versions: Sequence[str]) -> tuple[Section, ...]:
    """Parse a curated root: `## Unreleased`, then one `## X.Y.Z` section with one note per version."""
    text = "# Changelog\n\n## Unreleased\n\n" + "".join(f"## {version}\n\n- Note for {version}.\n\n" for version in versions)
    return parse_curated_file(_ROOT, text.encode()).sections


def _lines(sections: Sequence[Section]) -> dict[VersionKey | None, int]:
    """Map each section's version key to its heading line, the last one winning."""
    return {section.key: section.line for section in sections}


def _history(repo: Repository) -> ReleaseHistoryResult:
    """Read the release history through the selector."""
    history, _ = repo.observe(_TARGET)
    return history


def test_every_mismatch_is_listed_at_once(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """A missing `v0.12.0` section, `0.14.0` named only by an unvalidated release, `0.11.0` beside HEAD and untagged `0.10.0`."""
    declared = [Tag("v0.12.0", "c1"), Tag("v0.13.0", "c2"), Tag("v0.14.0", "c3", UNVALIDATED), Tag("v0.11.0", "s1")]
    history = _history(repository(git_sandbox, tmp_path, 4, declared, side={"s1": "c1"}))
    sections = _generated(unreleased("0.15.0-SNAPSHOT"), released("0.14.0"), released("0.13.0"), released("0.11.0"), released("0.10.0"))
    line = _lines(sections)
    with pytest.raises(ChangelogError) as caught:
        check_agreement(sections, history, target=_TARGET, mode=Mode.GENERATED, at_release=False)
    assert (str(caught.value), caught.value.exit_code) == ("\n".join([
        _DISAGREE,
        "- release v0.12.0 has no section",
        f"- CHANGELOG.md:{line[0, 14, 0]}: section 0.14.0 is named only by tag v0.14.0, an unvalidated engine release",
        f"- CHANGELOG.md:{line[0, 11, 0]}: section 0.11.0: {_UNTAGGED}",
        f"- CHANGELOG.md:{line[0, 10, 0]}: section 0.10.0: {_UNTAGGED}",
    ]), 2)


def test_sections_across_the_root_and_an_archive_agree(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """Each release has one section, in the root or the archive; the target's unreleased section needs no tag."""
    history = _history(repository(git_sandbox, tmp_path, 3, [Tag("v0.13.0", "c1"), Tag("v0.14.0", "c2")]))
    root = parse_generated_file(_ROOT, root_text([unreleased("0.15.0-SNAPSHOT"), released("0.14.0")], [_ARCHIVE]).encode())
    archive = parse_generated_file(_ARCHIVE.file, archive_text(_ARCHIVE, [released("0.13.0")]).encode())
    check_agreement((*root.sections, *archive.sections), history, target=_TARGET, mode=Mode.GENERATED, at_release=False)


def test_the_created_release_section_is_accepted_and_required_at_release(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """At release, `0.15.0` has its section before its tag exists; without it the run stops naming it."""
    history = _history(repository(git_sandbox, tmp_path, 3, [Tag("v0.14.0", "c2")]))
    release = VersionToken.parse("0.15.0")
    created = _generated(released("0.15.0", "Stopwatch Two", date="2026-12-08"), released("0.14.0"))
    check_agreement(created, history, target=release, mode=Mode.GENERATED, at_release=True)
    missing = _generated(released("0.14.0"))
    with pytest.raises(ChangelogError) as caught:
        check_agreement(missing, history, target=release, mode=Mode.GENERATED, at_release=True)
    assert str(caught.value) == f"{_DISAGREE}\n- release 0.15.0 being released has no section"
    check_agreement(missing, history, target=_TARGET, mode=Mode.GENERATED, at_release=False)


def test_sections_that_may_be_incomplete_still_name_each_one_without_release(git_sandbox: GitSandbox,
                                                                              tmp_path: Path) -> None:
    """Step 9: `v0.12.0` is not said to lack a section; the untagged `0.10.0` is named, the target's `0.15.0` exempt."""
    history = _history(repository(git_sandbox, tmp_path, 3, [Tag("v0.12.0", "c1"), Tag("v0.13.0", "c2")]))
    sections = _generated(released("0.15.0"), released("0.13.0"), released("0.10.0"))
    release = VersionToken.parse("0.15.0")
    with pytest.raises(ChangelogError) as caught:
        check_released_sections(sections, history, target=release, mode=Mode.GENERATED)
    assert str(caught.value) == f"{_DISAGREE}\n- CHANGELOG.md:{_lines(sections)[0, 10, 0]}: section 0.10.0: {_UNTAGGED}"
    check_released_sections(sections[:2], history, target=release, mode=Mode.GENERATED)


def test_a_tagged_target_needs_no_second_report_at_release(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """A release version that already has its tag is reported once, as a release without a section."""
    history = _history(repository(git_sandbox, tmp_path, 3, [Tag("v0.14.0", "c2")]))
    with pytest.raises(ChangelogError) as caught:
        check_agreement((), history, target=VersionToken.parse("0.14.0"), mode=Mode.GENERATED, at_release=True)
    assert str(caught.value) == f"{_DISAGREE}\n- release v0.14.0 has no section"


def test_a_curated_forthcoming_section_is_accepted_only_as_the_target(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """`## 0.0.25` written before its release passes for the target `0.0.25`, and fails without a target."""
    history = _history(repository(git_sandbox, tmp_path, 5, WORKSPACE_HALO))
    sections = _curated(["0.0.25", "0.0.24", "0.0.23", "0.0.22", "0.0.21", "0.0.20"])
    target = VersionToken.parse("0.0.25-SNAPSHOT")
    check_agreement(sections, history, target=target, mode=Mode.CURATED, at_release=False)
    with pytest.raises(ChangelogError) as caught:
        check_agreement(sections, history, target=None, mode=Mode.CURATED, at_release=False)
    assert str(caught.value) == f"{_DISAGREE}\n- CHANGELOG.md:{_lines(sections)[0, 0, 25]}: section 0.0.25: {_UNTAGGED}"


def test_workspace_halo_names_its_untagged_sections(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """Tags from `v0.0.20` against sections down to `0.0.1`: `0.0.19` to `0.0.1` named, the unprefixed `0.0.21` accepted."""
    history = _history(repository(git_sandbox, tmp_path, 5, WORKSPACE_HALO))
    sections = _curated([f"0.0.{patch}" for patch in range(24, 0, -1)])
    line = _lines(sections)
    with pytest.raises(ChangelogError) as caught:
        check_agreement(sections, history, target=VersionToken.parse("0.0.25-SNAPSHOT"), mode=Mode.CURATED, at_release=False)
    named = [f"- CHANGELOG.md:{line[0, 0, patch]}: section 0.0.{patch}: {_UNTAGGED}" for patch in range(19, 0, -1)]
    assert str(caught.value) == "\n".join([_DISAGREE, *named])


def test_duplicates_with_equal_bytes_are_refused_naming_both_places() -> None:
    """`0.13.0` in the root and, byte for byte, in the archive: both places named, both texts kept."""
    root = parse_generated_file(_ROOT, root_text([released("0.14.0"), released("0.13.0")], [_ARCHIVE]).encode())
    archive = parse_generated_file(_ARCHIVE.file, archive_text(_ARCHIVE, [released("0.13.0"), released("0.12.0")]).encode())
    assert root.sections[1].span == archive.sections[0].span
    with pytest.raises(ChangelogError) as caught:
        check_duplicates((*root.sections, *archive.sections))
    assert (str(caught.value), caught.value.exit_code) == (
        f"{_DUPLICATES}\n- 0.13.0: CHANGELOG.md:{root.sections[1].line}, {_ARCHIVE.file}:{archive.sections[0].line}", 2)


def test_every_duplicated_version_is_named_with_every_place() -> None:
    """A curated `0.0.24` three times and `0.0.23` twice in one file: both versions, every line."""
    sections = _curated(["0.0.24", "0.0.24", "0.0.23", "0.0.24", "0.0.23", "0.0.22"])
    places = [section.line for section in sections]
    with pytest.raises(ChangelogError) as caught:
        check_duplicates(sections)
    assert str(caught.value) == "\n".join([
        _DUPLICATES,
        f"- 0.0.24: CHANGELOG.md:{places[1]}, CHANGELOG.md:{places[2]}, CHANGELOG.md:{places[4]}",
        f"- 0.0.23: CHANGELOG.md:{places[3]}, CHANGELOG.md:{places[5]}",
    ])


def test_unreleased_sections_and_headings_without_version_are_no_duplicates() -> None:
    """Two unreleased `0.15.0-SNAPSHOT` sections, and two `## Unreleased` headings, pass."""
    check_duplicates(_generated(unreleased("0.15.0-SNAPSHOT"), unreleased("0.15.0-SNAPSHOT"), released("0.14.0")))
    text = b"# Changelog\n\n## Unreleased\n\n## Unreleased\n\n## 0.0.24\n"
    check_duplicates(parse_curated_file(_ROOT, text).sections)


def test_a_released_heading_for_the_untagged_target_names_both_causes(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    r"""`## [v0.15.0] - ...` while `version.txt` holds `0.15.0-SNAPSHOT`: the agreement accepts it, the safeguard stops it.

    The title `Stopwatch Two in C:\SDK` keeps its one backslash in both headings, and the unreleased heading is
    alone on the last line, so it can be copied as is.
    """
    repo = repository(git_sandbox, tmp_path, 3, [Tag("v0.14.0", "c2")])
    history, reservations = repo.observe(_TARGET)
    found = classify(_TARGET, reservations, history)
    assert found.case is Case.TARGET
    sections = _generated(released("0.15.0", r"Stopwatch Two in C:\SDK", date="2026-12-08"), released("0.14.0"))
    check_agreement(sections, history, target=_TARGET, mode=Mode.GENERATED, at_release=False)
    with pytest.raises(ChangelogError) as caught:
        check_target_heading(sections, found)
    assert (str(caught.value), caught.value.exit_code) == (
        f"CHANGELOG.md:{sections[0].line}: '## [v0.15.0] - 2026-12-08 - Stopwatch Two in C:\\SDK' is a released heading "
        "for 0.15.0, which no tag names yet: a release was interrupted after writing it, or the heading was edited by "
        "hand; restore version.txt and CHANGELOG.md from the last commit, or change the heading back to this line:\n"
        r"## [v0.15.0-SNAPSHOT unreleased] Stopwatch Two in C:\SDK", 2)
    assert str(caught.value).splitlines()[-1].count("\\") == 1


def test_a_dateless_released_target_heading_without_title_gets_the_bare_unreleased_form(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """`## [v0.15.0] -` with `version.txt` at `0.15.0`: the way out is `## [v0.15.0 unreleased]`."""
    token = VersionToken.parse("0.15.0")
    history, reservations = repository(git_sandbox, tmp_path, 3, [Tag("v0.14.0", "c2")]).observe(token)
    sections = parse_generated_file(_ROOT, root_text(["## [v0.15.0] -\n\n- Notes.\n\n", released("0.14.0")]).encode()).sections
    with pytest.raises(ChangelogError) as caught:
        check_target_heading(sections, classify(token, reservations, history))
    assert str(caught.value).splitlines()[-1] == "## [v0.15.0 unreleased]"


def test_unreleased_curated_and_tagged_headings_pass_the_safeguard(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """The unreleased target heading, a curated `## 0.15.0` and a released `0.14.0` on HEAD are not interrupted releases."""
    repo = repository(git_sandbox, tmp_path, 3, [Tag("v0.14.0", "c3")])
    history, reservations = repo.observe(_TARGET)
    target = classify(_TARGET, reservations, history)
    check_target_heading(_generated(unreleased("0.15.0-SNAPSHOT"), released("0.14.0")), target)
    check_target_heading(parse_curated_file(_ROOT, b"# Changelog\n\n## 0.15.0\n").sections, target)
    released_version = VersionToken.parse("0.14.0")
    history, reservations = repo.observe(released_version)
    on_head = classify(released_version, reservations, history)
    assert on_head.case is Case.ON_HEAD
    check_target_heading(_generated(released("0.14.0")), on_head)


# eof
