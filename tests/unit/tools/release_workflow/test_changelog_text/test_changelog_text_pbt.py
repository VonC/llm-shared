"""Properties of line splitting and fence tracking.

Step 3 of v0.14.0 changelog-management. Any byte string splits into
non-empty lines that join back to it, each but the last ending with a line
feed. Documents built from plain lines and fenced blocks, with either line
ending, get exactly the blocks' lines marked inside: the opening fence, any
content (shorter fences, the other character, a same-length fence with an
info string) and the closing fence, never a plain line around them.
"""

from __future__ import annotations

from hypothesis import given, settings
from hypothesis import strategies as st

from tools.release_workflow.changelog.text import FenceTracker, split_lines

_PLAIN = st.text(alphabet="ab #-*.", max_size=12)
_SPACES = st.integers(min_value=0, max_value=3).map(lambda count: " " * count)


@st.composite
def _block(draw: st.DrawFn) -> list[tuple[str, bool]]:
    """Draw one fenced block, every line inside, closed by a matching fence."""
    char = draw(st.sampled_from("`~"))
    size = draw(st.integers(min_value=3, max_value=5))
    other = "~" if char == "`" else "`"
    opening = draw(_SPACES) + char * size + draw(st.text(alphabet="ab ", max_size=4))
    content = draw(st.lists(st.one_of(_PLAIN, st.sampled_from([other * 3, char * 2, char * size + " ab"])), max_size=3))
    closing = draw(_SPACES) + char * draw(st.integers(min_value=size, max_value=size + 2)) + draw(st.sampled_from(["", " ", "\t"]))
    return [(opening, True), *((line, True) for line in content), (closing, True)]


_DOCUMENT = st.lists(st.one_of(_PLAIN.map(lambda line: [(line, False)]), _block()), max_size=4)


@settings(max_examples=25)
@given(content=st.binary(max_size=120))
def test_any_bytes_split_and_join_to_themselves(content: bytes) -> None:
    """Splitting loses and adds nothing; only the last line may lack its line feed."""
    lines = split_lines(content)
    assert b"".join(lines) == content
    assert all(lines)
    assert all(line.endswith(b"\n") and b"\n" not in line[:-1] for line in lines[:-1])
    assert not lines or b"\n" not in lines[-1][:-1]


@settings(max_examples=12)
@given(document=_DOCUMENT, ending=st.sampled_from(["\n", "\r\n"]))
def test_fences_mark_exactly_the_lines_of_their_blocks(document: list[list[tuple[str, bool]]], ending: str) -> None:
    """A plain line is never inside; every line of a closed block is."""
    rows = [row for part in document for row in part]
    lines = split_lines("".join(line + ending for line, _inside in rows).encode("utf-8"))
    fences = FenceTracker("CHANGELOG.md", lines)
    assert [fences.inside(index) for index in range(len(lines))] == [inside for _line, inside in rows]


# eof
