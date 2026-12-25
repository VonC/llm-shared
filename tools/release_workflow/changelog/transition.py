"""The confirmed changelog transition behind `changelog`, and item 5's four entry points.

Step 11 of v0.14.0 changelog-management (design "Planning, locking and the
confirmed plan", "Recovery evidence, ordered writes and restoration", "Reuse
by item 5's release lifecycle" and "Commands, operation tokens and options";
design decisions Q01, Q24, Q25, Q30 and Q31; plan decision Q12). Nothing here
prints: `run_changelog` returns the data and messages Step 13 renders, and
raises the module errors, each carrying its public status, as `versions set`
does.

- First pass, with no lock: the inputs are read, git-cliff is provisioned
  once (the preflight), the project `cliff.toml` or the default is validated
  for its pin and copied privately, and Step 10 plans over a renderer whose
  cache serves both passes.
- A status 2 failure of that pass, a non-interactive preview and an
  interactive prompt first take the operation lock briefly to look for
  leftover evidence of either domain, when the artifact home exists:
  unfinished or unreadable evidence replaces the outcome with its status 2
  diagnostic, another operation's lock with contention, status 1; completed
  standalone residue removed meanwhile is named once, in the outcome's
  notices or in the notes of the failure. A non-interactive preview prepares
  the home, remembers its digest under that lock with the time its read
  began, then returns the preview with status 1; a record from another
  run's later read keeps its place, and one of another plan from an equal
  clock reading is settled by a replan from a fresh read under that lock,
  the record of the plan the project inputs give now staying. When the
  record kept holds another plan, this run's preview is neither remembered
  nor returned. The record is read and changed only under the lock. The prompt
  runs after the lock is released, through the `confirm` port, which shows
  the preview; residue removed before it, or by the locked pass, is named in
  the notes of a later failure.
- Every run then prepares the home and takes the lock, an empty plan
  included, so another operation's lock is status 1, never `unchanged`. It
  removes completed standalone residue with a notice, stops on any other
  evidence, and plans again from a fresh read: `.release.ini` read again,
  `cliff.toml` validated and copied again, the renderer rebound to that copy
  and reusing every render whose inputs are unchanged. A confirmed plan, by
  an interactive yes or by `--accept` against the remembered preview, is
  written only when the second plan has its digest; otherwise status 1 with
  the new preview, which an `--accept` run remembers. A plan that needed no
  confirmation is written as it is, unless it now needs one (status 1, its
  preview, remembered when no prompt is possible, else to confirm in a new
  run); once it is applied or unchanged the record is removed, since it can
  no longer match, and a failed write leaves it. `--accept` without a record
  fails, saying to preview first; on a run with nothing to confirm it is a
  notice.
- The writes go through the shared managed transition in the design's order:
  created archives, replaced archives, the root, the rules file, the
  provenance record, deleted archives, each class in byte order of its
  paths; a missing folder of a file to create, such as `docs/` for a first
  record, is created first through the managed boundary and stays after a
  restoration. After the completion boundary, the record of the applied
  digest is removed; a removal failure keeps the written plan with status 1
  and names the record that remains. The evidence is labelled with the
  plan's target.
- Item 5: `plan_release_changelog` plans at release with the captured date
  (the released heading, its baseline, the set checked at release), refuses
  any version but the one `version.txt` prepares before rendering, and fails
  on a pending repartition with the preview; `apply_release_changelog`
  verifies the supplied held lock, never takes or releases it, owns the
  evidence by the transaction, labels it with the plan's target, keeps it
  and returns the restore handle; `validate_curated_release` and
  `release_rules` only read.

Step 13 (design acceptance rows on discovered configurations): each pass's
plan opens its notices with the chosen configuration's, naming every file or
manifest table git-cliff would discover and the engine does not read.

Step 6 of v0.14.0 build-release-lifecycle: every standalone hold of the lock
first admits the writer, so a pending release or snapshot is status 2; the kept
evidence of a finished transaction stops no run.
"""

from __future__ import annotations

import contextlib
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, Protocol

