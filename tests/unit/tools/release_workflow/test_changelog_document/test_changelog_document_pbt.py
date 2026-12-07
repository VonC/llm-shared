"""Properties of the arrangement of sections.

Step 3 of v0.14.0 changelog-management. Existing sections, parsed from an
archive with random bodies and trailing blank or space-only lines, are put
in a random order with generated sections between them. With either line
ending, the arrangement keeps the preamble, parses back to one section per
piece in that order, every existing span unchanged byte for byte and every
generated section equal to its content once trailing blank lines are set
aside.
"""

from __future__ import annotations

from hypothesis import given, settings
from hypothesis import strategies as st

from tests.unit.tools.release_workflow.changelog_support import (
    archive_range,
    archive_text,
    encoded,
)
from tools.release_workflow.changelog.document import (
    Generated,
    Section,
    arrange,
    parse_generated_file,
    same_as_generated,
)
from tools.release_workflow.changelog.text import LineEnding

_ARCHIVE = archive_range("0.0.0", "0.99.0")
_BODY = st.lists(st.text(alphabet="abc -*.", max_size=10), max_size=3).map(lambda lines: "".join(f"{line}\n" for line in lines))
_TRAIL = st.sampled_from(["", "\n", "  \n\n", "\n\n\n"])


@settings(max_examples=12)
@given(existing=st.lists(st.tuples(_BODY, _TRAIL), min_size=1, max_size=4), fresh=st.lists(_BODY, max_size=2),
       ending=st.sampled_from(list(LineEnding)), data=st.data())
def test_arrangements_keep_every_existing_byte(existing: list[tuple[str, str]], fresh: list[str], ending: LineEnding,
                                               data: st.DataObject) -> None:
    """Each existing span lands whole and unchanged, in the drawn order."""
    texts = [f"## [v0.{index}.0] - T{index}\n{body}{trail}" for index, (body, trail) in enumerate(existing)]
    parsed = parse_generated_file(_ARCHIVE.file, encoded(archive_text(_ARCHIVE, texts), ending), ending)
    created = [Generated(encoded(f"## [v1.{index}.0] - G{index}\n{body}", ending)) for index, body in enumerate(fresh)]
    order: list[Section | Generated] = data.draw(st.permutations([*parsed.sections, *created]))
    result = parse_generated_file(_ARCHIVE.file, arrange(parsed.preamble, order, ending), ending)
    assert result.preamble == parsed.preamble
    assert len(result.sections) == len(order)
    for piece, section in zip(order, result.sections, strict=True):
        if isinstance(piece, Section):
            assert section.span == piece.span
        else:
            assert same_as_generated(section.span, piece.content)


# eof
