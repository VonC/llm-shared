"""First render of missing history: the releases no source file holds, their render ranges and their tag metadata.

Step 8 of v0.14.0 changelog-management (design "First render of missing
history"; design decisions Q14, Q27 and Q32; plan decision Q11; requirement
Q07). Each history is declared on the repository simulation and read through
`release_history`, as the engine reads it:

- One render per missing release, over its selector range as peeled commit
  ids; a release a source file holds as a released section is not missing.
- The heading always has `v`; the date is the calendar day in the tag's own
  offset; the whole first line of the message is the title, so llm-shared's
  dated `v0.14.0` subject repeats its date after the heading's.
- The notes are the message below its first line, as Git stored it, without
  a terminal `Release tooling:` trailer and final `[valid]` line; the same
  text anywhere else stays; no heading Git's cleanup removed comes back.
- Two refs to one tag object are one annotation and give no notice; two tag
  objects whose messages or tagger dates differ give a notice naming both;
  the oldest annotated alias dates the release, the naming alias on a tie,
  and gives the title and notes; a lightweight alias beside an annotated one
  gives the annotated one every field; an all-lightweight or undated release
  stops the run naming its tags.
- A notice shows tag dates only when the two were tagged at different
  instants, each a readable local time with its offset in the zone given,
  labelled with its alias; the heading keeps the source tag's calendar day.
- A created section is inserted newest first into an existing archive, every
  existing byte kept in order.
"""

from __future__ import annotations

import re
from datetime import UTC, date, datetime, timedelta, timezone
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.changelog_history_support import (
    Tag,
    aliases,
    annotated,
    lightweight,
    message,
    release_entry,
    repository,
    tagger,
)
from tests.unit.tools.release_workflow.changelog_support import (
    HEADER,
    archive_range,
    archive_text,
    changelog_settings,
    encoded,
    parsed,
    released,
    root_text,
    unreleased,
)
from tests.unit.tools.release_workflow.version_support import ENGINE_TRAILER
from tools.release_workflow.changelog.compose import compose
from tools.release_workflow.changelog.document import parse_generated_file
from tools.release_workflow.changelog.first_render import (
    ReleaseMetadata,
    missing_releases,
    release_metadata,
    render_requests,
    trim_terminal_metadata,
)
from tools.release_workflow.changelog.placement import ROOT, NewSection, assemble, place
from tools.release_workflow.changelog.render import RenderRequest
from tools.release_workflow.changelog.text import ChangelogError, LineEnding
from tools.release_workflow.sources.model import VersionToken

if TYPE_CHECKING:
    from pathlib import Path

    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

_STOPPED = 2
_ZONE = timezone(timedelta(hours=-5))
_V013 = VersionToken.parse("0.13.0")
_OLDER = message("2026-10-06 -- Older Subject", "Older notes.\n", validated=True)
_NEWER = message("2026-12-01 -- Newer Subject", "Newer notes.\n", validated=True)
_TIME = re.compile(r"[0-9]{2}:[0-9]{2}")
_REMEDY = ("a first render takes a release's date from the tagger date of an annotated tag, and its title and notes from "
           "that tag's message: re-create one of these tags as an annotated tag on the same commit (git tag -a), or write "
           "the section by hand, then rerun")
_SAME = ("release v0.13.0 has two different annotated tags, 0.13.0 and v0.13.0, tagged at the same instant: its date, "
         "title and notes come from v0.13.0, the tag that names the release")


@pytest.mark.parametrize("name", ["v0.14.0", "0.14.0"])
def test_the_whole_subject_is_the_title_and_the_heading_always_has_v(git_sandbox: GitSandbox, tmp_path: Path, name: str) -> None:
    """llm-shared's dated v0.14.0 subject is the whole title, so the heading repeats its date; no alias, no notice."""
    text = message("2026-11-12 -- Groundhog Shares the Stopwatch", "Consumer runs choose their budgets.\n", validated=True)
    entry = release_entry(git_sandbox, tmp_path, [annotated(name, "c2", text, "2026-11-12T18:30")], "0.14.0")
    found = release_metadata(entry, local_zone=_ZONE)
    assert found.heading(entry.boundary.version) == "## [v0.14.0] - 2026-11-12 - 2026-11-12 -- Groundhog Shares the Stopwatch"
    assert found == ReleaseMetadata("2026-11-12 -- Groundhog Shares the Stopwatch", date(2026, 11, 12),
                                    "\nConsumer runs choose their budgets.\n", (), f"tag {name}")


