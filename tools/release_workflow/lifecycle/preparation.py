"""Write a release up to its gate: versions, changelog, commit, tag, then the lock kept for the build.

Step 9 of v0.14.0 build-release-lifecycle (design decisions Q01, Q03, Q08 and
Q20). `begin_release` writes the first record from the plan made under the lock.
`prepare_release` then runs the writes in their order, each a durable intent:

1. the caller's admission file, when it named one;
2. the version sources, then the generated changelog, by their own transitions
   under this transaction's lock and identity, each from the locked plan and from
   nothing read since; each domain is marked started before its evidence exists;
3. the release commit, the branch and the owned index entries;
4. `tag-message.txt`, the tag object, and the tag itself, created under the
   repository mutex after both spellings of its name are checked again;
5. what the gate starts from: every tracked difference, the build that runs it
   and the digest of a fresh token; then the state `awaiting-gate`, and the lock
   left to the transaction.

Any failure on the way is undone at once by the restoration of Step 7, in this
process, and leaves as a `PreparationError` with its status and its report. A
caller that fails after the lock was left calls `regain`, then `undo`: it takes
the lock back as `recover` would, and restores the same way.

Step 12 lets the snapshot use the same pieces: `admission_target` and `admit`,
`write_domain`, `undo`, whose report names the kind of transaction, `text_digest`
and `failure`, the result of a command that ends with an error.
"""

from __future__ import annotations

import contextlib
import hashlib
import secrets
from dataclasses import dataclass, field, replace
from datetime import datetime
from typing import TYPE_CHECKING, Self

from tools.release_workflow import tags
from tools.release_workflow.changelog.transition import apply_release_changelog
from tools.release_workflow.lifecycle import messages
from tools.release_workflow.lifecycle.committer import (
    CommitRequest,
    Committer,
    require_files,
)
from tools.release_workflow.lifecycle.dirty import captured
from tools.release_workflow.lifecycle.record import (
    EvidenceDirectoryName,
    Intent,
    IntentKind,
    Kind,
    Original,
    Outcome,
    RecordError,
    State,
    Step,
    Target,
    TransactionRecord,
)
from tools.release_workflow.lifecycle.restoration import restore
from tools.release_workflow.lifecycle.transaction import (
    PRODUCTION,
    Transaction,
    TransactionError,
    TransactionPorts,
    new_id,
    record_path,
)
from tools.release_workflow.managed_evidence import CHANGELOG_DOMAIN, VERSION_DOMAIN
from tools.release_workflow.managed_files import authorize_write
from tools.release_workflow.managed_restoration import FileState
from tools.release_workflow.managed_transition import (
    DEFAULT_PORTS,
    LifecycleOwnership,
    TransitionError,
    TransitionOutcome,
)
from tools.release_workflow.operation_lock import OperationLockError
from tools.release_workflow.results import OperationResult
from tools.release_workflow.sources.anchor import parse_document
from tools.release_workflow.sources.model import VersionInputs
from tools.release_workflow.version_transition import apply_version_plan

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

    from tools.release_workflow.invocation import InvocationContext
    from tools.release_workflow.lifecycle.preflight import ReleasePlan
    from tools.release_workflow.lifecycle.restoration import ProjectAccess
    from tools.release_workflow.managed_evidence import EvidenceDomain
    from tools.release_workflow.managed_files import ManagedTarget
    from tools.release_workflow.managed_transition import (
        ManagedResult,
        TransitionPorts,
    )
    from tools.release_workflow.operation_lock import OperationLock
    from tools.release_workflow.version_transition import TransitionResult
    from tools.release_workflow.windows_process import ProcessIdentity

TAG_MESSAGE = "tag-message.txt"
_BRANCH = "main"
_VERSION = "version.txt"
_INVALID = 2
_TOKEN_BYTES = 16
_CALLER_PREFIX, _ENGINE_PREFIX = "a.", "a.release-"
_FAILURES = (ValueError, OSError)
# The domain put back everything it had written, or had nothing to write.
_UNDONE = frozenset({TransitionOutcome.RESTORED, TransitionOutcome.UNCHANGED})


class PreparationError(ValueError):
    """A release that stopped before its gate: its status, and the lines that report it."""

    def __init__(self, exit_code: int, diagnostics: tuple[str, ...]) -> None:
        """Keep the status and the lines for the command that ends with them."""
        self.exit_code = exit_code
        self.diagnostics = diagnostics
        super().__init__("; ".join(diagnostics))


class _DomainUndoneError(ValueError):
    """A domain that ended without any write of its own in place."""


def _new_token() -> str:
    """Issue the token only the build of this release receives."""
    return secrets.token_hex(_TOKEN_BYTES)


@dataclass(frozen=True)
class PreparationPorts:
    """The boundaries of a preparation; `owner` is the build that will run the gate, `None` for a snapshot no build asked for."""

    committer: Committer
    owner: ProcessIdentity | None
    transition: TransitionPorts = DEFAULT_PORTS
    token: Callable[[], str] = _new_token
    transaction: TransactionPorts = PRODUCTION

    @classmethod
    def of(cls, context: InvocationContext, owner: ProcessIdentity | None) -> Self:
        """Bind the production adapters to the project of an invocation."""
        return cls(Committer.of(context.artifacts, context.git), owner)

    @property
    def access(self) -> ProjectAccess:
        """Return the adapters a restoration uses too."""
        return self.committer.access


