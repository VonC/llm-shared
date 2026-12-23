"""Prove the restoration rebuilt from persisted evidence, without the handle of the run that wrote the files.

Step 2 of v0.14.0 build-release-lifecycle (design section "Restoration rebuilt
from persisted evidence"). A lifecycle transition replaces, creates and deletes
files, then its handle is dropped: each case restores from the evidence found
in the artifact home and from the digests a record would hold. An early
conflict changes nothing, a late one stops the later writes, and running the
restoration again does nothing. A folder replaced by a link is never followed,
and evidence that contradicts itself on a file proves nothing about it.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.managed_transition_support import (
    AFTER,
    BEFORE,
    CHANGELOG_EVIDENCE,
    NEW_ARCHIVE,
    OLD_ARCHIVE,
    PROVENANCE,
    ROOT_CHANGELOG,
    ManagedProject,
    Recorder,
    changelog_call,
    design_order,
    digest,
    managed_project,
    no_check,
    tree,
)
from tools.release_workflow.managed_evidence import (
    CHANGELOG_DOMAIN,
    VERSION_DOMAIN,
    EvidenceEntry,
    EvidenceManifest,
    FileAction,
    find_all_evidence,
)
from tools.release_workflow.managed_files import (
    DestinationExistsError,
    ManagedWriteError,
)
from tools.release_workflow.managed_restoration import (
    ExpectedFile,
    FileState,
    RestorationConflictError,
    RestorationPlan,
    plan_restoration,
    restore_file,
)
from tools.release_workflow.managed_transition import apply_writes

if TYPE_CHECKING:
    from pathlib import Path

_TRANSACTION = "20261216T101502-8f3c2a91d04e7b65"
_ORIGINAL = {**BEFORE, NEW_ARCHIVE: None}
_WRITTEN = {**AFTER, OLD_ARCHIVE: None}
_ORDER = (NEW_ARCHIVE, ROOT_CHANGELOG, PROVENANCE, OLD_ARCHIVE)
_OTHER = b"# someone else's text\n"


def _digest(content: bytes | None) -> str | None:
    """Return a digest as a record holds it, `None` for an absence."""
    return None if content is None else digest(content)


def _expected() -> tuple[ExpectedFile, ...]:
    """Return what the transaction's record says of the write set, in its write order."""
    return tuple(ExpectedFile(name, name, CHANGELOG_DOMAIN, _digest(_ORIGINAL[name]), _digest(_WRITTEN[name])) for name in _ORDER)


@dataclass
class _Released:
    """A project after the engine wrote its files and the writing process ended."""

    project: ManagedProject
    recorder: Recorder

    @property
    def evidence(self) -> Path:
        """Return the transaction's evidence directory."""
        return self.project.home / CHANGELOG_EVIDENCE

    def entries(self) -> tuple[EvidenceEntry, ...]:
        """Find the evidence again, as another process does."""
        return tuple(entry for entry in find_all_evidence(self.project.declaration) if entry.owner == _TRANSACTION)

    def plan(self) -> RestorationPlan:
        """Run the first pass."""
        return plan_restoration(self.project.prepared.project, self.entries(), _expected())

    def restore(self) -> list[FileState]:
        """Plan and run every step."""
        ports = self.recorder.ports()
        return [restore_file(step, ports=ports) for step in self.plan().steps]

    def tree(self) -> dict[str, bytes | None]:
        """Read the write set."""
        return tree(self.project.root)

    def write(self, name: str, content: bytes | None) -> None:
        """Edit or remove one file as someone else."""
        path = self.project.root / name
        if content is None:
            path.unlink()
        else:
            path.write_bytes(content)

    def rewrite_manifest(self, name: str, **changes: object) -> None:
        """Change what the manifest records of one file."""
        path = self.evidence / "manifest.json"
        manifest = EvidenceManifest.decode(path.read_bytes())
        files = tuple(replace(item, **changes) if item.path == name else item for item in manifest.files)
        path.write_bytes(replace(manifest, files=files).encode())


@pytest.fixture
def released(tmp_path: Path) -> _Released:
    """Write the four files as a lifecycle transaction and forget its handle and its calls."""
    project = managed_project(tmp_path, BEFORE)
    apply_writes(changelog_call(project, Recorder(project.home), _TRANSACTION), design_order(tmp_path), verify=no_check)
    return _Released(project, Recorder(project.home))


