"""Recovery acceptance rows (AC1, AC3, AC4, AC5, AC7) through `cli.main`.

Step 13 of v0.14.0 changelog-management (design "Acceptance cases for the
changelog-management design"; plan acceptance ownership map). Each case
writes a project in the sandbox's repository `A`, `version.txt` at
`0.0.25-SNAPSHOT`, tags `v0.0.23` and `v0.0.24`, and runs `changelog`
through the shipped handler, its writes and removals going through Step
11's recording ports:

- Injected failures: one on the third write of the split restores the
  earlier writes and removes the created files, status 1; one while
  restoring is status 3 naming the unrestored file and its retained copy; a
  render failure after the rules file joined the write set leaves no rules
  file.
- A run killed between its writes (a `BaseException` raised after the
  archive's write, so no handler restores): the misplaced section is in
  neither working file; the next run fails with status 2 naming the
  evidence and each path of its write set, not the missing section, and
  the retained copies give back the original bytes.
- Leftover evidence: `writing` changelog evidence stops the next `uc` with
  status 2 naming each path of its write set, ahead of an early check
  failure; version evidence stops a would-be preview; `writing` evidence of
  one domain stops the other domain's writer (`uc` or `versions set`) and
  completed standalone residue of either domain goes with a notice, also
  after recovering the lock of a dead owner; evidence whose manifest cannot
  be read names the files its directory holds; complete evidence another
  lifecycle transaction owns is named and never removed.
- An empty plan while another operation holds the lock is status 1, and
  `unchanged` is never printed.
- Endings and fences: a root mixing LF and CRLF, an archive ending unlike
  the root, a curated file left inside a fence and a rule leaving a fence
  open each fail with status 2 naming where.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.acceptance_support import hold
from tests.unit.tools.release_workflow.changelog_cliff_fake import FakeStarter, Run
from tests.unit.tools.release_workflow.changelog_command_support import (
    HOME,
    Commands,
    curated_project,
    curated_root,
    home_files,
    tree,
)
from tests.unit.tools.release_workflow.changelog_support import (
    HEADER,
    PlanningProject,
    archive_ini,
    archive_range,
    archive_text,
    released,
    root_text,
    unreleased,
)
from tests.unit.tools.release_workflow.changelog_transition_support import (
    NOTES,
    OLD,
    RULES,
    STANDARD,
    TARGET,
    split_project,
)
from tests.unit.tools.release_workflow.managed_transition_support import (
    CHANGELOG_EVIDENCE,
    CHANGELOG_WRITE_SET,
    Recorder,
    changelog_manifest,
)
from tests.unit.tools.release_workflow.version_support import (
    EVIDENCE_NAME,
    declare_evidence,
)
from tools.release_workflow.changelog.inputs import HEADER_FILE
from tools.release_workflow.changelog.placement import ROOT
from tools.release_workflow.changelog.preview_record import RECORD_FILE
from tools.release_workflow.changelog.provenance import RECORD
from tools.release_workflow.changelog.rules import RULES_FILE
from tools.release_workflow.managed_evidence import EvidenceManifest, EvidenceState
from tools.release_workflow.windows_process import ProcessState

if TYPE_CHECKING:
    from pathlib import Path

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

_EXECUTION = 1
_INVALID = 2
_INCOMPLETE = 3
_LOW = archive_range("0.0.20", "0.0.23")
_ONE = archive_range("0.0.24", "0.0.24")
_VERSION_MANIFEST = EvidenceManifest("standalone", "0.14.0", EvidenceState.WRITING, "2026-11-09T12:00:00+01:00", ()).encode()
_VERSION_RESIDUE = EvidenceManifest("standalone", "0.14.0", EvidenceState.COMPLETE, "2026-11-09T12:00:00+01:00", ()).encode()
_SET = ("versions", "set", "0.0.26-SNAPSHOT")
_DEAD_PID = 77


class _Killed(BaseException):  # noqa: N818 - a simulated process death, not an error a caller handles
    """The run's process dies between two of its writes: no handler runs, no restoration happens."""


def _yes(_preview: str) -> bool:
    """Answer yes."""
    return True


