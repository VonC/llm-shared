"""The durable record of one release or snapshot transaction, and its strict JSON form.

Step 6 of v0.14.0 build-release-lifecycle (design decisions Q01, Q08, Q09 and
Q16). The dataclasses below are the schema: `encode` writes their fields and
`decode` accepts exactly those, with their types (`record_codec`). A change of a class used
here, the tooling fingerprint included, is therefore a change of schema, and
needs another `SCHEMA` number.

A record that breaks any rule is unverifiable, never absent. One written with a
newer schema is not interpreted at all: only its schema and the tooling that
wrote it are read, to name them. No message repeats a value of the document,
since the record holds the lock's private capability.

The record checks itself: its history follows the allowed changes of state, and
a state that needs a green gate result has one. `check_successor` compares two
versions of a record: what was captured before the first write never changes,
nor does a gate result, and an intent only moves forward.

Step 7 adds where a linked path leads and refuses an unknown domain. The schema
number stays 1: no command writes a record before Step 9.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field, replace
from datetime import datetime
from enum import StrEnum
from itertools import pairwise
from types import MappingProxyType
from typing import TYPE_CHECKING, Self, cast

from tools.release_workflow.invocation import INVOCATION_ID, TRANSACTION_ID
from tools.release_workflow.lifecycle.record_codec import (
    RecordError,
    from_plain,
    to_plain,
)
from tools.release_workflow.lock_records import capability as checked_capability
from tools.release_workflow.lock_records import decode_object
from tools.release_workflow.managed_evidence import DOMAINS

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

    from tools.release_workflow.git_index import IndexEntry
    from tools.release_workflow.lifecycle.tooling import ToolingFingerprint
    from tools.release_workflow.windows_process import ProcessIdentity

SCHEMA = 1
EVIDENCE_DOMAINS = MappingProxyType({domain.name: domain for domain in DOMAINS})
_SHA256 = re.compile(r"[0-9a-f]{64}")
_LABEL = "record"


class RecordSchemaError(RecordError):
    """A record written with a schema this tooling does not know."""


class RecordChangeError(ValueError):
    """A change the record of a transaction does not allow: status 2, nothing written."""

    exit_code = 2


class Kind(StrEnum):
    """What a transaction makes."""

    RELEASE = "release"
    SNAPSHOT = "snapshot"


class Outcome(StrEnum):
    """How a transaction ended, or where it stopped; a refusal before the first write, status 2, has no record."""

    VALIDATED = "validated"
    COMMITTED = "committed"
    RESTORED = "restored"
    INCOMPLETE = "incomplete"
    UNVALIDATED = "unvalidated"
    UNRESOLVED = "unresolved"

    @property
    def status(self) -> int:
        """Return the normalized status a command ends with."""
        return _STATUSES[self]


_STATUSES = {Outcome.VALIDATED: 0, Outcome.COMMITTED: 0, Outcome.RESTORED: 1, Outcome.UNVALIDATED: 1, Outcome.UNRESOLVED: 1,
             Outcome.INCOMPLETE: 3}


class State(StrEnum):
    """Where a transaction stands, written before the step it announces."""

    PREPARING = "preparing"
    AWAITING_GATE = "awaiting-gate"
    RESTORING = "restoring"
    RESTORATION_INCOMPLETE = "restoration-incomplete"
    FINALIZING = "finalizing"
    UNVALIDATED = "unvalidated"
    UNRESOLVED = "unresolved"
    RESTORED = "restored"
    VALIDATED = "validated"
    COMMITTED = "committed"

    @property
    def outcome(self) -> Outcome | None:
        """Return the outcome this state reports, `None` while work is under way."""
        return _OUTCOMES.get(self)

    @property
    def pending(self) -> bool:
        """Tell whether the transaction still blocks the project's writers."""
        return bool(CHANGES[self])


