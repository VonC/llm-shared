"""The TOML writer round trip for any pattern and replacement text.

Step 5 of v0.14.0 changelog-management (design "Conversion from
.changelog.fixes", the TOML writer): a pattern and a replacement holding
quotes, backslashes, control characters and non-ASCII text are written as
literal or basic strings that `tomllib` reads back as the same text.
"""

from __future__ import annotations

import tomllib

from hypothesis import given, settings
from hypothesis import strategies as st

from tools.release_workflow.changelog.legacy_rules import LegacyRule, write_toml

_VALUE = st.text(st.one_of(st.sampled_from("'\"\\\t\r\n\x00\x08\x1f\x7f\x85\u2028é"), st.characters(exclude_categories=("Cs",))),
                 max_size=12)


@settings(max_examples=12)
@given(values=st.lists(st.tuples(_VALUE, _VALUE), max_size=3))
def test_written_rules_read_back_as_the_same_text(values: list[tuple[str, str]]) -> None:
    """Each table holds the pattern and replacement exactly as given."""
    rules = [LegacyRule(number, pattern, replace, (), ()) for number, (pattern, replace) in enumerate(values, start=1)]
    assert tomllib.loads(write_toml(rules).decode()).get("rule", []) == [
        {"pattern": pattern, "replace": replace} for pattern, replace in values]


# eof
