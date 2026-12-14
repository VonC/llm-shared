"""A generated section built from scratch: heading, notes, commit list, labels, then built-ins and project rules.

Step 6 of v0.14.0 changelog-management (design "Composing a generated
section"; decision Q06):

- The snapshot, untagged and released headings keep the token's spelling.
- The notes keep their text with the set's line ending, trailing blank
  lines removed; the commit list follows after one blank line.
- Every unlabeled `### ` line outside fenced blocks gets ` (vX.Y.Z)` with
  the core version, notes headings included, as the labeler does today.
- The built-ins run before the project rules, on the section's bytes; the
  result must still be one section with the same heading and the set's
  line ending: a changed heading, a line ending other than the set's, a new
  level-two heading or an open fence fails naming its source, the notes,
  the commit list or the rule.
- A released section returns the offset and line count of its commit list
  after the rules, its start followed through each match on the whole
  section, a match reading the blank line above the list included; a rule
  erasing that start fails naming the rule; the same inputs give the same
  bytes.
"""

from __future__ import annotations

import pytest

from tools.release_workflow.changelog.classification import Case, Classification
from tools.release_workflow.changelog.compose import (
    ComposedSection,
    compose,
    released_heading,
)
from tools.release_workflow.changelog.headings import HeadingError
from tools.release_workflow.changelog.rules import RULES_FILE, Rule, read_rules
from tools.release_workflow.changelog.text import ChangelogError, LineEnding
from tools.release_workflow.sources.model import VersionToken

SNAPSHOT = VersionToken(0, 15, 0, snapshot=True)
INVALID = 2
CORE = VersionToken(0, 15, 0)
RELEASED = "## [v0.15.0] - 2026-12-08 - Stopwatch"
UNRELEASED = "## [v0.15.0-SNAPSHOT unreleased] Stopwatch"
LIST = "### 🚀 Features\n- feat: share the stopwatch\n\n### 🐛 Bug Fixes\n- fix: keep the lap\n"


def _rules(*pairs: tuple[str, str]) -> tuple[Rule, ...]:
    """Read project rules from pattern and replacement pairs, written as TOML literal strings."""
    content = "".join(f"[[rule]]\npattern = '{pattern}'\nreplace = '{replace}'\n" for pattern, replace in pairs)
    return read_rules(content.encode(), path=RULES_FILE)


def _compose(heading: str = UNRELEASED, notes: str = "", commit_list: str = LIST, *, rules: tuple[Rule, ...] = (),
             ending: LineEnding = LineEnding.LF) -> ComposedSection:
    """Compose with the snapshot token's core version and notes from `version.txt`."""
    return compose(heading, notes, commit_list, version=SNAPSHOT, rules=rules, ending=ending)


def _lines(section: ComposedSection) -> list[str]:
    """Return the section's lines without their LF terminators."""
    return section.content.decode().split("\n")[:-1]


@pytest.mark.parametrize(("token", "heading"), [
    (SNAPSHOT, "## [v0.15.0-SNAPSHOT unreleased] Stopwatch"),
    (CORE, "## [v0.15.0 unreleased] Stopwatch"),
])
def test_unreleased_headings_keep_the_tokens_spelling(token: VersionToken, heading: str) -> None:
    """The snapshot and untagged headings keep the token's spelling as the section's first line."""
    built = Classification(Case.TARGET, CORE, token, (), None).heading("Stopwatch")
    assert built == heading
    assert _compose(built, commit_list="").content == f"{heading}\n".encode()


def test_the_released_heading_always_has_v_the_date_and_the_title() -> None:
    """The released heading has `v`, the core version, the date and the title when given."""
    assert released_heading(SNAPSHOT, "2026-12-08", "Stopwatch") == RELEASED
    assert released_heading(CORE, "2026-12-08", "") == "## [v0.15.0] - 2026-12-08 -"
    section = _compose(RELEASED, commit_list="", ending=LineEnding.CRLF)
    assert (section.heading, section.content) == (RELEASED, f"{RELEASED}\r\n".encode())


def test_a_heading_outside_the_generated_forms_is_refused() -> None:
    """A heading outside the generated forms is refused."""
    with pytest.raises(HeadingError):
        _compose("## [v0.15.0] typo")


def test_notes_take_the_sets_ending_and_lose_trailing_blank_lines() -> None:
    """The notes keep a leading empty line, take the set's CRLF and lose their trailing blank lines."""
    section = _compose(notes="\r\nIntro.\r\n\r\n- point\n\n \t\n", commit_list="- a\n", ending=LineEnding.CRLF)
    assert section.content == f"{UNRELEASED}\r\n\r\nIntro.\r\n\r\n- point\r\n\r\n- a\r\n".encode()


