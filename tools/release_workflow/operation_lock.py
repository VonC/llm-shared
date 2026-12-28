"""Own one durable project operation through mutation, cleanup and handoffs.

Complete owner records are flushed before non-replacing Windows publication.
A short kernel mutex serializes every record transition, including stale-owner
recovery, so two recoverers cannot remove a newly published owner. Temporary
records never own the operation; unknown records and retained handoffs survive.

Step 1 of v0.14.0 version-sources adds `verify_held`: a lifecycle caller hands
its held lock to another service, which checks that this process holds it for
the declared project root and artifact home before any write.

Step 1 of v0.14.0 git-cliff-provisioning moves the strict owner-record
decoding into the shared `lock_records` module (plan decision Q02); the
private helpers below delegate to it with the `owner` label, so behavior and
messages are unchanged.

Step 2 of v0.14.0 build-release-lifecycle (design decisions Q08 and Q22): `retain`
accepts a capability its caller already saved, so a stop between saving it and
retaining cannot lose the lock. `inspect_lock` describes the record without
changing anything, and `remove_abandoned` deletes one exact retained record a
person confirmed, rechecked under the transition mutex. The record's paths,
mutex and strict reading live in `_LockFile`, which the three share.
"""

from __future__ import annotations

import json
import os
import secrets
from contextlib import contextmanager
from dataclasses import dataclass, field
from enum import Enum
from typing import TYPE_CHECKING

from tools.release_workflow.lock_records import (
    capability,
    decode_object,
    new_capability,
    positive_integer,
    text,
)
from tools.release_workflow.managed_files import (
    ManagedWriteError,
    authorize_write,
    replace_bytes,
    temporary_bytes,
)
from tools.release_workflow.windows_process import (
    ProcessIdentity,
    ProcessState,
    current_identity,
    process_state,
    transition_mutex,
)

if TYPE_CHECKING:
    from collections.abc import Callable, Generator
    from pathlib import Path

    from tools.release_workflow.artifacts import ArtifactDeclaration, PreparedArtifacts

_VERSION = 1
_NAME = "a.release-operation.lock"


class OperationLockError(ValueError):
    """A project operation cannot prove exclusive ownership or a safe transition."""


@dataclass(frozen=True)
class RetainedOwnership:
    """A private transfer capability, persisted only by the owning handoff domain.

    Item 5 must validate its handoff before using this capability. Possession
    permits exactly one transfer and is not a public recovery mechanism.
    """

    operation: str
    handoff: str
    secret: str


@dataclass(frozen=True)
class _Owner:
    """Strict version-one owner state; unknown shapes cannot prove abandonment."""

    process: ProcessIdentity
    operation: str
    handoff: str
    transfer_secret: str

    def encode(self) -> bytes:
        """Produce the complete record before creating any filesystem object."""
        return (json.dumps({
            "version": _VERSION, "pid": self.process.pid, "created": self.process.created,
            "operation": self.operation, "handoff": self.handoff, "transfer_secret": self.transfer_secret,
        }, ensure_ascii=True) + "\n").encode("utf-8")


def _record(content: bytes) -> dict[str, object]:
    """Decode an object without accepting arbitrary JSON values as lock records."""
    return decode_object(content, label="owner")


def _integer(record: dict[str, object], key: str) -> int:
    """Accept positive integers, rejecting booleans and numeric strings."""
    return positive_integer(record, key, label="owner")


def _text(record: dict[str, object], key: str) -> str:
    """Require an explicitly present string even when an empty value is allowed."""
    return text(record, key, label="owner")


def _owner(record: dict[str, object]) -> _Owner:
    """Validate all fields, including retained-state consistency and exact types."""
    version, pid, created = (_integer(record, key) for key in ("version", "pid", "created"))
    operation, handoff, secret = (_text(record, key) for key in ("operation", "handoff", "transfer_secret"))
    keys = {"version", "pid", "created", "operation", "handoff", "transfer_secret"}
    if version != _VERSION or record.keys() != keys or not operation or bool(handoff) != bool(secret):
        msg = "Unverifiable owner record"
        raise ValueError(msg)
    return _Owner(ProcessIdentity(pid, created), operation, handoff, secret)


