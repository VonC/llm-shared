"""The provenance record of the archives and commit lists the engine wrote, and the ownership of obsolete archives.

Step 7 of v0.14.0 changelog-management (design "Ownership evidence for
obsolete archives" and "Explicit revision of a released section"; design
decisions Q15 and Q17; requirement Q12):

- `RECORD`, `docs/CHANGELOG.provenance.json`, is tracked and owned by the
  engine. `encode` writes schema 1 with LF lines, one entry per line: one
  archive entry per archive the engine last wrote, sorted by path, and one
  section entry per released section whose commit list it last wrote, sorted
  by numeric version. `read_record` reads it back. A missing record proves
  nothing and reads as an empty one; a record that is not UTF-8 JSON, has
  another schema, a missing or extra key, a value of another type, a path
  outside the archive naming rule, or two entries for one path or version
  fails with status 2 naming the record. No message shows a digest.
- `normalized_sha256` hashes bytes with CRLF read as LF and nothing else
  changed, so a clean LF checkout and a clean CRLF checkout of one commit
  agree, while an edit to a trailing blank line or a final line ending does
  not. `baseline_of` takes Step 6's composed section and its span as
  `arrange` wrote it, separator included, and records the span's digest, the
  list's offset in lines from the heading, its line count and its digest. A
  byte-preserving move copies the span, so its digest still matches.
- `list_candidates` finds the undeclared `docs/CHANGELOG.v<from>-v<to>.md`
  files with one listing of `docs/`. `classify_candidates` reads their Git
  state with one `path_status` call, none without a candidate, and
  classifies each: an engine-written obsolete archive (listed, matching after
  normalization, tracked, no staged and no unstaged change), a known archive
  with local changes (untracked, ignored or not, a path a returned directory
  record covers included, or with staged, unstaged or both changes, checked
  before the bytes, so a staged edit whose working file was restored still
  counts), a known archive changed by a commit (tracked and clean, its
  normalized bytes differing: more than line endings), or an unowned file
  (not listed). Classifying never touches a file.
- `check_candidates` stops, in one status 2 failure, on every listed archive
  the engine may not delete, naming why. `unowned_notices` reports each
  unowned file as kept with a notice, and fails instead when one of its
  released sections also sits in a destination, or when it holds the only
  copy of an eligible release, which the engine cannot prove it wrote.

The record costs one parse; the candidates one listing of `docs/`, one read
each and at most one status call.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from dataclasses import dataclass
from enum import StrEnum
from typing import TYPE_CHECKING, Protocol, cast

from tools.release_workflow.changelog.document import same_as_generated
from tools.release_workflow.changelog.headings import (
    HeadingError,
    SectionKind,
    version_number,
)
from tools.release_workflow.changelog.text import ChangelogError, located, split_lines
from tools.release_workflow.sources.model import VersionToken

if TYPE_CHECKING:
    from collections.abc import Collection, Mapping, Sequence
    from pathlib import Path

    from tools.release_workflow.changelog.compose import ComposedSection
    from tools.release_workflow.changelog.document import ParsedFile
    from tools.release_workflow.changelog.headings import VersionKey
    from tools.release_workflow.git import PathStatus

RECORD = "docs/CHANGELOG.provenance.json"
SCHEMA = 1
_NUMBER = r"(0|[1-9][0-9]*)"
_ARCHIVE_FILE = re.compile(rf"docs/CHANGELOG\.v{_NUMBER}\.{_NUMBER}\.{_NUMBER}-v{_NUMBER}\.{_NUMBER}\.{_NUMBER}\.md")
_RELEASE = re.compile(rf"{_NUMBER}\.{_NUMBER}\.{_NUMBER}")
_DIGEST = re.compile(r"[0-9a-f]{64}")
_CANDIDATES = "CHANGELOG.v*-v*.md"
_TOP = ("schema", "archives", "sections")
_ARCHIVE_KEYS = ("file", "sha256")
_SECTION_KEYS = ("version", "section_sha256", "commit_list_offset", "commit_list_lines", "commit_list_sha256")
_OWNED = f"the engine owns {RECORD} and rewrites it with every archive or released section it writes: restore it from Git"
_KEEP = ("obsolete archives the engine may not delete; it stops before any write and keeps every file, so fix each one "
         "and rerun")

type _Object = dict[str, object]


class StatusReader(Protocol):
    """The Git port of the ownership check: one status call for every candidate path."""

    def path_status(self, paths: Sequence[str], *, cwd: Path) -> Mapping[str, PathStatus]:
        """Classify paths relative to the repository root from one status call."""
        ...


@dataclass(frozen=True)
class ArchiveEntry:
    """An archive the engine last wrote: its project-relative path and the digest of its LF-normalized bytes."""

    file: str
    sha256: str


@dataclass(frozen=True)
class SectionBaseline:
    """The commit-list baseline of a released section the engine wrote, every digest on LF bytes."""

    version: VersionToken
    section_sha256: str
    commit_list_offset: int
    commit_list_lines: int
    commit_list_sha256: str


@dataclass(frozen=True)
class ProvenanceRecord:
    """The engine's evidence: the archives it last wrote and the baselines of the commit lists it last wrote."""

    archives: tuple[ArchiveEntry, ...] = ()
    sections: tuple[SectionBaseline, ...] = ()

    def archive(self, file: str) -> ArchiveEntry | None:
        """Return the entry of an archive path, or `None` when the record does not list it."""
        return next((entry for entry in self.archives if entry.file == file), None)

    def baseline(self, version: VersionToken) -> SectionBaseline | None:
        """Return the baseline of a version, or `None` when the record holds none."""
        return next((entry for entry in self.sections if entry.version.key == version.key), None)


