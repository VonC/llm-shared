"""Entry parsing and the all-or-nothing replacement of owned entries under `index.lock`.

Step 3 of v0.14.0 build-release-lifecycle: entries are compared before any
change, an exception removes the lock this call created, and a lock left by a
killed run, or held by another command, is reported and never deleted. A
killed run is the copy of the Git directory taken at that moment.
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.git_vector_support import ID_A, ID_B, ID_C
from tools.release_workflow import git_index
from tools.release_workflow.git import GitCommandError
from tools.release_workflow.git_environment import GitPolicyError
from tools.release_workflow.git_index import (
    IndexChange,
    IndexConflict,
    IndexConflictError,
    IndexEntry,
    IndexLockedError,
    IndexUpdate,
    index_records,
    parse_entries,
)

if TYPE_CHECKING:
    from tests.unit.tools.release_workflow.git_vector_support import GitCall, VectorGit

_OLD, _NEW = IndexEntry("100644", ID_A), IndexEntry("100644", ID_B)
_CHANGES = [IndexChange("a", _OLD, _NEW), IndexChange("gone", _OLD, None), IndexChange("new", None, _NEW)]
_LISTING = f"100644 {ID_A} 0\ta\x00100644 {ID_A} 0\tgone\0"


def _prepare(call: GitCall) -> None:
    """Write the changed private index, as `update-index` does."""
    path = Path(call.environment["GIT_INDEX_FILE"])
    path.write_bytes(path.read_bytes() + b" + owned changes")


def _update(recorder: VectorGit) -> IndexUpdate:
    """Declare a successful update of the three owned paths."""
    recorder.reply("ls-files", _LISTING)
    recorder.reply("update-index", effect=_prepare)
    return IndexUpdate(recorder.context(), recorder.root)


def _files(recorder: VectorGit) -> dict[str, bytes]:
    """Return the files of the Git directory with their content."""
    return {path.name: path.read_bytes() for path in (recorder.root / ".git").iterdir()}


def test_owned_entries_are_replaced_together(vector_git: VectorGit) -> None:
    """The prepared copy, which kept every other entry, replaces the index in one rename."""
    _update(vector_git).apply(_CHANGES)
    assert _files(vector_git) == {"index": b"original index + owned changes"}
    read, write = vector_git.calls[1:]
    assert read.words == ("ls-files", "--stage", "-z", "--")
    assert write.words == ("update-index", "-z", "--index-info")
    assert write.stream == f"0 {'0' * 40}\tgone\x00100644 {ID_B}\ta\x00100644 {ID_B}\tnew\0".encode()
    assert write.option_values["core.splitIndex"] == "false"
    assert not list(Path(write.option_values["core.hooksPath"]).parent.glob("*"))


def test_the_lock_is_held_while_git_runs(vector_git: VectorGit) -> None:
    """No other command can write the index between the comparison and the replacement."""
    held: list[bool] = []
    vector_git.reply("ls-files", _LISTING, effect=lambda _call: held.append((vector_git.root / ".git/index.lock").exists()))
    _update(vector_git).apply(_CHANGES)
    assert held == [True]


def test_no_change_takes_no_lock(vector_git: VectorGit) -> None:
    """An empty update starts nothing."""
    IndexUpdate(vector_git.context(), vector_git.root).apply([])
    assert not vector_git.calls


def test_a_differing_entry_changes_nothing(vector_git: VectorGit) -> None:
    """Every conflict is named with its expected and found entries, an unmerged one included."""
    vector_git.reply("ls-files", f"100644 {ID_C} 0\ta\x00100644 {ID_A} 1\tgone\x00100644 {ID_B} 2\tgone\0")
    with pytest.raises(IndexConflictError, match="a, gone") as caught:
        IndexUpdate(vector_git.context(), vector_git.root).apply(_CHANGES)
    assert caught.value.conflicts == (
        IndexConflict("a", _OLD, IndexEntry("100644", ID_C)), IndexConflict("gone", _OLD, IndexEntry("100644", ID_A, 1)),
    )
    assert _files(vector_git) == {"index": b"original index"}


@pytest.mark.parametrize(("listed", "path"), [("d/x", "d"), ("d", "d/x"), ("d", "d/e/x")])
def test_an_unrelated_entry_in_the_way_is_a_conflict(vector_git: VectorGit, listed: str, path: str) -> None:
    """Git would drop it silently, so nothing is written, whichever of the two is the directory."""
    vector_git.reply("ls-files", f"100644 {ID_C} 0\t{listed}\x00100644 {ID_C} 0\tdx\0")
    with pytest.raises(IndexConflictError) as caught:
        IndexUpdate(vector_git.context(), vector_git.root).apply([IndexChange(path, None, _NEW)])
    assert caught.value.conflicts == (IndexConflict(listed, None, IndexEntry("100644", ID_C)),)
    assert not vector_git.named("update-index")
    assert _files(vector_git) == {"index": b"original index"}


@pytest.mark.parametrize(("old", "new"), [("d/x", "d"), ("d", "d/x")])
def test_an_owned_file_and_directory_can_be_exchanged(vector_git: VectorGit, old: str, new: str) -> None:
    """The entry in the way goes first when the same update removes it."""
    vector_git.reply("ls-files", f"100644 {ID_A} 0\t{old}\0")
    vector_git.reply("update-index", effect=_prepare)
    IndexUpdate(vector_git.context(), vector_git.root).apply([IndexChange(new, None, _NEW), IndexChange(old, _OLD, None)])
    assert vector_git.named("update-index")[0].stream == f"0 {'0' * 40}\t{old}\x00100644 {ID_B}\t{new}\0".encode()


@pytest.mark.parametrize("digit_count", [40, 64])
def test_a_removal_alone_has_the_width_of_the_repository(vector_git: VectorGit, digit_count: int) -> None:
    """Git refuses a removal whose zero id has the other length, and no new entry gives it here."""
    entry = IndexEntry("100644", "a" * digit_count)
    vector_git.reply("ls-files", f"100644 {entry.object_id} 0\told\0")
    vector_git.reply("update-index", effect=_prepare)
    IndexUpdate(vector_git.context(), vector_git.root).apply([IndexChange("old", entry, None)])
    assert vector_git.named("update-index")[0].stream == f"0 {'0' * digit_count}\told\0".encode()


def test_an_empty_index_has_nothing_to_remove(vector_git: VectorGit) -> None:
    """An absent entry that stays absent needs no write."""
    vector_git.reply("ls-files")
    IndexUpdate(vector_git.context(), vector_git.root).apply([IndexChange("a", None, None)])
    assert _files(vector_git) == {"index": b"original index"}


@pytest.mark.parametrize("step", ["fstat", "fdopen"])
def test_a_failed_lock_setup_removes_the_lock(vector_git: VectorGit, monkeypatch: pytest.MonkeyPatch, step: str) -> None:
    """The lock exists before Python can use it: a failure in between leaves neither the file nor its descriptor."""
    def refuse(*_arguments: object) -> object:
        raise OSError(step)

    update = _update(vector_git)
    with monkeypatch.context() as patch:
        patch.setattr(git_index.os, step, refuse)
        with pytest.raises(OSError, match=step):
            update.apply(_CHANGES)
    assert _files(vector_git) == {"index": b"original index"}
    update.apply(_CHANGES)
    assert _files(vector_git) == {"index": b"original index + owned changes"}


def test_a_failed_lock_setup_keeps_the_lock_of_another_command(vector_git: VectorGit, monkeypatch: pytest.MonkeyPatch) -> None:
    """Only the file this call created is removed, even when another one takes the name as the descriptor closes."""
    lock, close = vector_git.root / ".git/index.lock", os.close

    def refuse(*_arguments: object) -> object:
        raise OSError

    def close_then_lock(descriptor: int) -> None:
        close(descriptor)
        other = lock.with_name("other")
        other.write_bytes(b"next command")
        other.replace(lock)

    update = _update(vector_git)
    with monkeypatch.context() as patch:
        patch.setattr(git_index.os, "fdopen", refuse)
        patch.setattr(git_index.os, "close", close_then_lock)
        with pytest.raises(OSError):  # noqa: PT011
            update.apply(_CHANGES)
    assert _files(vector_git) == {"index": b"original index", "index.lock": b"next command"}


def test_a_git_failure_removes_the_lock(vector_git: VectorGit) -> None:
    """The index stays as it was and Git can use it again."""
    vector_git.reply("ls-files", _LISTING)
    vector_git.reply("update-index", status=128, stderr="fatal: malformed index info")
    with pytest.raises(GitCommandError, match="malformed"):
        IndexUpdate(vector_git.context(), vector_git.root).apply(_CHANGES)
    assert _files(vector_git) == {"index": b"original index"}


def test_an_interruption_removes_the_lock(vector_git: VectorGit) -> None:
    """Ctrl+C leaves the process alive long enough to clean up."""
    def interrupt(_call: GitCall) -> None:
        raise KeyboardInterrupt

    vector_git.reply("ls-files", effect=interrupt)
    with pytest.raises(KeyboardInterrupt):
        IndexUpdate(vector_git.context(), vector_git.root).apply(_CHANGES)
    assert _files(vector_git) == {"index": b"original index"}


def test_a_failed_rename_removes_the_lock(vector_git: VectorGit, monkeypatch: pytest.MonkeyPatch) -> None:
    """An index another program holds open stays unchanged."""
    def refuse(_path: Path, _target: Path) -> Path:
        raise PermissionError

    update = _update(vector_git)
    monkeypatch.setattr(Path, "replace", refuse)
    with pytest.raises(PermissionError):
        update.apply(_CHANGES)
    assert _files(vector_git) == {"index": b"original index"}


def test_a_lock_created_after_the_rename_is_kept(vector_git: VectorGit, monkeypatch: pytest.MonkeyPatch) -> None:
    """Only the file this call created is removed, not the next command's lock."""
    rename = Path.replace

    def rename_then_lock(path: Path, target: Path) -> Path:
        published = rename(path, target)
        path.write_bytes(b"next command")
        return published

    update = _update(vector_git)
    monkeypatch.setattr(Path, "replace", rename_then_lock)
    update.apply(_CHANGES)
    assert _files(vector_git) == {"index": b"original index + owned changes", "index.lock": b"next command"}


