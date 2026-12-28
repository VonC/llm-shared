"""Read the parent chain of the current process, with creation times and command lines.

Step 2 of v0.14.0 build-release-lifecycle. A consuming build is recognized by
the process that runs it, so the engine needs its ancestors: who they are, as
an exact identity (process id and creation time), and what they were started
with. Windows keeps only the parent's process id, which can be reused once the
parent has ended. A real parent is never younger than its child, so a younger
process under that id ends the chain.

A process that cannot be opened, or whose identity cannot be read, ends the
chain too. An executable or a command line that cannot be read is `None`:
unknown, which no caller may take for a match.

`ancestors` reads through a `ProcessTable`. `NATIVE` asks Windows, querying
each process through one handle, so its facts belong to one process; tests give
a table of their own. The parent id and the command line come from
`NtQueryInformationProcess`.
"""

from __future__ import annotations

import ctypes
import os
from ctypes import wintypes
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, ClassVar, Protocol

from tools.release_workflow.windows_process import ProcessIdentity

if TYPE_CHECKING:
    from collections.abc import Callable

_QUERY_LIMITED = 0x1000
_BASIC_INFORMATION = 0
_COMMAND_LINE_INFORMATION = 60
_PATH_CAPACITY = 32768
_HIGH_WORD_SHIFT = 32


class _BasicInformation(ctypes.Structure):
    """PROCESS_BASIC_INFORMATION: only the parent's process id is used."""

    _fields_: ClassVar = [
        ("ExitStatus", ctypes.c_long),
        ("PebBaseAddress", ctypes.c_void_p),
        ("AffinityMask", ctypes.c_size_t),
        ("BasePriority", ctypes.c_long),
        ("UniqueProcessId", ctypes.c_size_t),
        ("InheritedFromUniqueProcessId", ctypes.c_size_t),
    ]


class _UnicodeString(ctypes.Structure):
    """UNICODE_STRING: a byte length and a pointer; the text follows it in the command line answer."""

    _fields_: ClassVar = [("Length", wintypes.USHORT), ("MaximumLength", wintypes.USHORT), ("Buffer", ctypes.c_void_p)]


@dataclass(frozen=True)
class Ancestor:
    """One ancestor: its exact identity, its executable path and its command line, `None` when unknown."""

    identity: ProcessIdentity
    executable: str | None
    command_line: str | None


@dataclass(frozen=True)
class ProcessEntry:
    """A process as a table describes it: its own facts and the process id Windows recorded as its parent."""

    process: Ancestor
    parent: int


class ProcessTable(Protocol):
    """The processes an ancestry is read from."""

    def current(self) -> int:
        """Return the process id the chain starts from."""
        ...

    def read(self, pid: int) -> ProcessEntry | None:
        """Describe one process, or return `None` when its identity cannot be read."""
        ...


@dataclass(frozen=True)
class _Api:
    """The declared Windows functions the native table calls."""

    kernel32: Any
    ntdll: Any


def _api() -> _Api:
    """Declare pointer-width-safe signatures before calling the native API."""
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    kernel32.OpenProcess.restype = wintypes.HANDLE
    kernel32.GetProcessTimes.argtypes = [wintypes.HANDLE, *[ctypes.POINTER(wintypes.FILETIME)] * 4]
    kernel32.GetProcessTimes.restype = wintypes.BOOL
    kernel32.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD)]
    kernel32.QueryFullProcessImageNameW.restype = wintypes.BOOL
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.CloseHandle.restype = wintypes.BOOL
    ntdll = ctypes.WinDLL("ntdll")
    ntdll.NtQueryInformationProcess.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.ULONG, ctypes.POINTER(wintypes.ULONG)]
    ntdll.NtQueryInformationProcess.restype = ctypes.c_long
    return _Api(kernel32, ntdll)


def _created(api: _Api, handle: int) -> int:
    """Return the creation time as an exact integer, zero when it cannot be read."""
    created, exited, kernel, user = (wintypes.FILETIME() for _ in range(4))
    if not api.kernel32.GetProcessTimes(handle, ctypes.byref(created), ctypes.byref(exited), ctypes.byref(kernel), ctypes.byref(user)):
        return 0
    return (created.dwHighDateTime << _HIGH_WORD_SHIFT) | created.dwLowDateTime


def _parent(api: _Api, handle: int) -> int:
    """Return the recorded parent process id, zero when it cannot be read."""
    basic = _BasicInformation()
    status = api.ntdll.NtQueryInformationProcess(handle, _BASIC_INFORMATION, ctypes.byref(basic), ctypes.sizeof(basic), None)
    return 0 if status else int(basic.InheritedFromUniqueProcessId)


def _executable(api: _Api, handle: int) -> str | None:
    """Return the full path of the executable, `None` when it cannot be read."""
    size = wintypes.DWORD(_PATH_CAPACITY)
    path = ctypes.create_unicode_buffer(_PATH_CAPACITY)
    return path.value if api.kernel32.QueryFullProcessImageNameW(handle, 0, path, ctypes.byref(size)) else None


def _command_line(api: _Api, handle: int) -> str | None:
    """Ask for the size, then for the command line; `None` for any refusal or an answer that does not hold its own text."""
    size = wintypes.ULONG()
    api.ntdll.NtQueryInformationProcess(handle, _COMMAND_LINE_INFORMATION, None, 0, ctypes.byref(size))
    header = ctypes.sizeof(_UnicodeString)
    if size.value < header:
        return None
    answer = ctypes.create_string_buffer(size.value)
    if api.ntdll.NtQueryInformationProcess(handle, _COMMAND_LINE_INFORMATION, answer, size.value, ctypes.byref(size)):
        return None
    length = _UnicodeString.from_buffer(answer).Length
    text = answer.raw[header:header + length]
    return text.decode("utf-16-le", "surrogatepass") if len(text) == length and length % 2 == 0 else None


@dataclass(frozen=True)
class NativeTable:
    """The processes of this Windows session, read through one handle each."""

    api: Callable[[], _Api] = _api

    def current(self) -> int:
        """Return this process's id."""
        return os.getpid()

    def read(self, pid: int) -> ProcessEntry | None:
        """Describe one process; one that cannot be opened or identified gives `None`."""
        api = self.api()
        handle = api.kernel32.OpenProcess(_QUERY_LIMITED, 0, pid)
        if not handle:
            return None
        try:
            created = _created(api, handle)
            if created <= 0:
                return None
            process = Ancestor(ProcessIdentity(pid, created), _executable(api, handle), _command_line(api, handle))
            return ProcessEntry(process, _parent(api, handle))
        finally:
            api.kernel32.CloseHandle(handle)


NATIVE = NativeTable()


def ancestors(*, table: ProcessTable = NATIVE) -> tuple[Ancestor, ...]:
    """Return the ancestors of the current process, nearest first, as far as they can be proved.

    The chain ends at a process without a readable parent and at a parent
    younger than its child, which is another process under a reused id.

    Raises:
        OSError: The current process itself cannot be read.
    """
    entry = table.read(table.current())
    if entry is None:
        msg = "Cannot read the current Windows process"
        raise OSError(msg)
    seen = {entry.process.identity.pid}
    chain: list[Ancestor] = []
    while entry.parent > 0 and entry.parent not in seen:
        parent = table.read(entry.parent)
        if parent is None or parent.process.identity.created > entry.process.identity.created:
            break
        seen.add(entry.parent)
        chain.append(parent.process)
        entry = parent
    return tuple(chain)


# eof
