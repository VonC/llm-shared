"""Released-history acceptance rows (AC1) through `cli.main`: revision and first render.

Step 13 of v0.14.0 changelog-management (design "Acceptance cases for the
changelog-management design"; plan acceptance ownership map, Step 8's rows;
plan split guidance). The rows came out of
`test_changelog_generated_acceptance_tdd.py` when it passed 550 lines, as the
plan's split guidance asks. Each case writes a generated project in the
sandbox's repository `A`, `version.txt` at `0.0.25-SNAPSHOT` with tags
`v0.0.23` and `v0.0.24` on `c4` and `c5` and HEAD on `c6` unless stated, and
runs `changelog` through the shipped handler over the fake starter.

- Revision: a legacy section with no baseline proposes `--commit-list-lines`;
  named lines preview exactly those lines; on a section with no list, `N:N`
  inserts the fresh list before line N; a revision records a baseline, so a
  rerun is unchanged, blank lines between groups and in the notes causing no
  false refusal; a recorded baseline replaces only its region, a renamed
  group included, a bullet also quoted in the notes kept, and after a
  byte-preserving move to an archive the list there; an editorial bullet
  inside the list fails; the old list quoted in the notes, or an editorial
  heading above the list, fails showing both candidate ranges, and naming the
  shifted list revises it; an empty rendering removes the list. A revision
  needs confirmation: the parser-change row previews it and writes it with
  `--accept`; the other rows answer yes at the prompt, one run instead of
  two, to stay inside the CPU budget.
- First render, no root yet: the whole dated subject is the title and the
  annotation is cleaned, with no heading Git's cleanup removed brought back;
  aliases with different messages are named with the first tag's date in
  local time; equal instants in different offsets take the naming alias's
  day; an annotated alias beside a ref gives every field, with a notice
  unless both are one tag object.

Step 1 of v0.14.0 build-release-lifecycle: a case that only starts from a
recorded baseline gets that state from `_recorded`, written without a command
run; `test_the_recorded_state_is_what_a_revision_writes` holds it to the bytes
of a real revision, and each of those cases runs one command fewer.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import replace
from datetime import UTC, datetime
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.changelog_cliff_fake import (
    FakeStarter,
    Run,
    output,
)
from tests.unit.tools.release_workflow.changelog_command_support import Commands, tree
from tests.unit.tools.release_workflow.changelog_history_support import (
    Tag,
    aliases,
    annotated,
    lightweight,
    message,
    tagger,
)
from tests.unit.tools.release_workflow.changelog_support import (
    HEADER,
    RELEASES,
    PlanningProject,
    archive_ini,
    archive_text,
    released,
    released_sections,
    root_text,
    unreleased,
)
from tests.unit.tools.release_workflow.changelog_transition_support import (
    NOTES,
    OLD,
    STANDARD,
    TARGET,
    files,
)
from tests.unit.tools.release_workflow.version_support import ENGINE_TRAILER
from tools.release_workflow.changelog.inputs import HEADER_FILE
from tools.release_workflow.changelog.placement import ROOT
from tools.release_workflow.changelog.provenance import (
    RECORD,
    ArchiveEntry,
    ProvenanceRecord,
    SectionBaseline,
    encode,
    normalized_sha256,
    read_record,
)
from tools.release_workflow.sources.model import VersionToken

if TYPE_CHECKING:
    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tests.unit.tools.release_workflow.version_support import CommandRun

_INVALID = 2
_EXECUTION = 1
_LINES = "19:22"
_AT = "at the recorded position"
_MATCHING = "matching the recorded commit list"
_RELEASE_INI = ".release.ini"
_ARCHIVED_INI = "[changelog]\nrecent-from = 0.0.25\n" + archive_ini("0.0.20", "0.0.24")
_TAGGED_HEAD = replace(STANDARD, files=files(*released_sections(["0.0.25", "0.0.24", "0.0.23"])), version="0.0.25",
                       declared=(*RELEASES, annotated("v0.0.25", "c6", message("Next Steps"), "2026-11-14T09:30")))
_EMPTY_LIST = replace(STANDARD, files=files(unreleased(TARGET), released("0.0.24", body="Consumer runs choose their budgets.\n"),
                                            released("0.0.23")))
_NOTED_BODY = "First paragraph.\n\n- one\n\nLast paragraph.\n\n### Features\n\n- feat: share the stopwatch\n"
_NOTED = replace(STANDARD, files=files(unreleased(TARGET), released("0.0.24", body=_NOTED_BODY), released("0.0.23")))
_NOTED_LINES = "23:26"
_RECORDED_LIST = "### Features (v0.0.24)\n- one\n"
_TWO_GROUPS = Run(output("### Old", "- old", "", "### Features", "- one"))
_RECORDED_GROUPS = "### Old (v0.0.24)\n- old\n\n### Features (v0.0.24)\n- one\n"
_QUOTED_NOTES = "The list before the parser change:\n\n" + _RECORDED_LIST + "\n"
_EDITORIAL = "### 🚀 Features\n\n- docs: highlights\n\n"


def _commands(sandbox: GitSandbox, lock_facts: LockFacts, project: PlanningProject, *,
              starter: FakeStarter | None = None) -> Commands:
    """Write the project and bind the case's seams."""
    commands = Commands(sandbox, lock_facts, starter=FakeStarter() if starter is None else starter)
    commands.write(project)
    return commands


