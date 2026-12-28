"""The transaction record: its strict JSON form, its changes of state and what a later version may change.

Step 6 of v0.14.0 build-release-lifecycle (design decisions Q01, Q08, Q09 and
Q16). Records come from `lifecycle_support`; a defect is written into the
decoded JSON document of a valid record, at the place a case names.
"""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest

from tests.unit.tools.release_workflow.lifecycle_support import (
    AT,
    DIGEST,
    ENTRY,
    INVOCATION,
    OTHER_ID,
    OWNER,
    PLANNED,
    RELEASED_ENTRY,
    first_record,
    reach,
    record_at,
)
from tools.release_workflow.lifecycle.record import (
    CHANGES,
    SCHEMA,
    EvidenceDirectoryName,
    GateResult,
    Intent,
    IntentKind,
    IntentState,
    KeptPath,
    Kind,
    Outcome,
    PathState,
    RecordChangeError,
    RecordSchemaError,
    State,
    Step,
    TransactionRecord,
    check_successor,
)
from tools.release_workflow.lifecycle.record_codec import RecordError

if TYPE_CHECKING:
    from collections.abc import Callable

    type Document = dict[str, Any]

ROOT = Path("C:/projects/demo")
SECRET = "7c" * 32
_INVALID = 2
_BOOLEAN: object = True
_FINISHED = frozenset({State.RESTORED, State.VALIDATED, State.COMMITTED})


def _full() -> TransactionRecord:
    """Return a release record with every later field set."""
    return replace(
        record_at(ROOT, State.VALIDATED), invocation=INVOCATION, evidence=(EvidenceDirectoryName("version", "a.version-transition.x"),),
        intents=(Intent(IntentKind.TAG, "refs/tags/v0.15.0", None, "e" * 40, IntentState.APPLIED),),
        gate_entry=(KeptPath("new.md", "R.", ENTRY, DIGEST, "old.md"),), owner=OWNER, token_digest=PLANNED, capability=SECRET)


def _document(record: TransactionRecord | None = None) -> Document:
    """Return the JSON document of a record."""
    document: Document = json.loads((_full() if record is None else record).encode())
    return document


def _decode(document: object) -> TransactionRecord:
    """Decode a document written as JSON again."""
    return TransactionRecord.decode(json.dumps(document).encode())


@pytest.mark.parametrize("state", list(State))
def test_a_record_of_every_state_reads_back_as_written(state: State) -> None:
    """The fingerprint with its submodule, the path states and the history included."""
    record = record_at(ROOT, state)
    assert TransactionRecord.decode(record.encode()) == record
    assert record.state is state


def test_a_record_with_every_field_reads_back_as_written() -> None:
    """The later fields too; the private values stay out of the text of the record."""
    record = _full()
    found = TransactionRecord.decode(record.encode())
    assert found == record
    assert (found.fingerprint.root, found.fingerprint.description) == (ROOT / "tooling", record.fingerprint.description)
    assert SECRET not in repr(found)
    assert PLANNED not in repr(replace(found, paths=()))


def test_the_document_keeps_its_schema() -> None:
    """The fields of schema 1: another set of them needs another number, so that an older tooling refuses it by name."""
    document = _document()
    assert (document["schema"], SCHEMA) == (1, 1)
    assert list(document) == [
        "schema", "tooling", "transaction", "kind", "project", "home", "started", "invocation", "original", "target", "paths", "kept",
        "fingerprint", "history", "evidence", "intents", "gate_entry", "owner", "token_digest", "capability", "gate"]
    assert list(document["fingerprint"]) == ["root", "head", "description", "tracked", "untracked", "alternatives"]
    assert document["fingerprint"]["tracked"]["tools/batcolors"]["submodule"]["tracked"]["colors.bat"] == {
        "code": ".M", "index": {"mode": "100644", "object_id": "b" * 40, "stage": 0}, "digest": DIGEST, "content": "e" * 40,
        "original": None, "submodule": None}
    assert document["paths"][0] == {
        "path": "version.txt", "domain": "version", "baseline": {"sha256": DIGEST, "index": {"mode": "100644", "object_id": "b" * 40, "stage": 0},
                                                                 "indexed": True},
        "planned": {"sha256": PLANNED, "index": None, "indexed": False}, "physical": None}
    assert document["history"][-1] == {"state": "validated", "at": AT, "outcome": "validated", "status": 0}
    assert document["intents"] == [{"kind": "tag creation", "element": "refs/tags/v0.15.0", "expected": None, "intended": "e" * 40,
                                    "state": "applied"}]
    assert document["gate"] == {"raw": 0, "at": AT}


