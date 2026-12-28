"""Collect what a snapshot is given: its level, and a new title and new notes for `version.txt`.

Step 12 of v0.14.0 build-release-lifecycle (design decisions Q18 and Q26). The
level is a token of the command, or the answer to a question in a console. The
title and the notes come from a payload, first line and rest, or from two more
questions in a console without one. `None` keeps what `version.txt` holds.

Nothing is trimmed: a value is refused or written as it was given. Only what
separates lines, LF or CRLF, belongs to no value, and a byte-order mark in front
of a payload is not part of its title. A value without a visible character is
refused with status 2, naming the field, since `version.txt` would read as if
it had none.

`collect` reads no tag, no declaration and nothing remote, and asks each
question once. The caller runs it after its own cheap refusals, before the
tooling's tags may be fetched, and keeps the result for the locked plan.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from tools.release_workflow.inputs import ask_line, ask_lines
from tools.release_workflow.lifecycle.words import LEVEL
from tools.release_workflow.version_transition import ReplacedText

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

    from tools.release_workflow.invocation import InvocationContext

LEVELS = "patch, minor, major or an explicit X.Y.Z-SNAPSHOT"
_MARK = "\ufeff"
_LEVEL_QUESTION = f"Level of the next snapshot ({LEVELS}):"
_TITLE_QUESTION = "New title (empty keeps the current one):"
_NOTES_QUESTION = "New notes, line by line up to an empty line (an empty first line keeps the current ones):"


class SnapshotInputError(ValueError):
    """An input a snapshot cannot use: status 2, before any write."""

    exit_code = 2


@dataclass(frozen=True)
class Asker:
    """The questions of a console: one line, or lines up to an empty one."""

    line: Callable[[str], str] = ask_line
    lines: Callable[[str], tuple[str, ...]] = ask_lines


@dataclass(frozen=True)
class SnapshotInputs:
    """A level of a valid form, and the new title and note lines, `None` for one that stays."""

    level: str
    title: str | None = None
    notes: tuple[str, ...] | None = None

    @property
    def text(self) -> ReplacedText | None:
        """Return what to write after the version token, `None` when nothing is replaced."""
        return None if self.title is None and self.notes is None else ReplacedText(self.title, self.notes)


def validate_tokens(tokens: Sequence[str]) -> None:
    """Require one level at most, of a known form.

    Raises:
        SnapshotInputError: A token is unknown, or another one follows the level.
    """
    if len(tokens) > 1:
        msg = f"a snapshot takes one level at most, not {' '.join(tokens)}: {LEVELS}"
        raise SnapshotInputError(msg)
    for token in tokens:
        _checked_level(token)


def _checked_level(level: str) -> str:
    """Return a level of a known form; what it leads to depends on tags, read later."""
    if LEVEL.fullmatch(level) is None:
        msg = f"{level!r} is not a level of a snapshot: {LEVELS}"
        raise SnapshotInputError(msg)
    return level


def _checked_title(title: str, source: str) -> str:
    """Return a title that has a visible character and fits one line."""
    if not title.strip():
        msg = f"the new title from {source} is blank; give a title, or keep the current one with {_kept(source)}"
        raise SnapshotInputError(msg)
    if "\r" in title:
        msg = f"the new title from {source} holds a carriage return, which would end its line"
        raise SnapshotInputError(msg)
    return title


def _checked_notes(notes: tuple[str, ...], source: str) -> tuple[str, ...]:
    """Return note lines of which at least one has a visible character."""
    if not any(line.strip() for line in notes):
        msg = f"the new notes from {source} are blank, and notes are never cleared; give notes, or keep the current ones with {_kept(source, notes=True)}"
        raise SnapshotInputError(msg)
    return notes


def _kept(source: str, *, notes: bool = False) -> str:
    """Say how each source keeps the current value."""
    if source == _CONSOLE:
        return "an empty answer"
    return "a payload of the title line alone" if notes else "no payload"


_CONSOLE, _PAYLOAD = "the console", "the payload"


def from_payload(payload: str) -> tuple[str, tuple[str, ...] | None]:
    """Return the title and the note lines of a payload; without anything after the first line's ending, the notes stay.

    Raises:
        SnapshotInputError: The first line is blank, or every line after it is.
    """
    first, ending, rest = payload.removeprefix(_MARK).partition("\n")
    title = _checked_title(first.removesuffix("\r") if ending else first, _PAYLOAD)
    if not rest:
        return title, None
    lines = rest.removesuffix("\n").split("\n")
    ended = rest.endswith("\n")
    # Only a line that had an ending can have the first half of a CRLF one.
    whole = tuple(line.removesuffix("\r") if ended or index < len(lines) - 1 else line for index, line in enumerate(lines))
    return title, _checked_notes(whole, _PAYLOAD)


def _from_console(ask: Asker) -> tuple[str | None, tuple[str, ...] | None]:
    """Ask for the title, then for the notes; an empty answer keeps each one."""
    title = ask.line(_TITLE_QUESTION)
    checked = _checked_title(title, _CONSOLE) if title else None
    notes = ask.lines(_NOTES_QUESTION)
    return checked, _checked_notes(notes, _CONSOLE) if notes else None


def collect(context: InvocationContext, ask: Asker) -> SnapshotInputs:
    """Read the level, then the title and the notes; the tokens of the invocation are a level or nothing.

    Raises:
        SnapshotInputError: A value is missing, blank or of another form.
        ConfirmationError: A question got no answer.
    """
    validate_tokens(context.operation)
    if not context.operation and context.non_interactive:
        msg = f"a snapshot needs a level when no console can be asked: {LEVELS}"
        raise SnapshotInputError(msg)
    level = context.operation[0] if context.operation else _checked_level(ask.line(_LEVEL_QUESTION))
    if context.payload is not None:
        return SnapshotInputs(level, *from_payload(context.payload))
    if context.non_interactive:
        return SnapshotInputs(level)
    return SnapshotInputs(level, *_from_console(ask))


# eof
