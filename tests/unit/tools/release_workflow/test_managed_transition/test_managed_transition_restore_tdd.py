"""Restoration before the completion boundary, and cleanup faults after it, for every action.

Step 2 of v0.14.0 changelog-management (design decision Q28). A failure at
any write restores the written paths in reverse order: a replaced or deleted
file gets its original back, a created file is removed, and the run returns
status 1 with the domain's restored message, its evidence deleted. A path
that cannot be put back returns status 3 naming it, with its retained copy or
as a file this transition created, and the manifest says
`restoration-incomplete`, unless that marker itself fails, also when a
Windows capture and its write spell the path with other capitals. After the
`complete` marker, a cleanup failure keeps the written files and returns
status 1 with the domain's applied message. Evidence that cannot be written
fails before any project write.

Step 2 of v0.14.0 build-release-lifecycle: the rollback compares each file just
before putting it back. A file someone changed since the transition wrote it
keeps its content and is reported unrestored, status 3, while the others return.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.managed_transition_support import (
    AFTER,
    BEFORE,
    CHANGELOG_EVIDENCE,
    DOMAIN,
    NEW_ARCHIVE,
    OLD_ARCHIVE,
    OLD_BEFORE,
    PROVENANCE,
    RESTORED,
    ROOT_CHANGELOG,
    Recorder,
    changelog_call,
    design_order,
    managed_project,
    no_check,
    tree,
)
from tools.release_workflow.managed_evidence import (
    STANDALONE,
    Capture,
    EvidenceError,
    EvidenceManifest,
    EvidenceState,
    FileAction,
)
from tools.release_workflow.managed_transition import (
    PlannedWrite,
    TransitionCall,
    TransitionOutcome,
    apply_writes,
)
from tools.release_workflow.sources.model import FileView

if TYPE_CHECKING:
    from pathlib import Path

_UNDO = {"write": "write", "remove": "write"}
_VERBS = {FileAction.CREATE: "writing", FileAction.REPLACE: "writing", FileAction.DELETE: "deleting"}


def _undo(events: list[tuple[str, str]], writes: tuple[PlannedWrite, ...]) -> list[tuple[str, str]]:
    """Return the calls that put back the given successful calls, in reverse order."""
    created = {write.path.name for write in writes if write.action is FileAction.CREATE}
    return [("remove" if name in created else _UNDO[kind], name) for kind, name in reversed(events)]


@pytest.mark.parametrize("position", range(4))
def test_failure_at_each_write_restores_in_reverse(tmp_path: Path, position: int) -> None:
    """Every earlier write is undone in reverse order; status 1; the evidence is deleted."""
    project = managed_project(tmp_path, BEFORE)
    recorder = Recorder(project.home, fail_at=position)
    writes = design_order(tmp_path)
    result = apply_writes(changelog_call(project, recorder), writes, verify=no_check)
    assert (result.outcome, result.status) == (TransitionOutcome.RESTORED, 1)
    assert recorder.events[position + 1:] == _undo(recorder.events[:position], writes)
    assert tree(tmp_path) == {**BEFORE, NEW_ARCHIVE: None}
    failed = writes[position]
    kind, name = recorder.events[position]
    assert result.diagnostics == (f"{_VERBS[failed.action]} {failed.path} failed: injected failure at {kind} {name}",
                                  RESTORED.format(count=position))
    assert [path.name for path in project.home.iterdir()] == [".gitignore"]


def _create_delete_replace(root: Path) -> tuple[PlannedWrite, ...]:
    """Create the new archive, delete the old one, then replace the root and the provenance record."""
    create, root_write, provenance, delete = design_order(root)
    return create, delete, root_write, provenance


def test_failure_on_the_third_of_four_writes_removes_the_created_file_and_recreates_the_deleted_one(tmp_path: Path) -> None:
    """The deleted archive comes back from its captured bytes before the created one is removed."""
    project = managed_project(tmp_path, BEFORE)
    recorder = Recorder(project.home, fail_at=2)
    result = apply_writes(changelog_call(project, recorder), _create_delete_replace(tmp_path), verify=no_check)
    assert (result.outcome, result.status) == (TransitionOutcome.RESTORED, 1)
    assert recorder.events == [("write", "CHANGELOG.v0.1.0-v0.9.9.md"), ("remove", "CHANGELOG.v0.1.0-v0.13.9.md"), ("write", "CHANGELOG.md"),
                               ("write", "CHANGELOG.v0.1.0-v0.13.9.md"), ("remove", "CHANGELOG.v0.1.0-v0.9.9.md")]
    assert tree(tmp_path) == {**BEFORE, NEW_ARCHIVE: None}


@pytest.mark.parametrize("mark", [False, True])
def test_a_path_that_cannot_be_put_back_returns_status_3(tmp_path: Path, *, mark: bool) -> None:
    """Each unrestored path is named with its retained copy or as created here; the manifest says so."""
    project = managed_project(tmp_path, BEFORE)
    restoring = {("write", "CHANGELOG.v0.1.0-v0.13.9.md"), ("remove", "CHANGELOG.v0.1.0-v0.9.9.md")}

    def incomplete(name: str, content: bytes | None) -> bool:
        return mark and name == "manifest.json" and content is not None and b"restoration-incomplete" in content

    recorder = Recorder(project.home, fail_at=2, fail_when=lambda kind, name: (kind, name) in restoring, fail_evidence=incomplete)
    result = apply_writes(changelog_call(project, recorder), _create_delete_replace(tmp_path), verify=no_check)
    assert (result.outcome, result.status) == (TransitionOutcome.RESTORATION_INCOMPLETE, 3)
    copy = project.home / CHANGELOG_EVIDENCE / "original.1"
    assert result.diagnostics[1:3] == (f"{tmp_path / NEW_ARCHIVE} was created by this transition and could not be removed",
                                       f"{tmp_path / OLD_ARCHIVE} was not restored; its original is retained at {copy}")
    assert copy.read_bytes() == OLD_BEFORE
    assert recorder.states() == [EvidenceState.WRITING, *([] if mark else [EvidenceState.RESTORATION_INCOMPLETE])]
    assert mark == any("the evidence manifest still says writing" in diagnostic for diagnostic in result.diagnostics)


_THEIRS = b"# someone else's text\n"
_CHANGED = "it changed since this transition wrote it and keeps that content"


@pytest.mark.parametrize(("name", "content", "reported"), [
    (ROOT_CHANGELOG, _THEIRS, "was not restored; its original is retained at {copies}original.1; "),
    (ROOT_CHANGELOG, None, "was not restored; its original is retained at {copies}original.1; "),
    (OLD_ARCHIVE, _THEIRS, "was not restored; its original is retained at {copies}original.3; "),
    (NEW_ARCHIVE, _THEIRS, "was created by this transition and was not removed; "),
], ids=["replaced-edited", "replaced-removed", "deleted-written-again", "created-edited"])
def test_a_file_changed_since_it_was_written_keeps_its_content(tmp_path: Path, name: str, content: bytes | None, reported: str) -> None:
    """The rollback of a failed run puts back the three others only."""
    project = managed_project(tmp_path, BEFORE)
    recorder = Recorder(project.home)

    def interfere(view: FileView) -> None:
        if content is None:
            (tmp_path / name).unlink()
        else:
            (tmp_path / name).write_bytes(content)
        _refuse(view)

    result = apply_writes(changelog_call(project, recorder), design_order(tmp_path), verify=interfere)
    assert (result.outcome, result.status) == (TransitionOutcome.RESTORATION_INCOMPLETE, 3)
    assert tree(tmp_path) == {**BEFORE, NEW_ARCHIVE: None, name: content}
    copies = f"{project.home / CHANGELOG_EVIDENCE}\\"
    assert result.diagnostics[-1] == f"{tmp_path / name} {reported.format(copies=copies)}{_CHANGED}"
    assert recorder.states()[-1] is EvidenceState.RESTORATION_INCOMPLETE


@pytest.mark.parametrize("twin", [True, False])
def test_a_folder_redirected_after_the_writes_is_left_alone(tmp_path: Path, *, twin: bool) -> None:
    """Files of another folder survive, identical ones included, and an absence seen through the link proves nothing: status 3."""
    project = managed_project(tmp_path, BEFORE)
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    written = {NEW_ARCHIVE: AFTER[NEW_ARCHIVE], PROVENANCE: AFTER[PROVENANCE]} if twin else {OLD_ARCHIVE: BEFORE[OLD_ARCHIVE], PROVENANCE: BEFORE[PROVENANCE]}
    theirs = {elsewhere / (tmp_path / name).name: content for name, content in written.items()}

    def redirect(view: FileView) -> None:
        for path, content in theirs.items():
            path.write_bytes(content)
        (tmp_path / "docs").rename(tmp_path / "moved")
        (tmp_path / "docs").symlink_to(elsewhere, target_is_directory=True)
        _refuse(view)

    recorder = Recorder(project.home)
    result = apply_writes(changelog_call(project, recorder), design_order(tmp_path), verify=redirect)
    assert (result.outcome, result.status) == (TransitionOutcome.RESTORATION_INCOMPLETE, 3)
    assert {path: path.read_bytes() for path in elsewhere.iterdir()} == theirs
    assert (tmp_path / ROOT_CHANGELOG).read_bytes() == BEFORE[ROOT_CHANGELOG]
    assert (tmp_path / "moved" / (tmp_path / NEW_ARCHIVE).name).read_bytes() == AFTER[NEW_ARCHIVE]
    reported = [diagnostic for diagnostic in result.diagnostics if diagnostic.endswith("its path no longer leads where this transition wrote it")]
    assert [diagnostic.split(" was ")[0] for diagnostic in reported] == [str(tmp_path / name) for name in (NEW_ARCHIVE, PROVENANCE, OLD_ARCHIVE)]


def test_a_failed_verification_restores_files_nobody_else_touched(tmp_path: Path) -> None:
    """Every file still holds the planned bytes, so all four go back: status 1."""
    project = managed_project(tmp_path, BEFORE)
    result = apply_writes(changelog_call(project, Recorder(project.home)), design_order(tmp_path), verify=_refuse)
    assert (result.outcome, result.status) == (TransitionOutcome.RESTORED, 1)
    assert tree(tmp_path) == {**BEFORE, NEW_ARCHIVE: None}


def test_the_later_handle_still_restores_over_a_newer_content(tmp_path: Path) -> None:
    """The in-process handle of a completed transition keeps its behavior: its caller owns what came after."""
    project = managed_project(tmp_path, BEFORE)
    result = apply_writes(changelog_call(project, Recorder(project.home), "release-0.14.0"), design_order(tmp_path), verify=no_check)
    (tmp_path / ROOT_CHANGELOG).write_bytes(_THEIRS)
    assert result.restore is not None
    assert result.restore.restore().outcome is TransitionOutcome.RESTORED
    assert tree(tmp_path) == {**BEFORE, NEW_ARCHIVE: None}


def test_a_file_appearing_just_before_a_deleted_one_returns_keeps_its_content(tmp_path: Path) -> None:
    """The deleted file comes back only while its path is still absent."""
    project = managed_project(tmp_path, BEFORE)
    recorder = Recorder(project.home)

    def appear(path: Path) -> None:
        if path.name == (tmp_path / OLD_ARCHIVE).name:
            path.write_bytes(_THEIRS)

    recorder.before_create = appear
    result = apply_writes(changelog_call(project, recorder), design_order(tmp_path), verify=_refuse)
    assert result.status == TransitionOutcome.RESTORATION_INCOMPLETE.status
    assert tree(tmp_path) == {**BEFORE, NEW_ARCHIVE: None, OLD_ARCHIVE: _THEIRS}
    assert result.diagnostics[-1].endswith(_CHANGED)


def test_a_file_someone_already_put_back_counts_as_restored(tmp_path: Path) -> None:
    """Status 1, without writing the same bytes again."""
    project = managed_project(tmp_path, BEFORE)
    writes = design_order(tmp_path)
    last = len(writes) - 1

    def put_back_by_hand(position: int) -> None:
        if position == last - 1:
            (tmp_path / ROOT_CHANGELOG).write_bytes(BEFORE[ROOT_CHANGELOG])

    recorder = Recorder(project.home, fail_at=last, after=put_back_by_hand)
    result = apply_writes(changelog_call(project, recorder), writes, verify=no_check)
    assert (result.outcome, tree(tmp_path)) == (TransitionOutcome.RESTORED, {**BEFORE, NEW_ARCHIVE: None})
    assert recorder.events.count(("write", "CHANGELOG.md")) == 1


def _refuse(view: FileView) -> None:
    """Fail the domain check, so the run restores."""
    del view
    msg = "verification failed: forced"
    raise ValueError(msg)


@pytest.mark.parametrize("lifecycle", [False, True])
def test_a_capture_spelled_with_other_capitals_still_names_its_retained_copy(tmp_path: Path, *, lifecycle: bool) -> None:
    """A Windows capture `CHANGELOG.md` covers the write `changelog.md`: an unrestorable file still gives status 3, its copy and the marker."""
    project = managed_project(tmp_path, BEFORE)
    write = PlannedWrite(tmp_path / "changelog.md", FileAction.REPLACE, BEFORE[ROOT_CHANGELOG], AFTER[ROOT_CHANGELOG])
    captures = (Capture(tmp_path / ROOT_CHANGELOG, BEFORE[ROOT_CHANGELOG]),)
    recorder = Recorder(project.home, fail_at=None if lifecycle else 1)
    call = changelog_call(project, recorder, "release-0.14.0" if lifecycle else STANDALONE)
    result = apply_writes(call, (write,), verify=no_check if lifecycle else _refuse, captures=captures)
    if result.restore is not None:
        recorder.fail_at = 1
        result = result.restore.restore()
    assert (result.outcome, result.status) == (TransitionOutcome.RESTORATION_INCOMPLETE, 3)
    copy = project.home / CHANGELOG_EVIDENCE / "original.1"
    assert result.diagnostics[-1] == f"{write.path} was not restored; its original is retained at {copy}"
    assert copy.read_bytes() == BEFORE[ROOT_CHANGELOG]
    manifest = EvidenceManifest.decode((project.home / CHANGELOG_EVIDENCE / "manifest.json").read_bytes())
    assert (manifest.state, [item.path for item in manifest.files]) == (EvidenceState.RESTORATION_INCOMPLETE, [ROOT_CHANGELOG])


class _UnreadableView(FileView):
    """A view that cannot read one path, as a file an editor holds open."""

    def __init__(self, unreadable: Path) -> None:
        """Remember the path that fails."""
        super().__init__()
        self._unreadable = unreadable

    def read(self, path: Path) -> bytes | None:
        """Fail for the chosen path, read any other."""
        if path == self._unreadable:
            msg = f"{path} is locked"
            raise PermissionError(msg)
        return super().read(path)


def test_a_path_the_restoration_cannot_read_back_counts_as_unrestored(tmp_path: Path) -> None:
    """Put back but unreadable in the verifying view: status 3, never reported as restored."""
    project = managed_project(tmp_path, BEFORE)
    views = iter((FileView(), _UnreadableView(tmp_path / ROOT_CHANGELOG)))
    ports = replace(Recorder(project.home, fail_at=2).ports(), view=lambda: next(views))
    call = TransitionCall(project.prepared, DOMAIN, STANDALONE, "0.14.0", ports)
    result = apply_writes(call, design_order(tmp_path), verify=no_check)
    assert (result.outcome, result.status) == (TransitionOutcome.RESTORATION_INCOMPLETE, 3)
    assert (tmp_path / ROOT_CHANGELOG).read_bytes() == BEFORE[ROOT_CHANGELOG]
    assert result.diagnostics[1].startswith(f"{tmp_path / ROOT_CHANGELOG} was not restored; its original is retained at ")


def test_cleanup_failure_after_completion_keeps_the_written_files(tmp_path: Path) -> None:
    """No restoration after the marker: status 1 with the domain's applied message and the residue."""
    project = managed_project(tmp_path, BEFORE)
    recorder = Recorder(project.home, fail_evidence=lambda name, content: name == "manifest.json" and content is None)
    result = apply_writes(changelog_call(project, recorder), design_order(tmp_path), verify=no_check)
    assert (result.outcome, result.status) == (TransitionOutcome.APPLIED_CLEANUP_FAILED, 1)
    assert tree(tmp_path) == {**AFTER, OLD_ARCHIVE: None}
    assert result.diagnostics[0].startswith("the changelog is written; cleanup failed: evidence manifest")
    assert recorder.states() == [EvidenceState.WRITING, EvidenceState.COMPLETE]


