"""Properties of the words of `pre`: no build argument is lost, moved or respelled.

Step 5 of v0.14.0 build-release-lifecycle. Engine options are inserted at any
place between build arguments that look like options, words and paths. The quoted list is read back by a
small reader of the C runtime's rules, which most programs follow.
"""

from __future__ import annotations

import re

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from tools.release_workflow.lifecycle.words import BuildWords, scan

_OPTIONS = (("--non-interactive",), ("--invocation", "0123456789abcdef"), ("--input-file=a b",))
_PART = st.sampled_from([*((True, option) for option in _OPTIONS), *(
    (False, (argument,)) for argument in ("-k", "x y", "--accept", "--", "minor", "", "C:\\d\\", "a\\\\", "\\", "a\\b", "--x=a b", "é🐍"))])
_QUOTED = re.compile(r'"((?:[^"\\]|\\+(?!["\\])|(?:\\\\)+(?="))*)"(?: |$)')


def _read_back(line: str) -> tuple[str, ...]:
    """Split a quoted list; only backslashes before a closing quote are doubled."""
    words = [match[1] for match in _QUOTED.finditer(line)]
    return tuple(word[:len(word) - (len(word) - len(word.rstrip("\\"))) // 2] for word in words)


def _tokens(parts: list[tuple[bool, tuple[str, ...]]], kinds: set[bool]) -> tuple[str, ...]:
    """Join the tokens of the parts that are options (`True`), arguments (`False`) or both."""
    return tuple(token for option, tokens in parts if option in kinds for token in tokens)


@pytest.mark.parametrize("release", [False, True])
@settings(max_examples=25)
@given(parts=st.lists(_PART, max_size=8))
def test_arguments_keep_their_order_and_spelling(parts: list[tuple[bool, tuple[str, ...]]], *, release: bool) -> None:
    """The options leave, everything else stays, and scanning the result again changes nothing."""
    arguments = _tokens(parts, {False})
    words = scan([*(["rel"] if release else []), *_tokens(parts, {False, True})])
    assert (words.arguments, words.options) == (arguments, _tokens(parts, {True}))
    assert _read_back(words.build_params) == arguments
    assert scan(words.tokens) == BuildWords(words.kind, arguments=arguments)


# eof
