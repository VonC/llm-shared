"""A prepared release: what it writes and in which order, what its tag says, and the lock it leaves to its build.

Step 9 of v0.14.0 build-release-lifecycle.
"""

from __future__ import annotations

import hashlib
from dataclasses import replace
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.git_write_simulation import FILE_MODE, MAIN
from tests.unit.tools.release_workflow.lifecycle_support import (
    INVOCATION,
    OWNER,
    TOKEN,
)
from tests.unit.tools.release_workflow.preflight_support import (
    INVALID,
    releasable_project,
)
from tests.unit.tools.release_workflow.preparation_support import (
    NEW_ARCHIVE,
    OLD_ARCHIVE,
    PACKAGE,
    RELEASE_TAG,
    Preparations,
)
from tools.release_workflow.artifacts import PreparedArtifacts
from tools.release_workflow.changelog.inputs import RECORD
from tools.release_workflow.changelog.placement import ROOT
from tools.release_workflow.git_index import IndexEntry
from tools.release_workflow.git_objects import GitObjects, parse_tag
from tools.release_workflow.git_queries import SigningReadiness
from tools.release_workflow.invocation import InvocationRequest
from tools.release_workflow.lifecycle.preparation import (
    TAG_MESSAGE,
    PreparationError,
    PreparationPorts,
    prepare_release,
    regain,
    undo,
)
from tools.release_workflow.lifecycle.record import (
    IntentKind,
    IntentState,
    KeptPath,
    State,
)
from tools.release_workflow.lifecycle.transaction import directory_name
from tools.release_workflow.managed_evidence import EvidenceManifest, EvidenceState
from tools.release_workflow.operation_lock import LockState, inspect_lock
from tools.release_workflow.tags import Eligibility, eligibility

if TYPE_CHECKING:
    from collections.abc import Callable

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow.lifecycle.record import TransactionRecord

VERSION = "version.txt"
RELEASED = b"0.15.0 -- Groundhog Signs the Ledger\n\nThe ledger is signed.\n"
MESSAGE = "2026-12-16 -- Groundhog Signs the Ledger\n\nThe ledger is signed.\n\nRelease tooling: llm-shared v0.14.0-4-gabc1234\n"
INCOMPLETE = 3


@pytest.fixture
def release(git_sandbox: GitSandbox, lock_facts: LockFacts) -> Preparations:
    """A release whose changelog is generated."""
    return Preparations(releasable_project(git_sandbox), lock_facts)


@pytest.fixture
def curated(git_sandbox: GitSandbox, lock_facts: LockFacts) -> Preparations:
    """A release whose changelog the project writes by hand."""
    return Preparations(releasable_project(git_sandbox, curated=True), lock_facts)


def _states(record: TransactionRecord) -> list[tuple[IntentKind, IntentState]]:
    """Return each intent with how far it went."""
    return [(intent.kind, intent.state) for intent in record.intents]


def test_one_commit_and_one_tag_hold_the_release(release: Preparations) -> None:
    """The commit has the planned files alone, the captured HEAD as parent; the tag names that commit."""
    release.with_archives()
    head, before = release.plan.head, release.simulation.files_of(release.plan.head)
    _, prepared = release.prepare()
    facts = release.simulation.facts
    made, files = facts.commits[prepared.commit], release.simulation.files_of(prepared.commit)
    assert (made.parent, made.message, made.signed) == (head, "chore(release): set new 'v0.15.0'\n", False)
    assert {name for name in files.keys() | before.keys() if files.get(name) != before.get(name)} == {
        VERSION, ROOT, RECORD, NEW_ARCHIVE, OLD_ARCHIVE}
    assert OLD_ARCHIVE not in files
    assert facts.blobs[files[VERSION].object_id] == RELEASED == (release.root / VERSION).read_bytes()
    assert (facts.refs[MAIN], facts.refs[RELEASE_TAG]) == (prepared.commit, prepared.tag)
    assert release.simulation.queries(release.root).status() == ()


def test_every_version_source_is_in_the_commit(curated: Preparations) -> None:
    """Each in its release form, `version.txt` written last."""
    curated.with_package()
    _, prepared = curated.prepare()
    package = curated.simulation.files_of(prepared.commit)["package.json"]
    assert curated.simulation.facts.blobs[package.object_id] == PACKAGE.replace(b"-SNAPSHOT", b"")
    assert [name for _kind, name in curated.recorder.events] == ["package.json", VERSION, TAG_MESSAGE]


