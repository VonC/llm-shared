"""Every place a release can fail before its gate: what was written is undone at once, in the same process.

Step 9 of v0.14.0 build-release-lifecycle. One test per kind of boundary: the
files of both domains, their evidence, the record, and Git's writes, each
failing before its effect or after it. A successful run counts the boundaries
first, so a new one cannot be missed. The last test ends the process instead,
and settles the release with `recover` in another one.

A boundary that depends on the files uses the release that has them all. The
others use the smallest one, since each test runs a whole release and undoes it.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.git_write_simulation import FILE_MODE, MAIN
from tests.unit.tools.release_workflow.lifecycle_support import OWNER, Stopped
from tests.unit.tools.release_workflow.preflight_support import releasable_project
from tests.unit.tools.release_workflow.preparation_support import (
    RELEASE_TAG,
    Preparations,
)
from tools.release_workflow.git import GitPolicyError
from tools.release_workflow.git_index import IndexEntry
from tools.release_workflow.git_queries import SigningReadiness
from tools.release_workflow.lifecycle.preparation import (
    PreparationError,
    prepare_release,
)
from tools.release_workflow.lifecycle.record import (
    IntentKind,
    IntentState,
    State,
    TransactionRecord,
)
from tools.release_workflow.lifecycle.recover import RecoverCommand, RecoverPorts
from tools.release_workflow.managed_files import ManagedWriteError
from tools.release_workflow.operation_lock import (
    LockState,
    OperationLock,
    OperationLockError,
)
from tools.release_workflow.windows_process import ProcessState

if TYPE_CHECKING:
    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow.lifecycle.transaction import Transaction

VERSION, CHANGELOG = "version.txt", "CHANGELOG.md"
# `version.txt`, then four changelog files, two of them created and one deleted. The saved message of the tag comes last.
DOMAIN_WRITES = 5
RECORD_WRITES, CHANGELOG_RECORDS = 25, range(6, 10)
GIT_WRITES = ("blob", "tree", "commit", "move", "index", "tag", "create")
RESTORED, INCOMPLETE = 1, 3
_LATE_PACKAGE = b'{\n  "name": "a",\n  "version": "0.13.0"\n}\n'


@pytest.fixture
def release(git_sandbox: GitSandbox, lock_facts: LockFacts) -> Preparations:
    """A release whose changelog creates one archive and deletes another."""
    found = Preparations(releasable_project(git_sandbox), lock_facts)
    found.with_archives()
    return found


@pytest.fixture
def generated(git_sandbox: GitSandbox, lock_facts: LockFacts) -> Preparations:
    """A release of `version.txt` and of a generated changelog."""
    return Preparations(releasable_project(git_sandbox), lock_facts)


@pytest.fixture
def curated(git_sandbox: GitSandbox, lock_facts: LockFacts) -> Preparations:
    """A release that writes `version.txt` alone, for what does not depend on the files."""
    return Preparations(releasable_project(git_sandbox, curated=True), lock_facts)


def _restored(release: Preparations, before: object, error: PreparationError) -> None:
    """Require the project as it was, a finished record, a free lock and the normalized status."""
    assert error.exit_code == RESTORED, error
    assert error.diagnostics[-1] == "release outcome: restored v0.15.0 (status 1)"
    assert release.state() == before
    assert (release.disk().state, release.lock().state) == (State.RESTORED, LockState.ABSENT)


def test_the_boundaries_below_are_all_of_them(release: Preparations) -> None:
    """A run without a failure crosses exactly this many writes of each kind."""
    release.prepare()
    assert len(release.recorder.events) == DOMAIN_WRITES + 1
    assert len(release.writes.versions) == RECORD_WRITES
    # The version after those of the changelog holds the index entries of the commit, whose own intent comes next.
    first, last = CHANGELOG_RECORDS.start - 1, CHANGELOG_RECORDS.stop + 1
    elements = {number: _last_intent(release.writes.versions[number - 1]) for number in range(first, last + 1)}
    assert [number for number, element in elements.items() if element == "changelog"] == [*CHANGELOG_RECORDS, CHANGELOG_RECORDS.stop]


def _last_intent(version: bytes) -> str | None:
    """Name the element of the last write a version of the record holds."""
    intents = TransactionRecord.decode(version).intents
    return intents[-1].element if intents else None


@pytest.mark.parametrize("position", range(DOMAIN_WRITES))
def test_a_file_that_cannot_be_written(release: Preparations, position: int) -> None:
    """The version and each changelog file: created, replaced or deleted."""
    before = release.state()
    release.recorder.fail_at = position
    error = release.fails()
    assert "injected failure at" in error.diagnostics[0]
    _restored(release, before, error)


@pytest.mark.parametrize(("position", "name"), [(0, "package.json"), (1, VERSION)])
def test_a_version_source_that_cannot_be_written(curated: Preparations, position: int, name: str) -> None:
    """The first source, or the last one once the first is written."""
    curated.with_package()
    before = curated.state()
    curated.recorder.fail_at = position
    error = curated.fails()
    assert f"injected failure at write {name}" in error.diagnostics[0]
    _restored(curated, before, error)


def test_a_message_that_cannot_be_saved(curated: Preparations) -> None:
    """The commit is made, and undone."""
    before = curated.state()
    curated.recorder.fail_at = 1
    error = curated.fails()
    assert "injected failure at write tag-message.txt" in error.diagnostics[0]
    _restored(curated, before, error)


def test_every_file_goes_back_once_all_are_written(release: Preparations) -> None:
    """The created archives leave, the deleted one returns, and each other file has its original bytes."""
    before = release.state()
    release.simulation.fail("blob", OSError("injected failure of blob"))
    _restored(release, before, release.fails())


@pytest.mark.parametrize("domain", ["version", "changelog"])
@pytest.mark.parametrize("state", ["writing", "complete"])
def test_evidence_that_cannot_be_written(release: Preparations, domain: str, state: str) -> None:
    """Before the first file of a domain, or once its files are in place."""
    before, transaction = release.state(), release.begin()

    def fail(name: str, content: bytes | None) -> bool:
        intent = release.disk().intents[-1]
        return (name, intent.kind, intent.element) == ("manifest.json", IntentKind.DOMAIN, domain) and state.encode() in (content or b"")

    release.recorder.fail_evidence = fail
    _restored(release, before, _stopped(release, transaction))


def _record_fails(release: Preparations, number: int) -> None:
    """Fail one version of the record; a result this process received and could not record is recorded before the restoration."""
    before = release.state()
    release.writes.fail_at = number
    _restored(release, before, release.fails())


@pytest.mark.parametrize("number", range(2, RECORD_WRITES + 1 - len(CHANGELOG_RECORDS)))
def test_a_record_that_cannot_be_written(curated: Preparations, number: int) -> None:
    """Each version after the first, from the first domain to the capability of the lock."""
    _record_fails(curated, number)


@pytest.mark.parametrize("number", CHANGELOG_RECORDS)
def test_a_record_of_the_changelog_that_cannot_be_written(generated: Preparations, number: int) -> None:
    """The versions that only a generated changelog adds."""
    _record_fails(generated, number)


def test_a_first_record_that_cannot_be_written_starts_nothing(curated: Preparations) -> None:
    """There is no transaction to restore, and the caller still holds its lock."""
    before = curated.state()
    curated.writes.fail_at = 1
    with pytest.raises(ManagedWriteError, match="injected failure of the record"):
        curated.begin()
    assert (curated.state(), curated.writes.versions, curated.lock().state) == (before, [], LockState.HELD)


@pytest.mark.parametrize("applied", [False, True])
@pytest.mark.parametrize("operation", GIT_WRITES[:-1])
def test_a_git_write_that_fails(curated: Preparations, operation: str, *, applied: bool) -> None:
    """Refused, or reported as failed once its effect is in place; a failed signature is a failed commit."""
    before = curated.state()
    curated.simulation.fail(operation, OSError(f"injected failure of {operation}"), applied=applied)
    error = curated.fails()
    assert f"injected failure of {operation}" in error.diagnostics[0]
    _restored(curated, before, error)


def test_a_signature_that_fails_is_undone(curated: Preparations) -> None:
    """Without a console the signature was asked for with every prompt suppressed."""
    before = curated.state()
    curated.simulation.facts.signing = SigningReadiness(required=True)
    curated.simulation.fail("commit", GitPolicyError("gpg failed to sign the data"))
    error = curated.fails()
    assert "gpg failed to sign the data" in error.diagnostics[0]
    assert next(call for call in curated.project.calls if call[0] == "commit")[4:] == ("signed",)
    _restored(curated, before, error)


def test_a_refused_tag_is_undone(curated: Preparations) -> None:
    """Nothing was created, so everything before it goes back."""
    before = curated.state()
    curated.simulation.fail("create", OSError("injected failure of create"))
    _restored(curated, before, curated.fails())


def test_a_tag_created_without_an_answer_is_a_conflict(curated: Preparations) -> None:
    """Another process may have created the same object, so it stays, and nothing else is touched."""
    curated.simulation.fail("create", OSError("the answer was lost"), applied=True)
    error = curated.fails()
    held = curated.simulation.facts.refs[RELEASE_TAG]
    assert (error.exit_code, curated.disk().state) == (INCOMPLETE, State.RESTORATION_INCOMPLETE)
    assert f"git update-ref -d {RELEASE_TAG} {held}" in str(error)
    assert "at its original value" not in str(error)
    assert (curated.root / VERSION).read_bytes().startswith(b"0.15.0 --")


def _stopped(release: Preparations, transaction: Transaction) -> PreparationError:
    """Prepare a transaction already begun, which must fail."""
    with pytest.raises(PreparationError) as caught:
        prepare_release(transaction, release.plan, release.ports())
    return caught.value


def _incomplete(release: Preparations, error: PreparationError) -> None:
    """Require the normalized status, a pending record, the lock kept for it and the way on."""
    assert error.exit_code == INCOMPLETE, error
    assert "release outcome: incomplete v0.15.0 (status 3)" in error.diagnostics
    assert error.diagnostics[-1].endswith("is not finished; recover it with crel")
    record, lock = release.disk(), release.lock()
    assert (record.state.pending, lock.state, lock.handoff) == (True, LockState.RETAINED, record.transaction)


def test_a_file_edited_since_the_plan_is_left_to_its_author(release: Preparations) -> None:
    """It is found before the first write, named and never replaced."""
    transaction = release.begin()
    (release.root / CHANGELOG).write_bytes(b"mine\n")
    before = release.state()
    error = _stopped(release, transaction)
    assert f"files changed while the release was prepared: {CHANGELOG}" in error.diagnostics[0]
    assert "left alone: " in str(error)
    assert release.recorder.events == []
    _restored(release, before, error)


@pytest.mark.parametrize(("name", "content"), [("package.json", _LATE_PACKAGE), (VERSION, b"mine\n")])
def test_a_source_changed_once_the_versions_are_marked_started(curated: Preparations, name: str, content: bytes) -> None:
    """One that appears is no part of the release, one that is edited is its author's: neither is written, and nothing is committed."""
    files, index, refs = curated.state()

    def change(record: TransactionRecord) -> None:
        if record.intents and record.intents[-1].state is IntentState.POSSIBLY_APPLIED:
            (curated.root / name).write_bytes(content)

    curated.writes.after = change
    transaction = curated.begin()
    error = _stopped(curated, transaction)
    assert name in error.diagnostics[0]
    assert curated.recorder.events == []
    assert "commit" not in [call[0] for call in curated.project.calls]
    assert transaction.record.paths == curated.plan.owned
    _restored(curated, ({**files, name: content}, index, refs), error)


