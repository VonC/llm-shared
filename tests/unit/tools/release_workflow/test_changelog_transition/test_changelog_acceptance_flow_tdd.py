"""Confirmation of a changelog run: the preview record, `--accept`, the prompt and the edits between the passes.

Step 11 of v0.14.0 changelog-management (design "Commands, operation tokens
and options" and "Planning, locking and the confirmed plan"; design
decisions Q01, Q25, Q30 and Q31). Projects come from
`changelog_transition_support`: the root linking an archive no longer declared needs confirmation, the
standard refresh does not.

- A non-interactive preview writes nothing, prints its preview with status 1
  and remembers its digest under the lock; `--accept` after it writes the
  plan and removes the record; `--accept` with no record fails. Every read
  and change of the record is seen with the lock record present.
- The root edited before the first plan or between the first plan and the
  lock: status 1, the new preview printed and remembered, and an immediate
  `--accept` writes it. `.release.ini` ranges changed between the passes
  turn a plan that needed no confirmation into a remembered preview.
- Contention during a would-be preview prints nothing and remembers
  nothing; a fresh checkout's preview creates only the home's ignore file
  and the record; with two flows in one checkout `--accept` writes the last
  preview (design decision Q30), on a fixed clock settled by a locked
  replan; a run whose plan was read before another run remembered its
  preview, interleaved through the fake starter with a clock ticking across
  both or a fixed one (an equal reading), keeps that newer record and
  returns no preview, as it does before a later-dated record already
  present; in the other order on a fixed clock, the newer run remembering
  second replaces the older record and its preview is accepted; a check
  failure between a preview and `--accept` fails and keeps the record.
- Interactive: the prompt is shown with no lock held, a no writes nothing,
  a yes followed by a change before the lock stops with status 1 and the new
  preview, remembering nothing; a first plan needing no prompt whose locked
  replan needs one returns that preview, says to run again to confirm it,
  never to use `--accept`, and remembers nothing; redirected stdin without `--non-interactive`
  (the real invocation context built with `stdin_console=False`) never
  calls `confirm` and gives the non-interactive preview.
- Leftover evidence of either domain replaces an early check failure or a
  preview with its status 2 diagnostic.
- `cliff.toml` edited after the first pass validated it and before its
  first child starts: a renamed group renders again with the new bytes and
  stops the confirmed plan with the new preview remembered; a comment edit
  renders again and keeps the confirmation.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import timedelta
from itertools import count
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.changelog_cliff_fake import (
    FakeStarter,
    Run,
    output,
)
from tests.unit.tools.release_workflow.changelog_support import (
    archive_ini,
    transition_context,
)
from tests.unit.tools.release_workflow.changelog_transition_support import (
    LOCK_RECORD,
    STANDARD,
    Prompt,
    linked_project,
    never,
    ports,
    record_bytes,
    remembered,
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
from tools.release_workflow import invocation
from tools.release_workflow.artifacts import prepare_artifacts
from tools.release_workflow.changelog.cliff_config import DEFAULT_CONFIG, PROJECT_NAME
from tools.release_workflow.changelog.inputs import HEADER_FILE
from tools.release_workflow.changelog.placement import PREVIEW_FIRST, ROOT
from tools.release_workflow.changelog.planning import ChangelogRequest
from tools.release_workflow.changelog.preview_record import RECORD_FILE, decode_record
from tools.release_workflow.changelog.text import ChangelogError
from tools.release_workflow.changelog.transition import (
    ChangelogPorts,
    ChangelogResult,
    run_changelog,
)
from tools.release_workflow.managed_transition import TransitionError
from tools.release_workflow.operation_lock import OperationLock
from tools.release_workflow.runtime_identity import RuntimeIdentity
from tools.release_workflow.version_evidence import EvidenceManifest, EvidenceState

if TYPE_CHECKING:
    from collections.abc import Iterator

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.changelog_support import (
        PlanningProject,
        TransitionSources,
    )
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow.managed_files import ManagedTarget

_EXECUTION = 1
_PREFLIGHT = 2
_PLAIN = ChangelogRequest()
_ACCEPT = ChangelogRequest(accept=True)
_ASK = ChangelogRequest(interactive=True)
_TWO_RENDERS = 2
_FEATURES = '"<!-- 0 -->🚀 Features"'


def _run(context: TransitionSources, lock_facts: LockFacts, request: ChangelogRequest, *,
         starter: FakeStarter | None = None) -> ChangelogResult:
    """Run once over a fresh fake starter and recorder."""
    return run_changelog(context, request, ports(lock_facts, starter or FakeStarter(), Recorder(context.artifacts.home)))


def _watched(context: TransitionSources, changelog_ports: ChangelogPorts,
             monkeypatch: pytest.MonkeyPatch) -> tuple[ChangelogPorts, list[tuple[str, bool]]]:
    """Note each read and change of the preview record, with whether the operation lock record exists then.

    Reads are seen through `Path.read_bytes`, the store's only way to read the record; changes through the ports.
    Compare the notes before reading the record from the test, which they would note too.
    """
    seen: list[tuple[str, bool]] = []
    inner, lock, read_bytes = changelog_ports.transition, context.artifacts.home / LOCK_RECORD, Path.read_bytes

    def reading(path: Path) -> bytes:
        if path.name == RECORD_FILE:
            seen.append(("read", lock.exists()))
        return read_bytes(path)

    def replacing(target: ManagedTarget, content: bytes) -> None:
        if target.path.name == RECORD_FILE:
            seen.append(("change", lock.exists()))
        inner.replace(target, content)

    def removing(target: ManagedTarget) -> None:
        if target.path.name == RECORD_FILE:
            seen.append(("change", lock.exists()))
        inner.remove(target)

    monkeypatch.setattr(Path, "read_bytes", reading)
    return replace(changelog_ports, transition=replace(inner, replace=replacing, remove=removing)), seen


def _edit(context: TransitionSources, path: str, old: str, new: str) -> None:
    """Change one text of a project file."""
    target = context.project.root / path
    target.write_bytes(target.read_bytes().replace(old.encode(), new.encode(), 1))


def test_a_non_interactive_preview_is_remembered_under_the_lock(git_sandbox: GitSandbox, lock_facts: LockFacts,
                                                               monkeypatch: pytest.MonkeyPatch) -> None:
    """Status 1, the preview printed, the record read and written with the lock held, no project file written."""
    context = transition_context(git_sandbox, linked_project())
    before = (context.project.root / ROOT).read_bytes()
    watched, seen = _watched(context, ports(lock_facts, FakeStarter(), Recorder(context.artifacts.home)), monkeypatch)
    result = run_changelog(context, _PLAIN, watched)
    assert (result.status, result.written) == (_EXECUTION, None)
    assert result.preview is not None
    assert result.preview.startswith(f"{PREVIEW_FIRST}\n")
    assert seen == [("read", True), ("change", True)]
    assert record_bytes(context) is not None
    assert (context.project.root / ROOT).read_bytes() == before
    assert not (context.artifacts.home / LOCK_RECORD).exists()


def test_accept_after_an_unchanged_preview_writes_and_forgets_it(git_sandbox: GitSandbox, lock_facts: LockFacts,
                                                                 monkeypatch: pytest.MonkeyPatch) -> None:
    """`--accept` reads the record, writes the remembered plan, then removes the record, the lock held all along."""
    context = transition_context(git_sandbox, linked_project())
    _run(context, lock_facts, _PLAIN)
    watched, seen = _watched(context, ports(lock_facts, FakeStarter(), Recorder(context.artifacts.home)), monkeypatch)
    result = run_changelog(context, _ACCEPT, watched)
    assert result.status == 0
    assert seen == [("read", True), ("read", True), ("change", True)]
    assert record_bytes(context) is None


def test_accept_without_a_record_fails(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """No preview was remembered: status 1, saying to run once without `--accept`, nothing written."""
    context = transition_context(git_sandbox, linked_project())
    before = (context.project.root / ROOT).read_bytes()
    result = _run(context, lock_facts, _ACCEPT)
    assert (result.status, result.preview) == (_EXECUTION, None)
    assert result.diagnostics[-1].startswith("--accept found no remembered preview")
    assert (context.project.root / ROOT).read_bytes() == before


@pytest.mark.parametrize("during", [False, True], ids=["before-first-plan", "before-lock"])
def test_the_root_edited_since_the_preview_is_previewed_again(git_sandbox: GitSandbox, lock_facts: LockFacts, *,
                                                              during: bool) -> None:
    """The plan changed: status 1, the new preview remembered, then an immediate `--accept` writes it."""
    context = transition_context(git_sandbox, linked_project())
    _run(context, lock_facts, _PLAIN)
    old = record_bytes(context)

    def edit() -> None:
        _edit(context, ROOT, "- feat: share the stopwatch", "- feat: edited since the preview")

    starter = FakeStarter(before_child=edit if during else None)
    if not during:
        edit()
    result = _run(context, lock_facts, _ACCEPT, starter=starter)
    assert (result.status, result.written) == (_EXECUTION, None)
    assert result.preview is not None
    assert "its new preview is remembered" in result.diagnostics[-1]
    assert record_bytes(context) not in {None, old}
    assert _run(context, lock_facts, _ACCEPT).status == 0


def test_ranges_changed_between_the_passes_ask_for_confirmation(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """A refresh needing no confirmation meets new archive ranges under the lock: its preview, remembered."""
    context = transition_context(git_sandbox, STANDARD)
    ini = "[changelog]\nrecent-from = 0.0.24\n" + archive_ini("0.0.20", "0.0.23")

    def declare() -> None:
        (context.project.root / ".release.ini").write_text(ini, encoding="utf-8")

    result = _run(context, lock_facts, _PLAIN, starter=FakeStarter(before_child=declare))
    assert (result.status, result.written) == (_EXECUTION, None)
    assert result.preview is not None
    assert record_bytes(context) is not None


def test_contention_during_a_would_be_preview_prints_and_remembers_nothing(git_sandbox: GitSandbox,
                                                                         lock_facts: LockFacts) -> None:
    """Another operation holds the project: status 1, no preview, no record."""
    context = transition_context(git_sandbox, linked_project())
    held = OperationLock(prepare_artifacts(context.artifacts, context.git), probe=lock_facts.probe).acquire()
    with pytest.raises(TransitionError) as caught:
        _run(context, lock_facts, _PLAIN)
    held.release()
    assert caught.value.exit_code == _EXECUTION
    assert record_bytes(context) is None


def test_a_fresh_checkouts_preview_creates_only_the_ignore_file_and_the_record(git_sandbox: GitSandbox,
                                                                             lock_facts: LockFacts) -> None:
    """The home did not exist: the preview prepares it, and leaves its `*` ignore file and the record only."""
    context = transition_context(git_sandbox, linked_project())
    assert not context.artifacts.home.exists()
    _run(context, lock_facts, _PLAIN)
    assert sorted(path.name for path in context.artifacts.home.iterdir()) == [".gitignore", RECORD_FILE]


def test_two_flows_accept_the_last_preview(git_sandbox: GitSandbox, lock_facts: LockFacts,
                                           monkeypatch: pytest.MonkeyPatch) -> None:
    """A second flow's preview replaces the first one's: `--accept` writes the files as the last preview showed them.

    On the recorder's fixed clock both records have the same time: the second flow's replan under the lock settles
    it, the record still read and changed with the lock held.
    """
    context = transition_context(git_sandbox, linked_project())
    _run(context, lock_facts, _PLAIN)
    first = record_bytes(context)
    _edit(context, "version.txt", "Transition notes.", "Second flow notes.")
    watched, seen = _watched(context, ports(lock_facts, FakeStarter(), Recorder(context.artifacts.home)), monkeypatch)
    assert run_changelog(context, _PLAIN, watched).preview is not None
    assert seen == [("read", True), ("change", True)]
    assert record_bytes(context) != first
    assert _run(context, lock_facts, _ACCEPT).status == 0
    assert b"Second flow notes." in (context.project.root / ROOT).read_bytes()


def _clocked(changelog_ports: ChangelogPorts, ticks: Iterator[int] | None) -> ChangelogPorts:
    """Keep the recorder's fixed clock, or give the ports one a second later at each reading, the ticks shared."""
    if ticks is None:
        return changelog_ports
    return replace(changelog_ports, transition=replace(changelog_ports.transition,
                                                       clock=lambda: FIXED_NOW + timedelta(seconds=next(ticks))))