class Ownership(StrEnum):
    """What the evidence says about a candidate archive, in the design's four rows."""

    SOURCE = "engine-written obsolete archive"
    LOCAL_CHANGES = "known archive with local changes"
    CHANGED_BY_COMMIT = "known archive changed by a commit"
    UNOWNED = "unowned file"


@dataclass(frozen=True)
class Candidate:
    """An undeclared archive-named file: its path, working bytes, ownership and the Git state that decided it."""

    file: str
    content: bytes
    ownership: Ownership
    detail: str = ""


def normalized_sha256(content: bytes) -> str:
    """Return the SHA-256 of the bytes with CRLF read as LF."""
    return hashlib.sha256(content.replace(b"\r\n", b"\n")).hexdigest()


def _written_lines(span: bytes) -> list[bytes]:
    """Return a span's LF lines without its separator: its trailing blank and space-only lines dropped."""
    lines = list(split_lines(span.replace(b"\r\n", b"\n")))
    while lines and not lines[-1].strip(b" \t\n"):
        lines.pop()
    return lines


def baseline_of(version: VersionToken, section: ComposedSection, span: bytes) -> SectionBaseline:
    """Record a released section's baseline from its span as assembled, every digest on LF bytes.

    Args:
        version: The section's version; the baseline keeps its core.
        section: The composed section, which gives the commit list's offset and line count.
        span: The section's bytes in the assembled file, its separator included: what a byte-preserving move copies.

    Raises:
        ValueError: The section is not released, so it has no commit-list position, or the span is not that section.
    """
    if section.commit_list_offset is None:
        msg = f"the section {section.heading!r} has no commit-list position: only a released section gets a baseline"
        raise ValueError(msg)
    if not same_as_generated(span, section.content):
        msg = f"the span is not the section {section.heading!r} as assembled"
        raise ValueError(msg)
    lines = _written_lines(span)
    offset = min(section.commit_list_offset, len(lines))
    count = min(section.commit_list_lines, len(lines) - offset)
    listed = hashlib.sha256(b"".join(lines[offset : offset + count])).hexdigest()
    return SectionBaseline(version.core, normalized_sha256(span), offset, count, listed)