def test_a_source_that_appears_during_the_writes_takes_them_back(curated: Preparations) -> None:
    """The read-back finds it with another version: the written file goes back, and the new one is never touched."""
    files, index, refs = curated.state()

    def appear(name: str, _content: bytes | None) -> bool:
        if name == "manifest.json" and not (curated.root / "package.json").exists():
            (curated.root / "package.json").write_bytes(_LATE_PACKAGE)
        return False

    transaction = curated.begin()
    curated.recorder.fail_evidence = appear
    error = _stopped(curated, transaction)
    assert "verification failed" in error.diagnostics[0]
    assert curated.recorder.events == [("write", VERSION), ("write", VERSION)]
    _restored(curated, ({**files, "package.json": _LATE_PACKAGE}, index, refs), error)


def test_a_file_edited_between_the_domains_is_left_to_its_author(release: Preparations) -> None:
    """The changelog refuses to write over it and takes back what it wrote; the versions follow."""
    files, index, refs = release.state()

    def edit(position: int) -> None:
        if release.recorder.events[position] == ("write", "CHANGELOG.new.md"):
            (release.root / CHANGELOG).write_bytes(b"mine\n")

    release.recorder.after = edit
    error = release.fails()
    assert "changed since it was captured" in error.diagnostics[0]
    _restored(release, ({**files, CHANGELOG: b"mine\n"}, index, refs), error)