def test_restored_files_with_undeletable_evidence_name_it(tmp_path: Path) -> None:
    """Status 1 after a full restoration, naming the evidence a person removes."""
    project = managed_project(tmp_path, BEFORE)
    recorder = Recorder(project.home, fail_at=1, fail_evidence=lambda name, content: name == "manifest.json" and content is None)
    result = apply_writes(changelog_call(project, recorder), design_order(tmp_path), verify=no_check)
    assert (result.outcome, result.status) == (TransitionOutcome.RESTORED, 1)
    assert tree(tmp_path) == {**BEFORE, NEW_ARCHIVE: None}
    assert result.diagnostics[-1].startswith(f"the restored evidence {project.home / CHANGELOG_EVIDENCE} could not be deleted")
    assert result.diagnostics[-1].endswith("inspect it and remove it")


def test_a_failed_completion_marker_restores(tmp_path: Path) -> None:
    """Until `complete` is durable, a failure restores every path."""
    project = managed_project(tmp_path, BEFORE)
    recorder = Recorder(project.home, fail_evidence=lambda name, content: name == "manifest.json" and content is not None and b'"complete"' in content)
    result = apply_writes(changelog_call(project, recorder), design_order(tmp_path), verify=no_check)
    assert (result.outcome, result.status) == (TransitionOutcome.RESTORED, 1)
    assert tree(tmp_path) == {**BEFORE, NEW_ARCHIVE: None}