def test_every_kind_of_write_is_undone_in_reverse_order(released: _Released) -> None:
    """The deleted file comes back, the replaced ones get their originals and the created one goes; the evidence stays."""
    assert released.tree() == _WRITTEN
    plan = released.plan()
    assert [step.expected.path for step in plan.steps] == list(reversed(_ORDER))
    assert (plan.at_baseline, plan.conflicts) == ((), ())
    assert [step.retained for step in plan.steps] == [released.evidence / "original.3", released.evidence / "original.2", released.evidence / "original.1", None]
    assert released.restore() == [FileState.WRITTEN] * 4
    assert released.tree() == _ORIGINAL
    assert [kind for kind, _name in released.recorder.events] == ["write", "write", "write", "remove"]
    assert released.evidence.is_dir()


def test_a_second_restoration_does_nothing(released: _Released) -> None:
    """Everything is at its baseline: no step, no conflict, no write."""
    released.restore()
    calls = len(released.recorder.events)
    plan = released.plan()
    assert (plan.steps, len(plan.at_baseline), plan.conflicts) == ((), len(_ORDER), ())
    assert (released.restore(), len(released.recorder.events)) == ([], calls)


def test_a_file_someone_already_put_back_is_left_alone(released: _Released) -> None:
    """Only the three others are restored."""
    released.write(ROOT_CHANGELOG, BEFORE[ROOT_CHANGELOG])
    assert released.plan().at_baseline == (released.project.root / ROOT_CHANGELOG,)
    released.restore()
    assert released.tree() == _ORIGINAL
    assert ("write", "CHANGELOG.md") not in released.recorder.events


@pytest.mark.parametrize(("name", "content"), [
    (ROOT_CHANGELOG, _OTHER), (ROOT_CHANGELOG, None), (NEW_ARCHIVE, _OTHER), (OLD_ARCHIVE, _OTHER),
], ids=["replaced-edited", "replaced-removed", "created-edited", "deleted-written-again"])
def test_an_early_conflict_leaves_no_step_for_any_file(released: _Released, name: str, content: bytes | None) -> None:
    """The conflict gives the value expected, the one found and the retained original."""
    released.write(name, content)
    before = released.tree()
    plan = released.plan()
    assert plan.steps == ()
    [conflict] = plan.conflicts
    assert conflict.path == released.project.root / name
    shown = [("absent" if value is None else f"SHA-256 {digest(value)}") for value in (_WRITTEN[name], content)]
    assert [conflict.expected, conflict.found] == shown
    kept = "no verified original is retained" if _ORIGINAL[name] is None else f"its original is retained at {conflict.retained}"
    assert str(conflict) == (f"{conflict.path}: it holds neither its original content nor what the engine wrote "
                             f"(expected {shown[0]}, found {shown[1]}); {kept}")
    assert (released.restore(), released.tree(), released.recorder.events) == ([], before, [])


def test_a_late_conflict_stops_the_later_writes(released: _Released) -> None:
    """A file edited after the plan keeps its content; the files after it stay as the engine wrote them."""
    ports = released.recorder.ports()
    first, second, third, last = released.plan().steps
    assert restore_file(first, ports=ports) is FileState.WRITTEN
    released.write(PROVENANCE, _OTHER)
    with pytest.raises(RestorationConflictError, match="it changed since the restoration was planned") as caught:
        restore_file(second, ports=ports)
    assert caught.value.conflict.retained == released.evidence / "original.2"
    assert released.tree() == {**_WRITTEN, OLD_ARCHIVE: BEFORE[OLD_ARCHIVE], PROVENANCE: _OTHER}
    assert [step.expected.path for step in (third, last)] == [ROOT_CHANGELOG, NEW_ARCHIVE]


def test_a_step_run_again_reports_the_file_as_already_back(released: _Released) -> None:
    """The same step twice writes once."""
    step = released.plan().steps[0]
    ports = released.recorder.ports()
    assert [restore_file(step, ports=ports), restore_file(step, ports=ports)] == [FileState.WRITTEN, FileState.BASELINE]
    assert len(released.recorder.events) == 1


def test_a_file_appearing_just_before_a_deleted_one_returns_keeps_its_content(released: _Released) -> None:
    """The deleted file is published only while its path is still absent."""

    def appear(path: Path) -> None:
        path.write_bytes(_OTHER)

    released.recorder.before_create = appear
    with pytest.raises(DestinationExistsError):
        restore_file(released.plan().steps[0], ports=released.recorder.ports())
    assert released.tree()[OLD_ARCHIVE] == _OTHER


