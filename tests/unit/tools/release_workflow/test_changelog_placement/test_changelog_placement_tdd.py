"""Placement: destinations, gaps, empty declared ranges, repartition and its preview.

Step 7 of v0.14.0 changelog-management (design "Placement across the root
and archives" and "Pending repartition, preview and acceptance";
requirement Q11 to Q13). A released version goes to the archive whose
inclusive range holds it, else to the root at or above `recent-from` or with
no archive; a release in a gap stops the run naming it and the sections
around the gap, a gap without a release is accepted. A declared range
holding no section gets no file and no link, with a notice; a file already
at its path is kept unchanged and unlinked. An unreleased section read from
an archive is refused; a curated section naming no version takes no part.
The split of `0.1.0-0.13.9` into two ranges is a repartition with the
design's preview; the target's rebuild and a creation-only first render are
none; a link that goes or a section that changes file is one, and its
preview shows every change of the root's link block. Step 10 splits the
preview into its rows, `preview_rows`, and their layout, `row_lines`, which
drops the trailing spaces of a row without detail, so the generated plan
reuses both.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.changelog_support import (
    archive_range,
    archive_text,
    changelog_settings,
    parsed,
    release_history,
    released,
    released_sections,
    root_text,
    unreleased,
)
from tools.release_workflow.changelog.document import Section
from tools.release_workflow.changelog.headings import SectionKind
from tools.release_workflow.changelog.placement import (
    ROOT,
    Move,
    NewSection,
    check_gaps,
    destination,
    is_repartition,
    place,
    preview_lines,
    preview_rows,
    row_lines,
)
from tools.release_workflow.changelog.text import ChangelogError
from tools.release_workflow.sources.model import VersionToken

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow.changelog.placement import Placed

_USAGE = 2
_OLDEST = ("0.1.0", "0.2.0", "0.3.0", "0.4.0", "0.5.0", "0.6.0", "0.7.0", "0.8.0", "0.9.0")
_NEWER = ("0.10.0", "0.12.0", "0.13.0")
_OLD = archive_range("0.1.0", "0.13.9")
_SPLIT = changelog_settings(("0.1.0", "0.9.9"), ("0.10.0", "0.13.9"), recent_from="0.14.0")
_LOW, _HIGH = _SPLIT.archives
_ONLY_HIGH = changelog_settings(("0.10.0", "0.13.9"), recent_from="0.14.0")


def _versions(pieces: Sequence[Placed]) -> list[str]:
    """Spell the version of each placed section, in order."""
    return [".".join(map(str, piece.key or ())) for piece in pieces]


def _key(version: str) -> tuple[int, int, int]:
    """Return the version key of `X.Y.Z`."""
    return VersionToken.parse(version).key


@pytest.mark.parametrize(("version", "expected"), [
    ("0.1.0", _LOW.file), ("0.9.9", _LOW.file), ("0.10.0", _HIGH.file), ("0.13.9", _HIGH.file), ("0.14.0", ROOT),
    ("1.0.0", ROOT),
])
def test_destinations_follow_inclusive_ranges_then_recent_from(version: str, expected: str) -> None:
    """Both bounds of a range are inside it; at or above `recent-from`, the root."""
    assert destination(_key(version), _SPLIT) == expected


def test_without_an_archive_every_version_goes_to_the_root() -> None:
    """With no archive declared, `recent-from` or not, every version belongs in the root."""
    assert destination(_key("0.1.0"), changelog_settings()) == ROOT
    assert destination(_key("0.1.0"), changelog_settings(recent_from="0.14.0")) == ROOT


@pytest.mark.parametrize(("ranges", "versions", "around"), [
    ((("0.1.0", "0.13.9"),), ("0.13.0", "0.13.10", "0.13.11", "0.14.0"),
     "release v0.13.10 lies in a gap of .release.ini: no archive range holds 0.13.10, which comes after "
     "[changelog-archive:0.1.0-0.13.9] (to=0.13.9) and before [changelog] recent-from=0.14.0"),
    ((("0.1.0", "0.4.9"), ("0.6.0", "0.9.9")), ("0.4.0", "0.5.0", "0.6.0"),
     "release v0.5.0 lies in a gap of .release.ini: no archive range holds 0.5.0, which comes after "
     "[changelog-archive:0.1.0-0.4.9] (to=0.4.9) and before [changelog-archive:0.6.0-0.9.9] (from=0.6.0)"),
    ((("0.5.0", "0.9.9"),), ("0.1.0", "0.5.0"),
     "release v0.1.0 lies in a gap of .release.ini: no archive range holds 0.1.0, which comes before "
     "[changelog-archive:0.5.0-0.9.9] (from=0.5.0)"),
])
def test_a_release_in_a_gap_stops_naming_it_and_the_sections(git_sandbox: GitSandbox, tmp_path: Path,
                                                            ranges: tuple[tuple[str, str], ...], versions: tuple[str, ...],
                                                            around: str) -> None:
    """The oldest eligible release in a gap stops the run, naming the sections around it and the remedy."""
    settings = changelog_settings(*ranges, recent_from="0.14.0")
    with pytest.raises(ChangelogError) as caught:
        check_gaps(release_history(git_sandbox, tmp_path, versions), settings)
    assert caught.value.exit_code == _USAGE
    assert str(caught.value) == (f"{around}; widen one of them to hold it or declare an archive range for it, then "
                                 "rerun; nothing is written")


def test_a_version_in_a_gap_has_no_destination() -> None:
    """Asked for a version in a gap, `destination` names the gap instead of choosing a file."""
    with pytest.raises(ChangelogError, match=r"^version 0\.13\.10 lies in a gap of \.release\.ini: no archive range"):
        destination(_key("0.13.10"), changelog_settings(("0.1.0", "0.13.9"), recent_from="0.14.0"))


def test_a_gap_without_a_release_is_accepted(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """No release between `0.9.9` and `recent-from`: the gap is allowed."""
    check_gaps(release_history(git_sandbox, tmp_path, ("0.9.0", "0.14.0")), changelog_settings(("0.1.0", "0.9.9"),
                                                                                                recent_from="0.14.0"))


def test_an_empty_declared_range_gets_no_file_and_no_link() -> None:
    """A range holding no section is neither written nor linked; a notice says so."""
    root = parsed(ROOT, root_text([unreleased("0.14.0")], [_LOW]))
    low = parsed(_LOW.file, archive_text(_LOW, released_sections(["0.1.0", "0.2.0"])))
    note = Section(ROOT, 1, SectionKind.NO_VERSION, None, b"## Notes\n")
    placement = place([note, *root.sections, *low.sections], _SPLIT, (ROOT, _LOW.file))
    assert list(placement.files) == [ROOT, _LOW.file]
    assert _versions(placement.files[ROOT]) == ["0.14.0"]
    assert _versions(placement.files[_LOW.file]) == ["0.2.0", "0.1.0"]
    assert placement.links == (_LOW,)
    assert (placement.created, placement.deleted, placement.kept) == ((), (), ())
    assert placement.notices == (f"[changelog-archive:0.10.0-0.13.9] holds no release: no {_HIGH.file} is written and "
                                 "the root does not link it",)
    assert not is_repartition((_LOW,), placement)


def test_a_file_at_an_empty_range_is_kept_unchanged_and_unlinked() -> None:
    """An existing file of an empty range is kept as it is, never linked, rewritten or deleted."""
    root = parsed(ROOT, root_text([unreleased("0.14.0")], [_LOW]))
    low = parsed(_LOW.file, archive_text(_LOW, released_sections(["0.1.0"])))
    placement = place([*root.sections, *low.sections], _SPLIT, (ROOT, _LOW.file, _HIGH.file))
    assert _HIGH.file not in placement.files
    assert placement.links == (_LOW,)
    assert (placement.kept, placement.deleted) == ((_HIGH.file,), ())
    assert placement.notices == (f"{_HIGH.file} is kept unchanged and unlinked: [changelog-archive:0.10.0-0.13.9] holds "
                                 "no release",)


def test_an_unreleased_section_in_an_archive_is_refused() -> None:
    """Only the root holds the unreleased section; one read from an archive stops the run naming its line."""
    old = parsed(_OLD.file, archive_text(_OLD, [unreleased("0.13.5"), released("0.13.0")]))
    with pytest.raises(ChangelogError) as caught:
        place(old.sections, _SPLIT, (_OLD.file,))
    assert caught.value.exit_code == _USAGE
    assert str(caught.value).startswith(f"{_OLD.file}:5: an unreleased section belongs first in CHANGELOG.md")


def test_the_split_plans_two_creations_one_deletion_and_a_link_change() -> None:
    """Splitting `0.1.0-0.13.9` creates two archives, deletes the old one, changes the link block, and says so."""
    root = parsed(ROOT, root_text([unreleased("0.14.0")], [_OLD]))
    old = parsed(_OLD.file, archive_text(_OLD, released_sections(_OLDEST + _NEWER)))
    placement = place([*root.sections, *old.sections], _SPLIT, (ROOT, _OLD.file))
    assert list(placement.files) == [ROOT, _LOW.file, _HIGH.file]
    assert _versions(placement.files[_LOW.file]) == list(reversed(_OLDEST))
    assert _versions(placement.files[_HIGH.file]) == list(reversed(_NEWER))
    assert placement.links == (_HIGH, _LOW)
    assert (placement.created, placement.deleted) == ((_LOW.file, _HIGH.file), (_OLD.file,))
    assert len(placement.moves) == len(_OLDEST + _NEWER)
    assert placement.moves[0] == Move(VersionToken.parse("0.9.0"), _OLD.file, _LOW.file)
    assert is_repartition((_OLD,), placement)
    assert preview_lines((_OLD,), placement) == (
        "preview: confirmation needed",
        "replace  CHANGELOG.md                         link block: 1 link, now 2",
        "create   docs/CHANGELOG.v0.1.0-v0.9.9.md      v0.9.0 to v0.1.0, 9 sections",
        "create   docs/CHANGELOG.v0.10.0-v0.13.9.md    v0.13.0 to v0.10.0, 3 sections",
        "delete   docs/CHANGELOG.v0.1.0-v0.13.9.md     every section moved",
        "end of preview",
    )


@pytest.mark.parametrize("kind", [SectionKind.UNRELEASED, SectionKind.RELEASED])
def test_the_target_rebuild_alone_is_not_a_repartition(kind: SectionKind) -> None:
    """The rebuilt target, unreleased or at release, stays first in the root; nothing else changes."""
    root = parsed(ROOT, root_text([unreleased("0.15.0"), released("0.14.0")], [_HIGH]))
    high = parsed(_HIGH.file, archive_text(_HIGH, released_sections(_NEWER)))
    rebuilt = NewSection(_key("0.15.0"), released("0.15.0").encode(), kind)
    placement = place([rebuilt, *root.sections[1:], *high.sections], _ONLY_HIGH, (ROOT, _HIGH.file))
    assert placement.files[ROOT] == (rebuilt, root.sections[1])
    assert (placement.moves, placement.created, placement.deleted) == ((), (), ())
    assert not is_repartition((_HIGH,), placement)


def test_a_creation_only_first_render_is_not_a_repartition() -> None:
    """Every section created, with the files and links that hold them: no confirmation, even over a dangling link."""
    created = [NewSection(_key(version), released(version).encode()) for version in ("0.12.0", "0.14.0", "0.2.0")]
    placement = place(created, _SPLIT, ())
    assert placement.created == (ROOT, _LOW.file, _HIGH.file)
    assert placement.links == (_HIGH, _LOW)
    assert (placement.moves, placement.deleted) == ((), ())
    assert not is_repartition((), placement)
    assert not is_repartition((_LOW,), placement)
    target = NewSection(_key("0.15.0"), unreleased("0.15.0").encode(), SectionKind.UNRELEASED)
    first = place([target], changelog_settings(), ())
    assert preview_lines((), first) == ("preview: confirmation needed", "create   CHANGELOG.md    no released section",
                                        "end of preview")


def test_a_link_that_goes_is_a_repartition() -> None:
    """The root's link to an archive no longer declared goes: a repartition, previewed on the root."""
    root = parsed(ROOT, root_text([unreleased("0.14.0")], [_OLD]))
    placement = place(root.sections, _SPLIT, (ROOT,))
    assert placement.links == ()
    assert is_repartition((_OLD,), placement)
    assert preview_lines((_OLD,), placement) == (
        "preview: confirmation needed",
        "replace  CHANGELOG.md    link block: 1 link, now 0",
        "end of preview",
    )


