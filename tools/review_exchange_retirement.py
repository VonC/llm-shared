"""Bind human retirement to one stopped code exchange and its transcript."""

# ruff: noqa: EM101, TRY003

from __future__ import annotations

import re
from dataclasses import replace
from hashlib import sha256
from typing import TYPE_CHECKING

from tools.review_exchange_models import (
    Actor,
    ArtifactState,
    CoordinationStatus,
    IncompleteTransitionKind,
    ReviewExchangeError,
    ReviewFamily,
    ReviewRole,
)
from tools.review_exchange_scope import bound_scope_payload
from tools.review_exchange_store import TranscriptEntry

if TYPE_CHECKING:
    from tools.review_exchange_models_coordination import CoordinationRecord
    from tools.review_exchange_observer import ExchangeObservation
    from tools.review_exchange_store import ReviewExchangeStore


def _stopped_code_review(observation: ExchangeObservation) -> CoordinationRecord:
    """Only the human may retire a stopped exchange, including its own repair."""
    record = observation.record
    if (
        record is None
        or record.context.identity.family is not ReviewFamily.CODE
        or record.status is not CoordinationStatus.ESCALATED
        or record.expected_next_actor is not Actor.HUMAN
        or record.confirmed_outcome is not None
        or (observation.state, record.incomplete_transition) not in {
            (ArtifactState.ESCALATED, None),
            (ArtifactState.TRANSCRIPT_REPAIR_PENDING, IncompleteTransitionKind.HUMAN_RETIREMENT),
        }
    ):
        raise ReviewExchangeError("retirement requires an escalated code review awaiting the human")
    return record


def _escalation_prefix(store: ReviewExchangeStore, record: CoordinationRecord) -> bytes:
    """Verify the stopped transcript and exclude any partial retirement entry."""
    paths = store.paths
    if any(path.exists() for path in (paths.request, paths.answer, paths.tombstone)):
        raise ReviewExchangeError("cannot retire outstanding review artifacts")
    prefix = paths.transcript.read_bytes()[:record.transcript_offset]
    footer = rf"<!-- review-entry-id: escalation-round-{record.round_number}(?:-\d+)? -->"
    if not re.search(footer + r"\s*\Z", prefix.decode("utf-8")):
        raise ReviewExchangeError("transcript must end with the stopped escalation")
    return prefix


def prepare_retirement(
    store: ReviewExchangeStore,
    observation: ExchangeObservation,
    summary: str,
    escalation_sha256: str,
    timestamp: str,
) -> tuple[CoordinationRecord, TranscriptEntry]:
    """Check the stopped snapshot under lock and reproduce the same entry on retry."""
    if not summary.strip():
        raise ReviewExchangeError("retirement summary must be non-empty")
    record = _stopped_code_review(observation)
    prefix = _escalation_prefix(store, record)
    entry_id = f"human-retirement-{escalation_sha256.lower()}-{sha256(prefix).hexdigest()}"
    if record.incomplete_transition is None:
        paths = store.paths
        if sha256(paths.coordination.read_bytes()).hexdigest() != escalation_sha256.lower():
            raise ReviewExchangeError("escalation changed before retirement")
        if record.bound_scope_fingerprint and bound_scope_payload(paths, record) == "missing":
            raise ReviewExchangeError("retirement requires the original bound scope")
        record = replace(record, human_guidance=f"{timestamp}\n{summary}")
    else:
        timestamp, _, decision = (record.human_guidance or "").partition("\n")
        if record.transcript_entry_id != entry_id or decision != summary:
            raise ReviewExchangeError("retirement retry differs from durable decision or evidence")
    return record, TranscriptEntry(
        entry_id, ReviewRole.HUMAN, "human-retirement", timestamp, summary,
    )


# eof
