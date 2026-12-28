"""An aliased build finds the worktree of the current directory, through the shipped `build` entry; no process runs.

Step 14 of v0.14.0 build-release-lifecycle (design section "Aliases and the build
route of the alias launcher"). The entry prints one root and nothing else, whatever
the inherited project variables say, and only the alias launcher reaches it. The
launcher's own part is in `test_release_alias_build_tdd.py`, and natively in
`lifecycle_native_aliases.py`.
"""

from __future__ import annotations

import io
from contextlib import redirect_stderr, redirect_stdout
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.launcher_simulation import patch_git
from tests.unit.tools.release_workflow.version_support import CommandRun
from tools.release_workflow import cli
from tools.release_workflow.runtime_identity import RuntimeIdentity

if TYPE_CHECKING:
    from pathlib import Path

    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tests.unit.tools.release_workflow.launcher_simulation import ToolingSimulation

_INVALID = 2


def _run(sandbox: GitSandbox, cwd: Path, *words: str, entry: str = "alias-batch", inherited: str = "") -> CommandRun:
    """Run the shipped entry from this directory."""
    out, err = io.StringIO(), io.StringIO()
    environment = {**sandbox.environment, **({"PRJ_DIR": inherited} if inherited else {})}
    with pytest.MonkeyPatch.context() as patch, redirect_stdout(out), redirect_stderr(err):
        patch_git(patch, sandbox)
        patch.setattr(cli, "stdin_is_console", lambda: True)
        status = cli.main(["build", *words], entry_kind=entry, original_cwd=cwd, runtime=RuntimeIdentity(sandbox.home, "venvs/prepared"),
                          environment=environment)
    return CommandRun(status, out.getvalue(), err.getvalue())


@pytest.fixture
def root(git_sandbox: GitSandbox) -> Path:
    """Give project `A` a build file and a subfolder."""
    root = git_sandbox.home / "A"
    (root / "build.bat").write_bytes(b"@echo off\r\n")
    (root / "docs/deep").mkdir(parents=True)
    return root


@pytest.mark.parametrize("folder", [".", "docs/deep"])
def test_the_current_directory_decides(git_sandbox: GitSandbox, root: Path, folder: str) -> None:
    """From the root or below it, and with the variable of another project, the root is one CRLF line of stdout."""
    ran = _run(git_sandbox, root / folder, inherited=str(git_sandbox.home / "B"))
    assert (ran.status, ran.out) == (0, f"{root}\r\n")
    assert f"Ignored stale PRJ_DIR={git_sandbox.home / 'B'}" in ran.err


def test_a_directory_outside_any_worktree_is_named(git_sandbox: GitSandbox) -> None:
    """Nothing is built, and the refusal says where it looked."""
    ran = _run(git_sandbox, git_sandbox.home, inherited=str(git_sandbox.home / "A"))
    assert (ran.status, ran.out) == (_INVALID, "")
    assert str(git_sandbox.home) in ran.err


@pytest.mark.parametrize("directory", [False, True])
def test_a_root_without_a_build_file_is_refused(git_sandbox: GitSandbox, *, directory: bool) -> None:
    """The missing file is named; a directory of that name is no build file."""
    missing = git_sandbox.home / "A/build.bat"
    if directory:
        missing.mkdir()
    ran = _run(git_sandbox, git_sandbox.home / "A")
    assert (ran.status, ran.out) == (_INVALID, "")
    assert f"There is no build.bat at the root of this worktree: {missing}" in ran.err


@pytest.mark.usefixtures("root")
@pytest.mark.parametrize("entry", ["explicit-native", "explicit-batch"])
def test_only_the_alias_launcher_reaches_it(git_sandbox: GitSandbox, entry: str) -> None:
    """A script is sent to its own build file."""
    ran = _run(git_sandbox, git_sandbox.home / "A", entry=entry)
    assert (ran.status, ran.out) == (_INVALID, "")
    assert "belongs to the aliases" in ran.err


@pytest.mark.usefixtures("root")
def test_no_word_of_the_build_comes_here(git_sandbox: GitSandbox) -> None:
    """The launcher keeps them for the build file, so one that arrives is an error."""
    ran = _run(git_sandbox, git_sandbox.home / "A", "rel")
    assert (ran.status, ran.out) == (_INVALID, "")


def test_the_bootstrap_writes_the_line_the_launcher_reads(launcher_tooling: ToolingSimulation, git_sandbox: GitSandbox, root: Path) -> None:
    """The whole output is one UTF-8 line with a CRLF ending."""
    ran = launcher_tooling.run(["build"], sandbox=git_sandbox, cwd=root, entry="alias-batch", handlers=None)
    assert (ran.returncode, ran.stdout) == (0, f"{root}\r\n".encode()), ran.stderr


# eof