@pytest.mark.parametrize("ticking", [True, False], ids=["ticking-clock", "fixed-clock"])
def test_a_newer_preview_remembered_meanwhile_keeps_its_place(git_sandbox: GitSandbox, lock_facts: LockFacts, *,
                                                              ticking: bool) -> None:
    """A reads its plan; B edits the notes and remembers its preview; A resumes: B's stays, A returns no preview.

    On the fixed clock both runs read the same time: A's replan under the lock reads B's notes, so B's record is the
    current one and stays. B's record is captured inside B, before A resumes.
    """
    context = transition_context(git_sandbox, linked_project())
    home, ticks = context.artifacts.home, count() if ticking else None
    second: list[tuple[ChangelogResult, bytes | None]] = []

    def second_flow() -> None:
        if not second:
            _edit(context, "version.txt", "Transition notes.", "Second flow notes.")
            result = run_changelog(context, _PLAIN, _clocked(ports(lock_facts, FakeStarter(), Recorder(home)), ticks))
            second.append((result, record_bytes(context)))

    first = run_changelog(context, _PLAIN,
                          _clocked(ports(lock_facts, FakeStarter(before_child=second_flow), Recorder(home)), ticks))
    (result_b, record_b), = second
    assert (result_b.status, result_b.preview is not None, record_b is not None) == (_EXECUTION, True, True)
    assert (first.status, first.preview, first.written) == (_EXECUTION, None, None)
    assert first.diagnostics[-1].startswith("another run remembered its preview meanwhile, and this one is not of the")
    assert record_bytes(context) == record_b
    assert _run(context, lock_facts, _ACCEPT).status == 0
    assert b"Second flow notes." in (context.project.root / ROOT).read_bytes()