def test_evidence_that_cannot_be_written_fails_before_any_project_write(tmp_path: Path) -> None:
    """Status 1, no project call, no evidence left."""
    project = managed_project(tmp_path, BEFORE)
    recorder = Recorder(project.home, fail_evidence=lambda name, _content: name == "original.2")
    with pytest.raises(EvidenceError, match=r"original\.2") as caught:
        apply_writes(changelog_call(project, recorder), design_order(tmp_path), verify=no_check)
    assert caught.value.exit_code == 1
    assert recorder.events == []
    assert tree(tmp_path) == {**BEFORE, NEW_ARCHIVE: None}
    assert [path.name for path in project.home.iterdir()] == [".gitignore"]


def test_a_lifecycle_restoration_that_cannot_finish_keeps_its_evidence(tmp_path: Path) -> None:
    """The restore handle reports status 3 the same way and marks the kept evidence."""
    project = managed_project(tmp_path, BEFORE)
    recorder = Recorder(project.home)
    result = apply_writes(changelog_call(project, recorder, "release-0.14.0"), design_order(tmp_path), verify=no_check)
    assert result.restore is not None
    recorder.fail_when = lambda kind, name: (kind, name) == ("write", "CHANGELOG.md")
    restored = result.restore.restore()
    assert (restored.outcome, restored.status) == (TransitionOutcome.RESTORATION_INCOMPLETE, 3)
    assert recorder.states() == [EvidenceState.WRITING, EvidenceState.COMPLETE, EvidenceState.RESTORATION_INCOMPLETE]
    assert (tmp_path / ROOT_CHANGELOG).read_bytes() == AFTER[ROOT_CHANGELOG]
    assert (tmp_path / PROVENANCE).read_bytes() == BEFORE[PROVENANCE]


# eof