class _LockFile:
    """The one lock record of a prepared project: its path, its transition mutex and its strict reading."""

    def __init__(self, artifacts: PreparedArtifacts) -> None:
        """Authorize the record and name the mutex from the project root's physical identity."""
        self._artifacts = artifacts
        self.target = authorize_write(artifacts.project, artifacts.home / _NAME)
        root = artifacts.project.root.stat()
        self._mutex = f"Global\\llm-shared-release-{root.st_dev:x}-{root.st_ino:x}"
        self._relative = self.target.path.relative_to(artifacts.project.root).as_posix()

    def error(self, detail: str, record: dict[str, object] | None = None) -> OperationLockError:
        """Expose recovery context without printing the private transfer secret."""
        fields = record or {}
        context = ", ".join(f"{key}={fields.get(key, 'unknown')!r}" for key in ("version", "pid", "created", "operation", "handoff"))
        return OperationLockError(f"{self._relative}: {detail}; {context}")

    @contextmanager
    def transition(self) -> Generator[None]:
        """Never read/check/remove outside serialization; recheck physical paths."""
        try:
            with transition_mutex(self._mutex):
                self._artifacts.destination.revalidate()
                self.target.revalidate()
                yield
        except (OSError, ManagedWriteError) as exc:
            raise self.error(str(exc)) from exc

    def read(self) -> _Owner | None:
        """Absence permits publication; all unreadable/invalid owners fail closed."""
        record: dict[str, object] = {}
        try:
            content = self.target.revalidate().read_bytes()
        except FileNotFoundError:
            return None
        try:
            record = _record(content)
            return _owner(record)
        except (ValueError, TypeError) as exc:
            msg = "unverifiable owner; deliberate recovery required"
            raise self.error(msg, record) from exc


class LockState(Enum):
    """What the lock record says, as an inspection found it."""

    ABSENT = "absent"
    HELD = "held by a process"
    RETAINED = "retained by a handoff"
    UNREADABLE = "unreadable"


@dataclass(frozen=True)
class LockView:
    """The lock record as one inspection read it; its bytes, which hold the private capability, stay out of its text."""

    artifacts: PreparedArtifacts
    path: Path
    state: LockState
    process: ProcessIdentity | None = None
    operation: str = ""
    handoff: str = ""
    content: bytes | None = field(default=None, repr=False)


