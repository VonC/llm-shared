"""Delete the engine files a person or a caller was shown: the `cleanup` command, and the offer `post` makes.

Step 13 of v0.14.0 build-release-lifecycle (design section "Engine files in the
artifact home and their confirmed cleanup"; decisions Q04, Q11, Q24 and Q28).
In a console the command lists, asks, then deletes. Another caller binds a
listing to a handle of its own with `--listing`, and accepts or discards exactly
that listing later. A handle serves once per checkout, ever: under the operation
lock it goes into the registry of consumed handles before the first deletion, so
a second acceptance finds nothing to accept.

`Cleaner.delete` believes nothing the listing says about the present. It scans
again under the lock, and each file must still have its size and SHA-256. The
files of a transaction go in this order: handoff, tag message, evidence, record.
A manifest and a record prove who owns the files beside them, so each one goes
only when a new listing shows it alone in its directory. The first discrepancy
ends the deletion of that transaction, whose record then still proves it
finished; the others go on.

A directory is removed only when it is empty, never with what it holds. A file
someone adds at the last moment therefore stays, and its directory counts as
pending from then on.

Just before a record goes, the evidence manifests at the top of the home are read
again, those of other transactions included: a directory replaced since the scan
may now name this one. A manifest that became unreadable keeps the record too.
"""

from __future__ import annotations

import contextlib
import json
import sys
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, cast

from tools.release_workflow import inputs
from tools.release_workflow.artifacts import PreparedArtifacts, prepare_artifacts
from tools.release_workflow.lifecycle.admission import take_lock
from tools.release_workflow.lifecycle.handoff import handoff_name
from tools.release_workflow.lifecycle.inventory import (
    EmptyDirectory,
    ListedFile,
    ListedTransaction,
    Listing,
    listable,
    settled,
    total,
    transaction_files,
)
from tools.release_workflow.lifecycle.pending import scan
from tools.release_workflow.lifecycle.record_codec import from_plain, to_plain
from tools.release_workflow.lifecycle.transaction import PRODUCTION, RECORD_NAME
from tools.release_workflow.lock_records import decode_object
from tools.release_workflow.managed_evidence import (
    MANIFEST_NAME,
    evidence_among,
    remove_managed,
)
from tools.release_workflow.managed_files import (
    authorize_write,
    create_bytes,
    replace_bytes,
)
from tools.release_workflow.operation_lock import (
    LockState,
    OperationLockError,
    inspect_lock,
)
from tools.release_workflow.results import OperationResult

if TYPE_CHECKING:
    from collections.abc import Callable, Generator, Mapping
    from datetime import datetime
    from pathlib import Path

    from tools.release_workflow.artifacts import ArtifactDeclaration
    from tools.release_workflow.invocation import InvocationContext, InvocationRequest
    from tools.release_workflow.lifecycle.pending import KnownTransaction
    from tools.release_workflow.managed_evidence import EvidenceEntry
    from tools.release_workflow.managed_files import ManagedTarget
    from tools.release_workflow.windows_process import ProcessIdentity, ProcessState

# A handle has at least eight characters, so no listing record can take the name of the registry.
REGISTRY_NAME = "a.release-cleanup.handles.json"
_SCHEMA = 1
_FAILED = 1
_FAILURES = (ValueError, OSError)


def listing_name(handle: str) -> str:
    """Name the record of a live listing in the artifact home."""
    return f"a.release-cleanup.{handle}.json"


class HandleError(ValueError):
    """A handle that names no listing to accept, or that can bind none: status 1."""

    exit_code = 1


class StoppedError(ValueError):
    """What was shown is not what is there now, so it stays."""


def _show(text: str) -> None:
    """Print the listing at once, before the question about it."""
    sys.stdout.write(text)
    sys.stdout.flush()