from tools.release_workflow.artifacts import prepare_artifacts
from tools.release_workflow.changelog import curated, legacy_rules
from tools.release_workflow.changelog.cliff_config import (
    private_copy,
    select_and_validate,
)
from tools.release_workflow.changelog.inputs import PlanningContext, read_inputs
from tools.release_workflow.changelog.placement import ROOT
from tools.release_workflow.changelog.planning import (
    ChangelogPlan,
    ChangelogRequest,
    WriteAction,
    plan_digest,
    plan_generated,
    preview_text,
)
from tools.release_workflow.changelog.preview_record import (
    RECORD_FILE,
    PreviewRecord,
    read_record,
    remove_record,
    write_record,
)
from tools.release_workflow.changelog.provenance import RECORD
from tools.release_workflow.changelog.render import RenderedList, Renderer, RenderKey
from tools.release_workflow.changelog.rules import RULES_FILE
from tools.release_workflow.changelog.settings import settings_from
from tools.release_workflow.changelog.text import ChangelogError
from tools.release_workflow.lifecycle.admission import admit_writer, finished_owners
from tools.release_workflow.managed_evidence import (
    CHANGELOG_DOMAIN,
    STANDALONE,
    FileAction,
)
from tools.release_workflow.managed_files import authorize_write, prepare_directory
from tools.release_workflow.managed_transition import (
    DEFAULT_PORTS,
    LifecycleOwnership,
    ManagedDomain,
    ManagedResult,
    PlannedWrite,
    TransitionCall,
    TransitionError,
    TransitionPorts,
    apply_writes,
    check_leftover,
)
from tools.release_workflow.operation_lock import OperationLockError

if TYPE_CHECKING:
    from collections.abc import Callable, Generator
    from datetime import datetime
    from pathlib import Path

    from tools.release_workflow.artifacts import ArtifactDeclaration, PreparedArtifacts
    from tools.release_workflow.changelog.curated import CuratedReport
    from tools.release_workflow.changelog.legacy_rules import RulesSource
    from tools.release_workflow.changelog.render import GitCliffStarter
    from tools.release_workflow.git_cliff.invocation import GitCliffInvocation
    from tools.release_workflow.managed_transition import TransitionLock
    from tools.release_workflow.sources.model import FileView, VersionToken

_DOMAIN = ManagedDomain(CHANGELOG_DOMAIN, restored="every written changelog file was restored and verified ({count} files); "
                        "the changelog is unchanged", applied="the changelog is written")
_ORDER = {WriteAction.CREATE: 0, WriteAction.REPLACE: 1, WriteAction.DELETE: 5}
_CLASSES = {ROOT: 2, RULES_FILE: 3, RECORD: 4}
_PREVIEWED = ("confirmation needed: nothing is written; run changelog again with --accept to write this preview, or run "
              "it in a console to confirm it")
_DECLINED = "the preview was declined: nothing is written"
_NO_RECORD = ("--accept found no remembered preview: nothing is written; run changelog once without --accept to see what "
              "would change")
_CHANGED = "the changelog files changed since the preview: nothing is written"
_IGNORED = "--accept is ignored: this run needs no confirmation"
_SUPERSEDED = ("another run remembered its preview meanwhile, and this one is not of the current changelog files: nothing "
               "is written and this preview is not remembered; run changelog again to see the current preview")
_RECONFIRM = ("the changelog files changed since the first plan, which needed no confirmation, and the new plan needs it: "
              "nothing is written or remembered; run changelog again to confirm it")
_UNRELEASED = "releasing the operation lock failed and its record remains until this process ends"
_PENDING = ("a release cannot apply a pending repartition: run changelog first and accept its preview, then release again; "
            "the pending preview follows")


class ChangelogContext(PlanningContext, Protocol):
    """What a run needs from an invocation: planning's project, configuration and Git, the artifact home, the input policy."""

    @property
    def artifacts(self) -> ArtifactDeclaration:
        """Return the declared artifact home."""
        ...

    @property
    def non_interactive(self) -> bool:
        """Tell whether no prompt may be shown: `--non-interactive`, or standard input that is not a console."""
        ...


