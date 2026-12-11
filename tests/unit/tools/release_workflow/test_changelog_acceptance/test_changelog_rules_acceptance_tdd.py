r"""Fix-rule acceptance rows (AC5, AC6) through `cli.main`.

Step 13 of v0.14.0 changelog-management (design "Acceptance cases for the
changelog-management design"; plan acceptance ownership map). Each case
writes a project in the sandbox's repository `A`, `version.txt` at
`0.0.25-SNAPSHOT`, tags `v0.0.23` and `v0.0.24`, and runs `changelog` or
`fixes` through the shipped handlers over the fake starter, whose rendering
holds the text a rule works on:

- Rules on generated content: llm-shared's draft-name rule, converted from
  `.changelog.fixes`, gives on non-ASCII text the bytes Perl printed in
  Step 5's corpus; a legacy `v1\.2 => version 1.2` line matches a literal
  dot, with its behavior-change notice; a `'"<\1>"'` replacement becomes a
  group reference, with its notice.
- Refusals with status 2 before any write: a rule pattern `é+`, a legacy
  `qr/\Z/` (`changelog` and `fixes convert`, naming its line), a
  replacement naming group 3 of a pattern with two, `fixes convert` over an
  existing TOML.
- Both files: the TOML is read, one notice says the legacy file is ignored.
- Curated `fixes`: each operation prints its plain-language notice and
  reads no rules or changelog file; `convert` over an existing TOML fails.
- AC6: the tag on HEAD with only `.changelog.fixes` prints
  `created .changelog-fixes.toml`; the release reader with only
  `.changelog.fixes` reads the rules in memory with a notice and creates
  nothing, checked directly and, since code review round 1, through
  `fixes dry-run`, whose report shows the converted rule at work. Item 5's
  release lifecycle, the reader's other caller, is not shipped yet.
"""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.changelog_cliff_fake import (
    FakeStarter,
    Run,
    output,
)
from tests.unit.tools.release_workflow.changelog_command_support import (
    CURATED,
    Commands,
    curated_project,
    curated_root,
    opened,
    tree,
)
from tests.unit.tools.release_workflow.changelog_history_support import (
    annotated,
    message,
)
from tests.unit.tools.release_workflow.changelog_support import (
    RELEASES,
    PlanningProject,
    released,
    released_sections,
)
from tests.unit.tools.release_workflow.changelog_transition_support import (
    NOTES,
    STANDARD,
    files,
)
from tools.release_workflow.changelog.legacy_rules import LEGACY_FILE, release_rules
from tools.release_workflow.changelog.placement import ROOT
from tools.release_workflow.changelog.rules import RULES_FILE

if TYPE_CHECKING:
    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

_INVALID = 2
_CORPUS = json.loads((Path(__file__).resolve().parents[1] / "test_changelog_rules" / "perl_corpus.v1.json").read_text(
    encoding="utf-8"))
_DRAFT = next(case for case in _CORPUS["cases"] if case["name"] == "llm-shared-draft")
_PERL_Z = "# PERL_CODE\npush @patterns, qr/\\Z/;\npush @replacements, '\"x\"';\n"
_ARROW = "v1\\.2 => version 1.2\n"
_GROUPED = "# PERL_CODE\npush @patterns, qr/(on)(e)/;\npush @replacements, '\"<\\1>\"';\n"
_ON_HEAD = (*RELEASES, annotated("v0.0.25", "c6", message("Next Steps"), "2026-11-14T09:30"))
_IGNORED = f"{LEGACY_FILE} is ignored, since {RULES_FILE} holds the fix rules; it can be deleted"


def _commands(sandbox: GitSandbox, lock_facts: LockFacts, raw: dict[str, str], *, bullet: str = "- one",
              project: PlanningProject = STANDARD) -> Commands:
    """Write the project with the rule files given, over a rendering holding one bullet."""
    commands = Commands(sandbox, lock_facts, starter=FakeStarter(default=Run(output("### Features", bullet))))
    commands.write(replace(project, raw={path: text.encode() for path, text in raw.items()}))
    return commands


