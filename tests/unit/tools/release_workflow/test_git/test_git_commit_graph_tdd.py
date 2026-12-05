"""The commit graph and the HEAD commit: two bulk observations for the release history.

Step 1 of v0.14.0 changelog-management (plan decision Q13). `commit_graph`
reads one `git rev-list --parents <revision>` listing into each commit's
parents: a root commit has none, a merge has two, and a line without a commit,
a repeated commit or a parent without its own line is untrusted output. `head_commit` reads `rev-parse --verify --quiet
HEAD^{commit}` once: exit 1 with nothing on either stream is an unborn HEAD,
a missing revision; any other failure, exit 1 with a diagnostic included
(code review round 1), stays a Git command error keeping it. The repository
simulation writes the listing real Git gives for its declared commits,
children before parents, and reads it through the same parser.
"""

from __future__ import annotations

import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, cast

import pytest

from tools.release_workflow.git import (
    CommitGraph,
    GitCommandError,
    GitExecutionContext,
    GitRevisionNotFoundError,
    parse_commit_graph,
)
from tools.release_workflow.git_environment import (
    GitPolicyError,
    controlled_environment,
)

if TYPE_CHECKING:
    from collections.abc import Sequence

    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

_ROOT, _SIDE, _MAIN, _MERGE = "a" * 40, "b" * 40, "c" * 40, "d" * 40
_UNBORN = 1
_FATAL = 128


@dataclass
class Canned:
    """Answer each `run` with one canned result and record its arguments and check flag."""

    stdout: str = ""
    returncode: int = 0
    stderr: str = ""
    calls: list[tuple[tuple[str, ...], bool]] = field(default_factory=list[tuple[tuple[str, ...], bool]])

    def __call__(self, arguments: Sequence[str], *, cwd: Path, check: bool = True) -> subprocess.CompletedProcess[str]:
        """Behave like `run`: a checked nonzero status raises the command error."""
        del cwd
        self.calls.append((tuple(arguments), check))
        result = subprocess.CompletedProcess(list(arguments), self.returncode, self.stdout, self.stderr)
        if check and self.returncode:
            raise GitCommandError(result)
        return result


@pytest.fixture
def canned(monkeypatch: pytest.MonkeyPatch) -> Canned:
    """Replace the trusted command boundary; no process can start."""
    run = Canned()
    monkeypatch.setattr(GitExecutionContext, "run", run)
    return run


def _context() -> GitExecutionContext:
    """Build a selected context without executable discovery or a version probe."""
    environment = controlled_environment({"PATH": "C:\\Git\\cmd"}, non_interactive=True)
    return GitExecutionContext(Path("C:\\Git\\cmd\\git.exe"), (2, 56, 0), environment, Path("C:\\"), non_interactive=True)


def test_one_listing_gives_every_commit_with_its_parents(canned: Canned, tmp_path: Path) -> None:
    """A merge has two parents, a root commit none; the listing is read in one call."""
    canned.stdout = f"{_MERGE} {_MAIN} {_SIDE}\n{_SIDE} {_ROOT}\n{_MAIN} {_ROOT}\n{_ROOT}\n"
    graph = _context().commit_graph(_MERGE, cwd=tmp_path)
    assert dict(graph.parents) == {_MERGE: (_MAIN, _SIDE), _SIDE: (_ROOT,), _MAIN: (_ROOT,), _ROOT: ()}
    assert canned.calls == [(("rev-list", "--parents", _MERGE), True)]


@pytest.mark.parametrize("output", [f"{_ROOT}\n\n", " \n", f"{_ROOT}\n{_ROOT}\n", f"{_SIDE} {_ROOT}\n"])
def test_a_line_without_a_commit_a_repeated_commit_or_an_unlisted_parent_is_untrusted(output: str) -> None:
    """Each line names one new commit, then its parents, each of which has its own line."""
    with pytest.raises(GitPolicyError, match="commit graph"):
        parse_commit_graph(output)


def test_the_graph_is_read_only() -> None:
    """The parents mapping cannot be changed by a later reader."""
    graph = parse_commit_graph(f"{_ROOT}\n")
    assert graph == CommitGraph({_ROOT: ()})
    with pytest.raises(TypeError):
        cast("dict[str, tuple[str, ...]]", graph.parents)[_SIDE] = ()


def test_head_commit_reads_one_verified_commit(canned: Canned, tmp_path: Path) -> None:
    """The HEAD commit is asked for once, peeled to a commit."""
    canned.stdout = f"{_MAIN}\n"
    assert _context().head_commit(cwd=tmp_path) == _MAIN
    assert canned.calls == [(("rev-parse", "--verify", "--quiet", "HEAD^{commit}"), False)]


def test_an_unborn_head_is_a_missing_revision(canned: Canned, tmp_path: Path) -> None:
    """Exit 1 with no output, as Git 2.56 answers in a repository without commits."""
    canned.returncode = _UNBORN
    with pytest.raises(GitRevisionNotFoundError) as caught:
        _context().head_commit(cwd=tmp_path)
    assert caught.value.revision == "HEAD"


def test_exit_1_with_a_diagnostic_stays_a_command_error(canned: Canned, tmp_path: Path) -> None:
    """Exit 1 is an unborn HEAD only when Git wrote nothing at all; a diagnostic survives in the command error."""
    canned.returncode, canned.stderr = _UNBORN, "error: unable to read HEAD\n"
    with pytest.raises(GitCommandError, match="Git exited 1: error: unable to read HEAD") as caught:
        _context().head_commit(cwd=tmp_path)
    assert not isinstance(caught.value, GitRevisionNotFoundError)
    assert caught.value.result.stderr == canned.stderr


@pytest.mark.parametrize(("status", "stdout"), [(_FATAL, ""), (_UNBORN, "noise\n"), (0, ""), (0, f"{_MAIN} {_SIDE}\n")])
def test_any_other_head_answer_is_a_command_or_policy_failure(status: int, stdout: str, canned: Canned, tmp_path: Path) -> None:
    """Another status stays a Git command error; an answer that is not one commit is untrusted output."""
    canned.returncode, canned.stdout = status, stdout
    with pytest.raises(GitPolicyError) as caught:
        _context().head_commit(cwd=tmp_path)
    assert not isinstance(caught.value, GitRevisionNotFoundError)
    assert isinstance(caught.value, GitCommandError) is (status != 0)


def test_the_simulation_writes_the_listing_real_git_gives(git_sandbox: GitSandbox) -> None:
    """Children before parents, one line per reachable commit, read through the production parser."""
    git = git_sandbox.context()
    history = git.facts.history
    root = history.commit("c1")
    main_line, side = history.commit("c2", root), history.commit("s1", root)
    history.head = history.commit("m1", main_line, side)
    history.commit("x1", root)
    assert history.listing("HEAD") == "m1 c2 s1\ns1 c1\nc2 c1\nc1\n"
    assert git.commit_graph("HEAD", cwd=git_sandbox.home) == parse_commit_graph(history.listing("HEAD"))
    assert git.head_commit(cwd=git_sandbox.home) == "m1"
    assert history.calls == [("commit_graph", "HEAD"), ("head_commit",)]
    history.head = None
    with pytest.raises(GitRevisionNotFoundError):
        git.head_commit(cwd=git_sandbox.home)


# eof