@dataclass(frozen=True)
class ChangelogPorts:
    """The side effects of a run: the git-cliff starter, the prompt that shows a preview, and the transition's ports."""

    starter: GitCliffStarter
    confirm: Callable[[str], bool]
    transition: TransitionPorts = DEFAULT_PORTS


@dataclass(frozen=True)
class ChangelogResult:
    """A run's end: its status, the plan in place (written or unchanged), the preview to print, notices and diagnostics."""

    status: int
    written: ChangelogPlan | None = None
    preview: str | None = None
    notices: tuple[str, ...] = ()
    diagnostics: tuple[str, ...] = ()


@dataclass(frozen=True)
class _Planned:
    """One pass's plan and the time its read began: a preview of it is remembered with that time."""

    plan: ChangelogPlan
    read_at: datetime


@dataclass
class _Passes:
    """What both passes share: the starter, the preflight's pin, the render cache and the latest renderer."""

    starter: GitCliffStarter
    preflight: GitCliffInvocation
    cache: dict[RenderKey, RenderedList] = field(default_factory=dict[RenderKey, RenderedList])
    renderer: Renderer | None = None

    def plan(self, context: ChangelogContext, request: ChangelogRequest, *, fresh: bool,
             clock: Callable[[], datetime]) -> _Planned:
        """Plan one pass: read the inputs, validate and copy `cliff.toml`, render through a renderer sharing the cache."""
        read_at = clock()
        inputs = read_inputs(context, fresh_settings=fresh)
        config = select_and_validate(context.project.root, pin=self.preflight.version)
        with private_copy(config) as copy:
            self.renderer = (Renderer(self.starter, self.preflight, copy, self.cache, root=context.project.root, config=config)
                             if self.renderer is None else self.renderer.rebound(copy, config))
            plan = plan_generated(inputs, request, self.renderer)
            return _Planned(replace(plan, notices=(*config.notices, *plan.notices)), read_at)

    def close(self) -> None:
        """Release a preflight invocation no render used."""
        if self.renderer is None:
            self.preflight.close()
        else:
            self.renderer.close()


@dataclass(frozen=True)
class _Run:
    """One standalone run: its context, request, ports and passes."""

    context: ChangelogContext
    request: ChangelogRequest
    ports: ChangelogPorts
    passes: _Passes

    @property
    def no_prompt(self) -> bool:
        """Tell whether the run may not prompt, so a preview is remembered for `--accept` instead."""
        return self.context.non_interactive or not self.request.interactive

    def current_digest(self) -> str:
        """Plan again from a fresh read, under the held lock, and return the digest of the plan the inputs give now."""
        return plan_digest(self.passes.plan(self.context, self.request, fresh=True, clock=self.ports.transition.clock).plan)


def run_changelog(context: ChangelogContext, request: ChangelogRequest, ports: ChangelogPorts) -> ChangelogResult:
    """Run one generated `changelog`: plan, confirm when needed, lock, plan again and write the confirmed plan.

    Raises:
        ChangelogError: A check, a refusal or a render failed, with its status.
        TransitionError: Leftover evidence (2), or another operation holds the lock (1).
        ValueError: Another failure of the inputs, the configuration, the selector or git-cliff's provisioning,
            with its `exit_code`.
    """
    passes: _Passes | None = None
    try:
        try:
            passes = _Passes(ports.starter, ports.starter())
            first = passes.plan(context, request, fresh=False, clock=ports.transition.clock)
        except ValueError as exc:
            if getattr(exc, "exit_code", 1) == 2:  # noqa: PLR2004 - a check failure, the status the design names
                with _noting(_reconcile(context, ports)):
                    raise
            raise
        return _decide(_Run(context, request, ports, passes), first)
    finally:
        if passes is not None:
            passes.close()


