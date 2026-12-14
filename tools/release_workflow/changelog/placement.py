"""Where each section goes across the root and its archives, repartition, its preview and the assembled-set checks.

Step 7 of v0.14.0 changelog-management (design "Placement across the root
and archives", "Pending repartition, preview and acceptance" and
"Completeness and order checks on the assembled set"; requirement Q11 to
Q13, Q22):

- `destination` gives a released version's file: the declared archive whose
  inclusive range holds it, else the root when the version is at least
  `[changelog] recent-from` or no archive is declared. A version in no range
  and below `recent-from` lies in a gap: `destination` refuses it, and
  `check_gaps` stops on the oldest eligible release in a gap, naming the
  configuration sections around it and the remedy. A gap holding no release
  is accepted.
- `place` lays out the sections read from the source files (`Section`) and
  the ones the run writes (`NewSection`): the unreleased target first in the
  root, then the released sections newest first in their destinations. An
  unreleased section read from an archive is refused; a curated section
  naming no version takes no part. A declared range holding no section gets
  no file and no link, with a notice; a file already at its path is kept
  unchanged and unlinked, never deleted. A source that is neither the root
  nor declared, an obsolete archive the engine owns, is deleted.
- `is_repartition` tells a pending repartition: a section changes file, a
  file is deleted, or a link to a file the run does not create appears or
  goes. The target's rebuild and a creation-only first render are none.
  `preview_lines` writes the preview the design shows; its root row reports
  every change of the link block, links to created archives included. Its
  rows (`preview_rows`) and layout (`row_lines`) serve Step 10's plan too.
- `assemble` gives the bytes of every file the run leaves among the sources;
  `check_assembled` parses them again: completeness and order, the target
  transition (the target's unreleased section is the only one kept, an
  older snapshot may go, the current one stays as it was unless the run
  rebuilds it, the target has one section, and one the run creates has the
  form it writes: released at release or once a release names it,
  unreleased otherwise), then the history check of "Releases and sections
  must agree", then the preambles.
  Any other difference fails with status 2 before any write; the created,
  revised and moved sections come back apart.

Placing S sections over A archives costs O(S x A) for destinations and
O(S log S) to sort them; the checks parse each file once.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import pairwise
from typing import TYPE_CHECKING, cast

from tools.release_workflow.changelog.classification import check_agreement
from tools.release_workflow.changelog.document import (
    Generated,
    ParsedFile,
    Section,
    archive_preamble,
    arrange,
    check_archive_preamble,
    parse_generated_file,
    root_preamble,
)
from tools.release_workflow.changelog.headings import SectionKind
from tools.release_workflow.changelog.text import ChangelogError, located
from tools.release_workflow.sources.model import VersionToken

if TYPE_CHECKING:
    from collections.abc import Collection, Iterable, Mapping, Sequence

    from tools.release_workflow.changelog.headings import VersionKey
    from tools.release_workflow.changelog.settings import (
        ArchiveRange,
        ChangelogSettings,
    )
    from tools.release_workflow.changelog.text import LineEnding
    from tools.release_workflow.tags import ReleaseHistoryResult

ROOT = "CHANGELOG.md"
PREVIEW_FIRST, PREVIEW_LAST = "preview: confirmation needed", "end of preview"
_GAP = "lies in a gap of .release.ini: "
_REMEDY = "widen one of them to hold it or declare an archive range for it, then rerun"
_REFUSED = ("the assembled changelog set differs from its sources by more than the run's own changes, so nothing is "
            "written")


@dataclass(frozen=True)
class NewSection:
    """A section the run writes: its version key, bytes and kind, and for a revision the file it was read from."""

    key: VersionKey
    content: bytes
    kind: SectionKind = SectionKind.RELEASED
    origin: str | None = None


type Placed = Section | NewSection


@dataclass(frozen=True)
class Move:
    """A released section that changes file: its version, the file it was read from and its destination."""

    version: VersionToken
    source: str
    target: str


def _key(piece: Placed) -> VersionKey:
    """Return the version key of a placed section, which always has one."""
    return cast("VersionKey", piece.key)


def _origin(piece: Placed) -> str | None:
    """Return the file a section was read from, `None` for one the run creates."""
    return piece.path if isinstance(piece, Section) else piece.origin


@dataclass(frozen=True)
class Placement:
    """The planned files with their sections in order, the root's links newest first, and what else happens."""

    files: Mapping[str, tuple[Placed, ...]]
    links: tuple[ArchiveRange, ...]
    created: tuple[str, ...] = ()
    deleted: tuple[str, ...] = ()
    kept: tuple[str, ...] = ()
    notices: tuple[str, ...] = ()

    @property
    def moves(self) -> tuple[Move, ...]:
        """Return each section placed in another file than the one it was read from, in file order."""
        return tuple(Move(VersionToken(*_key(piece)), origin, path) for path, pieces in self.files.items()
                     for piece in pieces if (origin := _origin(piece)) is not None and origin != path)


