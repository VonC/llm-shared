"""Plan a generated changelog run from its inputs: the write set with its digest, and the preview.

Step 10 of v0.14.0 changelog-management (design "Target flow of the
changelog commands", "Commands, operation tokens and options", "Explicit
revision of a released section" and "Pending repartition, preview and
acceptance"; design decisions Q01 and Q29; requirement Q11 and Q19; plan
decision Q06). Planning takes no lock, asks nothing and writes nothing;
`inputs.read_inputs` reads what it plans from.

- `ChangelogRequest`: the token's version (`None` for none or `latest`), the
  `--commit-list-lines` region, `--accept`, whether the run may prompt and,
  from Step 11, item 5's release date. Planning tells the token's meaning:
  an eligible release HEAD reaches is a revision, the `version.txt` version
  tagged on HEAD included; else the `version.txt` version renders as usual;
  any other version fails with status 2 (no `revision` field: Step 10). At
  release (Step 11) only the `version.txt` version may be named, never a
  revision: any other version fails with status 2 before any render.
- `plan_generated` classifies the version (never refusing a revision),
  checks the sources (a release only an unowned file holds is named before
  any render) and runs the automatic `init`, so a new rules file joins the
  write set. An ordinary run first-renders a missing root, rebuilds the
  target in case 4 unless identical and drops other unreleased sections; at
  release the target gets the released heading with the date, its baseline
  is recorded and the set is checked at release. A revision replaces only
  the located list, its section kept as read so every other byte stays, and
  waits while an ordinary run has work. The set is placed, assembled and
  checked; the record is rewritten when an archive or released section is
  written or deleted. A repartition and a changed revision need confirmation.
- `PlannedWrite`: a root-relative path, its `WriteAction`, its captured and
  new bytes; Step 11 maps the action by value to its shared write.
- `plan_listing`: one tab-separated line per path in byte order (action,
  path, SHA-256 of the captured and new bytes, or `absent`); `plan_digest`
  is its SHA-256 and stays internal.
- The plan's `preview`: placement's rows, then each other written file in
  path order with what changes in it, then a revision's line differences;
  `preview_text` frames them between `preview: confirmation needed` and
  `end of preview`, with no digest.

Each source is parsed once, each file holding a released section the run
writes once more; the write set is sorted once by path.

Step 13 (design acceptance row "Unvalidated engine release between eligible
releases and HEAD"): the plan's notices open with the release selector's
warnings, so an excluded unvalidated engine release is shown on stderr.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field, replace
from enum import StrEnum
from typing import TYPE_CHECKING

from tools.release_workflow.changelog.classification import (
    Case,
    check_agreement,
    check_duplicates,
    check_target_heading,
    classify,
    refusal,
)
from tools.release_workflow.changelog.compose import (
    ComposedSection,
    compose,
    released_heading,
)
from tools.release_workflow.changelog.document import (
    check_archive_preamble,
    check_root_preamble,
    parse_generated_file,
    same_as_generated,
)
from tools.release_workflow.changelog.first_render import (
    missing_releases,
    release_metadata,
    render_requests,
)
from tools.release_workflow.changelog.headings import SectionKind, VersionKey
from tools.release_workflow.changelog.inputs import HEADER_FILE
from tools.release_workflow.changelog.legacy_rules import LEGACY_FILE, convert
from tools.release_workflow.changelog.placement import (
    PREVIEW_FIRST,
    PREVIEW_LAST,
    ROOT,
    Assembly,
    NewSection,
    assemble,
    check_assembled,
    check_gaps,
    is_repartition,
    place,
    preview_rows,
    row_lines,
)
from tools.release_workflow.changelog.provenance import (
    RECORD,
    ArchiveEntry,
    Ownership,
    ProvenanceRecord,
    baseline_of,
    check_candidates,
    encode,
    normalized_sha256,
    unowned_notices,
)
from tools.release_workflow.changelog.render import RenderRequest
from tools.release_workflow.changelog.revision import (
    check_no_repartition,
    fresh_list,
    line_differences,
    locate,
    new_baseline,
    replace_region,
)
from tools.release_workflow.changelog.rules import RULES_FILE, read_rules, run_order
from tools.release_workflow.changelog.settings import Mode
from tools.release_workflow.changelog.text import (
    ChangelogError,
    LineEnding,
    split_lines,
    strip_ending,
)
from tools.release_workflow.sources.model import VersionToken

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence
    from collections.abc import Set as AbstractSet

    from tools.release_workflow.changelog.classification import Classification
    from tools.release_workflow.changelog.document import ParsedFile, Section
    from tools.release_workflow.changelog.inputs import ChangelogInputs
    from tools.release_workflow.changelog.placement import Move, Placed, Placement
    from tools.release_workflow.changelog.provenance import SectionBaseline
    from tools.release_workflow.changelog.render import Renderer
    from tools.release_workflow.changelog.revision import CommitListRegion
    from tools.release_workflow.changelog.rules import Rule
    from tools.release_workflow.changelog.settings import ArchiveRange
    from tools.release_workflow.tags import ReleaseEntry, ReleaseHistoryResult

_ABSENT = "absent"
_CURATED = (".release.ini sets [changelog] mode = curated: that changelog is written by hand and only validated, so no "
            "generated plan is made for it")
_NO_HEADER = (f"{HEADER_FILE} does not exist: a generated {ROOT} starts with its lines; create it with the title and "
              "introduction the changelog should open with, then rerun")
_LINES_ALONE = ("--commit-list-lines names the commit list of a released section to revise: use it with a version token "
                "naming a released version, such as changelog v0.13.0 --commit-list-lines 40:52, or leave it out")
_RECORD_DETAIL = "the provenance record of the archives and commit lists the engine wrote"


@dataclass(frozen=True)
class ChangelogRequest:
    """What a run asks for: the token's version, the revised region, how it may confirm, and item 5's release date."""

    version: VersionToken | None = None
    lines: tuple[int, int] | None = None
    accept: bool = False
    interactive: bool = False
    release_date: str | None = None


class WriteAction(StrEnum):
    """What the write set does to one path; Step 11 maps it by value to the shared managed-file action."""

    CREATE = "create"
    REPLACE = "replace"
    DELETE = "delete"


@dataclass(frozen=True)
class PlannedWrite:
    """One root-relative path of the write set: its action, its captured bytes or absence and its new bytes or absence."""

    path: str
    action: WriteAction
    captured: bytes | None
    new: bytes | None


@dataclass(frozen=True)
class Rendered:
    """One range the plan rendered: the version of its section, the selector's range and commit count."""

    version: VersionToken
    range: str
    commits: int