def _misplaced() -> PlanningProject:
    """`0.0.24` held by mistake in the declared `0.0.20-0.0.23` archive; the root, where it belongs, lacks it."""
    ini = "[changelog]\nrecent-from = 0.0.24\n" + archive_ini("0.0.20", "0.0.23")
    files = {HEADER_FILE: HEADER, ROOT: root_text([unreleased(TARGET)], [_LOW]),
             _LOW.file: archive_text(_LOW, [released("0.0.24"), released("0.0.23")])}
    return PlanningProject(files, ini, notes=NOTES, raw=RULES)


def _restore_by_hand(root: Path, evidence: Path) -> tuple[str, ...]:
    """Put back each retained copy the manifest lists and remove each file it says did not exist; return the paths."""
    manifest = EvidenceManifest.decode((evidence / "manifest.json").read_bytes())
    for entry in manifest.files:
        target = root / entry.path
        if entry.copy is None:
            target.unlink(missing_ok=True)
        else:
            target.write_bytes((evidence / entry.copy).read_bytes())
    return tuple(entry.path for entry in manifest.files)


def test_a_run_killed_between_its_writes_is_named_by_the_next_run(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: the run moving `0.0.24` to the root is killed after the archive's write; the next run names the evidence.

    The section is then in neither working file. The next run fails with status 2 naming each path of the write set,
    not the missing section, and the retained copies give back the original bytes.
    """
    recorder = Recorder(git_sandbox.home / "A" / HOME)
    archive = _LOW.file.rsplit("/", 1)[-1]

    def die(_position: int) -> None:
        if recorder.events[-1] == ("write", archive):
            raise _Killed

    recorder.after = die
    commands = Commands(git_sandbox, lock_facts, confirm=_yes, recorder=recorder)
    commands.write(_misplaced())
    before = tree(commands.root)
    with pytest.raises(_Killed):
        commands.run("changelog", console=True)
    killed = tree(commands.root)
    assert ("## [v0.0.24]" in killed[_LOW.file].decode(), killed[ROOT] == before[ROOT]) == (False, True)
    run = replace(commands, recorder=None).run("changelog")
    assert (run.status, run.out, "has no section" in run.err) == (_INVALID, "", False)
    paths = _restore_by_hand(commands.root, next((commands.root / HOME).glob("a.changelog-transition.*")))
    assert all(path in run.err for path in paths)
    assert tree(commands.root) == before


def _split(sandbox: GitSandbox, lock_facts: LockFacts, recorder: Recorder) -> Commands:
    """Write the split, confirmed interactively, its writes through the recorder."""
    commands = Commands(sandbox, lock_facts, confirm=_yes, recorder=recorder)
    commands.write(split_project())
    return commands


def test_a_failure_on_the_third_write_restores_the_set(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: the split's third write fails: the two created archives are removed, nothing else changed, status 1."""
    recorder = Recorder(git_sandbox.home / "A" / HOME, fail_at=3)
    commands = _split(git_sandbox, lock_facts, recorder)
    before = tree(commands.root)
    run = commands.run("changelog", console=True)
    assert (run.status, tree(commands.root)) == (_EXECUTION, before)
    assert recorder.events[:3] == [("write", _LOW.file.rsplit("/", 1)[-1]), ("write", _ONE.file.rsplit("/", 1)[-1]),
                                   ("write", ROOT)]
    assert "restored" in run.err


def test_a_failure_while_restoring_is_status_3(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: the record's write fails, then restoring the root fails: status 3 naming the root and its retained copy."""
    root_writes: list[str] = []

    def second_root_write(kind: str, name: str) -> bool:
        if (kind, name) == ("write", ROOT):
            root_writes.append(name)
        return len(root_writes) == 2  # noqa: PLR2004 - the root's restore is its second write

    recorder = Recorder(git_sandbox.home / "A" / HOME, fail_at=4, fail_when=second_root_write)
    run = _split(git_sandbox, lock_facts, recorder).run("changelog", console=True)
    assert run.status == _INCOMPLETE
    assert ROOT in run.err
    assert "original" in run.err


def test_a_render_failure_leaves_no_rules_file(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: the rules file would be created, then git-cliff fails: status 1, no rules file, the changelog unchanged."""
    commands = Commands(git_sandbox, lock_facts, starter=FakeStarter(runs=[Run(status=1, stderr=b"injected render failure")]))
    commands.write(PlanningProject(STANDARD.files, notes=NOTES))
    before = tree(commands.root)
    run = commands.run("changelog")
    assert (run.status, tree(commands.root), (commands.root / RULES_FILE).exists()) == (_EXECUTION, before, False)


def test_writing_evidence_stops_the_next_run(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: `writing` changelog evidence: the next `uc` stops with status 2 naming each path of its write set."""
    commands = Commands(git_sandbox, lock_facts)
    commands.write(STANDARD)
    declare_evidence(commands.root / HOME, CHANGELOG_EVIDENCE, changelog_manifest())
    before = tree(commands.root)
    run = commands.run("changelog")
    assert (run.status, run.out, tree(commands.root)) == (_INVALID, "", before)
    assert "stops this transition" in run.err
    assert all(path in run.err for path in CHANGELOG_WRITE_SET)


@dataclass(frozen=True)
class _Meeting:
    """One domain's evidence, the other domain's writer that meets it, and whether that writer stops."""

    name: str
    manifest: bytes
    command: tuple[str, ...]
    stops: bool


@pytest.mark.parametrize("recovered", [False, True], ids=["free-lock", "dead-owner"])
@pytest.mark.parametrize("meeting", [
    _Meeting(EVIDENCE_NAME, _VERSION_MANIFEST, ("changelog",), stops=True),
    _Meeting(CHANGELOG_EVIDENCE, changelog_manifest(), _SET, stops=True),
    _Meeting(EVIDENCE_NAME, _VERSION_RESIDUE, ("changelog",), stops=False),
    _Meeting(CHANGELOG_EVIDENCE, changelog_manifest(state=EvidenceState.COMPLETE), _SET, stops=False),
], ids=["version-writing-then-uc", "changelog-writing-then-versions-set", "version-residue-then-uc",
        "changelog-residue-then-versions-set"])
def test_evidence_meets_the_other_domains_writer(git_sandbox: GitSandbox, lock_facts: LockFacts, meeting: _Meeting, *,
                                                 recovered: bool) -> None:
    """Rows (Q31): one domain's evidence meets the other domain's writer, with a free lock or a dead owner's.

    Unfinished evidence stops the writer with status 2 naming it; completed standalone residue goes with a notice.
    """
    commands = Commands(git_sandbox, lock_facts)
    commands.write(STANDARD)
    evidence = declare_evidence(commands.root / HOME, meeting.name, meeting.manifest)
    if recovered:
        hold(commands.root, lock_facts, _DEAD_PID)
        lock_facts.states[_DEAD_PID] = ProcessState.DEAD
    run = commands.run(*meeting.command)
    assert (run.status, evidence.is_dir()) == ((_INVALID, True) if meeting.stops else (0, False))
    assert (meeting.name in run.err, "removed completed standalone residue" in run.err) == (True, not meeting.stops)


def test_evidence_comes_before_an_early_check_failure(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: the header missing while unfinished changelog evidence exists: status 2 with the evidence diagnostic."""
    commands = Commands(git_sandbox, lock_facts)
    commands.write(STANDARD)
    (commands.root / HEADER_FILE).unlink()
    declare_evidence(commands.root / HOME, CHANGELOG_EVIDENCE, changelog_manifest())
    run = commands.run("changelog")
    assert (run.status, CHANGELOG_EVIDENCE in run.err, HEADER_FILE in run.err) == (_INVALID, True, False)


def test_version_evidence_stops_a_would_be_preview(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: a would-be preview while version evidence is unfinished: status 2, no preview, no record."""
    commands = Commands(git_sandbox, lock_facts)
    commands.write(split_project())
    declare_evidence(commands.root / HOME, EVIDENCE_NAME, _VERSION_MANIFEST)
    run = commands.run("changelog")
    assert (run.status, run.out, RECORD_FILE in home_files(commands.root)) == (_INVALID, "", False)
    assert EVIDENCE_NAME in run.err


def test_unreadable_evidence_names_the_files_it_holds(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: a manifest that cannot be read: status 2 saying the write set cannot be listed, naming the files held."""
    commands = Commands(git_sandbox, lock_facts)
    commands.write(STANDARD)
    declare_evidence(commands.root / HOME, CHANGELOG_EVIDENCE, b"not a manifest", {"original.1": b"bytes"})
    run = commands.run("changelog")
    assert (run.status, "its write set cannot be listed" in run.err, "original.1" in run.err) == (_INVALID, True, True)


def test_lifecycle_evidence_of_another_transaction_is_kept(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: complete evidence another lifecycle transaction owns: status 2 naming it; never removed."""
    commands = Commands(git_sandbox, lock_facts)
    commands.write(STANDARD)
    evidence = declare_evidence(commands.root / HOME, CHANGELOG_EVIDENCE,
                                changelog_manifest(owner="release-0.0.25", state=EvidenceState.COMPLETE))
    run = commands.run("changelog")
    assert (run.status, "may belong to the transaction release-0.0.25" in run.err, evidence.is_dir()) == (_INVALID, True, True)


def test_an_empty_plan_under_another_lock_never_prints_unchanged(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: nothing to write while another operation holds the lock: status 1, `unchanged` never printed."""
    commands = Commands(git_sandbox, lock_facts)
    commands.write(STANDARD)
    assert commands.run("changelog").status == 0
    hold(commands.root, lock_facts, 7)
    run = commands.run("changelog")
    assert (run.status, run.out) == (_EXECUTION, "")
    assert "another operation holds this project" in run.err


def _mixed() -> PlanningProject:
    """A root whose `0.0.23` section ends its lines with CRLF while the rest uses LF."""
    root = root_text([unreleased(TARGET), released("0.0.24"), released("0.0.23").replace("\n", "\r\n")])
    return PlanningProject({HEADER_FILE: HEADER, ROOT: root}, notes=NOTES, raw=RULES)


def _crlf_archive() -> PlanningProject:
    """An LF root and a declared CRLF archive."""
    ini = "[changelog]\nrecent-from = 0.0.24\n" + archive_ini("0.0.20", "0.0.23")
    files = {HEADER_FILE: HEADER, ROOT: root_text([unreleased(TARGET), released("0.0.24")], [_LOW]),
             _LOW.file: archive_text(_LOW, [released("0.0.23")]).replace("\n", "\r\n")}
    return PlanningProject(files, ini, notes=NOTES, raw=RULES)


def _open_fence_rule() -> PlanningProject:
    """A project rule whose replacement opens a fence in the rendered list."""
    rule = b"[[rule]]\npattern = '- one'\nreplace = '```text'\n"
    return PlanningProject(STANDARD.files, notes=NOTES, raw={RULES_FILE: rule})


@pytest.mark.parametrize(("project", "fragments"), [
    (_mixed(), (f"{ROOT}:",)),
    (_crlf_archive(), (_LOW.file,)),
    (_open_fence_rule(), ("rule 1",)),
], ids=["mixed-endings", "archive-ending", "rule-open-fence"])
def test_endings_and_fences_are_status_2(git_sandbox: GitSandbox, lock_facts: LockFacts, project: PlanningProject,
                                         fragments: tuple[str, ...]) -> None:
    """Rows: mixed endings, an archive ending unlike the root's, a rule leaving a fence open: status 2 naming where."""
    commands = Commands(git_sandbox, lock_facts)
    commands.write(project)
    before = tree(commands.root)
    run = commands.run("changelog")
    assert (run.status, run.out, tree(commands.root)) == (_INVALID, "", before)
    for fragment in fragments:
        assert fragment in run.err


def test_a_curated_file_left_inside_a_fence_names_its_opening_line(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: a curated root ending inside a fence: status 2 naming the line that opened it."""
    commands = Commands(git_sandbox, lock_facts)
    commands.write(curated_project({ROOT: curated_root() + "```text\nopen\n"}))
    run = commands.run("changelog")
    assert (run.status, run.out) == (_INVALID, "")
    assert f"{ROOT}:23" in run.err


def test_the_split_records_the_new_archives(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """The split through the recorder, nothing injected: the record lists the new archives, the old one is gone."""
    commands = _split(git_sandbox, lock_facts, Recorder(git_sandbox.home / "A" / HOME))
    assert commands.run("changelog", console=True).status == 0
    record = (commands.root / RECORD).read_text(encoding="utf-8")
    assert (_LOW.file in record, OLD.file in record, (commands.root / OLD.file).exists()) == (True, False, False)


# eof
