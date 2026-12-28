"""Read explicit payload channels and identify actual Windows console stdin.

GetConsoleMode distinguishes NUL, pipes and redirected files from a console;
isatty alone cannot enforce the non-interactive input policy on Windows.

Step 1 of v0.14.0 changelog-management adds `confirm(question)`, a yes or no
prompt that defaults to no. It has no interaction parameter: console
detection keeps its one owner, `invocation.py`, and a caller asks only when
its context is interactive.

Step 12 of v0.14.0 build-release-lifecycle adds `ask_line` and `ask_lines`, on
the same terms: a question on stderr, and an answer kept as it was typed.
"""

from __future__ import annotations

import ctypes
import io
import sys
from ctypes import wintypes
from typing import TYPE_CHECKING, Protocol, cast

if TYPE_CHECKING:
    from pathlib import Path
    from typing import BinaryIO


class _BufferedInput(Protocol):
    """Binary input exposed by real and injected text stream wrappers."""

    buffer: BinaryIO


def _kernel() -> ctypes.WinDLL:
    """Declare pointer-width-safe stdin and console-mode signatures."""
    api = ctypes.WinDLL("kernel32", use_last_error=True)
    api.GetStdHandle.argtypes = [wintypes.DWORD]
    api.GetStdHandle.restype = wintypes.HANDLE
    api.GetConsoleMode.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
    api.GetConsoleMode.restype = wintypes.BOOL
    return api


def stdin_is_console() -> bool:
    """Treat absent/redirected handles as non-interactive, including NUL."""
    api = _kernel()
    mode = wintypes.DWORD()
    return bool(api.GetConsoleMode(api.GetStdHandle(-10), ctypes.byref(mode)))


def read_payload(path: Path | None, *, use_stdin: bool, text: str | None,  # noqa: PLR0913 - explicit transport policy
                 source: str, required: bool, non_interactive: bool) -> str | None:
    """Read once; never implicitly consume stdin or assume missing consent."""
    try:
        if path is not None:
            return path.read_bytes().decode("utf-8")
        if use_stdin:
            stream = sys.stdin
            if isinstance(stream, io.TextIOWrapper):
                buffered = cast("_BufferedInput", stream)
                return buffered.buffer.read().decode("utf-8")
            return stream.read()
        if text is not None or not required:
            return text
        if non_interactive:
            msg = "Missing required input; supply --input-file, --input-file-env, --input-stdin or native --text"
            raise ValueError(msg)
        sys.stderr.write("Release input: ")
        sys.stderr.flush()
        return input()
    except (OSError, UnicodeError, EOFError) as exc:
        channel = f"{source} ({path})" if path is not None else "stdin"
        msg = f"Cannot read {channel}: {exc}"
        raise ValueError(msg) from exc


class ConfirmationError(ValueError):
    """No answer could be read: an execution failure, status 1."""

    exit_code = 1


def confirm(question: str) -> bool:
    """Ask on stderr and read one stdin line: `y` or `yes`, in any case, is yes; anything else, an empty line included, is no.

    Raises:
        ConfirmationError: Standard input ended, or could not be read, before an answer.
    """
    _question(f"{question} [y/N] ")
    return _line("confirmation").strip().lower() in {"y", "yes"}


def _question(text: str) -> None:
    """Show a question at once, on stderr."""
    sys.stderr.write(text)
    sys.stderr.flush()


def _line(what: str) -> str:
    """Read one line of stdin without its ending."""
    try:
        line = sys.stdin.readline()
    except (OSError, UnicodeError) as exc:
        msg = f"Cannot read the {what} from stdin: {exc}"
        raise ConfirmationError(msg) from exc
    if not line:
        msg = f"Cannot read the {what} from stdin: input ended before an answer"
        raise ConfirmationError(msg)
    return line.removesuffix("\n").removesuffix("\r")


def ask_line(question: str) -> str:
    """Ask for one line, returned as typed, spaces included; an empty line is an empty answer.

    Raises:
        ConfirmationError: Standard input ended, or could not be read, before an answer.
    """
    _question(f"{question} ")
    return _line("answer")


def ask_lines(question: str) -> tuple[str, ...]:
    """Ask for lines up to the first empty one, which is not part of the answer; each is returned as typed.

    Raises:
        ConfirmationError: Standard input ended, or could not be read, before the empty line.
    """
    _question(f"{question}\n")
    lines: list[str] = []
    while line := _line("answer"):
        lines.append(line)
    return tuple(lines)


# eof