def _set(value: object, *path: str | int) -> Callable[[Document], None]:
    """Write a value at a place of the document."""
    def write(document: Document) -> None:
        place: Any = document
        for key in path[:-1]:
            place = place[key]
        place[path[-1]] = value
    return write


def _drop(*path: str) -> Callable[[Document], None]:
    """Remove a field."""
    def remove(document: Document) -> None:
        place: Any = document
        for key in path[:-1]:
            place = place[key]
        del place[path[-1]]
    return remove


@pytest.mark.parametrize(("defect", "message"), [
    (_drop("gate"), "missing fields (gate)"),
    (_drop("target", "tag"), "record.target: 1 missing fields (tag)"),
    (_set(1, "extra"), "1 unknown ones"),
    (_set(1, "fingerprint", "extra"), "record.fingerprint: 0 missing fields (none) and 1 unknown ones"),
    (_set(None, "paths"), "record.paths: expected list, found NoneType"),
    (_set([], "fingerprint", "tracked"), "record.fingerprint.tracked: expected dict, found list"),
    (_set(DIGEST, "target"), "record.target: expected dict, found str"),
    (_set(1, "paths", 0, "baseline", "indexed"), "record.paths[0].baseline.indexed: expected bool, found int"),
    (_set(_BOOLEAN, "gate", "raw"), "record.gate.raw: expected int, found bool"),
    (_set(7, "fingerprint", "root"), "record.fingerprint.root: expected str, found int"),
    (_set(["a"], "capability"), "record.capability: expected str, found list"),
    (_set("published", "history", 0, "state"), "record.history[0].state: unknown State"),
    (_set("0" * 63, "target", "text_digest"), "the digest of the title and notes is not a SHA-256"),
    (_set("0" * 63, "token_digest"), "the digest of the gate secret is not a SHA-256"),
    (_set(SECRET[1:], "capability"), "Invalid transfer capability"),
    (_set("yesterday", "started"), "the start time is not a local time with its offset"),
    (_set("2026-12-16T10:15:02", "gate", "at"), "the time of the gate result is not a local time with its offset"),
    (_set("release-1", "transaction"), "an identifier has not its own form"),
    (_set("short", "invocation"), "an identifier has not its own form"),
    (_set(None, "target", "tag"), "a release has a tag"),
    (_set([], "original", "absent_tags"), "a release has a tag"),
    (_set("docs/CHANGELOG.old.md", "paths", 0, "path"), "an owned path is listed twice"),
    (_set({"mode": "100644", "object_id": "c" * 40, "stage": 0}, "paths", 0, "planned", "index"), "said not to be built"),
    (_set(3, "history", 3, "status"), "the outcome of the state validated is not its own"),
    (_set([], "history"), "does not follow the allowed changes"),
    (_set(None, "gate"), "needs a green gate result"),
    (_set(1, "gate", "raw"), "needs a green gate result"),
    (_set(0, "schema"), "its schema is missing"),
    (_set(_BOOLEAN, "schema"), "its schema is missing"),
    (_drop("schema"), "its schema is missing"),
])
def test_a_defect_makes_the_record_unverifiable(defect: Callable[[Document], None], message: str) -> None:
    """Status 2, naming the place and what is wrong, never the private value found."""
    document = _document()
    defect(document)
    with pytest.raises(RecordError) as caught:
        _decode(document)
    assert str(caught.value).startswith("unverifiable transaction record: ")
    assert message in str(caught.value)
    assert SECRET[1:] not in str(caught.value)
    assert (caught.value.exit_code, isinstance(caught.value, RecordSchemaError)) == (_INVALID, False)


