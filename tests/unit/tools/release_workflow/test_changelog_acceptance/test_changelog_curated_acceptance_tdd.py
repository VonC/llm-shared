"""Curated acceptance rows (AC4, AC6) through `cli.main`.

Step 13 of v0.14.0 changelog-management (design "Acceptance cases for the
changelog-management design"; plan acceptance ownership map). Each case
writes a curated project in the sandbox's repository `A` over
workspace-halo's tags (`v0.0.20`, `0.0.21`, `0.0.22`, `v0.0.23`,
`v0.0.24`, HEAD one commit later) with `version.txt` at `0.0.25-SNAPSHOT`,
and runs `changelog` through the shipped handler. Its starter fails if
called: curated mode never provisions git-cliff.

- Validation: a fenced `## 0.0.24` beside the real one is no duplicate;
  `## [0.0.25 notes` is named by line; an empty `## Unreleased` is kept; a
  snapshot target without its section passes with a notice; workspace-halo
  as it is fails naming `0.0.19` to `0.0.1`, every file intact.
- Links: an archive linked only inside inline code, or by an unused
  reference definition, has no working link; a full reference link counts.
- Lookup: a CRLF file prints the section with LF.
- Without git-cliff (AC6): validation and lookup succeed with no
  provisioning and nothing created.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.changelog_cliff_fake import FakeStarter
from tests.unit.tools.release_workflow.changelog_command_support import (
    CURATED,
    HALO,
    Commands,
    curated_project,
    curated_root,
    home_files,
    tree,
)
from tests.unit.tools.release_workflow.changelog_support import archive_ini

if TYPE_CHECKING:
    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow.git_cliff.invocation import GitCliffInvocation

_INVALID = 2
_ROOT = "CHANGELOG.md"
_ARCHIVE = "docs/CHANGELOG.v0.0.1-v0.0.21.md"
_ARCHIVED_INI = CURATED + "recent-from = 0.0.22\n" + archive_ini("0.0.1", "0.0.21")
_ARCHIVE_TEXT = "# Changelog v0.0.1 to v0.0.21\n\nNewer releases: [CHANGELOG.md](../CHANGELOG.md)\n\n" + curated_root(
    "0.0.21", "0.0.20").removeprefix("# Changelog\n\n")
_TARGET_NOTICE = "the section for 0.0.25 is still to write: add a heading such as '## 0.0.25' before its release"
_NO_LINK = f"{_ROOT} has no working link to {_ARCHIVE}"


class _NoGitCliff(FakeStarter):
    """A starter that fails if curated mode ever provisions git-cliff."""

    def __call__(self) -> GitCliffInvocation:
        """Fail: curated mode needs no git-cliff."""
        msg = "curated mode provisioned git-cliff"
        raise AssertionError(msg)


def _commands(sandbox: GitSandbox, lock_facts: LockFacts, files: dict[str, str], *, ini: str = CURATED) -> Commands:
    """Write the curated project over workspace-halo's tags, with a starter curated mode must never call."""
    commands = Commands(sandbox, lock_facts, starter=_NoGitCliff())
    commands.write(replace(curated_project(files), release_ini=ini))
    return commands


def _archived(root_head: str) -> dict[str, str]:
    """The root `0.0.24` to `0.0.22` after the given head, and the archive `0.0.21` and `0.0.20` linking back."""
    return {_ROOT: root_head + curated_root("0.0.24", "0.0.23", "0.0.22").removeprefix("# Changelog\n\n"),
            _ARCHIVE: _ARCHIVE_TEXT}


def test_a_fenced_heading_beside_the_real_one_is_no_duplicate(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: a fenced `## 0.0.24` and the real one: only the real heading counts; nothing created."""
    root = "# Changelog\n\n## 0.0.24\n\n```text\n## 0.0.24\n```\n\n" + curated_root(*HALO[1:]).removeprefix("# Changelog\n\n")
    commands = _commands(git_sandbox, lock_facts, {_ROOT: root})
    before = tree(commands.root)
    run = commands.run("changelog")
    assert (run.status, run.out, run.err) == (0, "valid sections=5\n", f"{_TARGET_NOTICE}\n")
    assert (tree(commands.root), home_files(commands.root)) == (before, [])


def test_a_malformed_bracket_heading_is_named(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: `## [0.0.25 notes`: status 2 naming the line."""
    root = "# Changelog\n\n## [0.0.25 notes\n\n" + curated_root().removeprefix("# Changelog\n\n")
    run = _commands(git_sandbox, lock_facts, {_ROOT: root}).run("changelog")
    assert (run.status, run.out) == (_INVALID, "")
    assert f"{_ROOT}:3: '## [0.0.25 notes'" in run.err


def test_an_empty_unreleased_section_is_kept(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: `## Unreleased`, empty: kept, no version check applies."""
    root = "# Changelog\n\n## Unreleased\n\n" + curated_root().removeprefix("# Changelog\n\n")
    commands = _commands(git_sandbox, lock_facts, {_ROOT: root})
    run = commands.run("changelog")
    assert (run.status, run.out) == (0, "valid sections=5\n")
    assert (commands.root / _ROOT).read_text(encoding="utf-8") == root


def test_workspace_halo_as_it_is_fails_with_every_file_intact(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: `## Unreleased` then `## 0.0.24` down to `## 0.0.1`: status 2 naming `0.0.19` to `0.0.1`; files intact."""
    root = "# Changelog\n\n## Unreleased\n\n" + curated_root(*(f"0.0.{patch}" for patch in range(24, 0, -1))).removeprefix(
        "# Changelog\n\n")
    commands = _commands(git_sandbox, lock_facts, {_ROOT: root})
    before = tree(commands.root)
    run = commands.run("changelog")
    assert (run.status, run.out, tree(commands.root)) == (_INVALID, "", before)
    for patch in range(19, 0, -1):
        assert f"section 0.0.{patch}: no eligible release HEAD reaches names this version" in run.err
    assert "section 0.0.20:" not in run.err


@pytest.mark.parametrize(("head", "status"), [
    (f"# Changelog\n\nOlder releases: `[v0.0.1 to v0.0.21]({_ARCHIVE})`\n\n", _INVALID),
    (f"# Changelog\n\n[old]: {_ARCHIVE}\n\n", _INVALID),
    (f"# Changelog\n\nOlder releases: [archive][old]\n\n[old]: {_ARCHIVE}\n\n", 0),
], ids=["inline-code", "unused-definition", "full-reference"])
def test_the_root_needs_a_working_link_to_its_archive(git_sandbox: GitSandbox, lock_facts: LockFacts, head: str,
                                                      status: int) -> None:
    """Rows: a link inside inline code or an unused definition is no working link; `[archive][old]` counts."""
    run = _commands(git_sandbox, lock_facts, _archived(head), ini=_ARCHIVED_INI).run("changelog")
    assert (run.status, _NO_LINK in run.err) == (status, status == _INVALID)


def test_a_crlf_lookup_prints_lf_without_git_cliff(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Rows: the lookup in a CRLF file prints the section with LF; no git-cliff, nothing created."""
    commands = _commands(git_sandbox, lock_facts, {_ROOT: curated_root().replace("\n", "\r\n")})
    run = commands.run("changelog", "v0.0.23")
    assert (run.status, run.out, run.err) == (0, "## 0.0.23\n\n- Notes for 0.0.23.\n\n", "")
    assert home_files(commands.root) == []


# eof
