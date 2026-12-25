"""Read the words of `pre` in order: legacy words, engine options, and the build arguments left to the project.

Step 5 of v0.14.0 build-release-lifecycle. A project's build takes arguments
the engine knows nothing about, such as `-k "x y"` for its tests. `argparse`
would refuse or reorder them, so `pre` alone reads its tokens here first: an
engine option is one wherever it sits, a legacy word has one meaning, and every
other token is a build argument, kept in its position and spelling.

`scan` refuses the words that contradict each other and the characters that a
later batch line would run or change. It also refuses an argument list too long
for the handoff. `BuildWords.tokens` spells the result again without its
options: scanning those tokens gives the same words, so the dispatcher can pass
them on as ordinary operation tokens.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import Enum
from typing import TYPE_CHECKING

from tools.release_workflow.lifecycle.handoff import check_size

if TYPE_CHECKING:
    from collections.abc import Sequence

COMMAND = "pre"
FLAGS = frozenset({"--non-interactive", "--allow-unrelated-dirty", "--allow-modified-tooling", "--input-stdin"})
VALUED = frozenset({"--project-root", "--project-root-env", "--input-file", "--input-file-env", "--invocation", "--admission-file"})
_RELEASE, _SNAPSHOT, _MUST_FAIL, _TITLE = "rel", "snap", "prj_error", "rel_title"
_WORDS = (_RELEASE, _SNAPSHOT, _MUST_FAIL)
_LEVEL = re.compile(r"patch|minor|major|(?:(?:0|[1-9][0-9]*)\.){2}(?:0|[1-9][0-9]*)-SNAPSHOT")
_UNSAFE = re.compile(r'[&|<>^%!"]')


class BuildKind(Enum):
    """What the words ask `pre` to prepare."""

    ORDINARY = "ordinary build"
    RELEASE = "release"
    SNAPSHOT = "snapshot"


class WordsError(ValueError):
    """Words `pre` cannot accept: status 2, before any read or write."""

    exit_code = 2


@dataclass(frozen=True)
class BuildWords:
    """The meaning of the tokens of one `pre`; `level` belongs to a snapshot, `options` are the engine's own tokens."""

    kind: BuildKind
    level: str | None = None
    must_fail: bool = False
    arguments: tuple[str, ...] = ()
    options: tuple[str, ...] = ()

    @property
    def tokens(self) -> tuple[str, ...]:
        """Spell the words and the build arguments again, without the engine options."""
        word = {BuildKind.ORDINARY: (), BuildKind.RELEASE: (_RELEASE,), BuildKind.SNAPSHOT: (_SNAPSHOT,)}[self.kind]
        return (*word, *(() if self.level is None else (self.level,)), *((_MUST_FAIL,) if self.must_fail else ()), *self.arguments)

    @property
    def build_params(self) -> str:
        """Return the arguments as the gate's command line repeats them, each between quotes.

        Backslashes that end an argument are doubled: a single one before the
        closing quote would make it a literal quote for the program that reads it.
        """
        return " ".join(f'"{argument}{"\\" * (len(argument) - len(argument.rstrip("\\")))}"' for argument in self.arguments)


def _option_width(token: str) -> int:
    """Return how many tokens an engine option takes, its value included, or zero for any other token."""
    name, joined, _value = token.partition("=")
    if name in VALUED:
        return 1 if joined else 2
    return 1 if name in FLAGS else 0


def pre_tokens(argv: Sequence[str]) -> tuple[str, ...] | None:
    """Return every token but the command when the command is `pre`, else `None`; options may come before it."""
    index = 0
    while index < len(argv) and (width := _option_width(argv[index])):
        index += width
    return (*argv[:index], *argv[index + 1:]) if index < len(argv) and argv[index] == COMMAND else None


def _split_options(tokens: Sequence[str]) -> tuple[list[str], list[str]]:
    """Separate the engine options, with their values, from every other token, each in order."""
    options: list[str] = []
    others: list[str] = []
    index = 0
    while index < len(tokens):
        width = _option_width(tokens[index])
        (options if width else others).extend(tokens[index:index + max(width, 1)])
        index += max(width, 1)
    return options, others


def _check_token(token: str) -> None:
    """Refuse the legacy title word, and a character that a batch line would run or change."""
    if token.startswith(_TITLE):
        msg = f"Unsupported word {token!r}: the release title comes from version.txt only"
        raise WordsError(msg)
    if _UNSAFE.search(token):
        msg = f'Unsupported character in build argument {token!r}: none of & | < > ^ % ! " can reach the build unchanged'
        raise WordsError(msg)


def _read_words(others: Sequence[str]) -> tuple[frozenset[str], str | None, tuple[str, ...]]:
    """Return the legacy words given, the snapshot level and the build arguments, in one ordered pass."""
    seen: set[str] = set()
    level: str | None = None
    arguments: list[str] = []
    previous = ""
    for token in others:
        _check_token(token)
        if token in seen:
            msg = f"The word {token!r} is given twice"
            raise WordsError(msg)
        if token in _WORDS:
            seen.add(token)
        elif previous == _SNAPSHOT and _LEVEL.fullmatch(token):
            level = token
        else:
            arguments.append(token)
        previous = token
    return frozenset(seen), level, tuple(arguments)


def scan(tokens: Sequence[str]) -> BuildWords:
    """Read the tokens that follow `pre`.

    Raises:
        WordsError: A word is doubled, contradicts another or is no longer
            supported, or a token holds an unsafe character.
        HandoffError: The build arguments are too long for a handoff.
    """
    options, others = _split_options(tokens)
    seen, level, arguments = _read_words(others)
    if _SNAPSHOT in seen and (len(seen) > 1 or arguments):
        msg = f"'snap' takes a level at most, and runs no build: {' '.join(others)}"
        raise WordsError(msg)
    kind = BuildKind.SNAPSHOT if _SNAPSHOT in seen else BuildKind.RELEASE if _RELEASE in seen else BuildKind.ORDINARY
    words = BuildWords(kind, level, _MUST_FAIL in seen, arguments, tuple(options))
    check_size("build_params", words.build_params)
    return words


# eof