@dataclass(frozen=True)
class ChangelogPlan:
    """The complete write set of a run, what happens to its sections, its notices, its preview rows and its target.

    `target` is the core version `version.txt` prepares, the version the run plans for; Step 11 labels the run's
    evidence with it, so a release plan and its evidence always name one version.
    """

    writes: tuple[PlannedWrite, ...]
    created: tuple[VersionToken, ...]
    revised: tuple[VersionToken, ...]
    moved: tuple[Move, ...]
    dropped: tuple[VersionToken, ...]
    renders: tuple[Rendered, ...]
    notices: tuple[str, ...]
    needs_confirmation: bool
    preview: tuple[str, ...]
    target: VersionToken


@dataclass(frozen=True)
class _Sources:
    """The parsed source files: header, set line ending, files in order, their bytes, the root's links, unowned files."""

    header: bytes
    ending: LineEnding
    parsed: tuple[ParsedFile, ...]
    before: Mapping[str, bytes]
    links: tuple[ArchiveRange, ...]
    unowned: tuple[ParsedFile, ...]

    @property
    def sections(self) -> tuple[Section, ...]:
        """Return every section of the source files, in file order."""
        return tuple(section for parsed in self.parsed for section in parsed.sections)


@dataclass(frozen=True)
class _Run:
    """One planning pass: the inputs, parsed sources, version case, rules, a rules file to create and the renderer."""

    inputs: ChangelogInputs
    sources: _Sources
    classification: Classification
    rules: tuple[Rule, ...]
    created_rules: bytes | None
    renderer: Renderer
    release_date: str | None


@dataclass(frozen=True)
class _Revision:
    """A changed revision: the version, its section before, the region replaced and the fresh commit list."""

    version: VersionToken
    section: Section
    region: CommitListRegion
    fresh: bytes


@dataclass
class _Built:
    """What the renders build: the placed pieces, created keys, renders, notices, composed sections, a revision."""

    pieces: list[Placed]
    created: set[VersionKey] = field(default_factory=set[VersionKey])
    renders: list[Rendered] = field(default_factory=list[Rendered])
    notices: list[str] = field(default_factory=list[str])
    composed: dict[VersionKey, tuple[VersionToken, ComposedSection]] = field(
        default_factory=dict[VersionKey, tuple[VersionToken, ComposedSection]])
    dropped: tuple[VersionToken, ...] = ()
    revision: _Revision | None = None


