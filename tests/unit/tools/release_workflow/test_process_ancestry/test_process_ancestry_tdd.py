"""Prove the parent chain: its order, where it ends, and what it says about facts it cannot read.

Step 2 of v0.14.0 build-release-lifecycle. A declared process table gives the
chain without any process. The native table is driven through fake Windows
functions that fill its buffers as Windows does, refusals included; one case
reads this process's own parent, starting nothing.
"""

from __future__ import annotations

import ctypes
import os
import struct
from dataclasses import dataclass, field
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any

import pytest

from tools.release_workflow import process_ancestry
from tools.release_workflow.process_ancestry import (
    NATIVE,
    Ancestor,
    NativeTable,
    ProcessEntry,
    ancestors,
)
from tools.release_workflow.windows_process import (
    ProcessIdentity,
    ProcessState,
    process_state,
)

if TYPE_CHECKING:
    from collections.abc import Mapping

_ENGINE, _REDIRECTOR, _OWNER, _CONSOLE = 40, 30, 20, 10
_REFUSED = -1073741790  # STATUS_ACCESS_DENIED
_WRONG_LENGTH = -1073741820  # STATUS_INFO_LENGTH_MISMATCH
_CREATED = (3 << 32) | 7
_HEADER = 16


def _entry(pid: int, created: int, parent: int, command_line: str | None = "run") -> ProcessEntry:
    """Declare one process of the table."""
    return ProcessEntry(Ancestor(ProcessIdentity(pid, created), f"C:\\{pid}.exe", command_line), parent)


@dataclass
class _Table:
    """A declared process table that logs what it is asked."""

    entries: Mapping[int, ProcessEntry]
    asked: list[int] = field(default_factory=list[int])

    def current(self) -> int:
        """Start from the engine."""
        return _ENGINE

    def read(self, pid: int) -> ProcessEntry | None:
        """Return the declared process, or nothing."""
        self.asked.append(pid)
        return self.entries.get(pid)


def _chain(*entries: ProcessEntry) -> _Table:
    """Index declared processes by their id."""
    return _Table({entry.process.identity.pid: entry for entry in entries})


def _pids(table: _Table) -> list[int]:
    """Return the ids of the chain."""
    return [ancestor.identity.pid for ancestor in ancestors(table=table)]


def test_the_chain_is_nearest_first_and_leaves_the_current_process_out() -> None:
    """Each ancestor once, with its identity, executable and command line, each process read once."""
    table = _chain(_entry(_ENGINE, 9, _REDIRECTOR), _entry(_REDIRECTOR, 8, _OWNER), _entry(_OWNER, 7, _CONSOLE, "cmd /c x"), _entry(_CONSOLE, 7, 0))
    found = ancestors(table=table)
    assert [ancestor.identity for ancestor in found] == [ProcessIdentity(_REDIRECTOR, 8), ProcessIdentity(_OWNER, 7), ProcessIdentity(_CONSOLE, 7)]
    assert found[1] == Ancestor(ProcessIdentity(_OWNER, 7), "C:\\20.exe", "cmd /c x")
    assert table.asked == [_ENGINE, _REDIRECTOR, _OWNER, _CONSOLE]


def test_a_parent_younger_than_its_child_is_a_reused_id_and_ends_the_chain() -> None:
    """The process now under that id did not start the child, and its own ancestors are not ours."""
    assert _pids(_chain(_entry(_ENGINE, 9, _REDIRECTOR), _entry(_REDIRECTOR, 8, _OWNER), _entry(_OWNER, 10, _CONSOLE), _entry(_CONSOLE, 1, 0))) == [_REDIRECTOR]


@pytest.mark.parametrize("table", [
    _chain(_entry(_ENGINE, 9, _REDIRECTOR), _entry(_REDIRECTOR, 8, _OWNER)),
    _chain(_entry(_ENGINE, 9, _REDIRECTOR), _entry(_REDIRECTOR, 8, 0)),
    _chain(_entry(_ENGINE, 9, _REDIRECTOR), _entry(_REDIRECTOR, 9, _ENGINE)),
    _chain(_entry(_ENGINE, 9, _REDIRECTOR), _entry(_REDIRECTOR, 9, _REDIRECTOR)),
], ids=["unreadable-parent", "no-parent", "cycle", "own-parent"])
def test_the_chain_ends_where_no_further_parent_can_be_proved(table: _Table) -> None:
    """A parent that cannot be read, none at all, or one already seen stops the walk."""
    assert _pids(table) == [_REDIRECTOR]


def test_an_unreadable_command_line_is_unknown() -> None:
    """The ancestor stays in the chain with `None`, which equals no text."""
    owner = ancestors(table=_chain(_entry(_ENGINE, 9, _OWNER), _entry(_OWNER, 8, 0, None)))[0]
    assert (owner.identity.pid, owner.command_line) == (_OWNER, None)


