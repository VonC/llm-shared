"""The shared transition: ordered create, replace and delete, read-back, completion and the leftover check.

Step 2 of v0.14.0 changelog-management (design decisions Q23, Q28 and Q31).
A write set is applied in the domain's order, each path compared with its
captured bytes or absence just before its write, so another writer's file,
even one created meanwhile, stops the run and keeps its content; a creation
publishes only while its path is absent, so a file appearing after that
comparison keeps its content too. A write without exactly one capture of the
bytes or absence it was planned from is refused before any evidence. The read-back
requires the planned bytes or the absence of every path in one fresh view,
which the domain's verification receives, and `complete` is marked after it.
Standalone evidence is deleted; lifecycle evidence is kept with a restore
handle. Under the lock, `check_leftover` removes completed standalone residue
of either domain with a notice and stops with status 2 on any other evidence
this call does not own, naming its directory, owner, state and write set, the
paths still unrestored with their retained copies, or the files an unreadable
directory holds.

Step 2 of v0.14.0 build-release-lifecycle: a path rewritten by someone else
before the read-back keeps that content when the run is undone, status 3.
"""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.managed_transition_support import (
    AFTER,
    BEFORE,
    CHANGELOG_EVIDENCE,
    NEW_ARCHIVE,
    OLD_ARCHIVE,
    PROVENANCE,
    RESTORED,
    ROOT_BEFORE,
    ROOT_CHANGELOG,
    Recorder,
    changelog_call,
    changelog_manifest,
    design_order,
    managed_project,
    no_check,
    tree,
)
from tests.unit.tools.release_workflow.version_support import (
    EVIDENCE_NAME,
    FIXED_NOW,
    declare_evidence,
)
from tools.release_workflow.managed_evidence import (
    STANDALONE,
    Capture,
    EvidenceFile,
    EvidenceManifest,
    EvidenceState,
    FileAction,
    remove_managed,
)
from tools.release_workflow.managed_files import create_bytes, replace_bytes
from tools.release_workflow.managed_transition import (
    ManagedResult,
    PlannedWrite,
    TransitionError,
    TransitionOutcome,
    TransitionPorts,
    apply_writes,
    check_leftover,
)
from tools.release_workflow.operation_lock import OperationLock
from tools.release_workflow.sources.model import FileView
from tools.release_workflow.windows_process import process_state

if TYPE_CHECKING:
    from collections.abc import Iterator

_TRANSACTION = "release-0.14.0"
_PREFLIGHT = 2


def test_writes_create_replace_and_delete_in_the_domain_order(tmp_path: Path) -> None:
    """Each path once, in the given order; the evidence records each action and is deleted after completion."""
    project = managed_project(tmp_path, BEFORE)
    recorder = Recorder(project.home)
    result = apply_writes(changelog_call(project, recorder), design_order(tmp_path), verify=no_check)
    assert (result.outcome, result.status, result.diagnostics, result.restore) == (TransitionOutcome.APPLIED, 0, (), None)
    assert recorder.events == [("write", "CHANGELOG.v0.1.0-v0.9.9.md"), ("write", "CHANGELOG.md"),
                               ("write", "CHANGELOG.provenance.json"), ("remove", "CHANGELOG.v0.1.0-v0.13.9.md")]
    assert tree(tmp_path) == {**AFTER, OLD_ARCHIVE: None}
    first = recorder.manifests()[0]
    assert [(item.path, item.action, item.copy) for item in first.files] == [
        (NEW_ARCHIVE, FileAction.CREATE, None), (ROOT_CHANGELOG, FileAction.REPLACE, "original.1"),
        (PROVENANCE, FileAction.REPLACE, "original.2"), (OLD_ARCHIVE, FileAction.DELETE, "original.3")]
    assert (first.owner, first.target, first.created) == (STANDALONE, "0.14.0", FIXED_NOW.isoformat())
    assert recorder.states() == [EvidenceState.WRITING, EvidenceState.COMPLETE]
    assert [path.name for path in project.home.iterdir()] == [".gitignore"]


RULES = ".changelog-fixes.toml"


