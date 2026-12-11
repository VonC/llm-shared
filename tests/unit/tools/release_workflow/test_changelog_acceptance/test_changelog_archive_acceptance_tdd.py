"""Archive acceptance rows (AC1, AC3) through `cli.main`.

Step 13 of v0.14.0 changelog-management (design "Acceptance cases for the
changelog-management design"; plan acceptance ownership map). Each case
writes a generated project in the sandbox's repository `A`, `version.txt` at
`0.0.25-SNAPSHOT`, tags `v0.0.23` and `v0.0.24` on `c4` and `c5`, and runs
`changelog` through the shipped handler over the fake starter. The split
moves the `0.0.20-0.0.24` archive the engine wrote, listed in the
provenance record, into `0.0.20-0.0.23` and `0.0.24-0.0.24`:

- The split, interactive yes: both archives created, the old one deleted,
  two links, the record updated. Non-interactive: the complete preview on
  stdout with no digest, status 1, no project file written, the preview
  remembered; on a fresh checkout the home holds only its ignore file and
  the record.
- Approval flows: `--accept` with no preview; the root edited since the
  preview, before the first plan or before the lock; two flows, the last
  preview written; a check failure between the preview and `--accept`,
  then repaired to the previewed state (written) or otherwise (previewed
  again); interactive yes, then the root changed before the lock;
  archive ranges changed between the first pass and the lock; contention
  during a would-be preview.
- Ownership: an undeclared archive outside the record holding a placed
  section; a recorded archive with a staged edit, changed by a commit, or
  recreated at an ignored path; a clean CRLF checkout of recorded LF bytes
  deleted; a hand-recreated file with the engine's preamble kept.
- Layout: no root beside an archive of another range previews the
  repartition; a first render inserting into an archive keeps its bytes; a
  former last section ending with its line ending is followed directly by
  the section moved in after it; a section moved to the end of a new archive
  keeps its trailing empty lines; a
  release in a gap, an archive without `recent-from`, a missing link back,
  an unreleased section in an archive, a lightweight-only release with no
  root, a stray preamble line and a span that must be followed but has no
  line ending each fail with status 2; a declared range with no release
  gets no file and no link.
"""

from __future__ import annotations