def _revision(request: ChangelogRequest, classification: Classification, history: ReleaseHistoryResult) -> ReleaseEntry | None:
    """Return the release a token asks to revise, `None` for an ordinary run; refuse any other version or a lone region.

    At release, only the version `version.txt` prepares may be named, and it is never a revision.
    """
    version = request.version
    if request.release_date is not None:
        _check_release_target(version, classification)
        return None
    entry = None if version is None else next((item for item in history.entries if item.boundary.version.key == version.key), None)
    if entry is None and version is not None and version.key != classification.version.key:
        msg = (f"changelog v{version}: v{version} is neither v{classification.token}, the version version.txt prepares, "
               "nor an eligible release HEAD reaches; name one of them, or no version for an ordinary refresh")
        raise ChangelogError(msg)
    if entry is None and request.lines is not None:
        raise ChangelogError(_LINES_ALONE)
    return entry


def _check_release_target(version: VersionToken | None, classification: Classification) -> None:
    """At release, accept only the version `version.txt` prepares: any other fails with status 2, before any render."""
    if version is not None and version.key != classification.version.key:
        msg = (f"changelog at the release of v{version}: version.txt prepares v{classification.token}, and a release "
               "writes the changelog of that version only; release the version version.txt prepares")
        raise ChangelogError(msg)


def _parse_set(before: Mapping[str, bytes], archives: Sequence[ArchiveRange]) -> list[ParsedFile]:
    """Parse the root first, then each archive in the line ending of the first file, checking declared preambles."""
    declared = {archive.file: archive for archive in archives}
    parsed = [parse_generated_file(ROOT, before[ROOT])] if ROOT in before else []
    for path, content in before.items():
        if path != ROOT:
            found = parse_generated_file(path, content, parsed[0].ending if parsed else None)
            if path in declared:
                check_archive_preamble(found, declared[path])
            parsed.append(found)
    return parsed


def _sources(inputs: ChangelogInputs) -> _Sources:
    """Parse the root, the declared archives and the obsolete archives the engine owns, checking their preambles."""
    if inputs.header is None:
        raise ChangelogError(_NO_HEADER)
    check_candidates(inputs.candidates)
    before = {**inputs.files, **{candidate.file: candidate.content for candidate in inputs.candidates
                                 if candidate.ownership is Ownership.SOURCE}}
    parsed = _parse_set(before, inputs.settings.archives)
    links = check_root_preamble(parsed[0], inputs.header) if ROOT in before else ()
    unowned = tuple(parse_generated_file(candidate.file, candidate.content) for candidate in inputs.candidates
                    if candidate.ownership is Ownership.UNOWNED)
    return _Sources(inputs.header, parsed[0].ending if parsed else LineEnding.LF, tuple(parsed), before, links, unowned)


def _check_sources(sources: _Sources, inputs: ChangelogInputs, classification: Classification) -> None:
    """Check before any render: duplicates, the target's heading, unowned files, the history with a root, gaps."""
    check_duplicates(sources.sections)
    check_target_heading(sources.sections, classification)
    held = {section.key: section.path for section in sources.sections
            if section.kind is SectionKind.RELEASED and section.key is not None}
    unowned_notices(sources.unowned, held, {entry.boundary.version.key for entry in inputs.history.entries})
    if ROOT in sources.before:
        check_agreement(sources.sections, inputs.history, target=classification.version, mode=Mode.GENERATED,
                        at_release=False)
    check_gaps(inputs.history, inputs.settings)


def _rules(inputs: ChangelogInputs) -> tuple[tuple[Rule, ...], bytes | None, tuple[str, ...]]:
    """Run the automatic `init` in memory, then read the rules: the run order, a rules file to create, its notices."""
    if inputs.rules is not None:
        return run_order(read_rules(inputs.rules, path=RULES_FILE)), None, ()
    if inputs.legacy is not None:
        conversion = convert(inputs.legacy)
        created, notices = conversion.toml, conversion.notices
    else:
        created, notices = inputs.starter, ()
    return run_order(read_rules(created, path=RULES_FILE)), created, notices


