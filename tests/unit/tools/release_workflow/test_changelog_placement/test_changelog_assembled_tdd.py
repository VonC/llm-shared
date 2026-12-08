"""The assembled set: every section once, identical, in its destination, in order, under the right preambles.

Step 7 of v0.14.0 changelog-management (design "Completeness and order
checks on the assembled set"). `assemble` writes each placed file and keeps
the file of an empty range as it is; `check_assembled` parses the result
again. Every released section of the sources appears exactly once after the
run, identical unless revised, in its destination; a section that is new is
one the run creates. Released sections run newest first in every file, the
unreleased target first in the root. The target's unreleased section is
the only one kept: an older snapshot may go, and the current one stays as it
was unless the run rebuilds it. The target has one section, and one the run
creates has the form it writes: released at release or once a release names
it, unreleased otherwise. A section recorded in the root and moved byte
for byte to the end of an archive keeps its baseline's digest. The root's
preamble is the header and
the links of the archives that hold sections, each written archive has its
own, and the history check of "Releases and sections must agree" runs on the
result. Any other difference fails with status 2; the created, revised and
moved sections come back apart.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.changelog_support import (
    HEADER,
    archive_range,
    archive_text,
    changelog_settings,
    encoded,
    release_history,
    released,
    released_sections,
    root_text,
    unreleased,
)
from tools.release_workflow.changelog.compose import ComposedSection
from tools.release_workflow.changelog.document import parse_generated_file
from tools.release_workflow.changelog.headings import SectionKind
from tools.release_workflow.changelog.placement import (
    ROOT,
    AssembledChanges,
    Assembly,
    NewSection,
    assemble,
    check_assembled,
    place,
)
from tools.release_workflow.changelog.provenance import baseline_of, normalized_sha256
from tools.release_workflow.changelog.text import ChangelogError, LineEnding
from tools.release_workflow.sources.model import VersionToken

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence
    from pathlib import Path

    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow.changelog.document import Section

_USAGE = 2
_HEADER = HEADER.encode()
_OLDEST = ("0.1.0", "0.2.0", "0.3.0", "0.4.0", "0.5.0", "0.6.0", "0.7.0", "0.8.0", "0.9.0")
_NEWER = ("0.10.0", "0.12.0", "0.13.0")
_ALL = _OLDEST + _NEWER
_OLD = archive_range("0.1.0", "0.13.9")
_SPLIT = changelog_settings(("0.1.0", "0.9.9"), ("0.10.0", "0.13.9"), recent_from="0.14.0")
_LOW, _HIGH = _SPLIT.archives
_SPLIT_BEFORE = {ROOT: root_text([unreleased("0.14.0")], [_OLD]), _OLD.file: archive_text(_OLD, released_sections(_ALL))}
_SPLIT_AFTER = {ROOT: root_text([unreleased("0.14.0")], [_HIGH, _LOW]), _LOW.file: archive_text(_LOW, released_sections(_OLDEST)),
                _HIGH.file: archive_text(_HIGH, released_sections(_NEWER))}


def _encoded(texts: Mapping[str, str], ending: LineEnding = LineEnding.LF) -> dict[str, bytes]:
    """Encode every file's text with the line ending."""
    return {path: encoded(text, ending) for path, text in texts.items()}


def _sources(files: Mapping[str, bytes]) -> list[Section]:
    """Parse every source file and return its sections in file order."""
    return [section for path, content in files.items() for section in parse_generated_file(path, content).sections]


def _context(sandbox: GitSandbox, cwd: Path, versions: Sequence[str] = _ALL, *, at_release: bool = False) -> Assembly:
    """Check against the split settings, the header, the tags of the versions and the target `0.14.0`."""
    return Assembly(_SPLIT, _HEADER, release_history(sandbox, cwd, versions), VersionToken.parse("0.14.0"),
                    at_release=at_release)


def _key(version: str) -> tuple[int, int, int]:
    """Return the version key of `X.Y.Z`."""
    return VersionToken.parse(version).key


