"""Simulated objects, refs, index, status and remote tags behind the lifecycle's Git adapters, without a process.

Step 3 of v0.14.0 build-release-lifecycle, shared by Steps 4 to 14. The
simulated adapters are subclasses of the production ones that answer each
method from declared facts, as Git was seen to answer; they interpret no Git
argument. They extend the release history of `repository_simulation`: a written
commit, branch or tag also appears to the version and changelog readers.

- Object ids are digests of the object, so equal content has an equal id.
- The index is a real file, the entries as JSON, in the worktree's own Git
  directory. The production lock, comparison and rename run on it, so a killed
  or concurrent run is described by files, and a fresh context reads them.
- `status` compares the HEAD tree, that index and the files on disk, hashing a
  file through the declared clean filter of its path. Renames and unmerged
  paths are declared, not inferred.
- `fail` makes the next call of one operation raise, before or after its
  effect; `calls` lists every operation in order.

Step 4 adds the private tag namespaces: their refs appear to the tag reader
under their namespace, and `delete_all` is one all-or-nothing transaction. A
submodule is another simulated repository, declared by `add_submodule`.

Step 11 adds `commit_change`, which compares the stored trees of a commit and
its parent. Step 12 adds `switch`: HEAD follows another branch than `main`.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import TYPE_CHECKING, NoReturn

from tests.unit.tools.release_workflow.repository_simulation import RepositoryFacts
from tools.release_workflow.git import GitCommandError, TaggerDate, TagRecord
from tools.release_workflow.git_calls import checked_id
from tools.release_workflow.git_index import (
    IndexChange,
    IndexEntry,
    IndexUpdate,
    index_records,
)
from tools.release_workflow.git_objects import (
    GitObjects,
    RawTag,
    parse_tag,
    refuse_displaced,
    tag_body,
)
from tools.release_workflow.git_queries import (
    CommitChange,
    GitQueries,
    Identities,
    Identity,
    SigningReadiness,
    StatusRecord,
)
from tools.release_workflow.git_refs import (
    GitRefs,
    NoUpstreamError,
    RefRefusedError,
    TagFetchError,
    checked_ref,
)

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping, Sequence

    from tests.unit.tools.release_workflow.repository_simulation import (
        RepositoryObservations,
    )
    from tools.release_workflow.git_calls import PrivateIndex

FILE_MODE = "100644"
MAIN = "refs/heads/main"
_TAG_REF = re.compile(r"(refs/tags|refs/release-workflow/tooling-tags/[^/]+)/(.+)")
_BRANCHES = "refs/heads/"
_WIDTH = 40
_SUBMODULE = "160000"
_USER = Identity("Release User", "user@example.invalid")
_SAME, _CLEAN = ".", ".."
_UNCHANGED_SUBMODULE = "S..."


@dataclass(frozen=True)
class SimulatedCommit:
    """One stored commit: its tree, only parent, message, and whether it was signed."""

    tree: str
    parent: str | None
    message: str
    signed: bool = False


@dataclass
class WriteFacts:
    """Everything the simulated repository holds beyond the declared release history."""

    blobs: dict[str, bytes] = field(default_factory=dict[str, bytes])
    trees: dict[str, dict[str, IndexEntry]] = field(default_factory=dict[str, dict[str, IndexEntry]])
    commits: dict[str, SimulatedCommit] = field(default_factory=dict[str, SimulatedCommit])
    tags: dict[str, str] = field(default_factory=dict[str, str])
    refs: dict[str, str] = field(default_factory=dict[str, str])
    branch: str = MAIN
    detached: dict[Path, str] = field(default_factory=dict[Path, str])
    operations: dict[Path, str] = field(default_factory=dict[Path, str])
    filters: dict[str, Callable[[bytes], bytes]] = field(default_factory=dict[str, "Callable[[bytes], bytes]"])
    submodules: dict[Path, WriteSimulation] = field(default_factory=dict[Path, "WriteSimulation"])
    ignored: set[str] = field(default_factory=set[str])
    declared_status: list[StatusRecord] = field(default_factory=list[StatusRecord])
    remote_tags: dict[str, dict[str, str]] = field(default_factory=dict[str, dict[str, str]])
    upstream: str | None = None
    identities: Identities = field(default_factory=lambda: Identities(_USER, _USER))
    signing: SigningReadiness = field(default_factory=lambda: SigningReadiness(required=False))
    tag_signing: str | None = None
    description: str = "v0.0.0-0-g0000000"
    failures: dict[str, tuple[BaseException, bool]] = field(default_factory=dict[str, tuple[BaseException, bool]])
    calls: list[tuple[str, ...]] = field(default_factory=list[tuple[str, ...]])

    def before(self, operation: str, *details: str) -> None:
        """Record one operation and raise its declared failure when that comes before the effect."""
        self.calls.append((operation, *details))
        declared = self.failures.get(operation)
        if declared is not None and not declared[1]:
            del self.failures[operation]
            raise declared[0]

    def after(self, operation: str) -> None:
        """Raise the declared failure of an operation whose effect is already in place."""
        declared = self.failures.pop(operation, None)
        if declared is not None:
            raise declared[0]


def object_id(kind: str, content: str | bytes) -> str:
    """Return the id of an object: a digest of its kind and content."""
    data = content.encode("utf-8") if isinstance(content, str) else content
    return hashlib.sha1(kind.encode() + b"\0" + data, usedforsecurity=False).hexdigest()


def _failed(command: str, status: int, reason: str) -> subprocess.CompletedProcess[str]:
    """Build the result of a refused Git command."""
    return subprocess.CompletedProcess([command], status, "", reason)


def _refuse(command: str, reason: str) -> NoReturn:
    """Fail as a command that names a missing object or one of another type."""
    raise GitCommandError(_failed(command, 128, f"fatal: {reason}"))


def _read_index(path: Path) -> dict[str, IndexEntry]:
    """Read the entries of a simulated index file, an absent one being empty."""
    if not path.exists():
        return {}
    return {name: IndexEntry(*entry) for name, entry in json.loads(path.read_text(encoding="utf-8")).items()}


def _write_index(path: Path, entries: Mapping[str, IndexEntry]) -> None:
    """Write the entries of a simulated index file."""
    records = {name: [entry.mode, entry.object_id, entry.stage] for name, entry in sorted(entries.items())}
    path.write_text(json.dumps(records), encoding="utf-8", newline="\n")


@dataclass(frozen=True)
class SimulatedObjects(GitObjects):
    """Store objects in memory; references to unknown ones fail as in Git."""

    facts: WriteFacts
    simulation: WriteSimulation

    def blob(self, path: str, content: bytes) -> str:
        """Store the bytes after the clean filter declared for the path."""
        self.facts.before("blob", path)
        blob = self.simulation.hashed(path, content)
        self.facts.after("blob")
        return blob

    def tree(self, base: str, entries: Mapping[str, IndexEntry | None]) -> str:
        """Store the base tree with the entries replaced or removed."""
        self.facts.before("tree", base)
        tree = dict(self.simulation.files_of(base))
        refuse_displaced(tree, entries)
        index_records(entries, width=_WIDTH)
        for path, entry in entries.items():
            if entry is None:
                tree.pop(path, None)
            else:
                tree[path] = entry
                if entry.mode != _SUBMODULE and entry.object_id not in self.facts.blobs:
                    _refuse("write-tree", f"invalid object {entry.mode} {entry.object_id} for '{path}'")
        stored = self.simulation.store_tree(tree)
        self.facts.after("tree")
        return stored

    def commit(self, tree: str, parent: str, message: str, *, sign: bool, interactive: bool) -> str:
        """Store a commit and declare it in the release history."""
        self.facts.before("commit", tree, parent, message, *(["signed"] if sign else []), *(["interactive"] if interactive else []))
        for name, known, kind in ((tree, self.facts.trees, "tree"), (parent, self.facts.commits, "commit")):
            if name not in known:
                _refuse("commit-tree", f"{name} is not a valid '{kind}' object")
        commit = self.simulation.store_commit(SimulatedCommit(tree, parent, message, sign))
        self.facts.after("commit")
        return commit

    def tag(self, target: str, name: str, tagger: str, message: str) -> str:
        """Store the exact tag body of a stored commit."""
        self.facts.before("tag", target, name)
        body = tag_body(target, name, tagger, message)
        if target not in self.facts.commits:
            _refuse("mktag", f"could not read tagged object '{target}'")
        tag = object_id("tag", body)
        self.facts.tags[tag] = body
        self.facts.after("tag")
        return tag

    def read_tag(self, object_id: str) -> RawTag:
        """Read a stored tag body through the production parser."""
        self.facts.before("read_tag", object_id)
        if object_id not in self.facts.tags:
            _refuse("cat-file", f"git cat-file {object_id}: bad file")
        return parse_tag(self.facts.tags[object_id])


@dataclass(frozen=True)
class SimulatedRefs(GitRefs):
    """Compare and swap refs held in memory, and fetch from declared remote tags."""

    facts: WriteFacts
    simulation: WriteSimulation

    def _swap(self, operation: str, ref: str, new: str | None, expected: str | None) -> None:
        """Write one ref when it holds the expected object and the new one is stored, or refuse with the reason Git gives."""
        self.facts.before(operation, ref, *(value for value in (new, expected) if value is not None))
        held = self.facts.refs.get(checked_ref(ref))
        if held != expected:
            reason = "reference already exists" if expected is None else (
                f"unable to resolve reference '{ref}'" if held is None else f"is at {held} but expected {expected}")
            raise RefRefusedError(_failed("update-ref", 1 if new is None else 128, f"cannot lock ref '{ref}': {reason}"), ref)
        if new is not None and not self.simulation.accepts(ref, new):
            raise RefRefusedError(_failed("update-ref", 128, f"trying to write ref '{ref}' with an unsuitable object {new}"), ref)
        self.simulation.point(ref, new)
        self.facts.after(operation)

    def create(self, ref: str, new: str) -> None:
        """Create an absent ref."""
        self._swap("create", ref, checked_id(new), None)

    def move(self, ref: str, new: str, expected: str) -> None:
        """Move a ref from its expected object."""
        self._swap("move", ref, checked_id(new), checked_id(expected))

    def delete(self, ref: str, expected: str) -> None:
        """Delete a ref holding its expected object."""
        self._swap("delete", ref, None, checked_id(expected))

    def delete_all(self, expected: Mapping[str, str]) -> None:
        """Delete every ref, or none when one of them does not hold its expected object."""
        self.facts.before("delete_all", *expected)
        for ref, held in expected.items():
            if self.facts.refs.get(ref) != held:
                raise RefRefusedError(_failed("update-ref", 128, f"cannot lock ref '{ref}'"), ref)
        for ref in expected:
            self.simulation.point(ref, None)
        self.facts.after("delete_all")

    def under(self, prefix: str) -> dict[str, str]:
        """List the refs at or below a prefix."""
        self.facts.before("under", prefix)
        return {name: held for name, held in sorted(self.facts.refs.items()) if name == prefix or name.startswith(f"{prefix}/")}

    def upstream_of_main(self) -> str:
        """Return the declared upstream, or refuse."""
        self.facts.before("upstream_of_main")
        if self.facts.upstream not in self.facts.remote_tags:
            message = f"the branch `main` follows {self.facts.upstream!r}, which is not a configured remote"
            raise NoUpstreamError(message)
        return self.facts.upstream or ""

    def fetch_tags(self, remote: str, destination: str) -> None:
        """Add every remote tag the destination lacks, then fail when one of them would replace another object."""
        self.facts.before("fetch_tags", remote, destination)
        prefix = checked_ref(destination.removesuffix("/*"))
        rejected: list[str] = []
        for name, target in self.facts.remote_tags[remote].items():
            held = self.facts.refs.get(f"{prefix}/{name}")
            if held is None:
                self.simulation.point(f"{prefix}/{name}", target)
            elif held != target:
                rejected.append(name)
        if rejected:
            raise TagFetchError(_failed("fetch", 1, f"[rejected] {', '.join(rejected)} (would clobber existing tag)"))
        self.facts.after("fetch_tags")


@dataclass(frozen=True)
class SimulatedIndexUpdate(IndexUpdate):
    """Run the production lock, comparison and rename on the simulated index file."""

    facts: WriteFacts
    simulation: WriteSimulation

    def _read(self, private: PrivateIndex) -> dict[str, IndexEntry]:
        """Read the private copy of the simulated index."""
        return _read_index(private.path)

    def _write(self, private: PrivateIndex, entries: Mapping[str, IndexEntry | None], width: int) -> None:
        """Change the private copy, refusing what Git would refuse."""
        index_records(entries, width=width)
        current = _read_index(private.path)
        merged = {**current, **entries}
        _write_index(private.path, {path: entry for path, entry in merged.items() if entry is not None})

    def apply(self, changes: Sequence[IndexChange]) -> None:
        """Replace the entries, then show the new names to the readers of the declared index."""
        self.facts.before("index", *(change.path for change in changes))
        super().apply(changes)
        self.simulation.publish_names(self.cwd)
        self.facts.after("index")


@dataclass(frozen=True)
class SimulatedQueries(GitQueries):
    """Answer the read-only questions from facts, the index file and the files on disk."""

    facts: WriteFacts
    simulation: WriteSimulation

    def status(self) -> tuple[StatusRecord, ...]:
        """Compare the HEAD tree, the index and the disk, tracked paths first, then the untracked ones."""
        self.facts.before("status")
        head, index = self.simulation.head_files(self.cwd), self.simulation.index(self.cwd)
        disk = self.simulation.disk_files(self.cwd)
        declared = {record.path for record in self.facts.declared_status}
        flags = {path: self._submodule_flags(path, entry) for path, entry in index.items() if entry.mode == _SUBMODULE}
        compared = [StatusRecord(path, _change(head.get(path), index.get(path)) + self._worktree_change(path, index.get(path), disk, flags),
                                 index.get(path), submodule=flags.get(path))
                    for path in sorted((head.keys() | index.keys()) - declared)]
        untracked = [path for path in sorted(disk.keys() - index.keys() - declared) if not self.simulation.ignores(path)]
        return (*self.facts.declared_status, *(record for record in compared if record.code != _CLEAN),
                *(StatusRecord(path, "??") for path in untracked))

    def _submodule_flags(self, path: str, entry: IndexEntry) -> str:
        """Tell what differs in a submodule, which is unchanged when it is not checked out."""
        inside = self.submodule(path)
        if inside is None:
            return _UNCHANGED_SUBMODULE
        records = inside.status()
        states = (("C", inside.git.head_commit(cwd=inside.cwd) != entry.object_id), ("M", any(not record.untracked for record in records)),
                  ("U", any(record.untracked for record in records)))
        return "S" + "".join(letter if differs else _SAME for letter, differs in states)

    def submodule(self, path: str) -> GitQueries | None:
        """Return the queries of a declared submodule."""
        inside = self.facts.submodules.get(self.cwd / path)
        return None if inside is None else inside.queries(self.cwd / path)

    def _worktree_change(self, path: str, entry: IndexEntry | None, disk: Mapping[str, Path], flags: Mapping[str, str]) -> str:
        """Compare the file on disk, once filtered, with its index entry; a submodule differs when one of its flags is set."""
        if entry is None:
            return _SAME
        if path in flags:
            return _SAME if flags[path] == _UNCHANGED_SUBMODULE else "M"
        if path not in disk:
            return "D"
        return _SAME if self.simulation.cleaned_id(path, disk[path].read_bytes()) == entry.object_id else "M"

    def symbolic_head(self) -> str | None:
        """Return the current branch, `main` unless switched, or `None` when this worktree was declared detached."""
        self.facts.before("symbolic_head")
        return None if self.cwd.resolve() in self.facts.detached else self.facts.branch

    def operation_in_progress(self) -> str | None:
        """Return the operation declared for this worktree."""
        self.facts.before("operation_in_progress")
        return self.facts.operations.get(self.cwd.resolve())

    def index_entries(self, paths: Sequence[str]) -> dict[str, IndexEntry | None]:
        """Read entries of the simulated index file."""
        self.facts.before("index_entries", *paths)
        entries = self.simulation.index(self.cwd)
        return {path: entries.get(path) for path in paths}

    def commit_change(self, commit: str) -> CommitChange:
        """Compare the tree of a stored commit with that of its parent."""
        self.facts.before("commit_change", commit)
        parent, after = self.facts.commits[commit].parent, self.simulation.files_of(commit)
        before = {} if parent is None else self.simulation.files_of(parent)
        return CommitChange(() if parent is None else (parent,), tuple(sorted(path for path in before.keys() | after.keys() if before.get(path) != after.get(path))))

    def content_ids(self, paths: Sequence[str]) -> dict[str, str]:
        """Return the filtered blob id of each file on disk, storing nothing."""
        self.facts.before("content_ids", *paths)
        return {path: self.simulation.cleaned_id(path, (self.cwd / path).read_bytes()) for path in paths}

    def identities(self) -> Identities:
        """Return the declared identities."""
        self.facts.before("identities")
        return self.facts.identities

    def signing_readiness(self) -> SigningReadiness:
        """Return the declared readiness."""
        self.facts.before("signing_readiness")
        return self.facts.signing

    def tag_signing_setting(self) -> str | None:
        """Return the declared setting."""
        self.facts.before("tag_signing_setting")
        return self.facts.tag_signing

    def describe(self) -> str:
        """Return the declared describe string."""
        self.facts.before("describe")
        return self.facts.description


def _change(before: IndexEntry | None, after: IndexEntry | None) -> str:
    """Return the porcelain letter of a difference between two entries."""
    if before == after:
        return _SAME
    if before is None:
        return "A"
    return "D" if after is None else "M"


@dataclass(frozen=True)
class WriteSimulation:
    """One simulated repository, its adapters for any of its worktrees, and its declared facts."""

    git: RepositoryObservations
    facts: WriteFacts = field(default_factory=WriteFacts)

    def objects(self, cwd: Path) -> SimulatedObjects:
        """Return the object adapter of a worktree."""
        return SimulatedObjects(self.git, cwd, self.facts, self)

    def refs(self, cwd: Path) -> SimulatedRefs:
        """Return the ref adapter of a worktree."""
        return SimulatedRefs(self.git, cwd, self.facts, self)

    def index_update(self, cwd: Path) -> SimulatedIndexUpdate:
        """Return the index writer of a worktree."""
        return SimulatedIndexUpdate(self.git, cwd, self.facts, self)

    def queries(self, cwd: Path) -> SimulatedQueries:
        """Return the query adapter of a worktree."""
        return SimulatedQueries(self.git, cwd, self.facts, self)

    def fail(self, operation: str, error: BaseException, *, applied: bool = False) -> None:
        """Make the next call of an operation raise, after its effect when `applied`."""
        self.facts.failures[operation] = (error, applied)

    def declare_commit(self, root: Path, files: Mapping[str, bytes], message: str = "work\n") -> str:
        """Commit exactly these files on `main`, with the index and the disk of the worktree equal to them."""
        entries = {path: IndexEntry(FILE_MODE, self.hashed(path, content)) for path, content in files.items()}
        commit = self.store_commit(SimulatedCommit(self.store_tree(entries), self.facts.refs.get(MAIN), message))
        self.point(MAIN, commit)
        for path, content in files.items():
            (root / path).parent.mkdir(parents=True, exist_ok=True)
            (root / path).write_bytes(content)
        self.stage(root, entries)
        return commit

    def stage(self, root: Path, entries: Mapping[str, IndexEntry]) -> None:
        """Replace the whole index of a worktree."""
        _write_index(self._index_path(root), entries)
        self.publish_names(root)

    def add_submodule(self, root: Path, path: str, files: Mapping[str, bytes]) -> WriteSimulation:
        """Commit a submodule holding these files into the worktree, and return its own repository."""
        inside = WriteSimulation(replace(self.git, facts=RepositoryFacts()))
        folder = root / path
        (folder / ".git").mkdir(parents=True)
        inside.git.facts.indexes[folder.resolve()] = ()
        commit = inside.declare_commit(folder, files)
        self.facts.submodules[folder] = inside
        entries = {**self.index(root), path: IndexEntry(_SUBMODULE, commit)}
        self.point(MAIN, self.store_commit(SimulatedCommit(self.store_tree(entries), self.facts.refs.get(MAIN), "submodule\n")))
        self.stage(root, entries)
        return inside

    def detach(self, root: Path) -> None:
        """Detach HEAD of a worktree at the commit of `main`."""
        self.facts.detached[root.resolve()] = self.facts.refs[MAIN]

    def switch(self, branch: str) -> None:
        """Create a branch where HEAD is, and make it the current one."""
        head = self.facts.refs[self.facts.branch]
        self.facts.branch = branch
        self.point(branch, head)

    def _index_path(self, root: Path) -> Path:
        """Return the index file in the worktree's own Git directory."""
        return self.git.metadata(cwd=root)[1] / "index"

    def index(self, root: Path) -> dict[str, IndexEntry]:
        """Read the whole index of a worktree."""
        return _read_index(self._index_path(root))

    def publish_names(self, root: Path) -> None:
        """Show the indexed names to the readers of the declared index."""
        self.git.facts.indexes[root.resolve()] = tuple(self.index(root))

    def cleaned_id(self, path: str, content: bytes) -> str:
        """Return the blob id of a file's bytes after the clean filter of its path, storing nothing."""
        clean = self.facts.filters.get(path)
        return object_id("blob", content if clean is None else clean(content))

    def hashed(self, path: str, content: bytes) -> str:
        """Store the filtered bytes of a path and return their id."""
        clean = self.facts.filters.get(path)
        blob = self.cleaned_id(path, content)
        self.facts.blobs[blob] = content if clean is None else clean(content)
        return blob

    def store_tree(self, entries: Mapping[str, IndexEntry]) -> str:
        """Store a tree and return its id."""
        tree = object_id("tree", index_records(dict(sorted(entries.items())), width=_WIDTH))
        self.facts.trees[tree] = dict(entries)
        return tree

    def store_commit(self, commit: SimulatedCommit) -> str:
        """Store a commit and declare it in the release history."""
        name = object_id("commit", repr(commit))
        self.facts.commits[name] = commit
        self.git.facts.history.commit(name, *([] if commit.parent is None else [commit.parent]))
        return name

    def files_of(self, name: str) -> dict[str, IndexEntry]:
        """Return the files of a commit or a tree."""
        commit = self.facts.commits.get(name)
        tree = self.facts.trees.get(name if commit is None else commit.tree)
        if tree is None:
            _refuse("read-tree", f"failed to unpack tree object {name}")
        return tree

    def head_files(self, root: Path) -> dict[str, IndexEntry]:
        """Return the files of the commit a worktree's HEAD names, none when it is unborn."""
        head = self.facts.detached.get(root.resolve(), self.facts.refs.get(self.facts.branch))
        return {} if head is None else self.files_of(head)

    def ignores(self, path: str) -> bool:
        """Tell whether a path is declared ignored, itself or through a directory above it."""
        return any(path == name or path.startswith(f"{name}/") for name in self.facts.ignored)

    def disk_files(self, root: Path) -> dict[str, Path]:
        """Return the files of a worktree, leaving out Git's own data and nested repositories."""
        found: dict[str, Path] = {}
        for directory, folders, names in os.walk(root):
            here = root / directory
            folders[:] = [name for name in folders if name != ".git" and not (here / name / ".git").exists()]
            found.update({(here / name).relative_to(root).as_posix(): here / name for name in names if name != ".git"})
        return found

    def accepts(self, ref: str, target: str) -> bool:
        """Tell whether a ref may name an object: a branch takes a commit, another ref any stored object."""
        facts = self.facts
        return target in facts.commits or (
            not ref.startswith(_BRANCHES) and any(target in stored for stored in (facts.tags, facts.trees, facts.blobs)))

    def point(self, ref: str, target: str | None) -> None:
        """Set or delete a ref, and keep the declared release history equal to HEAD, `main` and the tags."""
        if target is None:
            del self.facts.refs[ref]
        else:
            self.facts.refs[ref] = target
        history = self.git.facts.history
        if ref == self.facts.branch:
            history.head = target
        if ref == MAIN:
            history.main = target
        elif (match := _TAG_REF.fullmatch(ref)) is not None:
            tags = history.namespace(match[1])
            tags[:] = [tag for tag in tags if tag.name != match[2]]
            if target is not None:
                tags.append(self._tag_record(match[2], target))

    def _tag_record(self, name: str, target: str) -> TagRecord:
        """Describe a tag ref as the readers see it: lightweight on a commit, annotated on a tag object."""
        body = self.facts.tags.get(target)
        if body is None:
            return TagRecord(name, "commit", target, None)
        tag = parse_tag(body)
        _, seconds, zone = tag.tagger.rsplit(" ", 2)
        offset = timedelta(hours=int(zone[1:3]), minutes=int(zone[3:]))
        moment = datetime.fromtimestamp(int(seconds), UTC)
        return TagRecord(name, "tag", tag.target, tag.message, TaggerDate(moment, -offset if zone[0] == "-" else offset), target)


# eof