def _target(run: _Run, built: _Built, replaced: Section | None) -> None:
    """Render the target over HEAD's range and compose its section, unreleased or, at release, released and baselined."""
    inputs, version, title = run.inputs, run.classification.version, run.inputs.document.title
    head = inputs.history.head
    commits = {entry.boundary.name: entry.boundary.commit for entry in inputs.history.entries}
    request = RenderRequest(head.range, None if head.baseline is None else commits[head.baseline], inputs.head, head.commits)
    rendered = run.renderer.render(request)
    heading = run.classification.heading(title) if run.release_date is None else released_heading(version, run.release_date, title)
    composed = compose(heading, inputs.document.notes, rendered.content, version=version, rules=run.rules, ending=run.sources.ending)
    built.renders.append(Rendered(run.classification.token, head.range, head.commits))
    if replaced is not None and same_as_generated(replaced.span, composed.content):
        built.pieces.append(replaced)
        return
    built.pieces.append(NewSection(version.key, composed.content,
                                   SectionKind.UNRELEASED if run.release_date is None else SectionKind.RELEASED))
    built.created.add(version.key)
    if run.release_date is not None:
        built.composed[version.key] = (version, composed)


def _first_render(run: _Run, built: _Built) -> None:
    """Render and compose each eligible release no source file holds, from its tags."""
    history = run.inputs.history
    missing = missing_releases(history, run.sources.sections)
    for entry, request in zip(missing, render_requests(history, missing), strict=True):
        version = entry.boundary.version
        metadata = release_metadata(entry)
        rendered = run.renderer.render(request)
        composed = compose(metadata.heading(version), metadata.notes, rendered.content, version=version, rules=run.rules,
                           ending=run.sources.ending, notes_source=metadata.source)
        built.pieces.append(NewSection(version.key, composed.content))
        built.created.add(version.key)
        built.composed[version.key] = (version, composed)
        built.notices.extend(metadata.notices)
        built.renders.append(Rendered(version, entry.range, entry.commits))


def _ordinary(run: _Run) -> _Built:
    """Plan an ordinary run: drop the root's unreleased sections of other versions, first render, rebuild the target."""
    target = run.classification.version.key
    rebuild = run.classification.case is Case.TARGET
    built = _Built([])
    replaced: Section | None = None
    dropped: list[VersionToken] = []
    for section in run.sources.sections:
        if section.kind is not SectionKind.UNRELEASED or section.path != ROOT or section.key is None:
            built.pieces.append(section)
        elif section.key != target:
            dropped.append(VersionToken(*section.key))
        elif rebuild:
            replaced = section
        else:
            built.pieces.append(section)
    built.dropped = tuple(dropped)
    if ROOT not in run.sources.before:
        _first_render(run, built)
    if rebuild:
        _target(run, built, replaced)
    return built


def _revise(run: _Run, entry: ReleaseEntry, lines: tuple[int, int] | None) -> _Built:
    """Render a release again and put its fresh commit list in place of the located region, every other byte kept."""
    version, sections, ending = entry.boundary.version, run.sources.sections, run.sources.ending
    if ROOT not in run.sources.before:
        msg = (f"changelog v{version}: {ROOT} does not exist, so no section can be revised; run changelog without a "
               "version first to render the history")
        raise ChangelogError(msg)
    other = next((section for section in sections if section.kind is SectionKind.UNRELEASED
                  and section.key != run.classification.version.key), None)
    if other is not None:
        msg = (f"the revision of {version} waits: {ROOT}:{other.line} holds an unreleased section that is not the "
               f"target v{run.classification.token}'s; run the changelog command without a version first, which drops "
               "it, then revise, so that each preview shows one kind of change")
        raise ChangelogError(msg)
    section = next(section for section in sections if section.kind is SectionKind.RELEASED and section.key == version.key)
    (request,) = render_requests(run.inputs.history, (entry,))
    rendered = run.renderer.render(request)
    built = _Built(list(sections), renders=[Rendered(version, entry.range, entry.commits)])
    heading = strip_ending(split_lines(section.span)[0]).decode()
    fresh = fresh_list(compose(heading, "", rendered.content, version=version, rules=run.rules, ending=ending))
    region = locate(section, run.inputs.provenance.baseline(version), fresh, lines=lines)
    revised = replace_region(section, region, fresh, ending=ending)
    if revised != section.span:
        built.pieces[built.pieces.index(section)] = replace(section, span=revised)
        built.revision = _Revision(version, section, region, fresh)
    return built