def _section_name(archive: ArchiveRange) -> str:
    """Name the `.release.ini` section of an archive."""
    return f"[changelog-archive:{archive.first}-{archive.last}]"


def _destination(key: VersionKey, settings: ChangelogSettings) -> str | None:
    """Return a released version's file, or `None` when it lies in a gap."""
    holder = next((archive for archive in settings.archives if archive.first.key <= key <= archive.last.key), None)
    if holder is not None:
        return holder.file
    if not settings.archives or settings.recent_from is None or key >= settings.recent_from.key:
        return ROOT
    return None


def _gap(version: VersionToken, settings: ChangelogSettings) -> str:
    """Name the sections around a version in a gap, and the remedy."""
    below = [archive for archive in settings.archives if archive.last.key < version.key]
    above = [archive for archive in settings.archives if archive.first.key > version.key]
    lower = f"after {_section_name(below[-1])} (to={below[-1].last}) and " if below else ""
    upper = f"{_section_name(above[0])} (from={above[0].first})" if above else f"[changelog] recent-from={settings.recent_from}"
    return f"no archive range holds {version}, which comes {lower}before {upper}; {_REMEDY}"


def destination(key: VersionKey, settings: ChangelogSettings) -> str:
    """Return the file a released version belongs in.

    Raises:
        ChangelogError: Status 2, the version lies in a gap, named with the sections around it.
    """
    found = _destination(key, settings)
    if found is None:
        version = VersionToken(*key)
        msg = f"version {version} {_GAP}{_gap(version, settings)}"
        raise ChangelogError(msg)
    return found


def check_gaps(history: ReleaseHistoryResult, settings: ChangelogSettings) -> None:
    """Stop on the oldest eligible release HEAD reaches that lies in a gap, before any write.

    Raises:
        ChangelogError: Status 2, naming the release, its tag, the sections around the gap and the remedy.
    """
    for entry in sorted(history.entries, key=lambda entry: entry.boundary.version.key):
        if _destination(entry.boundary.version.key, settings) is None:
            msg = f"release {entry.boundary.name} {_GAP}{_gap(entry.boundary.version.core, settings)}; nothing is written"
            raise ChangelogError(msg)


def _ordered(pieces: Iterable[Placed]) -> tuple[Placed, ...]:
    """Put the unreleased section first, then the released ones newest first."""
    return tuple(sorted(pieces, key=lambda piece: (piece.kind is not SectionKind.UNRELEASED, tuple(-part for part in _key(piece)))))


def _target(piece: Placed, settings: ChangelogSettings) -> str:
    """Return a section's file: the root for the unreleased one, refused when read from an archive."""
    if piece.kind is not SectionKind.UNRELEASED:
        return destination(_key(piece), settings)
    if isinstance(piece, Section) and piece.path != ROOT:
        detail = ("an unreleased section belongs first in CHANGELOG.md, never in an archive: move it to the root by hand, "
                  "then rerun")
        raise ChangelogError(located(piece.path, piece.line, detail))
    return ROOT


def _empty(archive: ArchiveRange, sources: Collection[str]) -> str:
    """Report a declared range holding no section, and its file when one exists."""
    if archive.file in sources:
        return f"{archive.file} is kept unchanged and unlinked: {_section_name(archive)} holds no release"
    return f"{_section_name(archive)} holds no release: no {archive.file} is written and the root does not link it"