@pytest.mark.parametrize(("moment", "day"), [(("2026-10-06T00:30", 2), date(2026, 10, 6)),
                                             (("2026-10-05T20:00", -8), date(2026, 10, 5))])
def test_the_date_is_the_calendar_day_in_the_tag_offset(git_sandbox: GitSandbox, tmp_path: Path, moment: tuple[str, int],
                                                         day: date) -> None:
    """Just after midnight at +02:00 and in the evening at -08:00: the tagger's day, not the UTC one."""
    entry = release_entry(git_sandbox, tmp_path, [annotated("v0.13.0", "c2", _OLDER, *moment)], "0.13.0")
    assert release_metadata(entry, local_zone=_ZONE).date == day


@pytest.mark.parametrize(("body", "notes"), [
    (f"\nNotes.\n{ENGINE_TRAILER}\n[valid]\n", "\nNotes.\n"),
    (f"\nNotes.\n{ENGINE_TRAILER}\n[valid]\n\n", "\nNotes.\n"),
    (f"\nNotes.\n\n{ENGINE_TRAILER}\n", "\nNotes.\n\n"),
    ("\nNotes.\n[valid]\nMore notes.\n", "\nNotes.\n[valid]\nMore notes.\n"),
    ("\nNotes.\n[valid]\n", "\nNotes.\n[valid]\n"),
    (f"\n{ENGINE_TRAILER}\nMore notes.\n", f"\n{ENGINE_TRAILER}\nMore notes.\n"),
    ("\nRelease tooling: \n", "\nRelease tooling: \n"),
    ("\n\n", "\n\n"),
    ("", ""),
])
def test_only_the_terminal_trailer_and_valid_line_are_removed(body: str, notes: str) -> None:
    """A final trailer, alone or before a final [valid], goes; a [valid] in prose, a trailer before prose and a trailer without value stay."""
    assert trim_terminal_metadata(body) == notes


