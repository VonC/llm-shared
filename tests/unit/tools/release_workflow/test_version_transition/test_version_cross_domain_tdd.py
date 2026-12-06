"""`versions set` over the shared transition: changelog evidence (design decision Q31) and the source check.

Step 2 of v0.14.0 changelog-management: the standalone `versions set` looks
for evidence of both prefixes under its lock. Interrupted changelog evidence
stops it with status 2, naming its directory, owner, state and every path of
its write set; completed standalone changelog residue is removed with a
notice; complete changelog evidence owned by a lifecycle transaction stops it
and stays. The same holds after recovering a dead owner's lock and on an
unchanged run. A `restoration-incomplete` changelog evidence names each path
still unrestored with its retained copy, an unreadable one the files its
directory holds. A lifecycle call accepts the changelog evidence of its own
transaction, and its restore handle still returns item 2's version result
with no changed field. The read commands warn about changelog evidence too. After
the shared read-back finds every written file with its planned bytes, the
version domain still checks every participating source over that view: a
source this run did not write, changed meanwhile, restores the run.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.acceptance_support import hold
from tests.unit.tools.release_workflow.managed_transition_support import (
    CHANGELOG_EVIDENCE,
    CHANGELOG_WRITE_SET,
    NEW_ARCHIVE,
    OLD_ARCHIVE,
    OLD_BEFORE,
    ROOT_BEFORE,
    ROOT_CHANGELOG,
    changelog_manifest,
)
from tests.unit.tools.release_workflow.version_support import (
    TARGET,
    Faults,
    command_project,
    declare_evidence,
    lines_file,
    run_command,
    source_bytes,
    version_project,
    version_txt,
)
from tools.release_workflow.artifacts import prepare_artifacts
from tools.release_workflow.managed_evidence import STANDALONE, EvidenceState
from tools.release_workflow.operation_lock import OperationLock
from tools.release_workflow.version_transition import (
    LifecycleOwnership,
    RestoreHandle,
    TransitionError,
    TransitionOutcome,
    TransitionResult,
    set_versions,
)
from tools.release_workflow.windows_process import ProcessState

if TYPE_CHECKING:
    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow.sources.model import VersionInputs

_PREFLIGHT = 2
_TRANSACTION = "release-0.14.0"
_DEAD_PID = 77
_LOCK = "a.release-operation.lock"
_CASES = pytest.mark.parametrize(("unchanged", "recovered"), [(False, False), (True, False), (False, True), (True, True)])


def _project(git_sandbox: GitSandbox, lock_facts: LockFacts, manifest: bytes, *, unchanged: bool, recovered: bool) -> tuple[VersionInputs, bytes]:
    """Write repository A at 0.13.0 or at the target, leave changelog evidence, and maybe a dead owner's lock record."""
    inputs = version_project(git_sandbox, {"version.txt": version_txt("0.14.0" if unchanged else "0.13.0")})
    declare_evidence(inputs.artifacts.home, CHANGELOG_EVIDENCE, manifest, {"original.1": ROOT_BEFORE, "original.2": OLD_BEFORE})
    if recovered:
        hold(inputs.project.root, lock_facts, _DEAD_PID)
        lock_facts.states[_DEAD_PID] = ProcessState.DEAD
    return inputs, (inputs.project.root / "version.txt").read_bytes()


def _set(inputs: VersionInputs, lock_facts: LockFacts) -> TransitionResult:
    """Run a standalone `versions set 0.14.0` with fault-free ports."""
    return set_versions(inputs, TARGET, ports=Faults(inputs.artifacts.home).ports(lock_facts.probe))


