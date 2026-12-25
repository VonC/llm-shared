"""The three classes of differences of a worktree, and what a release refuses.

Step 8 of v0.14.0 build-release-lifecycle.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tools.release_workflow.git_queries import StatusRecord
from tools.release_workflow.lifecycle.dirty import (
    DirtyError,
    KeptWork,
    assess,
    read_exemptions,
)

if TYPE_CHECKING:
    import re
    from pathlib import Path

_INVALID = 2
MANAGED = frozenset({"version.txt", "pom.xml", "docs/CHANGELOG.provenance.json"})
STAGED = StatusRecord("src/a.py", "A.")
UNTRACKED = StatusRecord("notes.txt", "??")


def _patterns(root: Path, *lines: str, ending: str = "\n") -> tuple[re.Pattern[str], ...]:
    """Write `.exempt-files` and read it."""
    (root / ".exempt-files").write_bytes("".join(f"{line}{ending}" for line in lines).encode())
    return read_exemptions(root)


def _refusal(*status: StatusRecord, exempt: tuple[re.Pattern[str], ...] = (), allowed: bool = True) -> str:
    """Return the message that refuses these differences, by default with the option given."""
    with pytest.raises(DirtyError) as caught:
        assess(status, MANAGED, exempt, allowed=allowed)
    assert caught.value.exit_code == _INVALID
    return str(caught.value)


def test_clean_worktree_keeps_nothing() -> None:
    """Without a difference there is nothing to list."""
    kept = assess((), MANAGED, (), allowed=False)
    assert kept == KeptWork()
    assert kept.describe() == ()


@pytest.mark.parametrize("code", ["M.", ".M", "MM", "A.", "D.", ".D", "??"])
def test_managed_difference_refuses(code: str) -> None:
    """A staged, unstaged or untracked difference of a managed path refuses, even with the option."""
    message = _refusal(StatusRecord("pom.xml", code), STAGED)
    assert f"pom.xml ({code}); prepare and commit them first" in message
    assert STAGED.path not in message


def test_managed_path_is_never_exempt(tmp_path: Path) -> None:
    """A pattern matching a managed path covers nothing."""
    exempt = _patterns(tmp_path, r"version\.txt")
    assert "version.txt (.M)" in _refusal(StatusRecord("version.txt", ".M"), exempt=exempt)


def test_managed_names_ignore_case() -> None:
    """Git may spell a managed path otherwise than the configuration."""
    assert "docs/changelog.Provenance.json (.M)" in _refusal(StatusRecord("docs/changelog.Provenance.json", ".M"))


@pytest.mark.parametrize("record", [
    StatusRecord("old.xml", "R.", original="pom.xml"), StatusRecord("copy.xml", "C.", original="pom.xml"),
    StatusRecord("pom.xml", "R.", original="old.xml"),
], ids=["renamed away", "copied", "renamed onto"])
def test_rename_or_copy_of_a_managed_path_refuses(record: StatusRecord, tmp_path: Path) -> None:
    """One managed side is enough, whatever the option and the patterns say."""
    message = _refusal(record, exempt=_patterns(tmp_path, r"\.xml"))
    assert f"{record.path} ({record.code}, from {record.original}); prepare and commit them first" in message


def test_unrelated_differences_need_the_option() -> None:
    """Without the option, every unrelated path is named with the option that would keep it."""
    message = _refusal(STAGED, UNTRACKED, allowed=False)
    assert "src/a.py (A.), notes.txt (??)" in message
    assert "--allow-unrelated-dirty" in message


def test_option_keeps_unrelated_differences() -> None:
    """With the option, the release goes on and lists what it leaves out."""
    moved = StatusRecord("src/c.py", "R.", original="src/b.py")
    kept = assess((STAGED, UNTRACKED, moved), MANAGED, (), allowed=True)
    assert kept == KeptWork(unrelated=(STAGED, UNTRACKED, moved))
    assert kept.describe() == ("left out of the release: src/a.py (A.)", "left out of the release: notes.txt (??)",
                               "left out of the release: src/c.py (R., from src/b.py)")


def test_unmerged_path_is_refused_despite_the_option() -> None:
    """An unmerged path has no single index entry to keep."""
    message = _refusal(STAGED, StatusRecord("src/b.py", "UU", unmerged=True))
    assert "unmerged paths cannot be left as they are: src/b.py (UU); resolve them first" in message


def test_exempt_differences_do_not_count(tmp_path: Path) -> None:
    """Paths matching a line are listed, and refuse nothing without the option."""
    exempt = _patterns(tmp_path, "# generated", "", "  ", r"build/.*", r"\.log", ending="\r\n")
    status = (StatusRecord("build/out.bin", ".M"), StatusRecord("deep/run.log", "??"))
    kept = assess(status, MANAGED, exempt, allowed=False)
    assert kept == KeptWork(exempt=status)
    assert kept.describe() == ("exempt by .exempt-files: build/out.bin (.M)", "exempt by .exempt-files: deep/run.log (??)")


def test_rename_is_exempt_only_with_both_sides(tmp_path: Path) -> None:
    """A pattern about the new name says nothing about the file that is gone."""
    exempt = _patterns(tmp_path, r"\.log")
    both, one = StatusRecord("b.log", "R.", original="a.log"), StatusRecord("a.log", "R.", original="src/a.py")
    assert assess((both, one), MANAGED, exempt, allowed=True) == KeptWork((both,), (one,))


@pytest.mark.parametrize(("line", "path", "matches"), [
    (r"\.log", "run.log", True), (r"\.log", "run.log.txt", False), (r"\.log", "a.log/b.log", True), ("a|b", "x/b", True), ("a|b", "b/x", False),
    ("a|ab", "x/ab", True), (r"^run\.log$", "run.log", True), ("^run", "x/run", False), (r"(?<=/)run", "x/run", True),
    (r"(?i)\.LOG", "run.log", True), (r"(?i)(?m)[.]log", "run.LOG", True), (r"(?i)(?m)[.]log", "run.LOG.txt", False),
    (r"(?x) \.log # logs", "run.log", True), (r"(?i)(?x) [.]log # logs", "run.LOG", True), (r"(?i)(?x) [.]log # logs", "run.LOG.txt", False),
    (r"(?#logs)(?ix) [.]log # logs", "run.LOG", True),
])
def test_line_is_searched_at_the_end_of_the_path(tmp_path: Path, line: str, path: str, *, matches: bool) -> None:
    """A match that reaches the end of the path exempts it, whatever flags, comments and anchors the line holds."""
    record = StatusRecord(path, "??")
    kept = assess((record,), MANAGED, _patterns(tmp_path, line), allowed=True)
    assert kept == (KeptWork(exempt=(record,)) if matches else KeptWork(unrelated=(record,)))


@pytest.mark.parametrize("line", ["(", "a)|(b"])
def test_invalid_line_is_refused(tmp_path: Path, line: str) -> None:
    """A line that is no expression by itself is named with its number."""
    with pytest.raises(DirtyError) as caught:
        _patterns(tmp_path, "# comment", line)
    assert caught.value.exit_code == _INVALID
    assert f".exempt-files line 2, {line!r}, is not a regular expression" in str(caught.value)


def test_missing_or_marked_file_is_read(tmp_path: Path) -> None:
    """Without the file nothing is exempt, and a byte-order mark is no part of the first line."""
    assert read_exemptions(tmp_path) == ()
    pattern, = _patterns(tmp_path, "\ufeffrun")
    assert pattern.search("run") is not None


def test_undecodable_file_is_refused(tmp_path: Path) -> None:
    """Another encoding is refused rather than guessed."""
    (tmp_path / ".exempt-files").write_bytes(b"caf\xe9\n")
    with pytest.raises(DirtyError, match="is not valid UTF-8"):
        read_exemptions(tmp_path)


# eof