def test_the_preview_rows_and_their_layout_make_the_preview() -> None:
    """The rows come back as (verb, path, detail); their layout drops the trailing spaces of a row without detail."""
    root = parsed(ROOT, root_text([unreleased("0.14.0")], [_OLD]))
    placement = place(root.sections, _SPLIT, (ROOT,))
    assert preview_rows((_OLD,), placement) == (("replace", ROOT, "link block: 1 link, now 0"),)
    assert row_lines([("replace", ROOT, ""), ("create", "docs/x.md", "new")]) == (
        "replace  CHANGELOG.md",
        "create   docs/x.md       new",
    )


def test_a_section_that_changes_file_is_a_repartition() -> None:
    """Sections leaving the root for an existing archive and an emptied obsolete archive are previewed."""
    empty = "docs/CHANGELOG.v0.1.0-v0.1.9.md"
    root = parsed(ROOT, root_text([unreleased("0.14.0"), *released_sections(("0.13.0", "0.12.5"))], [_HIGH]))
    high = parsed(_HIGH.file, archive_text(_HIGH, released_sections(("0.10.0", "0.12.0"))))
    placement = place([*root.sections, *high.sections], _ONLY_HIGH, (ROOT, _HIGH.file, empty))
    assert _versions(placement.files[_HIGH.file]) == ["0.13.0", "0.12.5", "0.12.0", "0.10.0"]
    assert placement.deleted == (empty,)
    assert is_repartition((_HIGH,), placement)
    assert preview_lines((_HIGH,), placement) == (
        "preview: confirmation needed",
        "replace  CHANGELOG.md                         loses v0.13.0 to v0.12.5, 2 sections",
        "replace  docs/CHANGELOG.v0.10.0-v0.13.9.md    gains v0.13.0 to v0.12.5, 2 sections",
        "delete   docs/CHANGELOG.v0.1.0-v0.1.9.md      no section",
        "end of preview",
    )


