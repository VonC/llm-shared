"""Recovery evidence of a managed-file transition, one directory prefix per domain.

Step 4 of v0.14.0 version-sources wrote this evidence for the version domain
in `version_evidence`. Step 2 of v0.14.0 changelog-management moves its format
and directory handling here (design decision Q23, implementation plan
decisions Q01 and Q02), so the version and changelog transitions share one
format. Before its first write, a transition writes a directory
`<prefix><timestamp>-<pid>` holding one copy of each existing file of its
write set and a manifest written last: owner (`standalone` or a lifecycle
transaction), target, state, creation time with offset, and each file's
root-relative path, SHA-256, existence, copy name and action. The prefix names
the domain (`EvidenceDomain`): `VERSION_DOMAIN` or `CHANGELOG_DOMAIN`. A file
entry carries an `action` member only for a created or a deleted file, so a
version manifest stays byte for byte what item 2 writes; an entry without it
is a replaced file.

Allocation creates the directory exclusively and takes the next `-2`, `-3`
suffix when the name is taken, up to a fixed number of attempts, never
entering an existing directory (item 2's plan decision Q17). Every write goes
through the managed replacement and every removal through a revalidated
managed target. The manifest decodes strictly, rejecting duplicate keys,
unknown or missing fields, wrong types, an action other than `create` or
`delete`, an action that contradicts the recorded existence or copy, and any
copy name other than `original.<n>`, so removing residue never follows a
recorded path out of its directory; removal also checks that each copy and the
manifest resolve directly inside it. The listing reads only the artifact
home, not recursively, once for every domain it is given, both by default
(design decision Q31), and classifies completed standalone residue (an empty
evidence directory, left by a failed cleanup, included), interrupted,
unreadable (a directory that cannot be read or listed included) and
lifecycle-owned evidence; an unreadable entry keeps the names of the files its
directory holds, or `None` when it cannot be listed.

Step 2 of v0.14.0 build-release-lifecycle: `content_digest` and `file_digest`
give the one form in which a recorded file, its copy and the file on disk are
compared, `None` standing for absence, and `EvidenceEntry.read_copy` reads a
retained copy from inside its directory. Step 6 splits `evidence_among` from the
listing, for the scan of pending transactions, which lists the home once.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from enum import StrEnum
from typing import TYPE_CHECKING, Protocol, cast

from tools.release_workflow.managed_files import ManagedWriteError, authorize_write

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable, Mapping, Sequence
    from datetime import datetime
    from pathlib import Path

    from tools.release_workflow.artifacts import ArtifactDeclaration, PreparedArtifacts
    from tools.release_workflow.managed_files import ManagedTarget
    from tools.release_workflow.paths import ProjectIdentity

    type Replace = Callable[[ManagedTarget, bytes], None]
    type Remove = Callable[[ManagedTarget], None]

MANIFEST_NAME = "manifest.json"
STANDALONE = "standalone"
ATTEMPT_LIMIT = 99
_VERSION = 1
_FIELDS = frozenset({"version", "owner", "target", "state", "created", "files"})
_FILE_FIELDS = frozenset({"path", "sha256", "exists", "copy"})
_ACTION = "action"
_COPY = re.compile(r"original\.[1-9][0-9]*")


@dataclass(frozen=True)
class EvidenceDomain:
    """A domain writing managed files: its name in diagnostics and the prefix of its evidence directories."""

    name: str
    prefix: str


VERSION_DOMAIN = EvidenceDomain("version", "a.version-transition.")
CHANGELOG_DOMAIN = EvidenceDomain("changelog", "a.changelog-transition.")
DOMAINS = (VERSION_DOMAIN, CHANGELOG_DOMAIN)


class EvidenceError(ValueError):
    """Evidence that cannot be allocated, written, marked or removed: status 1."""

    exit_code = 1


class EvidenceState(StrEnum):
    """Where a transition stood when it last wrote its manifest."""

    WRITING = "writing"
    COMPLETE = "complete"
    RESTORATION_INCOMPLETE = "restoration-incomplete"


class EvidenceKind(StrEnum):
    """How the next transition treats evidence it finds."""

    RESIDUE = "completed standalone residue"
    INTERRUPTED = "interrupted"
    UNREADABLE = "unreadable"
    LIFECYCLE = "lifecycle-owned"


class FileAction(StrEnum):
    """What a transition does to one path: create it, replace it or delete it."""

    CREATE = "create"
    REPLACE = "replace"
    DELETE = "delete"


class Captured(Protocol):
    """A file as a plan captured it: its path and its bytes, `None` when it was absent."""

    @property
    def path(self) -> Path:
        """Return the captured path."""
        ...

    @property
    def original(self) -> bytes | None:
        """Return the captured bytes, `None` for an absent file."""
        ...


@dataclass(frozen=True)
class Capture:
    """A plain captured file, for a write set whose evidence records exactly its own paths."""

    path: Path
    original: bytes | None


@dataclass(frozen=True)
class EvidenceFile:
    """One captured file: its root-relative path, digest, existence, copy name and planned action."""

    path: str
    sha256: str | None
    exists: bool
    copy: str | None
    action: FileAction = FileAction.REPLACE

    def record(self) -> dict[str, object]:
        """Return the JSON entry; the `action` member follows only for a created or a deleted file."""
        entry: dict[str, object] = {"path": self.path, "sha256": self.sha256, "exists": self.exists, "copy": self.copy}
        if self.action is not FileAction.REPLACE:
            entry[_ACTION] = str(self.action)
        return entry


@dataclass(frozen=True)
class EvidenceManifest:
    """The owner, target, state, creation time and captured files of one transition."""

    owner: str
    target: str
    state: EvidenceState
    created: str
    files: tuple[EvidenceFile, ...]

    @classmethod
    def of(cls, owner: str, target: str, created: datetime, files: tuple[EvidenceFile, ...]) -> EvidenceManifest:
        """Start a `writing` manifest created at a local time with its offset."""
        return cls(owner, target, EvidenceState.WRITING, created.isoformat(timespec="seconds"), files)

    def encode(self) -> bytes:
        """Return the indented UTF-8 JSON document."""
        document = {"version": _VERSION, "owner": self.owner, "target": self.target, "state": str(self.state),
                    "created": self.created, "files": [item.record() for item in self.files]}
        return (json.dumps(document, ensure_ascii=False, indent=2) + "\n").encode("utf-8")

    @classmethod
    def decode(cls, content: bytes) -> EvidenceManifest:
        """Read a manifest strictly; any defect is an unreadable manifest."""
        try:
            return _manifest(_object(json.loads(content, object_pairs_hook=_unique), _FIELDS))
        except (ValueError, TypeError) as exc:
            msg = f"unreadable evidence manifest: {exc}"
            raise ValueError(msg) from exc

    def with_state(self, state: EvidenceState) -> EvidenceManifest:
        """Return the same manifest in another state."""
        return EvidenceManifest(self.owner, self.target, state, self.created, self.files)


def _unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    """Reject a duplicated key instead of keeping its last value."""
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            msg = f"duplicate field {key}"
            raise ValueError(msg)
        result[key] = value
    return result


def _object(value: object, fields: frozenset[str]) -> dict[str, object]:
    """Require a JSON object with exactly these fields."""
    if not isinstance(value, dict) or frozenset(cast("dict[str, object]", value)) != fields:
        msg = f"expected exactly the fields {sorted(fields)}"
        raise TypeError(msg)
    return cast("dict[str, object]", value)


def _text(value: object) -> str:
    """Require a string."""
    if not isinstance(value, str):
        msg = f"expected text, found {value!r}"
        raise TypeError(msg)
    return value


def _optional_text(value: object) -> str | None:
    """Require a string or null."""
    return None if value is None else _text(value)


def _manifest(record: dict[str, object]) -> EvidenceManifest:
    """Require version 1, a nonempty owner, a known state and a list of file entries."""
    files, version, owner = record["files"], record["version"], _text(record["owner"])
    if type(version) is not int or version != _VERSION or not isinstance(files, list) or not owner:
        msg = "unsupported version, file list or owner"
        raise ValueError(msg)
    entries = tuple(_file(item) for item in cast("list[object]", files))
    return EvidenceManifest(owner, _text(record["target"]), EvidenceState(record["state"]), _text(record["created"]), entries)


def _copy(value: object) -> str | None:
    """Accept only a direct `original.<n>` copy name, never a path or the manifest's name."""
    copy = _optional_text(value)
    if copy is not None and _COPY.fullmatch(copy) is None:
        msg = f"unsafe copy name {copy!r}: expected original.<n>"
        raise ValueError(msg)
    return copy


