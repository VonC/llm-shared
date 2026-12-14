"""Revision candidates: a changed or baseline-free section fails with status 2 and shows suggested ranges.

Step 8 of v0.14.0 changelog-management (design "Explicit revision of a
released section"; design decision Q15; requirement Q01). The v0.9.0 section
is written as the engine writes it, then edited as an author would:

- An editorial bullet inside the recorded list: one candidate, the lines at
  the recorded position, with the change replacing them would make; the
  whole message names the file, the section, the option and each range.
- The old list quoted in the notes, then the real list's bullet edited: the
  recorded-position and digest-match candidates, two passages, neither the
  real list.
- An editorial heading with bullets above the recorded list: the recorded
  position points at the editorial lines and the digest match at the shifted
  real list; naming that list with `--commit-list-lines` replaces it and
  keeps the editorial lines.
- An edit elsewhere that shifts nothing: one candidate, at the recorded
  position and matching the recorded list. A record whose list digest does
  not match an unchanged section is refused the same way. A recorded empty
  list is never searched for; a recorded position past a shrunk section
  stops at its last line.
- A section without a baseline: one candidate from the first level-three
  heading outside fenced blocks that matches a fresh group heading to the
  end of the content, or no candidate when none matches.
- No message shows a digest.

Code review round 1 of Step 8 added the recorded runs that lie outside an
unchanged section, whose digests a slice cut short at the end would still
match: a count stretched past the last list, an empty list past the end and
an offset on the heading. Each is refused with status 2, its suggested range
within the section, below the heading.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.changelog_support import (
    HEADER,
    encoded,
    released,
    root_text,
)
from tools.release_workflow.changelog.compose import compose
from tools.release_workflow.changelog.document import (
    parse_generated_file,
    root_preamble,
)
from tools.release_workflow.changelog.placement import ROOT
from tools.release_workflow.changelog.provenance import (
    SectionBaseline,
    baseline_of,
    normalized_sha256,
)
from tools.release_workflow.changelog.revision import (
    CommitListRegion,
    RegionCandidate,
    RevisionNeedsRegionError,
    fresh_list,
    locate,
    replace_region,
)
from tools.release_workflow.changelog.text import LineEnding, split_lines
from tools.release_workflow.sources.model import VersionToken

if TYPE_CHECKING:
    from tools.release_workflow.changelog.compose import ComposedSection
    from tools.release_workflow.changelog.document import Section

_REFUSED = 2
_VERSION = VersionToken.parse("0.9.0")
_HEADING = "## [v0.9.0] - 2026-11-12 - Groundhog Shares the Stopwatch"
_NOTES = "\nConsumer runs choose their budgets.\n"
_RECORDED = "### Old\n\n- feat: old\n\n### Features\n\n- feat: share the stopwatch\n"
_LIST = "### Old (v0.9.0)\n\n- feat: old\n\n### Features (v0.9.0)\n\n- feat: share the stopwatch\n"
_AT = "at the recorded position"
_MATCHING = "matching the recorded commit list"
_DIGEST = re.compile(r"[0-9a-f]{64}")
_NAME_IT = ("name the list's lines with --commit-list-lines <start>:<end>, line numbers of CHANGELOG.md, start included "
            "and end excluded, or leave the section as it is")


def _composed(commit_list: str, ending: LineEnding = LineEnding.LF) -> ComposedSection:
    """Compose the v0.9.0 section as the engine does, with the built-ins only."""
    return compose(_HEADING, _NOTES, commit_list, version=_VERSION, rules=(), ending=ending)


def _root(section: bytes, ending: LineEnding = LineEnding.LF) -> bytes:
    """Write the root as the engine does: the header, v0.10.0, then the v0.9.0 section last."""
    return root_preamble(HEADER.encode(), (), ending) + encoded(released("0.10.0"), ending) + section


def _edited(old: str, new: str, commit_list: str = _RECORDED, ending: LineEnding = LineEnding.LF) -> tuple[Section, SectionBaseline]:
    """Write v0.9.0 with its baseline, then replace one passage of it as an author would; return it read back."""
    composed = _composed(commit_list, ending)
    baseline = baseline_of(_VERSION, composed, composed.content)
    content = composed.content.replace(encoded(old, ending), encoded(new, ending), 1)
    return parse_generated_file(ROOT, _root(content, ending)).sections[1], baseline


def _refused(section: Section, baseline: SectionBaseline | None, commit_list: str = _RECORDED) -> RevisionNeedsRegionError:
    """Locate the list for a fresh rendering and return the status 2 failure, which must show no digest."""
    with pytest.raises(RevisionNeedsRegionError) as caught:
        locate(section, baseline, fresh_list(_composed(commit_list)))
    assert caught.value.exit_code == _REFUSED
    assert _DIGEST.search(str(caught.value)) is None
    return caught.value


def _ranges(failure: RevisionNeedsRegionError) -> list[tuple[int, int, str]]:
    """Return each candidate's start, end and reason."""
    return [(candidate.region.start, candidate.region.end, candidate.reason) for candidate in failure.candidates]