@pytest.mark.parametrize(("other", "action"), [(RULES, FileAction.CREATE), (PROVENANCE, FileAction.REPLACE), (OLD_ARCHIVE, FileAction.DELETE)])
def test_another_writers_file_stops_the_run_and_keeps_its_content(tmp_path: Path, other: str, action: FileAction) -> None:
    """A path created, changed or rewritten since its capture is never touched; the earlier writes are restored."""
    project = managed_project(tmp_path, BEFORE)
    foreign = b"another writer\n"

    def other_writer(position: int) -> None:
        if position == 0:
            (tmp_path / other).write_bytes(foreign)

    root_write = PlannedWrite(tmp_path / ROOT_CHANGELOG, FileAction.REPLACE, BEFORE[ROOT_CHANGELOG], AFTER[ROOT_CHANGELOG])
    captured = None if action is FileAction.CREATE else BEFORE[other]
    new = None if action is FileAction.DELETE else b"planned\n"
    recorder = Recorder(project.home, after=other_writer)
    result = apply_writes(changelog_call(project, recorder), (root_write, PlannedWrite(tmp_path / other, action, captured, new)), verify=no_check)
    assert (result.outcome, result.status) == (TransitionOutcome.RESTORED, 1)
    assert recorder.events == [("write", "CHANGELOG.md"), ("write", "CHANGELOG.md")]
    assert ((tmp_path / other).read_bytes(), (tmp_path / ROOT_CHANGELOG).read_bytes()) == (foreign, ROOT_BEFORE)
    assert re.search(re.escape(str(tmp_path / other)) + " (appeared|changed) since it was captured", result.diagnostics[0])
    assert result.diagnostics[1] == RESTORED.format(count=1)


def test_a_file_appearing_at_publication_keeps_its_content(tmp_path: Path) -> None:
    """A file created after the absence check, just before the creation, is neither overwritten nor removed; earlier writes are undone."""
    project = managed_project(tmp_path, BEFORE)
    foreign = b"another writer\n"

    def other_writer(path: Path) -> None:
        path.write_bytes(foreign)

    recorder = Recorder(project.home, before_create=other_writer)
    writes = design_order(tmp_path)[1::-1]
    result = apply_writes(changelog_call(project, recorder), writes, verify=no_check)
    assert (result.outcome, result.status) == (TransitionOutcome.RESTORED, 1)
    assert recorder.events == [("write", "CHANGELOG.md"), ("write", "CHANGELOG.v0.1.0-v0.9.9.md"), ("write", "CHANGELOG.md")]
    assert result.diagnostics == (f"{tmp_path / NEW_ARCHIVE} appeared since it was captured as absent; it keeps the other writer's content",
                                  RESTORED.format(count=1))
    assert ((tmp_path / NEW_ARCHIVE).read_bytes(), (tmp_path / ROOT_CHANGELOG).read_bytes()) == (foreign, ROOT_BEFORE)
    assert sorted(path.name for path in (tmp_path / "docs").iterdir()) == [
        "CHANGELOG.provenance.json", "CHANGELOG.v0.1.0-v0.13.9.md", "CHANGELOG.v0.1.0-v0.9.9.md"]


def _planned(root: Path, name: str) -> PlannedWrite:
    """Return the design-order write of one path."""
    return next(write for write in design_order(root) if write.path == root / name)


@pytest.mark.parametrize(("writes", "captures", "problem"), [
    ((ROOT_CHANGELOG,), (("docs/kept.md", b"kept\n"),), "no capture holds"),
    ((ROOT_CHANGELOG,), ((ROOT_CHANGELOG, b"other\n"),), "no capture holds"),
    ((NEW_ARCHIVE,), ((NEW_ARCHIVE, b"present\n"),), "no capture holds"),
    ((ROOT_CHANGELOG,), ((ROOT_CHANGELOG, ROOT_BEFORE), (ROOT_CHANGELOG, ROOT_BEFORE)), "appears twice"),
    ((ROOT_CHANGELOG, ROOT_CHANGELOG), None, "appears twice"),
])
def test_each_write_needs_one_capture_of_its_original(tmp_path: Path, writes: tuple[str, ...], captures: tuple[tuple[str, bytes], ...] | None,
                                                     problem: str) -> None:
    """An omitted, conflicting or repeated capture is refused before any evidence or project write."""
    project = managed_project(tmp_path, BEFORE)
    recorder = Recorder(project.home)
    planned = tuple(_planned(tmp_path, name) for name in writes)
    given = None if captures is None else tuple(Capture(tmp_path / name, content) for name, content in captures)
    with pytest.raises(ValueError, match=problem):
        apply_writes(changelog_call(project, recorder), planned, verify=no_check, captures=given)
    assert (recorder.events, recorder.evidence) == ([], [])
    assert [path.name for path in project.home.iterdir()] == [".gitignore"]