def _decide(run: _Run, first: _Planned) -> ChangelogResult:
    """Preview, prompt or go to the lock, from the first plan and the input policy."""
    plan = first.plan
    if not plan.needs_confirmation:
        result = _locked(run, confirmed=None, accept=False)
        return _with_notices(result, (_IGNORED,)) if run.request.accept else result
    if run.request.accept:
        return _locked(run, confirmed=None, accept=True)
    if run.no_prompt:
        prepared = prepare_artifacts(run.context.artifacts, run.context.git)
        with _held(run.context, prepared, run.ports) as removed, _noting(removed):
            result = _previewed(run, prepared, first, _PREVIEWED)
        return _with_notices(result, removed, first=True)
    removed = _reconcile(run.context, run.ports)
    with _noting(removed):
        if not run.ports.confirm(preview_text(plan)):
            return ChangelogResult(1, notices=(*removed, *plan.notices), diagnostics=(_DECLINED,))
        return _with_notices(_locked(run, confirmed=plan_digest(plan), accept=False), removed, first=True)


@contextmanager
def _noting(removed: tuple[str, ...]) -> Generator[None]:
    """Name the residue removed earlier on any failure raised inside, as its notes, so the outcome keeps it once."""
    try:
        yield
    except BaseException as exc:
        for notice in removed:
            exc.add_note(notice)
        raise


def _previewed(run: _Run, prepared: PreparedArtifacts, planned: _Planned, diagnostic: str) -> ChangelogResult:
    """Remember the preview under the held lock with the time its read began, then return it with status 1.

    A record another run wrote with a later read keeps its place. One of another plan with the same clock reading
    is settled by a replan from a fresh read under this lock: the record of the plan the project inputs give now
    stays. When the record kept holds another plan, this run's preview is not remembered, so it is not returned
    either.
    """
    plan = planned.plan
    digest = plan_digest(plan)
    kept = write_record(prepared, PreviewRecord(digest, planned.read_at), replace=run.ports.transition.replace,
                        current_digest=run.current_digest)
    if kept.digest != digest:
        return ChangelogResult(1, notices=plan.notices, diagnostics=(_SUPERSEDED,))
    return ChangelogResult(1, preview=preview_text(plan), notices=plan.notices, diagnostics=(diagnostic,))


def _reconcile(context: ChangelogContext, ports: ChangelogPorts) -> tuple[str, ...]:
    """When the home exists, hold the lock briefly: leftover evidence or another operation's lock replace the outcome.

    Returns:
        The notices of the completed standalone residue removed meanwhile.
    """
    if not context.artifacts.home.exists():
        return ()
    with _held(context, prepare_artifacts(context.artifacts, context.git), ports) as removed:
        return removed


@contextmanager
def _held(context: ChangelogContext, prepared: PreparedArtifacts, ports: ChangelogPorts) -> Generator[tuple[str, ...]]:
    """Hold the lock briefly, stop on leftover evidence first and yield the residue notices; a failed release keeps an error."""
    lock = _acquire(prepared, ports.transition)
    try:
        yield _admitted(context, lock, ports.transition)
    except BaseException:
        with contextlib.suppress(OperationLockError):
            lock.release()
        raise
    try:
        lock.release()
    except OperationLockError as exc:
        msg = f"{_UNRELEASED}: {exc}"
        raise TransitionError(msg, exit_code=1) from exc


def _admitted(context: ChangelogContext, lock: TransitionLock, ports: TransitionPorts) -> tuple[str, ...]:
    """Stop on a pending transaction, then on leftover evidence; return the residue notices."""
    return check_leftover(context.artifacts, STANDALONE, ports, finished=admit_writer(context, lock, probe=ports.probe))


def _acquire(prepared: PreparedArtifacts, ports: TransitionPorts) -> TransitionLock:
    """Take the operation lock; another operation's lock is status 1."""
    try:
        return ports.lock_factory(prepared, probe=ports.probe).acquire()
    except OperationLockError as exc:
        msg = f"another operation holds this project, so nothing is written or remembered: {exc}"
        raise TransitionError(msg, exit_code=1) from exc