def test_an_editorial_bullet_inside_the_list_shows_the_recorded_position() -> None:
    """The section changed: nothing is located, and the one candidate shows what replacing it would change."""
    section, baseline = _edited("- feat: old\n", "- feat: old\n- docs: an editorial bullet\n")
    failure = _refused(section, baseline, "### Features\n\n- feat: share the stopwatch\n")
    assert failure.candidates == (RegionCandidate(CommitListRegion(ROOT, 19, 26), _AT, (
        "- line 19: ### Old (v0.9.0)", "- line 20:", "- line 21: - feat: old", "- line 22: - docs: an editorial bullet",
        "- line 23:", "- line 24: ### Features (v0.9.0)", "- line 25:", "+ line 19: ### Features (v0.9.0)", "+ line 20:",
        "+ line 21: - feat: share the stopwatch")),)
    assert str(failure) == "\n".join([
        "CHANGELOG.md:15: section 0.9.0 changed since the engine wrote its commit list: the engine cannot tell an edit "
        f"inside that list from an edit elsewhere, so it writes nothing; {_NAME_IT}. Suggested range, to correct as needed:",
        "- 19:26, at the recorded position:", *(f"    {line}" for line in failure.candidates[0].differences)])


def test_an_old_list_quoted_in_the_notes_shows_both_passages() -> None:
    """The old list quoted below the notes, then the real list's bullet edited: two candidates, neither the real list."""
    quoted = f"\nConsumer runs choose their budgets.\n\nThe list before the parser change:\n\n{_LIST}\n"
    section, baseline = _edited(f"{_NOTES}\n{_LIST}", f"{quoted}\n{_LIST.replace('stopwatch', 'stopwatch, edited')}")
    assert _ranges(_refused(section, baseline)) == [(19, 26, _AT), (21, 28, _MATCHING)]


def test_an_editorial_heading_above_the_list_shifts_it_to_the_digest_match() -> None:
    """The recorded position now holds the editorial lines; naming the shifted real list replaces it and keeps them."""
    editorial = "### 🚀 Features\n\n- docs: highlights\n\n"
    section, baseline = _edited("### Old", f"{editorial}### Old")
    assert _ranges(_refused(section, baseline)) == [(19, 26, _AT), (23, 30, _MATCHING)]
    fresh = fresh_list(_composed("### Features\n\n- feat: share the stopwatch\n"))
    revised = replace_region(section, locate(section, baseline, fresh, lines=(23, 30)), fresh, ending=LineEnding.LF)
    assert revised == f"{_HEADING}\n{_NOTES}\n{editorial}### Features (v0.9.0)\n\n- feat: share the stopwatch\n".encode()


def test_an_edit_that_shifts_nothing_shows_one_matching_candidate() -> None:
    """A word of the notes changed: the recorded position still holds the recorded list, shown once with both reasons."""
    section, baseline = _edited("choose", "pick")
    assert _ranges(_refused(section, baseline)) == [(19, 26, f"{_AT}, {_MATCHING}")]


def test_a_record_whose_list_digest_does_not_match_is_refused() -> None:
    """The section is as written, but the recorded list digest does not match its lines: the record is not trusted."""
    section, baseline = _edited("", "")
    stale = SectionBaseline(_VERSION, baseline.section_sha256, 4, 7, "0" * 64)
    failure = _refused(section, stale)
    assert _ranges(failure) == [(19, 26, _AT)]
    assert str(failure).startswith(
        "CHANGELOG.md:15: section 0.9.0 is as the engine wrote it, but the commit-list digest recorded for it in "
        "docs/CHANGELOG.provenance.json does not match the lines at its recorded position, so the engine writes nothing; ")