@pytest.mark.parametrize(("name", "content", "expected"), [
    (NEW_ARCHIVE, b"tampered\n", "does not hold its planned bytes"), (OLD_ARCHIVE, b"back\n", "exists, expected absent"),
])
def test_read_back_requires_the_planned_bytes_or_absence(tmp_path: Path, name: str, content: bytes, expected: str) -> None:
    """A path rewritten after its write fails the read-back before `complete`; it keeps its new content and every other write is undone."""
    project = managed_project(tmp_path, BEFORE)

    def rewrite(position: int) -> None:
        if position == len(AFTER):
            (tmp_path / name).write_bytes(content)

    recorder = Recorder(project.home, after=rewrite)
    result = apply_writes(changelog_call(project, recorder), design_order(tmp_path), verify=no_check)
    assert (result.outcome, result.status) == (TransitionOutcome.RESTORATION_INCOMPLETE, 3)
    assert result.diagnostics[0] == f"verification failed: {tmp_path / name} {expected}"
    assert result.diagnostics[1].startswith(f"{tmp_path / name} was ")
    assert tree(tmp_path) == {**BEFORE, NEW_ARCHIVE: None, name: content}
    assert recorder.states() == [EvidenceState.WRITING, EvidenceState.RESTORATION_INCOMPLETE]


def test_verification_reads_the_read_back_view_before_completion(tmp_path: Path) -> None:
    """The domain check gets the read-back view, every path already loaded once, while the manifest says writing."""
    project = managed_project(tmp_path, BEFORE)
    recorder = Recorder(project.home)
    seen: list[tuple[int, ...]] = []

    def check(view: FileView) -> None:
        seen.append(tuple(view.loads(write.path) for write in design_order(tmp_path)))
        assert recorder.states() == [EvidenceState.WRITING]

    apply_writes(changelog_call(project, recorder), design_order(tmp_path), verify=check)
    assert seen == [(1, 1, 1, 1)]
    assert recorder.states() == [EvidenceState.WRITING, EvidenceState.COMPLETE]


def test_a_failed_verification_restores_with_its_message(tmp_path: Path) -> None:
    """A domain check failing as a `ValueError` is a failure before the boundary."""
    project = managed_project(tmp_path, BEFORE)

    def refuse(view: FileView) -> None:
        del view
        msg = "verification failed: the root lost a released section"
        raise ValueError(msg)

    result = apply_writes(changelog_call(project, Recorder(project.home)), design_order(tmp_path), verify=refuse)
    assert (result.outcome, result.diagnostics[0]) == (TransitionOutcome.RESTORED, "verification failed: the root lost a released section")
    assert tree(tmp_path) == {**BEFORE, NEW_ARCHIVE: None}


def test_lifecycle_evidence_is_kept_with_a_restore_handle(tmp_path: Path) -> None:
    """Owned evidence stays complete; the handle removes the created file and recreates the deleted one."""
    project = managed_project(tmp_path, BEFORE)
    result = apply_writes(changelog_call(project, Recorder(project.home), _TRANSACTION), design_order(tmp_path), verify=no_check)
    assert (result.outcome, result.status) == (TransitionOutcome.APPLIED, 0)
    evidence = project.home / CHANGELOG_EVIDENCE
    manifest = EvidenceManifest.decode((evidence / "manifest.json").read_bytes())
    assert (manifest.owner, manifest.state) == (_TRANSACTION, EvidenceState.COMPLETE)
    assert result.restore is not None
    restored = result.restore.restore()
    assert (restored.outcome, restored.status) == (TransitionOutcome.RESTORED, 1)
    assert tree(tmp_path) == {**BEFORE, NEW_ARCHIVE: None}
    assert evidence.is_dir()
    result.restore.discard()
    assert not evidence.exists()


@pytest.mark.parametrize(("action", "captured", "new"), [
    (FileAction.CREATE, b"x", b"y"), (FileAction.CREATE, None, None), (FileAction.REPLACE, None, b"y"), (FileAction.REPLACE, b"x", None),
    (FileAction.REPLACE, b"x", b"x"), (FileAction.DELETE, None, None), (FileAction.DELETE, b"x", b"y"),
])
def test_a_planned_write_refuses_bytes_that_contradict_its_action(tmp_path: Path, action: FileAction, captured: bytes | None,
                                                                  new: bytes | None) -> None:
    """A create needs only new bytes, a delete only captured ones, a replace two different ones."""
    with pytest.raises(ValueError, match=f"inconsistent {action}"):
        PlannedWrite(tmp_path / "x.md", action, captured, new)


