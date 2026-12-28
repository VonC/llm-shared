"""The native scenarios that need a prompt: typed aliases, and Ctrl+C during the gate of a release.

Step 14 of v0.14.0 build-release-lifecycle (plan decision Q03). Only a console
expands a Doskey alias, and only a console turns a typed Ctrl+C into the event
every program of a build receives. `Prompt` starts one command processor in a
pseudo console of Windows, types lines there as a person does, and reads what the
console prints. The recorder runs each scenario in its own bounded process; no
test imports this module.

A prompt is known to answer when it writes the marker file its typed line names,
so nothing depends on how the console draws its text. The question of `cmd` after
Ctrl+C is in the language of the console, so it is recognized by its place, the
last printed line that holds a parenthesis, and answered with the first letter it
offers. A prompt that is still running at the end is ended with its console.
"""

from __future__ import annotations

import ctypes
import re
import threading
import time
from ctypes import wintypes
from typing import TYPE_CHECKING, Any, Self

from tests.unit.tools.release_workflow.lifecycle_native_releases import (
    RELEASE,
    after,
    ask_git,
    releasable,
)
from tests.unit.tools.release_workflow.lifecycle_native_scenarios import (
    ROOT,
    build_values,
    project,
)

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping
    from pathlib import Path
    from types import TracebackType

    from tests.unit.tools.release_workflow.lifecycle_native_scenarios import Project

_FRAGMENT = ROOT / "bin/release.doskey"
_ATTRIBUTE = 0x00020016
_CREATION = 0x00080000 | 0x00000400
_USE_NO_HANDLES = 0x00000100
_POLL = 0.05
_PATIENCE = 20.0
_READ_SIZE = 4096
_WAIT_ENDED = 0
_CONTROL = re.compile(r"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b\[[0-?]*[ -/]*[@-~]|\x1b[()][0-9A-B]|\x1b[=>78]")
_QUESTION = re.compile(r"\((\w)/\w\)\s*\?? *$")
_SETTLED = re.compile(r"(?:\(\w/\w\)\s*\?? *|[^\r\n]>)$")


class _Size(ctypes.Structure):
    """The size of a console, in characters."""

    _fields_ = (("columns", ctypes.c_short), ("rows", ctypes.c_short))


class _Startup(ctypes.Structure):
    """The start-up record of a process, with its attribute list."""

    _fields_ = (("cb", wintypes.DWORD), ("reserved", wintypes.LPWSTR), ("desktop", wintypes.LPWSTR), ("title", wintypes.LPWSTR),
                ("layout", wintypes.DWORD * 7), ("flags", wintypes.DWORD), ("show", wintypes.WORD), ("reserved_size", wintypes.WORD),
                ("reserved_bytes", ctypes.c_void_p), ("standard", wintypes.HANDLE * 3), ("attributes", ctypes.c_void_p))


class _Process(ctypes.Structure):
    """The handles and identifiers of a started process."""

    _fields_ = (("process", wintypes.HANDLE), ("thread", wintypes.HANDLE), ("pid", wintypes.DWORD), ("tid", wintypes.DWORD))


def _kernel() -> Any:  # noqa: ANN401 - a ctypes library with declared functions
    """Declare the kernel32 calls of a pseudo console, on their own library instance."""
    api = ctypes.WinDLL("kernel32", use_last_error=True)
    handle = ctypes.POINTER(wintypes.HANDLE)
    api.CreatePipe.argtypes = [handle, handle, ctypes.c_void_p, wintypes.DWORD]
    api.CreatePseudoConsole.argtypes = [_Size, wintypes.HANDLE, wintypes.HANDLE, wintypes.DWORD, handle]
    api.CreatePseudoConsole.restype = ctypes.c_long
    api.ClosePseudoConsole.argtypes = [wintypes.HANDLE]
    api.ClosePseudoConsole.restype = None
    api.InitializeProcThreadAttributeList.argtypes = [ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD, ctypes.POINTER(ctypes.c_size_t)]
    api.UpdateProcThreadAttribute.argtypes = [ctypes.c_void_p, wintypes.DWORD, ctypes.c_size_t, wintypes.HANDLE, ctypes.c_size_t,
                                              ctypes.c_void_p, ctypes.c_void_p]
    api.CreateProcessW.argtypes = [wintypes.LPCWSTR, wintypes.LPWSTR, ctypes.c_void_p, ctypes.c_void_p, wintypes.BOOL, wintypes.DWORD,
                                   wintypes.LPWSTR, wintypes.LPCWSTR, ctypes.c_void_p, ctypes.POINTER(_Process)]
    api.ReadFile.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD), ctypes.c_void_p]
    api.WriteFile.argtypes = api.ReadFile.argtypes
    api.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    api.TerminateProcess.argtypes = [wintypes.HANDLE, wintypes.UINT]
    api.CloseHandle.argtypes = [wintypes.HANDLE]
    api.SetConsoleCtrlHandler.argtypes = [ctypes.c_void_p, wintypes.BOOL]
    return api