def test_notes_are_the_stored_annotation_without_restored_headings(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """Git's cleanup removed the `### Key changes` line when the tag was made: the notes do not bring it back."""
    body = "Consumer runs choose their budgets.\n\n- groundhog: share the stopwatch\n"
    entry = release_entry(git_sandbox, tmp_path, [annotated("v0.13.0", "c2", message("Title", body, validated=True),
                                                            "2026-10-06T00:30", 2)], "0.13.0")
    found = release_metadata(entry, local_zone=_ZONE)
    composed = compose(found.heading(_V013), found.notes, "", version=_V013, rules=(), ending=LineEnding.LF,
                       notes_source=found.source)
    assert found.notes == f"\n{body}"
    assert composed.content == f"## [v0.13.0] - 2026-10-06 - Title\n\n{body}".encode()


def test_notes_are_numbered_as_lines_of_their_tag_message(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """A level-two heading in the notes is named by the tag and its line in the message, the title being line 1."""
    text = message("Title", "Notes.\n## Not a section\n", validated=True)
    entry = release_entry(git_sandbox, tmp_path, [annotated("v0.13.0", "c2", text, "2026-10-06T00:30", 2)], "0.13.0")
    found = release_metadata(entry, local_zone=_ZONE)
    with pytest.raises(ChangelogError, match=r"^tag v0\.13\.0:4: a level-two heading in the notes"):
        compose(found.heading(_V013), found.notes, "", version=_V013, rules=(), ending=LineEnding.LF, notes_source=found.source)


@pytest.mark.parametrize("shared", [True, False])
def test_aliases_with_one_annotation_give_no_notice(git_sandbox: GitSandbox, tmp_path: Path, *, shared: bool) -> None:
    """Two refs to one tag object, or two tag objects with the same message and tagger date: one annotation, no notice."""
    declared = aliases(["v0.13.0", "0.13.0"], "c2", _OLDER, date=tagger("2026-10-06T00:30", 2), shared=shared)
    found = release_metadata(release_entry(git_sandbox, tmp_path, declared, "0.13.0"), local_zone=_ZONE)
    assert found == ReleaseMetadata("2026-10-06 -- Older Subject", date(2026, 10, 6), "\nOlder notes.\n", (), "tag v0.13.0")


def test_the_oldest_annotated_alias_dates_the_release_and_the_naming_alias_titles_it(git_sandbox: GitSandbox,
                                                                                     tmp_path: Path) -> None:
    """Historical 0.13.0 of 2025-10-06 and a later v0.13.0 of 2026-12-01 with another message (design Q27)."""
    declared = [annotated("0.13.0", "c2", _OLDER, "2025-10-06T09:38", 2), annotated("v0.13.0", "c2", _NEWER, "2026-12-01T10:00")]
    found = release_metadata(release_entry(git_sandbox, tmp_path, declared, "0.13.0"), local_zone=_ZONE)
    assert (found.date, found.title, found.notes, found.source) == (date(2025, 10, 6), "2026-12-01 -- Newer Subject",
                                                                    "\nNewer notes.\n", "tag v0.13.0")
    assert found.heading(_V013) == "## [v0.13.0] - 2025-10-06 - 2026-12-01 -- Newer Subject"
    assert len(found.notices) == 1
    assert found.notices[0].startswith("release v0.13.0 has two different annotated tags, 0.13.0 and v0.13.0: its date comes "
                                       "from 0.13.0, tagged first, at 2025-10-06 02:38:00 -05:00")


def test_notice_dates_are_local_and_labelled(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """The older tag, just after midnight at +02:00, shows as the evening before at -05:00; the heading keeps its own day."""
    declared = [annotated("0.13.0", "c2", _OLDER, "2026-10-06T00:30", 2), annotated("v0.13.0", "c2", _NEWER, "2026-12-01T10:00")]
    found = release_metadata(release_entry(git_sandbox, tmp_path, declared, "0.13.0"), local_zone=_ZONE)
    assert found.heading(_V013) == "## [v0.13.0] - 2026-10-06 - 2026-12-01 -- Newer Subject"
    assert found.notices == ("release v0.13.0 has two different annotated tags, 0.13.0 and v0.13.0: its date comes from "
                             "0.13.0, tagged first, at 2026-10-05 17:30:00 -05:00, while v0.13.0 was tagged at 2026-12-01 "
                             "04:00:00 -05:00; its title and notes come from v0.13.0, the tag that names the release",)


def test_without_a_zone_the_notice_uses_the_computer_zone_at_each_instant(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """No zone given: each instant is shown in the running computer's zone, with the offset in effect at that instant."""
    declared = [annotated("0.13.0", "c2", _OLDER, "2026-01-15T12:00", 0), annotated("v0.13.0", "c2", _NEWER, "2026-07-15T12:00", 0)]
    found = release_metadata(release_entry(git_sandbox, tmp_path, declared, "0.13.0"))
    winter, summer = (datetime(2026, month, 15, 12, tzinfo=UTC).astimezone() for month in (1, 7))
    assert f"at {winter:%Y-%m-%d %H:%M:%S %:z}, while v0.13.0 was tagged at {summer:%Y-%m-%d %H:%M:%S %:z};" in found.notices[0]


@pytest.mark.parametrize(("declared", "notices"), [
    ((Tag("0.13.0", "c2", _OLDER, tagger("2026-10-06T00:30", 2)), Tag("v0.13.0", "c2", _NEWER, tagger("2026-10-06T00:30", 2))),
     1),
    ((annotated("0.13.0", "c2", _OLDER, "2026-10-06T00:30", 2), lightweight("v0.13.0", "c2")), 1),
    (aliases(["v0.13.0", "0.13.0"], "c2", _OLDER, date=tagger("2026-10-06T00:30", 2)), 0),
])
def test_notices_without_dates_gain_none(git_sandbox: GitSandbox, tmp_path: Path, declared: tuple[Tag, ...], notices: int) -> None:
    """Messages differing at one instant, a lightweight ref beside an annotated tag, two refs to one object: no time shown."""
    found = release_metadata(release_entry(git_sandbox, tmp_path, declared, "0.13.0"), local_zone=_ZONE)
    assert len(found.notices) == notices
    assert not any(_TIME.search(notice) for notice in found.notices)


@pytest.mark.parametrize("naming_first", [True, False])
def test_equal_instants_in_different_offsets_pick_the_naming_alias(git_sandbox: GitSandbox, tmp_path: Path,
                                                                   *, naming_first: bool) -> None:
    """One instant written at +02:00 by 0.13.0 and at +00:00 by v0.13.0: the naming alias's day, whatever the order."""
    pair = [annotated("0.13.0", "c2", _OLDER, "2026-10-06T00:30", 2), annotated("v0.13.0", "c2", _OLDER, "2026-10-05T22:30", 0)]
    declared = pair[::-1] if naming_first else pair
    found = release_metadata(release_entry(git_sandbox, tmp_path, declared, "0.13.0"), local_zone=_ZONE)
    assert (found.date, found.source, found.notices) == (date(2026, 10, 5), "tag v0.13.0", (_SAME,))


def test_messages_differing_at_one_instant_name_both_aliases(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """Two tag objects made at one instant with different messages: the naming alias gives every field."""
    stamp = tagger("2026-10-06T00:30", 2)
    declared = [Tag("0.13.0", "c2", _OLDER, stamp), Tag("v0.13.0", "c2", _NEWER, stamp)]
    found = release_metadata(release_entry(git_sandbox, tmp_path, declared, "0.13.0"), local_zone=_ZONE)
    assert found == ReleaseMetadata("2026-12-01 -- Newer Subject", date(2026, 10, 6), "\nNewer notes.\n", (_SAME,), "tag v0.13.0")


@pytest.mark.parametrize(("declared", "fields", "notice"), [
    ((Tag("0.13.0", "c2", _OLDER, tagger("2026-10-06T00:30", 2)), Tag("v0.13.0", "c2", _NEWER)),
     (date(2026, 10, 6), "2026-12-01 -- Newer Subject"),
     "release v0.13.0 has two different annotated tags, 0.13.0 and v0.13.0: its date comes from 0.13.0, the one with a "
     "tagger date, and its title and notes from v0.13.0, the tag that names the release"),
    ((Tag("0.13.0", "c2", _OLDER), Tag("v0.13.0", "c2", _NEWER, tagger("2026-12-01T10:00", 1))),
     (date(2026, 12, 1), "2026-12-01 -- Newer Subject"),
     "release v0.13.0 has two different annotated tags, 0.13.0 and v0.13.0: its date, title and notes come from v0.13.0, "
     "the tag that names the release"),
])
def test_an_annotated_alias_without_tagger_date_gives_no_date(git_sandbox: GitSandbox, tmp_path: Path, declared: tuple[Tag, ...],
                                                              fields: tuple[date, str], notice: str) -> None:
    """An annotated tag Git reports without a tagger date gives no date and no invented time; the other one dates the release."""
    found = release_metadata(release_entry(git_sandbox, tmp_path, declared, "0.13.0"), local_zone=_ZONE)
    assert ((found.date, found.title), found.notices) == (fields, (notice,))


@pytest.mark.parametrize(("declared", "source", "notice"), [
    ((annotated("0.13.0", "c2", _OLDER, "2026-10-06T00:30", 2), lightweight("v0.13.0", "c2")), "tag 0.13.0",
     "release v0.13.0 mixes the annotated tag 0.13.0 with the lightweight tag v0.13.0, which has no date or message: its "
     "date, title and notes come from 0.13.0"),
    ((lightweight("0.13.0", "c2"), annotated("v0.13.0", "c2", _OLDER, "2026-10-06T00:30", 2)), "tag v0.13.0",
     "release v0.13.0 mixes the annotated tag v0.13.0 with the lightweight tag 0.13.0, which has no date or message: its "
     "date, title and notes come from v0.13.0"),
])
def test_a_mixed_release_takes_every_field_from_its_annotated_alias(git_sandbox: GitSandbox, tmp_path: Path, declared: tuple[Tag, ...],
                                                                    source: str, notice: str) -> None:
    """Annotated 0.13.0 with lightweight v0.13.0, and the reverse (design Q32): the annotated alias gives every field."""
    found = release_metadata(release_entry(git_sandbox, tmp_path, declared, "0.13.0"), local_zone=_ZONE)
    assert found == ReleaseMetadata("2026-10-06 -- Older Subject", date(2026, 10, 6), "\nOlder notes.\n", (notice,), source)


@pytest.mark.parametrize(("declared", "problem"), [
    ((lightweight("v0.13.0", "c2"), lightweight("0.13.0", "c2")), "0.13.0 and v0.13.0 are lightweight tags, with no tagger "
                                                                  "date or message"),
    ((lightweight("v0.13.0", "c2"),), "v0.13.0 is a lightweight tag, with no tagger date or message"),
    (aliases(["v0.13.0", "0.13.0"], "c2", _OLDER), "0.13.0 and v0.13.0 are annotated tags without a tagger date"),
    ((lightweight("v0.13.0", "c2"), Tag("0.13.0", "c2", _OLDER)), "0.13.0 is an annotated tag without a tagger date"),
])
def test_a_release_without_a_dated_annotated_tag_stops_naming_its_tags(git_sandbox: GitSandbox, tmp_path: Path,
                                                                       declared: tuple[Tag, ...], problem: str) -> None:
    """An all-lightweight release, or one whose annotated tags carry no tagger date, stops with status 2."""
    entry = release_entry(git_sandbox, tmp_path, declared, "0.13.0")
    with pytest.raises(ChangelogError) as caught:
        release_metadata(entry, local_zone=_ZONE)
    assert caught.value.exit_code == _STOPPED
    assert str(caught.value) == f"release v0.13.0 cannot be rendered from its tags: {problem}; {_REMEDY}"


def test_each_missing_release_renders_once_over_its_selector_range(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """Releases no source holds as a released section, newest first, each rendered over its range as peeled commits."""
    declared = [Tag("v0.11.0", "c1"), Tag("v0.12.0", "c3"), Tag("v0.13.0", "c4")]
    history, _ = repository(git_sandbox, tmp_path, 5, declared).observe(VersionToken.parse("0.14.0"))
    sources = parsed(ROOT, root_text([unreleased("0.14.0"), released("0.12.0")])).sections
    missing = missing_releases(history, sources)
    assert [entry.boundary.name for entry in missing] == ["v0.13.0", "v0.11.0"]
    assert render_requests(history, missing) == (RenderRequest("v0.12.0..v0.13.0", "c3", "c4", 1),
                                                 RenderRequest("v0.11.0", None, "c1", 1))


def test_nothing_is_missing_when_every_release_has_its_section(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """Every eligible release held by a released section: no render."""
    history, _ = repository(git_sandbox, tmp_path, 3, [Tag("v0.12.0", "c1"), Tag("v0.13.0", "c2")]).observe(_V013)
    sources = parsed(ROOT, root_text([released("0.13.0"), released("0.12.0")])).sections
    assert missing_releases(history, sources) == ()
    assert render_requests(history, ()) == ()


@pytest.mark.parametrize("ending", [LineEnding.LF, LineEnding.CRLF])
def test_a_created_section_is_inserted_newest_first_keeping_every_byte(git_sandbox: GitSandbox, tmp_path: Path,
                                                                       ending: LineEnding) -> None:
    """A missing v0.8.5 goes between v0.9.0 and a final v0.8.0 ending with a space-only line and two empty lines."""
    archive = archive_range("0.1.0", "0.9.9")
    older = released("0.8.0").removesuffix("\n") + " \n\n\n"
    before = encoded(archive_text(archive, [released("0.9.0"), older]), ending)
    declared = [Tag("v0.8.0", "c1"), annotated("v0.8.5", "c2", message("Gap Release", "Filled later.\n", validated=True),
                                               "2026-11-01T10:00"), Tag("v0.9.0", "c3")]
    history, _ = repository(git_sandbox, tmp_path, 4, declared).observe(VersionToken.parse("0.10.0"))
    sources = parse_generated_file(archive.file, before).sections
    (entry,) = missing_releases(history, sources)
    found = release_metadata(entry, local_zone=_ZONE)
    version = entry.boundary.version
    composed = compose(found.heading(version), found.notes, "### Features\n\n- feat: fill the gap\n", version=version, rules=(),
                       ending=ending, notes_source=found.source)
    placement = place([*sources, NewSection(version.key, composed.content)],
                      changelog_settings(("0.1.0", "0.9.9")), {archive.file})
    after = assemble(placement, {archive.file: before}, header=HEADER.encode(), ending=ending)
    created = encoded(released("0.8.5", "Gap Release", date="2026-11-01", body="Filled later.\n\n### Features (v0.8.5)\n\n"
                                                                            "- feat: fill the gap\n"), ending)
    assert after[archive.file] == encoded(archive_text(archive, [released("0.9.0")]), ending) + created + encoded(older, ending)


# eof