@dataclass(frozen=True)
class CleanupPorts:
    """The boundaries of a cleanup, with their production defaults."""

    probe: Callable[[ProcessIdentity], ProcessState] = PRODUCTION.probe
    confirm: Callable[[str], bool] = inputs.confirm
    remove: Callable[[ManagedTarget], None] = remove_managed
    clock: Callable[[], datetime] = PRODUCTION.clock
    show: Callable[[str], None] = _show


@dataclass
class Deletion:
    """What one accepted listing deleted, and what it had to leave."""

    files: int = 0
    size: int = 0
    empties: int = 0
    stops: list[str] = field(default_factory=list[str])

    def describe(self) -> tuple[str, ...]:
        """Count what was deleted, then name each stop."""
        return (f"deleted {total(self.files, self.size, self.empties)}", *self.stops)


@dataclass(frozen=True)
class _Registry:
    """The consumed handles of one checkout, each with the time it was consumed."""

    schema: int
    handles: Mapping[str, str]


@dataclass(frozen=True)
class _LiveListing:
    """A listing one handle is bound to, until it is accepted or discarded."""

    schema: int
    handle: str
    created: str
    listing: Listing


def _encoded(record: _Registry | _LiveListing) -> bytes:
    """Write a coordination file of this module."""
    return (json.dumps(to_plain(record), indent=2) + "\n").encode("ascii")


def _decoded[T: (_Registry, _LiveListing)](kind: type[T], content: bytes) -> T:
    """Read a coordination file strictly, in the one schema this tooling writes."""
    label = "cleanup record"
    record = cast("T", from_plain(kind, decode_object(content, label=label), label))
    if record.schema != _SCHEMA:
        msg = f"it has schema {record.schema}, and this tooling reads schema {_SCHEMA} only"
        raise ValueError(msg)
    return record


@dataclass(frozen=True)
class Handles:
    """The live listings and the consumed handles of one checkout, for a caller that holds the operation lock."""

    prepared: PreparedArtifacts
    clock: Callable[[], datetime]

    def _target(self, name: str) -> ManagedTarget:
        """Authorize one coordination file."""
        return authorize_write(self.prepared.project, self.prepared.home / name)

    def _consumed(self) -> Mapping[str, str]:
        """Return the time each handle was consumed; a registry that cannot be read proves no handle unused."""
        path = self._target(REGISTRY_NAME).path
        try:
            return _decoded(_Registry, path.read_bytes()).handles
        except FileNotFoundError:
            return {}
        except (ValueError, TypeError) as exc:
            msg = f"{path} cannot be read, so no handle can be proved unused: {exc}"
            raise HandleError(msg) from exc

    def bind(self, handle: str, listing: Listing) -> None:
        """Remember a listing under a handle nobody used.

        Raises:
            HandleError: The handle is bound, live or consumed; nothing was remembered.
        """
        target = self._target(listing_name(handle))
        if handle in self._consumed() or target.path.exists():
            msg = f"the handle {handle} already named a listing, and a handle serves once: choose another one"
            raise HandleError(msg)
        create_bytes(target, _encoded(_LiveListing(_SCHEMA, handle, self._now(), replace(listing, kept=()))))

    def _now(self) -> str:
        """Return the local time with its offset, to the second."""
        return self.clock().isoformat(timespec="seconds")

    def live(self, handle: str) -> bytes:
        """Return the record of a listing that is neither accepted nor discarded.

        Raises:
            HandleError: There is none.
        """
        if handle in self._consumed():
            msg = f"the listing of the handle {handle} was already accepted or discarded"
            raise HandleError(msg)
        try:
            return self._target(listing_name(handle)).path.read_bytes()
        except FileNotFoundError as exc:
            msg = f"the handle {handle} has no listing"
            raise HandleError(msg) from exc

    def consume(self, handle: str) -> None:
        """Record the handle as used, forever, then drop its listing."""
        replace_bytes(self._target(REGISTRY_NAME), _encoded(_Registry(_SCHEMA, {**self._consumed(), handle: self._now()})))
        self._target(listing_name(handle)).revalidate().unlink()