@pytest.mark.parametrize("boundary", ["created", "written"])
def test_a_killed_run_leaves_a_lock_the_next_one_reports(vector_git: VectorGit, monkeypatch: pytest.MonkeyPatch, boundary: str) -> None:
    """A fresh run on the disk of the killed one names the lock, keeps it and leaves the index intact."""
    git_directory, killed = vector_git.root / ".git", vector_git.root / "killed"

    def copy(_call: GitCall) -> None:
        shutil.copytree(git_directory, killed)

    if boundary == "created":
        vector_git.reply("ls-files", _LISTING, effect=copy)
    else:
        rename = Path.replace

        def copy_then_rename(path: Path, target: Path) -> Path:
            shutil.copytree(git_directory, killed)
            return rename(path, target)

        monkeypatch.setattr(Path, "replace", copy_then_rename)
    _update(vector_git).apply(_CHANGES)
    shutil.rmtree(git_directory)
    killed.rename(git_directory)
    left = {"index": b"original index", "index.lock": b"" if boundary == "created" else b"original index + owned changes"}
    assert _files(vector_git) == left
    calls = len(vector_git.calls)
    with pytest.raises(IndexLockedError, match="delete it, then try again") as caught:
        IndexUpdate(vector_git.context(), vector_git.root).apply(_CHANGES)
    assert caught.value.lock == git_directory / "index.lock"
    assert _files(vector_git) == left
    assert [call.words[0] for call in vector_git.calls[calls:]] == ["rev-parse"]


