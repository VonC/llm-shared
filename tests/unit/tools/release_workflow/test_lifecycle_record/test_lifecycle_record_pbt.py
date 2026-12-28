"""Properties of the transaction record: any text and any digest it holds reads back unchanged.

Step 6 of v0.14.0 build-release-lifecycle. A path or a branch may hold any
character Windows and Git allow, a lone surrogate included.
"""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from hypothesis import given, settings
from hypothesis import strategies as st

from tests.unit.tools.release_workflow.lifecycle_support import AT, first_record
from tools.release_workflow.git_index import IndexEntry
from tools.release_workflow.lifecycle.record import (
    Intent,
    IntentKind,
    IntentState,
    KeptPath,
    TransactionRecord,
)

_FIRST = first_record(Path("C:/projects/demo"))
_TEXT = st.text(alphabet=st.sampled_from('aé🐍"\\\n\t\x00\ud800'), max_size=6)
_ENTRY = st.none() | st.builds(IndexEntry, st.sampled_from(["100644", "120000"]), _TEXT, st.integers(0, 3))
_KEPT = st.builds(KeptPath, _TEXT, _TEXT, _ENTRY, st.none() | _TEXT, st.none() | _TEXT)
_INTENTS = st.builds(Intent, st.sampled_from(IntentKind), _TEXT, st.none() | _TEXT, st.none() | _TEXT, st.sampled_from(IntentState))


@settings(max_examples=8)
@given(kept=st.lists(_KEPT, max_size=2), intents=st.lists(_INTENTS, max_size=2), branch=_TEXT)
def test_any_text_reads_back(kept: list[KeptPath], intents: list[Intent], branch: str) -> None:
    """Decoding returns the record that was encoded, whatever its texts hold."""
    record = replace(_FIRST, kept=tuple(kept), intents=tuple(intents), original=replace(_FIRST.original, branch=branch), started=AT)
    assert TransactionRecord.decode(record.encode()) == record


# eof