def _holders(placement: Placement) -> dict[VersionKey | None, str]:
    """Return the file the planned set holds each version's section in."""
    return {piece.key: path for path, pieces in placement.files.items() for piece in pieces}


def _baselines(run: _Run, built: _Built, placement: Placement, after: Mapping[str, bytes]) -> list[SectionBaseline]:
    """Record the commit-list baseline of each released section the run writes, from its span as assembled."""
    holders = _holders(placement)
    keys = [*built.composed, *(() if built.revision is None else (built.revision.version.key,))]
    spans = {section.key: section.span for path in dict.fromkeys(holders[key] for key in keys)
             for section in parse_generated_file(path, after[path], run.sources.ending).sections
             if section.kind is SectionKind.RELEASED}
    baselines = [baseline_of(version, composed, spans[key]) for key, (version, composed) in built.composed.items()]
    if built.revision is not None:
        revision = built.revision
        baselines.append(new_baseline(revision.section, revision.region, revision.fresh, spans[revision.version.key],
                                      ending=run.sources.ending))
    return baselines


def _record(record: ProvenanceRecord, written: Mapping[str, bytes], deleted: AbstractSet[str],
            baselines: Sequence[SectionBaseline]) -> bytes:
    """Encode the provenance record with the archives written and deleted (a set) and the sections' baselines."""
    archives = {entry.file: entry for entry in record.archives if entry.file not in deleted}
    archives.update((path, ArchiveEntry(path, normalized_sha256(content))) for path, content in written.items())
    sections = {baseline.version.key: baseline for baseline in record.sections}
    sections.update((baseline.version.key, baseline) for baseline in baselines)
    return encode(ProvenanceRecord(tuple(archives.values()), tuple(sections.values())))


def _extra(run: _Run, built: _Built, placement: Placement, after: Mapping[str, bytes]) -> dict[str, tuple[bytes | None, bytes]]:
    """Plan the record when the run writes or deletes an archive or writes a released section, and a rules file to create."""
    written = {path: content for path, content in after.items() if path != ROOT and run.sources.before.get(path) != content}
    baselines = _baselines(run, built, placement, after)
    extra: dict[str, tuple[bytes | None, bytes]] = {}
    if written or placement.deleted or baselines:
        extra[RECORD] = (run.inputs.record, _record(run.inputs.provenance, written, set(placement.deleted), baselines))
    if run.created_rules is not None:
        extra[RULES_FILE] = (None, run.created_rules)
    return extra


def _writes(before: Mapping[str, bytes], after: Mapping[str, bytes], deleted: Sequence[str],
            extra: Mapping[str, tuple[bytes | None, bytes]]) -> tuple[PlannedWrite, ...]:
    """List every changed path in byte order: the changelog files, the rules file and the record when they change."""
    changed = {path: (before.get(path), content) for path, content in after.items()}
    changed.update(extra)
    writes = [PlannedWrite(path, WriteAction.CREATE if old is None else WriteAction.REPLACE, old, new)
              for path, (old, new) in changed.items() if old != new]
    writes.extend(PlannedWrite(path, WriteAction.DELETE, before[path], None) for path in deleted)
    return tuple(sorted(writes, key=lambda write: write.path.encode()))


def _details(run: _Run, built: _Built) -> dict[str, str]:
    """Say what changes in each written file placement's rows do not describe."""
    root = [f"unreleased section of v{run.classification.token} rebuilt"] if run.classification.version.key in built.created else []
    root.extend(f"drops the unreleased section of v{version}" for version in built.dropped)
    details = {ROOT: "; ".join(root), RECORD: _RECORD_DETAIL,
               RULES_FILE: (f"converted from {LEGACY_FILE}" if run.inputs.legacy is not None
                            else "the commented starter, with no active rule")}
    if built.revision is not None:
        details[built.revision.section.path] = f"commit list of v{built.revision.version} revised"
    return details


def _notices(run: _Run, built: _Built, placement: Placement) -> tuple[str, ...]:
    """Gather the selector's warnings, the renders', rules' and placement's notices, unowned files kept, sections dropped."""
    releases = {entry.boundary.version.key for entry in run.inputs.history.entries}
    placed = {key: path for key, path in _holders(placement).items() if key is not None}
    target = run.classification.version
    return (*run.inputs.history.warnings, *built.notices, *placement.notices, *unowned_notices(run.sources.unowned, placed, releases),
            *(f"{ROOT}: the unreleased section of v{version} is dropped: only the target v{target} keeps one"
              for version in built.dropped))


