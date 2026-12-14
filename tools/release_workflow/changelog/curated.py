"""Curated changelog validation, its archive links and the read-only lookup.

Step 9 of v0.14.0 changelog-management (design "Curated validation", "Curated
checks and their order", "Curated archive links" and "Read-only lookup in a
curated changelog"; requirement Q08, Q09, Q22 and Q23). Curated mode reads
`version.txt`, the root and each existing declared archive, and nothing else:
no git-cliff, no `changelog-header.md`, no rules file. It never writes, so it
never prepares the artifact home, takes the lock or provisions.

- `read_inputs` reads those files through one `FileView`, with the release
  history and the reservation of the version.txt version; `read_files` reads
  the changelog files alone, all a lookup needs.
- `validate` runs the six checks in the design's order, one status 2 block
  per failed check in one `ChangelogError`: headings and fenced blocks, then
  versions named twice with their expected file; the history check, the
  forthcoming target's section accepted without a tag; placement, a gap named
  with the sections around it; newest-first order; links; the classification
  of the version.txt version. A heading outside the four forms is named and
  read as a boundary naming no version. A missing root, or a fenced block
  left open, which hides the rest of its file, is named first; the other
  checks then run on the lines read: no release is said to lack a section,
  each section shown is still checked against the releases, and no link is
  checked from a file cut short. At release, the release version's section
  is required in place of the sixth check, even from a snapshot. Success
  gives the number of version sections checked and the notices.
- Each file is read once (`document.read_curated_file`): its headings and,
  through the same `curated_blocks` reading, its links. The root needs a
  working link (`curated_links`) to each declared archive that exists or
  whose range holds a release or a version section, and each existing
  archive one back, written from its folder.
- `lookup` returns a version's section from the root, then its archive, CRLF
  as LF, every other byte kept, and runs no other check.
- Since code review round 1 of Step 13, `lookup_section` is the command's
  lookup: it reads the root, then the destination archive only when the root
  lacks the section, and opens no other declared archive, so an unreadable
  unrelated archive cannot fail a lookup.
- Since code review round 2 of Step 13, both lookups refuse a found section
  holding bytes that are not UTF-8 with status 2, naming file, line and byte
  as the grammar checks do (`text.line_text`), so the command never prints
  a replacement character for them; bytes elsewhere in the file are not
  checked. A missing section is reported from the files `lookup_section`
  already parsed, each parsed once.

Each file is read and parsed once: validation is linear in the bytes read,
plus O(S x A) destinations for S sections and A archives.
"""

from __future__ import annotations

import posixpath
from dataclasses import dataclass
from itertools import pairwise
from typing import TYPE_CHECKING

from tools.release_workflow import tags
from tools.release_workflow.changelog.classification import (
    Case,
    check_agreement,
    check_released_sections,
    classify,
    notice,
    refusal,
)
from tools.release_workflow.changelog.curated_links import block_links, resolve
from tools.release_workflow.changelog.document import read_curated_file
from tools.release_workflow.changelog.headings import SectionKind
from tools.release_workflow.changelog.placement import ROOT, destination
from tools.release_workflow.changelog.settings import Mode
from tools.release_workflow.changelog.text import (
    ChangelogError,
    line_text,
    located,
    split_lines,
)
from tools.release_workflow.sources.anchor import read_document
from tools.release_workflow.sources.model import FileView, VersionToken

if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping, Sequence
    from pathlib import Path

    from tools.release_workflow.changelog.classification import Classification
    from tools.release_workflow.changelog.curated_blocks import Blocks
    from tools.release_workflow.changelog.document import ParsedFile, Section
    from tools.release_workflow.changelog.headings import VersionKey
    from tools.release_workflow.changelog.settings import ChangelogSettings
    from tools.release_workflow.git import GitExecutionContext
    from tools.release_workflow.tags import ReleaseHistoryResult, Reservation

type _Versioned = list[tuple[Section, VersionKey]]

_UNREADABLE = ("the curated changelog cannot be read whole, so no release is said to lack a section and the other "
               "checks cover only the lines read")
_MISSING_ROOT = (f"{ROOT} does not exist: curated mode checks the changelog written by hand; create it with one section "
                 "per release, such as '## 0.0.25'")
