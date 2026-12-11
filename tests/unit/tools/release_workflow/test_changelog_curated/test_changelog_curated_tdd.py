"""Curated validation in the design's order, release validation and the read-only lookup.

Step 9 of v0.14.0 changelog-management (design "Curated validation", "Curated
checks and their order" and "Read-only lookup in a curated changelog";
requirement Q08, Q09 and Q22). Each project is written under `tmp_path`, its
`version.txt` holding `0.0.25-SNAPSHOT` unless stated, workspace-halo's tags
declared on the repository simulation with HEAD one commit after `v0.0.24`,
then read through `read_inputs` as curated mode reads it:

- A passing set gives the number of version sections checked; an empty
  `## Unreleased` is kept and not counted; `0.0.25-SNAPSHOT` without its
  section is a notice; a written `## 0.0.25` needs no tag yet; a release
  below HEAD is a notice; a version reserved elsewhere or an ambiguous tag
  fails.
- A `## 0.0.24` inside a fenced block beside the real one is no duplicate,
  even when the sample holds `> ~~~` (round 3 of code review): validation
  passes and the lookup prints the real section; a fenced `## 0.0.25` alone,
  or `## [0.0.25 notes`, satisfies no release check, the bad heading named
  with the four forms.
- Versions named twice are named with each place and their expected file;
  misplaced sections with their expected file; a section in a gap with the
  sections around it; sections out of newest-first order by line.
- Every failure is collected in one error, in the design's order.
- Release validation requires the release version's section even from a
  snapshot `version.txt`, and gives no notice.
- workspace-halo as it is fails naming `0.0.19` to `0.0.1`, every file
  intact.
- A missing root, or a fenced block left open, is named first; the other
  checks still run on the lines read: headings above the fence, each
  section shown that no release names, the target's still exempt, while no
  release is said to lack a section; the order of a readable root, the
  classification, and links only from files read whole.
- The lookup prints a section with LF, every other byte kept, from the root
  or its destination archive, without any other check, and names the files
  searched when the section is missing. Since code review round 1 of Step
  13, `lookup_section`, the command's lookup, passes the same cases, and
  finds a section of the root without opening an unreadable archive. Since
  round 2, both refuse a found section that is not UTF-8, naming its line and byte,
  and `lookup_section` parses each file once for a missing section.
- Isolation: `changelog-header.md`, both rules files and `cliff.toml` are
  never opened, and nothing is created.
"""

from __future__ import annotations

import builtins
import io
from pathlib import Path
from typing import TYPE_CHECKING, cast

import pytest

from tests.unit.tools.release_workflow.changelog_history_support import (
    AMBIGUOUS,
    WORKSPACE_HALO,
    Tag,
    repository,
)
from tests.unit.tools.release_workflow.changelog_support import (
    CuratedProject,
    curated_inputs,
    curated_settings,
    encoded,
    write_project,
)
from tools.release_workflow.changelog import curated
from tools.release_workflow.changelog.curated import (
    CuratedReport,
    lookup,
    lookup_section,
    read_files,
    read_inputs,
    validate,
)
from tools.release_workflow.changelog.document import read_curated_file
from tools.release_workflow.changelog.text import ChangelogError, LineEnding
from tools.release_workflow.sources.model import FileView, VersionToken

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow.changelog.document import CuratedRead
    from tools.release_workflow.changelog.settings import ChangelogSettings

    _LookUp = Callable[[Path, ChangelogSettings, VersionToken], bytes]

_INVALID = 2
_HALO = ("0.0.24", "0.0.23", "0.0.22", "0.0.21", "0.0.20")
_ARCHIVE = "docs/CHANGELOG.v0.0.1-v0.0.21.md"
_ARCHIVED = curated_settings(("0.0.1", "0.0.21"), recent_from="0.0.22")
_LINKED_ROOT = f"# Changelog\n\nOlder releases: [v0.0.1 to v0.0.21]({_ARCHIVE})\n\n"
_ARCHIVE_HEAD = "# Changelog v0.0.1 to v0.0.21\n\nNewer releases: [CHANGELOG.md](../CHANGELOG.md)\n\n"
_RELEASE = VersionToken.parse("0.0.25")
_TARGET_NOTICE = "the section for 0.0.25 is still to write: add a heading such as '## 0.0.25' before its release"
_HEADINGS = "headings outside the curated forms name no version, so no release check counts them"
_FORMS = ("looks versioned but fits none of the four curated forms, starting the line: ## X.Y.Z, ## vX.Y.Z, ## [X.Y.Z] "
          "or ## [vX.Y.Z], optionally followed by whitespace and free text")
