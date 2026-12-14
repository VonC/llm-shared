"""Path status of candidate files: one status call, explicit flags and one parser.

Step 1 of v0.14.0 changelog-management. `path_status` makes one
`git status --porcelain=v1 -z --untracked-files=all --ignored=traditional
--no-renames -- <paths>` call for all paths and none for an empty list. The
explicit flags override `status.showUntrackedFiles=no` and a global excludes
file, so every untracked or ignored candidate prints a record; a candidate
with no record, under no returned directory record, is tracked and clean.
One parser classifies clean tracked, staged only, unstaged only, staged plus
unstaged, untracked and ignored untracked. A returned directory record, such
as the matching mode's `!! docs/`, covers every candidate below it, so a
candidate under an ignored `docs/` is never clean tracked; those records are
the bytes Git 2.56 printed for `docs/CHANGELOG.v0.1.0-v0.2.0.md` with `docs/`
in `.gitignore`. A file removed from the index but kept on disk gets two
records, `D ` then `??` or `!!` (code review round 1): they combine into one
untracked or ignored state that keeps the staged deletion, and any other
repeated path is refused. The repository simulation answers from declared states
through the same parser, honouring the production flags as Git does.
"""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from tools.release_workflow.git import (
    GitExecutionContext,
    PathStatus,
    parse_path_status,
)
from tools.release_workflow.git_environment import (
    ConfigEntry,
    GitPolicyError,
    controlled_environment,
)

if TYPE_CHECKING:
    from collections.abc import Sequence

    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

_CANDIDATE = "docs/CHANGELOG.v0.1.0-v0.2.0.md"
_FLAGS = ("status", "--porcelain=v1", "-z", "--untracked-files=all", "--ignored=traditional", "--no-renames", "--")
_CLEAN = PathStatus(tracked=True, staged=False, unstaged=False, ignored=False)
_UNTRACKED = PathStatus(tracked=False, staged=False, unstaged=False, ignored=False)
_IGNORED = PathStatus(tracked=False, staged=False, unstaged=False, ignored=True)


def _context() -> GitExecutionContext:
    """Build a selected context without executable discovery or a version probe."""
    environment = controlled_environment({"PATH": "C:\\Git\\cmd"}, non_interactive=True)
    return GitExecutionContext(Path("C:\\Git\\cmd\\git.exe"), (2, 56, 0), environment, Path("C:\\"), non_interactive=True)


@pytest.fixture
def status_calls(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, ...]]:
    """Answer every `run` with the one ignored record of the candidate and record the arguments."""
    calls: list[tuple[str, ...]] = []

    def run(_self: GitExecutionContext, arguments: Sequence[str], *, cwd: Path) -> subprocess.CompletedProcess[str]:
        del cwd
        calls.append(tuple(arguments))
        return subprocess.CompletedProcess(list(arguments), 0, f"!! {_CANDIDATE}\0", "")

    monkeypatch.setattr(GitExecutionContext, "run", run)
    return calls


def test_one_call_with_explicit_flags_for_every_path(status_calls: list[tuple[str, ...]], tmp_path: Path) -> None:
    """All candidates go into one call; the flags do not depend on the user's status configuration."""
    found = _context().path_status([_CANDIDATE, "docs/CHANGELOG.v0.3.0-v0.4.0.md"], cwd=tmp_path)
    assert status_calls == [(*_FLAGS, _CANDIDATE, "docs/CHANGELOG.v0.3.0-v0.4.0.md")]
    assert found == {_CANDIDATE: _IGNORED, "docs/CHANGELOG.v0.3.0-v0.4.0.md": _CLEAN}


def test_an_empty_list_starts_no_call(status_calls: list[tuple[str, ...]], tmp_path: Path) -> None:
    """No candidate, no Git process."""
    assert _context().path_status([], cwd=tmp_path) == {}
    assert status_calls == []


@pytest.mark.parametrize(("record", "expected"), [
    ("", _CLEAN),
    (f"M  {_CANDIDATE}\0", PathStatus(tracked=True, staged=True, unstaged=False, ignored=False)),
    (f" M {_CANDIDATE}\0", PathStatus(tracked=True, staged=False, unstaged=True, ignored=False)),
    (f"MM {_CANDIDATE}\0", PathStatus(tracked=True, staged=True, unstaged=True, ignored=False)),
    (f"?? {_CANDIDATE}\0", _UNTRACKED),
    (f"!! {_CANDIDATE}\0", _IGNORED),
])
def test_one_parser_classifies_every_state(record: str, expected: PathStatus) -> None:
    """Each two-letter code gives its own state; no record at all is clean tracked."""
    assert parse_path_status([_CANDIDATE], record) == {_CANDIDATE: expected}