def test_default_ports_are_the_production_boundaries() -> None:
    """Managed replacement, creation and removal, the operation lock, local time with offset, this process, a fresh view."""
    ports = TransitionPorts()
    assert (ports.replace, ports.create, ports.remove, ports.lock_factory, ports.probe, ports.view) == (
        replace_bytes, create_bytes, remove_managed, OperationLock, process_state, FileView)
    assert ports.clock().utcoffset() is not None
    assert ports.pid() == os.getpid()


def test_the_evidence_records_the_given_captures(tmp_path: Path) -> None:
    """A domain may record files it does not write, as the version domain does: copied, with no action."""
    project = managed_project(tmp_path, {**BEFORE, "docs/kept.md": b"kept\n"})
    recorder = Recorder(project.home)
    write = PlannedWrite(tmp_path / ROOT_CHANGELOG, FileAction.REPLACE, ROOT_BEFORE, AFTER[ROOT_CHANGELOG])
    captures = (Capture(tmp_path / "docs" / "kept.md", b"kept\n"), Capture(write.path, ROOT_BEFORE))
    result = apply_writes(changelog_call(project, recorder), (write,), verify=no_check, captures=captures)
    assert result.outcome is TransitionOutcome.APPLIED
    assert [(item.path, item.copy, item.action) for item in recorder.manifests()[0].files] == [
        ("docs/kept.md", "original.1", FileAction.REPLACE), (ROOT_CHANGELOG, "original.2", FileAction.REPLACE)]


def test_outcomes_keep_their_statuses_and_problems_keep_applied_writes_applied() -> None:
    """Statuses 0, 0, 1, 3, 1; a problem after an applied write states it with the domain's message."""
    assert [outcome.status for outcome in TransitionOutcome] == [0, 0, 1, 3, 1]
    applied = ManagedResult(TransitionOutcome.APPLIED).with_problem("cleanup failed: x", "the changelog is written")
    assert (applied.outcome, applied.diagnostics) == (TransitionOutcome.APPLIED_CLEANUP_FAILED, ("the changelog is written; cleanup failed: x",))
    restored = ManagedResult(TransitionOutcome.RESTORED, ("a",)).with_problem("b", "ignored")
    assert (restored.outcome, restored.diagnostics) == (TransitionOutcome.RESTORED, ("a", "b"))


def _complete(owner: str = STANDALONE) -> bytes:
    """Encode a complete manifest with no file."""
    return EvidenceManifest(owner, "0.14.0", EvidenceState.COMPLETE, FIXED_NOW.isoformat(), ()).encode()


def test_leftover_residue_of_both_domains_is_removed_with_a_notice(tmp_path: Path) -> None:
    """Completed standalone residue, an empty directory included, goes; this transaction's own evidence stays."""
    project = managed_project(tmp_path, {})
    version = declare_evidence(project.home, EVIDENCE_NAME, _complete())
    empty = declare_evidence(project.home, CHANGELOG_EVIDENCE + "-2", None)
    own = declare_evidence(project.home, CHANGELOG_EVIDENCE, changelog_manifest(_TRANSACTION))
    notices = check_leftover(project.declaration, _TRANSACTION, Recorder(project.home).ports())
    assert notices == (f"removed completed standalone residue {empty}", f"removed completed standalone residue {version}")
    assert (version.exists(), empty.exists(), own.is_dir()) == (False, False, True)


@pytest.mark.parametrize(("manifest", "described"), [
    (changelog_manifest(), "interrupted changelog-transition evidence (owner standalone, state writing)"),
    (changelog_manifest(_TRANSACTION, EvidenceState.COMPLETE), "lifecycle-owned changelog-transition evidence (owner release-0.14.0, state complete)"),
])
def test_unfinished_or_foreign_evidence_stops_naming_its_write_set(tmp_path: Path, manifest: bytes, described: str) -> None:
    """Status 2 names the directory, the kind, owner and state, and each path with its action."""
    project = managed_project(tmp_path, {})
    evidence = declare_evidence(project.home, CHANGELOG_EVIDENCE, manifest)
    with pytest.raises(TransitionError) as caught:
        check_leftover(project.declaration, STANDALONE, Recorder(project.home).ports())
    assert caught.value.exit_code == _PREFLIGHT
    assert str(caught.value) == (f"{evidence}: {described} stops this transition; write set: {NEW_ARCHIVE} (create), "
                                 f"{ROOT_CHANGELOG} (replace), {OLD_ARCHIVE} (delete); inspect it, restore what is needed and remove it")
    assert (evidence / "manifest.json").read_bytes() == manifest