def _checked(result: int, call: str) -> None:
    """Raise with the error of a kernel call that failed."""
    if not result:
        raise ctypes.WinError(ctypes.get_last_error(), call)


class Prompt:
    """One interactive command processor in a pseudo console of its own."""

    def __init__(self, cwd: Path, values: Mapping[str, str], scratch: Path) -> None:
        """Start the prompt in `cwd` with the release aliases loaded; its marker files go to `scratch`."""
        self._api = _kernel()
        self._scratch, self._count = scratch, len(list(scratch.glob("answered.*")))
        self._chunks: list[str] = []
        self._console, self._process = wintypes.HANDLE(), _Process()
        self._input, self._output = wintypes.HANDLE(), wintypes.HANDLE()
        self._open(cwd, values)
        self._reader = threading.Thread(target=self._read, daemon=True)
        self._reader.start()

    def _open(self, cwd: Path, values: Mapping[str, str]) -> None:
        """Create the console, then the command processor attached to it."""
        api, theirs_in, theirs_out = self._api, wintypes.HANDLE(), wintypes.HANDLE()
        _checked(api.CreatePipe(theirs_in, self._input, None, 0), "CreatePipe")
        _checked(api.CreatePipe(self._output, theirs_out, None, 0), "CreatePipe")
        result = api.CreatePseudoConsole(_Size(200, 50), theirs_in, theirs_out, 0, self._console)
        api.CloseHandle(theirs_in)
        api.CloseHandle(theirs_out)
        _checked(result == 0, "CreatePseudoConsole")
        size = ctypes.c_size_t()
        api.InitializeProcThreadAttributeList(None, 1, 0, size)
        attributes = ctypes.create_string_buffer(size.value)
        _checked(api.InitializeProcThreadAttributeList(attributes, 1, 0, size), "InitializeProcThreadAttributeList")
        _checked(api.UpdateProcThreadAttribute(attributes, 0, _ATTRIBUTE, self._console, ctypes.sizeof(wintypes.HANDLE), None, None),
                 "UpdateProcThreadAttribute")
        startup = _Startup()
        startup.cb, startup.attributes = ctypes.sizeof(startup), ctypes.addressof(attributes)
        # Without the flag, a console program would write to the redirected output of the recorder.
        startup.flags = _USE_NO_HANDLES
        block = ctypes.create_unicode_buffer("".join(f"{name}={value}\0" for name, value in sorted(values.items())) + "\0")
        line = ctypes.create_unicode_buffer(f'"{values["COMSPEC"]}" /d /k doskey /macrofile="{_FRAGMENT}"')
        # A recorder started in the background ignores Ctrl+C, and its children would inherit that.
        _checked(api.SetConsoleCtrlHandler(None, 0), "SetConsoleCtrlHandler")
        _checked(api.CreateProcessW(None, line, None, None, 0, _CREATION, block, str(cwd), ctypes.byref(startup), self._process), "CreateProcessW")

    def _read(self) -> None:
        """Keep everything the console prints until it closes."""
        buffer, count = ctypes.create_string_buffer(_READ_SIZE), wintypes.DWORD()
        while self._api.ReadFile(self._output, buffer, _READ_SIZE, count, None) and count.value:
            self._chunks.append(buffer.raw[:count.value].decode("utf-8", "replace"))

    @property
    def text(self) -> str:
        """Return what the console printed, without its control sequences."""
        return _CONTROL.sub("", "".join(self._chunks))

    def send(self, text: str) -> None:
        """Type this text."""
        content, count = text.encode("utf-8"), wintypes.DWORD()
        _checked(self._api.WriteFile(self._input, content, len(content), count, None), "WriteFile")

    def wait(self, happened: Callable[[], object], what: str) -> None:
        """Wait until something happened, or fail with the last lines of the console."""
        end = time.monotonic() + _PATIENCE
        while not happened():
            if time.monotonic() > end:
                msg = f"{what} did not happen; the console ends with {self.text[-300:]!r}"
                raise TimeoutError(msg)
            time.sleep(_POLL)

    def mark(self) -> str:
        """Type a line that writes the status of the line before it to a file, and return that status once the prompt answered."""
        self._count += 1
        path = self._scratch / f"answered.{self._count}.txt"
        self.send(f'>"{path}" echo %ERRORLEVEL%.\r')
        self.wait(lambda: path.exists() and path.read_text(encoding="ascii", errors="replace").strip().endswith("."), "the prompt's answer")
        return path.read_text(encoding="ascii").strip().rstrip(".")

    def run(self, line: str) -> str:
        """Type a line, wait for the prompt behind it and return the status it left."""
        self.send(f"{line}\r")
        return self.mark()

    def interrupt(self) -> int:
        """Press Ctrl+C, answer yes to the question of each command processor that runs a batch file, and count the questions."""
        self.send("\x03")
        asked, read = 0, len(self.text)
        while True:
            self.wait(lambda start=read: _SETTLED.search(self.text[start:]), "the batch question or the prompt")
            question = _QUESTION.search(self.text[read:])
            if question is None:
                return asked
            asked, read = asked + 1, len(self.text)
            self.send(f"{question[1]}\r")

    def __enter__(self) -> Self:
        """Give the prompt to a scenario."""
        return self

    def __exit__(self, kind: type[BaseException] | None, error: BaseException | None, trace: TracebackType | None) -> None:
        """End the command processor and its console, whatever the scenario did."""
        if self._api.WaitForSingleObject(self._process.process, 0) != _WAIT_ENDED:
            self._api.TerminateProcess(self._process.process, 1)
        self._api.ClosePseudoConsole(self._console)
        for handle in (self._process.thread, self._process.process, self._input):
            self._api.CloseHandle(handle)
        self._reader.join(_PATIENCE)
        self._api.CloseHandle(self._output)


