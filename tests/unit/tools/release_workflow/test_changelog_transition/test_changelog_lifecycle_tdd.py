"""Item 5's four changelog entry points: release planning, apply under a held lock, curated validation, the rules reader.

Step 11 of v0.14.0 changelog-management (design "Reuse by item 5's release
lifecycle"; plan decision Q12). Projects come from
`changelog_transition_support`; the release is `0.0.25`, dated `2026-12-10`:

- Planning at release gives the released heading with the captured date and
  exposes the exact write set, the provenance record with the new baseline
  included; a pending repartition fails with the preview, status 2; any
  version but the one `version.txt` prepares, a release HEAD reaches
  included, fails with status 2 before any render.
- Apply verifies the supplied held lock, never acquires or releases it,
  keeps the evidence `complete` under the transaction, labelled with the
  plan's own target, and returns a restore
  handle that puts the files back; a standalone or empty transaction and a
  lock not held for this project are refused before any write.
- Curated release validation and the rules transition reader only read: the
  project tree and the artifact home are unchanged.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.changelog_cliff_fake import FakeStarter
from tests.unit.tools.release_workflow.changelog_support import (
    PlanningProject,
    transition_context,
)
from tests.unit.tools.release_workflow.changelog_transition_support import (
    STANDARD,
    ports,
    split_project,
)
from tests.unit.tools.release_workflow.managed_transition_support import Recorder
from tools.release_workflow.artifacts import prepare_artifacts
from tools.release_workflow.changelog.placement import PREVIEW_FIRST, ROOT
from tools.release_workflow.changelog.provenance import RECORD, read_record
from tools.release_workflow.changelog.rules import RULES_FILE
from tools.release_workflow.changelog.text import ChangelogError
from tools.release_workflow.changelog.transition import (
    apply_release_changelog,
    plan_release_changelog,
    release_rules,
    validate_curated_release,
)
from tools.release_workflow.managed_evidence import EvidenceState
from tools.release_workflow.managed_transition import (
    LifecycleOwnership,
    TransitionError,
    TransitionOutcome,
)
from tools.release_workflow.operation_lock import OperationLock
from tools.release_workflow.sources.model import VersionToken

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.changelog_support import TransitionSources
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow.artifacts import PreparedArtifacts
    from tools.release_workflow.changelog.planning import ChangelogPlan
    from tools.release_workflow.windows_process import ProcessIdentity, ProcessState

_RELEASE = VersionToken.parse("0.0.25")
_DATE = "2026-12-10"
_TRANSACTION = "release-0.0.25"
_EXECUTION = 1
_PREFLIGHT = 2


def _no_acquisition(artifacts: PreparedArtifacts, *, probe: Callable[[ProcessIdentity], ProcessState]) -> OperationLock:
    """Fail: a lifecycle apply must not take a lock of its own."""
    del artifacts, probe
    msg = "a lifecycle apply must not acquire a lock"
    raise AssertionError(msg)


def _planned(git_sandbox: GitSandbox, lock_facts: LockFacts) -> tuple[TransitionSources, ChangelogPlan, Recorder]:
    """Plan the standard project's release."""
    context = transition_context(git_sandbox, STANDARD)
    recorder = Recorder(context.artifacts.home)
    plan = plan_release_changelog(context, version=_RELEASE, release_date=_DATE,
                                  ports=ports(lock_facts, FakeStarter(), recorder))
    return context, plan, recorder


def _tree(root: Path) -> dict[str, bytes]:
    """Read every file below the root, by relative path."""
    return {path.relative_to(root).as_posix(): path.read_bytes() for path in sorted(root.rglob("*")) if path.is_file()}


def test_planning_at_release_gives_the_released_heading_and_the_write_set(git_sandbox: GitSandbox,
                                                                       lock_facts: LockFacts) -> None:
    """The captured date makes the target released; the write set holds the root and the record with its baseline."""
    _context, plan, _recorder = _planned(git_sandbox, lock_facts)
    new = {write.path: write.new or b"" for write in plan.writes}
    assert (list(new), plan.created, plan.needs_confirmation) == ([ROOT, RECORD], (_RELEASE,), False)
    assert (b"## [v0.0.25] - 2026-12-10 - Next Steps\n" in new[ROOT], b"unreleased" in new[ROOT]) == (True, False)
    assert read_record(new[RECORD]).baseline(_RELEASE) is not None


