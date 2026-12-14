"""The `changelog` command through `cli.main`: its output contract and its public statuses.

Step 13 of v0.14.0 changelog-management (design "Output contract of the
changelog commands" and "Public statuses of the changelog commands"). Each
case runs the shipped `changelog` handler through `changelog_command_support`,
with its git-cliff starter, prompt and transition ports replaced:

- A writing run prints `replaced`, `created` and `deleted` records with
  root-relative paths in write order, then one `rendered` record per range;
  the next run prints `unchanged`. Notices and diagnostics go to stderr.
- A non-interactive run that needs confirmation prints the whole preview on
  stdout, from its first line to its last, with status 1; `--accept` on a
  run with nothing to confirm is a notice.
- Curated mode prints `valid sections=<n>`, looks up one section with LF
  endings, takes `--accept` as a notice and refuses `--commit-list-lines`.
- Statuses: 2 for a check failure and 1 for a git-cliff failure or lock
  contention, both with nothing on stdout; 3 for an incomplete restoration.
- `console_confirm` shows the preview and its question on stderr and
  confirms only on `y` or `yes`; `production_starter` binds the project's
  pin, the caller's budget and this checkout's cache; the shipped handler,
  with no seam replaced, runs the production starter, prompt and ports.
- Code review round 1: the curated lookup keeps a lone carriage return and
  opens no declared archive its search does not need, even an unreadable
  one; the production starter resolves its pin and budget at its first call,
  once, so a refused budget gives way to unfinished evidence (status 2) and
  to another operation's lock (status 1).
- Code review round 2: a found section holding a byte that is not UTF-8 is
  status 2 naming its file and line, with nothing on stdout.
"""

from __future__ import annotations

import io
from dataclasses import replace
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from tests.unit.tools.release_workflow.acceptance_support import hold
from tests.unit.tools.release_workflow.changelog_cliff_fake import FakeStarter, Run
from tests.unit.tools.release_workflow.changelog_command_support import (
    CURATED,
    HOME,
    Commands,
    curated_project,
    curated_root,
    tree,
)
from tests.unit.tools.release_workflow.changelog_support import archive_ini, released
from tests.unit.tools.release_workflow.changelog_transition_support import (
    RELEASED,
    STANDARD,
    TARGET,
    files,
    linked_project,
    split_project,
)
from tests.unit.tools.release_workflow.managed_transition_support import (
    CHANGELOG_EVIDENCE,
    Recorder,
    changelog_manifest,
)
from tests.unit.tools.release_workflow.version_support import (
    declare_evidence,
    project_identity,
)
from tools.release_workflow import cli
from tools.release_workflow.changelog import commands
from tools.release_workflow.changelog.placement import PREVIEW_FIRST, PREVIEW_LAST, ROOT
from tools.release_workflow.changelog.provenance import RECORD
from tools.release_workflow.configuration import load_configuration
from tools.release_workflow.git_cliff import provisioning
from tools.release_workflow.git_cliff.budget import DOWNLOAD_BUDGET_VARIABLE
from tools.release_workflow.git_cliff.manifest import ADMITTED_PINS, default_version
from tools.release_workflow.runtime_identity import RuntimeIdentity

if TYPE_CHECKING:
    from pathlib import Path

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow.changelog.render import GitCliffStarter
    from tools.release_workflow.git_cliff.budget import BudgetPolicy
    from tools.release_workflow.git_cliff.manifest import AdmittedPin
    from tools.release_workflow.git_cliff.provisioning import ProvisioningSeams
    from tools.release_workflow.invocation import InvocationContext

_EXECUTION = 1
_INVALID = 2
_INCOMPLETE = 3
_SPLIT_RECORDS = ("created docs/CHANGELOG.v0.0.20-v0.0.23.md\ncreated docs/CHANGELOG.v0.0.24-v0.0.24.md\n"
                  f"replaced {ROOT}\nreplaced {RECORD}\ndeleted docs/CHANGELOG.v0.0.20-v0.0.24.md\n"
                  f"rendered {TARGET} range=v0.0.24..HEAD commits=1\n")