def test_the_tag_reads_as_an_unvalidated_release(release: Preparations) -> None:
    """Its message is exact, saved beside the record, and its tagger is the user at the instant the release started."""
    transaction, prepared = release.prepare()
    tag = parse_tag(release.simulation.facts.tags[prepared.tag])
    assert (tag.target, tag.name, tag.message) == (prepared.commit, "v0.15.0", MESSAGE)
    assert eligibility(tag.message) is Eligibility.UNVALIDATED
    assert transaction.record.started == "2026-12-16T10:15:03+01:00"
    assert tag.tagger == "Release User <user@example.invalid> 1797412503 +0100"
    assert (release.home / directory_name(transaction.identifier) / TAG_MESSAGE).read_bytes() == MESSAGE.encode()


def test_every_write_is_an_intent_in_the_order_of_the_design(release: Preparations) -> None:
    """The versions, the changelog, the commit, the branch, the index and the tag, all applied."""
    release.with_archives()
    release.prepare()
    kinds = [IntentKind.DOMAIN, IntentKind.DOMAIN, IntentKind.COMMIT, IntentKind.BRANCH, IntentKind.INDEX, IntentKind.TAG]
    assert _states(release.disk()) == [(kind, IntentState.APPLIED) for kind in kinds]
    assert [name for _kind, name in release.recorder.events] == [
        VERSION, "CHANGELOG.new.md", ROOT, "CHANGELOG.provenance.json", "CHANGELOG.old.md", TAG_MESSAGE]


def test_a_domain_is_marked_started_before_its_evidence(release: Preparations) -> None:
    """A stop just after the evidence appears finds it due; its name is recorded once the domain is written."""
    started: list[tuple[str, int, int]] = []

    def observe(name: str, _content: bytes | None) -> bool:
        if name == "manifest.json":
            record = release.disk()
            assert _states(record)[-1] == (IntentKind.DOMAIN, IntentState.POSSIBLY_APPLIED)
            started.append((record.intents[-1].element, len(record.intents), len(record.evidence)))
        return False

    transaction = release.begin()
    release.recorder.fail_evidence = observe
    prepare_release(transaction, release.plan, release.ports())
    assert list(dict.fromkeys(started)) == [("version", 1, 0), ("changelog", 2, 1)]
    for held in transaction.record.evidence:
        manifest = EvidenceManifest.decode((release.home / held.name / "manifest.json").read_bytes())
        assert (manifest.owner, manifest.target, manifest.state) == (transaction.identifier, "0.15.0", EvidenceState.COMPLETE)


def test_a_curated_changelog_is_not_written(curated: Preparations) -> None:
    """The version sources are the only domain."""
    _, prepared = curated.prepare()
    assert [name for _kind, name in curated.recorder.events] == [VERSION, TAG_MESSAGE]
    assert [held.domain for held in curated.disk().evidence] == ["version"]
    assert curated.simulation.files_of(prepared.commit)[ROOT] == curated.simulation.files_of(curated.plan.head)[ROOT]


def test_the_tag_is_checked_again_and_created_in_one_critical_section(curated: Preparations) -> None:
    """The tags are listed after the mutex is taken, and it is free again once the tag exists."""
    curated.prepare()
    calls = [call[0] for call in curated.project.calls]
    inside = calls[calls.index("mutex") + 1:calls.index("released")]
    assert inside[-1] == "create"
    assert "tag_records" in inside
    assert "move" in calls[:calls.index("mutex")]


@pytest.mark.parametrize("name", ["v0.15.0", "0.15.0"])
def test_a_tag_of_either_spelling_created_meanwhile_stops_the_release(curated: Preparations, name: str) -> None:
    """Another worktree won the name: its tag stays, and this release is undone."""
    simulation, before = curated.simulation, curated.state()

    def publish() -> None:
        simulation.point(f"refs/tags/{name}", curated.plan.head)
        curated.in_mutex = None

    curated.in_mutex = publish
    error = curated.fails()
    assert error.exit_code == 1
    assert f"tag {name} already names it" in str(error)
    files, index, refs = curated.state()
    assert (files, index) == before[:2]
    assert refs == {**before[2], f"refs/tags/{name}": curated.plan.head}