@pytest.mark.parametrize("record", [f"!! {_CANDIDATE}\0", "!! docs/\0"])
def test_a_candidate_under_an_ignored_docs_directory_is_never_clean(record: str) -> None:
    """The traditional mode names the file; the matching mode names only `docs/`, which covers its descendants."""
    found = parse_path_status([_CANDIDATE, "docs/nested/CHANGELOG.v0.3.0-v0.4.0.md", "CHANGELOG.md"], record)
    assert found[_CANDIDATE] == _IGNORED
    assert found["CHANGELOG.md"] == _CLEAN
    if record == "!! docs/\0":
        assert found["docs/nested/CHANGELOG.v0.3.0-v0.4.0.md"] == _IGNORED


@pytest.mark.parametrize(("second", "ignored"), [("??", False), ("!!", True)])
def test_a_path_removed_from_the_index_keeps_its_staged_deletion(second: str, *, ignored: bool) -> None:
    """`git rm --cached` prints the staged deletion, then `??` or `!!` for the kept file: one untracked or ignored state, staged."""
    found = parse_path_status([_CANDIDATE], f"D  {_CANDIDATE}\0{second} {_CANDIDATE}\0")
    assert found == {_CANDIDATE: PathStatus(tracked=False, staged=True, unstaged=False, ignored=ignored)}


@pytest.mark.parametrize("output", [f"M  {_CANDIDATE}\0 M {_CANDIDATE}\0", f"?? {_CANDIDATE}\0!! {_CANDIDATE}\0",
                                    f"?? {_CANDIDATE}\0D  {_CANDIDATE}\0"])
def test_any_other_repeated_path_is_untrusted_output(output: str) -> None:
    """Only a tracked record followed by an untracked or ignored one names the same path twice."""
    with pytest.raises(GitPolicyError, match=f"status path '{_CANDIDATE}' twice"):
        parse_path_status([_CANDIDATE], output)


@pytest.mark.parametrize("output", [f"!! {_CANDIDATE}", "!!\0", f"!!x{_CANDIDATE}\0", "!! \0"])
def test_malformed_records_are_untrusted_output(output: str) -> None:
    """A record that is not two status letters, one space and a path, NUL-terminated, is refused."""
    with pytest.raises(GitPolicyError, match="status records"):
        parse_path_status([_CANDIDATE], output)


@pytest.mark.parametrize("hidden", [False, True])
def test_the_simulation_answers_declared_states_whatever_the_configuration(git_sandbox: GitSandbox, *, hidden: bool) -> None:
    """With `status.showUntrackedFiles=no` configured, the explicit flags still report untracked and ignored candidates."""
    root = git_sandbox.home / "B"
    if hidden:
        git_sandbox.configure(root, ConfigEntry("local", f"file:{root / '.git/config'}", "status.showuntrackedfiles", "no"))
    git = git_sandbox.context()
    history = git.facts.history
    history.status("docs/", "!!")
    history.status("staged.md", "M ")
    history.status("new.md", "??")
    paths = [_CANDIDATE, "staged.md", "new.md", "clean.md"]
    assert git.path_status(paths, cwd=root) == {
        _CANDIDATE: _IGNORED, "staged.md": PathStatus(tracked=True, staged=True, unstaged=False, ignored=False),
        "new.md": _UNTRACKED, "clean.md": _CLEAN,
    }
    assert history.calls == [("path_status", *paths)]
    assert git.path_status([], cwd=root) == {}
    assert len(history.calls) == 1


def test_the_simulation_hides_untracked_records_without_the_explicit_flag(git_sandbox: GitSandbox, monkeypatch: pytest.MonkeyPatch) -> None:
    """Were production to drop `--untracked-files=all` and `--ignored`, the configured `no` would hide the untracked candidate as Git does."""
    root = git_sandbox.home / "B"
    git_sandbox.configure(root, ConfigEntry("local", f"file:{root / '.git/config'}", "status.showuntrackedfiles", "no"))

    def implicit(_self: GitExecutionContext, paths: Sequence[str]) -> list[str]:
        return ["status", "--porcelain=v1", "-z", "--", *paths]

    monkeypatch.setattr(GitExecutionContext, "_status_arguments", implicit)
    git = git_sandbox.context()
    git.facts.history.status("new.md", "??")
    git.facts.history.status("old.md", "!!")
    assert git.path_status(["new.md", "old.md"], cwd=root) == {"new.md": _CLEAN, "old.md": _CLEAN}


# eof