@dataclass(frozen=True)
class PreparedRelease:
    """A release that awaits its gate: its commit, its tag object, the token of its build and what the writes had to say."""

    commit: str
    tag: str
    token: str = field(repr=False)
    notices: tuple[str, ...] = ()


def _digest(text: str) -> str:
    """Return the SHA-256 of a text."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def text_digest(content: bytes) -> str:
    """Return the digest a record keeps of the title and the notes of a `version.txt`."""
    document = parse_document(content)
    return _digest(f"{document.title}\n{document.notes}")


def admission_target(context: InvocationContext) -> ManagedTarget | None:
    """Locate the caller's admission file, which must be a new `a.*` file of the artifact home."""
    name = context.request.admission_file
    if name is None:
        return None
    target = authorize_write(context.project, context.original_cwd / name)
    path = target.path
    if path.parent != context.artifacts.home or not path.name.startswith(_CALLER_PREFIX) or path.name.startswith(_ENGINE_PREFIX):
        msg = f"the admission file {name} must be directly in {context.artifacts.home}, named {_CALLER_PREFIX}* and not {_ENGINE_PREFIX}*"
        raise PreparationError(_INVALID, (msg,))
    if path.exists():
        raise PreparationError(_INVALID, (f"the admission file {path} already exists; name a new one for each attempt",))
    return target


def admit(context: InvocationContext, transaction: Transaction, create: Callable[[ManagedTarget, bytes], None]) -> None:
    """Give the caller the transaction id in its admission file, if it named one: the proof that this attempt is the one recorded."""
    target = admission_target(context)
    if target is not None:
        create(target, f"{transaction.identifier}\n".encode("ascii"))


def _first_record(plan: ReleasePlan, now: datetime) -> TransactionRecord:
    """Gather what a later process needs, before anything of the project changes."""
    context, version, at = plan.context, str(plan.target), now.isoformat(timespec="seconds")
    return TransactionRecord(
        plan.tooling.description, new_id(lambda: now), Kind.RELEASE, str(context.project.root), str(context.artifacts.home), at,
        context.request.invocation, Original(_BRANCH, plan.head, (f"v{version}", version)),
        Target(version, f"v{version}", plan.date, text_digest(plan.contents()[_VERSION] or b"")), plan.owned,
        captured(context.project.root, plan.kept.unrelated), plan.tooling, (Step.to(State.PREPARING, at),))


def begin_release(lock: OperationLock, plan: ReleasePlan, ports: PreparationPorts) -> Transaction:
    """Write the first record of the release under the lock its plan was made under.

    Raises:
        PreparationError: The admission file cannot be the caller's own new one: status 2, nothing written.
        ValueError: The record cannot be written; the caller still holds the lock, and the project is unchanged.
    """
    admission_target(plan.context)
    return Transaction.begin(lock, plan.context.artifacts, _first_record(plan, ports.transaction.clock()), ports=ports.transaction)


def write_domain(transaction: Transaction, domain: EvidenceDomain, apply: Callable[[], TransitionResult | ManagedResult]) -> tuple[str, ...]:
    """Mark one domain started, run its transition, record where its evidence is, and return what the transition had to say.

    Raises:
        ValueError: The domain was not written; the caller undoes the transaction.
    """
    notices: list[str] = []

    def write() -> str:
        result = apply()
        if result.outcome.applied and result.restore is not None:
            notices.extend(result.diagnostics)
            return result.restore.evidence.path.name
        msg = f"the {domain.name} files were not written ({result.outcome}): {'; '.join(result.diagnostics)}"
        raise (_DomainUndoneError if result.outcome in _UNDONE else TransactionError)(msg)

    name = transaction.perform(Intent(IntentKind.DOMAIN, domain.name), write, refusals=(TransitionError, _DomainUndoneError))
    record = transaction.record
    transaction.save(replace(record, evidence=(*record.evidence, EvidenceDirectoryName(domain.name, name))))
    return tuple(notices)