def test_sections_moving_to_a_created_archive_show_the_link_change() -> None:
    """Releases leaving the root for a new archive: the root row names its lost sections and its new link."""
    root = parsed(ROOT, root_text([unreleased("0.14.0"), *released_sections(_NEWER)]))
    placement = place(root.sections, _ONLY_HIGH, (ROOT,))
    assert placement.created == (_HIGH.file,)
    assert is_repartition((), placement)
    assert preview_lines((), placement) == (
        "preview: confirmation needed",
        "replace  CHANGELOG.md                         link block: 0 links, now 1; loses v0.13.0 to v0.10.0, 3 sections",
        "create   docs/CHANGELOG.v0.10.0-v0.13.9.md    v0.13.0 to v0.10.0, 3 sections",
        "end of preview",
    )


def test_an_unlinked_archive_moving_to_a_created_one_shows_the_root_row() -> None:
    """The root keeps its link and its sections, yet gains the created archive's link: its row is shown."""
    obsolete = archive_range("0.10.0", "0.12.9")
    root = parsed(ROOT, root_text([unreleased("0.14.0")], [_LOW]))
    low = parsed(_LOW.file, archive_text(_LOW, released_sections(_OLDEST)))
    old = parsed(obsolete.file, archive_text(obsolete, released_sections(("0.12.0", "0.10.0"))))
    placement = place([*root.sections, *low.sections, *old.sections], _SPLIT, (ROOT, _LOW.file, obsolete.file))
    assert preview_lines((_LOW,), placement) == (
        "preview: confirmation needed",
        "replace  CHANGELOG.md                         link block: 1 link, now 2",
        "create   docs/CHANGELOG.v0.10.0-v0.13.9.md    v0.12.0 to v0.10.0, 2 sections",
        "delete   docs/CHANGELOG.v0.10.0-v0.12.9.md    every section moved",
        "end of preview",
    )


def test_a_revised_section_moving_file_is_a_move() -> None:
    """A revision placed outside the file it was read from counts as a move."""
    revised = NewSection(_key("0.13.0"), released("0.13.0", "Revised").encode(), origin=ROOT)
    placement = place([revised], _ONLY_HIGH, (ROOT, _HIGH.file))
    assert placement.moves == (Move(VersionToken.parse("0.13.0"), ROOT, _HIGH.file),)
    assert preview_lines((_HIGH,), placement) == (
        "preview: confirmation needed",
        "replace  CHANGELOG.md                         loses v0.13.0, 1 section",
        "replace  docs/CHANGELOG.v0.10.0-v0.13.9.md    gains v0.13.0, 1 section",
        "end of preview",
    )


# eof
