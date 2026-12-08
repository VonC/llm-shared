r"""Properties of the replacement grammar and of literal rules.

Step 5 of v0.14.0 changelog-management (design "The .changelog-fixes.toml
format and matching on bytes"):

- A replacement written from literal text, the escapes `\n`, `\t` and `\\`
  and group references `\N` or `\g<N>` parses back to the bytes and groups it
  was written from, and expands each group to the text it captured.
- A rule whose pattern is an escaped literal and whose replacement is literal
  text changes the content exactly as `bytes.replace` does, non-ASCII text
  included.
"""

from __future__ import annotations

import re
from itertools import pairwise

from hypothesis import assume, given, settings
from hypothesis import strategies as st

from tools.release_workflow.changelog.rules import (
    Replacement,
    Rule,
    apply,
    compile_pattern,
    parse_replacement,
)

_LITERAL = st.text(st.characters(exclude_characters="\\", exclude_categories=("Cs",)), max_size=6)
_ESCAPES = {"\\n": b"\n", "\\t": b"\t", "\\\\": b"\\"}
_GROUPS = 3


@st.composite
def _pieces(draw: st.DrawFn) -> list[tuple[str, bytes | int]]:
    """Draw replacement pieces: literal text, an escape, or a group in either spelling."""
    pieces: list[tuple[str, bytes | int]] = []
    for kind in draw(st.lists(st.sampled_from(("literal", "escape", "group", "named")), max_size=6)):
        if kind == "literal":
            text = draw(_LITERAL)
            pieces.append((text, text.encode()))
        elif kind == "escape":
            escape = draw(st.sampled_from(sorted(_ESCAPES)))
            pieces.append((escape, _ESCAPES[escape]))
        else:
            number = draw(st.integers(min_value=1, max_value=_GROUPS))
            pieces.append((f"\\g<{number}>" if kind == "named" else f"\\{number}", number))
    return pieces


def _joined(pieces: list[tuple[str, bytes | int]]) -> tuple[bytes | int, ...]:
    """Join adjacent literal bytes, as the parser gathers them."""
    parts: list[bytes | int] = []
    for _text, part in pieces:
        if isinstance(part, bytes) and parts and isinstance(parts[-1], bytes):
            parts[-1] += part
        elif part != b"":
            parts.append(part)
    return tuple(parts)


@settings(max_examples=12)
@given(pieces=_pieces())
def test_a_written_replacement_parses_back_and_expands_its_groups(pieces: list[tuple[str, bytes | int]]) -> None:
    """The parsed parts are the written ones; expanding them on a match puts each group's text in place."""
    text = "".join(written for written, _part in pieces)
    assume(not any(re.fullmatch(r"\\\d", written) and following[:1].isdigit()
                   for (written, _part), (following, _next) in pairwise(pieces)))
    replacement = parse_replacement(text, _GROUPS, rule="rule 1")
    assert replacement == Replacement(_joined(pieces))
    match = re.fullmatch("(a)(bé)(c)".encode(), "abéc".encode())
    assert match is not None
    expected = b"".join(part if isinstance(part, bytes) else match.group(part) for _text, part in pieces)
    assert replacement.expand(match) == expected


@settings(max_examples=12)
@given(content=st.text(max_size=30), old=st.text(min_size=1, max_size=3), new=_LITERAL)
def test_a_literal_rule_changes_the_content_as_bytes_replace_does(content: str, old: str, new: str) -> None:
    """An escaped literal pattern and a literal replacement give `bytes.replace`, match for match."""
    pattern = compile_pattern(re.escape(old), rule="rule 1")
    rule = Rule(1, ".changelog-fixes.toml", pattern, parse_replacement(new, pattern.groups, rule="rule 1"))
    assert apply(content.encode(), (rule,)) == content.encode().replace(old.encode(), new.encode())


# eof
