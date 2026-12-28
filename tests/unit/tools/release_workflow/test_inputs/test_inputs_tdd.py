"""Input reading keeps UTF-8 file/stdin ownership explicit and bounded.

Step 1 of v0.14.0 changelog-management adds `confirm(question)`, the yes or
no prompt of the changelog transition. It writes the question with a `[y/N]`
hint on standard error and reads one line from standard input: `y` and `yes`
in any case, surrounding blanks ignored, are yes; anything else, an empty
line included, is no. End of input, or a line that cannot be read, is a
status 1 failure. It takes no interaction flag: the caller asks only when
its context is interactive.
"""

from __future__ import annotations

import inspect
import io
from typing import TYPE_CHECKING

import pytest

from tools.release_workflow import inputs

if TYPE_CHECKING:
    from pathlib import Path


def test_utf8_file(tmp_path: Path) -> None:
    """File payloads preserve Unicode, metacharacters and original newlines."""
    path = tmp_path / "input.txt"
    payload = 'éléphant %PATH% ^!& "quoted"\r\n'
    path.write_bytes(payload.encode("utf-8"))
    assert inputs.read_payload(path, use_stdin=False, text=None, source="INPUT", required=True, non_interactive=True) == payload


def test_invalid_utf8(tmp_path: Path) -> None:
    """Decode failures identify the selector and supplied path."""
    path = tmp_path / "invalid.txt"
    path.write_bytes(b"\xff")
    with pytest.raises(ValueError, match=r"SELECTED.*invalid.txt"):
        inputs.read_payload(path, use_stdin=False, text=None, source=f"SELECTED={path}", required=True, non_interactive=True)


def test_console_policy(monkeypatch: pytest.MonkeyPatch) -> None:
    """Console classification uses the Win32 API independently of isatty."""
    class Kernel:
        """Fake API exposes a non-console stdin handle, as NUL can be."""

        @staticmethod
        def GetStdHandle(_kind: int) -> int:  # noqa: N802
            return 123

        @staticmethod
        def GetConsoleMode(_handle: int, _mode: object) -> int:  # noqa: N802
            return 0

    monkeypatch.setattr(inputs, "_kernel", Kernel)
    assert not inputs.stdin_is_console()


@pytest.mark.parametrize("required", [False, True])
def test_native_text(*, required: bool) -> None:
    """Explicit empty text is supplied input, never a request to prompt."""
    assert inputs.read_payload(None, use_stdin=False, text="", source="native", required=required, non_interactive=True) == ""


def test_stdin(monkeypatch: pytest.MonkeyPatch) -> None:
    """Stdin is decoded from bytes even when the ambient text encoding differs."""
    monkeypatch.setattr(inputs.sys, "stdin", io.TextIOWrapper(io.BytesIO("é\r\n".encode()), encoding="ascii"))
    assert inputs.read_payload(None, use_stdin=True, text=None, source="stdin", required=True, non_interactive=True) == "é\r\n"


def test_text_stdin(monkeypatch: pytest.MonkeyPatch) -> None:
    """An injected text stream is already decoded and retains its original text."""
    monkeypatch.setattr(inputs.sys, "stdin", io.StringIO("fixture"))
    assert inputs.read_payload(None, use_stdin=True, text=None, source="stdin", required=True, non_interactive=True) == "fixture"


def test_invalid_utf8_stdin(monkeypatch: pytest.MonkeyPatch) -> None:
    """A stdin decoding error identifies the channel, not an absent file."""
    monkeypatch.setattr(inputs.sys, "stdin", io.TextIOWrapper(io.BytesIO(b"\xff"), encoding="ascii"))
    with pytest.raises(ValueError, match=r"Cannot read stdin:.*utf-8"):
        inputs.read_payload(None, use_stdin=True, text=None, source="input file=None", required=True, non_interactive=True)


def test_optional_missing() -> None:
    """An optional absent payload stays absent without any stdin read."""
    assert inputs.read_payload(None, use_stdin=False, text=None, source="none", required=False, non_interactive=True) is None


