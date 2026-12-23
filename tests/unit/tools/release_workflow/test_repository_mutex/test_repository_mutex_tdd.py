"""Prove the mutex worktrees share: its name, its two attempts, its message and its failure.

Step 2 of v0.14.0 build-release-lifecycle (design decision Q20). The Windows
functions are fake, so no case waits: they log each wait bound and answer as
declared.
"""

from __future__ import annotations

from typing import TYPE_CHECKING
from unittest.mock import MagicMock

import pytest

from tools.release_workflow import windows_process
from tools.release_workflow.repository_mutex import (
    REPOSITORY_WAIT_MS,
    mutex_name,
    repository_mutex,
)
from tools.release_workflow.windows_process import MutexBusyError

if TYPE_CHECKING:
    from pathlib import Path

    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

_FREE, _BUSY, _FAILED = 0, 0x102, 0xFFFFFFFF
_MINUTE_MS = 60_000


def _windows(monkeypatch: pytest.MonkeyPatch, *answers: int) -> MagicMock:
    """Answer each wait in turn."""
    api = MagicMock()
    api.CreateMutexW.return_value = 1
    api.WaitForSingleObject.side_effect = answers
    monkeypatch.setattr(windows_process, "_kernel", lambda: api)
    return api


def _bounds(api: MagicMock) -> list[int]:
    """Return the bound of each wait."""
    return [call.args[1] for call in api.WaitForSingleObject.call_args_list]


def test_linked_worktrees_share_one_name_and_repositories_do_not(linked_sandbox: GitSandbox, tmp_path: Path) -> None:
    """The name follows the common Git directory's identity, whatever its spelling."""
    common = linked_sandbox.home / "A" / ".git"
    from_worktree = common / "worktrees" / ".." / ".." / ".git"
    other = tmp_path / "other" / ".git"
    other.mkdir(parents=True)
    assert mutex_name(common) == mutex_name(from_worktree)
    assert mutex_name(common) != mutex_name(other)
    assert mutex_name(common).startswith("Global\\llm-shared-release-repository-")


def test_a_free_mutex_is_taken_without_waiting_or_saying_so(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """One attempt without a wait, no output, and a release after the body."""
    api = _windows(monkeypatch, _FREE)
    with repository_mutex(tmp_path):
        api.ReleaseMutex.assert_not_called()
    api.ReleaseMutex.assert_called_once_with(1)
    assert api.CreateMutexW.call_args.args[2] == mutex_name(tmp_path)
    assert _bounds(api) == [0]
    assert capsys.readouterr() == ("", "")


def test_a_held_mutex_is_announced_once_then_waited_for(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """One stderr line, then the default bound of one minute."""
    api = _windows(monkeypatch, _BUSY, _FREE)
    with repository_mutex(tmp_path):
        assert capsys.readouterr() == ("", f"Another release operation is using {tmp_path}; waiting up to 60 seconds.\n")
    assert (_bounds(api), REPOSITORY_WAIT_MS) == ([0, _MINUTE_MS], _MINUTE_MS)
    api.ReleaseMutex.assert_called_once_with(1)


def test_a_timeout_is_a_contention_failure(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The body never runs, nothing is released, and the caller's bound is the one used."""
    api = _windows(monkeypatch, _BUSY, _BUSY)
    with pytest.raises(MutexBusyError, match=r"still holds .+ after 2\.5 seconds; try again"), repository_mutex(tmp_path, wait_ms=2500):
        pytest.fail("the body must not run")
    assert _bounds(api) == [0, 2500]
    api.ReleaseMutex.assert_not_called()


@pytest.mark.parametrize("wait_ms", [-1, _MINUTE_MS + 1, 0xFFFFFFFF])
def test_a_wait_outside_one_minute_is_refused_before_windows(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, wait_ms: int) -> None:
    """A negative bound would reach Windows as an endless wait; the mutex is not even opened."""
    api = _windows(monkeypatch)
    with pytest.raises(ValueError, match=f"between 0 and 60000 milliseconds, not {wait_ms}"), repository_mutex(tmp_path, wait_ms=wait_ms):
        pytest.fail("the body must not run")
    api.CreateMutexW.assert_not_called()


def test_no_wait_at_all_is_a_valid_bound(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Zero still makes both attempts, neither of which waits."""
    api = _windows(monkeypatch, _BUSY, _BUSY)
    with pytest.raises(MutexBusyError, match="after 0 seconds"), repository_mutex(tmp_path, wait_ms=0):
        pytest.fail("the body must not run")
    assert _bounds(api) == [0, 0]


def test_an_unusable_mutex_is_not_contention(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """A failed wait stops at once, without the waiting line."""
    api = _windows(monkeypatch, _FAILED)
    with pytest.raises(OSError, match="mutex unavailable") as caught, repository_mutex(tmp_path):
        pytest.fail("the body must not run")
    assert not isinstance(caught.value, MutexBusyError)
    assert (_bounds(api), capsys.readouterr().err) == ([0], "")


def test_a_contention_raised_by_the_body_is_not_taken_for_ours(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A nested mutex's failure passes through, and this mutex is released."""
    api = _windows(monkeypatch, _FREE)
    msg = "nested"
    with pytest.raises(MutexBusyError, match="nested"), repository_mutex(tmp_path):
        raise MutexBusyError(msg)
    assert _bounds(api) == [0]
    api.ReleaseMutex.assert_called_once_with(1)


# eof