def test_the_first_record_holds_what_the_plan_was_made_from(curated: Preparations) -> None:
    """The plan, the caller's identifier, the tag names found free, and only the work the option allowed."""
    (curated.root / "notes.txt").write_bytes(b"edited\n")
    curated.planned(InvocationRequest(invocation=INVOCATION, allow_unrelated_dirty=True))
    curated.begin()
    record, plan = curated.disk(), curated.plan
    entry = curated.simulation.index(curated.root)["notes.txt"]
    assert (record.state, record.invocation, record.tooling) == (State.PREPARING, INVOCATION, "v0.14.0-4-gabc1234")
    assert (record.original.head, record.original.absent_tags) == (plan.head, ("v0.15.0", "0.15.0"))
    assert (record.target.version, record.target.tag, record.target.date) == ("0.15.0", "v0.15.0", "2026-12-16")
    assert record.target.text_digest == hashlib.sha256(b"Groundhog Signs the Ledger\n\nThe ledger is signed.\n").hexdigest()
    assert record.kept == (KeptPath("notes.txt", ".M", entry, hashlib.sha256(b"edited\n").hexdigest()),)
    assert (record.paths, record.fingerprint) == (plan.owned, plan.tooling)


def test_the_gate_entry_lists_the_differences_the_release_left(curated: Preparations) -> None:
    """Staged and unstaged work is there with its digests, untracked files are not, and the release's own files are clean."""
    (curated.root / "notes.txt").write_bytes(b"edited\n")
    (curated.root / "extra.txt").write_bytes(b"untracked\n")
    staged = IndexEntry(FILE_MODE, "9" * 40)
    curated.simulation.stage(curated.root, {**curated.simulation.index(curated.root), "gone.txt": staged})
    curated.planned(InvocationRequest(allow_unrelated_dirty=True))
    curated.prepare()
    entry = curated.disk().gate_entry
    assert entry is not None
    assert [(kept.path, kept.code, kept.digest) for kept in entry] == [
        ("gone.txt", "AD", None), ("notes.txt", ".M", hashlib.sha256(b"edited\n").hexdigest())]
    assert curated.simulation.index(curated.root)["gone.txt"] == staged


def test_the_record_is_complete_before_the_lock_is_left(curated: Preparations) -> None:
    """The gate entry, the build and the digest of the token come first, then the state, then the capability."""
    seen: list[tuple[State, bool, bool, bool, LockState]] = []
    declared = curated.plan.context.artifacts  # resolved once: this reads the lock after each of some twenty writes
    artifacts = PreparedArtifacts(declared.project, declared.destination)
    curated.writes.after = lambda record: seen.append((
        record.state, record.gate_entry is not None and record.owner == OWNER, record.token_digest is not None, record.capability is not None,
        inspect_lock(artifacts).state))
    transaction, prepared = curated.prepare()
    held = LockState.HELD
    assert seen[-3:] == [(State.PREPARING, True, True, False, held), (State.AWAITING_GATE, True, True, False, held),
                         (State.AWAITING_GATE, True, True, True, held)]
    lock, record = curated.lock(), curated.disk()
    assert (lock.state, lock.handoff) == (LockState.RETAINED, transaction.identifier)
    assert (prepared.token, record.token_digest) == (TOKEN, hashlib.sha256(TOKEN.encode()).hexdigest())
    assert TOKEN not in record.encode().decode() + repr(prepared)


def test_the_admission_file_proves_which_attempt_was_recorded(curated: Preparations) -> None:
    """It appears after the first record and before any other write, and holds the transaction id."""
    curated.planned(InvocationRequest(admission_file=str(curated.home / "a.admission.1.txt"), invocation=INVOCATION))
    transaction = curated.begin()
    assert not (curated.home / "a.admission.1.txt").exists()
    prepare_release(transaction, curated.plan, curated.ports())
    assert (curated.home / "a.admission.1.txt").read_text(encoding="ascii") == f"{transaction.identifier}\n"
    assert curated.recorder.events[0] == ("write", "a.admission.1.txt")


@pytest.mark.parametrize("name", ["A/a.admission.txt", "A/.reviews/below/a.admission.txt", "A/.reviews/admission.txt", "A/.reviews/a.release-x"])
def test_an_admission_file_elsewhere_is_refused_before_the_record(curated: Preparations, name: str) -> None:
    """A relative name is read from the caller's directory; only the caller's own `a.*` names in the artifact home pass."""
    curated.planned(InvocationRequest(admission_file=name))
    with pytest.raises(PreparationError, match="must be directly in") as caught:
        curated.begin()
    assert (caught.value.exit_code, curated.writes.versions) == (INVALID, [])