def test_an_absent_index_is_an_empty_one(vector_git: VectorGit) -> None:
    """The first entry of a repository without an index creates it."""
    def create(call: GitCall) -> None:
        Path(call.environment["GIT_INDEX_FILE"]).write_bytes(b"created")

    (vector_git.root / ".git/index").unlink()
    vector_git.reply("ls-files")
    vector_git.reply("update-index", effect=create)
    IndexUpdate(vector_git.context(), vector_git.root).apply([IndexChange("new", None, _NEW)])
    assert _files(vector_git) == {"index": b"created"}


def test_entries_are_read_by_exact_path() -> None:
    """Descendants of a path are left out, and names keep a tab, a newline and accents."""
    output = f"100644 {ID_A} 0\td/x\x00100755 {ID_B} 0\té\t\n\0"
    assert parse_entries(["d", "é\t\n"], output) == {"d": None, "é\t\n": IndexEntry("100755", ID_B)}


@pytest.mark.parametrize("record", ["junk", f"100644 {ID_A}\ta", f"100644 {ID_A} x\ta", "100644 short 0\ta"])
def test_a_malformed_entry_is_refused(record: str) -> None:
    """An unreadable record is never an absent entry."""
    with pytest.raises(GitPolicyError):
        parse_entries(["a"], f"{record}\0")


@pytest.mark.parametrize(("path", "entry"), [
    ("", _OLD), ("a\0b", None), ("a", IndexEntry("100644", ID_A, 1)), ("a", IndexEntry("0", ID_A)), ("a", IndexEntry("100644", "0" * 40)),
])
def test_an_invalid_change_writes_no_record(path: str, entry: IndexEntry | None) -> None:
    """A name that would start another record, a stage and an unknown mode are refused."""
    with pytest.raises(GitPolicyError):
        index_records({path: entry}, width=40)


@pytest.mark.parametrize("entries", [{"d": _NEW, "d/x": _NEW}, {"a": IndexEntry("100644", "a" * 64)}])
def test_entries_that_cannot_stand_together_are_refused(entries: dict[str, IndexEntry]) -> None:
    """A path is not a file and a directory, and an id has the length of its repository."""
    with pytest.raises(GitPolicyError):
        index_records(entries, width=40)


def test_a_removal_has_the_width_of_the_object_format() -> None:
    """A SHA-256 repository needs a 64-digit zero id beside its own ids."""
    records = index_records({"old": None, "new": IndexEntry("100644", "a" * 64)}, width=64)
    assert records.startswith(f"0 {'0' * 64}\told\0".encode())


# eof