def test_interactive_prompt(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """Only a confirmed console policy permits Python prompting on stderr."""
    monkeypatch.setattr("builtins.input", lambda: "confirmed")
    assert inputs.read_payload(None, use_stdin=False, text=None, source="console", required=True, non_interactive=False) == "confirmed"
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == "Release input: "


def test_actual_redirected_handle() -> None:
    """The current test worker has no console; call actual pointer-safe signatures."""
    assert not inputs.stdin_is_console()


def test_missing_noninteractive_input(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """An absent required channel never consumes redirected data or prompts."""
    stream = io.StringIO("not consent")
    monkeypatch.setattr(inputs.sys, "stdin", stream)
    with pytest.raises(ValueError, match="Missing required input"):
        inputs.read_payload(None, use_stdin=False, text=None, source="none", required=True, non_interactive=True)
    assert stream.tell() == 0
    assert capsys.readouterr().err == ""


@pytest.mark.parametrize(("answer", "expected"), [
    ("y", True), ("Y", True), ("yes", True), ("YeS", True), (" yes ", True),
    ("", False), ("n", False), ("no", False), ("yess", False), ("ye", False), ("oui", False),
])
def test_confirm_accepts_only_y_or_yes(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], answer: str, *, expected: bool) -> None:
    """The question and its default-no hint go to stderr; one line of stdin decides."""
    monkeypatch.setattr(inputs.sys, "stdin", io.StringIO(answer + "\n"))
    assert inputs.confirm("Write the changelog?") is expected
    captured = capsys.readouterr()
    assert (captured.out, captured.err) == ("", "Write the changelog? [y/N] ")


def test_confirm_at_end_of_input_is_a_status_1_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    """No line to read is neither yes nor no: the run fails as an execution failure."""
    monkeypatch.setattr(inputs.sys, "stdin", io.StringIO(""))
    with pytest.raises(inputs.ConfirmationError, match=r"Cannot read the confirmation from stdin") as caught:
        inputs.confirm("Write the changelog?")
    assert caught.value.exit_code == 1


def test_confirm_on_unreadable_stdin_is_a_status_1_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    """A line that cannot be decoded is no answer either, and keeps its cause."""
    monkeypatch.setattr(inputs.sys, "stdin", io.TextIOWrapper(io.BytesIO(b"\xff\n"), encoding="utf-8"))
    with pytest.raises(inputs.ConfirmationError, match=r"Cannot read the confirmation from stdin: .*utf-8") as caught:
        inputs.confirm("Write the changelog?")
    assert (caught.value.exit_code, type(caught.value.__cause__)) == (1, UnicodeDecodeError)


def test_a_line_is_returned_as_typed(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """Spaces and tabs stay, the ending goes; one question reads one line."""
    monkeypatch.setattr(inputs.sys, "stdin", io.StringIO(" a\tb \r\n\n", newline=""))
    assert (inputs.ask_line("Title:"), inputs.ask_line("Level:")) == (" a\tb ", "")
    assert capsys.readouterr().err == "Title: Level: "


@pytest.mark.parametrize(("typed", "lines", "left"), [("\nnext\n", (), "next\n"), ("one\n \n\nnext\n", ("one", " "), "next\n")])
def test_lines_stop_at_the_first_empty_one(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], typed: str,
                                           lines: tuple[str, ...], left: str) -> None:
    """The empty line ends the answer and is no part of it; a line of spaces is."""
    stream = io.StringIO(typed)
    monkeypatch.setattr(inputs.sys, "stdin", stream)
    assert inputs.ask_lines("Notes:") == lines
    assert (capsys.readouterr().err, stream.read()) == ("Notes:\n", left)


@pytest.mark.parametrize("typed", ["", "one\n"])
def test_lines_without_an_end_are_no_answer(monkeypatch: pytest.MonkeyPatch, typed: str) -> None:
    """An input that stops before the empty line fails as an execution failure."""
    monkeypatch.setattr(inputs.sys, "stdin", io.StringIO(typed))
    with pytest.raises(inputs.ConfirmationError, match="Cannot read the answer from stdin: input ended"):
        inputs.ask_lines("Notes:")


def test_confirm_takes_no_interaction_flag() -> None:
    """Console detection stays in `invocation.py`: the prompt has the question as its only parameter."""
    assert list(inspect.signature(inputs.confirm).parameters) == ["question"]

# eof