def _action(record: dict[str, object]) -> FileAction:
    """Read the optional action: absent for a replaced file, otherwise exactly `create` or `delete`."""
    if _ACTION not in record:
        return FileAction.REPLACE
    value = record[_ACTION]
    if value not in (FileAction.CREATE.value, FileAction.DELETE.value):
        msg = f"unknown action {value!r}: expected create or delete"
        raise ValueError(msg)
    return FileAction(cast("str", value))


def _fields(value: object) -> frozenset[str]:
    """Return the fields a file entry must have: the four item 2 fields, plus `action` when the entry carries one."""
    present = isinstance(value, dict) and _ACTION in cast("dict[str, object]", value)
    return _FILE_FIELDS | {_ACTION} if present else _FILE_FIELDS


def _file(value: object) -> EvidenceFile:
    """Read one file entry, whose existence is a JSON boolean that its action must agree with."""
    record = _object(value, _fields(value))
    exists = record["exists"]
    if not isinstance(exists, bool):
        msg = f"expected a boolean existence, found {exists!r}"
        raise TypeError(msg)
    entry = EvidenceFile(_text(record["path"]), _optional_text(record["sha256"]), exists, _copy(record["copy"]), _action(record))
    created = entry.action is FileAction.CREATE and (entry.exists or entry.copy is not None)
    if created or (entry.action is FileAction.DELETE and (not entry.exists or entry.copy is None)):
        msg = f"{entry.path}: a {entry.action} contradicts its recorded existence or copy"
        raise ValueError(msg)
    return entry