@pytest.mark.parametrize(("notes", "commit_list", "lines"), [
    ("", "- a", ["", "- a"]),
    ("Notes.\n", "", ["Notes."]),
    ("\n\n", "\n", []),
    ("Notes.", "- a\n- b\n", ["Notes.", "", "- a", "- b"]),
])
def test_the_commit_list_follows_one_blank_line_and_either_part_may_be_empty(notes: str, commit_list: str, lines: list[str]) -> None:
    """One blank line separates notes and list; an empty part adds nothing."""
    assert _lines(_compose(notes=notes, commit_list=commit_list)) == [UNRELEASED, *lines]


def test_every_unlabeled_level_three_line_outside_fences_gets_the_core_label() -> None:
    """Unlabeled `### ` lines outside fences get the core label before their ending; others stay."""
    notes = "### Key changes\n```text\n### quoted\n```\n#### deeper\n ### indented\n###no space\n"
    commit_list = "### 🚀 Features\n- a\n### Fixes (v0.14.0)\n- b\n"
    assert _lines(_compose(notes=notes, commit_list=commit_list)) == [
        UNRELEASED, "### Key changes (v0.15.0)", "```text", "### quoted", "```", "#### deeper", " ### indented", "###no space",
        "", "### 🚀 Features (v0.15.0)", "- a", "### Fixes (v0.14.0)", "- b",
    ]
    crlf = _compose(commit_list="### F\n", ending=LineEnding.CRLF).content
    assert crlf.endswith(b"### F (v0.15.0)\r\n")


def test_the_built_ins_run_before_the_project_rules_on_the_section() -> None:
    """A project rule turning `- ` into `* ` keeps its result, so it ran after the built-in doing the reverse."""
    commit_list = "* feat: see https://example.org/a\n- fix: done \n"
    rules = _rules((r"(?m)^- fix", "* fix"), ("Stopwatch", "Stopwatch"))
    assert _lines(_compose(commit_list=commit_list, rules=rules)) == [
        UNRELEASED, "", "- feat: see <https://example.org/a>", "* fix: done",
    ]


def test_a_rule_changing_the_heading_fails_naming_it() -> None:
    """A rule that changes the heading fails with status 2 naming it."""
    with pytest.raises(ChangelogError, match=r"^rule 2 of \.changelog-fixes\.toml changes the section heading") as caught:
        _compose(rules=_rules(("x", "y"), ("Stopwatch", "Lap")))
    assert caught.value.exit_code == INVALID


@pytest.mark.parametrize(("ending", "notes", "pair", "found"), [
    (LineEnding.CRLF, "Alpha Beta\n", (r"Alpha Beta", r"Alpha\nBeta"), "section:2: ends with LF, but the set uses CRLF"),
    (LineEnding.LF, "Alpha\rBeta\n", (r"Alpha(\r)Beta", r"Alpha\1\nBeta"), "section:2: ends with CRLF, but the set uses LF"),
])
def test_a_rule_writing_another_line_ending_fails_naming_it_and_the_line(ending: LineEnding, notes: str,
                                                                         pair: tuple[str, str], found: str) -> None:
    """A replacement whose line ending is not the set's fails with status 2 naming the rule and the first such line."""
    with pytest.raises(ChangelogError) as caught:
        _compose(notes=notes, rules=_rules(pair), ending=ending)
    assert caught.value.exit_code == INVALID
    assert str(caught.value).startswith(f"rule 1 of {RULES_FILE} writes a line ending other than the set's in the section "
                                        f"{UNRELEASED!r}; {found}")


@pytest.mark.parametrize("ending", [LineEnding.LF, LineEnding.CRLF])
def test_a_multiline_replacement_in_the_sets_line_ending_passes(ending: LineEnding) -> None:
    """A replacement reusing the line ending its pattern matched splits a line in the set's own ending."""
    section = _compose(RELEASED, notes="Alpha Beta\nMore.\n", rules=_rules((r"Alpha Beta(\r?\n)", r"Alpha\1Beta\1")),
                       ending=ending)
    end = ending.terminator
    assert section.content.startswith(RELEASED.encode() + end + b"Alpha" + end + b"Beta" + end + b"More." + end + end)
    assert (section.commit_list_offset, section.commit_list_lines) == (5, 5)


def test_a_rule_adding_a_level_two_heading_fails_naming_it_and_the_line() -> None:
    """A rule that adds a level-two heading fails naming it and the section line."""
    message = r"^rule 1 of \.changelog-fixes\.toml adds a level-two heading at line 6 of the section"
    with pytest.raises(ChangelogError, match=message):
        _compose(rules=_rules((r"(?m)^### 🐛", "## 🐛")))


def test_a_level_two_heading_in_the_notes_or_the_commit_list_fails_naming_its_source() -> None:
    """A level-two heading in the notes or the list fails naming its file and line."""
    with pytest.raises(ChangelogError, match=r"^version\.txt:3: a level-two heading in the notes would start another section"):
        _compose(notes="Intro.\n## Key changes\n")
    with pytest.raises(ChangelogError, match=r"^the git-cliff commit list:2: a level-two heading"):
        _compose(commit_list="- a\n## b\n")