def _yes(_preview: str) -> bool:
    """Answer yes at the prompt."""
    return True


def _revised(sandbox: GitSandbox, lock_facts: LockFacts, recorded: Run | None = None, *, project: PlanningProject = STANDARD,
             lines: str = _LINES) -> Commands:
    """Revise v0.0.24's legacy list at its lines, confirmed at the prompt, which records its baseline."""
    starter = FakeStarter(default=recorded or Run(output("### Features", "- one")))
    commands = _commands(sandbox, lock_facts, project, starter=starter)
    commands = replace(commands, confirm=_yes)
    run = commands.run("changelog", "v0.0.24", "--commit-list-lines", lines, console=True)
    assert (run.status, run.out.splitlines()[:2]) == (0, [f"replaced {ROOT}", f"created {RECORD}"])
    return commands


def _recorded(sandbox: GitSandbox, lock_facts: LockFacts, *, project: PlanningProject = STANDARD,
              recorded: str = _RECORDED_LIST) -> Commands:
    """Write the state `_revised` leaves: v0.0.24's list replaced by the recorded one in the root, its baseline recorded."""
    commands = replace(_commands(sandbox, lock_facts, project), confirm=_yes)
    path = commands.root / ROOT
    before, heading, rest = path.read_bytes().partition(b"## [v0.0.24]")
    body, following, after = rest.partition(b"## [v0.0.23]")
    notes, _list, separator = body.partition(b"### Features\n\n- feat: share the stopwatch\n")
    listed = recorded.encode()
    span = heading + notes + listed + separator
    path.write_bytes(before + span + following + after)
    baseline = SectionBaseline(VersionToken.parse("0.0.24"), normalized_sha256(span), (heading + notes).count(b"\n"), listed.count(b"\n"),
                               hashlib.sha256(listed).hexdigest())
    (commands.root / RECORD).parent.mkdir(exist_ok=True)
    (commands.root / RECORD).write_bytes(encode(ProvenanceRecord((), (baseline,))))
    return commands


def _moved(sandbox: GitSandbox, lock_facts: LockFacts) -> Commands:
    """Write the state a repartition leaves of the recorded one: v0.0.24 and v0.0.23 in their archive, as they were."""
    commands = _recorded(sandbox, lock_facts, project=_TAGGED_HEAD)
    path = commands.root / ROOT
    before, heading, moved = path.read_text(encoding="utf-8").partition("## [v0.0.24]")
    latest = before[before.index("## [v0.0.25]"):]
    path.write_text(root_text([latest], [OLD]), encoding="utf-8", newline="")
    archive = archive_text(OLD, [heading + moved]).encode()
    (commands.root / OLD.file).write_bytes(archive)
    record = commands.root / RECORD
    record.write_bytes(encode(replace(read_record(record.read_bytes()), archives=(ArchiveEntry(OLD.file, normalized_sha256(archive)),))))
    (commands.root / _RELEASE_INI).write_text(_ARCHIVED_INI, encoding="utf-8")
    return commands


def _state(commands: Commands) -> list[bytes]:
    """Read the changelog files and the evidence record."""
    return [(commands.root / name).read_bytes() for name in (ROOT, OLD.file, RECORD)]


def _again(commands: Commands, rendered: Run, *, console: bool = False) -> CommandRun:
    """Revise v0.0.24 once more over a new rendering: a preview, or a yes at the prompt."""
    return replace(commands, starter=FakeStarter(default=rendered)).run("changelog", "v0.0.24", console=console)


def _edit(commands: Commands, old: str, new: str) -> None:
    """Change one passage of the root by hand, as an author would."""
    path = commands.root / ROOT
    content = path.read_bytes()
    assert content.count(old.encode()) == 1
    path.write_bytes(content.replace(old.encode(), new.encode()))