def _listing(content: bytes, handle: str) -> Listing:
    """Read the listing of a live record, which must be the one of this handle.

    Raises:
        HandleError: The record cannot be trusted; it can still be discarded.
    """
    try:
        live = _decoded(_LiveListing, content)
    except (ValueError, TypeError) as exc:
        msg = f"the listing of the handle {handle} cannot be read, so it can only be discarded: {exc}"
        raise HandleError(msg) from exc
    if live.handle != handle:
        msg = f"the listing of the handle {handle} is the one of another handle, so it can only be discarded"
        raise HandleError(msg)
    return live.listing


@dataclass(frozen=True)
class Cleaner:
    """The engine files of one artifact home: what can be deleted, and the deletion of what was shown."""

    declaration: ArtifactDeclaration
    ports: CleanupPorts = CleanupPorts()

    @property
    def home(self) -> Path:
        """Return the artifact home."""
        return self.declaration.home

    @property
    def prepared(self) -> PreparedArtifacts:
        """Return the home as one that exists already."""
        return PreparedArtifacts(self.declaration.project, self.declaration.destination)

    def listing(self, consumed: str | None = None) -> Listing:
        """List what can be deleted now; `consumed` limits it to the transaction `post` just finished."""
        return listable(scan(self.declaration, probe=self.ports.probe), probe=self.ports.probe, consumed=consumed)

    @contextlib.contextmanager
    def held(self) -> Generator[None]:
        """Hold the operation lock, which excludes every writer of the engine.

        Raises:
            TransitionError: The lock is kept for a pending release (2) or held by another operation (1).
        """
        lock = take_lock(self.prepared, self.ports.probe)
        try:
            yield
        finally:
            # A lock that cannot be released belongs to a process about to end, which the next operation proves dead.
            with contextlib.suppress(OperationLockError):
                lock.release()

    def delete(self, listing: Listing, consumed: str | None = None) -> Deletion:
        """Delete what was shown and is still the same, under the lock the caller holds."""
        state = scan(self.declaration, probe=self.ports.probe)
        now = settled(state, probe=self.ports.probe, consumed=consumed)
        unread = frozenset(finding.path for orphan in state.orphans for finding in orphan.findings)
        done = Deletion()
        for listed in listing.transactions:
            try:
                self._transaction(listed, now.transactions.get(listed.identifier), unread, done)
            except _FAILURES as exc:
                done.stops.append(f"the deletion of {listed.identifier} stopped, and its record stays: {exc}")
        builds = frozenset(path.name for path in now.builds)
        for item in listing.builds:
            with self._skipping(item.name, done):
                self._require(item.name in builds, "it is gone, or its build may still run")
                self._file(item, done)
        empties = frozenset(path.name for path in now.empties)
        for directory in listing.empties:
            with self._skipping(directory.name, done):
                self._empty(directory, empties, done)
        return done

    @contextlib.contextmanager
    def _skipping(self, name: str, done: Deletion) -> Generator[None]:
        """Name one entry that stays, and go on with the next."""
        try:
            yield
        except _FAILURES as exc:
            done.stops.append(f"{self.home / name} stays: {exc}")

    @staticmethod
    def _require(condition: bool, reason: str) -> None:  # noqa: FBT001 - reads as an assertion that ends one deletion
        """Stop when what was shown no longer holds."""
        if not condition:
            raise StoppedError(reason)

    def _remove(self, path: Path) -> None:
        """Remove one file, or one empty directory; a link is never followed."""
        target = authorize_write(self.declaration.project, path)
        self._require(target.path == path, f"{path} leads to {target.path}")
        self.ports.remove(target)

    def _file(self, item: ListedFile, done: Deletion) -> None:
        """Delete one file that is still exactly the one shown."""
        path = self.home / item.name
        self._require(ListedFile.read(self.home, path) == item, f"{item.name} changed since it was listed")
        self._remove(path)
        done.files += 1
        done.size += item.size

    def _alone(self, path: Path) -> None:
        """Require that a file proving who owns its directory is the only entry left there."""
        others = [child.name for child in path.parent.iterdir() if child != path]
        self._require(not others, f"{path.parent} also holds {', '.join(others)}, so {path.name} stays with it")

    def _transaction(self, listed: ListedTransaction, known: KnownTransaction | None, unread: frozenset[Path], done: Deletion) -> None:
        """Delete the files of one transaction in their order, its record last."""
        if known is None:
            msg = "it is no longer finished, or its build may still run"
            raise StoppedError(msg)
        shown = {item.name: item for item in listed.files}
        paths = transaction_files(known)
        different = shown.keys() ^ {path.relative_to(self.home).as_posix() for path in paths}
        self._require(not different, f"not the files that were listed: {', '.join(different)}")
        for path in paths:
            proof = path.name in (MANIFEST_NAME, RECORD_NAME)
            if proof:
                self._alone(path)
            if path.name == RECORD_NAME:
                self._unclaimed(known.identifier, unread)
            self._file(shown[path.relative_to(self.home).as_posix()], done)
            if path.name == MANIFEST_NAME:
                self._remove(path.parent)
        with self._skipping(known.directory.name, done):
            self._remove(known.directory)

    def _unclaimed(self, identifier: str, unread: frozenset[Path]) -> None:
        """Require that nothing at the top of the home still names a transaction about to lose its record.

        Every manifest is read as it is now: who owned a directory when the scan ran proves nothing
        any more. `unread` holds what the scan could not explain; it is pending already.
        """
        entries = evidence_among(self.home.iterdir())
        doubtful = [str(entry.path) for entry in entries if entry.path not in unread and _hides_its_owner(entry)]
        self._require(not doubtful, f"{', '.join(doubtful)} has a manifest that can no longer be read, and may name it")
        claiming = [str(entry.path) for entry in entries if entry.owner == identifier]
        handoff = self.home / handoff_name(identifier)
        if handoff.exists():
            claiming.append(str(handoff))
        self._require(not claiming, f"{', '.join(claiming)} appeared and names it")

    def _empty(self, listed: EmptyDirectory, empties: frozenset[str], done: Deletion) -> None:
        """Remove one directory that is still the same one, empty, and claimed by nothing."""
        path = self.home / listed.name
        self._require(listed.name in empties, "it is gone, holds files or belongs to something pending")
        self._require(EmptyDirectory.read(path) == listed, "another directory took its name since it was listed")
        self._remove(path)
        done.empties += 1