def test_a_copy_changed_after_the_plan_is_never_written(released: _Released) -> None:
    """The bytes put back are always the recorded original."""
    step = released.plan().steps[1]
    (released.evidence / "original.2").write_bytes(_OTHER)
    with pytest.raises(RestorationConflictError, match="its retained copy changed since the restoration was planned"):
        restore_file(step, ports=released.recorder.ports())
    assert (released.tree(), released.recorder.events) == (_WRITTEN, [])


def test_a_failed_write_is_raised(released: _Released) -> None:
    """The caller learns that the file is not back."""
    released.recorder.fail_at = 0
    with pytest.raises(ManagedWriteError, match="injected failure"):
        restore_file(released.plan().steps[0], ports=released.recorder.ports())
    assert released.tree() == _WRITTEN


_DEFECTS = {
    "unrecorded": "its evidence does not record it",
    "digest": "its evidence and the transaction's record disagree on its original",
    "existence": "its evidence and the transaction's record disagree on its original",
    "no-copy": "its evidence holds no copy of its original",
    "copy-gone": "its retained copy cannot be read: ",
    "copy-changed": "its retained copy does not hold its original",
}


@pytest.mark.parametrize("defect", list(_DEFECTS))
def test_evidence_that_fails_the_cross_check_is_a_conflict(released: _Released, defect: str) -> None:
    """A file without a proved original stops the restoration before any change."""
    if defect == "unrecorded":
        released.rewrite_manifest(ROOT_CHANGELOG, path="docs/another.md")
    elif defect == "digest":
        released.rewrite_manifest(ROOT_CHANGELOG, sha256=digest(_OTHER))
    elif defect == "existence":
        released.rewrite_manifest(ROOT_CHANGELOG, exists=False, sha256=None, copy=None, action=FileAction.CREATE)
    elif defect == "no-copy":
        released.rewrite_manifest(ROOT_CHANGELOG, copy=None)
    elif defect == "copy-gone":
        (released.evidence / "original.1").unlink()
    else:
        (released.evidence / "original.1").write_bytes(_OTHER)
    plan = released.plan()
    assert plan.steps == ()
    assert [conflict.path.name for conflict in plan.conflicts] == ["CHANGELOG.md"]
    assert plan.conflicts[0].reason.startswith(_DEFECTS[defect])
    assert plan.conflicts[0].retained is None


def _twin(released: _Released) -> dict[Path, bytes]:
    """Replace the archive folder by a link to another folder that holds the same bytes."""
    root = released.project.root
    elsewhere = root / "elsewhere"
    elsewhere.mkdir()
    twins = {elsewhere / path.name: path.read_bytes() for path in (root / "docs").iterdir()}
    for path, content in twins.items():
        path.write_bytes(content)
    (root / "docs").rename(root / "moved")
    (root / "docs").symlink_to(elsewhere, target_is_directory=True)
    return twins


def test_a_folder_redirected_before_the_plan_is_a_conflict(released: _Released) -> None:
    """Identical bytes in another folder are not the engine's files: no step for any file."""
    twins = _twin(released)
    plan = released.plan()
    assert plan.steps == ()
    assert [conflict.path.name for conflict in plan.conflicts] == [(released.project.root / name).name for name in (NEW_ARCHIVE, PROVENANCE, OLD_ARCHIVE)]
    assert all("its path now leads to " in conflict.found for conflict in plan.conflicts)
    assert {path: path.read_bytes() for path in twins} == twins


def test_a_folder_redirected_after_the_plan_stops_each_of_its_steps(released: _Released) -> None:
    """The files of the other folder are neither replaced, removed nor added to."""
    plan = released.plan()
    twins = _twin(released)
    ports = released.recorder.ports()
    for step in plan.steps:
        if step.expected.path != ROOT_CHANGELOG:
            with pytest.raises(ManagedWriteError, match="its path now leads to "):
                restore_file(step, ports=ports)
    assert {path: path.read_bytes() for path in (released.project.root / "elsewhere").iterdir()} == twins
    assert released.recorder.events == []


def test_a_folder_that_was_a_link_all_along_is_restored_through_it(released: _Released) -> None:
    """The recorded place is the physical one, so a project that links its folder loses nothing."""
    _twin(released)
    expected = tuple(replace(file, physical=file.path.replace("docs/", "elsewhere/")) for file in _expected())
    plan = plan_restoration(released.project.prepared.project, released.entries(), expected)
    assert [restore_file(step, ports=released.recorder.ports()) for step in plan.steps] == [FileState.WRITTEN] * len(_ORDER)
    assert released.tree() == _ORIGINAL