def test_a_pending_repartition_at_release_fails_with_the_preview(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Repartitions belong to preparation: the release's planning fails with status 2 and shows the preview."""
    context = transition_context(git_sandbox, split_project())
    with pytest.raises(ChangelogError) as caught:
        plan_release_changelog(context, version=_RELEASE, release_date=_DATE,
                               ports=ports(lock_facts, FakeStarter(), Recorder(context.artifacts.home)))
    assert caught.value.exit_code == _PREFLIGHT
    assert f"\n{PREVIEW_FIRST}\n" in str(caught.value)


@pytest.mark.parametrize("named", ["0.0.24", "0.0.30"], ids=["released", "unknown"])
def test_release_planning_refuses_another_version_before_rendering(git_sandbox: GitSandbox, lock_facts: LockFacts,
                                                                   named: str) -> None:
    """Only the version `version.txt` prepares is released: a release HEAD reaches or an unknown one fails, unrendered."""
    context = transition_context(git_sandbox, STANDARD)
    starter = FakeStarter()
    with pytest.raises(ChangelogError) as caught:
        plan_release_changelog(context, version=VersionToken.parse(named), release_date=_DATE,
                               ports=ports(lock_facts, starter, Recorder(context.artifacts.home)))
    assert (caught.value.exit_code, starter.requests) == (_PREFLIGHT, [])
    assert f"release of v{named}: version.txt prepares v0.0.25-SNAPSHOT" in str(caught.value)


def test_apply_uses_the_held_lock_and_keeps_its_evidence(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """The lock is verified and kept; the evidence stays complete, labelled with the plan's own target; the handle restores.

    The apply takes no version of its own: the evidence names the version the plan was made for.
    """
    context, plan, recorder = _planned(git_sandbox, lock_facts)
    before = (context.project.root / ROOT).read_bytes()
    lock = OperationLock(prepare_artifacts(context.artifacts, context.git), probe=lock_facts.probe).acquire()
    transition = ports(lock_facts, FakeStarter(), recorder).transition
    result = apply_release_changelog(context, plan, lifecycle=LifecycleOwnership(lock, _TRANSACTION),
                                     ports=replace(transition, lock_factory=_no_acquisition))
    assert (result.outcome, result.diagnostics) == (TransitionOutcome.APPLIED, ())
    handle = result.restore
    assert handle is not None
    manifest = handle.evidence.manifest
    assert (manifest.owner, manifest.state, manifest.target, plan.target) == (_TRANSACTION, EvidenceState.COMPLETE,
                                                                              str(_RELEASE), _RELEASE)
    assert b"## [v0.0.25] - 2026-12-10" in (context.project.root / ROOT).read_bytes()
    assert lock.verify_held(context.artifacts) is not None
    restored = handle.restore()
    assert restored.outcome is TransitionOutcome.RESTORED
    assert (context.project.root / ROOT).read_bytes() == before
    handle.discard()
    assert not handle.evidence.path.exists()
    lock.release()


@pytest.mark.parametrize(("transaction", "held", "status"), [
    ("standalone", True, _PREFLIGHT),
    ("", True, _PREFLIGHT),
    (_TRANSACTION, False, _EXECUTION),
], ids=["standalone", "empty", "not-held"])
def test_apply_refuses_before_any_write(git_sandbox: GitSandbox, lock_facts: LockFacts, transaction: str, *,
                                        held: bool, status: int) -> None:
    """A transaction without its own identity, or a lock not held for this project: refused, nothing written."""
    context, plan, recorder = _planned(git_sandbox, lock_facts)
    lock = OperationLock(prepare_artifacts(context.artifacts, context.git), probe=lock_facts.probe)
    if held:
        lock.acquire()
    with pytest.raises(TransitionError) as caught:
        apply_release_changelog(context, plan, lifecycle=LifecycleOwnership(lock, transaction),
                                ports=ports(lock_facts, FakeStarter(), recorder).transition)
    assert caught.value.exit_code == status
    assert recorder.events == []
    if held:
        lock.release()


def test_curated_validation_and_the_rules_reader_only_read(git_sandbox: GitSandbox) -> None:
    """Item 5's read-only entry points: the curated report and the rules source; no file or home created."""
    curated = PlanningProject({ROOT: "# Changelog\n\n## 0.0.25\n\nNotes.\n\n## 0.0.24\n\nNotes.\n\n## 0.0.23\n\nNotes.\n"},
                              "[changelog]\nmode = curated\n", version="0.0.25", raw={RULES_FILE: b"# no rule\n"})
    context = transition_context(git_sandbox, curated)
    before = _tree(context.project.root)
    report = validate_curated_release(context, _RELEASE)
    rules = release_rules(context)
    assert report.checked == len(("0.0.25", "0.0.24", "0.0.23"))
    assert (rules.path, rules.rules) == (RULES_FILE, ())
    assert _tree(context.project.root) == before
    assert not context.artifacts.home.exists()


# eof