def test_a_fence_left_open_fails_naming_the_notes_the_commit_list_or_the_rule() -> None:
    """A fence left open fails naming the notes file, the commit list or the rule."""
    with pytest.raises(ChangelogError, match=r"^version\.txt:3: a fenced code block opens here and never closes"):
        _compose(notes="Intro.\n```text\ncode\n")
    with pytest.raises(ChangelogError, match=r"^tag v0\.13\.0 message:2: a fenced code block opens here"):
        compose(UNRELEASED, "~~~\n", LIST, version=SNAPSHOT, rules=(), ending=LineEnding.LF, notes_source="tag v0.13.0 message")
    with pytest.raises(ChangelogError, match=r"^the git-cliff commit list:2: a fenced code block opens here"):
        _compose(commit_list="- a\n```\n")
    expected = r"^rule 1 of \.changelog-fixes\.toml leaves a fenced code block open in the section '## \[v0\.15\.0-SNAPSHOT .*'; section:2: a fenced"
    with pytest.raises(ChangelogError, match=expected):
        _compose(notes="~~~\ncode\n~~~\nafter\n", rules=_rules((r"code\n~~~", "code")))


def test_a_released_section_returns_its_commit_list_position_after_the_rules() -> None:
    """A released section gives its list's offset and line count, moved by rules that join lines."""
    section = _compose(RELEASED, notes="Intro.\n\nMore.\n", ending=LineEnding.CRLF)
    assert (section.commit_list_offset, section.commit_list_lines) == (5, 5)
    lines = section.content.split(b"\r\n")
    assert lines[5:10] == [line.encode() for line in LIST.replace("Features", "Features (v0.15.0)")
                           .replace("Fixes", "Fixes (v0.15.0)").split("\n")[:-1]]
    joined = _compose(RELEASED, notes="Intro.\n\nMore.\n", rules=_rules((r"Intro\.\n\n", "Intro. "), (r"\n\n###", r"\n###")))
    assert (joined.commit_list_offset, joined.commit_list_lines) == (2, 4)


def test_an_empty_released_list_points_at_the_end_and_an_unreleased_one_has_no_position() -> None:
    """An empty released list sits at the end with no line; an unreleased section has no position."""
    empty = _compose(RELEASED, notes="Intro.\n", commit_list="")
    assert (empty.commit_list_offset, empty.commit_list_lines) == (2, 0)
    unreleased = _compose(notes="Intro.\n")
    assert (unreleased.commit_list_offset, unreleased.commit_list_lines) == (None, 0)


def test_an_empty_released_list_keeps_its_insertion_point_through_the_rules() -> None:
    """An empty list stays at the section's end: text a rule adds there joins it, text added above it moves it."""
    added = _compose(RELEASED, notes="Intro.\n", commit_list="", rules=_rules((r"\Z", r"- chore: none\n")))
    assert (added.commit_list_offset, added.commit_list_lines) == (2, 1)
    assert added.content.endswith(b"Intro.\n- chore: none\n")
    above = _compose(RELEASED, notes="Intro.\n", commit_list="", rules=_rules((r"Intro\.\n", r"Intro.\nMore.\n")))
    assert (above.commit_list_offset, above.commit_list_lines) == (3, 0)


@pytest.mark.parametrize("pair", [(r"(?<=\n\n)### 🚀", "### ✨"), (r"\n\n### 🚀", r"\n\n### ✨")])
def test_a_first_line_rule_reading_the_blank_line_above_keeps_the_position(pair: tuple[str, str]) -> None:
    """A rule on the list's first line that needs the blank line above it keeps the list's position."""
    section = _compose(RELEASED, notes="Intro.\n", rules=_rules(pair))
    assert _lines(section)[3] == "### ✨ Features (v0.15.0)"
    assert (section.commit_list_offset, section.commit_list_lines) == (3, 5)


@pytest.mark.parametrize("pair", [(r"Intro\.\n\n###", "Intro. ###"), (r"\n\n### 🚀", r"\n- 🚀")])
def test_a_rule_erasing_the_start_of_a_released_list_fails_naming_it(pair: tuple[str, str]) -> None:
    """A rule that leaves the list's start inside a line, or rewrites both sides of it, fails with status 2."""
    with pytest.raises(ChangelogError) as caught:
        _compose(RELEASED, notes="Intro.\n", rules=_rules(pair))
    assert caught.value.exit_code == INVALID
    assert str(caught.value).startswith(f"rule 1 of {RULES_FILE} rewrites the text across the start of the commit list "
                                        f"in the released section {RELEASED!r}")
    assert _compose(notes="Intro.\n", rules=_rules(pair)).commit_list_offset is None


def test_the_same_inputs_give_the_same_bytes() -> None:
    """Composing twice from the same inputs gives the same section."""
    rules = _rules(("stopwatch", "chronometer"))
    first = _compose(RELEASED, notes="### Key\nIntro.\n", rules=rules, ending=LineEnding.CRLF)
    assert _compose(RELEASED, notes="### Key\nIntro.\n", rules=rules, ending=LineEnding.CRLF) == first


# eof