@pytest.mark.parametrize("case", [
    (STANDARD, _LINES, None, _RECORDED_LIST), (_TAGGED_HEAD, _LINES, None, _RECORDED_LIST), (_NOTED, _NOTED_LINES, None, _RECORDED_LIST),
    (STANDARD, _LINES, _TWO_GROUPS, _RECORDED_GROUPS),
], ids=["standard", "tagged-head", "noted", "two-groups"])
def test_the_recorded_state_is_what_a_revision_writes(case: tuple[PlanningProject, str, Run | None, str], git_sandbox: GitSandbox,
                                                      lock_facts: LockFacts) -> None:
    """The authored starting state and a real revision give the same root and the same evidence, byte for byte."""
    project, lines, rendered, recorded = case
    commands = _recorded(git_sandbox, lock_facts, project=project, recorded=recorded)
    authored = [(commands.root / name).read_bytes() for name in (ROOT, RECORD)]
    (commands.root / RECORD).unlink()
    revised = _revised(git_sandbox, lock_facts, rendered, project=project, lines=lines)
    assert [(revised.root / name).read_bytes() for name in (ROOT, RECORD)] == authored


def test_a_legacy_section_without_baseline_proposes_lines(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: revision of a legacy section with no baseline: status 2 proposing a line range; nothing written."""
    commands = _commands(git_sandbox, lock_facts, STANDARD)
    before = tree(commands.root)
    run = commands.run("changelog", "v0.0.24")
    assert (run.status, run.out, tree(commands.root)) == (_INVALID, "", before)
    assert "--commit-list-lines" in run.err


def test_named_lines_preview_exactly_those_lines(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: `--commit-list-lines` naming the region: the preview replaces exactly those lines; nothing written yet."""
    commands = _commands(git_sandbox, lock_facts, STANDARD)
    before = tree(commands.root)
    run = commands.run("changelog", "v0.0.24", "--commit-list-lines", _LINES)
    assert (run.status, tree(commands.root)) == (_EXECUTION, before)
    removed = [int(number) for number in re.findall(r"^- line (\d+):", run.out, re.MULTILINE)]
    assert removed
    assert (min(removed) >= int(_LINES.split(":", maxsplit=1)[0]), max(removed) < int(_LINES.split(":")[1])) == (True, True)
    assert "commit list of v0.0.24 revised" in run.out


def test_an_empty_list_takes_the_fresh_list_before_the_named_line(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row (`40:40`): v0.0.24 holds notes and no list; `--commit-list-lines 18:18` previews the list inserted at line 18."""
    run = _commands(git_sandbox, lock_facts, _EMPTY_LIST).run("changelog", "v0.0.24", "--commit-list-lines", "18:18")
    assert run.status == _EXECUTION
    assert not re.search(r"^- line \d+:", run.out, re.MULTILINE)
    assert re.search(r"^\+ line 18: ### Features \(v0\.0\.24\)$", run.out, re.MULTILINE)


def test_an_unchanged_section_with_blank_lines_matches_its_baseline(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Rows: revised, the section has a baseline; blank lines between its groups and in its notes cause no false refusal."""
    rendered = Run(output("### Fixes", "- fix: one", "", "### Features", "- one"))
    commands = _revised(git_sandbox, lock_facts, rendered, project=_NOTED, lines=_NOTED_LINES)
    assert commands.run("changelog", "v0.0.24").out == "unchanged\n"


def test_a_bullet_also_in_the_notes_is_replaced_only_in_the_list(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: `- one` both in the notes and in the recorded list: only the list at the recorded offset is replaced."""
    commands = _recorded(git_sandbox, lock_facts, project=_NOTED)
    run = _again(commands, Run(output("### Features", "- changed")), console=True)
    root = (commands.root / ROOT).read_text(encoding="utf-8")
    assert (run.status, root.count("\n- one\n"), "First paragraph.\n\n- one\n\nLast paragraph." in root) == (0, 1, True)
    assert "### Features (v0.0.24)\n- changed\n" in root


def test_a_byte_preserving_move_keeps_the_recorded_baseline(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row, first half: revised in the root, then moved to an archive as it is: the section's bytes and its baseline are kept.

    HEAD carries `v0.0.25`, so no run renders an unreleased section. The next case revises from the state checked here.
    """
    commands = _moved(git_sandbox, lock_facts)
    authored = _state(commands)
    commands = _recorded(git_sandbox, lock_facts, project=_TAGGED_HEAD)
    (commands.root / OLD.file).unlink()
    (commands.root / _RELEASE_INI).write_text(_ARCHIVED_INI, encoding="utf-8")
    assert commands.run("changelog", console=True).status == 0
    assert _state(commands) == authored


def test_a_revision_after_a_move_replaces_the_list_in_the_archive(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row, second half: the next revision finds the list at its recorded offset in the archive and replaces it there."""
    commands = _moved(git_sandbox, lock_facts)
    run = _again(commands, Run(output("### Features", "- changed")), console=True)
    archive = (commands.root / OLD.file).read_text(encoding="utf-8")
    assert (run.status, "### Features (v0.0.24)\n- changed\n" in archive, "- one" in archive) == (0, True, False)


def test_an_old_list_quoted_in_the_notes_shows_both_candidates(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: the old list quoted in the notes, then the real bullet edited: status 2, both passages kept, two ranges shown."""
    commands = _recorded(git_sandbox, lock_facts)
    _edit(commands, _RECORDED_LIST, _QUOTED_NOTES + _RECORDED_LIST.replace("- one", "- one, edited"))
    before = tree(commands.root)
    run = _again(commands, Run(output("### Features", "- changed")))
    assert (run.status, run.out, tree(commands.root)) == (_INVALID, "", before)
    assert (_AT in run.err, _MATCHING in run.err, "--commit-list-lines" in run.err) == (True, True, True)


def test_an_editorial_heading_above_the_list_moves_it_to_the_named_lines(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: an editorial `### 🚀 Features` above the list: status 2 with both ranges; naming the shifted list revises it."""
    commands = _recorded(git_sandbox, lock_facts)
    _edit(commands, "### Features (v0.0.24)", _EDITORIAL + "### Features (v0.0.24)")
    changed = Run(output("### Features", "- changed"))
    refused = _again(commands, changed)
    assert (refused.status, _AT in refused.err, _MATCHING in refused.err) == (_INVALID, True, True)
    run = replace(commands, starter=FakeStarter(default=changed)).run("changelog", "v0.0.24", "--commit-list-lines", "23:25",
                                                                        console=True)
    root = (commands.root / ROOT).read_text(encoding="utf-8")
    assert (run.status, _EDITORIAL + "### Features (v0.0.24)\n- changed\n" in root) == (0, True)


def test_a_parser_change_replaces_only_the_recorded_region(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: a recorded baseline and a changed rendering: previewed, then written by `--accept`; a new baseline recorded."""
    commands = replace(_recorded(git_sandbox, lock_facts), starter=FakeStarter(default=Run(output("### Features", "- changed"))))
    assert commands.run("changelog", "v0.0.24").status == _EXECUTION
    run = commands.run("changelog", "v0.0.24", "--accept")
    assert (run.status, run.out.splitlines()[:2]) == (0, [f"replaced {ROOT}", f"replaced {RECORD}"])
    assert "- changed" in (commands.root / ROOT).read_text(encoding="utf-8")


def test_a_renamed_group_replaces_the_region_holding_both_groups(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: groups `Old` and `Features` recorded, `Old` renamed `New` with a changed bullet: `Old` goes, `New` comes."""
    commands = _recorded(git_sandbox, lock_facts, recorded=_RECORDED_GROUPS)
    run = _again(commands, Run(output("### New", "- new", "", "### Features", "- one")), console=True)
    root = (commands.root / ROOT).read_text(encoding="utf-8")
    assert (run.status, "### Old" in root, "- old" in root, "### New" in root) == (0, False, False, True)


def test_an_editorial_bullet_inside_the_list_fails_with_candidates(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: an editorial bullet added inside the recorded list: status 2, the section changed; bytes kept."""
    commands = _recorded(git_sandbox, lock_facts)
    path = commands.root / ROOT
    path.write_bytes(path.read_bytes().replace(b"- one\n", b"- one\n- an editorial bullet\n", 1))
    before = tree(commands.root)
    run = _again(commands, Run(output("### Features", "- changed")))
    assert (run.status, run.out, tree(commands.root)) == (_INVALID, "", before)


def test_an_empty_rendering_removes_the_recorded_list(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: an empty fresh rendering, confirmed at the prompt: the recorded list is removed."""
    commands = _recorded(git_sandbox, lock_facts)
    run = _again(commands, Run(output()), console=True)
    assert (run.status, "- one" in (commands.root / ROOT).read_text(encoding="utf-8")) == (0, False)


_DATED = message("2026-11-12 -- Groundhog Shares the Stopwatch", "Consumer runs choose their budgets.\n\n[valid] stays here.\n",
                 validated=True)


def _first(sandbox: GitSandbox, lock_facts: LockFacts, declared: tuple[Tag, ...]) -> tuple[CommandRun, str]:
    """Run a first render, no root yet, over the declared tags; return the run and the written root."""
    commands = _commands(sandbox, lock_facts, PlanningProject({HEADER_FILE: HEADER}, notes=NOTES, declared=declared))
    run = commands.run("changelog")
    return run, (commands.root / ROOT).read_text(encoding="utf-8")


def test_a_first_render_takes_the_whole_subject_and_cleans_the_annotation(git_sandbox: GitSandbox,
                                                                           lock_facts: LockFacts) -> None:
    """Rows: the whole dated subject is the title; the trailer and final `[valid]` go, a `[valid]` in prose stays."""
    run, root = _first(git_sandbox, lock_facts, (RELEASES[0], annotated("v0.0.24", "c5", _DATED, "2026-11-12T18:30")))
    assert run.status == 0
    assert "## [v0.0.24] - 2026-11-12 - 2026-11-12 -- Groundhog Shares the Stopwatch\n" in root
    assert ("[valid] stays here." in root, ENGINE_TRAILER in root, "\n[valid]\n" in root) == (True, False, False)


def test_aliases_with_different_messages_are_named_in_local_time(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: `0.0.24` tagged first and `v0.0.24` later with another message: date from the first, title from the second."""
    older = annotated("0.0.24", "c5", message("Older Subject", "Older notes.\n"), "2025-10-06T09:38", 2)
    newer = annotated("v0.0.24", "c5", message("Newer Subject", "Newer notes.\n"), "2026-12-01T10:00")
    run, root = _first(git_sandbox, lock_facts, (RELEASES[0], older, newer))
    assert run.status == 0
    assert "## [v0.0.24] - 2025-10-06 - Newer Subject\n\nNewer notes.\n" in root
    first = (older.tagger[0] if older.tagger else datetime.now(UTC)).astimezone()
    assert f"0.0.24, tagged first, at {first:%Y-%m-%d %H:%M:%S %:z}" in run.err


@pytest.mark.parametrize(("declared", "notice"), [
    ((annotated("0.0.24", "c5", message("Older Subject", "Older notes.\n"), "2026-11-12T09:30"), lightweight("v0.0.24", "c5")),
     True),
    ((lightweight("0.0.24", "c5"), annotated("v0.0.24", "c5", message("Older Subject", "Older notes.\n"), "2026-11-12T09:30")),
     True),
    (aliases(["v0.0.24", "0.0.24"], "c5", message("Older Subject", "Older notes.\n"), date=tagger("2026-11-12T09:30")), False),
], ids=["annotated-then-ref", "ref-then-annotated", "one-tag-object"])
def test_mixed_aliases_take_the_annotated_one(git_sandbox: GitSandbox, lock_facts: LockFacts,
                                              declared: tuple[Tag, ...], *, notice: bool) -> None:
    """Rows (Q32): an annotated alias beside a ref to the commit gives every field and a notice; one tag object, none."""
    run, root = _first(git_sandbox, lock_facts, (RELEASES[0], *declared))
    assert run.status == 0
    assert "## [v0.0.24] - 2026-11-12 - Older Subject\n\nOlder notes.\n" in root
    assert ("release v0.0.24" in run.err) is notice


def test_equal_instants_in_different_offsets_take_the_naming_alias_day(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: `0.0.24` at 00:30 +02:00 and `v0.0.24` at 22:30 +00:00 the day before, one instant: the naming alias's day."""
    text = message("Same Instant", "Instant notes.\n")
    declared = (annotated("0.0.24", "c5", text, "2026-11-13T00:30", 2), annotated("v0.0.24", "c5", text, "2026-11-12T22:30", 0))
    run, root = _first(git_sandbox, lock_facts, (RELEASES[0], *declared))
    assert (run.status, "## [v0.0.24] - 2026-11-12 - Same Instant\n\nInstant notes.\n" in root) == (0, True)
    assert "tagged at the same instant" in run.err


def test_notes_are_the_stored_annotation_without_restored_headings(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: Git's cleanup dropped the annotation's `#` lines when the tag was made: the notes are the stored body as it is."""
    body = "Consumer runs choose their budgets.\n\n- groundhog: share the stopwatch\n"
    run, root = _first(git_sandbox, lock_facts, (RELEASES[0], annotated("v0.0.24", "c5", message("Cleaned", body, validated=True),
                                                                        "2026-11-12T09:30")))
    assert (run.status, f"## [v0.0.24] - 2026-11-12 - Cleaned\n\n{body}" in root, "Key changes" in root) == (0, True, False)


# eof