class _Preparation:
    """The writes of one release, in order."""

    def __init__(self, transaction: Transaction, plan: ReleasePlan, ports: PreparationPorts) -> None:
        """Bind the plan to its transaction; the project is not read yet."""
        self._transaction = transaction
        self._plan = plan
        self._ports = ports
        self._notices: list[str] = []

    def run(self) -> PreparedRelease:
        """Write everything, then leave the lock to the transaction."""
        plan, transaction = self._plan, self._transaction
        admit(plan.context, transaction, self._ports.transition.create)
        queries = self._ports.access.queries
        sign, committer = queries.signing_readiness().required, queries.identities().committer
        started = datetime.fromisoformat(transaction.record.started)
        tagger = f"{committer.name} <{committer.email}> {int(started.timestamp())} {started:%z}"
        # A file edited since the plan is found while nothing of it is written, so it stays the user's.
        require_files(transaction.record, plan.context.project, FileState.BASELINE)
        self._write_domains()
        commit = self._ports.committer.commit(
            transaction, CommitRequest(plan.head, plan.contents(), f"chore(release): set new 'v{plan.target}'", sign))
        tag = self._tag(commit, tagger)
        return PreparedRelease(commit, tag, self._await_gate(), tuple(self._notices))

    def _write_domains(self) -> None:
        """Write the version sources, then the changelog unless it is curated."""
        context, changelog = self._plan.context, self._plan.changelog
        ownership, ports = LifecycleOwnership(self._transaction.lock, self._transaction.identifier), self._ports.transition
        self._notices += write_domain(self._transaction, VERSION_DOMAIN, lambda: apply_version_plan(
            VersionInputs.from_context(context), self._plan.versions, lifecycle=ownership, ports=ports))
        if changelog is not None:
            self._notices += write_domain(self._transaction, CHANGELOG_DOMAIN, lambda: apply_release_changelog(
                context, changelog, lifecycle=ownership, ports=ports))

    def _tag(self, commit: str, tagger: str) -> str:
        """Store the tag object with its exact message, then create the tag while both spellings of its name are free."""
        plan, transaction, access = self._plan, self._transaction, self._ports.access
        project, name = plan.context.project, f"v{plan.target}"
        saved = record_path(plan.context.artifacts.home, transaction.identifier).with_name(TAG_MESSAGE)
        self._ports.transition.create(authorize_write(project, saved), plan.message)
        tag = self._ports.committer.objects.tag(commit, name, tagger, plan.message.decode("utf-8"))
        intent = Intent(IntentKind.TAG, f"refs/tags/{name}", None, tag)
        transaction.plan(intent)
        with access.mutex(project.common_dir):
            tags.check_release_version(plan.context.git, cwd=project.root, version=str(plan.target))
            transaction.perform(intent, lambda: access.refs.create(intent.element, tag))
        return tag

    def _await_gate(self) -> str:
        """Record what the gate starts from, enter `awaiting-gate` and leave the lock; return the token."""
        transaction, token = self._transaction, self._ports.token()
        tracked = (record for record in self._ports.access.queries.status() if not record.untracked)
        transaction.save(replace(transaction.record, gate_entry=captured(self._plan.context.project.root, tracked), owner=self._ports.owner,
                                 token_digest=_digest(token)))
        transaction.advance(State.AWAITING_GATE)
        transaction.retain()
        return token


def prepare_release(transaction: Transaction, plan: ReleasePlan, ports: PreparationPorts) -> PreparedRelease:
    """Write the release of a transaction `begin_release` started, and leave it awaiting its gate.

    Raises:
        PreparationError: A write failed. The project was restored, status 1, or the report names what was not, status 3.
    """
    try:
        return _Preparation(transaction, plan, ports).run()
    except _FAILURES as exc:
        raise undo(transaction, exc, ports.access) from exc


def undo(transaction: Transaction, cause: Exception, access: ProjectAccess) -> PreparationError:
    """Restore the project in this process, end its part of the transaction, and return the error to raise."""
    # Only this process knows a result the record misses; when it cannot be recorded either, the restoration assumes less.
    with contextlib.suppress(*_FAILURES):
        transaction.confirm()
    try:
        restoration = restore(transaction, access)
        outcome, lines = restoration.outcome, restoration.describe()
    except _FAILURES as exc:
        outcome, lines = Outcome.INCOMPLETE, (f"nothing was restored, because the project cannot be read: {exc}",)
    way = (f"the {transaction.record.kind} {transaction.identifier} is not finished; {messages.RECOVER}",) if outcome is Outcome.INCOMPLETE else ()
    return PreparationError(outcome.status, (f"the {transaction.record.kind} stopped: {cause}", *lines, *transaction.leave(),
                                             messages.outcome_line(transaction.record, outcome), *way))


def failure(command: str, notices: Sequence[str], exc: Exception) -> OperationResult:
    """Report why a command made nothing, with the status the error carries, 1 without one."""
    if isinstance(exc, PreparationError):
        return OperationResult(exc.exit_code, diagnostics=(*notices, *exc.diagnostics))
    return OperationResult(getattr(exc, "exit_code", 1), diagnostics=(*notices, f"{command} failed: {exc}", *getattr(exc, "__notes__", ())))


def regain(transaction: Transaction) -> Transaction:
    """Take back the lock `prepare_release` left, and read the record again, before `undo`.

    Raises:
        PreparationError: The lock or the record is not what this release left: status 3, and it still awaits its gate.
    """
    try:
        return transaction.taken_back()
    except (RecordError, OperationLockError, OSError) as exc:
        name = messages.target_name(transaction.record)
        raise PreparationError(Outcome.INCOMPLETE.status, (
            f"nothing was restored, because the lock kept for the release cannot be taken back: {exc}",
            f"the release {transaction.identifier} of {name} still awaits its gate; once this build has ended, {messages.RECOVER}")) from exc


# eof
