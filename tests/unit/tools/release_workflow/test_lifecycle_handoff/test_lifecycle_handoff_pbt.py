"""Properties of the handoff: any title on one line reaches the build unchanged, in both expansion modes.

Step 5 of v0.14.0 build-release-lifecycle. Titles favor the characters `cmd`
gives a meaning to; an exhaustive case beside this file covers whole Unicode
blocks at less cost than drawing from them. The model of `cmd` that reads the file shares no code with
the encoder, and holds variables a wrong escape would expand.
"""

from __future__ import annotations

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from tests.unit.tools.release_workflow import command_expansion_model as model
from tools.release_workflow.lifecycle.handoff import Handoff

_BUILD = "0123456789abcdef" * 2
_TITLE = st.text(alphabet='%!^&|<>()"= \taPé🐍', max_size=12)


@pytest.mark.parametrize("delayed", [False, True])
@settings(max_examples=20)
@given(title=_TITLE)
def test_any_title_survives_both_modes(title: str, *, delayed: bool) -> None:
    """The caller holds the exact title after the call."""
    content = Handoff(_BUILD, "1.0.0", title).encode()
    after = model.call(content, {"a": "wrong", "P": "wrong", "project_title": "stale"}, delayed=delayed)
    assert after.get("project_title", "") == title
    assert after["release_handoff_id"] == _BUILD


@settings(max_examples=15)
@given(title=_TITLE, params=_TITLE)
def test_any_handoff_is_read_back(title: str, params: str) -> None:
    """Decoding returns what was encoded."""
    handoff = Handoff(_BUILD, "1.0.0", title, build_params=params)
    assert Handoff.decode(handoff.encode()) == handoff


# eof