def _hides_its_owner(entry: EvidenceEntry) -> bool:
    """Tell whether a directory may hold a manifest nobody can read; one without a manifest names nobody."""
    return entry.manifest is None and (entry.held is None or MANIFEST_NAME in entry.held)


def offer(cleaner: Cleaner, identifier: str, *, interactive: bool) -> tuple[str, ...]:
    """End a validated release: in a console, offer to delete its files; otherwise only list them.

    The release is complete whatever happens here, so a failure is a warning.
    """
    try:
        listing = cleaner.listing(identifier)
        if listing.empty:
            return listing.kept
        lines = listing.describe(cleaner.home)
        if not interactive:
            return ("the release left these engine files; cleanup can delete them once its build has ended:", *lines)
        question = "\n".join((f"The release {identifier} is validated. It left these engine files:", *lines, "Delete them?"))
        if not cleaner.ports.confirm(question):
            return ("its engine files stay; cleanup offers them again once its build has ended",)
        with cleaner.held():
            return cleaner.delete(listing, identifier).describe()
    except _FAILURES as exc:
        return (f"warning: the engine files of {identifier} stay: {exc}",)


def validate_cleanup(request: InvocationRequest) -> None:
    """Refuse an acceptance that is also a discard.

    Raises:
        ValueError: Both options are given.
    """
    if request.accept and request.discard:
        msg = "cleanup takes --accept or --discard, not both"
        raise ValueError(msg)