_DUPLICATES = ("several sections name one version, and the engine never chooses between them; keep one section per "
               "version, in the file .release.ini gives it")
_DISAGREE = ("the released sections disagree with the releases HEAD reaches: each eligible release needs its section, "
             "and each released section an eligible release tag HEAD reaches")
_MISPLACED = "sections sit outside the file .release.ini gives their version; move each one there by hand"
_ORDER = "version sections run newest first in each file; reorder these by hand"
_LINKS = "the root and its archives need a working relative Markdown link to each other, outside code"
_UNREADABLE = ("the curated changelog cannot be read whole, so no release is said to lack a section and the other "
               "checks cover only the lines read")
_RESERVED = ("version.txt holds 0.0.25-SNAPSHOT, but 0.0.25 is reserved by tag v0.0.25, which HEAD does not reach; the "
             "version is taken elsewhere: run uver to choose another version")
_ELSEWHERE = (*WORKSPACE_HALO, Tag("v0.0.25", "s1"))
_MISSING_ROOT = ("CHANGELOG.md does not exist: curated mode checks the changelog written by hand; create it with one "
                 "section per release, such as '## 0.0.25'")
_UNTAGGED = "no eligible release HEAD reaches names this version"
_NO_RELEASE_SECTION = f"{_DISAGREE}:\n- release 0.0.25 being released has no section"
_SENTINELS = {"changelog-header.md": "# Header\n", ".changelog-fixes.toml": "[[rule]]\n", ".changelog.fixes": "s/a/b/\n",
              "cliff.toml": "[changelog]\n"}


def _section(version: str) -> str:
    """Write a curated section: its heading, an empty line, one note and an empty line."""
    return f"## {version}\n\n- Notes for {version}.\n\n"


def _changelog(*versions: str, head: str = "# Changelog\n\n") -> str:
    """Write a curated file: the head, then one section per version in the order given."""
    return head + "".join(_section(version) for version in versions)


def _failure(sandbox: GitSandbox, root: Path, project: CuratedProject, release: VersionToken | None = None) -> str:
    """Validate the project, expecting one status 2 failure, and return its message."""
    inputs = curated_inputs(sandbox, root, project)
    with pytest.raises(ChangelogError) as caught:
        validate(inputs, release_version=release)
    assert caught.value.exit_code == _INVALID
    return str(caught.value)


def _files(root: Path, files: Mapping[str, str], ending: LineEnding = LineEnding.LF) -> Path:
    """Write the files under `root` without any history, for a lookup."""
    write_project(root, files, version="0.0.25-SNAPSHOT", ending=ending)
    return root


def _read_then_look_up(root: Path, settings: ChangelogSettings, version: VersionToken) -> bytes:
    """Read the root and every declared archive, then look the section up."""
    return lookup(read_files(root, settings, FileView()), version)


def _look_up_lazily(root: Path, settings: ChangelogSettings, version: VersionToken) -> bytes:
    """Look the section up reading only the root, then the destination archive when needed: the command's lookup."""
    return lookup_section(root, settings, FileView(), version)


_LOOKUPS = pytest.mark.parametrize("look_up", [_read_then_look_up, _look_up_lazily], ids=["read-then-look-up", "lookup-section"])


@pytest.mark.parametrize("ending", list(LineEnding))
def test_a_snapshot_target_without_its_section_passes_with_a_notice(git_sandbox: GitSandbox, tmp_path: Path,
                                                                    ending: LineEnding) -> None:
    """Five version sections counted, the empty `## Unreleased` kept and not counted, the target's section a notice."""
    text = _changelog(*_HALO, head="# Changelog\n\n## Unreleased\n\n")
    report = validate(curated_inputs(git_sandbox, tmp_path, CuratedProject({"CHANGELOG.md": text}, ending=ending)))
    assert report == CuratedReport(5, (_TARGET_NOTICE,))
    assert (tmp_path / "CHANGELOG.md").read_bytes() == encoded(text, ending)