_OUTCOMES = {
    State.RESTORATION_INCOMPLETE: Outcome.INCOMPLETE, State.UNVALIDATED: Outcome.UNVALIDATED, State.UNRESOLVED: Outcome.UNRESOLVED,
    State.RESTORED: Outcome.RESTORED, State.VALIDATED: Outcome.VALIDATED, State.COMMITTED: Outcome.COMMITTED,
}
_ROLLBACK = frozenset({State.RESTORING, State.RESTORATION_INCOMPLETE})
_VALIDATION = frozenset({State.FINALIZING, State.UNVALIDATED, State.UNRESOLVED})
# A stopped state may be recorded again, by a retry that stops in the same place. A finished one has no way on.
CHANGES: Mapping[State, frozenset[State]] = MappingProxyType({
    State.PREPARING: _ROLLBACK | {State.AWAITING_GATE, State.COMMITTED},
    State.AWAITING_GATE: _ROLLBACK | _VALIDATION,
    State.RESTORING: frozenset({State.RESTORED, State.RESTORATION_INCOMPLETE}),
    State.RESTORATION_INCOMPLETE: _ROLLBACK,
    State.FINALIZING: _ROLLBACK | {State.VALIDATED, State.UNVALIDATED, State.UNRESOLVED},
    State.UNVALIDATED: _ROLLBACK | _VALIDATION | {State.VALIDATED},
    State.UNRESOLVED: _ROLLBACK | _VALIDATION | {State.VALIDATED},
    State.RESTORED: frozenset(), State.VALIDATED: frozenset(), State.COMMITTED: frozenset(),
})
_GREEN = _VALIDATION | {State.VALIDATED}
_RELEASE_ONLY = _GREEN | {State.AWAITING_GATE}


class IntentState(StrEnum):
    """How far one visible write went, in the order these states are recorded."""

    UNATTEMPTED = "unattempted"
    POSSIBLY_APPLIED = "possibly applied"
    APPLIED = "applied"
    PROVED_FAILED = "proved failed"


_INTENT_CHANGES: Mapping[IntentState, frozenset[IntentState]] = MappingProxyType({
    IntentState.UNATTEMPTED: frozenset({IntentState.POSSIBLY_APPLIED}),
    IntentState.POSSIBLY_APPLIED: frozenset({IntentState.APPLIED, IntentState.PROVED_FAILED}),
    IntentState.APPLIED: frozenset(), IntentState.PROVED_FAILED: frozenset(),
})


class IntentKind(StrEnum):
    """The writes another process could observe."""

    DOMAIN = "domain start"
    COMMIT = "commit object"
    BRANCH = "branch move"
    INDEX = "index entries"
    TAG = "tag creation"
    FINALIZATION = "finalization"
    RESTORE_TAG = "restore tag"
    RESTORE_BRANCH = "restore branch"
    RESTORE_FILE = "restore file"
    RESTORE_INDEX = "restore index entries"

    @property
    def repeatable(self) -> bool:
        """Tell a write a retry may plan again, a finalization or a restoration step, from one made once."""
        return self is IntentKind.FINALIZATION or self.value.startswith("restore ")


def check_digest(value: str | None, name: str) -> None:
    """Refuse a value that is not a SHA-256 in lowercase hexadecimal; `None` stands for absence."""
    if value is not None and _SHA256.fullmatch(value) is None:
        msg = f"{name} is not a SHA-256"
        raise ValueError(msg)


def check_time(value: str, name: str) -> None:
    """Refuse a time without its offset."""
    try:
        offset = datetime.fromisoformat(value).utcoffset()
    except ValueError:
        offset = None
    if offset is None:
        msg = f"{name} is not a local time with its offset"
        raise ValueError(msg)


@dataclass(frozen=True)
class Step:
    """One change of state with its time, and the outcome and normalized status it reports, if any."""

    state: State
    at: str
    outcome: Outcome | None = None
    status: int | None = None

    def __post_init__(self) -> None:
        """Refuse an outcome the state does not give."""
        check_time(self.at, "the time of a state")
        outcome = self.state.outcome
        if self.outcome != outcome or self.status != (None if outcome is None else outcome.status):
            msg = f"the outcome of the state {self.state} is not its own"
            raise ValueError(msg)

    @classmethod
    def to(cls, state: State, at: str) -> Self:
        """Enter a state, with the outcome it reports."""
        outcome = state.outcome
        return cls(state, at, outcome, None if outcome is None else outcome.status)


@dataclass(frozen=True)
class PathState:
    """One path's bytes and index entry; `sha256` is `None` when absent, `indexed` false while its entry is not built yet."""

    sha256: str | None
    index: IndexEntry | None
    indexed: bool = True

    def __post_init__(self) -> None:
        """Refuse an entry that is said not to be built."""
        check_digest(self.sha256, "a path's digest")
        if self.index is not None and not self.indexed:
            msg = "an index entry is given and said not to be built"
            raise ValueError(msg)