def test_incomplete_restoration_names_each_path_still_unrestored(tmp_path: Path) -> None:
    """A path back to its original is not named; a created file still there, a deleted one still gone and an unreadable one are."""
    project = managed_project(tmp_path, {ROOT_CHANGELOG: ROOT_BEFORE, NEW_ARCHIVE: b"written\n"})
    (tmp_path / "docs" / "held").mkdir()
    files = (*EvidenceManifest.decode(changelog_manifest()).files, EvidenceFile("docs/held", None, exists=False, copy=None, action=FileAction.CREATE),
             EvidenceFile("../outside.md", None, exists=False, copy=None, action=FileAction.CREATE))
    manifest = EvidenceManifest(STANDALONE, "0.14.0", EvidenceState.RESTORATION_INCOMPLETE, FIXED_NOW.isoformat(), files).encode()
    evidence = declare_evidence(project.home, CHANGELOG_EVIDENCE, manifest)
    with pytest.raises(TransitionError) as caught:
        check_leftover(project.declaration, STANDALONE, Recorder(project.home).ports())
    assert str(caught.value).endswith(
        f"; still unrestored: {NEW_ARCHIVE} (absent before the transition), {OLD_ARCHIVE} (original retained at {evidence / 'original.2'}), "
        "docs/held (absent before the transition), ../outside.md (absent before the transition); "
        "inspect it, restore what is needed and remove it")
    assert f"{ROOT_CHANGELOG} (original" not in str(caught.value)


def held_names(message: str) -> list[str]:
    """Return the names after `the directory holds`, sorted: the listing order is the filesystem's."""
    found = re.search(r"; the directory holds (.+?); inspect it", message)
    assert found is not None
    return sorted(found.group(1).split(", "))


@pytest.mark.parametrize(("copies", "held"), [({"original.1": b"x"}, ["manifest.json", "original.1"]), ({}, ["manifest.json"])])
def test_unreadable_evidence_names_the_files_its_directory_holds(tmp_path: Path, copies: dict[str, bytes], held: list[str]) -> None:
    """The write set cannot be listed; the names the directory holds are given instead, in its listing order."""
    project = managed_project(tmp_path, {})
    evidence = declare_evidence(project.home, CHANGELOG_EVIDENCE, b"{not json", copies)
    with pytest.raises(TransitionError) as caught:
        check_leftover(project.declaration, STANDALONE, Recorder(project.home).ports())
    message = str(caught.value)
    assert message.startswith(f"{evidence}: unreadable changelog-transition evidence stops this transition; its write set cannot be listed; "
                              "the directory holds ")
    assert message.endswith("; inspect it, restore what is needed and remove it")
    assert held_names(message) == held


def test_unlistable_evidence_says_so(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A directory that can be neither read nor listed is reported as such."""
    project = managed_project(tmp_path, {})
    evidence = declare_evidence(project.home, CHANGELOG_EVIDENCE, b"{not json")
    iterdir = Path.iterdir

    def denied(path: Path) -> Iterator[Path]:
        if path == evidence:
            msg = f"{path} is denied"
            raise PermissionError(msg)
        return iterdir(path)

    monkeypatch.setattr(Path, "iterdir", denied)
    with pytest.raises(TransitionError, match="its write set cannot be listed; the directory cannot be listed;"):
        check_leftover(project.declaration, STANDALONE, Recorder(project.home).ports())


def test_an_empty_write_set_is_named_as_such(tmp_path: Path) -> None:
    """Evidence stopped before recording any file still names its write set."""
    project = managed_project(tmp_path, {})
    declare_evidence(project.home, EVIDENCE_NAME, EvidenceManifest(STANDALONE, "0.14.0", EvidenceState.WRITING, FIXED_NOW.isoformat(), ()).encode())
    with pytest.raises(TransitionError, match=r"interrupted version-transition evidence \(owner standalone, state writing\) stops this transition; "
                                              "write set: none;"):
        check_leftover(project.declaration, STANDALONE, Recorder(project.home).ports())


# eof