def _grouped(sections: Sequence[Placed], settings: ChangelogSettings) -> dict[str, list[Placed]]:
    """Group the sections naming a version by file, the root always present."""
    groups: dict[str, list[Placed]] = {ROOT: []}
    for piece in sections:
        if piece.key is not None:
            groups.setdefault(_target(piece, settings), []).append(piece)
    return groups


def _empty_ranges(settings: ChangelogSettings, groups: Collection[str], sources: Collection[str]) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Return the existing files of the declared ranges holding no section, then a notice for each such range."""
    empty = [archive for archive in settings.archives if archive.file not in groups]
    return tuple(archive.file for archive in empty if archive.file in sources), tuple(_empty(archive, sources) for archive in empty)


def place(sections: Sequence[Placed], settings: ChangelogSettings, owned_sources: Collection[str]) -> Placement:
    """Place every section in its file and say which files are created, deleted or kept.

    Args:
        sections: The sections of the source files and the ones the run writes, the replaced ones left out.
        settings: The mode, `recent-from` and the declared archives.
        owned_sources: The files read as sources: the root, the declared archives that exist and the obsolete
            archives the engine owns.

    Raises:
        ChangelogError: Status 2, a released section in a gap or an unreleased section read from an archive.
    """
    groups = _grouped(sections, settings)
    order = [ROOT, *(archive.file for archive in settings.archives)]
    files = {path: _ordered(groups[path]) for path in order if path in groups}
    sources = set(owned_sources)
    kept, notices = _empty_ranges(settings, groups, sources)
    return Placement(files, tuple(archive for archive in reversed(settings.archives) if archive.file in groups),
                     created=tuple(path for path in files if path not in sources),
                     deleted=tuple(sorted(sources - set(order))), kept=kept, notices=notices)


def _link_files(current: Sequence[ArchiveRange], planned: Placement) -> tuple[set[str], set[str]]:
    """Return the files the root links now and the ones it links after the run."""
    return {link.file for link in current}, {link.file for link in planned.links}


def _link_change(current: Sequence[ArchiveRange], planned: Placement) -> tuple[int, int] | None:
    """Return the link counts before and after when the root's link block changes, a created archive's link included."""
    now, then = _link_files(current, planned)
    return (len(now), len(then)) if now != then else None


def is_repartition(current: Sequence[ArchiveRange], planned: Placement) -> bool:
    """Tell whether the plan differs from the current files by more than created sections and the rebuilt target.

    Args:
        current: The archives the root links now.
        planned: The placement of the run.
    """
    now, then = _link_files(current, planned)
    return bool(planned.moves or planned.deleted or now - then or then - now - set(planned.created))


def _plural(count: int, noun: str) -> str:
    """Count a noun, plural unless one."""
    return f"{count} {noun}" + ("" if count == 1 else "s")


def _span(versions: Iterable[VersionToken]) -> str:
    """Name the newest and oldest of versions and their count."""
    found = sorted(versions, key=lambda version: version.key, reverse=True)
    if not found:
        return "no released section"
    bounds = f"v{found[0]}" if len(found) == 1 else f"v{found[0]} to v{found[-1]}"
    return f"{bounds}, {_plural(len(found), 'section')}"


def _replaced(path: str, pieces: Sequence[Placed], lost: Sequence[VersionToken], links: tuple[int, int] | None) -> str:
    """Describe what changes in an existing file: its link block, the sections it gains and loses."""
    details = [f"link block: {_plural(links[0], 'link')}, now {links[1]}"] if path == ROOT and links else []
    gained = [VersionToken(*_key(piece)) for piece in pieces if _origin(piece) not in {None, path}]
    details.extend([f"gains {_span(gained)}"] if gained else [])
    details.extend([f"loses {_span(lost)}"] if lost else [])
    return "; ".join(details)


def _written_rows(planned: Placement, lost: Mapping[str, Sequence[VersionToken]],
                  links: tuple[int, int] | None) -> list[tuple[str, str, str]]:
    """Return a create row for each new file and a replace row for each existing file whose placement changes."""
    rows: list[tuple[str, str, str]] = []
    for path, pieces in planned.files.items():
        if path in planned.created:
            rows.append(("create", path, _span(VersionToken(*_key(piece)) for piece in pieces
                                               if piece.kind is not SectionKind.UNRELEASED)))
        elif detail := _replaced(path, pieces, lost.get(path, ()), links):
            rows.append(("replace", path, detail))
    return rows


def preview_rows(current: Sequence[ArchiveRange], planned: Placement) -> tuple[tuple[str, str, str], ...]:
    """Return a repartition's preview rows: each file created, replaced or deleted, with what moves, in placement order.

    Args:
        current: The archives the root links now.
        planned: The placement of the run.
    """
    lost: dict[str, list[VersionToken]] = {}
    for move in planned.moves:
        lost.setdefault(move.source, []).append(move.version)
    rows = _written_rows(planned, lost, _link_change(current, planned))
    rows.extend(("delete", path, "every section moved" if path in lost else "no section") for path in planned.deleted)
    return tuple(rows)


def row_lines(rows: Sequence[tuple[str, str, str]]) -> tuple[str, ...]:
    """Lay out preview rows: the verb in 9 columns, the name padded to the longest plus 4, then the detail."""
    width = max((len(name) for _verb, name, _detail in rows), default=0) + 4
    return tuple(f"{verb:<9}{name:<{width}}{detail}".rstrip() for verb, name, detail in rows)


def preview_lines(current: Sequence[ArchiveRange], planned: Placement) -> tuple[str, ...]:
    """Write the preview of a repartition: its first line, the rows of `preview_rows`, then its last line."""
    return (PREVIEW_FIRST, *row_lines(preview_rows(current, planned)), PREVIEW_LAST)


def assemble(placement: Placement, before: Mapping[str, bytes], *, header: bytes, ending: LineEnding) -> dict[str, bytes]:
    """Return the bytes of every file the run leaves among the sources: each placed file built, each kept one as is."""
    archives = {archive.file: archive for archive in placement.links}
    after = {path: before[path] for path in placement.kept}
    for path, pieces in placement.files.items():
        preamble = root_preamble(header, placement.links, ending) if path == ROOT else archive_preamble(archives[path], ending)
        after[path] = arrange(preamble, [piece if isinstance(piece, Section) else Generated(piece.content) for piece in pieces],
                              ending)
    return after


@dataclass(frozen=True)
class Assembly:
    """What the assembled set is checked against: the settings, the header, the history and the target."""

    settings: ChangelogSettings
    header: bytes
    history: ReleaseHistoryResult
    target: VersionToken | None = None
    at_release: bool = False


@dataclass(frozen=True)
class AssembledChanges:
    """The released sections the run creates, revises and moves, newest first."""

    created: tuple[VersionToken, ...]
    revised: tuple[VersionToken, ...]
    moved: tuple[Move, ...]


def _parsed(files: Mapping[str, bytes]) -> list[ParsedFile]:
    """Parse a file set, the root first and its line ending required of every archive."""
    root = [parse_generated_file(ROOT, files[ROOT])] if ROOT in files else []
    ending = root[0].ending if root else None
    return [*root, *(parse_generated_file(path, content, ending) for path, content in files.items() if path != ROOT)]


def _sections(files: Sequence[ParsedFile], kind: SectionKind) -> dict[VersionKey, list[Section]]:
    """Group the sections of one kind by version, in file order."""
    found: dict[VersionKey, list[Section]] = {}
    for section in (section for parsed in files for section in parsed.sections if section.kind is kind):
        found.setdefault(_key(section), []).append(section)
    return found


def _where(sections: Sequence[Section]) -> str:
    """Name each section's file and line."""
    return ", ".join(f"{section.path}:{section.line}" for section in sections)