def _locked(run: _Run, *, confirmed: str | None, accept: bool) -> ChangelogResult:
    """Prepare the home, take the lock for every run, check evidence, plan again, then write, refuse or preview."""
    prepared = prepare_artifacts(run.context.artifacts, run.context.git)
    lock = _acquire(prepared, run.ports.transition)
    try:
        notices = _admitted(run.context, lock, run.ports.transition)
        with _noting(notices):
            result = _with_notices(_under_lock(run, prepared, confirmed, accept=accept), notices, first=True)
    except BaseException:
        with contextlib.suppress(OperationLockError):
            lock.release()
        raise
    try:
        lock.release()
    except OperationLockError as exc:
        problem = f"{_UNRELEASED}: {exc}"
        if result.written is not None and not result.written.writes:
            msg = f"the changelog is unchanged; {problem}"
            with _noting(notices):
                raise TransitionError(msg, exit_code=1) from exc
        prefix = "the changelog is written; " if result.status == 0 else ""
        return ChangelogResult(max(result.status, 1), result.written, result.preview, result.notices,
                               (*result.diagnostics, prefix + problem))
    return result


def _under_lock(run: _Run, prepared: PreparedArtifacts, confirmed: str | None, *, accept: bool) -> ChangelogResult:
    """Read the remembered digest for `--accept`, plan again, and write only a plan with the confirmed digest."""
    if accept:
        record = read_record(prepared)
        if record is None:
            return ChangelogResult(1, diagnostics=(_NO_RECORD,))
        confirmed = record.digest
    second = run.passes.plan(run.context, run.request, fresh=True, clock=run.ports.transition.clock)
    if confirmed is None:
        return _unconfirmed(run, prepared, second)
    plan = second.plan
    if plan_digest(plan) == confirmed:
        return _write(run.context, prepared, plan, confirmed, run.ports.transition)
    if accept:
        return _previewed(run, prepared, second,
                          f"{_CHANGED}; its new preview is remembered: run with --accept to write it")
    return ChangelogResult(1, preview=preview_text(plan), notices=plan.notices,
                           diagnostics=(f"{_CHANGED}; run changelog again to confirm it",))


def _unconfirmed(run: _Run, prepared: PreparedArtifacts, second: _Planned) -> ChangelogResult:
    """Write a plan that needs no confirmation, then forget the record; one that now needs it is previewed instead."""
    plan = second.plan
    if plan.needs_confirmation:
        if run.no_prompt:
            return _previewed(run, prepared, second, _PREVIEWED)
        return ChangelogResult(1, preview=preview_text(plan), notices=plan.notices, diagnostics=(_RECONFIRM,))
    if not plan.writes:
        return _forget(prepared, None, run.ports.transition, ChangelogResult(0, written=plan, notices=plan.notices))
    return _write(run.context, prepared, plan, None, run.ports.transition)


def _write(context: PlanningContext, prepared: PreparedArtifacts, plan: ChangelogPlan, confirmed: str | None,
           ports: TransitionPorts) -> ChangelogResult:
    """Apply the plan through the shared transition; once it is applied, forget the confirmed preview, or any record."""
    writes = _with_folders(prepared, ordered_writes(context.project.root, plan))
    managed = apply_writes(TransitionCall(prepared, _DOMAIN, STANDALONE, str(plan.target), ports), writes, verify=_no_check)
    if not managed.outcome.applied:
        return ChangelogResult(managed.status, notices=plan.notices, diagnostics=managed.diagnostics)
    return _forget(prepared, confirmed, ports,
                   ChangelogResult(managed.status, plan, notices=plan.notices, diagnostics=managed.diagnostics))


def _forget(prepared: PreparedArtifacts, digest: str | None, ports: TransitionPorts, result: ChangelogResult) -> ChangelogResult:
    """Remove the record of `digest`, or any record for `None`, after an applied or unchanged plan.

    A removal failure keeps that outcome and its diagnostics, with status 1 and the path of the record that remains.
    """
    try:
        remove_record(prepared, digest=digest, remove=ports.remove)
    except (OSError, ValueError) as exc:
        state = "written" if result.written is not None and result.written.writes else "unchanged"
        problem = (f"the changelog is {state}, but its preview record {prepared.home / RECORD_FILE} remains: removing it "
                   f"failed: {exc}")
        return ChangelogResult(max(result.status, 1), result.written, result.preview, result.notices,
                               (*result.diagnostics, problem))
    return result