def _preview(run: _Run, built: _Built, rows: Sequence[tuple[str, str, str]], writes: Sequence[PlannedWrite],
             after: Mapping[str, bytes]) -> tuple[str, ...]:
    """Lay out placement's rows, then a row per other written file, then a revision's line differences."""
    named = {path for _verb, path, _detail in rows}
    details = _details(run, built)
    lines = row_lines([*rows, *((write.action.value, write.path, details.get(write.path, "")) for write in writes
                                if write.path not in named)])
    if built.revision is None:
        return lines
    path = built.revision.section.path
    return (*lines, *line_differences(run.sources.before[path], after[path]))


def _finish(run: _Run, built: _Built, revision: ReleaseEntry | None) -> ChangelogPlan:
    """Place, assemble and check the planned set, then list its writes, notices and preview rows."""
    inputs, sources = run.inputs, run.sources
    placement = place(built.pieces, inputs.settings, tuple(sources.before))
    current = sources.links if ROOT in sources.before else tuple(link for link in placement.links if link.file in sources.before)
    if revision is not None:
        check_no_repartition(current, placement, revision.boundary.version)
    after = assemble(placement, sources.before, header=sources.header, ending=sources.ending)
    revised = () if built.revision is None else (built.revision.version.key,)
    changes = check_assembled(sources.before, after, created=built.created, revised=revised,
                              context=Assembly(inputs.settings, sources.header, inputs.history, run.classification.version,
                                               at_release=run.release_date is not None))
    writes = _writes(sources.before, after, placement.deleted, _extra(run, built, placement, after))
    preview = _preview(run, built, preview_rows(current, placement), writes, after)
    return ChangelogPlan(writes, changes.created, changes.revised, changes.moved, built.dropped, tuple(built.renders),
                         _notices(run, built, placement), is_repartition(current, placement) or bool(changes.revised), preview,
                         run.classification.version)


def plan_generated(inputs: ChangelogInputs, request: ChangelogRequest, renderer: Renderer) -> ChangelogPlan:
    """Plan a generated run from its inputs: the write set, what happens to each section, the notices and the preview.

    Args:
        inputs: Every input, read once by `read_inputs`.
        request: The version the token names, the revised region and the confirmation options.
        renderer: The renderer of this pass, built on the invocation the git-cliff preflight provisioned.

    Raises:
        ChangelogError: Status 2 for a refused case, a bad token or option, a missing header or any check before
            the write; status 1 for a failed render.
        SourceError: A rule file does not read, status 2.
    """
    if inputs.settings.mode is not Mode.GENERATED:
        raise ChangelogError(_CURATED)
    classification = classify(inputs.document.token, inputs.reservations, inputs.history)
    revision = _revision(request, classification, inputs.history)
    failure = None if revision is not None else refusal(classification, Mode.GENERATED)
    if failure is not None:
        raise failure
    sources = _sources(inputs)
    _check_sources(sources, inputs, classification)
    rules, created_rules, rule_notices = _rules(inputs)
    run = _Run(inputs, sources, classification, rules, created_rules, renderer, request.release_date)
    built = _ordinary(run) if revision is None else _revise(run, revision, request.lines)
    built.notices[:0] = rule_notices
    return _finish(run, built, revision)


def plan_listing(plan: ChangelogPlan) -> str:
    """Write the canonical listing of the write set: one tab-separated line per path, in byte order of the paths."""
    def sha256(content: bytes | None) -> str:
        return _ABSENT if content is None else hashlib.sha256(content).hexdigest()

    return "".join(f"{write.action.value}\t{write.path}\t{sha256(write.captured)}\t{sha256(write.new)}\n"
                   for write in sorted(plan.writes, key=lambda write: write.path.encode()))


def plan_digest(plan: ChangelogPlan) -> str:
    """Return the plan digest: the lowercase SHA-256 of the canonical listing's UTF-8 bytes."""
    return hashlib.sha256(plan_listing(plan).encode()).hexdigest()


def preview_text(plan: ChangelogPlan) -> str:
    """Write the preview as printed: its first line, the plan's rows, then its last line, LF lines."""
    return "".join(f"{line}\n" for line in (PREVIEW_FIRST, *plan.preview, PREVIEW_LAST))


# eof