def _placed_problem(places: Sequence[Section], old: Section | None, changes: tuple[Collection[VersionKey], Collection[VersionKey]],
                    settings: ChangelogSettings) -> str | None:
    """Check one released version after the run: once, in its destination, identical unless created or revised."""
    key, where = _key(places[0]), _where(places)
    version = VersionToken(*key)
    created, revised = changes
    if len(places) > 1:
        return f"v{version} appears {len(places)} times: {where}"
    if places[0].path != (wanted := destination(key, settings)):
        return f"{where}: v{version} belongs in {wanted}"
    if old is None:
        return None if key in created else f"{where}: v{version} is neither in the sources nor created by the run"
    if key not in revised and places[0].span != old.span:
        return f"{where}: v{version} differs from {_where([old])}"
    return None


def _released_problems(before: Mapping[VersionKey, list[Section]], after: Mapping[VersionKey, list[Section]],
                       created: Collection[VersionKey], revised: Collection[VersionKey],
                       settings: ChangelogSettings) -> tuple[list[str], list[Move]]:
    """Check that each released section appears once, in its destination, identical unless revised or created."""
    problems: list[str] = []
    moved: list[Move] = []
    for key, places in sorted(after.items(), reverse=True):
        old = before[key][0] if key in before else None
        problem = _placed_problem(places, old, (created, revised), settings)
        if problem is not None:
            problems.append(problem)
        elif old is not None and old.path != places[0].path:
            moved.append(Move(VersionToken(*key), old.path, places[0].path))
    problems.extend(f"{_where(places[:1])}: v{VersionToken(*key)} is missing after the run"
                    for key, places in before.items() if key not in after)
    return problems, moved