@pytest.mark.parametrize("ending", list(LineEnding))
def test_the_split_keeps_every_section_once_identical_in_its_destination(git_sandbox: GitSandbox, tmp_path: Path,
                                                                        ending: LineEnding) -> None:
    """The split writes the expected files and preambles; every section moves once, byte for byte."""
    before = _encoded(_SPLIT_BEFORE, ending)
    placement = place(_sources(before), _SPLIT, tuple(before))
    after = assemble(placement, before, header=_HEADER, ending=ending)
    assert after == _encoded(_SPLIT_AFTER, ending)
    changes = check_assembled(before, after, created=(), revised=(), context=_context(git_sandbox, tmp_path))
    assert (changes.created, changes.revised) == ((), ())
    assert [str(move.version) for move in changes.moved] == [*reversed(_NEWER), *reversed(_OLDEST)]
    assert {move.source for move in changes.moved} == {_OLD.file}


def test_created_and_revised_sections_are_listed_apart(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """At release the target is created in the root and a revised section changes in place: neither is a move."""
    before = _encoded(_SPLIT_AFTER)
    target = NewSection(_key("0.14.0"), released("0.14.0").encode())
    revision = NewSection(_key("0.12.0"), released("0.12.0", "Revised").encode(), origin=_HIGH.file)
    kept = [section for section in _sources(before) if section.key not in {_key("0.14.0"), _key("0.12.0")}]
    after = assemble(place([target, revision, *kept], _SPLIT, tuple(before)), before, header=_HEADER, ending=LineEnding.LF)
    context = _context(git_sandbox, tmp_path, (*_ALL, "0.14.0"), at_release=True)
    changes = check_assembled(before, after, created={_key("0.14.0")}, revised={_key("0.12.0")}, context=context)
    assert changes == AssembledChanges((VersionToken.parse("0.14.0"),), (VersionToken.parse("0.12.0"),), ())


def _edited(**texts: str) -> dict[str, str]:
    """Return the split's expected files with some replaced, keyed `root`, `low`, `high` or `old`."""
    names = {"root": ROOT, "low": _LOW.file, "high": _HIGH.file, "old": _OLD.file}
    return {**_SPLIT_AFTER, **{names[name]: text for name, text in texts.items()}}


@pytest.mark.parametrize(("after", "detail"), [
    (_edited(high=archive_text(_HIGH, released_sections(("0.13.0", "0.10.0")))),
     f"{_OLD.file}:13: v0.12.0 is missing after the run"),
    (_edited(high=archive_text(_HIGH, [released("0.13.0"), released("0.12.0", "Edited"), released("0.10.0")])),
     f"{_HIGH.file}:13: v0.12.0 differs from {_OLD.file}:13"),
    (_edited(low=archive_text(_LOW, released_sections(("0.12.0", *_OLDEST)))),
     f"v0.12.0 appears 2 times: {_LOW.file}:5, {_HIGH.file}:13"),
    (_edited(root=root_text([unreleased("0.14.0"), released("0.10.0")], [_HIGH, _LOW]),
             high=archive_text(_HIGH, released_sections(("0.13.0", "0.12.0")))),
     f"{ROOT}:20: v0.10.0 belongs in {_HIGH.file}"),
    (_edited(high=archive_text(_HIGH, released_sections(("0.11.0", *_NEWER)))),
     f"{_HIGH.file}:21: v0.11.0 is neither in the sources nor created by the run"),
    (_edited(low=archive_text(_LOW, [released(version) for version in _OLDEST])),
     f"{_LOW.file}:13: v0.2.0 comes after v0.1.0, but released sections run newest first"),
    (_edited(root=root_text([], [_HIGH, _LOW]), high=archive_text(_HIGH, [unreleased("0.14.0"), *released_sections(_NEWER)])),
     f"{_HIGH.file}:5: an unreleased section belongs first in CHANGELOG.md"),
    (_edited(root=root_text([], [_HIGH, _LOW])), f"{ROOT}:11: the unreleased section of v0.14.0 is missing or changed"),
    (_edited(old=_SPLIT_BEFORE[_OLD.file]), f"{_OLD.file}: neither CHANGELOG.md nor a declared archive"),
    (_edited(root=root_text([unreleased("0.14.0")], [_LOW])),
     f"{ROOT}:1: the lines before the first section differ from changelog-header.md followed by the links of the 2 "
     "archives that hold sections"),
    (_edited(high=archive_text(_HIGH, released_sections(_NEWER)).replace("# Changelog v0.10.0 to v0.13.9", "# Changelog")),
     "the engine cannot prove this file is its archive of v0.10.0 to v0.13.9"),
])
def test_any_other_difference_fails_with_status_2(git_sandbox: GitSandbox, tmp_path: Path, after: dict[str, str],
                                                  detail: str) -> None:
    """A lost, changed, repeated, misplaced, extra or misordered section, or a wrong preamble, stops the run."""
    with pytest.raises(ChangelogError) as caught:
        check_assembled(_encoded(_SPLIT_BEFORE), _encoded(after), created=(), revised=(),
                        context=_context(git_sandbox, tmp_path))
    assert caught.value.exit_code == _USAGE
    assert detail in str(caught.value)


_SNAPSHOT = unreleased("0.13.9-SNAPSHOT", "Older Steps", commit="ab" * 20)
_TARGET = unreleased("0.14.0").removesuffix("\n")


def _with_root(sections: Sequence[str]) -> dict[str, bytes]:
    """Encode the split's expected files with these root sections."""
    return _encoded({**_SPLIT_AFTER, ROOT: root_text(list(sections), [_HIGH, _LOW])})


@pytest.mark.parametrize(("before", "after", "created"), [
    ((_SNAPSHOT,), (_TARGET,), {_key("0.14.0")}),
    ((unreleased("0.14.0", "Old Title", commit="cd" * 20),), (_TARGET,), {_key("0.14.0")}),
    ((_SNAPSHOT,), (), ()),
    ((unreleased("0.14.0"),), (unreleased("0.14.0"),), ()),
])
def test_the_target_replaces_an_older_snapshot(git_sandbox: GitSandbox, tmp_path: Path, before: Sequence[str],
                                               after: Sequence[str], created: set[tuple[int, int, int]]) -> None:
    """An older snapshot gives way to the rebuilt target, first in the root; a target the run keeps stays as it was."""
    sources = _with_root(before)
    rebuilt = [NewSection(_key("0.14.0"), text.encode(), SectionKind.UNRELEASED) for text in after if created]
    kept = [section for section in _sources(sources) if section.kind is SectionKind.RELEASED or (not created and after)]
    result = assemble(place([*rebuilt, *kept], _SPLIT, tuple(sources)), sources, header=_HEADER, ending=LineEnding.LF)
    assert result == _with_root(after)
    changes = check_assembled(sources, result, created=created, revised=(), context=_context(git_sandbox, tmp_path))
    assert changes == AssembledChanges((), (), ())


@pytest.mark.parametrize(("roots", "created", "detail"), [
    (((_SNAPSHOT,), (_SNAPSHOT,)), (),
     f"{ROOT}:12: the unreleased section of v0.13.9 is not the target's, yet the run would keep it"),
    (((_SNAPSHOT,), (unreleased("0.14.0"),)), (),
     f"{ROOT}:12: the unreleased section of v0.14.0 is neither in the sources nor created by the run"),
    (((unreleased("0.14.0"),), ()), {_key("0.14.0")}, "the section of v0.14.0 the run creates is missing after it"),
    (((unreleased("0.14.0"),), (unreleased("0.14.0", "Edited"),)), (),
     f"{ROOT}:12: the unreleased section of v0.14.0 is missing or changed after the run"),
    (((unreleased("0.14.0"),), (released("0.14.0"),)), {_key("0.14.0")},
     f"{ROOT}:12: the section of v0.14.0 the run creates is released, but this run writes it unreleased"),
])
def test_a_wrong_target_transition_fails_with_status_2(git_sandbox: GitSandbox, tmp_path: Path,
                                                       roots: tuple[Sequence[str], Sequence[str]],
                                                       created: set[tuple[int, int, int]], detail: str) -> None:
    """Another version's snapshot kept, a target neither kept nor created, or a created one lost stops the run."""
    before, after = roots
    with pytest.raises(ChangelogError) as caught:
        check_assembled(_with_root(before), _with_root(after), created=created, revised=(),
                        context=_context(git_sandbox, tmp_path))
    assert caught.value.exit_code == _USAGE
    assert detail in str(caught.value)


def test_without_a_target_no_unreleased_section_is_kept(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """With no version being prepared, a snapshot left in the root is refused."""
    context = Assembly(_SPLIT, _HEADER, release_history(git_sandbox, tmp_path, _ALL))
    with pytest.raises(ChangelogError, match=r"the unreleased section of v0\.13\.9 is not the target's"):
        check_assembled(_with_root((_SNAPSHOT,)), _with_root((_SNAPSHOT,)), created=(), revised=(), context=context)
    assert check_assembled(_with_root((_SNAPSHOT,)), _with_root(()), created=(), revised=(), context=context) == (
        AssembledChanges((), (), ()))


@pytest.mark.parametrize(("roots", "detail"), [
    (((unreleased("0.14.0"),), (unreleased("0.14.0"), released("0.14.0"))),
     f"v0.14.0 appears 2 times: {ROOT}:12, {ROOT}:20; the target keeps one section"),
    (((unreleased("0.14.0"),), (_TARGET,)),
     f"{ROOT}:12: the section of v0.14.0 the run creates is unreleased, but this run writes it released"),
])
def test_a_release_writes_its_target_released_once(git_sandbox: GitSandbox, tmp_path: Path,
                                                   roots: tuple[Sequence[str], Sequence[str]], detail: str) -> None:
    """At release the target has one released section: its snapshot kept beside it, or left unreleased, stops the run."""
    before, after = roots
    context = _context(git_sandbox, tmp_path, (*_ALL, "0.14.0"), at_release=True)
    with pytest.raises(ChangelogError) as caught:
        check_assembled(_with_root(before), _with_root(after), created={_key("0.14.0")}, revised=(), context=context)
    assert caught.value.exit_code == _USAGE
    assert detail in str(caught.value)


def test_a_tagged_target_is_first_rendered_released(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """Once a release names the target, a first render writes it released outside a release run."""
    context = _context(git_sandbox, tmp_path, (*_ALL, "0.14.0"))
    changes = check_assembled(_with_root(()), _with_root((released("0.14.0"),)), created={_key("0.14.0")}, revised=(),
                              context=context)
    assert changes == AssembledChanges((VersionToken.parse("0.14.0"),), (), ())


def test_a_byte_preserving_move_keeps_the_section_digest() -> None:
    """Recorded in the root, separator included, then moved to the end of an archive: same span, same digest."""
    key = _key("0.9.0")
    section = ComposedSection("## [v0.9.0] - 2026-11-12 - Groundhog Shares the Stopwatch",
                              released("0.9.0").removesuffix("\n").encode(), 4, 3)
    before = {ROOT: encoded(root_text([released("0.8.0")]))}
    written = assemble(place([NewSection(key, section.content), *_sources(before)], changelog_settings(), (ROOT,)), before,
                       header=_HEADER, ending=LineEnding.LF)
    span = next(found.span for found in _sources(written) if found.key == key)
    assert span == released("0.9.0").encode()
    baseline = baseline_of(VersionToken.parse("0.9.0"), section, span)
    split = changelog_settings(("0.1.0", "0.8.9"), ("0.9.0", "0.9.9"), recent_from="0.10.0")
    moved = assemble(place(_sources(written), split, (ROOT,)), written, header=_HEADER, ending=LineEnding.LF)
    (kept,) = parse_generated_file(split.archives[1].file, moved[split.archives[1].file]).sections
    assert kept.span == span
    assert normalized_sha256(kept.span) == baseline.section_sha256


def test_a_file_at_an_empty_range_is_kept_and_its_sections_checked(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """Kept as it is when it holds no section; holding an untagged one, it fails the history check."""
    texts = {ROOT: root_text([unreleased("0.14.0")], [_LOW]), _LOW.file: archive_text(_LOW, released_sections(_OLDEST)),
             _HIGH.file: archive_text(_HIGH, [])}
    before = _encoded(texts)
    after = assemble(place(_sources(before), _SPLIT, tuple(before)), before, header=_HEADER, ending=LineEnding.LF)
    assert after == before
    context = _context(git_sandbox, tmp_path, _OLDEST)
    assert check_assembled(before, after, created=(), revised=(), context=context) == AssembledChanges((), (), ())
    before[_HIGH.file] = encoded(archive_text(_HIGH, [released("0.11.0")]))
    after = assemble(place(_sources(before), _SPLIT, tuple(before)), before, header=_HEADER, ending=LineEnding.LF)
    with pytest.raises(ChangelogError) as caught:
        check_assembled(before, after, created=(), revised=(), context=context)
    assert f"{_HIGH.file}:5: section 0.11.0: no eligible release HEAD reaches names this version" in str(caught.value)


# eof