def content_digest(content: bytes | None) -> str | None:
    """Return the SHA-256 of some bytes, `None` for an absent file."""
    return None if content is None else hashlib.sha256(content).hexdigest()


def file_digest(target: ManagedTarget) -> str | None:
    """Read an authorized file now and return its SHA-256, `None` when it is absent; any other failure is raised."""
    try:
        return content_digest(target.revalidate().read_bytes())
    except FileNotFoundError:
        return None


def evidence_files(root: Path, captures: Sequence[Captured], actions: Mapping[Path, FileAction] | None = None) -> tuple[EvidenceFile, ...]:
    """Describe each capture with its planned action, a replacement by default, numbering a copy for each file that exists."""
    files: list[EvidenceFile] = []
    copies = 0
    for capture in captures:
        copy = digest = None
        if capture.original is not None:
            copies += 1
            copy, digest = f"original.{copies}", hashlib.sha256(capture.original).hexdigest()
        action = FileAction.REPLACE if actions is None else actions.get(capture.path, FileAction.REPLACE)
        files.append(EvidenceFile(capture.path.relative_to(root).as_posix(), digest, capture.original is not None, copy, action))
    return tuple(files)


def remove_managed(target: ManagedTarget) -> None:
    """Remove one authorized file, if still present, or one empty authorized directory."""
    path = target.revalidate()
    if path.is_dir():
        path.rmdir()
    else:
        path.unlink(missing_ok=True)


def _inside(project: ProjectIdentity, directory: Path, name: str) -> ManagedTarget:
    """Authorize a name that must resolve directly inside the evidence directory."""
    target = authorize_write(project, directory / name)
    if target.path.parent != directory:
        msg = f"{name!r} resolves to {target.path}, outside the evidence directory"
        raise ManagedWriteError(msg)
    return target


def _remove_one(remove: Remove, authorize: Callable[[], ManagedTarget], residue: str) -> None:
    """Authorize and remove one evidence path, naming what remains when that fails."""
    try:
        remove(authorize())
    except (ManagedWriteError, OSError) as exc:
        msg = f"{residue} remains: {exc}"
        raise EvidenceError(msg) from exc


def _delete(target: ManagedTarget, copies: Sequence[str], remove: Remove) -> None:
    """Remove the copies, then the manifest, each inside the directory, then the directory itself."""
    project, directory = target.project, target.path
    for name in copies:
        _remove_one(remove, lambda name=name: _inside(project, directory, name), f"evidence directory {directory} with its copies and manifest")
    _remove_one(remove, lambda: _inside(project, directory, MANIFEST_NAME), f"evidence manifest {directory / MANIFEST_NAME}")
    _remove_one(remove, lambda: authorize_write(project, directory), f"empty evidence directory {directory}")


@dataclass(frozen=True)
class EvidenceDirectory:
    """Written evidence: its authorized directory and the manifest it holds."""

    target: ManagedTarget
    manifest: EvidenceManifest

    @property
    def path(self) -> Path:
        """Return the physical evidence directory."""
        return self.target.path

    def copy_path(self, relative: str) -> Path | None:
        """Return the retained copy of a root-relative source path, if it has one."""
        copy = next((item.copy for item in self.manifest.files if item.path == relative), None)
        return None if copy is None else self.path / copy

    def mark(self, state: EvidenceState, replace_file: Replace) -> EvidenceDirectory:
        """Replace the manifest atomically with one in the given state."""
        manifest = self.manifest.with_state(state)
        try:
            replace_file(authorize_write(self.target.project, self.path / MANIFEST_NAME), manifest.encode())
        except (ManagedWriteError, OSError) as exc:
            msg = f"cannot mark {self.path} {state}: {exc}"
            raise EvidenceError(msg) from exc
        return EvidenceDirectory(self.target, manifest)

    def delete(self, remove: Remove) -> None:
        """Remove the copies, then the manifest, then the directory."""
        _delete(self.target, [item.copy for item in self.manifest.files if item.copy is not None], remove)