class OperationLock:
    """One prepared-project lock with conservative recovery and owned cleanup."""

    def __init__(self, artifacts: PreparedArtifacts, *, probe: Callable[[ProcessIdentity], ProcessState] = process_state) -> None:
        """Retain paths and injected process interrogation without acquiring yet."""
        self._artifacts = artifacts
        self._file = _LockFile(artifacts)
        self._probe = probe
        self._held: _Owner | None = None

    def _require_owned(self) -> _Owner:
        """Reject stale handles, retained owners and a record replaced by others."""
        actual = self._file.read()
        if actual is None or self._held is None or actual != self._held or actual.handoff:
            msg = "operation is not owned by this handle"
            raise self._file.error(msg)
        return actual

    def verify_held(self, declaration: ArtifactDeclaration) -> PreparedArtifacts:
        """Prove this handle holds the lock, in this process, for the declared home.

        The check compares the held owner with the current process, the
        declared physical project root and the lock record derived from the
        declared artifact home, then rereads the record under the transition
        mutex. Acquisition, release, retention and transfer are unchanged.
        """
        if self._held is None:
            msg = "operation is not held by this handle"
            raise self._file.error(msg)
        if self._held.process != current_identity():
            msg = "lock owner is not the current process"
            raise self._file.error(msg)
        if declaration.project.root != self._artifacts.project.root:
            msg = f"lock belongs to another project root than {declaration.project.root}"
            raise self._file.error(msg)
        if declaration.home / _NAME != self._file.target.path:
            msg = f"lock record is not under the declared artifact home {declaration.home}"
            raise self._file.error(msg)
        with self._file.transition():
            self._require_owned()
        return self._artifacts

    def acquire(self) -> OperationLock:
        """Publish without replacing, recovering only a positively dead owner."""
        with self._file.transition():
            actual = self._file.read()
            if actual is not None:
                record = _record(actual.encode())
                if actual.handoff:
                    msg = "retained owner requires validated transfer or deliberate recovery"
                    raise self._file.error(msg, record)
                if self._probe(actual.process) is not ProcessState.DEAD:
                    msg = "live or unverifiable owner"
                    raise self._file.error(msg, record)
            owner = _Owner(current_identity(), secrets.token_hex(32), "", "")
            # Prepare before removing a proven dead record: failed payload IO
            # leaves its recovery evidence intact. The mutex covers both steps.
            with temporary_bytes(self._file.target, owner.encode()) as temporary:
                if actual is not None:
                    self._file.target.revalidate().unlink()
                os.rename(temporary, self._file.target.revalidate())  # noqa: PTH104 - Windows non-replacing publication
            self._held = owner
        return self

    def release(self) -> None:
        """Remove only this handle's current non-retained record after cleanup."""
        with self._file.transition():
            self._require_owned()
            self._file.target.revalidate().unlink()
            self._held = None

    def retain(self, handoff: str, *, secret: str | None = None) -> RetainedOwnership:
        """Persist operation ownership while the engine is absent during a build.

        Args:
            handoff: The identity of the handoff that will take the lock back.
            secret: A capability of `new_capability` the caller already saved;
                a fresh one is issued without it.
        """
        if not handoff:
            msg = "retention requires a handoff identity"
            raise self._file.error(msg)
        try:
            private = new_capability() if secret is None else capability(secret)
        except ValueError as exc:
            raise self._file.error(str(exc)) from exc
        with self._file.transition():
            actual = self._require_owned()
            proof = RetainedOwnership(actual.operation, handoff, private)
            owner = _Owner(actual.process, actual.operation, handoff, proof.secret)
            replace_bytes(self._file.target, owner.encode())
            self._held = None
            return proof

    def transfer(self, proof: RetainedOwnership) -> None:
        """Consume the exact retained capability and bind a fresh process owner."""
        with self._file.transition():
            actual = self._file.read()
            if actual is None or not actual.handoff or (
                actual.operation != proof.operation or actual.handoff != proof.handoff
                or not secrets.compare_digest(actual.transfer_secret.encode(), proof.secret.encode())
            ):
                msg = "retained ownership does not match the validated handoff"
                raise self._file.error(msg)
            owner = _Owner(current_identity(), actual.operation, "", "")
            replace_bytes(self._file.target, owner.encode())
            self._held = owner


def inspect_lock(prepared: PreparedArtifacts) -> LockView:
    """Describe the project's lock record without taking the mutex or changing anything.

    The record is only ever replaced whole, so one read gives one complete
    record. A record that cannot be read or decoded is `UNREADABLE`, never absent.
    """
    path = authorize_write(prepared.project, prepared.home / _NAME).path
    content: bytes | None = None
    try:
        content = path.read_bytes()
        owner = _owner(_record(content))
    except FileNotFoundError:
        return LockView(prepared, path, LockState.ABSENT)
    except (OSError, ValueError, TypeError):
        return LockView(prepared, path, LockState.UNREADABLE, content=content)
    state = LockState.RETAINED if owner.handoff else LockState.HELD
    return LockView(prepared, path, state, owner.process, owner.operation, owner.handoff, content)


def remove_abandoned(view: LockView, *, still_abandoned: Callable[[], bool]) -> None:
    """Delete the exact retained record of `view`, once a person confirmed that nothing will take it back.

    Under the transition mutex the record is inspected again and must be the one
    shown, at the same place and with the same bytes; a record reached through a
    link is refused, since the link's target would be deleted. `still_abandoned`
    then repeats the caller's own proof, such as the handoff's record still being
    missing. Anything else keeps the lock.
    """
    file = _LockFile(view.artifacts)
    if view.state is not LockState.RETAINED:
        msg = f"only a retained lock can be removed as abandoned; this one is {view.state.value}"
        raise file.error(msg)
    with file.transition():
        if inspect_lock(view.artifacts) != view:
            msg = "the lock record changed since it was shown; it stays in place"
            raise file.error(msg)
        if view.path != view.artifacts.home / _NAME or file.target.path != view.path:
            msg = "the lock record is a link to another file; both stay in place"
            raise file.error(msg)
        if not still_abandoned():
            msg = "the retained lock is no longer abandoned; it stays in place"
            raise file.error(msg)
        file.target.revalidate().unlink()


# eof