_DELETE = 4
_OLDEST_ARCHIVE = "docs/CHANGELOG.v0.0.1-v0.0.19.md"
_RECENT_ARCHIVE = "docs/CHANGELOG.v0.0.20-v0.0.21.md"
_TWO_ARCHIVES = CURATED + "recent-from = 0.0.22\n" + archive_ini("0.0.1", "0.0.19") + archive_ini("0.0.20", "0.0.21")
_SEAMED = Commands.registry


def test_a_written_run_prints_its_records_then_unchanged(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """The root replaced and the one rendered range, with the selector's range and count; the rerun is unchanged."""
    commands_ = Commands(git_sandbox, lock_facts)
    commands_.write(STANDARD)
    first = commands_.run("changelog")
    assert (first.status, first.out, first.err) == (0, f"replaced {ROOT}\nrendered {TARGET} range=v0.0.24..HEAD commits=1\n", "")
    assert (commands_.run("changelog", "latest").status, commands_.run("changelog").out) == (0, "unchanged\n")


def test_records_follow_the_write_order(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """An interactive yes on a split: created archives, the root, the provenance record, then the deleted archive."""
    commands_ = Commands(git_sandbox, lock_facts, confirm=lambda _preview: True)
    commands_.write(split_project())
    run = commands_.run("changelog", console=True)
    assert (run.status, run.out) == (0, _SPLIT_RECORDS)


def test_a_preview_is_printed_whole_on_stdout(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Non-interactive, the preview from its first line to its last, status 1, the reason on stderr; nothing written."""
    commands_ = Commands(git_sandbox, lock_facts)
    root = commands_.write(linked_project())
    before = tree(root)
    run = commands_.run("changelog")
    assert run.status == _EXECUTION
    assert (run.out.splitlines()[0], run.out.splitlines()[-1], run.out.endswith("\n")) == (PREVIEW_FIRST, PREVIEW_LAST, True)
    assert "confirmation needed: nothing is written; run changelog again with --accept" in run.err
    assert tree(root) == before


def test_accept_with_nothing_to_confirm_is_a_notice(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """The plan is written as usual, and stderr says the option was ignored."""
    commands_ = Commands(git_sandbox, lock_facts)
    commands_.write(STANDARD)
    run = commands_.run("changelog", "--accept")
    assert (run.status, run.out.splitlines()[0]) == (0, f"replaced {ROOT}")
    assert run.err == "--accept is ignored: this run needs no confirmation\n"


def test_curated_validation_prints_valid_and_the_count(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Five sections checked, the target's section still to write named as a notice; git-cliff never provisioned."""
    commands_ = Commands(git_sandbox, lock_facts)
    commands_.write(curated_project({ROOT: curated_root()}))
    run = commands_.run("changelog", "--accept")
    assert (run.status, run.out) == (0, "valid sections=5\n")
    assert run.err.splitlines() == ["--accept is ignored: this run needs no confirmation",
                                    "the section for 0.0.25 is still to write: add a heading such as '## 0.0.25' "
                                    "before its release"]
    assert commands_.starter.provisions == 0


def test_curated_lookup_prints_the_section_with_lf(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """A CRLF curated root: the section of the named version, its line endings LF, a lone carriage return kept."""
    commands_ = Commands(git_sandbox, lock_facts)
    root = commands_.write(curated_project({}))
    (root / ROOT).write_bytes(curated_root().replace("Notes for 0.0.23", "Notes\rfor 0.0.23").replace("\n", "\r\n").encode())
    run = commands_.run("changelog", "0.0.23")
    assert (run.status, run.out, run.err) == (0, "## 0.0.23\n\n- Notes\rfor 0.0.23.\n\n", "")


def test_curated_lookup_refuses_a_section_that_is_not_utf8(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Code review round 2: a `0xff` byte in the found CRLF section is status 2 naming its line, nothing on stdout."""
    commands_ = Commands(git_sandbox, lock_facts)
    root = commands_.write(curated_project({}))
    text = curated_root().replace("\n", "\r\n").encode()
    (root / ROOT).write_bytes(text.replace(b"Notes for 0.0.23", b"Notes for 0.0.23 \xff"))
    line = text.split(b"\r\n").index(b"- Notes for 0.0.23.") + 1
    run = commands_.run("changelog", "0.0.23")
    assert (run.status, run.out) == (_INVALID, "")
    assert f"{ROOT}:{line}: not UTF-8 at byte 20 of the line; a changelog file is UTF-8" in run.err
    assert "�" not in run.err


@pytest.mark.parametrize(("version", "unreadable"), [("0.0.23", _RECENT_ARCHIVE), ("0.0.20", _OLDEST_ARCHIVE)],
                         ids=["in-the-root", "in-its-archive"])
def test_curated_lookup_opens_no_unrelated_archive(git_sandbox: GitSandbox, lock_facts: LockFacts, version: str,
                                                   unreadable: str) -> None:
    """Code review round 1: a declared archive the search does not need cannot be read, and the lookup still prints."""
    commands_ = Commands(git_sandbox, lock_facts)
    archived = {ROOT: curated_root("0.0.24", "0.0.23", "0.0.22"), _RECENT_ARCHIVE: curated_root("0.0.21", "0.0.20")}
    root = commands_.write(replace(curated_project(archived), release_ini=_TWO_ARCHIVES))
    (root / unreadable).unlink(missing_ok=True)
    (root / unreadable).mkdir(parents=True)
    run = commands_.run("changelog", version)
    assert (run.status, run.out, run.err) == (0, f"## {version}\n\n- Notes for {version}.\n\n", "")


def test_curated_mode_refuses_commit_list_lines(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """No curated section is ever revised: status 2 saying to drop the option."""
    commands_ = Commands(git_sandbox, lock_facts)
    commands_.write(curated_project({ROOT: curated_root()}))
    run = commands_.run("changelog", "v0.0.23", "--commit-list-lines", "3:5")
    assert (run.status, run.out) == (_INVALID, "")
    assert "changelog v0.0.23 failed: --commit-list-lines applies only to the revision of a generated section" in run.err


def test_a_check_failure_is_status_2_with_nothing_on_stdout(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """A heading outside the accepted forms: status 2 naming the file and line; nothing written."""
    commands_ = Commands(git_sandbox, lock_facts)
    root = commands_.write(replace(STANDARD, files=files(released("0.0.24").replace("## [v0.0.24] - 2026-11-12", "## [v0.0.24] notes"))))
    before = tree(root)
    run = commands_.run("changelog")
    assert (run.status, run.out) == (_INVALID, "")
    assert run.err.startswith(f"changelog failed: {ROOT}:")
    assert tree(root) == before


def test_a_git_cliff_failure_is_status_1_with_nothing_on_stdout(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """git-cliff exits 1: status 1 naming the range and the configuration; nothing written."""
    commands_ = Commands(git_sandbox, lock_facts, starter=FakeStarter(default=Run(status=1, stderr=b"boom")))
    root = commands_.write(STANDARD)
    before = tree(root)
    run = commands_.run("changelog")
    assert (run.status, run.out) == (_EXECUTION, "")
    assert "v0.0.24..HEAD" in run.err
    assert tree(root) == before


def _production_starter(self: Commands) -> dict[str, cli.Handler]:
    """The case's seams, but `changelog` binds the production starter."""
    handlers = _SEAMED(self)
    command = cast("commands.ChangelogCommand", handlers["changelog"].execute)
    return {**handlers, "changelog": replace(handlers["changelog"], execute=replace(command, starter=None))}


@pytest.mark.parametrize(("blocker", "expected"), [
    (None, (_INVALID, f"{DOWNLOAD_BUDGET_VARIABLE}='5' is refused")),
    ("evidence", (_INVALID, "stops this transition")),
    ("lock", (_EXECUTION, "another operation holds this project")),
], ids=["alone", "unfinished-evidence", "lock-contention"])
def test_a_refused_budget_is_reconciled_like_a_check(git_sandbox: GitSandbox, lock_facts: LockFacts,
                                                     monkeypatch: pytest.MonkeyPatch, blocker: str | None,
                                                     expected: tuple[int, str]) -> None:
    """Code review round 1: the production starter's refused budget gives way to leftover evidence and another lock."""
    monkeypatch.setattr(Commands, "registry", _production_starter)
    commands_ = Commands(replace(git_sandbox, environment={**git_sandbox.environment, DOWNLOAD_BUDGET_VARIABLE: "5"}),
                         lock_facts)
    root = commands_.write(STANDARD)
    if blocker == "evidence":
        declare_evidence(root / HOME, CHANGELOG_EVIDENCE, changelog_manifest())
    elif blocker == "lock":
        hold(root, lock_facts, 7)
    run = commands_.run("changelog")
    status, fragment = expected
    assert (run.status, run.out, fragment in run.err) == (status, "", True)


def test_lock_contention_is_status_1_with_nothing_on_stdout(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Another operation holds the project: status 1 naming its owner, never `unchanged`."""
    commands_ = Commands(git_sandbox, lock_facts)
    root = commands_.write(STANDARD)
    hold(root, lock_facts, 7)
    run = commands_.run("changelog")
    assert (run.status, run.out) == (_EXECUTION, "")
    assert "another operation holds this project" in run.err


def test_an_incomplete_restoration_is_status_3(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """A confirmed split whose delete fails, then the root's restoration: status 3 naming the root's retained original."""
    recorder = Recorder(git_sandbox.home / "A" / ".reviews", fail_at=_DELETE)
    recorder.fail_when = lambda kind, name: (kind, name) == ("write", ROOT) and recorder.events.count(("write", ROOT)) > 1
    commands_ = Commands(git_sandbox, lock_facts, confirm=lambda _preview: True, recorder=recorder)
    commands_.write(split_project())
    run = commands_.run("changelog", console=True)
    assert (run.status, run.out) == (_INCOMPLETE, "")
    assert f"{ROOT} was not restored; its original is retained at" in run.err


@pytest.mark.parametrize(("answer", "confirmed"), [("y\n", True), ("YES\n", True), ("\n", False), ("", False), ("no\n", False)])
def test_console_confirm_reads_one_answer(answer: str, monkeypatch: pytest.MonkeyPatch, *, confirmed: bool) -> None:
    """The preview then the question on stderr; only `y` or `yes`, in any case, confirms; end of input declines."""
    err = io.StringIO()
    monkeypatch.setattr(commands.sys, "stdin", io.StringIO(answer))
    monkeypatch.setattr(commands.sys, "stderr", err)
    assert commands.console_confirm("preview\n") is confirmed
    assert err.getvalue() == "preview\nWrite these changes? [y/N] "


def test_production_starter_binds_pin_budget_and_cache(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """At the first call only, once: the default pin and budget, this checkout's root and the verified interpreter's seams."""
    bound: list[tuple[Path, AdmittedPin | None, BudgetPolicy, ProvisioningSeams]] = []

    def starter(root: Path, pin: AdmittedPin | None, budget: BudgetPolicy, *, seams: ProvisioningSeams) -> GitCliffStarter:
        bound.append((root, pin, budget, seams))
        return FakeStarter()

    monkeypatch.setattr("tools.release_workflow.changelog.render.changelog_starter", starter)
    runtime = RuntimeIdentity(tmp_path, "venvs/prepared")
    context = SimpleNamespace(configuration=load_configuration(project_identity(tmp_path)), runtime=runtime,
                              git=SimpleNamespace(environment=SimpleNamespace(values={})))
    production = commands.production_starter(cast("InvocationContext", context))
    assert bound == []
    production()
    production()
    ((root, pin, budget, seams),) = bound
    assert (root, None if pin is None else pin.version, budget.source) == (tmp_path, default_version(ADMITTED_PINS), "default")
    assert seams == provisioning.production_seams(runtime.executable)


def test_the_shipped_handler_runs_the_production_seams(git_sandbox: GitSandbox, lock_facts: LockFacts,
                                                       monkeypatch: pytest.MonkeyPatch) -> None:
    """No seam replaced: the production starter (here a fake), the transition's ports, no prompt; then `unchanged`."""
    starter = FakeStarter()

    def production(_context: InvocationContext) -> GitCliffStarter:
        return starter

    def shipped(_self: Commands) -> dict[str, cli.Handler]:
        return dict(cli.SHIPPED_HANDLERS)

    monkeypatch.setattr(commands, "production_starter", production)
    commands_ = Commands(git_sandbox, lock_facts)
    commands_.write(replace(STANDARD, files=files(*RELEASED)))
    monkeypatch.setattr(Commands, "registry", shipped)
    first = commands_.run("changelog")
    assert (first.status, first.out.splitlines()[0], starter.provisions) == (0, f"replaced {ROOT}", 1)
    assert commands_.run("changelog").out == "unchanged\n"


# eof