def test_a_written_target_section_needs_no_tag(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """`## 0.0.25` written before its release passes the history check and silences the notice."""
    project = CuratedProject({"CHANGELOG.md": _changelog("0.0.25", *_HALO)})
    assert validate(curated_inputs(git_sandbox, tmp_path, project)) == CuratedReport(6, ())


def test_a_release_below_head_is_a_notice(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """`0.0.24` with commits after `v0.0.24`: the section exists, and a notice points to `uver`."""
    project = CuratedProject({"CHANGELOG.md": _changelog(*_HALO)}, version="0.0.24")
    notice = "version.txt holds 0.0.24, released by tag v0.0.24 below HEAD, with commits after it; run uver to start the next version"
    assert validate(curated_inputs(git_sandbox, tmp_path, project)) == CuratedReport(5, (notice,))


@pytest.mark.parametrize(("annotation", "expected"), [
    (None, _RESERVED),
    (AMBIGUOUS, "version.txt holds 0.0.25-SNAPSHOT, but 0.0.25 is named by tag v0.0.25, an ambiguous release: correct "
                "its annotation before refreshing the changelog"),
])
def test_a_version_tagged_elsewhere_fails_the_classification(git_sandbox: GitSandbox, tmp_path: Path, annotation: str | None,
                                                             expected: str) -> None:
    """`v0.0.25` on a side branch: reserved by a lightweight tag HEAD does not reach, or an ambiguous release."""
    declared = (*WORKSPACE_HALO, Tag("v0.0.25", "s1", annotation))
    project = CuratedProject({"CHANGELOG.md": _changelog(*_HALO)}, declared=declared, side={"s1": "c3"})
    assert _failure(git_sandbox, tmp_path, project) == expected


def test_a_fenced_heading_beside_the_real_one_is_no_duplicate(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """An example `## 0.0.24` inside a fence is content of the real section."""
    head = "# Changelog\n\n## 0.0.24\n\n```text\n## 0.0.24\n```\n\n"
    project = CuratedProject({"CHANGELOG.md": _changelog(*_HALO[1:], head=head)})
    assert validate(curated_inputs(git_sandbox, tmp_path, project)) == CuratedReport(5, (_TARGET_NOTICE,))


def test_a_quote_marker_inside_a_fence_keeps_its_sample_fenced(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """Round 3 of code review: `> ~~~` inside a top-level sample closes nothing, so its heading and link stay code.

    The real fence closes the sample; the real archive link and the real `## 0.0.24` after it are read, the lookup
    printing the real section, not the sample's.
    """
    sample = f"# Changelog\n\n~~~markdown\n> ~~~\n## 0.0.24\n\n- Sample.\n\n[old]({_ARCHIVE})\n~~~\n\n"
    root = _changelog(*_HALO[:3], head=sample + f"Older releases: [v0.0.1 to v0.0.21]({_ARCHIVE})\n\n")
    files = {"CHANGELOG.md": root, _ARCHIVE: _changelog(*_HALO[3:], head=_ARCHIVE_HEAD)}
    inputs = curated_inputs(git_sandbox, tmp_path, CuratedProject(files, _ARCHIVED))
    assert validate(inputs) == CuratedReport(5, (_TARGET_NOTICE,))
    assert lookup(inputs.files, VersionToken.parse("0.0.24")) == _section("0.0.24").encode()


def test_a_fenced_heading_alone_satisfies_no_release_check(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """At release of `0.0.25`, a fenced `## 0.0.25` is no section."""
    project = CuratedProject({"CHANGELOG.md": _changelog(*_HALO, head="# Changelog\n\n```text\n## 0.0.25\n```\n\n")})
    assert _failure(git_sandbox, tmp_path, project, _RELEASE) == _NO_RELEASE_SECTION


def test_a_malformed_bracket_is_named_and_satisfies_nothing(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """`## [0.0.25 notes` is named with the four forms, then the release still lacks its section."""
    project = CuratedProject({"CHANGELOG.md": _changelog(*_HALO, head="# Changelog\n\n## [0.0.25 notes\n\n")})
    expected = f"{_HEADINGS}:\n- CHANGELOG.md:3: '## [0.0.25 notes': {_FORMS}\n{_NO_RELEASE_SECTION}"
    assert _failure(git_sandbox, tmp_path, project, _RELEASE) == expected


def test_versions_named_twice_are_named_with_their_expected_file(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """`0.0.21` in the root and in its archive: both places, the archive expected, the root copy misplaced."""
    files = {"CHANGELOG.md": _changelog(*_HALO[:4], head=_LINKED_ROOT), _ARCHIVE: _changelog(*_HALO[3:], head=_ARCHIVE_HEAD)}
    expected = (f"{_DUPLICATES}:\n- 0.0.21: CHANGELOG.md:17, {_ARCHIVE}:5; it belongs in {_ARCHIVE}\n"
                f"{_MISPLACED}:\n- CHANGELOG.md:17: section 0.0.21 belongs in {_ARCHIVE}")
    assert _failure(git_sandbox, tmp_path, CuratedProject(files, _ARCHIVED)) == expected


def test_a_version_named_twice_in_a_gap_says_so(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """`0.0.21` twice in the root while no range holds it: both places, then the gap of each."""
    settings = curated_settings(("0.0.1", "0.0.19"), recent_from="0.0.22")
    message = _failure(git_sandbox, tmp_path, CuratedProject({"CHANGELOG.md": _changelog(*_HALO[:4], "0.0.21")}, settings))
    assert message.splitlines()[:2] == [f"{_DUPLICATES}:",
                                        "- 0.0.21: CHANGELOG.md:15, CHANGELOG.md:19; it lies in a gap of .release.ini"]


def test_sections_out_of_order_are_named_by_line(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """`0.0.23` after `0.0.22` on line 11."""
    project = CuratedProject({"CHANGELOG.md": _changelog("0.0.24", "0.0.22", "0.0.23", "0.0.21", "0.0.20")})
    assert _failure(git_sandbox, tmp_path, project) == f"{_ORDER}:\n- CHANGELOG.md:11: 0.0.23 comes after 0.0.22"


def test_a_section_in_a_gap_is_named_with_the_sections_around_it(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """With archives up to `0.0.19` and `recent-from = 0.0.22`, `0.0.21` and `0.0.20` lie in a gap."""
    settings = curated_settings(("0.0.1", "0.0.19"), recent_from="0.0.22")
    around = ("which comes after [changelog-archive:0.0.1-0.0.19] (to=0.0.19) and before [changelog] recent-from=0.0.22; "
              "widen one of them to hold it or declare an archive range for it, then rerun")
    expected = (f"{_MISPLACED}:\n"
                f"- CHANGELOG.md:15: version 0.0.21 lies in a gap of .release.ini: no archive range holds 0.0.21, {around}\n"
                f"- CHANGELOG.md:19: version 0.0.20 lies in a gap of .release.ini: no archive range holds 0.0.20, {around}")
    assert _failure(git_sandbox, tmp_path, CuratedProject({"CHANGELOG.md": _changelog(*_HALO)}, settings)) == expected


def test_every_failure_is_collected_in_the_design_order(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """Headings, duplicates, history, placement, order, links, then the classification, in one failure."""
    files = {"CHANGELOG.md": _changelog("0.0.22", "0.0.24", "0.0.23", "0.0.21", head="# Changelog\n\n## [0.0.26 notes\n\n"),
             _ARCHIVE: _changelog("0.0.21", "0.0.20", "0.0.19", head=_ARCHIVE_HEAD)}
    project = CuratedProject(files, _ARCHIVED, declared=_ELSEWHERE, side={"s1": "c3"})
    message = _failure(git_sandbox, tmp_path, project)
    leads = [line for line in message.splitlines() if not line.startswith("- ")]
    assert leads == [f"{_HEADINGS}:", f"{_DUPLICATES}:", f"{_DISAGREE}:", f"{_MISPLACED}:", f"{_ORDER}:", f"{_LINKS}:",
                     _RESERVED]
    assert f"- {_ARCHIVE}:13: section 0.0.19: {_UNTAGGED}" in message.splitlines()


@pytest.mark.parametrize("written", [True, False])
def test_release_validation_requires_the_release_section_from_a_snapshot(git_sandbox: GitSandbox, tmp_path: Path,
                                                                         *, written: bool) -> None:
    """`version.txt` still holds `0.0.25-SNAPSHOT`; releasing `0.0.25` needs `## 0.0.25`, with no notice."""
    versions = ("0.0.25", *_HALO) if written else _HALO
    inputs = curated_inputs(git_sandbox, tmp_path, CuratedProject({"CHANGELOG.md": _changelog(*versions)}))
    if written:
        assert validate(inputs, release_version=_RELEASE) == CuratedReport(6, ())
    else:
        with pytest.raises(ChangelogError) as caught:
            validate(inputs, release_version=_RELEASE)
        assert str(caught.value) == _NO_RELEASE_SECTION


def test_workspace_halo_fails_naming_its_untagged_versions_with_every_file_intact(git_sandbox: GitSandbox,
                                                                                tmp_path: Path) -> None:
    """Its root holds `## 0.0.24` down to `## 0.0.1`; no tag names `0.0.19` to `0.0.1`, so each is named by line."""
    text = _changelog(*(f"0.0.{patch}" for patch in range(24, 0, -1)), head="# Changelog\n\n## Unreleased\n\n")
    expected = "\n".join([f"{_DISAGREE}:", *(f"- CHANGELOG.md:{5 + 4 * (24 - patch)}: section 0.0.{patch}: {_UNTAGGED}"
                                            for patch in range(19, 0, -1))])
    assert _failure(git_sandbox, tmp_path, CuratedProject({"CHANGELOG.md": text})) == expected
    assert (tmp_path / "CHANGELOG.md").read_bytes() == text.encode()
    assert (tmp_path / "version.txt").read_bytes() == b"0.0.25-SNAPSHOT -- Next Steps\n"


@pytest.mark.parametrize("elsewhere", [True, False])
def test_a_missing_root_still_runs_the_checks_it_does_not_hide(git_sandbox: GitSandbox, tmp_path: Path, *,
                                                               elsewhere: bool) -> None:
    """Without `CHANGELOG.md`, no release lacks a section, and the version.txt version is still classified."""
    declared = _ELSEWHERE if elsewhere else WORKSPACE_HALO
    message = _failure(git_sandbox, tmp_path, CuratedProject({}, declared=declared, side={"s1": "c3"}))
    assert message == "\n".join([f"{_UNREADABLE}:", f"- {_MISSING_ROOT}", *([_RESERVED] if elsewhere else [])])


def test_an_open_fence_hides_only_what_follows_it(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """The archive's bad heading above its open fence, the root's order and the reserved version, in one failure."""
    files = {"CHANGELOG.md": _changelog("0.0.24", "0.0.22", "0.0.23", head=_LINKED_ROOT),
             _ARCHIVE: f"{_ARCHIVE_HEAD}## [0.0.21 notes\n\n```\n## 0.0.21\n"}
    project = CuratedProject(files, _ARCHIVED, declared=_ELSEWHERE, side={"s1": "c3"})
    assert _failure(git_sandbox, tmp_path, project).splitlines() == [
        f"{_UNREADABLE}:",
        f"- {_ARCHIVE}:7: a fenced code block opens here and never closes, hiding every heading after it; close it "
        "with a line '```'",
        f"{_HEADINGS}:", f"- {_ARCHIVE}:5: '## [0.0.21 notes': {_FORMS}",
        f"{_ORDER}:", "- CHANGELOG.md:13: 0.0.23 comes after 0.0.22",
        _RESERVED]


def test_a_partial_read_still_names_each_section_no_release_names(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """Round 2: beside the archive's open fence, the root's untagged `0.0.19` is named, the target's `0.0.25` exempt."""
    files = {"CHANGELOG.md": _changelog("0.0.25", "0.0.24", "0.0.19", head=_LINKED_ROOT),
             _ARCHIVE: f"{_ARCHIVE_HEAD}```\n## 0.0.21\n"}
    assert _failure(git_sandbox, tmp_path, CuratedProject(files, _ARCHIVED)).splitlines() == [
        f"{_UNREADABLE}:",
        f"- {_ARCHIVE}:5: a fenced code block opens here and never closes, hiding every heading after it; close it "
        "with a line '```'",
        f"{_DISAGREE}:", f"- CHANGELOG.md:13: section 0.0.19: {_UNTAGGED}",
        f"{_MISPLACED}:", f"- CHANGELOG.md:13: section 0.0.19 belongs in {_ARCHIVE}"]


def test_no_link_is_checked_from_a_root_cut_short(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """The root's open fence may hide its link: only the archive's missing link back is named."""
    files = {"CHANGELOG.md": f"# Changelog\n\n{_section('0.0.24')}```\n[old]({_ARCHIVE})\n",
             _ARCHIVE: _changelog("0.0.21", head="# Changelog v0.0.1 to v0.0.21\n\nNo way back.\n\n")}
    assert _failure(git_sandbox, tmp_path, CuratedProject(files, _ARCHIVED)).splitlines() == [
        f"{_UNREADABLE}:",
        "- CHANGELOG.md:7: a fenced code block opens here and never closes, hiding every heading after it; close it "
        "with a line '```'",
        f"{_LINKS}:", f"- {_ARCHIVE} has no working link back to CHANGELOG.md; add one, such as: "
        "[CHANGELOG.md](../CHANGELOG.md)"]


def test_the_lookup_fails_on_an_open_fence_in_a_file_searched(tmp_path: Path) -> None:
    """A section above the fence is not printed: the file is not read whole."""
    root = _files(tmp_path, {"CHANGELOG.md": f"# Changelog\n\n{_section('0.0.24')}```\n"})
    with pytest.raises(ChangelogError, match=r"^CHANGELOG\.md:7: a fenced code block opens here"):
        lookup(read_files(root, curated_settings(), FileView()), VersionToken.parse("0.0.24"))


@_LOOKUPS
@pytest.mark.parametrize("ending", list(LineEnding))
def test_the_lookup_prints_the_section_with_lf(tmp_path: Path, ending: LineEnding, look_up: _LookUp) -> None:
    """A CRLF file prints the same text with LF; a lone carriage return and the trailing empty line stay."""
    settings = curated_settings()
    text = "# Changelog\n\n## 0.0.24 - 2026-11-12\n\n- Keep a\rlone return.\n\n## 0.0.23\n"
    root = _files(tmp_path, {"CHANGELOG.md": text}, ending)
    expected = b"## 0.0.24 - 2026-11-12\n\n- Keep a\rlone return.\n\n"
    assert look_up(root, settings, VersionToken.parse("0.0.24")) == expected


@_LOOKUPS
def test_the_lookup_reads_the_destination_archive(tmp_path: Path, look_up: _LookUp) -> None:
    """`0.0.20` is found in the archive of its range."""
    files = {"CHANGELOG.md": _changelog(*_HALO[:3], head=_LINKED_ROOT), _ARCHIVE: _changelog(*_HALO[3:], head=_ARCHIVE_HEAD)}
    root = _files(tmp_path, files)
    assert look_up(root, _ARCHIVED, VersionToken.parse("0.0.20")) == _section("0.0.20").encode()


def test_lookup_section_opens_no_archive_for_a_section_of_the_root(tmp_path: Path) -> None:
    """Code review round 1 of Step 13: the declared archive cannot be read, the root's `0.0.24` is still printed."""
    root = _files(tmp_path, {"CHANGELOG.md": _changelog(*_HALO[:3], head=_LINKED_ROOT)})
    (root / _ARCHIVE).mkdir(parents=True)
    with pytest.raises(OSError, match=r"."):
        FileView().read(root / _ARCHIVE)
    assert _look_up_lazily(root, _ARCHIVED, VersionToken.parse("0.0.24")) == _section("0.0.24").encode()


def test_the_lookup_runs_no_other_check(tmp_path: Path) -> None:
    """A bad heading, an untagged and an unordered section around it do not stop the lookup."""
    settings = curated_settings()
    text = _changelog("0.0.19", "0.0.23", "0.0.24", head="# Changelog\n\n## [0.0.26 notes\n\n")
    root = _files(tmp_path, {"CHANGELOG.md": text})
    assert lookup(read_files(root, settings, FileView()), VersionToken.parse("0.0.23")) == _section("0.0.23").encode()


@pytest.mark.parametrize(("files", "settings", "expected"), [
    ({"CHANGELOG.md": _changelog(*_HALO[:3]), _ARCHIVE: _changelog(*_HALO[3:], head=_ARCHIVE_HEAD)}, _ARCHIVED,
     ("0.0.19", f"CHANGELOG.md, {_ARCHIVE}")),
    ({"CHANGELOG.md": _changelog(*_HALO[:3])}, _ARCHIVED, ("0.0.20", f"CHANGELOG.md; {_ARCHIVE} does not exist")),
    ({}, _ARCHIVED, ("0.0.26", "none; CHANGELOG.md does not exist")),
    ({"CHANGELOG.md": _changelog(*_HALO[:3])}, curated_settings(("0.0.1", "0.0.19"), recent_from="0.0.22"),
     ("0.0.20", "CHANGELOG.md")),
], ids=["in-neither", "archive-absent", "root-absent", "in-a-gap"])
@_LOOKUPS
def test_a_missing_section_fails_naming_the_files_searched(tmp_path: Path, files: Mapping[str, str], settings: ChangelogSettings,
                                                           expected: tuple[str, str], look_up: _LookUp) -> None:
    """The root and the destination archive are searched; an absent one is named as such."""
    root = _files(tmp_path, files)
    version, searched = expected
    with pytest.raises(ChangelogError) as caught:
        look_up(root, settings, VersionToken.parse(version))
    assert str(caught.value) == (f"no section for {version} in the files searched: {searched}; a section starts with a "
                                 f"heading such as '## {version}'")
    assert caught.value.exit_code == _INVALID


@_LOOKUPS
def test_a_found_section_that_is_not_utf8_fails_naming_its_line(tmp_path: Path, look_up: _LookUp) -> None:
    """Code review round 2 of Step 13: `0xff` in `0.0.23` fails its lookup at line 9, not the lookup of `0.0.24`."""
    (tmp_path / "CHANGELOG.md").write_bytes(b"# Changelog\n\n## 0.0.24\n\n- Kept.\n\n## 0.0.23\n\n- Bad \xff byte.\n")
    settings = curated_settings()
    assert look_up(tmp_path, settings, VersionToken.parse("0.0.24")) == b"## 0.0.24\n\n- Kept.\n\n"
    with pytest.raises(ChangelogError) as caught:
        look_up(tmp_path, settings, VersionToken.parse("0.0.23"))
    assert (str(caught.value), caught.value.exit_code) == ("CHANGELOG.md:9: not UTF-8 at byte 7 of the line; a changelog file is UTF-8",
                                                         _INVALID)


def test_lookup_section_parses_each_file_once_for_a_missing_section(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Code review round 2 of Step 13: a missing `0.0.19` is reported from the one parse of the root and its archive."""
    root = _files(tmp_path, {"CHANGELOG.md": _changelog(*_HALO[:3]), _ARCHIVE: _changelog(*_HALO[3:], head=_ARCHIVE_HEAD)})
    parsed: list[str] = []

    def counted(path: str, content: bytes) -> CuratedRead:
        parsed.append(path)
        return read_curated_file(path, content)

    monkeypatch.setattr(curated, "read_curated_file", counted)
    with pytest.raises(ChangelogError, match=r"^no section for 0\.0\.19 in the files searched: CHANGELOG\.md, "):
        _look_up_lazily(root, _ARCHIVED, VersionToken.parse("0.0.19"))
    assert parsed == ["CHANGELOG.md", _ARCHIVE]


def _record_opens(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Record the name of every file opened through `open` from now on; the opens still happen."""
    opened: list[str] = []
    reader = cast("Callable[..., object]", io.open)

    def recording_open(file: object, *arguments: object, **keywords: object) -> object:
        opened.append(Path(str(file)).name)
        return reader(file, *arguments, **keywords)

    monkeypatch.setattr(io, "open", recording_open)
    monkeypatch.setattr(builtins, "open", recording_open)
    return opened


def test_curated_mode_opens_only_its_inputs_and_creates_nothing(git_sandbox: GitSandbox, tmp_path: Path,
                                                               monkeypatch: pytest.MonkeyPatch) -> None:
    """`changelog-header.md`, both rules files and `cliff.toml` stay unopened; no artifact home or other file appears."""
    files = {"CHANGELOG.md": _changelog(*_HALO[:3], head=_LINKED_ROOT), _ARCHIVE: _changelog(*_HALO[3:], head=_ARCHIVE_HEAD),
             **_SENTINELS}
    write_project(tmp_path, files, version="0.0.25-SNAPSHOT")
    git = repository(git_sandbox, tmp_path, 6, WORKSPACE_HALO).git
    before = sorted(str(path) for path in tmp_path.rglob("*"))
    opened = _record_opens(monkeypatch)
    report = validate(read_inputs(tmp_path, _ARCHIVED, git))
    found = lookup(read_files(tmp_path, _ARCHIVED, FileView()), VersionToken.parse("0.0.21"))
    assert (report, found) == (CuratedReport(5, (_TARGET_NOTICE,)), _section("0.0.21").encode())
    assert {"version.txt", "CHANGELOG.md", Path(_ARCHIVE).name} <= set(opened)
    assert set(opened).isdisjoint(_SENTINELS)
    assert sorted(str(path) for path in tmp_path.rglob("*")) == before


# eof