def _entry_line(entry: Mapping[str, object], *, last: bool) -> str:
    """Write one entry on its own line, a comma after all but the last."""
    return f"    {json.dumps(entry, ensure_ascii=False)}" + ("" if last else ",")


def _array(name: str, entries: Sequence[Mapping[str, object]], *, last: bool) -> list[str]:
    """Write one named array of the record, one entry per line."""
    comma = "" if last else ","
    if not entries:
        return [f'  "{name}": []{comma}']
    body = [_entry_line(entry, last=index == len(entries) - 1) for index, entry in enumerate(entries)]
    return [f'  "{name}": [', *body, f"  ]{comma}"]


def encode(record: ProvenanceRecord) -> bytes:
    """Write the record as schema 1 JSON with LF lines, archives sorted by path and sections by numeric version."""
    archives = [{"file": entry.file, "sha256": entry.sha256} for entry in sorted(record.archives, key=lambda entry: entry.file)]
    sections = [{"version": str(entry.version), "section_sha256": entry.section_sha256,
                 "commit_list_offset": entry.commit_list_offset, "commit_list_lines": entry.commit_list_lines,
                 "commit_list_sha256": entry.commit_list_sha256}
                for entry in sorted(record.sections, key=lambda entry: entry.version.key)]
    lines = ["{", f'  "schema": {SCHEMA},', *_array("archives", archives, last=False), *_array("sections", sections, last=True), "}"]
    return ("\n".join(lines) + "\n").encode()


def _invalid(detail: str) -> ChangelogError:
    """Refuse the record, naming it, what is wrong and how to recover."""
    return ChangelogError(f"{RECORD}: {detail}; {_OWNED}")


def _pairs(pairs: list[tuple[str, object]]) -> _Object:
    """Build one JSON object, refusing a key given twice."""
    found: _Object = {}
    for key, value in pairs:
        if key in found:
            msg = f"the key {key!r} appears twice in one object"
            raise _invalid(msg)
        found[key] = value
    return found


def _object(value: object, keys: tuple[str, ...], where: str) -> _Object:
    """Require an object holding exactly the keys."""
    if not isinstance(value, dict) or set(cast("_Object", value)) != set(keys):
        msg = f"{where} must be an object with exactly the keys {', '.join(keys)}"
        raise _invalid(msg)
    return cast("_Object", value)


def _list(value: object, name: str) -> list[object]:
    """Require an array."""
    if not isinstance(value, list):
        msg = f"{name} must be an array"
        raise _invalid(msg)
    return cast("list[object]", value)


def _digest(value: object, where: str) -> str:
    """Require 64 lowercase hexadecimal characters, never showing the value."""
    if not isinstance(value, str) or _DIGEST.fullmatch(value) is None:
        msg = f"{where} must be a SHA-256 digest, 64 lowercase hexadecimal characters"
        raise _invalid(msg)
    return value


def _count(value: object, where: str) -> int:
    """Require a whole number of lines, zero or more."""
    if type(value) is not int or value < 0:
        msg = f"{where} must be a whole number of lines, zero or more"
        raise _invalid(msg)
    return value


def _version(value: object, where: str) -> VersionToken:
    """Require a plain `X.Y.Z` release version."""
    match = _RELEASE.fullmatch(value) if isinstance(value, str) else None
    if match is None:
        msg = f"{where} must be a release version X.Y.Z without v prefix or suffix"
        raise _invalid(msg)
    try:
        return VersionToken(version_number(match[1]), version_number(match[2]), version_number(match[3]))
    except HeadingError as error:
        msg = f"{where}: {error}"
        raise _invalid(msg) from None


def _archive(value: object, number: int) -> ArchiveEntry:
    """Read one archive entry, its path following the archive naming rule."""
    where = f"archive entry {number}"
    entry = _object(value, _ARCHIVE_KEYS, where)
    file = entry["file"]
    if not isinstance(file, str) or _ARCHIVE_FILE.fullmatch(file) is None:
        msg = f"{where}: file must follow the archive naming rule docs/CHANGELOG.vX.Y.Z-vX.Y.Z.md"
        raise _invalid(msg)
    return ArchiveEntry(file, _digest(entry["sha256"], f"{where} ({file}): sha256"))