_HEADINGS = "headings outside the curated forms name no version, so no release check counts them"
_DUPLICATES = ("several sections name one version, and the engine never chooses between them; keep one section per "
               "version, in the file .release.ini gives it")
_MISPLACED = "sections sit outside the file .release.ini gives their version; move each one there by hand"
_ORDER = "version sections run newest first in each file; reorder these by hand"
_LINKS = "the root and its archives need a working relative Markdown link to each other, outside code"


@dataclass(frozen=True)
class CuratedFiles:
    """The settings, and the bytes of the root and of each declared archive that exists, root first, by path."""

    settings: ChangelogSettings
    contents: Mapping[str, bytes]


@dataclass(frozen=True)
class CuratedInputs:
    """What curated validation checks: the files, the version.txt token, the release history and its reservation."""

    files: CuratedFiles
    token: VersionToken
    history: ReleaseHistoryResult
    reservations: tuple[Reservation, ...]


@dataclass(frozen=True)
class CuratedReport:
    """A passed validation: the number of version sections checked and the notices to show."""

    checked: int
    notices: tuple[str, ...]


@dataclass(frozen=True)
class _Read:
    """The files as validation read them: parsed, the headings refused, what stops reading, each whole file's blocks."""

    parsed: list[ParsedFile]
    refused: list[str]
    stopping: list[str]
    whole: dict[str, Blocks]


def _listed(lead: str, problems: Sequence[str]) -> list[str]:
    """Return one block, the lead then one line per problem, or nothing without a problem."""
    return ["\n".join([f"{lead}:", *(f"- {problem}" for problem in problems)])] if problems else []


def _read(files: CuratedFiles) -> _Read:
    """Parse every file read, up to a fence left open: a missing root and each such fence stop a full reading."""
    read = _Read([], [], [] if ROOT in files.contents else [_MISSING_ROOT], {})
    for path, content in files.contents.items():
        found = read_curated_file(path, content)
        read.parsed.append(found.parsed)
        read.refused.extend(found.refused)
        if found.unclosed is None:
            read.whole[path] = found.blocks
        else:
            read.stopping.append(found.unclosed)
    return read


def _home(key: VersionKey, settings: ChangelogSettings) -> str | None:
    """Return the file a version belongs in, or `None` when it lies in a gap."""
    try:
        return destination(key, settings)
    except ChangelogError:
        return None


def _duplicates(versioned: _Versioned, settings: ChangelogSettings) -> list[str]:
    """Name each version with several sections: every place, then the file it belongs in."""
    places: dict[VersionKey, list[Section]] = {}
    for section, key in versioned:
        places.setdefault(key, []).append(section)
    problems: list[str] = []
    for key, group in places.items():
        if len(group) > 1:
            home = _home(key, settings)
            where = "it lies in a gap of .release.ini" if home is None else f"it belongs in {home}"
            problems.append(f"{VersionToken(*key)}: {', '.join(f'{section.path}:{section.line}' for section in group)}; {where}")
    return problems


def _history(sections: Sequence[Section], history: ReleaseHistoryResult, target: VersionToken | None, *,
             at_release: bool, complete: bool) -> list[str]:
    """Return the history check's failure as one block, or nothing; with sections unread, no absence is claimed."""
    try:
        if complete:
            check_agreement(sections, history, target=target, mode=Mode.CURATED, at_release=at_release)
        else:
            check_released_sections(sections, history, target=target, mode=Mode.CURATED)
    except ChangelogError as error:
        return [str(error)]
    return []


def _misplaced(versioned: _Versioned, settings: ChangelogSettings) -> list[str]:
    """Name each section outside the file its version belongs in, or in a gap with the sections around it."""
    problems: list[str] = []
    for section, key in versioned:
        try:
            wanted = destination(key, settings)
        except ChangelogError as error:
            problems.append(located(section.path, section.line, str(error)))
            continue
        if section.path != wanted:
            problems.append(located(section.path, section.line, f"section {VersionToken(*key)} belongs in {wanted}"))
    return problems


def _unordered(parsed: Sequence[ParsedFile]) -> list[str]:
    """Name each version section that comes after an older one in its file."""
    problems: list[str] = []
    for item in parsed:
        keyed = [(section, section.key) for section in item.sections if section.kind is SectionKind.CURATED and section.key]
        problems.extend(located(later.path, later.line, f"{VersionToken(*newer)} comes after {VersionToken(*older)}")
                        for (_earlier, older), (later, newer) in pairwise(keyed) if newer > older)
    return problems