import re
from dataclasses import replace
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.acceptance_support import hold
from tests.unit.tools.release_workflow.changelog_cliff_fake import FakeStarter
from tests.unit.tools.release_workflow.changelog_command_support import (
    HOME,
    Commands,
    home_files,
    tree,
)
from tests.unit.tools.release_workflow.changelog_history_support import lightweight
from tests.unit.tools.release_workflow.changelog_support import (
    HEADER,
    RELEASES,
    PlanningProject,
    archive_ini,
    archive_range,
    archive_text,
    link_block,
    released,
    root_text,
    unreleased,
)
from tests.unit.tools.release_workflow.changelog_transition_support import (
    NOTES,
    OLD,
    RELEASED,
    RULES,
    STANDARD,
    TARGET,
    linked_project,
    split_project,
)
from tools.release_workflow.changelog.inputs import HEADER_FILE
from tools.release_workflow.changelog.placement import ROOT
from tools.release_workflow.changelog.preview_record import RECORD_FILE
from tools.release_workflow.changelog.provenance import (
    RECORD,
    ArchiveEntry,
    ProvenanceRecord,
    encode,
    normalized_sha256,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

_EXECUTION = 1
_INVALID = 2
_LOW = archive_range("0.0.20", "0.0.23")
_ONE = archive_range("0.0.24", "0.0.24")
_DIGEST = re.compile(r"\b[0-9a-f]{64}\b")
_RELEASE_INI = ".release.ini"


def _yes(_preview: str) -> bool:
    """Answer yes."""
    return True


def _commands(sandbox: GitSandbox, lock_facts: LockFacts, project: PlanningProject, *,
              confirm: Callable[[str], bool] | None = None) -> Commands:
    """Write the project and bind the case's seams: no prompt expected unless an answer is given."""
    commands = Commands(sandbox, lock_facts) if confirm is None else Commands(sandbox, lock_facts, confirm=confirm)
    commands.write(project)
    return commands


def _edit(commands: Commands, path: str, old: str, new: str) -> None:
    """Change one text of a project file."""
    target = commands.root / path
    target.write_bytes(target.read_bytes().replace(old.encode(), new.encode(), 1))


def _edit_last(commands: Commands, old: str, new: str) -> None:
    """Change the root's last occurrence of a text, in a released section no render rebuilds."""
    target = commands.root / ROOT
    head, found, tail = target.read_bytes().rpartition(old.encode())
    assert found
    target.write_bytes(head + new.encode() + tail)


def test_the_split_interactive_yes_writes_both_archives(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: interactive yes: two archives created, the old one deleted, two root links, the record updated."""
    commands = _commands(git_sandbox, lock_facts, split_project(), confirm=_yes)
    run = commands.run("changelog", console=True)
    assert run.status == 0
    assert ((commands.root / _LOW.file).is_file(), (commands.root / _ONE.file).is_file(),
            (commands.root / OLD.file).exists()) == (True, True, False)
    assert link_block([_ONE, _LOW]) in (commands.root / ROOT).read_text(encoding="utf-8")
    record = (commands.root / RECORD).read_text(encoding="utf-8")
    assert (_LOW.file in record, _ONE.file in record, OLD.file in record) == (True, True, False)


def test_the_split_non_interactive_previews_without_digest(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: no `--accept`: the complete preview on stdout, status 1, no project file written, the preview remembered."""
    commands = _commands(git_sandbox, lock_facts, split_project())
    before = tree(commands.root)
    run = commands.run("changelog")
    assert (run.status, tree(commands.root)) == (_EXECUTION, before)
    assert (run.out.startswith("preview: confirmation needed\n"), run.out.endswith("end of preview\n")) == (True, True)
    assert (_DIGEST.search(run.out), _DIGEST.search(run.err)) == (None, None)
    assert RECORD_FILE in home_files(commands.root)


def test_a_fresh_checkouts_preview_leaves_only_the_ignore_file_and_the_record(git_sandbox: GitSandbox,
                                                                            lock_facts: LockFacts) -> None:
    """Row: no artifact home yet: status 1 with the preview; the home holds its `.gitignore` and the record only."""
    commands = _commands(git_sandbox, lock_facts, split_project())
    assert home_files(commands.root) == []
    assert commands.run("changelog").status == _EXECUTION
    assert home_files(commands.root) == [".gitignore", RECORD_FILE]


def test_accept_without_a_preview_fails(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: `--accept` with no earlier preview: status 1 saying to run once without it; nothing written."""
    commands = _commands(git_sandbox, lock_facts, linked_project())
    before = tree(commands.root)
    run = commands.run("changelog", "--accept")
    assert (run.status, run.out, tree(commands.root)) == (_EXECUTION, "", before)
    assert "--accept found no remembered preview" in run.err


@pytest.mark.parametrize("during", [False, True], ids=["before-first-plan", "before-lock"])
def test_the_root_edited_since_the_preview_is_previewed_again(git_sandbox: GitSandbox, lock_facts: LockFacts, *,
                                                              during: bool) -> None:
    """Rows: `--accept` after the root changed: status 1, the new preview shown; an immediate `--accept` writes it."""
    commands = _commands(git_sandbox, lock_facts, linked_project())
    assert commands.run("changelog").status == _EXECUTION

    def edit() -> None:
        _edit_last(commands, "- feat: share the stopwatch", "- feat: edited since the preview")

    if not during:
        edit()
    edited = replace(commands, starter=FakeStarter(before_child=edit if during else None))
    run = edited.run("changelog", "--accept")
    assert (run.status, run.out.startswith("preview: confirmation needed\n")) == (_EXECUTION, True)
    assert "its new preview is remembered" in run.err
    assert commands.run("changelog", "--accept").status == 0
    assert "- feat: edited since the preview" in (commands.root / ROOT).read_text(encoding="utf-8")


def test_two_flows_write_the_last_preview(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: flow A previews P, the notes change, flow B previews Q, then A's `--accept`: Q is written."""
    commands = _commands(git_sandbox, lock_facts, linked_project())
    assert commands.run("changelog").status == _EXECUTION
    _edit(commands, "version.txt", "Transition notes.", "Second flow notes.")
    assert commands.run("changelog").status == _EXECUTION
    assert commands.run("changelog", "--accept").status == 0
    assert "Second flow notes." in (commands.root / ROOT).read_text(encoding="utf-8")


@pytest.mark.parametrize(("repaired", "expected"), [(True, (0, False)), (False, (_EXECUTION, True))],
                         ids=["to-the-preview", "otherwise"])
def test_a_check_failure_between_the_preview_and_accept_keeps_the_record(git_sandbox: GitSandbox, lock_facts: LockFacts, *,
                                                                        repaired: bool, expected: tuple[int, bool]) -> None:
    """Rows: preview, header removed, `--accept`: status 2, record kept; repaired to the preview, written; otherwise, previewed."""
    commands = _commands(git_sandbox, lock_facts, linked_project())
    assert commands.run("changelog").status == _EXECUTION
    remembered = (commands.root / HOME / RECORD_FILE).read_bytes()
    header = commands.root / HEADER_FILE
    content = header.read_bytes()
    header.unlink()
    assert commands.run("changelog", "--accept").status == _INVALID
    assert (commands.root / HOME / RECORD_FILE).read_bytes() == remembered
    header.write_bytes(content)
    if not repaired:
        _edit_last(commands, "- feat: share the stopwatch", "- feat: repaired otherwise")
    run = commands.run("changelog", "--accept")
    assert (run.status, run.out.startswith("preview: confirmation needed\n")) == expected


def test_a_change_after_an_interactive_yes_stops(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: interactive yes, then the root changed before the lock: status 1, nothing written, the new preview shown."""
    commands = Commands(git_sandbox, lock_facts)

    def change(_preview: str) -> bool:
        _edit(commands, ROOT, "- feat: share the stopwatch", "- feat: changed after the yes")
        return True

    commands = replace(commands, confirm=change)
    commands.write(linked_project())
    run = commands.run("changelog", console=True)
    assert (run.status, run.out.startswith("preview: confirmation needed\n")) == (_EXECUTION, True)
    assert "Older releases:" in (commands.root / ROOT).read_text(encoding="utf-8")


def test_ranges_changed_before_the_lock_preview_the_repartition(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: an ordinary refresh meets new archive ranges under the lock: status 1 with the repartition's preview."""
    ini = "[changelog]\nrecent-from = 0.0.24\n" + archive_ini("0.0.20", "0.0.23")
    commands = Commands(git_sandbox, lock_facts)

    def declare() -> None:
        (commands.root / _RELEASE_INI).write_text(ini, encoding="utf-8")

    commands = replace(commands, starter=FakeStarter(before_child=declare))
    commands.write(STANDARD)
    before = (commands.root / ROOT).read_bytes()
    run = commands.run("changelog")
    assert (run.status, run.out.startswith("preview: confirmation needed\n")) == (_EXECUTION, True)
    assert (commands.root / ROOT).read_bytes() == before


def test_contention_during_a_would_be_preview_prints_nothing(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: another operation holds the lock: status 1, nothing on stdout, no preview remembered."""
    commands = _commands(git_sandbox, lock_facts, linked_project())
    hold(commands.root, lock_facts, 7)
    run = commands.run("changelog")
    assert (run.status, run.out, RECORD_FILE in home_files(commands.root)) == (_EXECUTION, "", False)


def _recorded(content: bytes) -> bytes:
    """Encode a provenance record listing the `0.0.20-0.0.24` archive with the given bytes' normalized digest."""
    return encode(ProvenanceRecord((ArchiveEntry(OLD.file, normalized_sha256(content)),), ()))


@pytest.mark.parametrize(("codes", "said"), [
    (("M ",), "it has staged changes in Git"),
    (("D ", "!!"), "Git does not track it (untracked and ignored)"),
], ids=["staged", "recreated-ignored"])
def test_a_recorded_archive_with_local_changes_stops(git_sandbox: GitSandbox, lock_facts: LockFacts,
                                                     codes: tuple[str, ...], said: str) -> None:
    """Rows: the recorded archive's bytes on disk but staged, or recreated at an ignored path: status 2 naming it."""
    commands = _commands(git_sandbox, lock_facts, split_project())
    git_sandbox.verified_git.facts.history.status(OLD.file, *codes)
    before = tree(commands.root)
    run = commands.run("changelog", console=True)
    assert (run.status, tree(commands.root)) == (_INVALID, before)
    assert f"- {OLD.file}: {RECORD} lists it as an archive the engine wrote, but {said}" in run.err


def test_a_recorded_archive_a_commit_changed_stops(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: the recorded archive changed by a later commit: status 2 saying so; nothing written."""
    project = split_project()
    edited = project.files[OLD.file] + "Edited by hand.\n"
    commands = _commands(git_sandbox, lock_facts, replace(project, files={**project.files, OLD.file: edited}))
    run = commands.run("changelog", console=True)
    assert (run.status, "a commit changed it after the engine wrote it" in run.err) == (_INVALID, True)


def test_a_clean_crlf_checkout_of_recorded_lf_bytes_is_deleted(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: the record holds LF bytes, the checkout CRLF: the normalized digest matches; deleted after the move."""
    project = split_project()
    crlf = {path: text.replace("\n", "\r\n") for path, text in project.files.items()}
    raw = {**project.raw, RECORD: _recorded(project.files[OLD.file].encode())}
    commands = _commands(git_sandbox, lock_facts, replace(project, files=crlf, raw=raw), confirm=_yes)
    assert commands.run("changelog", console=True).status == 0
    assert not (commands.root / OLD.file).exists()


def test_an_unlisted_archive_holding_a_placed_section_fails(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: an undeclared archive outside the record holds a section that is also placed: kept; status 2 naming it."""
    project = replace(linked_project(), files={**linked_project().files, OLD.file: archive_text(OLD, RELEASED)})
    commands = _commands(git_sandbox, lock_facts, project)
    run = commands.run("changelog")
    assert (run.status, OLD.file in run.err, (commands.root / OLD.file).is_file()) == (_INVALID, True, True)


def test_a_hand_recreated_archive_is_kept_with_a_notice(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: a file recreated by hand with the engine's preamble, not in the record, holding nothing placed: kept."""
    stale = archive_range("0.0.10", "0.0.19")
    content = archive_text(stale, [released("0.0.19")])
    commands = _commands(git_sandbox, lock_facts, replace(STANDARD, files={**STANDARD.files, stale.file: content}))
    run = commands.run("changelog")
    assert run.status == 0
    assert f"{stale.file} is kept: {RECORD} does not list it" in run.err
    assert (commands.root / stale.file).read_text(encoding="utf-8") == content


def test_no_root_beside_an_archive_of_another_range_previews_the_repartition(git_sandbox: GitSandbox,
                                                                             lock_facts: LockFacts) -> None:
    """Row: no root and an archive whose sections now belong to another range: preview and confirmation."""
    split = split_project()
    project = replace(split, files={HEADER_FILE: HEADER, OLD.file: split.files[OLD.file]})
    run = _commands(git_sandbox, lock_facts, project).run("changelog")
    assert (run.status, run.out.startswith("preview: confirmation needed\n")) == (_EXECUTION, True)


def test_a_first_render_into_an_archive_keeps_its_bytes(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: no root, archive `0.0.20-0.0.24` holding `0.0.23` ending with a space-only line: `0.0.24` inserted above."""
    tail = released("0.0.23") + " \n\n\n"
    archive = archive_text(OLD, [tail])
    ini = "[changelog]\nrecent-from = 0.0.25\n" + archive_ini("0.0.20", "0.0.24")
    commands = _commands(git_sandbox, lock_facts, PlanningProject({HEADER_FILE: HEADER, OLD.file: archive}, ini, notes=NOTES,
                                                                  raw=RULES), confirm=_yes)
    run = commands.run("changelog", console=True)
    assert run.status == 0
    written = (commands.root / OLD.file).read_text(encoding="utf-8")
    assert written.endswith(tail)
    assert written.index("## [v0.0.24]") < written.index("## [v0.0.23]")
    assert (commands.root / ROOT).is_file()


def _archived(archive: str = archive_text(_LOW, [released("0.0.23")])) -> PlanningProject:
    """A current layout: `0.0.23` in the declared `0.0.20-0.0.23` archive, the target and `0.0.24` in the root."""
    ini = "[changelog]\nrecent-from = 0.0.24\n" + archive_ini("0.0.20", "0.0.23")
    root = root_text([unreleased(TARGET), released("0.0.24")], [_LOW])
    return PlanningProject({HEADER_FILE: HEADER, ROOT: root, _LOW.file: archive}, ini, notes=NOTES, raw=RULES)


def _unended(last: str = released("0.0.24").rstrip("\n")) -> PlanningProject:
    """The root's last section `0.0.24` ends as given, by default with no line ending; the archive's `0.0.23` must follow it."""
    archive = archive_text(OLD, [released("0.0.23")])
    root = root_text([unreleased(TARGET), last], [OLD])
    return PlanningProject({HEADER_FILE: HEADER, ROOT: root, OLD.file: archive}, notes=NOTES,
                           raw={**RULES, RECORD: _recorded(archive.encode())})


def test_a_former_last_section_moves_ahead_with_the_next_heading_following(git_sandbox: GitSandbox,
                                                                           lock_facts: LockFacts) -> None:
    """Row: the root's last section ends with its line ending and no empty line; `0.0.23` follows it directly, verbatim."""
    last = released("0.0.24")[:-1]
    commands = _commands(git_sandbox, lock_facts, _unended(last), confirm=_yes)
    assert commands.run("changelog", console=True).status == 0
    assert last + released("0.0.23") in (commands.root / ROOT).read_text(encoding="utf-8")
    assert not (commands.root / OLD.file).exists()


def test_a_section_moved_to_the_end_of_another_file_keeps_its_empty_lines(git_sandbox: GitSandbox,
                                                                          lock_facts: LockFacts) -> None:
    """Row: `0.0.23`, last in the root with two more empty lines, moves to the end of a new archive, those lines included."""
    tail = released("0.0.23") + "\n\n"
    ini = "[changelog]\nrecent-from = 0.0.24\n" + archive_ini("0.0.20", "0.0.23")
    project = PlanningProject({HEADER_FILE: HEADER, ROOT: root_text([unreleased(TARGET), released("0.0.24"), tail])}, ini,
                              notes=NOTES, raw=RULES)
    commands = _commands(git_sandbox, lock_facts, project, confirm=_yes)
    assert commands.run("changelog", console=True).status == 0
    assert (commands.root / _LOW.file).read_text(encoding="utf-8") == archive_text(_LOW, [tail])


def test_the_archived_layout_is_current(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """The layout the archive refusals start from refreshes the root alone."""
    run = _commands(git_sandbox, lock_facts, _archived()).run("changelog")
    assert (run.status, run.out.splitlines()[0]) == (0, f"replaced {ROOT}")


@pytest.mark.parametrize(("project", "fragments"), [
    (replace(STANDARD, release_ini="[changelog]\nrecent-from = 0.0.24\n" + archive_ini("0.0.20", "0.0.22")),
     ("v0.0.23", "gap")),
    (_archived(archive_text(_LOW, [released("0.0.23")]).replace("Newer releases: [CHANGELOG.md](../CHANGELOG.md)\n\n", "")),
     (_LOW.file, "Newer releases: [CHANGELOG.md](../CHANGELOG.md)")),
    (_archived(archive_text(_LOW, [unreleased("0.0.22"), released("0.0.23")])), (_LOW.file, "unreleased")),
    (PlanningProject({HEADER_FILE: HEADER}, notes=NOTES, declared=(RELEASES[0], lightweight("v0.0.24", "c5")), raw=RULES),
     ("v0.0.24", "annotated")),
    (replace(STANDARD, files={HEADER_FILE: HEADER, ROOT: root_text([unreleased(TARGET), *RELEASED]).replace(
        "\n## [v0.0.25", "A stray line.\n\n## [v0.0.25", 1)}), (f"{ROOT}:", "A stray line.")),
    (_unended(), (ROOT, "line ending")),
], ids=["gap", "link-back-missing", "unreleased-in-archive", "lightweight-only", "preamble-line", "unended-span"])
def test_layout_refusals_are_status_2(git_sandbox: GitSandbox, lock_facts: LockFacts, project: PlanningProject,
                                      fragments: tuple[str, ...]) -> None:
    """Rows: each layout refusal fails with status 2 naming its cause; no project file changes."""
    commands = _commands(git_sandbox, lock_facts, project)
    before = tree(commands.root)
    run = commands.run("changelog")
    assert (run.status, run.out, tree(commands.root)) == (_INVALID, "", before)
    for fragment in fragments:
        assert fragment in run.err


@pytest.mark.parametrize("command", [("changelog",), ("changelog", "v0.0.24"), ("fixes", "dry-run"), ("fixes", "init")])
def test_a_missing_recent_from_fails_every_engine_command(git_sandbox: GitSandbox, lock_facts: LockFacts,
                                                          command: tuple[str, ...]) -> None:
    """Row: an archive declared without `recent-from`: a configuration failure, status 2, for every engine command."""
    commands = _commands(git_sandbox, lock_facts, STANDARD)
    (commands.root / _RELEASE_INI).write_text("[changelog]\n" + archive_ini("0.0.20", "0.0.23"), encoding="utf-8")
    before = tree(commands.root)
    run = commands.run(*command)
    assert (run.status, run.out, tree(commands.root)) == (_INVALID, "", before)
    assert "recent-from: required when an archive is declared" in run.err


def test_a_declared_range_with_no_release_gets_no_file(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: a declared range holding no release: no file, no link, a notice."""
    empty = archive_range("0.0.1", "0.0.9")
    ini = "[changelog]\nrecent-from = 0.0.10\n" + archive_ini("0.0.1", "0.0.9")
    commands = _commands(git_sandbox, lock_facts, replace(STANDARD, release_ini=ini))
    run = commands.run("changelog")
    assert (run.status, (commands.root / empty.file).exists()) == (0, False)
    assert empty.file not in (commands.root / ROOT).read_text(encoding="utf-8")
    assert "0.0.1" in run.err


# eof