def _written_kind(target: VersionToken, context: Assembly) -> SectionKind:
    """Return the form the run writes its target in: released at release or once a release names it, else unreleased."""
    tagged = any(entry.boundary.version.key == target.key for entry in context.history.entries)
    return SectionKind.RELEASED if context.at_release or tagged else SectionKind.UNRELEASED


def _created_problem(found: Sequence[Section], target: VersionToken, kind: SectionKind) -> str | None:
    """Check a target the run creates: present after it, in the form the run writes."""
    if not found:
        return f"the section of v{target} the run creates is missing after it"
    if found[0].kind is not kind:
        return f"{_where(found)}: the section of v{target} the run creates is {found[0].kind}, but this run writes it {kind}"
    return None


def _kept_problem(old: Section | None, found: Sequence[Section], target: VersionToken) -> str | None:
    """Check a target the run keeps: its unreleased section as it was, and none it did not have."""
    new = found[0] if found and found[0].kind is SectionKind.UNRELEASED else None
    if old is not None and (new is None or new.span != old.span):
        return f"{_where([old])}: the unreleased section of v{target} is missing or changed after the run"
    if old is None and new is not None:
        return f"{_where([new])}: the unreleased section of v{target} is neither in the sources nor created by the run"
    return None


def _target_problem(old: Section | None, found: Sequence[Section], created: Collection[VersionKey], context: Assembly,
                    target: VersionToken) -> str | None:
    """Check the target: one section, in the written form when the run creates it, else kept as it was."""
    if len(found) > 1 and any(section.kind is SectionKind.UNRELEASED for section in found):
        return f"v{target} appears {len(found)} times: {_where(found)}; the target keeps one section"
    if target.key in created:
        return _created_problem(found, target, _written_kind(target, context))
    return _kept_problem(old, found, target)


def _unreleased_problems(before: Sequence[ParsedFile], after: Sequence[ParsedFile], created: Collection[VersionKey],
                         context: Assembly) -> list[str]:
    """Check the target transition: only the target's unreleased section is kept; an older snapshot may go."""
    target = context.target
    wanted = None if target is None else target.key
    problems = [f"{_where(places[:1])}: the unreleased section of v{VersionToken(*key)} is not the target's, yet the run "
                "would keep it" for key, places in _sections(after, SectionKind.UNRELEASED).items() if key != wanted]
    if target is None:
        return problems
    old = _sections(before, SectionKind.UNRELEASED).get(target.key, [None])[0]
    found = [section for parsed in after for section in parsed.sections if section.key == target.key]
    problem = _target_problem(old, found, created, context, target)
    return problems if problem is None else [*problems, problem]