def test_a_recorded_empty_list_is_never_searched_for() -> None:
    """An empty list recorded at its insertion point, the notes edited: one empty candidate there, no match elsewhere."""
    section, baseline = _edited("choose", "pick", "")
    failure = _refused(section, baseline, "### Features\n\n- feat: share the stopwatch\n")
    assert (baseline.commit_list_offset, baseline.commit_list_lines) == (3, 0)
    assert failure.candidates == (RegionCandidate(CommitListRegion(ROOT, 18, 18), _AT, (
        "+ line 18: ### Features (v0.9.0)", "+ line 19:", "+ line 20: - feat: share the stopwatch")),)


def test_a_recorded_position_past_a_shrunk_section_stops_at_its_last_line() -> None:
    """The whole list deleted by hand: the recorded position stops after the last line left."""
    section, baseline = _edited(f"\n{_LIST}", "")
    assert _ranges(_refused(section, baseline)) == [(18, 18, _AT)]


def test_a_baseline_free_section_proposes_the_first_matching_group_heading() -> None:
    """A section dev_workflow wrote: the candidate starts at the first matching group heading outside fenced blocks."""
    legacy = (f"{_HEADING}\n\nNotes.\n\n### Highlights\n\n- editorial\n\n```\n### Features (v0.9.0)\n```\n\n"
              "### Features (v0.9.0)\n\n- feat: share the stopwatch\n\n")
    section = parse_generated_file(ROOT, root_text([released("0.10.0"), legacy, released("0.8.0")]).encode()).sections[1]
    failure = _refused(section, None, "### Features\n\n- feat: share the stopwatch\n- feat: more\n")
    assert failure.candidates == (RegionCandidate(CommitListRegion(ROOT, 27, 30),
                                                  "from the first group heading the fresh list also has",
                                                  ("+ line 30: - feat: more",)),)
    assert str(failure) == "\n".join([
        "CHANGELOG.md:15: section 0.9.0 has no commit-list baseline in docs/CHANGELOG.provenance.json: the engine did not "
        f"write its commit list, so it cannot tell where that list is, and writes nothing; {_NAME_IT}. Suggested range, to "
        "correct as needed:", "- 27:30, from the first group heading the fresh list also has:", "    + line 30: - feat: more"])


def test_a_baseline_free_section_without_a_matching_heading_has_no_candidate() -> None:
    """No level-three heading matches a fresh group: the failure says so and suggests no range."""
    section = parse_generated_file(ROOT, _root(_composed(_RECORDED).content)).sections[1]
    failure = _refused(section, None, "### Fixes\n\n- fix: count\n")
    assert failure.candidates == ()
    assert str(failure).endswith(f"{_NAME_IT}. No suggested range: no level-three heading of the section outside fenced "
                                 "blocks matches a group heading of the fresh list")


@pytest.mark.parametrize(("position", "suggested"), [
    ((4, 10, 4, 11), (19, 26)),
    ((20, 0, 0, 0), (26, 26)),
    ((0, 4, 0, 4), (16, 19)),
])
def test_a_recorded_run_outside_the_section_is_refused_with_ranges_inside_it(position: tuple[int, int, int, int],
                                                                              suggested: tuple[int, int]) -> None:
    """A count stretched past the last list, an empty list past the end, an offset on the heading: each refused."""
    section, baseline = _edited("", "")
    offset, count, begin, end = position
    digest = normalized_sha256(b"".join(split_lines(section.span)[begin:end]))
    failure = _refused(section, SectionBaseline(_VERSION, baseline.section_sha256, offset, count, digest))
    assert _ranges(failure) == [(*suggested, _AT)]
    assert str(failure).startswith(
        "CHANGELOG.md:15: section 0.9.0 is as the engine wrote it, but the commit-list position recorded for it in "
        "docs/CHANGELOG.provenance.json does not lie below its heading within the section, so the engine writes "
        "nothing; ")


# eof
