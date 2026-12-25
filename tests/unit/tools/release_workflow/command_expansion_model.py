"""Model how `cmd` reads a called batch file: percent, escape and delayed expansion, one line at a time.

Step 5 of v0.14.0 build-release-lifecycle. The handoff tests start no process,
so this model stands in for `cmd`. It knows only the commands a handoff uses
(`rem`, `if "!!"==""`, `goto`, `set` and a label) and raises
`UnexpectedCommandError` for anything else, an operator that would end a
command included. It is written from the documented phases of `cmd`, not from
the encoder, and shares no code with it.

- Percent phase: `%%` gives `%`, `%name%` the variable's value, and a lone `%`
  disappears.
- Escape phase: outside quotes `^` makes the next character literal; a quote
  starts or ends a quoted part, where nothing but the quote is special.
- Delayed phase, only in that mode and only for a text holding `!`: `^` makes
  the next character literal, `!name!` gives the variable's value, and a `!`
  without a partner disappears.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Mapping

_OPERATORS = frozenset("&|<>")


class UnexpectedCommandError(AssertionError):
    """The file asks `cmd` for something a handoff never does."""


def _value(environment: Mapping[str, str], name: str) -> str:
    """Look a variable up as Windows does, whatever its case; an undefined one is empty."""
    return next((value for key, value in environment.items() if key.lower() == name.lower()), "")


def percent_phase(line: str, environment: Mapping[str, str]) -> str:
    """Expand `%%` and `%name%`, reading from left to right."""
    result: list[str] = []
    index = 0
    while index < len(line):
        if line[index] != "%":
            result.append(line[index])
            index += 1
        elif line[index:index + 2] == "%%":
            result.append("%")
            index += 2
        else:
            end = line.find("%", index + 1)
            if end > 0:
                result.append(_value(environment, line[index + 1:end]))
            index = max(end, index) + 1
    return "".join(result)


def escape_phase(line: str) -> str:
    """Remove the escapes; an operator left in the open would start another command or a redirection."""
    result: list[str] = []
    quoted = False
    characters = iter(line)
    for character in characters:
        if character == "^" and not quoted:
            result.append(next(characters, ""))
            continue
        if character == '"':
            quoted = not quoted
        elif character in _OPERATORS and not quoted:
            msg = f"The operator {character!r} splits the line {line!r}"
            raise UnexpectedCommandError(msg)
        result.append(character)
    return "".join(result)


def delayed_phase(text: str, environment: Mapping[str, str]) -> str:
    """Expand `!name!`; a text without `!` keeps its carets."""
    if "!" not in text:
        return text
    result: list[str] = []
    index = 0
    while index < len(text):
        if text[index] == "^":
            result.append(text[index + 1:index + 2])
            index += 2
        elif text[index] == "!":
            while text[index + 1:index + 2] == "!":
                index += 1
            end = text.find("!", index + 1)
            if end > 0:
                result.append(_value(environment, text[index + 1:end]))
            index = max(end, index) + 1
        else:
            result.append(text[index])
            index += 1
    return "".join(result)


def _expanded(line: str, environment: Mapping[str, str], *, delayed: bool) -> str:
    """Take one line through the phases of its mode."""
    text = escape_phase(percent_phase(line, environment))
    return delayed_phase(text, environment) if delayed else text


def _target(command: str) -> str | None:
    """Return the label a `goto` or a detection line jumps to, or `None` when it does not jump."""
    condition, found, label = command.partition(" goto ")
    if command.startswith("goto "):
        return command.removeprefix("goto ")
    if not found or condition not in {'if ""==""', 'if "!!"==""'}:
        msg = f"Unexpected command: {command!r}"
        raise UnexpectedCommandError(msg)
    return label if condition == 'if ""==""' else None


def call(content: bytes, inherited: Mapping[str, str], *, delayed: bool) -> dict[str, str]:
    """Run a batch file in a caller's environment and return what the caller holds afterwards.

    An empty assignment removes the variable. A jump to a missing label ends
    the file, as `cmd` does after its error message.
    """
    environment = dict(inherited)
    lines = content.decode("utf-8").split("\r\n")
    index = 0
    while index < len(lines):
        line = lines[index]
        index += 1
        if not line or line.startswith((":", "@rem ")):
            continue
        command = _expanded(line.removeprefix("@"), environment, delayed=delayed)
        if command.startswith("set "):
            name, _, value = command.removeprefix("set ").partition("=")
            environment.pop(name, None)
            if value:
                environment[name] = value
            continue
        label = _target(command)
        if label is not None:
            index = lines.index(f":{label}") if f":{label}" in lines else len(lines)
    return environment


# eof