def _reached(whole: Mapping[str, Blocks], path: str) -> set[str] | None:
    """Return every file the working links of a file read whole reach, or `None` for a file missing or cut short."""
    blocks = whole.get(path)
    if blocks is None:
        return None
    return {target for link in block_links(blocks) if (target := resolve(path, link.destination)) is not None}


def _missing_links(files: CuratedFiles, held: set[VersionKey], whole: Mapping[str, Blocks]) -> list[str]:
    """Name each missing link: root to each archive that exists or holds a release, and each existing one back.

    A direction starting from a file missing or cut short by a fence left open is not checked.
    """
    holding = {_home(key, files.settings) for key in held}
    required = [archive for archive in files.settings.archives if archive.file in files.contents or archive.file in holding]
    reached = _reached(whole, ROOT)
    problems: list[str] = []
    for archive in required:
        if reached is not None and archive.file not in reached:
            problems.append(f"{ROOT} has no working link to {archive.file}; add one, such as: "
                            f"[v{archive.first} to v{archive.last}]({archive.file})")
        back = _reached(whole, archive.file)
        if back is not None and ROOT not in back:
            back = posixpath.relpath(ROOT, posixpath.join(".", posixpath.dirname(archive.file)))
            problems.append(f"{archive.file} has no working link back to {ROOT}; add one, such as: [{ROOT}]({back})")
    return problems


def _classified(inputs: CuratedInputs, release_version: VersionToken | None) -> tuple[Classification | None, list[str]]:
    """Classify the version.txt version outside a release; return it with its failure as one block: reserved, ambiguous."""
    if release_version is not None:
        return None, []
    try:
        found = classify(inputs.token, inputs.reservations, inputs.history)
    except ChangelogError as error:
        return None, [str(error)]
    refused = refusal(found, Mode.CURATED)
    return found, [] if refused is None else [str(refused)]


def _target(classification: Classification | None, release_version: VersionToken | None) -> VersionToken | None:
    """Return the version exempt from the missing-tag direction: the release's, or the forthcoming target's."""
    if classification is not None and classification.case is Case.TARGET:
        return classification.version
    return release_version


def _checks(inputs: CuratedInputs, read: _Read, versioned: _Versioned, target: VersionToken | None, *,
            at_release: bool) -> list[str]:
    """Run the duplicate, history, placement, order and link checks in the design's order, one block per failed one.

    Without every file read whole, the history check names only the sections shown that no release names.
    """
    settings = inputs.files.settings
    held = {entry.boundary.version.key for entry in inputs.history.entries} | {key for _section, key in versioned}
    sections = [section for item in read.parsed for section in item.sections]
    history = _history(sections, inputs.history, target, at_release=at_release, complete=not read.stopping)
    return [*_listed(_DUPLICATES, _duplicates(versioned, settings)), *history,
            *_listed(_MISPLACED, _misplaced(versioned, settings)), *_listed(_ORDER, _unordered(read.parsed)),
            *_listed(_LINKS, _missing_links(inputs.files, held, read.whole))]


def validate(inputs: CuratedInputs, *, release_version: VersionToken | None = None) -> CuratedReport:
    """Run the six curated checks in the design's order, collecting every failure, and write nothing.

    Args:
        inputs: The files, the version.txt token, the release history and the reservation of its version.
        release_version: At release, the version being released, whose section is then required in place of the
            classification of the version.txt version.

    Returns:
        The number of version sections checked and the notices.

    Raises:
        ChangelogError: Status 2, one block per failed check, in the design's order; a missing root or a fenced block
            left open first, then every check that does not need the lines it hides.
    """
    read = _read(inputs.files)
    sections = [section for item in read.parsed for section in item.sections]
    versioned = [(section, section.key) for section in sections if section.kind is SectionKind.CURATED and section.key]
    classification, classified = _classified(inputs, release_version)
    target = _target(classification, release_version)
    blocks = [*_listed(_UNREADABLE, read.stopping), *_listed(_HEADINGS, read.refused),
              *_checks(inputs, read, versioned, target, at_release=release_version is not None), *classified]
    if blocks:
        raise ChangelogError("\n".join(blocks))
    found = None if classification is None else notice(classification, Mode.CURATED, sections)
    return CuratedReport(len(versioned), () if found is None else (found,))