@_CASES
def test_interrupted_changelog_evidence_stops_versions_set(git_sandbox: GitSandbox, lock_facts: LockFacts, *, unchanged: bool, recovered: bool) -> None:
    """Status 2 names the directory, owner, state and every path; nothing is written and the lock is released."""
    inputs, before = _project(git_sandbox, lock_facts, changelog_manifest(), unchanged=unchanged, recovered=recovered)
    evidence = inputs.artifacts.home / CHANGELOG_EVIDENCE
    with pytest.raises(TransitionError) as caught:
        _set(inputs, lock_facts)
    message = str(caught.value)
    assert caught.value.exit_code == _PREFLIGHT
    assert message.startswith(f"{evidence}: interrupted changelog-transition evidence (owner standalone, state writing) stops this transition")
    assert all(path in message for path in CHANGELOG_WRITE_SET)
    assert (evidence / "manifest.json").read_bytes() == changelog_manifest()
    assert (inputs.project.root / "version.txt").read_bytes() == before
    assert not (inputs.artifacts.home / _LOCK).exists()


@_CASES
def test_completed_changelog_residue_is_removed_with_a_notice(git_sandbox: GitSandbox, lock_facts: LockFacts, *, unchanged: bool, recovered: bool) -> None:
    """Residue of a finished changelog write does not stop `versions set`."""
    inputs, _before = _project(git_sandbox, lock_facts, changelog_manifest(state=EvidenceState.COMPLETE), unchanged=unchanged, recovered=recovered)
    result = _set(inputs, lock_facts)
    assert result.outcome is (TransitionOutcome.UNCHANGED if unchanged else TransitionOutcome.APPLIED)
    assert f"removed completed standalone residue {inputs.artifacts.home / CHANGELOG_EVIDENCE}" in result.diagnostics
    assert not (inputs.artifacts.home / CHANGELOG_EVIDENCE).exists()
    assert source_bytes(inputs.project.root, ["version.txt"]) == {"version.txt": version_txt("0.14.0")}


@_CASES
def test_lifecycle_owned_changelog_evidence_stops_and_stays(git_sandbox: GitSandbox, lock_facts: LockFacts, *, unchanged: bool, recovered: bool) -> None:
    """Complete evidence of a release transaction is not residue: status 2, every byte kept."""
    manifest = changelog_manifest(_TRANSACTION, EvidenceState.COMPLETE)
    inputs, before = _project(git_sandbox, lock_facts, manifest, unchanged=unchanged, recovered=recovered)
    with pytest.raises(TransitionError, match=re.escape(CHANGELOG_EVIDENCE) + r": lifecycle-owned changelog-transition evidence "
                                              r"\(owner release-0\.14\.0, state complete\)") as caught:
        _set(inputs, lock_facts)
    assert caught.value.exit_code == _PREFLIGHT
    assert (inputs.artifacts.home / CHANGELOG_EVIDENCE / "manifest.json").read_bytes() == manifest
    assert (inputs.project.root / "version.txt").read_bytes() == before