@pytest.mark.parametrize(("changes", "reason"), [
    ({"exists": True, "action": FileAction.REPLACE}, _DEFECTS["existence"]),
    ({"sha256": digest(_OTHER)}, _DEFECTS["digest"]),
    ({"copy": "original.1", "action": FileAction.REPLACE}, "its evidence holds a copy of a file it records as absent"),
], ids=["claims-existence", "claims-a-digest", "holds-a-copy"])
def test_a_contradictory_absence_never_deletes_the_file(released: _Released, changes: dict[str, object], reason: str) -> None:
    """Only a plain absence proves that the engine created the file."""
    released.rewrite_manifest(NEW_ARCHIVE, **changes)
    plan = released.plan()
    assert [(conflict.path, conflict.reason) for conflict in plan.conflicts] == [(released.project.root / NEW_ARCHIVE, reason)]
    assert plan.steps == ()


def test_a_path_recorded_twice_is_ambiguous(released: _Released) -> None:
    """The second row spells the path with other capitals and agrees with the record; the first does not."""
    path = released.evidence / "manifest.json"
    manifest = EvidenceManifest.decode(path.read_bytes())
    root = next(item for item in manifest.files if item.path == ROOT_CHANGELOG)
    first = replace(root, path="changelog.md", sha256=digest(_OTHER))
    path.write_bytes(replace(manifest, files=(first, *manifest.files)).encode())
    plan = released.plan()
    assert plan.steps == ()
    assert [conflict.reason for conflict in plan.conflicts] == ["its evidence records it more than once"]


def test_a_file_that_cannot_be_read_is_a_conflict(released: _Released) -> None:
    """A folder in its place is neither the original nor the engine's file."""
    released.write(ROOT_CHANGELOG, None)
    (released.project.root / ROOT_CHANGELOG).mkdir()
    [conflict] = released.plan().conflicts
    assert (conflict.reason, conflict.found.startswith("unreadable: ")) == ("it cannot be read where the engine wrote it", True)
    assert conflict.retained == released.evidence / "original.1"


def test_two_sets_of_evidence_for_one_domain_are_ambiguous(released: _Released) -> None:
    """Nothing says which one holds the original."""
    [entry] = released.entries()
    plan = plan_restoration(released.project.prepared.project, (entry, entry), _expected())
    assert plan.steps == ()
    assert {conflict.reason for conflict in plan.conflicts} == {"more than one changelog-transition evidence claims it"}


def test_missing_evidence_is_accepted_only_at_the_baseline(tmp_path: Path) -> None:
    """A domain that stopped before its first write needs nothing; one changed file needs its evidence."""
    project = managed_project(tmp_path, BEFORE)
    plan = plan_restoration(project.prepared.project, (), _expected())
    assert (plan.steps, len(plan.at_baseline), plan.conflicts) == ((), len(_ORDER), ())
    (tmp_path / ROOT_CHANGELOG).write_bytes(AFTER[ROOT_CHANGELOG])
    [conflict] = plan_restoration(project.prepared.project, (), _expected()).conflicts
    assert (conflict.path, conflict.reason) == (tmp_path / ROOT_CHANGELOG, "its changelog-transition evidence is missing")


def test_unreadable_evidence_counts_as_missing_and_domains_stay_apart(released: _Released) -> None:
    """Evidence of the changelog never proves a file of the version domain."""
    [entry] = released.entries()
    unreadable = EvidenceEntry(released.evidence, CHANGELOG_DOMAIN, None, ("manifest.json",))
    root = ExpectedFile(ROOT_CHANGELOG, ROOT_CHANGELOG, CHANGELOG_DOMAIN, _digest(BEFORE[ROOT_CHANGELOG]), _digest(AFTER[ROOT_CHANGELOG]))
    project = released.project.prepared.project
    assert plan_restoration(project, (unreadable,), (root,)).conflicts[0].reason == "its changelog-transition evidence is missing"
    assert plan_restoration(project, (entry,), (replace(root, domain=VERSION_DOMAIN),)).conflicts[0].reason == "its version-transition evidence is missing"


def test_a_path_recorded_with_other_capitals_finds_its_evidence(released: _Released) -> None:
    """Windows paths compare without case, as in the transition that wrote them."""
    root = ExpectedFile("changelog.md", "changelog.md", CHANGELOG_DOMAIN, _digest(BEFORE[ROOT_CHANGELOG]), _digest(AFTER[ROOT_CHANGELOG]))
    [step] = plan_restoration(released.project.prepared.project, released.entries(), (root,)).steps
    assert restore_file(step, ports=released.recorder.ports()) is FileState.WRITTEN
    assert released.tree()[ROOT_CHANGELOG] == BEFORE[ROOT_CHANGELOG]


# eof
