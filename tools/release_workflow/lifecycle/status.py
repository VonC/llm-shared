"""Report how one invocation ended: the read-only `status` command, whose JSON a caller reads.

Step 13 of v0.14.0 build-release-lifecycle (design section "The status command
and the outcome item 7 reads"; decisions Q09 and Q12). `--invocation` names the
identifier a caller gave to its own attempt, and the answer is one of:

- `found`: exactly one readable record holds it. Other pending work never
  weakens that answer; it only shows in `pending_in_root`.
- `uncertain`: no readable record holds it, but something of the root cannot be
  read or explained and may hold it. Two records holding it are uncertain too.
- `none`: no record holds it and nothing is unreadable. This is missing proof,
  never a success.

Without the option the report is about the latest transaction, for a person.

The report has its fields and no others, so the capability of the lock, the
digest of the gate token and the digests of the files stay in the record.
Everything else goes to stderr: what is pending, and the private tags another
run keeps in this repository, with the state of that run. Nothing is changed.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING

from tools.release_workflow.git_environment import GitPolicyError
from tools.release_workflow.git_refs import GitRefs
from tools.release_workflow.lifecycle.pending import scan
from tools.release_workflow.lifecycle.tooling_minimum import foreign_namespaces
from tools.release_workflow.results import OperationResult
from tools.release_workflow.windows_process import current_identity, process_state

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from tools.release_workflow.git import GitExecutionContext
    from tools.release_workflow.invocation import InvocationContext
    from tools.release_workflow.lifecycle.pending import KnownTransaction, RootState
    from tools.release_workflow.windows_process import ProcessIdentity, ProcessState

FOUND, UNCERTAIN, NONE = "found", "uncertain", "none"
_ABOUT_A_TRANSACTION = ("transaction", "kind", "version", "tag", "state", "outcome", "status", "gate_status", "pending")


@dataclass(frozen=True)
class StatusPorts:
    """The boundaries of `status`: the project's refs and process identities."""

    refs: Callable[[GitExecutionContext, Path], GitRefs] = GitRefs
    owner: Callable[[], ProcessIdentity] = current_identity
    probe: Callable[[ProcessIdentity], ProcessState] = process_state


def _started(known: KnownTransaction) -> tuple[datetime, str]:
    """Order transactions by their start time, then by id."""
    return datetime.fromisoformat(known.record.started), known.identifier


def _matching(state: RootState, invocation: str | None) -> tuple[KnownTransaction, ...]:
    """Return the transactions holding this identifier, or the latest one when none is asked for."""
    known = (*state.pending, *state.finished)
    if invocation is None:
        return (max(known, key=_started),) if known else ()
    return tuple(item for item in known if item.record.invocation == invocation)


def _transaction(known: KnownTransaction) -> dict[str, object]:
    """Describe one transaction: its own fields, the command that ends it while it is pending, and when it last changed."""
    record = known.record
    outcome, pending = record.state.outcome, record.state.pending
    return {
        "transaction": record.transaction, "kind": str(record.kind), "version": record.target.version, "tag": record.target.tag,
        "state": str(record.state), "outcome": None if outcome is None else str(outcome), "status": None if outcome is None else outcome.status,
        "gate_status": None if record.gate is None else record.gate.raw, "pending": pending,
        "next": known.way if pending else None, "recorded": record.history[-1].at,
    }


def report(state: RootState, invocation: str | None) -> dict[str, object]:
    """Answer for one invocation, or for the latest transaction, without ever hiding what cannot be read."""
    matching = _matching(state, invocation)
    about: dict[str, object] = {}
    if len(matching) == 1:
        answer, about = FOUND, _transaction(matching[0])
    else:
        answer = UNCERTAIN if matching or state.orphans else NONE
    return {"answer": answer, "invocation": invocation, **{name: about.get(name) for name in _ABOUT_A_TRANSACTION},
            "pending_in_root": state.blocked, "next": about.get("next"), "recorded": about.get("recorded")}


@dataclass(frozen=True)
class StatusCommand:
    """The `status` handler."""

    ports: StatusPorts = StatusPorts()

    def __call__(self, context: InvocationContext) -> OperationResult:
        """Print the report as one JSON object, and name on stderr what is pending."""
        invocation = context.request.invocation
        state = scan(context.artifacts, probe=self.ports.probe)
        matching = () if invocation is None else _matching(state, invocation)
        held = (f"the invocation {invocation} is held by {', '.join(known.identifier for known in matching)}",) if matching[1:] else ()
        return OperationResult(data=json.dumps(report(state, invocation), ensure_ascii=False) + "\n",
                               diagnostics=(*held, *state.describe(), *self._namespaces(context)))

    def _namespaces(self, context: InvocationContext) -> tuple[str, ...]:
        """Name the private tags other runs keep in this repository; a listing that fails is only a warning."""
        try:
            return foreign_namespaces(self.ports.refs(context.git, context.project.root), self.ports.owner(), self.ports.probe)
        except (GitPolicyError, OSError) as exc:
            return (f"warning: the private tags of other release runs cannot be listed: {exc}",)


# eof