def _root(commands: Commands) -> str:
    """Read the written root."""
    return (commands.root / ROOT).read_text(encoding="utf-8")


def test_the_draft_name_rule_gives_perls_bytes_on_non_ascii_text(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: llm-shared's draft-name rule, converted in memory, writes what Perl printed for the corpus input."""
    commands = _commands(git_sandbox, lock_facts, {LEGACY_FILE: f"# PERL_CODE\n{_DRAFT['rules']}"},
                         bullet=f"- {_DRAFT['input'].rstrip()}")
    assert commands.run("changelog").status == 0
    assert f"- {_DRAFT['perl'].rstrip()}\n" in _root(commands)


def test_an_arrow_line_matches_a_literal_dot_with_its_notice(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    r"""Row: `v1\.2 => version 1.2` converts to what it says: `v1x2` stays, with the behavior-change notice."""
    commands = _commands(git_sandbox, lock_facts, {LEGACY_FILE: _ARROW}, bullet="- v1.2 and v1x2")
    run = commands.run("changelog")
    assert run.status == 0
    assert "- version 1.2 and v1x2\n" in _root(commands)
    assert f"{LEGACY_FILE}:1: behavior change" in run.err


def test_a_numbered_replacement_becomes_a_group_reference(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    r"""Row: `'"<\1>"'` converts to a group reference, the captured text written, with its notice."""
    commands = _commands(git_sandbox, lock_facts, {LEGACY_FILE: _GROUPED}, bullet="- one")
    run = commands.run("changelog")
    assert run.status == 0
    assert "- <on>\n" in _root(commands)
    assert f"{LEGACY_FILE}:3: behavior change: \\1 in the replacement becomes \\g<1>" in run.err


@pytest.mark.parametrize(("command", "raw", "fragments"), [
    (("changelog",), {RULES_FILE: "[[rule]]\npattern = 'é+'\nreplace = 'e'\n"}, ("rule 1",)),
    (("changelog",), {LEGACY_FILE: _PERL_Z}, (f"{LEGACY_FILE}:2", "\\Z")),
    (("fixes", "convert"), {LEGACY_FILE: _PERL_Z}, (f"{LEGACY_FILE}:2", "\\Z")),
    (("changelog",), {RULES_FILE: "[[rule]]\npattern = '(a)(b)'\nreplace = '\\3'\n"},
     ("the replacement names group 3, but the pattern defines only 2",)),
    (("fixes", "convert"), {RULES_FILE: "[[rule]]\npattern = 'a'\nreplace = 'b'\n", LEGACY_FILE: _ARROW},
     (f"{RULES_FILE} already exists",)),
], ids=["non-ascii-quantifier", "perl-z-changelog", "perl-z-convert", "missing-group", "convert-over-toml"])
def test_rule_refusals_are_status_2_before_any_write(git_sandbox: GitSandbox, lock_facts: LockFacts,
                                                    command: tuple[str, ...], raw: dict[str, str],
                                                    fragments: tuple[str, ...]) -> None:
    """Rows: each refused rule or operation fails with status 2 naming its cause; no project file changes."""
    commands = _commands(git_sandbox, lock_facts, raw)
    before = tree(commands.root)
    run = commands.run(*command)
    assert (run.status, run.out, tree(commands.root)) == (_INVALID, "", before)
    for fragment in fragments:
        assert fragment in run.err


def test_both_files_read_the_toml_with_one_notice(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: both rules files present: the transition reader, and `fixes dry-run` through it, read the TOML; one notice."""
    raw = {RULES_FILE: "[[rule]]\npattern = 'stopwatch'\nreplace = 'Stopwatch'\n", LEGACY_FILE: "one => eins\n"}
    commands = _commands(git_sandbox, lock_facts, raw)
    source = release_rules(commands.root)
    assert ([rule.origin for rule in source.rules], source.notices) == ([RULES_FILE], (_IGNORED,))
    run = commands.run("fixes", "dry-run")
    assert (run.status, run.err.count(_IGNORED), f"rule 1 of {RULES_FILE}: stopwatch" in run.out) == (0, 1, True)
    run = commands.run("changelog")
    assert (run.status, "eins" in _root(commands)) == (0, False)


@pytest.mark.parametrize("operation", ["init", "convert", "dry-run"])
def test_curated_fixes_print_their_notice_and_read_nothing(git_sandbox: GitSandbox, lock_facts: LockFacts,
                                                           monkeypatch: pytest.MonkeyPatch, operation: str) -> None:
    """Rows: curated `fixes`: the plain-language notice, status 0, no rules or changelog file read, nothing created."""
    commands = Commands(git_sandbox, lock_facts)
    commands.write(replace(curated_project({ROOT: curated_root()}), raw={LEGACY_FILE: _ARROW.encode()}))
    before = tree(commands.root)
    names = opened(monkeypatch)
    run = commands.run("fixes", operation)
    seen = set(names)
    assert (run.status, tree(commands.root)) == (0, before)
    assert run.err.startswith(f"fixes {operation}: nothing to ")
    assert "this changelog is written by hand." in run.err.splitlines()[0]
    assert not {ROOT, RULES_FILE, LEGACY_FILE} & seen


def test_curated_convert_over_an_existing_toml_fails(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: curated `fixes convert` with an existing `.changelog-fixes.toml`: status 2 naming it."""
    commands = Commands(git_sandbox, lock_facts)
    commands.write(replace(curated_project({ROOT: curated_root()}), release_ini=CURATED,
                           raw={RULES_FILE: b"[[rule]]\npattern = 'a'\nreplace = 'b'\n"}))
    run = commands.run("fixes", "convert")
    assert (run.status, RULES_FILE in run.err) == (_INVALID, True)


def test_the_tagged_head_converts_the_legacy_rules(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row (AC6): tag on HEAD, files valid, `.changelog.fixes` and no TOML: `created .changelog-fixes.toml`, status 0."""
    project = PlanningProject(files(*released_sections(["0.0.25", "0.0.24", "0.0.23"])), version="0.0.25", notes=NOTES,
                              declared=_ON_HEAD)
    commands = _commands(git_sandbox, lock_facts, {LEGACY_FILE: _ARROW}, project=project)
    run = commands.run("changelog")
    assert (run.status, run.out, commands.starter.requests) == (0, f"created {RULES_FILE}\n", [])


def test_the_release_reader_converts_in_memory_and_creates_nothing(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row (AC6): release preprocessing with only `.changelog.fixes`: the rules read in memory, a notice, no file."""
    commands = _commands(git_sandbox, lock_facts, {LEGACY_FILE: _ARROW})
    before = tree(commands.root)
    source = release_rules(commands.root)
    assert (len(source.rules), tree(commands.root)) == (1, before)
    assert any(LEGACY_FILE in notice for notice in source.notices)


def test_fixes_dry_run_reads_the_legacy_rules_in_memory(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row (AC6), through `cli.main`: `fixes dry-run` uses the release reader on `.changelog.fixes` alone.

    The converted rule takes effect in the report, the in-memory notice and the conversion's notice reach stderr,
    and no rules file is created.
    """
    body = "Consumer runs choose their budgets.\n\n### Features\n\n- feat: read v1.2 files\n"
    project = replace(STANDARD, files=files(released("0.0.24", body=body), released("0.0.23")))
    commands = _commands(git_sandbox, lock_facts, {LEGACY_FILE: _ARROW}, project=project)
    before = tree(commands.root)
    run = commands.run("fixes", "dry-run")
    assert (run.status, tree(commands.root), commands.starter.provisions) == (0, before, 0)
    assert f"{ROOT}: 1 match" in run.out
    assert "+ - feat: read version 1.2 files" in run.out
    assert f"{LEGACY_FILE} was read in memory and no file was written" in run.err
    assert f"{LEGACY_FILE}:1: behavior change" in run.err


# eof