@pytest.mark.parametrize("content", [
    b"", b"[]", b"\xff", b'{"schema": 1, "schema": 1}', b'{"schema": 1, "gate": {"raw": 0, "raw": 1}}', b"[" * 100_000,
])
def test_other_bytes_are_unverifiable(content: bytes) -> None:
    """An empty file, another JSON value, bytes that are no text, and a field given twice at any depth."""
    with pytest.raises(RecordError, match="unverifiable transaction record"):
        TransactionRecord.decode(content)


@pytest.mark.parametrize(("tooling", "writer"), [("v0.20.0-0-gdef5678", "written by v0.20.0-0-gdef5678"), (3, "a tooling it does not name")])
def test_another_schema_is_refused_by_name(tooling: object, writer: str) -> None:
    """Only the schema and its writer are read: nothing else of the document is interpreted."""
    with pytest.raises(RecordSchemaError, match="has schema 2") as caught:
        _decode({"schema": 2, "tooling": tooling, "states": []})
    assert writer in str(caught.value)
    assert caught.value.exit_code == _INVALID


@pytest.mark.parametrize("before", list(State))
def test_each_state_allows_its_own_changes_only(before: State) -> None:
    """Every pair of states: an allowed change gives a record, any other is refused."""
    record = record_at(ROOT, before)
    for after in State:
        changed = (*record.history, Step.to(after, AT))
        gate = record.gate or (GateResult(0, AT) if State.AWAITING_GATE in {step.state for step in changed} else None)
        allowed = after in CHANGES[before] and not (after is State.COMMITTED and record.kind is Kind.RELEASE)
        if allowed:
            assert replace(record, history=changed, gate=gate).state is after
        else:
            with pytest.raises(ValueError, match="its history"):
                replace(record, history=changed, gate=gate)


def test_the_changes_of_state_are_those_of_the_design() -> None:
    """A finished state has no way on, and only a stopped one can be recorded twice."""
    assert {state for state in State if not state.pending} == _FINISHED
    assert {state for state in State if state in CHANGES[state]} == {State.RESTORATION_INCOMPLETE, State.UNVALIDATED, State.UNRESOLVED}
    assert CHANGES[State.PREPARING] == {State.AWAITING_GATE, State.RESTORING, State.RESTORATION_INCOMPLETE, State.COMMITTED}
    assert CHANGES[State.RESTORING] == {State.RESTORED, State.RESTORATION_INCOMPLETE}


@pytest.mark.parametrize("state", [State.AWAITING_GATE, State.VALIDATED])
def test_a_snapshot_never_enters_a_state_of_a_release(state: State) -> None:
    """It has no gate and no tag."""
    with pytest.raises(ValueError, match="a snapshot never enters"):
        reach(first_record(ROOT, Kind.SNAPSHOT), state)


def test_a_gate_result_needs_a_gate() -> None:
    """A record that never awaited its gate holds no result."""
    with pytest.raises(ValueError, match="without having awaited its gate"):
        replace(first_record(ROOT), gate=GateResult(1, AT))


def test_each_outcome_has_its_normalized_status() -> None:
    """The requirement's table; status 2, a refusal, leaves no record."""
    assert {outcome: outcome.status for outcome in Outcome} == {
        Outcome.VALIDATED: 0, Outcome.COMMITTED: 0, Outcome.RESTORED: 1, Outcome.UNVALIDATED: 1, Outcome.UNRESOLVED: 1, Outcome.INCOMPLETE: 3}
    assert {state for state in State if state.outcome is None} == {State.PREPARING, State.AWAITING_GATE, State.RESTORING, State.FINALIZING}