@dataclass(frozen=True)
class OwnedPath:
    """A path the transaction writes: its domain, what it held and what it will hold.

    `physical` is where its bytes go when a link of the project leads elsewhere, relative to the root like `path`.
    """

    path: str
    domain: str
    baseline: PathState
    planned: PathState
    physical: str | None = None

    def __post_init__(self) -> None:
        """Refuse a domain whose evidence nothing could find."""
        if self.domain not in EVIDENCE_DOMAINS:
            msg = "an owned path names an unknown domain"
            raise ValueError(msg)


@dataclass(frozen=True)
class KeptPath:
    """A difference that is not the transaction's own: its status, index entry, working digest and other side of a rename."""

    path: str
    code: str
    index: IndexEntry | None
    digest: str | None
    original: str | None = None


@dataclass(frozen=True)
class Original:
    """Where the project stood: its branch, its HEAD, and each spelling of the release tag, found absent."""

    branch: str
    head: str
    absent_tags: tuple[str, ...]


@dataclass(frozen=True)
class Target:
    """What the transaction makes; a snapshot has no tag and no date."""

    version: str
    tag: str | None
    date: str | None
    text_digest: str

    def __post_init__(self) -> None:
        """Refuse another form of digest."""
        check_digest(self.text_digest, "the digest of the title and notes")


@dataclass(frozen=True)
class EvidenceDirectoryName:
    """One evidence directory of the transaction, by domain and by its name in the artifact home."""

    domain: str
    name: str


@dataclass(frozen=True)
class Intent:
    """One visible write: its element, the value it expects there, the one it writes, and how far it went.

    `None` is an absent element. The values of index entries are those of the owned paths.
    """

    kind: IntentKind
    element: str
    expected: str | None = None
    intended: str | None = None
    state: IntentState = IntentState.UNATTEMPTED

    def same_write(self, other: Intent) -> bool:
        """Tell whether both describe one write, whatever its state."""
        return (self.kind, self.element, self.expected, self.intended) == (other.kind, other.element, other.expected, other.intended)


@dataclass(frozen=True)
class GateResult:
    """The first result of the project's gate: its raw status and when it was recorded."""

    raw: int
    at: str

    def __post_init__(self) -> None:
        """Refuse a time without its offset."""
        check_time(self.at, "the time of the gate result")


@dataclass(frozen=True)
class TransactionRecord:
    """Everything a later process needs to validate or undo one transaction.

    The fields up to `history` are captured before the first write. The private
    values stay out of the text of a record.
    """

    tooling: str
    transaction: str
    kind: Kind
    project: str
    home: str
    started: str
    invocation: str | None
    original: Original
    target: Target
    paths: tuple[OwnedPath, ...]
    kept: tuple[KeptPath, ...]
    fingerprint: ToolingFingerprint
    history: tuple[Step, ...]
    evidence: tuple[EvidenceDirectoryName, ...] = ()
    intents: tuple[Intent, ...] = ()
    gate_entry: tuple[KeptPath, ...] | None = None
    owner: ProcessIdentity | None = None
    token_digest: str | None = field(default=None, repr=False)
    capability: str | None = field(default=None, repr=False)
    gate: GateResult | None = None

    def __post_init__(self) -> None:
        """Refuse a record that contradicts itself."""
        _check_identity(self)
        _check_history(self)
        check_digest(self.token_digest, "the digest of the gate secret")
        if self.capability is not None:
            checked_capability(self.capability)
        if len({owned.path for owned in self.paths}) != len(self.paths):
            msg = "an owned path is listed twice"
            raise ValueError(msg)

    @property
    def state(self) -> State:
        """Return the state entered last."""
        return self.history[-1].state

    def intent(self, kind: IntentKind, element: str) -> Intent | None:
        """Return the last write planned for this element, `None` when there was none."""
        return next((intent for intent in reversed(self.intents) if (intent.kind, intent.element) == (kind, element)), None)

    def encode(self) -> bytes:
        """Return the indented JSON document, its schema first."""
        document = {"schema": SCHEMA, **cast("dict[str, object]", to_plain(self))}
        return (json.dumps(document, indent=2) + "\n").encode("ascii")

    @classmethod
    def decode(cls, content: bytes) -> TransactionRecord:
        """Read a record strictly.

        Raises:
            RecordSchemaError: Another schema wrote it; the message names the schema and the tooling.
            RecordError: The record is unverifiable.
        """
        try:
            document = decode_object(content, label=_LABEL)
            schema = document.pop("schema", None)
            if type(schema) is not int or schema < 1:
                msg = "its schema is missing or no positive number"
                raise RecordError(msg)
            if schema != SCHEMA:
                raise _other_schema(schema, document.get("tooling"))
            return cast("TransactionRecord", from_plain(cls, document, _LABEL))
        except RecordSchemaError:
            raise
        except (ValueError, TypeError, RecursionError) as exc:
            msg = f"unverifiable transaction record: {exc}"
            raise RecordError(msg) from exc