def _section(value: object, number: int) -> SectionBaseline:
    """Read one section entry."""
    where = f"section entry {number}"
    entry = _object(value, _SECTION_KEYS, where)
    version = _version(entry["version"], f"{where}: version")
    named = f"{where} ({version})"
    return SectionBaseline(version, _digest(entry["section_sha256"], f"{named}: section_sha256"),
                           _count(entry["commit_list_offset"], f"{named}: commit_list_offset"),
                           _count(entry["commit_list_lines"], f"{named}: commit_list_lines"),
                           _digest(entry["commit_list_sha256"], f"{named}: commit_list_sha256"))


def _document(content: bytes) -> _Object:
    """Read the bytes as one UTF-8 JSON object with the record's three keys."""
    try:
        text = content.decode()
    except UnicodeDecodeError as error:
        msg = f"not UTF-8 at byte {error.start + 1}"
        raise _invalid(msg) from error
    try:
        document = json.loads(text, object_pairs_hook=_pairs)
    except ChangelogError:
        raise
    except ValueError as error:
        msg = f"not valid JSON: {error}"
        raise _invalid(msg) from error
    return _object(document, _TOP, "the record")


def read_record(content: bytes | None) -> ProvenanceRecord:
    """Read the provenance record; a missing one proves nothing and reads as empty.

    Raises:
        ChangelogError: Status 2: bytes that are not UTF-8 JSON, another schema, a missing or extra key, a value of
            another type, a path outside the archive naming rule, or two entries for one path or version.
    """
    if content is None:
        return ProvenanceRecord()
    top = _document(content)
    schema = top["schema"]
    if type(schema) is not int or schema != SCHEMA:
        msg = f"schema {json.dumps(schema)} is unknown; this engine reads schema {SCHEMA}"
        raise _invalid(msg)
    archives = [_archive(value, number) for number, value in enumerate(_list(top["archives"], "archives"), 1)]
    sections = [_section(value, number) for number, value in enumerate(_list(top["sections"], "sections"), 1)]
    _refuse_repeats([entry.file for entry in archives] + [str(entry.version) for entry in sections])
    return ProvenanceRecord(tuple(sorted(archives, key=lambda entry: entry.file)),
                            tuple(sorted(sections, key=lambda entry: entry.version.key)))


def _refuse_repeats(names: Sequence[str]) -> None:
    """Refuse an archive path or a version listed twice."""
    twice = sorted(name for name, count in Counter(names).items() if count > 1)
    if twice:
        msg = f"{', '.join(twice)} listed more than once"
        raise _invalid(msg)


def list_candidates(root: Path, declared: Collection[str]) -> tuple[str, ...]:
    """List the undeclared files of `docs/` named like an archive, with one listing, sorted."""
    found = sorted(f"docs/{path.name}" for path in (root / "docs").glob(_CANDIDATES) if path.is_file())
    skipped = set(declared)
    return tuple(name for name in found if _ARCHIVE_FILE.fullmatch(name) is not None and name not in skipped)


def _changes(state: PathStatus) -> str:
    """Name the local changes of a tracked path: staged, unstaged, both, or none."""
    return {(True, True): "staged and unstaged", (True, False): "staged", (False, True): "unstaged"}.get(
        (state.staged, state.unstaged), "")


def _classify(file: str, content: bytes, entry: ArchiveEntry | None, state: PathStatus) -> Candidate:
    """Classify one candidate from the record, its Git state, then its normalized bytes."""
    if entry is None:
        return Candidate(file, content, Ownership.UNOWNED)
    if not state.tracked:
        return Candidate(file, content, Ownership.LOCAL_CHANGES, "untracked and ignored" if state.ignored else "untracked")
    changes = _changes(state)
    if changes:
        return Candidate(file, content, Ownership.LOCAL_CHANGES, f"{changes} changes")
    if normalized_sha256(content) != entry.sha256:
        return Candidate(file, content, Ownership.CHANGED_BY_COMMIT, "more than line endings")
    return Candidate(file, content, Ownership.SOURCE)