def test_a_file_edited_after_its_write_stops_the_commit_and_the_restoration(release: Preparations) -> None:
    """Nothing is committed; the edit is kept, named with the retained original, and nothing is put back around it."""
    head = release.plan.head

    def edit(position: int) -> None:
        if release.recorder.events[position] == ("remove", "CHANGELOG.old.md"):
            (release.root / VERSION).write_bytes(b"mine\n")

    release.recorder.after = edit
    error = release.fails()
    assert f"files changed while the release was prepared: {VERSION}" in error.diagnostics[0]
    kept = next(line for line in error.diagnostics if line.startswith("conflict: "))
    assert str(release.root / VERSION) in kept
    assert "its original is retained at" in kept
    assert (release.simulation.facts.refs[MAIN], (release.root / VERSION).read_bytes()) == (head, b"mine\n")
    _incomplete(release, error)


def test_an_owned_entry_staged_meanwhile_is_left_to_its_author(curated: Preparations) -> None:
    """The branch had moved: it goes back, with the files; the staged entry stays."""
    files, index, refs = curated.state()
    staged = IndexEntry(FILE_MODE, "9" * 40)
    transaction = curated.begin()
    curated.simulation.stage(curated.root, {**index, VERSION: staged})
    error = _stopped(curated, transaction)
    assert VERSION in error.diagnostics[0]
    _restored(curated, (files, {**index, VERSION: staged}, refs), error)


