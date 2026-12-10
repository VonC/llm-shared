"""The plan digest: independent of the order of the writes, changed by any byte of any captured or new content.

Step 10 of v0.14.0 changelog-management (design "The changelog transition
and its write set"; design decision Q01). The listing sorts the writes by
the bytes of their paths, so the order the plan holds them in never changes
the digest: the drawn order, its reverse and the order of the paths agree
(no shuffle is drawn, which keeps the test inside its budget); every
captured and new byte enters a SHA-256 of the listing, so changing one byte
of one side of one write changes it. Plans are built
directly from generated writes: up to three distinct paths, any action, each
side absent or up to 16 bytes; the changed side is given one byte when it is
absent or empty, so no example is discarded. Eight examples each keep the
lifecycle inside its CPU budget.
"""

from __future__ import annotations

from dataclasses import replace

from hypothesis import given, settings
from hypothesis import strategies as st

from tools.release_workflow.changelog.planning import (
    ChangelogPlan,
    PlannedWrite,
    WriteAction,
    plan_digest,
)
from tools.release_workflow.sources.model import VersionToken

_PATHS = st.lists(st.text(alphabet="abcdefghij./-_", min_size=1, max_size=8), min_size=1, max_size=3, unique=True)
_SIDE = st.none() | st.binary(max_size=16)


@st.composite
def _writes(draw: st.DrawFn) -> list[PlannedWrite]:
    """Draw writes of distinct paths, each with an action and two sides."""
    return [PlannedWrite(path, draw(st.sampled_from(WriteAction)), draw(_SIDE), draw(_SIDE)) for path in draw(_PATHS)]


def _plan(writes: list[PlannedWrite]) -> ChangelogPlan:
    """Hold the writes in a plan whose other fields are empty."""
    return ChangelogPlan(tuple(writes), created=(), revised=(), moved=(), dropped=(), renders=(), notices=(),
                         needs_confirmation=False, preview=(), target=VersionToken.parse("0.0.1"))


def _with_side(write: PlannedWrite, *, captured: bool, content: bytes) -> PlannedWrite:
    """Return the write with its captured or new side replaced."""
    return replace(write, captured=content) if captured else replace(write, new=content)


@settings(max_examples=8)
@given(writes=_writes())
def test_the_digest_ignores_the_order_of_the_writes(writes: list[PlannedWrite]) -> None:
    """The drawn order, its reverse and the order of the paths give the same digest."""
    digest = plan_digest(_plan(writes))
    assert plan_digest(_plan(writes[::-1])) == digest
    assert plan_digest(_plan(sorted(writes, key=lambda write: write.path))) == digest


@settings(max_examples=8)
@given(writes=_writes(), data=st.data())
def test_the_digest_changes_with_any_byte(writes: list[PlannedWrite], data: st.DataObject) -> None:
    """Changing one byte of one captured or new side changes the digest."""
    index = data.draw(st.integers(0, len(writes) - 1))
    captured = data.draw(st.booleans())
    side = writes[index].captured if captured else writes[index].new
    content = side or b"\x00"
    base = _with_side(writes[index], captured=captured, content=content)
    position = data.draw(st.integers(0, len(content) - 1))
    flipped = content[:position] + bytes([(content[position] + 1) % 256]) + content[position + 1:]
    changed = _with_side(base, captured=captured, content=flipped)
    before, after = [*writes[:index], base, *writes[index + 1:]], [*writes[:index], changed, *writes[index + 1:]]
    assert plan_digest(_plan(after)) != plan_digest(_plan(before))


# eof