def ordered_writes(root: Path, plan: ChangelogPlan) -> tuple[PlannedWrite, ...]:
    """Order the plan's writes as the design does: created, then replaced archives, root, rules, record, deleted archives."""
    ranked = sorted(plan.writes, key=lambda write: _CLASSES.get(write.path, _ORDER[write.action]))
    return tuple(PlannedWrite(root / write.path, FileAction(write.action.value), write.captured, write.new) for write in ranked)


def _with_folders(prepared: PreparedArtifacts, writes: tuple[PlannedWrite, ...]) -> tuple[PlannedWrite, ...]:
    """Create the missing folders of the files to create, such as `docs/` for a first record; a restoration keeps them."""
    for folder in dict.fromkeys(write.path.parent for write in writes if write.action is FileAction.CREATE):
        if not folder.is_dir():
            prepare_directory(authorize_write(prepared.project, folder))
    return writes


def _no_check(view: FileView) -> None:
    """Accept the read-back: every path was compared with its planned bytes or absence."""
    del view


def _with_notices(result: ChangelogResult, notices: tuple[str, ...], *, first: bool = False) -> ChangelogResult:
    """Add notices to a result, before or after its own."""
    merged = (*notices, *result.notices) if first else (*result.notices, *notices)
    return ChangelogResult(result.status, result.written, result.preview, merged, result.diagnostics)


def plan_release_changelog(context: ChangelogContext, *, version: VersionToken, release_date: str,
                           ports: ChangelogPorts) -> ChangelogPlan:
    """Plan the changelog of item 5's release: the released heading with the captured date, never a prompt.

    The plan's `target` is `version`: any other version, a release HEAD reaches included, fails before any render.

    Raises:
        ChangelogError: Status 2: `version` is not the one `version.txt` prepares, a check failed, or a repartition is
            pending, with its preview.
    """
    passes = _Passes(ports.starter, ports.starter())
    try:
        request = ChangelogRequest(version=version, release_date=release_date)
        plan = passes.plan(context, request, fresh=False, clock=ports.transition.clock).plan
    finally:
        passes.close()
    if plan.needs_confirmation:
        msg = f"{_PENDING}:\n{preview_text(plan)}"
        raise ChangelogError(msg)
    return plan


def apply_release_changelog(context: ChangelogContext, plan: ChangelogPlan, *, lifecycle: LifecycleOwnership,
                            ports: TransitionPorts = DEFAULT_PORTS) -> ManagedResult:
    """Apply item 5's planned changelog under its held lock: verified, never taken or released; the evidence kept.

    The evidence is labelled with the plan's own target, so it names the version the plan was made for.

    Raises:
        TransitionError: The transaction has no own identity (2), the lock is not held for this project (1), or
            leftover evidence stops the write (2).
    """
    if not lifecycle.transaction or lifecycle.transaction == STANDALONE:
        msg = f"a lifecycle transaction needs its own identity, not {lifecycle.transaction!r}"
        raise TransitionError(msg, exit_code=2)
    try:
        prepared = lifecycle.lock.verify_held(context.artifacts)
    except OperationLockError as exc:
        msg = f"the lifecycle lock cannot be used for this project: {exc}"
        raise TransitionError(msg, exit_code=1) from exc
    warnings = check_leftover(context.artifacts, lifecycle.transaction, ports, finished=finished_owners(context))
    managed = apply_writes(TransitionCall(prepared, _DOMAIN, lifecycle.transaction, str(plan.target), ports),
                           _with_folders(prepared, ordered_writes(context.project.root, plan)), verify=_no_check)
    return ManagedResult(managed.outcome, (*warnings, *managed.diagnostics), managed.restore)


def validate_curated_release(context: PlanningContext, version: VersionToken) -> CuratedReport:
    """Validate a curated changelog for item 5's release of `version`, read-only."""
    inputs = curated.read_inputs(context.project.root, settings_from(context.configuration.sections), context.git)
    return curated.validate(inputs, release_version=version)


def release_rules(context: PlanningContext) -> RulesSource:
    """Read the rules a release applies, read-only: the transition reader of the rules files."""
    return legacy_rules.release_rules(context.project.root)


# eof