@dataclass(frozen=True)
class CleanupCommand:
    """The `cleanup` handler."""

    ports: CleanupPorts = CleanupPorts()

    def __call__(self, context: InvocationContext) -> OperationResult:
        """List, remember, accept or discard, as the options say."""
        cleaner, request = Cleaner(context.artifacts, self.ports), context.request
        try:
            if request.listing is None:
                if request.accept or request.discard:
                    msg = "--accept and --discard need the --listing handle of the listing they are about"
                    raise HandleError(msg)
                return self._ask(context, cleaner)
            if request.accept or request.discard:
                return self._settle(cleaner, request.listing, discard=request.discard)
            return self._remember(context, cleaner, request.listing)
        except _FAILURES as exc:
            status: int = getattr(exc, "exit_code", _FAILED)
            return OperationResult(status, diagnostics=(f"nothing was deleted: {exc}",))

    def _ask(self, context: InvocationContext, cleaner: Cleaner) -> OperationResult:
        """List, and in a console ask, then delete exactly what was shown."""
        listing = cleaner.listing()
        text = _text(listing, cleaner.home)
        if listing.empty:
            return OperationResult(data=text, diagnostics=listing.kept)
        # The lock of a pending release would refuse the deletion after the answer, so there is no question then.
        waiting = inspect_lock(cleaner.prepared).state is LockState.RETAINED
        if context.non_interactive or waiting:
            why = ("an unfinished release or snapshot keeps the operation lock" if waiting else
                   "without a console, only --listing <handle>, then --listing <handle> --accept, deletes files")
            return OperationResult(data=text, diagnostics=(*listing.kept, f"nothing was deleted: {why}"))
        self.ports.show(text)
        if not self.ports.confirm("Delete these files?"):
            return OperationResult(diagnostics=(*listing.kept, "nothing was deleted"))
        with cleaner.held():
            return _deleted(cleaner.delete(listing), listing.kept)

    def _remember(self, context: InvocationContext, cleaner: Cleaner, handle: str) -> OperationResult:
        """Bind what can be deleted now to a handle nobody used."""
        prepared = prepare_artifacts(context.artifacts, context.git)
        with cleaner.held():
            listing = cleaner.listing()
            Handles(prepared, self.ports.clock).bind(handle, listing)
        return OperationResult(data=_text(listing, cleaner.home), diagnostics=(*listing.kept, f"this listing is remembered as {handle}"))

    def _settle(self, cleaner: Cleaner, handle: str, *, discard: bool) -> OperationResult:
        """Accept or discard a live listing, whose handle is consumed before anything is deleted."""
        handles = Handles(cleaner.prepared, self.ports.clock)
        # Refused here, a call without a listing needs no lock and creates nothing.
        handles.live(handle)
        with cleaner.held():
            content = handles.live(handle)
            if discard:
                handles.consume(handle)
                return OperationResult(diagnostics=(f"the listing {handle} is discarded; nothing was deleted",))
            listing = _listing(content, handle)
            handles.consume(handle)
            return _deleted(cleaner.delete(listing))


def _text(listing: Listing, home: Path) -> str:
    """Return the listing as the command prints it."""
    return "".join(f"{line}\n" for line in listing.describe(home))


def _deleted(deletion: Deletion, kept: tuple[str, ...] = ()) -> OperationResult:
    """Report a deletion, which fails when anything shown had to stay."""
    ways = ("cleanup lists what remains and can still be deleted",) if deletion.stops else ()
    return OperationResult(_FAILED if deletion.stops else 0, diagnostics=(*kept, *deletion.describe(), *ways))


# eof
