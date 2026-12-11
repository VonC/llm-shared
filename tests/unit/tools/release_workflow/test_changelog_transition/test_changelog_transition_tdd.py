"""The standalone changelog transition: renders reused, the write order, restoration, cleanup and the lock.

Step 11 of v0.14.0 changelog-management (design "Planning, locking and the
confirmed plan" and "Recovery evidence, ordered writes and restoration";
design decisions Q24 and Q31). Each project is built by
`changelog_transition_support` in the sandbox's repository `A`, planned over
the fake git-cliff starter and written through a `Recorder` of the managed
writes with the case's lock probe:

- An ordinary refresh with unchanged inputs between the passes provisions
  git-cliff once and renders once; a rerun plans nothing and reports the
  unchanged plan.
- The write order follows the design's classes: created archives, replaced
  archives, the root, the rules file, the provenance record, deleted
  archives, each in byte order of its paths.
- A first render where `docs/` does not exist creates it for the record.
- A failure after the first write restores the whole set, the rules file
  the automatic `init` created included (status 1), and keeps a remembered
  preview byte for byte; a cleanup failure after the completion boundary
  keeps the writes (status 1); so does a preview record that cannot be
  removed after an accepted write, named in the diagnostic (status 1).
- The lock: an empty plan under another operation's lock is status 1, never
  `unchanged`; a release failure after an unchanged plan is status 1, after
  a write it keeps the files with status 1, and after a remembered preview
  it is status 1 with the record kept. A first pass failing before any
  render (an invalid `cliff.toml`, status 2) still closes the preflight; a
  failed first render is status 1 and takes no lock.
- Leftover evidence: completed standalone residue is removed with a notice,
  also under the brief lock of a preview, a declined prompt or a check
  failure, whose outcome stays and names it once (in the notes of a
  failure), as does a locked replan failing after a yes or after the locked
  pass removed it; unfinished evidence of either domain stops the run with
  status 2 before any write.

Step 12 confirms the write-order case with an interactive yes, one run of
two passes, rather than a remembered preview and `--accept`, two runs of
three passes, after whole-suite walks measured 0.109 s of lifecycle CPU for
it three times; the acceptance flow tests keep the preview and `--accept`.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.changelog_cliff_fake import FakeStarter, Run
from tests.unit.tools.release_workflow.changelog_support import (
    HEADER,
    PlanningProject,
    transition_context,
)
from tests.unit.tools.release_workflow.changelog_transition_support import (
    LOCK_RECORD,
    NOTES,
    STANDARD,
    Prompt,
    linked_project,
    ports,
    record_bytes,
    release_fails,
    remembered,
    split_project,
)
from tests.unit.tools.release_workflow.managed_transition_support import (
    CHANGELOG_EVIDENCE,
    FIXED_NOW,
    Recorder,
    changelog_manifest,
)
from tests.unit.tools.release_workflow.version_support import (
    EVIDENCE_NAME,
    declare_evidence,
)
from tools.release_workflow.artifacts import prepare_artifacts
from tools.release_workflow.changelog.cliff_config import PROJECT_NAME
from tools.release_workflow.changelog.inputs import HEADER_FILE
from tools.release_workflow.changelog.placement import ROOT
from tools.release_workflow.changelog.planning import ChangelogRequest
from tools.release_workflow.changelog.preview_record import RECORD_FILE
from tools.release_workflow.changelog.provenance import RECORD
from tools.release_workflow.changelog.rules import RULES_FILE
from tools.release_workflow.changelog.text import ChangelogError
from tools.release_workflow.changelog.transition import ordered_writes, run_changelog
from tools.release_workflow.managed_evidence import EvidenceState
from tools.release_workflow.managed_transition import TransitionError
from tools.release_workflow.operation_lock import OperationLock
from tools.release_workflow.version_evidence import EvidenceManifest

if TYPE_CHECKING:
    from collections.abc import Callable

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow.changelog.transition import ChangelogResult

_EXECUTION = 1
_PREFLIGHT = 2
_ACCEPT = ChangelogRequest(accept=True)


def test_an_ordinary_refresh_provisions_and_renders_once(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Unchanged inputs between the passes: one provisioning, one render, the root written, no lock left."""
    context = transition_context(git_sandbox, STANDARD)
    starter, recorder = FakeStarter(), Recorder(context.artifacts.home)
    result = run_changelog(context, ChangelogRequest(), ports(lock_facts, starter, recorder))
    assert result.status == 0
    assert result.written is not None
    assert [write.path for write in result.written.writes] == [ROOT]
    assert (starter.provisions, len(starter.requests)) == (1, 1)
    assert recorder.events == [("write", "CHANGELOG.md")]
    assert not (context.artifacts.home / LOCK_RECORD).exists()
    again = run_changelog(context, ChangelogRequest(), ports(lock_facts, FakeStarter(), Recorder(context.artifacts.home)))
    assert (again.status, again.written is not None and again.written.writes) == (0, ())