def _sections(path: str, content: bytes, key: VersionKey) -> Iterator[Section]:
    """Yield each section of one file naming the version, a heading outside the forms read as a boundary.

    Raises:
        ChangelogError: A fenced block left open in the file.
    """
    read = read_curated_file(path, content)
    if read.unclosed is not None:
        raise ChangelogError(read.unclosed)
    return (section for section in read.parsed.sections if section.kind is SectionKind.CURATED and section.key == key)


def _printed(section: Section) -> bytes:
    """Return the section's bytes with LF line endings, every other byte kept, once they are known to be UTF-8.

    Raises:
        ChangelogError: Status 2, bytes that are not UTF-8, named by `line_text` at the first line holding them.
    """
    for number, line in enumerate(split_lines(section.span), section.line):
        line_text(section.path, number, line)
    return section.span.replace(b"\r\n", b"\n")


def _not_found(version: VersionToken, present: Sequence[str], absent: Sequence[str]) -> ChangelogError:
    """Name the files searched for a missing section, an absent one as such."""
    missing = "".join(f"; {path} does not exist" for path in absent)
    return ChangelogError(f"no section for {version.core} in the files searched: {', '.join(present) or 'none'}{missing}; "
                          f"a section starts with a heading such as '## {version.core}'")


def _candidates(key: VersionKey, settings: ChangelogSettings) -> list[str]:
    """Return the files a lookup searches, in order: the root, then the version's destination archive."""
    home = _home(key, settings)
    return [ROOT] if home is None or home == ROOT else [ROOT, home]


def _searched(files: CuratedFiles, key: VersionKey) -> tuple[list[str], list[str]]:
    """Return the files a lookup searches, the root then the version's archive: those read, then those absent."""
    candidates = _candidates(key, files.settings)
    return [path for path in candidates if path in files.contents], [path for path in candidates if path not in files.contents]


def lookup(files: CuratedFiles, version: VersionToken) -> bytes:
    """Return a version's section from the root, then its destination archive, with LF line endings.

    Every other byte is kept, a lone carriage return included. No other check runs: a heading outside the forms is
    a plain boundary here.

    Raises:
        ChangelogError: Status 2, no section of the version in the files searched, each named, an absent one as such;
            a fenced block left open in a file searched; or a found section holding bytes that are not UTF-8.
    """
    present, absent = _searched(files, version.key)
    found = next((section for path in present for section in _sections(path, files.contents[path], version.key)), None)
    if found is not None:
        return _printed(found)
    raise _not_found(version, present, absent)


def lookup_section(root: Path, settings: ChangelogSettings, view: FileView, version: VersionToken) -> bytes:
    """Look a version's section up as `lookup` does, reading only what the search needs.

    The root is read first; the version's destination archive only when the root holds no section of it. No other
    declared archive is opened, so an unreadable unrelated archive cannot fail the lookup. Each file read is parsed
    once, a missing section reported from that pass.

    Raises:
        ChangelogError: As `lookup` raises.
    """
    present: list[str] = []
    absent: list[str] = []
    for path in _candidates(version.key, settings):
        content = view.read(root / path)
        if content is None:
            absent.append(path)
            continue
        present.append(path)
        found = next(_sections(path, content, version.key), None)
        if found is not None:
            return _printed(found)
    raise _not_found(version, present, absent)


def read_files(root: Path, settings: ChangelogSettings, view: FileView) -> CuratedFiles:
    """Read the root and each declared archive that exists, through the view, and nothing else."""
    contents: dict[str, bytes] = {}
    for path in (ROOT, *(archive.file for archive in settings.archives)):
        content = view.read(root / path)
        if content is not None:
            contents[path] = content
    return CuratedFiles(settings, contents)


def read_inputs(root: Path, settings: ChangelogSettings, git: GitExecutionContext) -> CuratedInputs:
    """Read what curated validation checks: version.txt, the changelog files, the release history and the reservation.

    Raises:
        SourceError: version.txt is missing or malformed, status 2.
        RangeError: The selector refuses the history, status 2.
    """
    view = FileView()
    token = read_document(root, view).token
    history = tags.release_history(git, cwd=root)
    return CuratedInputs(read_files(root, settings, view), token, history,
                         tags.version_reservation(git, cwd=root, version=token.core))


# eof