def _order_problems(parsed: ParsedFile) -> list[str]:
    """Check newest-first released sections, and the unreleased section first in the root only."""
    released = [section for section in parsed.sections if section.kind is SectionKind.RELEASED]
    problems = [located(parsed.path, later.line, f"v{VersionToken(*_key(later))} comes after v{VersionToken(*_key(earlier))}, "
                                                 "but released sections run newest first")
                for earlier, later in pairwise(released) if _key(later) >= _key(earlier)]
    problems.extend(located(parsed.path, section.line, "an unreleased section belongs first in CHANGELOG.md")
                    for index, section in enumerate(parsed.sections)
                    if section.kind is SectionKind.UNRELEASED and (parsed.path != ROOT or index > 0))
    return problems


def _layout_problems(files: Sequence[ParsedFile], settings: ChangelogSettings) -> list[str]:
    """Check the order inside every file, and that every file is the root or a declared archive."""
    declared = {ROOT, *(archive.file for archive in settings.archives)}
    problems = [problem for parsed in files for problem in _order_problems(parsed)]
    problems.extend(f"{parsed.path}: neither CHANGELOG.md nor a declared archive, yet the run would leave it"
                    for parsed in files if parsed.path not in declared)
    return problems


def _root_problems(files: Sequence[ParsedFile], context: Assembly) -> list[str]:
    """Check the root's preamble: the header, then the links of the archives that hold sections."""
    holding = {parsed.path for parsed in files if any(section.kind is SectionKind.RELEASED for section in parsed.sections)}
    links = [archive for archive in context.settings.archives if archive.file in holding]
    root = files[0]
    if root.preamble == root_preamble(context.header, links, root.ending):
        return []
    detail = (f"the lines before the first section differ from changelog-header.md followed by the links of the "
              f"{_plural(len(links), 'archive')} that hold sections")
    return [located(ROOT, 1, detail)]


def _preamble_problems(before: Mapping[str, bytes], after: Mapping[str, bytes], files: Sequence[ParsedFile],
                       context: Assembly) -> list[str]:
    """Check the root's header and links, and the preamble of every archive written."""
    archives = {archive.file: archive for archive in context.settings.archives}
    problems = _root_problems(files, context)
    for parsed in files[1:]:
        if parsed.path in archives and after[parsed.path] != before.get(parsed.path):
            try:
                check_archive_preamble(parsed, archives[parsed.path])
            except ChangelogError as error:
                problems.append(str(error))
    return problems


def _refuse(problems: Sequence[str]) -> None:
    """Stop with status 2, listing every problem under one lead."""
    if problems:
        raise ChangelogError("\n".join([f"{_REFUSED}:", *(f"- {problem}" for problem in problems)]))


def check_assembled(before: Mapping[str, bytes], after: Mapping[str, bytes], *, created: Collection[VersionKey],
                    revised: Collection[VersionKey], context: Assembly) -> AssembledChanges:
    """Parse the assembled set again and check it against its sources before any write.

    Args:
        before: The bytes of every source file: the root when it exists, the declared archives that exist and the
            obsolete archives the engine owns.
        after: The bytes of every file the run leaves among them, the root included.
        created: The versions whose sections the run creates: the rebuilt target, a first render's sections.
        revised: The versions whose released sections the run revises.
        context: The settings, header, history and target to check against.

    Returns:
        The created, revised and moved released sections, newest first.

    Raises:
        ChangelogError: Status 2: a section lost, repeated, misplaced, changed or unexpected, an unreleased section
            other than the target's, a target in two forms or created in the wrong one, out of order, a wrong
            preamble, an undeclared file, or a disagreement with the releases HEAD reaches.
    """
    old, new = _parsed(before), _parsed(after)
    previous, current = _sections(old, SectionKind.RELEASED), _sections(new, SectionKind.RELEASED)
    problems, moved = _released_problems(previous, current, created, revised, context.settings)
    _refuse([*problems, *_unreleased_problems(old, new, created, context), *_layout_problems(new, context.settings)])
    check_agreement([section for parsed in new for section in parsed.sections], context.history, target=context.target,
                    mode=context.settings.mode, at_release=context.at_release)
    _refuse(_preamble_problems(before, after, new, context))
    made = sorted(set(current) - set(previous), reverse=True)
    changed = sorted(set(current) & set(previous) & set(revised), reverse=True)
    return AssembledChanges(tuple(VersionToken(*key) for key in made), tuple(VersionToken(*key) for key in changed), tuple(moved))


# eof