def test_the_writes_follow_the_design_classes(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Created archives, the root, the record, the deleted archive: the split's order, confirmed."""
    context = transition_context(git_sandbox, split_project(), non_interactive=False)
    recorder = Recorder(context.artifacts.home)
    prompt = Prompt(answer=True, home=context.artifacts.home)
    accepted = run_changelog(context, ChangelogRequest(interactive=True), ports(lock_facts, FakeStarter(), recorder, confirm=prompt))
    assert (accepted.status, len(prompt.previews)) == (0, 1)
    assert recorder.events == [("write", "CHANGELOG.v0.0.20-v0.0.23.md"), ("write", "CHANGELOG.v0.0.24-v0.0.24.md"),
                               ("write", "CHANGELOG.md"), ("write", "CHANGELOG.provenance.json"),
                               ("remove", "CHANGELOG.v0.0.20-v0.0.24.md")]
    assert accepted.written is not None
    assert [write.path.name for write in ordered_writes(context.project.root, accepted.written)] == [
        name for _kind, name in recorder.events]


def test_a_failure_after_the_first_write_restores_the_set_and_the_created_rules(git_sandbox: GitSandbox,
                                                                                lock_facts: LockFacts) -> None:
    """A first render creates the root and the rules file, then the record fails: both created files go, status 1.

    The plan needed no confirmation, and the preview remembered before it is kept byte for byte: only an applied or
    unchanged plan forgets it.
    """
    context = transition_context(git_sandbox, PlanningProject({HEADER_FILE: HEADER}, notes=NOTES))
    kept = remembered(context, FIXED_NOW)
    recorder = Recorder(context.artifacts.home, fail_when=lambda _kind, name: name == RECORD.rsplit("/", 1)[-1])
    result = run_changelog(context, ChangelogRequest(), ports(lock_facts, FakeStarter(), recorder))
    assert result.status == _EXECUTION
    assert (result.written, record_bytes(context)) == (None, kept)
    assert recorder.events == [("write", "CHANGELOG.md"), ("write", RULES_FILE), ("write", "CHANGELOG.provenance.json"),
                               ("remove", RULES_FILE), ("remove", "CHANGELOG.md")]
    assert not (context.project.root / ROOT).exists()
    assert not (context.project.root / RULES_FILE).exists()
    assert result.diagnostics[-1] == ("every written changelog file was restored and verified (2 files); the changelog "
                                      "is unchanged")


def test_a_first_render_creates_the_missing_docs_folder(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """No `docs/` yet: the folder is created before the transition, so the first provenance record can be written."""
    context = transition_context(git_sandbox, PlanningProject({HEADER_FILE: HEADER}, notes=NOTES))
    assert not (context.project.root / "docs").exists()
    result = run_changelog(context, ChangelogRequest(), ports(lock_facts, FakeStarter(), Recorder(context.artifacts.home)))
    assert result.status == 0
    assert (context.project.root / RECORD).is_file()


def test_a_cleanup_failure_after_the_boundary_keeps_the_writes(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """The evidence cannot be deleted once complete: the changelog stays written, status 1."""
    context = transition_context(git_sandbox, STANDARD)
    recorder = Recorder(context.artifacts.home,
                        fail_evidence=lambda name, content: content is None and name == "manifest.json")
    result = run_changelog(context, ChangelogRequest(), ports(lock_facts, FakeStarter(), recorder))
    assert result.status == _EXECUTION
    assert result.written is not None
    assert result.diagnostics[-1].startswith("the changelog is written; cleanup failed")


def test_a_failed_record_removal_after_the_write_keeps_the_written_plan(git_sandbox: GitSandbox,
                                                                       lock_facts: LockFacts) -> None:
    """`--accept` writes the remembered plan, then its record cannot be removed: status 1, the plan written, the record named."""
    context = transition_context(git_sandbox, linked_project())
    run_changelog(context, ChangelogRequest(), ports(lock_facts, FakeStarter(), Recorder(context.artifacts.home)))
    recorder = Recorder(context.artifacts.home, fail_evidence=lambda name, content: content is None and name == RECORD_FILE)
    result = run_changelog(context, _ACCEPT, ports(lock_facts, FakeStarter(), recorder))
    assert result.status == _EXECUTION
    assert result.written is not None
    assert (context.project.root / ROOT).read_bytes() == next(write.new for write in result.written.writes if write.path == ROOT)
    assert result.diagnostics[-1].startswith("the changelog is written, but its preview record ")
    assert (RECORD_FILE in result.diagnostics[-1], record_bytes(context) is not None) == (True, True)


def test_an_empty_plan_under_another_lock_is_status_1(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Nothing to write, yet another operation holds the project: contention, never `unchanged`."""
    context = transition_context(git_sandbox, STANDARD)
    run_changelog(context, ChangelogRequest(), ports(lock_facts, FakeStarter(), Recorder(context.artifacts.home)))
    held = OperationLock(prepare_artifacts(context.artifacts, context.git), probe=lock_facts.probe).acquire()
    with pytest.raises(TransitionError) as caught:
        run_changelog(context, ChangelogRequest(), ports(lock_facts, FakeStarter(), Recorder(context.artifacts.home)))
    held.release()
    assert caught.value.exit_code == _EXECUTION
    assert str(caught.value).startswith("another operation holds this project")


@pytest.mark.parametrize(("first", "status", "ending"), [
    (True, None, None),
    (False, _EXECUTION, "the changelog is written; releasing the operation lock failed"),
], ids=["unchanged", "written"])
def test_a_lock_release_failure_is_status_1(git_sandbox: GitSandbox, lock_facts: LockFacts, *, first: bool,
                                            status: int | None, ending: str | None) -> None:
    """After an unchanged plan the run fails with status 1; after a write the files stay written, status 1."""
    context = transition_context(git_sandbox, STANDARD)
    if first:
        run_changelog(context, ChangelogRequest(), ports(lock_facts, FakeStarter(), Recorder(context.artifacts.home)))
    recorder = Recorder(context.artifacts.home)
    failing = ports(lock_facts, FakeStarter(), recorder)
    failing = replace(failing, transition=replace(failing.transition, lock_factory=release_fails))
    if status is None:
        with pytest.raises(TransitionError, match="the changelog is unchanged; releasing the operation lock failed") as caught:
            run_changelog(context, ChangelogRequest(), failing)
        assert caught.value.exit_code == _EXECUTION
        return
    result = run_changelog(context, ChangelogRequest(), failing)
    assert (result.status, result.diagnostics[-1].startswith(str(ending))) == (status, True)


def test_a_lock_release_failure_after_a_remembered_preview_is_status_one(git_sandbox: GitSandbox,
                                                                         lock_facts: LockFacts) -> None:
    """The preview was remembered under the brief lock, whose release fails: status 1 naming the remaining lock record."""
    context = transition_context(git_sandbox, linked_project())
    failing = ports(lock_facts, FakeStarter(), Recorder(context.artifacts.home))
    failing = replace(failing, transition=replace(failing.transition, lock_factory=release_fails))
    with pytest.raises(TransitionError, match="releasing the operation lock failed and its record remains") as caught:
        run_changelog(context, ChangelogRequest(), failing)
    assert caught.value.exit_code == _EXECUTION
    assert record_bytes(context) is not None


def test_a_first_pass_failing_before_any_render_closes_the_preflight(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """An invalid `cliff.toml` fails with status 2 before a renderer exists: the one preflight is still released."""
    context = transition_context(git_sandbox, STANDARD)
    (context.project.root / PROJECT_NAME).write_bytes(b"[unknown]\nkey = 1\n")
    starter = FakeStarter()
    with pytest.raises(ValueError, match=PROJECT_NAME) as caught:
        run_changelog(context, ChangelogRequest(), ports(lock_facts, starter, Recorder(context.artifacts.home)))
    assert getattr(caught.value, "exit_code", None) == _PREFLIGHT
    assert (starter.provisions, len(starter.guards), starter.guards[0].closed) == (1, 1, True)


def test_a_failed_first_render_is_status_1_without_the_lock(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """git-cliff fails in the first pass: status 1 as it is, no brief lock, so the artifact home is not even created."""
    context = transition_context(git_sandbox, STANDARD)
    starter = FakeStarter(runs=[Run(status=1, stderr=b"injected render failure")])
    with pytest.raises(ChangelogError) as caught:
        run_changelog(context, ChangelogRequest(), ports(lock_facts, starter, Recorder(context.artifacts.home)))
    assert (caught.value.exit_code, context.artifacts.home.exists()) == (_EXECUTION, False)


def test_completed_residue_goes_with_a_notice(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """A completed standalone changelog evidence directory is removed under the lock and named in a notice."""
    context = transition_context(git_sandbox, STANDARD)
    declare_evidence(context.artifacts.home, CHANGELOG_EVIDENCE, changelog_manifest(state=EvidenceState.COMPLETE))
    result = run_changelog(context, ChangelogRequest(), ports(lock_facts, FakeStarter(), Recorder(context.artifacts.home)))
    assert result.status == 0
    assert result.notices[0].startswith("removed ")
    assert not (context.artifacts.home / CHANGELOG_EVIDENCE).exists()


def _outcome(run: Callable[[], ChangelogResult]) -> tuple[int, tuple[str, ...]]:
    """Return a run's status and notices, or its failure's status and notes."""
    try:
        result = run()
    except ChangelogError as exc:
        return exc.exit_code, tuple(getattr(exc, "__notes__", ()))
    else:
        return result.status, result.notices


@pytest.mark.parametrize(("project", "interactive", "status"), [
    (linked_project(), False, _EXECUTION),
    (linked_project(), True, _EXECUTION),
    (replace(STANDARD, files={ROOT: STANDARD.files[ROOT]}), False, _PREFLIGHT),
], ids=["preview", "declined", "check-failure"])
def test_residue_removed_by_the_brief_lock_is_named_once(git_sandbox: GitSandbox, lock_facts: LockFacts,
                                                         project: PlanningProject, *, interactive: bool,
                                                         status: int) -> None:
    """A preview, a declined prompt and a check failure hold the lock briefly: the outcome stays, the residue named once."""
    context = transition_context(git_sandbox, project, non_interactive=not interactive)
    home = context.artifacts.home
    declare_evidence(home, CHANGELOG_EVIDENCE, changelog_manifest(state=EvidenceState.COMPLETE))
    changelog_ports = ports(lock_facts, FakeStarter(), Recorder(home), confirm=Prompt(answer=False, home=home))
    found, reported = _outcome(lambda: run_changelog(context, ChangelogRequest(interactive=interactive), changelog_ports))
    named = [notice for notice in reported if CHANGELOG_EVIDENCE in notice]
    assert (found, len(named), named[0].startswith("removed ")) == (status, 1, True)
    assert not (home / CHANGELOG_EVIDENCE).exists()


@pytest.mark.parametrize("interactive", [True, False], ids=["after-a-yes", "by-the-locked-pass"])
def test_residue_removed_before_a_failing_replan_is_named_once(git_sandbox: GitSandbox, lock_facts: LockFacts, *,
                                                               interactive: bool) -> None:
    """The header goes before the locked replan: status 2 as it is, the residue named once in the failure's notes.

    After a yes the brief lock removed it before the prompt; a run needing no confirmation removes it under the lock.
    """
    context = transition_context(git_sandbox, linked_project() if interactive else STANDARD,
                                 non_interactive=not interactive)
    home = context.artifacts.home
    declare_evidence(home, CHANGELOG_EVIDENCE, changelog_manifest(state=EvidenceState.COMPLETE))

    def drop_header() -> None:
        (context.project.root / HEADER_FILE).unlink(missing_ok=True)

    prompt = Prompt(answer=True, home=home, change=drop_header)
    starter = FakeStarter(before_child=None if interactive else drop_header)
    changelog_ports = ports(lock_facts, starter, Recorder(home), confirm=prompt)
    found, reported = _outcome(lambda: run_changelog(context, ChangelogRequest(interactive=interactive), changelog_ports))
    named = [notice for notice in reported if CHANGELOG_EVIDENCE in notice]
    assert (found, len(named), len(prompt.previews)) == (_PREFLIGHT, 1, 1 if interactive else 0)
    assert not (home / CHANGELOG_EVIDENCE).exists()


@pytest.mark.parametrize("name", [CHANGELOG_EVIDENCE, EVIDENCE_NAME], ids=["changelog", "version"])
def test_unfinished_evidence_of_either_domain_stops_the_run(git_sandbox: GitSandbox, lock_facts: LockFacts,
                                                            name: str) -> None:
    """`writing` evidence of either domain stops the run with status 2; no changelog file is written."""
    context = transition_context(git_sandbox, STANDARD)
    manifest = changelog_manifest() if name == CHANGELOG_EVIDENCE else EvidenceManifest(
        "standalone", "0.14.0", EvidenceState.WRITING, "2026-11-09T12:00:00+01:00", ()).encode()
    declare_evidence(context.artifacts.home, name, manifest)
    before = (context.project.root / ROOT).read_bytes()
    recorder = Recorder(context.artifacts.home)
    with pytest.raises(TransitionError) as caught:
        run_changelog(context, ChangelogRequest(), ports(lock_facts, FakeStarter(), recorder))
    assert caught.value.exit_code == _PREFLIGHT
    assert (recorder.events, (context.project.root / ROOT).read_bytes()) == ([], before)
    assert f"{name}: unfinished" in str(caught.value) or "stops this transition" in str(caught.value)


# eof