def test_the_last_intent_of_an_element_is_found() -> None:
    """A repeated restoration step hides the earlier one; another element has none."""
    first, second = (Intent(IntentKind.RESTORE_TAG, "refs/tags/v0.15.0", "e" * 40, None, state) for state in (IntentState.APPLIED,
                                                                                                             IntentState.UNATTEMPTED))
    record = replace(first_record(ROOT), intents=(first, second))
    assert record.intent(IntentKind.RESTORE_TAG, "refs/tags/v0.15.0") is second
    assert record.intent(IntentKind.TAG, "refs/tags/v0.15.0") is None


_TAG = Intent(IntentKind.TAG, "refs/tags/v0.15.0", None, "e" * 40, IntentState.POSSIBLY_APPLIED)


def _based() -> TransactionRecord:
    """Return a record awaiting its gate with one intent, one evidence directory and a gate result."""
    return replace(record_at(ROOT, State.AWAITING_GATE), intents=(_TAG,), gate=GateResult(1, AT), owner=OWNER, token_digest=PLANNED,
                   gate_entry=(), evidence=(EvidenceDirectoryName("version", "a.version-transition.x"),), capability=SECRET)


def _built(record: TransactionRecord) -> TransactionRecord:
    """Return the record once the index entry of its first path is built."""
    first, *others = record.paths
    return replace(record, paths=(replace(first, planned=PathState(first.planned.sha256, RELEASED_ENTRY)), *others))


_ADDITIONS: list[Callable[[TransactionRecord], TransactionRecord]] = [
    lambda record: record,
    _built,
    lambda record: replace(record, history=(*record.history, Step.to(State.RESTORING, AT))),
    lambda record: replace(record, evidence=(*record.evidence, EvidenceDirectoryName("changelog", "a.changelog-transition.x"))),
    lambda record: replace(record, intents=(replace(_TAG, state=IntentState.APPLIED), Intent(IntentKind.INDEX, "index"))),
    lambda record: replace(record, capability="0d" * 32),
]


@pytest.mark.parametrize("change", _ADDITIONS)
def test_a_later_record_adds_to_an_earlier_one(change: Callable[[TransactionRecord], TransactionRecord]) -> None:
    """New states, evidence and intents, a built index entry, an intent that moves forward and a fresh capability."""
    check_successor(_based(), change(_based()))


_REWRITES: list[tuple[Callable[[TransactionRecord], TransactionRecord], str]] = [
    (lambda record: replace(record, gate=GateResult(0, AT)), "gate"),
    (lambda record: replace(record, gate=None), "gate"),
    (lambda record: replace(record, owner=None, token_digest=DIGEST, gate_entry=None), "gate_entry, owner, token_digest"),
    (lambda record: replace(record, transaction=OTHER_ID, home="elsewhere"), "transaction, home"),
    (lambda record: replace(record, history=(replace(record.history[0], at="2027-01-01T00:00:00+01:00"), *record.history[1:])), "history"),
    (lambda record: replace(record, evidence=()), "evidence"),
    (lambda record: replace(record, paths=record.paths[:1]), "paths"),
    (lambda record: replace(record, paths=(replace(record.paths[0], baseline=PathState(None, None)), record.paths[1])), "paths"),
    (lambda record: replace(record, intents=()), "intents"),
    (lambda record: replace(record, intents=(replace(_TAG, state=IntentState.UNATTEMPTED),)), "intents"),
    (lambda record: replace(record, intents=(replace(_TAG, intended="f" * 40, state=IntentState.APPLIED),)), "intents"),
]


@pytest.mark.parametrize(("change", "names"), _REWRITES)
def test_a_later_record_rewrites_nothing(change: Callable[[TransactionRecord], TransactionRecord], names: str) -> None:
    """What was captured, the first gate result, the build and every entry already written are settled; the message names each."""
    with pytest.raises(RecordChangeError) as caught:
        check_successor(_based(), change(_based()))
    assert str(caught.value).endswith(f"already settled: {names}")
    assert (caught.value.exit_code, SECRET in str(caught.value)) == (_INVALID, False)


def test_a_built_index_entry_is_settled() -> None:
    """It is recorded once, with the commit."""
    built = _built(_based())
    with pytest.raises(RecordChangeError, match="paths"):
        check_successor(built, _based())


# eof