@dataclass(frozen=True)
class EvidenceEntry:
    """Evidence found in the artifact home: its domain, its manifest when readable, else the names its directory holds."""

    path: Path
    domain: EvidenceDomain
    manifest: EvidenceManifest | None
    held: tuple[str, ...] | None = None

    @property
    def owner(self) -> str | None:
        """Return the recorded owner, or `None` when the manifest is unreadable."""
        return None if self.manifest is None else self.manifest.owner

    @property
    def kind(self) -> EvidenceKind:
        """Classify the evidence for the next transition; an empty directory is residue."""
        if self.manifest is None:
            return EvidenceKind.RESIDUE if self.held == () else EvidenceKind.UNREADABLE
        if self.manifest.owner != STANDALONE:
            return EvidenceKind.LIFECYCLE
        return EvidenceKind.RESIDUE if self.manifest.state is EvidenceState.COMPLETE else EvidenceKind.INTERRUPTED

    def read_copy(self, project: ProjectIdentity, name: str) -> bytes:
        """Read one retained copy, which must resolve directly inside this directory."""
        return _inside(project, authorize_write(project, self.path).path, name).path.read_bytes()

    def delete(self, project: ProjectIdentity, remove: Remove) -> None:
        """Remove this residue, whatever part of it a failed cleanup left."""
        copies = [] if self.manifest is None else [item.copy for item in self.manifest.files if item.copy is not None]
        _delete(authorize_write(project, self.path), copies, remove)


def allocate(prepared: PreparedArtifacts, now: datetime, pid: int, *, domain: EvidenceDomain, attempts: int = ATTEMPT_LIMIT) -> ManagedTarget:
    """Create a new evidence directory of the domain exclusively, taking the next free suffix."""
    base = f"{domain.prefix}{now.strftime('%Y%m%dT%H%M%S%z')}-{pid}"
    for attempt in range(1, attempts + 1):
        name = base if attempt == 1 else f"{base}-{attempt}"
        try:
            target = authorize_write(prepared.project, prepared.home / name)
            target.revalidate().mkdir(exist_ok=False)
        except FileExistsError:
            continue
        except (ManagedWriteError, OSError) as exc:
            msg = f"cannot create evidence directory {name}: {exc}"
            raise EvidenceError(msg) from exc
        target.revalidate()
        return target
    msg = f"no free evidence directory after {attempts} attempts from {prepared.home / base}"
    raise EvidenceError(msg)


def write_evidence(directory: ManagedTarget, manifest: EvidenceManifest, captures: Sequence[Captured], *,
                   replace: Replace, remove: Remove) -> EvidenceDirectory:
    """Write each original copy, then the manifest; remove the partial directory on failure."""
    written: list[str] = []
    try:
        for item, capture in zip(manifest.files, captures, strict=True):
            if item.copy is not None and capture.original is not None:
                replace(authorize_write(directory.project, directory.path / item.copy), capture.original)
                written.append(item.copy)
        replace(authorize_write(directory.project, directory.path / MANIFEST_NAME), manifest.encode())
    except (ManagedWriteError, OSError) as exc:
        cleanup = ""
        try:
            _delete(directory, written, remove)
        except EvidenceError as error:
            cleanup = f"; {error}"
        msg = f"cannot write evidence in {directory.path}: {exc}{cleanup}"
        raise EvidenceError(msg) from exc
    return EvidenceDirectory(directory, manifest)


def find_all_evidence(declaration: ArtifactDeclaration, *, domains: Sequence[EvidenceDomain] = DOMAINS) -> tuple[EvidenceEntry, ...]:
    """List the evidence directories of these domains in the artifact home, by name, reading each manifest once."""
    home = declaration.home
    if not home.is_dir():
        return ()
    return evidence_among(sorted(home.iterdir()), domains=domains)


def evidence_among(paths: Iterable[Path], *, domains: Sequence[EvidenceDomain] = DOMAINS) -> tuple[EvidenceEntry, ...]:
    """Read the evidence directories of these domains among paths the caller already listed."""
    entries: list[EvidenceEntry] = []
    for path in paths:
        domain = next((domain for domain in domains if path.name.startswith(domain.prefix)), None)
        if domain is not None and path.is_dir():
            entries.append(_entry(path, domain))
    return tuple(entries)


def _held(path: Path) -> tuple[str, ...] | None:
    """Return the names a directory holds in its listing order, no sort added, or `None` when it cannot be listed."""
    try:
        return tuple(child.name for child in path.iterdir())
    except OSError:
        return None


def _entry(path: Path, domain: EvidenceDomain) -> EvidenceEntry:
    """Read one directory's manifest; without one, keep the names the directory holds."""
    try:
        return EvidenceEntry(path, domain, EvidenceManifest.decode((path / MANIFEST_NAME).read_bytes()))
    except (OSError, ValueError):
        return EvidenceEntry(path, domain, None, _held(path))


# eof