def test_a_branch_moved_meanwhile_is_left_to_its_author(curated: Preparations) -> None:
    """The files go back and the new commit stays."""
    files, index, refs = curated.state()
    transaction = curated.begin()
    simulation = curated.simulation
    theirs = simulation.store_commit(replace(simulation.facts.commits[curated.plan.head], parent=curated.plan.head))
    simulation.point(MAIN, theirs)
    _restored(curated, (files, index, {**refs, MAIN: theirs}), _stopped(curated, transaction))


def test_a_repository_kept_busy_leaves_the_branch_to_a_later_command(curated: Preparations) -> None:
    """The tag cannot be checked, nor the branch moved back, while another run holds the mutex."""
    curated.busy = True
    error = curated.fails()
    assert "still holds the repository" in error.diagnostics[0]
    assert any(line.startswith(f"not restored: {MAIN}") for line in error.diagnostics)
    _incomplete(curated, error)


def test_a_failure_while_restoring_names_each_element_and_its_copy(generated: Preparations) -> None:
    """The original that could not be put back is retained, and the rest of the steps are named too."""
    generated.simulation.fail("create", OSError("injected failure of create"))
    generated.recorder.fail_when = lambda kind, name: (kind, name) == ("write", CHANGELOG) and generated.disk().state is State.RESTORING
    error = generated.fails()
    missing = [line for line in error.diagnostics if line.startswith("not restored: ")]
    assert any(CHANGELOG in line and "its original is retained at" in line for line in missing)
    assert any(line.startswith("the restoration stopped: ") for line in error.diagnostics)
    _incomplete(generated, error)


def test_a_lock_that_cannot_be_left_undoes_the_release(curated: Preparations, monkeypatch: pytest.MonkeyPatch) -> None:
    """The record already awaits its gate; the same process still holds the lock and restores."""
    before = curated.state()
    monkeypatch.setattr(OperationLock, "retain", _unusable)
    _restored(curated, before, curated.fails())


def _unusable(*_arguments: object, **_options: object) -> None:
    """Fail as a lock whose file cannot be replaced."""
    message = "the lock file is in use"
    raise OperationLockError(message)


def test_a_project_that_cannot_be_read_is_not_called_restored(curated: Preparations) -> None:
    """Git answers nothing any more: the record keeps the release for a later command."""
    curated.simulation.fail("blob", OSError("the disk is gone"))
    transaction = curated.begin()
    curated.recorder.after = lambda _position: curated.simulation.fail("symbolic_head", OSError("Git is gone"))
    error = _stopped(curated, transaction)
    assert "nothing was restored, because the project cannot be read: Git is gone" in error.diagnostics
    assert curated.disk().state is State.PREPARING
    _incomplete(curated, error)


def test_a_lost_result_of_the_tag_is_not_guessed(curated: Preparations) -> None:
    """The result cannot be recorded, not even again: the tag may be someone else's for any later command."""
    write = curated.writes

    def fail_again(record: TransactionRecord) -> None:
        if record.intents and (record.intents[-1].kind, record.intents[-1].state) == (IntentKind.TAG, IntentState.POSSIBLY_APPLIED):
            write.failures = 2
            write.after = None

    write.after = fail_again
    error = curated.fails()
    assert error.exit_code == INCOMPLETE
    assert "another process may have created it" in str(error)


@pytest.mark.parametrize("number", range(1, RECORD_WRITES + 1 - len(CHANGELOG_RECORDS)))
def test_a_run_stopped_after_a_record_is_recovered(curated: Preparations, number: int) -> None:
    """The process ends just after each version, before what it announces; another one restores from the disk alone."""
    before = curated.state()

    def stop(_record: TransactionRecord) -> None:
        if len(curated.writes.versions) == number:
            raise Stopped

    curated.writes.after = stop
    with pytest.raises(Stopped):
        curated.prepare()
    curated.writes.after = None
    curated.facts.states.update({curated.facts.pid: ProcessState.DEAD, OWNER.pid: ProcessState.DEAD})
    curated.facts.pid += 1
    ports = curated.ports()
    result = RecoverCommand(RecoverPorts(lambda _declaration, _git: ports.access, ports.transaction))(curated.plan.context)
    assert (result.status, result.diagnostics[-1]) == (RESTORED, "release outcome: restored v0.15.0 (status 1)")
    assert (curated.state(), curated.lock().state) == (before, LockState.ABSENT)


# eof