def test_an_older_preview_remembered_first_gives_way_to_the_current_one(git_sandbox: GitSandbox,
                                                                        lock_facts: LockFacts) -> None:
    """The other order on the fixed clock: A remembers its preview first, then B, which read the edited notes, does.

    B's replan under the lock reads its own notes, so B's record replaces A's of the same time, B returns its
    preview and an immediate `--accept` writes it. A runs inside B's first render with the notes edit undone, and B
    resumes with it redone: on the fixed clock the order of the two reads cannot be told apart.
    """
    context = transition_context(git_sandbox, linked_project())
    home = context.artifacts.home
    older: list[tuple[ChangelogResult, bytes | None]] = []

    def older_flow() -> None:
        if not older:
            _edit(context, "version.txt", "Second flow notes.", "Transition notes.")
            result = run_changelog(context, _PLAIN, ports(lock_facts, FakeStarter(), Recorder(home)))
            older.append((result, record_bytes(context)))
            _edit(context, "version.txt", "Transition notes.", "Second flow notes.")

    _edit(context, "version.txt", "Transition notes.", "Second flow notes.")
    newer = run_changelog(context, _PLAIN, ports(lock_facts, FakeStarter(before_child=older_flow), Recorder(home)))
    (result_a, record_a), = older
    assert (result_a.status, result_a.preview is not None, record_a is not None) == (_EXECUTION, True, True)
    assert (newer.status, newer.preview is not None, newer.written) == (_EXECUTION, True, None)
    assert record_bytes(context) not in {None, record_a}
    assert _run(context, lock_facts, _ACCEPT).status == 0
    assert b"Second flow notes." in (context.project.root / ROOT).read_bytes()