def test_incomplete_changelog_restoration_names_the_paths_still_unrestored(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """The created archive still there and the deleted one still gone are named; the restored root is not."""
    inputs, _before = _project(git_sandbox, lock_facts, changelog_manifest(state=EvidenceState.RESTORATION_INCOMPLETE), unchanged=False, recovered=False)
    root, evidence = inputs.project.root, inputs.artifacts.home / CHANGELOG_EVIDENCE
    (root / ROOT_CHANGELOG).write_bytes(ROOT_BEFORE)
    (root / "docs").mkdir()
    (root / NEW_ARCHIVE).write_bytes(b"written\n")
    with pytest.raises(TransitionError) as caught:
        _set(inputs, lock_facts)
    assert f"; still unrestored: {NEW_ARCHIVE} (absent before the transition), {OLD_ARCHIVE} (original retained at {evidence / 'original.2'});" in str(caught.value)


def test_unreadable_changelog_evidence_names_the_files_it_holds(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """The write set cannot be listed: the directory's files are named instead."""
    inputs, _before = _project(git_sandbox, lock_facts, b"{not json", unchanged=True, recovered=False)
    with pytest.raises(TransitionError, match=re.escape("unreadable changelog-transition evidence stops this transition; its write set cannot be listed; "
                                                        "the directory holds ")) as caught:
        _set(inputs, lock_facts)
    assert caught.value.exit_code == _PREFLIGHT
    held = re.search(r"; the directory holds (.+?); inspect it", str(caught.value))
    assert held is not None
    assert sorted(held.group(1).split(", ")) == ["manifest.json", "original.1", "original.2"]


def test_a_lifecycle_call_accepts_its_own_changelog_evidence(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Item 5's transaction holds both domains' evidence; its version call goes on."""
    manifest = changelog_manifest(_TRANSACTION)
    inputs, _before = _project(git_sandbox, lock_facts, manifest, unchanged=False, recovered=False)
    lock = OperationLock(prepare_artifacts(inputs.artifacts, inputs.git), probe=lock_facts.probe).acquire()
    result = set_versions(inputs, TARGET, lifecycle=LifecycleOwnership(lock, _TRANSACTION),
                          ports=Faults(inputs.artifacts.home).ports(lock_facts.probe))
    assert result.outcome is TransitionOutcome.APPLIED
    assert (inputs.artifacts.home / CHANGELOG_EVIDENCE / "manifest.json").read_bytes() == manifest
    lock.release()


def test_the_lifecycle_handle_still_returns_a_version_result(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """`restore()` gives item 2's `TransitionResult` with no changed field; the kept evidence goes only on `discard`."""
    inputs = version_project(git_sandbox, {"version.txt": version_txt("0.13.0")})
    lock = OperationLock(prepare_artifacts(inputs.artifacts, inputs.git), probe=lock_facts.probe).acquire()
    result = set_versions(inputs, TARGET, lifecycle=LifecycleOwnership(lock, _TRANSACTION),
                          ports=Faults(inputs.artifacts.home).ports(lock_facts.probe))
    handle = result.restore
    assert handle is not None
    assert (type(handle), handle.evidence.manifest.state, len(result.changes)) == (RestoreHandle, EvidenceState.COMPLETE, 1)
    restored = handle.restore()
    assert (type(restored), restored.outcome, restored.changes, restored.restore) == (TransitionResult, TransitionOutcome.RESTORED, (), None)
    assert restored.diagnostics == ("every replaced source was restored and verified (1 files); no version changed",)
    assert (inputs.project.root / "version.txt").read_bytes() == version_txt("0.13.0")
    handle.discard()
    assert not handle.evidence.path.exists()
    lock.release()


def test_a_source_changed_outside_the_write_set_fails_the_source_check(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """The read-back passes; the version check over the same view finds the drift and every write is undone."""
    ini = "[source:a]\nfile = a.env\npattern = ^A=(.+)$\nform = core\n"
    inputs = version_project(git_sandbox, {"version.txt": version_txt("0.13.0"), "a.env": lines_file(["A=0.14.0"])}, ini)
    root = inputs.project.root

    def other_writer(position: int) -> None:
        del position
        (root / "a.env").write_bytes(lines_file(["A=0.15.0"]))

    result = set_versions(inputs, TARGET, ports=Faults(inputs.artifacts.home, after_write=other_writer).ports(lock_facts.probe))
    assert (result.outcome, result.status, result.changes) == (TransitionOutcome.RESTORED, 1, ())
    assert result.diagnostics[0] == f"verification failed: {root / 'a.env'} source:a holds 0.15.0, expected 0.14.0"
    assert (root / "version.txt").read_bytes() == version_txt("0.13.0")


def test_read_commands_warn_about_changelog_evidence(git_sandbox: GitSandbox) -> None:
    """`versions check` names the changelog evidence and the remedy `versions set` applies."""
    root = command_project(git_sandbox, {"version.txt": version_txt("0.14.0")})
    evidence = declare_evidence(root / ".reviews", CHANGELOG_EVIDENCE, changelog_manifest(STANDALONE))
    run = run_command(git_sandbox, ["versions", "check"])
    assert run.status == 0
    assert run.err.startswith(f"warning: leftover interrupted changelog-transition evidence {evidence}; versions set stops on it")


# eof
