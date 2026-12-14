r"""The `fixes` command through `cli.main`: init, convert, dry-run and the curated notices.

Step 13 of v0.14.0 changelog-management (design "fixes init, convert and
dry-run"; design decision Q22; requirement Q17, Q20 and Q24). Each case runs
the shipped `fixes` handler through `changelog_command_support`, its writes
recorded with the case's lock probe:

- Generated `init` creates the commented starter, or the conversion of
  `.changelog.fixes` with its notices on stderr, under the operation lock,
  then prints `unchanged`; `convert` creates the conversion, and fails with
  status 2 over an existing TOML or without a legacy file. A refused legacy
  construct fails both, naming its line, before any write. Neither starts
  git-cliff.
- The write: another operation's lock is status 1, leftover evidence status
  2, completed residue removed with a notice; a rules file appearing between
  the first read and the lock makes `init` unchanged and `convert` fail; a
  failed write is restored (status 1); a lock release failure keeps the file
  with status 1.
- `dry-run` prints the report with its two statements and writes nothing;
  an invalid rule fails it before any report.
- Curated: the three plain-language notices word for word, `unchanged` for
  `init` and `convert`, no rules or changelog file opened and nothing
  written; `convert` over an existing TOML fails with status 2.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.acceptance_support import hold
from tests.unit.tools.release_workflow.changelog_command_support import (
    HOME,
    Commands,
    curated_project,
    curated_root,
    home_files,
    opened,
    tree,
)
from tests.unit.tools.release_workflow.changelog_support import (
    PlanningProject,
    root_text,
    unreleased,
)
from tests.unit.tools.release_workflow.changelog_transition_support import (
    TARGET,
    release_fails,
)
from tests.unit.tools.release_workflow.managed_transition_support import (
    CHANGELOG_EVIDENCE,
    Recorder,
    changelog_manifest,
)
from tests.unit.tools.release_workflow.version_support import (
    CommandRun,
    declare_evidence,
)
from tools.release_workflow.changelog.inputs import STARTER
from tools.release_workflow.changelog.legacy_rules import LEGACY_FILE
from tools.release_workflow.changelog.placement import ROOT
from tools.release_workflow.changelog.rules import RULES_FILE
from tools.release_workflow.sources.model import FileView
from tools.release_workflow.version_evidence import EvidenceState

if TYPE_CHECKING:
    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

_EXECUTION = 1
_INVALID = 2
_CREATED = f"created {RULES_FILE}\n"
_ARROW = "v1\\.2 => version 1.2\n"
_ARROW_TOML = b"pattern = 'v1\\.2'\nreplace = 'version 1.2'\n"
_BEHAVIOR = f"{LEGACY_FILE}:1: behavior change: 'v1\\.2 => version 1.2' now does what it says"
_PERL_Z = "# PERL_CODE\npush @patterns, qr/\\Z/;\npush @replacements, '\"x\"';\n"
_REMINDER = ("Released sections change only through an explicit revision, and a zero count does not prove a rule unused: "
             "it only says the rule matches nothing in these files today.")
_CURATED_NOTICES = {
    "init": ("fixes init: nothing to do, this changelog is written by hand.\n"
             "  .release.ini sets [changelog] mode = curated: you write CHANGELOG.md\n"
             "  yourself and the engine never changes a line of it. So it never applies\n"
             "  fix rules, the find-and-replace corrections that .changelog-fixes.toml\n"
             "  holds for generated changelogs.\n"
             "  No changelog or rules file was read; nothing was created or changed.\n"
             "  To use fix rules, set mode = generated in .release.ini, then run\n"
             "  fixes init again.\n"),
    "convert": ("fixes convert: nothing to do, this changelog is written by hand.\n"
                "  .release.ini sets [changelog] mode = curated: you write CHANGELOG.md\n"
                "  yourself and the engine never changes a line of it. So it never applies\n"
                "  fix rules, the find-and-replace corrections that .changelog-fixes.toml\n"
                "  holds for generated changelogs.\n"
                "  No changelog or rules file was read; nothing was converted or created.\n"
                "  To convert .changelog.fixes, set mode = generated in .release.ini, then\n"
                "  run fixes convert again.\n"),
    "dry-run": ("fixes dry-run: nothing to preview, this changelog is written by hand.\n"
                "  .release.ini sets [changelog] mode = curated: you write CHANGELOG.md\n"
                "  yourself and the engine never changes a line of it. So no fix rule, a\n"
                "  find-and-replace correction of .changelog-fixes.toml, ever applies here.\n"
                "  No changelog or rules file was read; nothing was changed.\n"),
}


def _project(**raw: str) -> PlanningProject:
    """A generated project with only its root, plus the raw files given by name (`fixes`, `legacy`)."""
    names = {"fixes": RULES_FILE, "legacy": LEGACY_FILE}
    return PlanningProject({ROOT: root_text([unreleased(TARGET)])},
                           raw={names[key]: value.encode() for key, value in raw.items()})


def test_init_creates_the_starter_under_the_lock_then_is_unchanged(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """The commented starter, created alone through the transition, no lock record left; git-cliff never started."""
    recorder = Recorder(git_sandbox.home / "A" / HOME)
    commands = Commands(git_sandbox, lock_facts, recorder=recorder)
    root = commands.write(_project())
    assert commands.run("fixes", "init") == CommandRun(0, _CREATED, "")
    assert (root / RULES_FILE).read_bytes() == STARTER.read_bytes()
    assert (recorder.events, {manifest.target for manifest in recorder.manifests()}) == ([("write", RULES_FILE)], {RULES_FILE})
    assert "a.release-operation.lock" not in home_files(root)
    assert commands.run("fixes", "init") == CommandRun(0, "unchanged\n", "")
    assert commands.starter.provisions == 0


@pytest.mark.parametrize("operation", ["init", "convert"])
def test_a_legacy_file_is_converted_with_its_notices(git_sandbox: GitSandbox, lock_facts: LockFacts, operation: str) -> None:
    r"""`v1\.2 => version 1.2` converts to what it says, with its behavior-change notice on stderr."""
    commands = Commands(git_sandbox, lock_facts)
    root = commands.write(_project(legacy=_ARROW))
    run = commands.run("fixes", operation)
    assert (run.status, run.out) == (0, _CREATED)
    assert run.err.startswith(_BEHAVIOR)
    assert _ARROW_TOML in (root / RULES_FILE).read_bytes()


def test_convert_over_an_existing_rules_file_fails(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Status 2 naming the TOML (requirement Q20); nothing written, no artifact home."""
    commands = Commands(git_sandbox, lock_facts)
    root = commands.write(_project(fixes="", legacy=_ARROW))
    before = tree(root)
    run = commands.run("fixes", "convert")
    assert (run.status, run.out) == (_INVALID, "")
    assert run.err.startswith(f"fixes convert failed: {RULES_FILE} already exists, so nothing is converted")
    assert (tree(root), home_files(root)) == (before, [])