def test_a_later_dated_record_of_another_plan_is_kept(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """A record made after this run's read holds another plan: it stays, and this run returns no preview."""
    context = transition_context(git_sandbox, linked_project())
    later = remembered(context, FIXED_NOW + timedelta(days=1))
    result = _run(context, lock_facts, _PLAIN)
    assert (result.status, result.preview, record_bytes(context)) == (_EXECUTION, None, later)


def test_a_check_failure_between_a_preview_and_accept_keeps_the_record(git_sandbox: GitSandbox,
                                                                      lock_facts: LockFacts) -> None:
    """The header is gone before `--accept`: status 2 with its cause, the preview still remembered."""
    context = transition_context(git_sandbox, linked_project())
    _run(context, lock_facts, _PLAIN)
    remembered = record_bytes(context)
    (context.project.root / HEADER_FILE).unlink()
    with pytest.raises(ChangelogError) as caught:
        _run(context, lock_facts, _ACCEPT)
    assert caught.value.exit_code == _PREFLIGHT
    assert record_bytes(context) == remembered


@pytest.mark.parametrize("answer", [True, False], ids=["yes", "no"])
def test_the_prompt_is_shown_with_no_lock_held(git_sandbox: GitSandbox, lock_facts: LockFacts, *, answer: bool) -> None:
    """The preview is shown and asked with no lock; a yes writes, a no writes nothing with status 1."""
    context = transition_context(git_sandbox, linked_project(), non_interactive=False)
    prompt = Prompt(answer, context.artifacts.home)
    result = run_changelog(context, _ASK, ports(lock_facts, FakeStarter(), Recorder(context.artifacts.home), confirm=prompt))
    assert (prompt.locked, prompt.previews[0].startswith(PREVIEW_FIRST)) == ([False], True)
    assert result.status == (0 if answer else _EXECUTION)
    assert (result.written is not None) == answer
    assert record_bytes(context) is None


def test_a_yes_then_a_change_before_the_lock_stops(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """The root changes after the yes: status 1, the new preview shown, nothing written or remembered."""
    context = transition_context(git_sandbox, linked_project(), non_interactive=False)
    before = (context.project.root / ROOT).read_bytes()

    def change() -> None:
        _edit(context, ROOT, "- feat: share the stopwatch", "- feat: changed after the yes")

    prompt = Prompt(answer=True, home=context.artifacts.home, change=change)
    result = run_changelog(context, _ASK, ports(lock_facts, FakeStarter(), Recorder(context.artifacts.home), confirm=prompt))
    assert (result.status, result.written) == (_EXECUTION, None)
    assert result.preview is not None
    assert result.diagnostics[-1].endswith("run changelog again to confirm it")
    assert record_bytes(context) is None
    assert (context.project.root / ROOT).read_bytes() != before


def test_an_interactive_replan_newly_needing_confirmation_asks_for_a_new_run(git_sandbox: GitSandbox,
                                                                           lock_facts: LockFacts) -> None:
    """The first plan needed no prompt, the locked one needs it: status 1, its preview, no record and no `--accept` advice."""
    context = transition_context(git_sandbox, STANDARD, non_interactive=False)
    ini = "[changelog]\nrecent-from = 0.0.24\n" + archive_ini("0.0.20", "0.0.23")

    def declare() -> None:
        (context.project.root / ".release.ini").write_text(ini, encoding="utf-8")

    changelog_ports = ports(lock_facts, FakeStarter(before_child=declare), Recorder(context.artifacts.home), confirm=never)
    result = run_changelog(context, _ASK, changelog_ports)
    assert (result.status, result.written, result.preview is not None) == (_EXECUTION, None, True)
    assert result.diagnostics[-1].endswith("nothing is written or remembered; run changelog again to confirm it")
    assert ("--accept" in result.diagnostics[-1], record_bytes(context)) == (False, None)


@pytest.mark.usefixtures("read_only_git")
def test_redirected_stdin_never_prompts(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Standard input no console, no `--non-interactive`: the real invocation policy forbids the prompt; the preview is remembered.

    The invocation context comes from `create_context(stdin_console=False)`; the run keeps the scenario's Git, whose
    history the read-only probe does not model, with that context's input policy.
    """
    sources = transition_context(git_sandbox, linked_project(), non_interactive=False)
    real = invocation.create_context(
        invocation.InvocationRequest(project_root=str(sources.project.root)),
        runtime=RuntimeIdentity(git_sandbox.home, "venvs/prepared"), entry_kind="explicit-native",
        original_argv=("changelog",), original_cwd=sources.project.root, environment=dict(git_sandbox.environment),
        stdin_console=False)
    context = replace(sources, non_interactive=real.non_interactive)
    result = run_changelog(context, _ASK, ports(lock_facts, FakeStarter(), Recorder(context.artifacts.home), confirm=never))
    assert (real.non_interactive, result.status, result.preview is not None) == (True, _EXECUTION, True)
    assert record_bytes(context) is not None


def _writing(name: str) -> bytes:
    """Return a `writing` manifest of the changelog or the version domain."""
    if name == CHANGELOG_EVIDENCE:
        return changelog_manifest()
    return EvidenceManifest("standalone", "0.14.0", EvidenceState.WRITING, "2026-11-09T12:00:00+01:00", ()).encode()


@pytest.mark.parametrize("name", [CHANGELOG_EVIDENCE, EVIDENCE_NAME], ids=["changelog", "version"])
@pytest.mark.parametrize("project", [linked_project(), replace(STANDARD, files={ROOT: STANDARD.files[ROOT]})],
                         ids=["preview", "check-failure"])
def test_leftover_evidence_replaces_an_early_outcome(git_sandbox: GitSandbox, lock_facts: LockFacts, name: str,
                                                     project: PlanningProject) -> None:
    """Unfinished evidence of either domain turns a preview or a check failure into its status 2 diagnostic."""
    context = transition_context(git_sandbox, project)
    declare_evidence(context.artifacts.home, name, _writing(name))
    with pytest.raises(TransitionError) as caught:
        _run(context, lock_facts, _PLAIN)
    assert caught.value.exit_code == _PREFLIGHT
    assert name in str(caught.value)
    assert record_bytes(context) is None


def _configured(git_sandbox: GitSandbox, lock_facts: LockFacts) -> TransitionSources:
    """A split project with its own copy of the default `cliff.toml`, previewed and remembered."""
    context = transition_context(git_sandbox, linked_project())
    (context.project.root / PROJECT_NAME).write_bytes(DEFAULT_CONFIG.read_bytes())
    _run(context, lock_facts, _PLAIN)
    return context


def test_renamed_group_between_passes_stops(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """The first child reads the captured copy; the locked pass renders with the new bytes and stops the plan."""
    context = _configured(git_sandbox, lock_facts)
    old = DEFAULT_CONFIG.read_bytes()

    def rename() -> None:
        _edit(context, PROJECT_NAME, _FEATURES, '"<!-- 0 -->🚀 New Features"')

    starter = FakeStarter(runs=[Run(output("### Features", "- one")), Run(output("### New Features", "- one"))], before_child=rename)
    result = _run(context, lock_facts, _ACCEPT, starter=starter)
    assert starter.configs[0] == old
    assert starter.configs[1] == (context.project.root / PROJECT_NAME).read_bytes() != old
    assert (result.status, result.written) == (_EXECUTION, None)
    assert result.preview is not None
    assert decode_record(record_bytes(context) or b"").digest != ""
    assert b"New Features" not in (context.project.root / ROOT).read_bytes()


def test_comment_edit_between_passes_keeps_confirmation(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """A comment changes the configuration bytes: the locked pass renders again, the plan and digest match, it is written."""
    context = transition_context(git_sandbox, linked_project())
    (context.project.root / PROJECT_NAME).write_bytes(DEFAULT_CONFIG.read_bytes())
    _run(context, lock_facts, _PLAIN)
    edited = False

    def comment() -> None:
        nonlocal edited
        if not edited:
            target = context.project.root / PROJECT_NAME
            target.write_bytes(target.read_bytes() + b"# a comment added between the passes\n")
            edited = True

    starter = FakeStarter(before_child=comment)
    result = _run(context, lock_facts, _ACCEPT, starter=starter)
    assert len(starter.requests) == _TWO_RENDERS
    assert starter.configs[1] != starter.configs[0]
    assert result.status == 0
    assert record_bytes(context) is None


# eof