def _other_schema(schema: int, tooling: object) -> RecordSchemaError:
    """Name the schema of a record and the tooling that wrote it."""
    writer = tooling if isinstance(tooling, str) else "a tooling it does not name"
    return RecordSchemaError(f"the transaction record has schema {schema}, written by {writer}; this tooling reads schema {SCHEMA} only: "
                             "use the tooling that wrote it")


def _check_identity(record: TransactionRecord) -> None:
    """Refuse another form of identifier or time, and a target that does not fit the kind."""
    if TRANSACTION_ID.fullmatch(record.transaction) is None or (
            record.invocation is not None and INVOCATION_ID.fullmatch(record.invocation) is None):
        msg = "an identifier has not its own form"
        raise ValueError(msg)
    check_time(record.started, "the start time")
    release = record.kind is Kind.RELEASE
    if [release] * 3 != [record.target.tag is not None, record.target.date is not None, bool(record.original.absent_tags)]:
        msg = "a release has a tag, a date and the tag names found absent, and a snapshot has none of them"
        raise ValueError(msg)


def _check_history(record: TransactionRecord) -> None:
    """Refuse a history the rules do not allow, or a state that lacks the gate result it stands on."""
    states = [step.state for step in record.history]
    if states[:1] != [State.PREPARING] or any(after not in CHANGES[before] for before, after in pairwise(states)):
        msg = "its history does not follow the allowed changes of state"
        raise ValueError(msg)
    foreign = {State.COMMITTED} if record.kind is Kind.RELEASE else _RELEASE_ONLY
    if foreign.intersection(states):
        msg = f"its history holds a state a {record.kind} never enters"
        raise ValueError(msg)
    _check_gate(record, frozenset(states))


def _check_gate(record: TransactionRecord, states: frozenset[State]) -> None:
    """Refuse a gate result nothing awaited, and a validation without a green one."""
    if record.gate is not None and State.AWAITING_GATE not in states:
        msg = "it holds a gate result without having awaited its gate"
        raise ValueError(msg)
    if _GREEN.intersection(states) and (record.gate is None or record.gate.raw != 0):
        msg = "its history needs a green gate result"
        raise ValueError(msg)


# What a transaction captured before its first write.
_CAPTURED = ("tooling", "transaction", "kind", "project", "home", "started", "invocation", "original", "target", "kept", "fingerprint")
# What a later state records once.
_ONCE = ("gate_entry", "owner", "token_digest", "gate")


def _names(record: TransactionRecord, other: TransactionRecord, names: Iterable[str]) -> list[str]:
    """Name the fields that differ between two records."""
    return [name for name in names if getattr(record, name) != getattr(other, name)]


def check_successor(before: TransactionRecord, after: TransactionRecord) -> None:
    """Refuse a record that rewrites what an earlier version of it settled.

    Raises:
        RecordChangeError: The message names the field; a gate result, once recorded, is one of them.
    """
    changed = _names(before, after, _CAPTURED)
    changed += [name for name in _names(before, after, _ONCE) if getattr(before, name) is not None]
    for name, kept in (("history", after.history[:len(before.history)] == before.history),
                       ("evidence", after.evidence[:len(before.evidence)] == before.evidence),
                       ("paths", _paths_kept(before.paths, after.paths)), ("intents", _intents_kept(before.intents, after.intents))):
        if not kept:
            changed.append(name)
    if changed:
        msg = f"the record of {before.transaction} already settled: {', '.join(changed)}"
        raise RecordChangeError(msg)


def _paths_kept(before: tuple[OwnedPath, ...], after: tuple[OwnedPath, ...]) -> bool:
    """Accept only an index entry built since."""
    return len(before) == len(after) and all(
        new == old or (not old.planned.indexed
                       and new == replace(old, planned=PathState(old.planned.sha256, new.planned.index)))
        for old, new in zip(before, after, strict=True))


def _intents_kept(before: tuple[Intent, ...], after: tuple[Intent, ...]) -> bool:
    """Accept only intents that moved forward, and new ones after them."""
    return len(before) <= len(after) and all(
        new == old or (new.same_write(old) and new.state in _INTENT_CHANGES[old.state]) for old, new in zip(before, after, strict=False))


# eof