def classify_candidates(root: Path, record: ProvenanceRecord, git: StatusReader, *,
                        declared: Collection[str]) -> tuple[Candidate, ...]:
    """Classify every undeclared archive-named file of `docs/` with one status call, none without a candidate.

    Args:
        root: The project root, the repository root.
        record: The provenance record, empty when missing.
        git: The Git port answering `path_status`.
        declared: The files of the declared archives, never candidates.
    """
    files = list_candidates(root, declared)
    if not files:
        return ()
    states = git.path_status(files, cwd=root)
    listed = {entry.file: entry for entry in record.archives}
    return tuple(_classify(file, (root / file).read_bytes(), listed.get(file), states[file]) for file in files)


def _refusal(candidate: Candidate) -> str:
    """Explain why the engine may not delete one listed archive, and the way out."""
    lead = f"{candidate.file}: {RECORD} lists it as an archive the engine wrote"
    if candidate.ownership is Ownership.CHANGED_BY_COMMIT:
        return (f"{lead}, but a commit changed it after the engine wrote it: its content differs from the recorded one "
                "by more than line endings; move its sections into their declared files by hand, then delete it")
    if candidate.detail.startswith("untracked"):
        return (f"{lead}, but Git does not track it ({candidate.detail}): the engine deletes only a tracked and clean "
                "archive; add and commit it, or move it out of docs/")
    return f"{lead}, but it has {candidate.detail} in Git: commit or restore them"


def check_candidates(candidates: Sequence[Candidate]) -> None:
    """Stop on every listed archive the engine may not delete: local changes, or changed by a commit.

    Raises:
        ChangelogError: Status 2, naming each such archive and why, in one failure.
    """
    stopping = {Ownership.LOCAL_CHANGES, Ownership.CHANGED_BY_COMMIT}
    problems = [_refusal(candidate) for candidate in candidates if candidate.ownership in stopping]
    if problems:
        raise ChangelogError("\n".join([f"{_KEEP}:", *(f"- {problem}" for problem in problems)]))


def _unowned(parsed: ParsedFile, placed: Mapping[VersionKey, str], releases: Collection[VersionKey]) -> list[str]:
    """Return the problems of one unowned file: a released section also placed, or alone holding a release."""
    problems: list[str] = []
    for section in parsed.sections:
        if section.kind is not SectionKind.RELEASED or section.key is None:
            continue
        version = VersionToken(*section.key)
        if section.key in placed:
            detail = (f"section {version} is also in {placed[section.key]}; {RECORD} does not list this file as an "
                      "archive the engine wrote, so the engine keeps both copies: delete one by hand")
            problems.append(located(parsed.path, section.line, detail))
        elif section.key in releases:
            detail = (f"this file holds the only copy of release {version}, which its declared destination lacks; the "
                      f"engine cannot prove it wrote this file, since {RECORD} does not list it: move the section by hand")
            problems.append(located(parsed.path, section.line, detail))
    return problems


def unowned_notices(files: Sequence[ParsedFile], placed: Mapping[VersionKey, str],
                    releases: Collection[VersionKey]) -> tuple[str, ...]:
    """Report each unowned archive-named file as kept, failing when it duplicates or alone holds a release.

    Args:
        files: The unowned candidates, parsed.
        placed: The file each released version is placed in by the planned set.
        releases: The versions of the eligible releases HEAD reaches.

    Raises:
        ChangelogError: Status 2, naming each section also placed elsewhere or alone holding an eligible release.
    """
    problems = [problem for parsed in files for problem in _unowned(parsed, placed, releases)]
    if problems:
        raise ChangelogError("\n".join(problems))
    return tuple(f"{parsed.path} is kept: {RECORD} does not list it as an archive the engine wrote, so the engine "
                 "neither reads nor deletes it" for parsed in files)


# eof