def _prompt(held: Project, cwd: Path | None = None, **extra: str) -> Prompt:
    """Open a prompt that has the environment of the project's builds."""
    return Prompt(cwd or held.root, {**build_values(held), **extra}, held.temp.parent)


def _seen(held: Project, status: str) -> dict[str, object]:
    """Reduce one typed build to its status, what reached the gate, and the directories it left."""
    gate = held.gate()
    held.report.unlink(missing_ok=True)
    return {"status": status, "arguments": None if gate is None else gate["arguments"],
            "version": None if gate is None else gate["values"]["project_version"], "directories_left": len(list(held.temp.glob("release-*")))}


def check_typed_aliases(scratch: Path) -> dict[str, object]:
    """`b` runs the build of the directory it is typed in, with its words and status unchanged; `gv` reads the version; `b snap` skips the gate."""
    held = releasable(scratch, "typed", files={"sub/keep.txt": "x\n"}, gate_status="3")
    other = project(scratch, "other")
    # A typed exclamation mark or caret stays text at a prompt; a typed `&` would split the line before any alias sees it.
    lines = {"words": 'b -k "x y" -q2', "refused": 'b -k "a & echo ran > marker.txt"', "gate-status": "b"}
    with _prompt(held, held.root / "sub", PRJ_DIR=str(other.root)) as prompt:
        found: dict[str, object] = {name: _seen(held, prompt.run(line)) for name, line in lines.items()}
        found["version"] = prompt.run("gv")
        found["no-alias"] = prompt.run("uvr >nul 2>&1") != "0"
        found["marker"] = any(path.name == "marker.txt" for path in held.root.rglob("*"))
        prompt.send("b snap 1.3.0-SNAPSHOT\r")
        for question in ("New title", "New notes"):
            prompt.wait(lambda question=question: question in prompt.text, question)
            prompt.send("\r")
        found["snapshot"] = _seen(held, prompt.mark())
        found["build-after"] = _seen(held, prompt.run("b"))
    with _prompt(held, scratch) as prompt:
        found["outside"] = _seen(held, prompt.run("b"))
    return {**found, "other_project_built": other.gate() is not None}


def _untouched(held: Project) -> dict[str, object]:
    """Read what a release changes and an undone one must give back."""
    contents = {path.relative_to(held.root): path for path in held.root.rglob("*") if path.is_file()}
    return {"branch": ask_git(held, "rev-parse", "main"), "tags": ask_git(held, "tag", "--list"), "index": ask_git(held, "ls-files", "-s"),
            "files": {name: path.read_bytes() for name, path in contents.items() if name.parts[0] not in {".git", ".reviews"}}}


def check_interrupted(scratch: Path) -> dict[str, object]:
    """Ctrl+C during the gate gives the same prompt back, where `crel` undoes the release."""
    held = releasable(scratch, "interrupted", gate_action="stall")
    before = _untouched(held)
    with _prompt(held) as prompt:
        prompt.send(f".\\build.bat {RELEASE}\r")
        prompt.wait(held.report.exists, "the gate's marker")
        asked = prompt.interrupt()
        status = prompt.mark()
        pending = after(held)
        recovered = prompt.run("crel")
        again = prompt.run("crel")
    return {"asked": asked > 0, "interrupted": status != "0", "pending": pending, "recover": recovered, "recovered": after(held),
            "as_before": _untouched(held) == before, "again": again}


# eof