def test_an_admission_file_is_never_replaced(curated: Preparations) -> None:
    """One that exists is refused; one that appears after the record undoes the release and stays."""
    path = curated.home / "a.admission.txt"
    curated.planned(InvocationRequest(admission_file=str(path)))
    transaction = curated.begin()
    path.write_bytes(b"theirs\n")
    with pytest.raises(PreparationError, match="already exists") as caught:
        prepare_release(transaction, curated.plan, curated.ports())
    assert (caught.value.exit_code, curated.disk().state) == (1, State.RESTORED)
    with pytest.raises(PreparationError, match="already exists") as refused:
        curated.begin()
    assert (refused.value.exit_code, path.read_bytes()) == (INVALID, b"theirs\n")


def test_a_signed_release_never_prompts_without_a_console(curated: Preparations) -> None:
    """The sandbox has no console; the commit is signed and the tag is not."""
    curated.simulation.facts.signing = SigningReadiness(required=True)
    curated.prepare()
    call = next(call for call in curated.project.calls if call[0] == "commit")
    assert call[4:] == ("signed",)


def test_a_failure_after_the_lock_was_left_is_undone_the_same_way(curated: Preparations) -> None:
    """The lock comes back with the capability of the record, and the project is as it was."""
    before = curated.state()
    transaction, _ = curated.prepare()
    again = regain(transaction)
    assert (again.record, curated.lock().state) == (curated.disk(), LockState.HELD)
    error = undo(again, OSError("the handoff could not be written"), curated.ports().access)
    assert (error.exit_code, curated.disk().state, curated.lock().state) == (1, State.RESTORED, LockState.ABSENT)
    assert error.diagnostics[0] == "the release stopped: the handoff could not be written"
    assert error.diagnostics[-1] == "release outcome: restored v0.15.0 (status 1)"
    assert curated.state() == before


def _lose_record(release: Preparations, identifier: str) -> None:
    """Make the record unreadable."""
    (release.home / directory_name(identifier) / "record.json").write_bytes(b"{}")


def _lose_lock(release: Preparations, identifier: str) -> None:
    """Keep the lock for the same transaction with a capability the record does not hold."""
    del identifier
    record = release.disk()
    assert record.capability is not None
    path = release.lock().path
    path.write_bytes(path.read_bytes().replace(record.capability.encode(), b"00" * 32))


@pytest.mark.parametrize("lose", [_lose_record, _lose_lock])
def test_a_lock_that_cannot_be_taken_back_leaves_the_release_awaiting(curated: Preparations, lose: Callable[[Preparations, str], None]) -> None:
    """Nothing is restored, and the report names the release and the command that settles it."""
    transaction, _ = curated.prepare()
    after = curated.state()
    lose(curated, transaction.identifier)
    with pytest.raises(PreparationError, match=r"still awaits its gate; once this build has ended, recover it with crel") as caught:
        regain(transaction)
    assert caught.value.exit_code == INCOMPLETE
    assert transaction.identifier in str(caught.value)
    assert (transaction.record.state, curated.lock().state, curated.state()) == (State.AWAITING_GATE, LockState.RETAINED, after)


def test_notices_of_the_writes_reach_the_caller(curated: Preparations) -> None:
    """A leftover of an earlier finished transition is removed with a notice."""
    transaction = curated.begin()
    done = EvidenceManifest("standalone", "0.14.0", EvidenceState.COMPLETE, "2026-12-15T10:00:00+01:00", ())
    residue = curated.home / "a.version-transition.20261215T100000+0100-1"
    residue.mkdir()
    (residue / "manifest.json").write_bytes(done.encode())
    prepared = prepare_release(transaction, curated.plan, curated.ports())
    assert len(prepared.notices) == 1
    assert str(residue) in prepared.notices[0]


def test_production_binds_the_real_adapters(curated: Preparations) -> None:
    """On the project of the invocation, with a fresh token for each release."""
    context = curated.plan.context
    ports = PreparationPorts.of(context, OWNER)
    assert ports.committer.objects == GitObjects(context.git, curated.root)
    assert ports.access is ports.committer.access
    tokens = {replace(ports).token() for _ in range(2)}
    assert [len(token) for token in tokens] == [32, 32]


# eof