def test_convert_without_a_legacy_file_fails(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Status 2 saying there is nothing to convert and that `fixes init` creates the starter."""
    commands = Commands(git_sandbox, lock_facts)
    commands.write(_project())
    run = commands.run("fixes", "convert")
    assert (run.status, run.out) == (_INVALID, "")
    assert "nothing to convert; run fixes init to create the commented starter" in run.err


@pytest.mark.parametrize("operation", ["init", "convert"])
def test_a_refused_construct_fails_naming_its_line(git_sandbox: GitSandbox, lock_facts: LockFacts, operation: str) -> None:
    r"""`qr/\Z/` fails naming its line and the construct; no TOML, no artifact home."""
    commands = Commands(git_sandbox, lock_facts)
    root = commands.write(_project(legacy=_PERL_Z))
    run = commands.run("fixes", operation)
    assert (run.status, run.out) == (_INVALID, "")
    assert f"{LEGACY_FILE}:2:" in run.err
    assert "\\Z" in run.err
    assert (not (root / RULES_FILE).exists(), home_files(root)) == (True, [])


def test_contention_is_status_1_and_writes_nothing(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Another operation holds the project: status 1 naming it, no rules file."""
    commands = Commands(git_sandbox, lock_facts)
    root = commands.write(_project())
    hold(root, lock_facts, 7)
    run = commands.run("fixes", "init")
    assert (run.status, run.out) == (_EXECUTION, "")
    assert "another operation holds this project, so nothing is written" in run.err
    assert not (root / RULES_FILE).exists()


def test_leftover_evidence_stops_and_residue_is_removed(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Unfinished changelog evidence: status 2 naming it. Completed residue: removed with a notice, then created."""
    commands = Commands(git_sandbox, lock_facts)
    root = commands.write(_project())
    evidence = declare_evidence(root / HOME, CHANGELOG_EVIDENCE, changelog_manifest())
    stopped = commands.run("fixes", "init")
    assert (stopped.status, stopped.out) == (_INVALID, "")
    assert CHANGELOG_EVIDENCE in stopped.err
    (evidence / "manifest.json").write_bytes(changelog_manifest(state=EvidenceState.COMPLETE))
    created = commands.run("fixes", "init")
    assert (created.status, created.out) == (0, _CREATED)
    assert created.err.startswith("removed completed standalone residue")
    assert not evidence.exists()


@pytest.mark.parametrize(("operation", "expected"), [("init", (0, "unchanged\n")), ("convert", (_INVALID, ""))])
def test_a_rules_file_appearing_before_the_lock_is_seen(git_sandbox: GitSandbox, lock_facts: LockFacts, operation: str,
                                                       expected: tuple[int, str]) -> None:
    """The locked read finds the TOML another writer created: `init` is unchanged, `convert` fails; its bytes stay."""
    reads: list[int] = []

    def view() -> FileView:
        reads.append(len(reads))
        if len(reads) == 2:  # noqa: PLR2004 - the read under the lock
            (git_sandbox.home / "A" / RULES_FILE).write_bytes(b"# by hand\n")
        return FileView()

    commands = Commands(git_sandbox, lock_facts, view=view)
    root = commands.write(_project(legacy=_ARROW))
    run = commands.run("fixes", operation)
    assert (run.status, run.out) == expected
    assert (root / RULES_FILE).read_bytes() == b"# by hand\n"


def test_a_failed_write_is_restored(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """The creation fails: status 1, the restoration said complete, no rules file."""
    recorder = Recorder(git_sandbox.home / "A" / HOME, fail_when=lambda _kind, name: name == RULES_FILE)
    commands = Commands(git_sandbox, lock_facts, recorder=recorder)
    root = commands.write(_project())
    run = commands.run("fixes", "init")
    assert (run.status, run.out) == (_EXECUTION, "")
    assert "was removed again" in run.err
    assert not (root / RULES_FILE).exists()


def test_a_lock_release_failure_keeps_the_file(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Status 1 naming the remaining lock record; the created file stays and is printed."""
    commands = Commands(git_sandbox, lock_facts, lock_factory=release_fails)
    root = commands.write(_project())
    run = commands.run("fixes", "init")
    assert (run.status, run.out) == (_EXECUTION, _CREATED)
    assert "releasing the operation lock failed and its record remains" in run.err
    assert (root / RULES_FILE).read_bytes() == STARTER.read_bytes()


def test_dry_run_reports_and_writes_nothing(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Each rule per file with its count and changed lines, then the two statements; no write, no git-cliff."""
    commands = Commands(git_sandbox, lock_facts)
    rules = "[[rule]]\npattern = 'stopwatch'\nreplace = 'Stopwatch'\n"
    root = commands.write(_project(fixes=rules))
    before = tree(root)
    run = commands.run("fixes", "dry-run")
    lines = run.out.splitlines()
    assert (run.status, run.err, lines[-1]) == (0, "", _REMINDER)
    assert lines[-6:-1] == [f"rule 1 of {RULES_FILE}: stopwatch", f"  {ROOT}: 1 match", "    line 13:", "      - - feat: share the stopwatch",
                            "      + - feat: share the Stopwatch"]
    assert (tree(root), home_files(root), commands.starter.provisions) == (before, [], 0)


def test_dry_run_with_an_invalid_rule_fails_before_any_report(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """`é+` repeats the last byte of `é`: status 2 naming the rule, nothing on stdout."""
    commands = Commands(git_sandbox, lock_facts)
    commands.write(_project(fixes="[[rule]]\npattern = 'é+'\nreplace = 'e'\n"))
    run = commands.run("fixes", "dry-run")
    assert (run.status, run.out) == (_INVALID, "")
    assert "rule 1" in run.err


@pytest.mark.parametrize("operation", ["init", "convert", "dry-run"])
def test_curated_fixes_explain_and_read_nothing(git_sandbox: GitSandbox, lock_facts: LockFacts,
                                                monkeypatch: pytest.MonkeyPatch, operation: str) -> None:
    """The notice word for word, `unchanged` for init and convert; no rules or changelog file opened, nothing written."""
    commands = Commands(git_sandbox, lock_facts)
    root = commands.write(curated_project({ROOT: curated_root(), LEGACY_FILE: _ARROW}))
    before = tree(root)
    names = opened(monkeypatch)
    run = commands.run("fixes", operation)
    assert run == CommandRun(0, "" if operation == "dry-run" else "unchanged\n", _CURATED_NOTICES[operation])
    assert not {ROOT, RULES_FILE, LEGACY_FILE}.intersection(names)
    assert (tree(root), home_files(root)) == (before, [])


def test_curated_convert_over_an_existing_rules_file_fails(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Requirement Q20 first: status 2 naming the TOML, which stays as it is."""
    commands = Commands(git_sandbox, lock_facts)
    root = commands.write(curated_project({ROOT: curated_root(), RULES_FILE: "# kept\n"}))
    run = commands.run("fixes", "convert")
    assert (run.status, run.out) == (_INVALID, "")
    assert f"{RULES_FILE} already exists" in run.err
    assert (root / RULES_FILE).read_bytes() == b"# kept\n"


# eof