def test_an_unreadable_current_process_is_an_error() -> None:
    """An empty chain would say that this process has no ancestor."""
    with pytest.raises(OSError, match="Cannot read the current Windows process"):
        ancestors(table=_chain())


@dataclass
class _Windows:
    """Fake Windows functions that describe one process and refuse what the case says."""

    text: bytes = 'cmd /c "é"'.encode("utf-16-le")
    refuse: str = ""
    length: int | None = None
    closed: list[int] = field(default_factory=list[int])

    def api(self) -> Any:  # noqa: ANN401 - stands for the declared libraries
        """Return the two libraries the native table calls."""
        kernel32 = SimpleNamespace(OpenProcess=self._open, GetProcessTimes=self._times, QueryFullProcessImageNameW=self._image, CloseHandle=self.closed.append)
        return SimpleNamespace(kernel32=kernel32, ntdll=SimpleNamespace(NtQueryInformationProcess=self._query))

    def _open(self, _access: int, _inherit: int, _pid: int) -> int:
        return int(self.refuse != "open")

    def _times(self, _handle: int, created: Any, *_others: object) -> int:  # noqa: ANN401 - a ctypes reference
        created._obj.dwHighDateTime, created._obj.dwLowDateTime = 3, 7  # noqa: SLF001 - what a ctypes reference points to
        return int(self.refuse != "times")

    def _image(self, _handle: int, _flags: int, path: Any, _size: object) -> int:  # noqa: ANN401 - a ctypes buffer
        path.value = "C:\\cmd.exe"
        return int(self.refuse != "image")

    def _query(self, _handle: int, kind: int, answer: Any, size: int, needed: Any) -> int:  # noqa: ANN401, PLR0913 - the native signature
        if kind == 0:
            answer._obj.InheritedFromUniqueProcessId = _CONSOLE  # noqa: SLF001 - what a ctypes reference points to
            return _REFUSED if self.refuse == "parent" else 0
        content = struct.pack("<HHxxxxQ", len(self.text) if self.length is None else self.length, len(self.text), 0) + self.text
        if answer is None:
            needed._obj.value = 0 if self.refuse == "size" else len(content)  # noqa: SLF001 - what a ctypes reference points to
            return _WRONG_LENGTH
        if self.refuse == "text":
            return _REFUSED
        assert size == len(content) >= _HEADER
        ctypes.memmove(answer, content, size)
        return 0


def _read(windows: _Windows) -> ProcessEntry | None:
    """Read process 20 through the fake functions."""
    return NativeTable(windows.api).read(_OWNER)


def test_the_native_table_reads_every_fact_through_one_handle() -> None:
    """Identity, executable, command line and parent of one process; the handle is closed."""
    windows = _Windows()
    assert _read(windows) == ProcessEntry(Ancestor(ProcessIdentity(_OWNER, _CREATED), "C:\\cmd.exe", 'cmd /c "é"'), _CONSOLE)
    assert windows.closed == [1]


@pytest.mark.parametrize(("refuse", "closed"), [("open", []), ("times", [1])])
def test_a_process_without_a_readable_identity_is_not_described(refuse: str, closed: list[int]) -> None:
    """No entry, and an opened handle is closed."""
    windows = _Windows(refuse=refuse)
    assert _read(windows) is None
    assert windows.closed == closed


@pytest.mark.parametrize(("windows", "missing"), [
    (_Windows(refuse="image"), "executable"), (_Windows(refuse="size"), "command_line"), (_Windows(refuse="text"), "command_line"),
    (_Windows(length=200), "command_line"), (_Windows(length=3), "command_line"),
], ids=["image", "size", "text", "longer-than-the-answer", "half-a-character"])
def test_a_refused_fact_is_unknown_and_the_others_stay(windows: _Windows, missing: str) -> None:
    """Only the refused fact is `None`; a length the answer does not hold gives no partial text."""
    entry = _read(windows)
    assert entry is not None
    facts = {"executable": entry.process.executable, "command_line": entry.process.command_line}
    assert [name for name, value in facts.items() if value is None] == [missing]
    assert (entry.parent, windows.closed) == (_CONSOLE, [1])


def test_an_unreadable_parent_id_ends_the_chain() -> None:
    """The process is described with no parent."""
    entry = _read(_Windows(refuse="parent"))
    assert entry is not None
    assert entry.parent == 0


def test_windows_describes_this_process_and_its_parent() -> None:
    """The declared signatures work on the running system; no process is started."""
    entry = NATIVE.read(NATIVE.current())
    assert entry is not None
    assert (entry.process.identity.pid, entry.parent) == (os.getpid(), os.getppid())
    assert process_state(entry.process.identity) is ProcessState.ALIVE
    assert entry.process.executable
    assert entry.process.command_line
    assert process_ancestry.ancestors.__kwdefaults__ == {"table": NATIVE}


# eof
