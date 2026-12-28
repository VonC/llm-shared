"""Property of the transaction ids: the pattern every reader uses accepts every id the engine issues.

Step 6 of v0.14.0 build-release-lifecycle.
"""

from __future__ import annotations

from datetime import timedelta, timezone
from typing import TYPE_CHECKING

from hypothesis import given, settings
from hypothesis import strategies as st

from tools.release_workflow.invocation import TRANSACTION_ID
from tools.release_workflow.lifecycle.transaction import new_id

if TYPE_CHECKING:
    from datetime import datetime

_ZONES = st.integers(-12, 14).map(lambda hours: timezone(timedelta(hours=hours)))


@settings(max_examples=40)
@given(now=st.datetimes(timezones=_ZONES), random=st.binary(min_size=8, max_size=8))
def test_every_issued_id_is_accepted(now: datetime, random: bytes) -> None:
    """Whatever the local time and the random digits, years of fewer than four digits included."""
    assert TRANSACTION_ID.fullmatch(new_id(lambda: now, lambda _size: random.hex())) is not None


# eof
