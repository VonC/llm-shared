"""What a snapshot is given: the level, then the title and the notes, from a payload or from the questions of a console.

Step 12 of v0.14.0 build-release-lifecycle. A value is refused or kept exactly as
given; only an empty answer, or nothing after the first line of a payload, keeps
what `version.txt` holds.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from tools.release_workflow.inputs import ask_line, ask_lines
from tools.release_workflow.lifecycle.snapshot_inputs import (
    Asker,
    SnapshotInputError,
    SnapshotInputs,
    collect,
    from_payload,
    validate_tokens,
)
from tools.release_workflow.version_transition import ReplacedText

if TYPE_CHECKING:
    from tools.release_workflow.invocation import InvocationContext

INVALID = 2


@dataclass
class _Console:
    """A person who gives these answers, in order; a question too many fails the test."""

    answers: list[str | tuple[str, ...]]
    questions: list[str] = field(default_factory=list[str])

    def _next(self, question: str) -> str | tuple[str, ...]:
        """Keep the first word of the question and give its answer."""
        self.questions.append(" ".join(question.split()[:2]))
        return self.answers.pop(0)

    def line(self, question: str) -> str:
        """Answer with one line."""
        return cast("str", self._next(question))

    def lines(self, question: str) -> tuple[str, ...]:
        """Answer with several lines."""
        return cast("tuple[str, ...]", self._next(question))

    @property
    def ask(self) -> Asker:
        """Return the questions this person answers."""
        return Asker(self.line, self.lines)


def _context(*operation: str, payload: str | None = None, console: bool = False) -> InvocationContext:
    """Return the only facts of an invocation the inputs come from."""
    return cast("InvocationContext", SimpleNamespace(operation=operation, payload=payload, non_interactive=not console))


def _refusal(*operation: str, payload: str | None = None, console: _Console | None = None) -> str:
    """Return the message of a refused input, status 2."""
    ask = Asker() if console is None else console.ask
    with pytest.raises(SnapshotInputError) as caught:
        collect(_context(*operation, payload=payload, console=console is not None), ask)
    assert caught.value.exit_code == INVALID
    return str(caught.value)


@pytest.mark.parametrize("level", ["patch", "minor", "major", "0.16.0-SNAPSHOT", "10.0.0-SNAPSHOT"])
def test_a_level_alone_keeps_the_text(level: str) -> None:
    """Without a payload or a console, nothing is replaced."""
    given = collect(_context(level), Asker())
    assert (given, given.text) == (SnapshotInputs(level), None)


@pytest.mark.parametrize("token", ["next", "Minor", "0.16.0", "v0.16.0-SNAPSHOT", "0.16-SNAPSHOT", "01.0.0-SNAPSHOT", ""])
def test_another_token_is_no_level(token: str) -> None:
    """The message shows the token and the forms a level has."""
    with pytest.raises(SnapshotInputError, match="is not a level of a snapshot: patch, minor, major or an explicit") as caught:
        validate_tokens([token])
    assert repr(token) in str(caught.value)


def test_two_levels_are_refused() -> None:
    """Even when each one is valid."""
    with pytest.raises(SnapshotInputError, match="one level at most, not minor patch"):
        validate_tokens(["minor", "patch"])


def test_a_missing_level_without_a_console_is_refused() -> None:
    """A valid payload changes nothing to it."""
    assert "a snapshot needs a level when no console can be asked: patch, minor" in _refusal(payload="Title\n")


def test_a_missing_level_is_asked_first() -> None:
    """The level, the title and the notes, once each."""
    console = _Console(["minor", "Title", ("one", "two")])
    assert collect(_context(console=True), console.ask) == SnapshotInputs("minor", "Title", ("one", "two"))
    assert console.questions == ["Level of", "New title", "New notes,"]


@pytest.mark.parametrize("answer", ["", "next", " minor"])
def test_an_answer_that_is_no_level_stops_the_questions(answer: str) -> None:
    """It is not asked again, and the title is not asked."""
    console = _Console([answer])
    assert f"{answer!r} is not a level of a snapshot" in _refusal(console=console)
    assert console.questions == ["Level of"]


# The questions of a console.


@pytest.mark.parametrize(("title", "notes", "expected"), [
    ("", (), SnapshotInputs("minor")), ("New", (), SnapshotInputs("minor", "New")), ("", ("- one",), SnapshotInputs("minor", None, ("- one",))),
    (" New ", (" - one ", "\t"), SnapshotInputs("minor", " New ", (" - one ", "\t"))),
])
def test_console_answers_are_kept_as_typed(title: str, notes: tuple[str, ...], expected: SnapshotInputs) -> None:
    """An empty answer keeps the current value; spaces and tabs around another one stay."""
    console = _Console([title, notes])
    assert collect(_context("minor", console=True), console.ask) == expected
    assert console.questions == ["New title", "New notes,"]


@pytest.mark.parametrize("title", ["   ", "\t", " \t "])
def test_a_blank_console_title_is_refused(title: str) -> None:
    """It names the title, and the notes are not asked."""
    console = _Console([title])
    assert "the new title from the console is blank; give a title, or keep the current one with an empty answer" in _refusal("minor", console=console)
    assert console.questions == ["New title"]


@pytest.mark.parametrize("notes", [(" ",), ("\t",), (" ", "\t")])
def test_blank_console_notes_are_refused(notes: tuple[str, ...]) -> None:
    """Notes are never cleared."""
    message = _refusal("minor", console=_Console(["", notes]))
    assert "the new notes from the console are blank, and notes are never cleared" in message
    assert "with an empty answer" in message


# A payload.


@pytest.mark.parametrize(("payload", "title", "notes"), [
    ("Title", "Title", None), ("Title\n", "Title", None), ("Title\r\n", "Title", None), ("\ufeffTitle\n", "Title", None),
    (" Title\t2 \n", " Title\t2 ", None), ("Title\none", "Title", ("one",)), ("Title\none\n", "Title", ("one",)),
    ("Title\r\none\r\n\r\ntwo\r\n", "Title", ("one", "", "two")), ("Title\n\none\n", "Title", ("", "one")),
    ("Title\none\n\n", "Title", ("one", "")), ("Title\r\none\r\ntwo", "Title", ("one", "two")), ("Title\n \t one\n", "Title", (" \t one",)),
])
def test_a_payload_is_a_title_then_notes(payload: str, title: str, notes: tuple[str, ...] | None) -> None:
    """Either ending separates lines; a blank note line stays, and nothing after the title line means no notes."""
    assert from_payload(payload) == (title, notes)


@pytest.mark.parametrize("payload", ["", "\n", "\r\n", "\t", " \nnotes\n", "\nnotes\n", "\ufeff\nnotes\n"])
def test_a_payload_with_a_blank_first_line_is_refused(payload: str) -> None:
    """The title is named, whatever follows."""
    assert "the new title from the payload is blank; give a title, or keep the current one with no payload" in _refusal("minor", payload=payload)


@pytest.mark.parametrize("payload", ["Title\n\n", "Title\n\n\n", "Title\r\n\r\n", "Title\n \n\t\n", "Title\n "])
def test_a_payload_with_blank_notes_is_refused(payload: str) -> None:
    """The notes are named: a payload never clears them."""
    message = _refusal("minor", payload=payload)
    assert "the new notes from the payload are blank, and notes are never cleared" in message
    assert "with a payload of the title line alone" in message


def test_a_title_holds_no_carriage_return() -> None:
    """It would end its line for another reader."""
    assert "the new title from the payload holds a carriage return" in _refusal("minor", payload="Ti\rtle\nnotes\n")


def test_a_payload_in_a_console_replaces_the_two_questions() -> None:
    """Only a missing level is asked."""
    console = _Console(["major"])
    given = collect(_context(payload="Title\nnotes\n", console=True), console.ask)
    assert (given, console.questions) == (SnapshotInputs("major", "Title", ("notes",)), ["Level of"])
    assert given.text == ReplacedText("Title", ("notes",))


def test_the_shipped_questions_are_those_of_the_console() -> None:
    """One line, and lines up to an empty one."""
    assert Asker() == Asker(ask_line, ask_lines)


# eof
