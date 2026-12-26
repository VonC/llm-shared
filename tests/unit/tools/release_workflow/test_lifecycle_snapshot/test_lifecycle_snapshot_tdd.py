"""The next snapshot: where it starts, the version a level leads to, what is asked and when, and what is committed.

Step 12 of v0.14.0 build-release-lifecycle. Each row of the design's snapshot
table has its test here, in the inputs' tests or in those of the failures.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.git_write_simulation import MAIN
from tests.unit.tools.release_workflow.lifecycle_support import (
    ID,
    INVOCATION,
    first_record,
    record_at,
)
from tests.unit.tools.release_workflow.minimum_support import (
    AMBIGUOUS,
    NAMESPACE,
    UNVALIDATED,
)
from tests.unit.tools.release_workflow.snapshot_support import (
    SNAPSHOT_TEXT,
    VERSION,
    Snapshots,
    snapshots,
)
from tests.unit.tools.release_workflow.version_support import run_command
from tools.release_workflow.git import GitPolicyError
from tools.release_workflow.git_queries import SigningReadiness
from tools.release_workflow.invocation import InvocationRequest
from tools.release_workflow.lifecycle.preflight import PreflightError
from tools.release_workflow.lifecycle.preparation import PreparationPorts
from tools.release_workflow.lifecycle.record import Kind, State
from tools.release_workflow.lifecycle.snapshot import (
    Choice,
    SnapshotCommand,
    next_target,
)
from tools.release_workflow.lifecycle.snapshot_inputs import Asker
from tools.release_workflow.lifecycle.transaction import RECORD_NAME, directory_name
from tools.release_workflow.operation_lock import LockState
from tools.release_workflow.sources.model import VersionToken

if TYPE_CHECKING:
    from collections.abc import Callable

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

INVALID = 2
SECOND = 2
HISTORICAL = "Release\n"
PACKAGE = b'{\n  "name": "a",\n  "version": "0.15.0-SNAPSHOT"\n}\n'
NPM_INI = b"[changelog]\nmode = curated\n[source:npm]\nform = snapshot\n"
LIMIT = 7000
NEXT = "0.16.0-SNAPSHOT"


@pytest.fixture
def project(git_sandbox: GitSandbox, lock_facts: LockFacts) -> Snapshots:
    """A project at 0.15.0-SNAPSHOT after a validated `v0.14.0`."""
    return snapshots(git_sandbox, lock_facts)


# The version a level leads to.


def _target(current: str, highest: str | None, level: str) -> str:
    """Return the target as text."""
    return str(next_target(VersionToken.parse(current), None if highest is None else VersionToken.parse(highest), level))


@pytest.mark.parametrize(("current", "highest", "level", "target"), [
    ("0.15.0", "0.15.0", "patch", "0.15.1"), ("0.15.0", "0.15.0", "minor", "0.16.0"), ("0.15.0", "0.15.0", "major", "1.0.0"),
    ("0.14.1-SNAPSHOT", "0.14.0", "minor", "0.15.0"), ("0.15.0-SNAPSHOT", "0.14.0", "major", "1.0.0"),
    ("0.14.0", "0.15.0", "patch", "0.15.1"), ("0.0.1-SNAPSHOT", None, "minor", "0.1.0"), ("0.0.1-SNAPSHOT", None, "major", "1.0.0"),
    ("0.0.0", None, "patch", "0.0.1"), ("1.9.9", "1.9.9", "minor", "1.10.0"), ("0.15.0-SNAPSHOT", "0.14.0", "0.15.1-SNAPSHOT", "0.15.1"),
    ("0.15.0-SNAPSHOT", None, "3.2.1-SNAPSHOT", "3.2.1"),
])
def test_a_level_counts_from_the_highest_release(current: str, highest: str | None, level: str, target: str) -> None:
    """One number is raised and the smaller ones go to zero; without a release the base is `0.0.0`."""
    assert _target(current, highest, level) == f"{target}-SNAPSHOT"


@pytest.mark.parametrize(("current", "highest", "level", "message"), [
    ("0.15.0-SNAPSHOT", "0.14.0", "minor", "0.15.0-SNAPSHOT is not higher than the current version 0.15.0-SNAPSHOT"),
    ("0.0.1-SNAPSHOT", None, "patch", "0.0.1-SNAPSHOT is not higher than the current version 0.0.1-SNAPSHOT"),
    ("0.15.0", "0.15.0", "0.15.0-SNAPSHOT", "0.15.0-SNAPSHOT is not higher than the current version 0.15.0"),
    ("0.14.0", "0.15.0", "0.14.1-SNAPSHOT", "0.14.1-SNAPSHOT is not higher than the release 0.15.0"),
    ("0.14.0-SNAPSHOT", "0.15.0", "0.15.0-SNAPSHOT", "0.15.0-SNAPSHOT is not higher than the release 0.15.0"),
])
def test_a_target_that_is_not_higher_is_refused(current: str, highest: str | None, level: str, message: str) -> None:
    """Neither the current version nor the highest release may be reached again."""
    with pytest.raises(PreflightError) as caught:
        _target(current, highest, level)
    assert message in str(caught.value)
    assert caught.value.exit_code == INVALID


# Where a snapshot starts.


@pytest.mark.parametrize(("tag", "message"), [("v0.15.0", None), ("0.15.0", None), ("v0.15.0", HISTORICAL), ("0.15.0", HISTORICAL)])
def test_a_release_with_its_eligible_tag_starts_a_snapshot(project: Snapshots, tag: str, message: str | None) -> None:
    """Validated or historical, in either spelling."""
    project.at("0.15.0 -- Lantern")
    if message is None:
        project.tag(tag)
    else:
        project.tag(tag, message)
    assert project.committed("minor") == "0.16.0-SNAPSHOT"


@pytest.mark.parametrize(("base", "said"), [("v0.14.0", "0.15.0-SNAPSHOT after v0.14.0"), (None, "0.15.0-SNAPSHOT after no release")])
def test_a_choice_names_its_release(base: str | None, said: str) -> None:
    """A message that compares two choices shows the one part that differs."""
    assert str(Choice(VersionToken.parse("0.15.0-SNAPSHOT"), base)) == said


@pytest.mark.parametrize(("tag", "message", "found"), [
    ("v0.15.0", UNVALIDATED, "v0.15.0 is unvalidated"), ("0.15.0", UNVALIDATED, "0.15.0 is unvalidated"),
    ("v0.15.0", AMBIGUOUS, "v0.15.0 is ambiguous"), (None, "", "HEAD reaches no such tag"),
])
def test_a_release_without_an_eligible_tag_cannot_start(project: Snapshots, tag: str | None, message: str, found: str) -> None:
    """The refusal names the release and what was found."""
    project.at("0.15.0 -- Lantern")
    if tag is not None:
        project.tag(tag, message)
    refusal = project.refused("minor")
    assert "holds 0.15.0, so the next snapshot needs the validated release v0.15.0 or 0.15.0" in refusal
    assert found in refusal


def test_a_release_tagged_where_head_does_not_reach_cannot_start(project: Snapshots) -> None:
    """The tag exists, on another line of commits."""
    project.at("0.15.0 -- Lantern")
    project.tag("v0.15.0", on=project.elsewhere())
    assert "HEAD reaches no such tag" in project.refused("minor")


def test_a_higher_release_is_the_base_of_an_older_form(project: Snapshots) -> None:
    """`0.14.0` in `version.txt` with `v0.15.0` reachable gives 0.15.1."""
    project.at("0.14.0 -- Lantern")
    project.tag("v0.15.0")
    assert project.committed("patch") == "0.15.1-SNAPSHOT"


def test_a_snapshot_follows_another_once(project: Snapshots) -> None:
    """From 0.14.1 a minor gives 0.15.0, and a second one is refused, since that release is already prepared."""
    project.at("0.14.1-SNAPSHOT -- Lantern")
    assert project.committed("minor") == "0.15.0-SNAPSHOT"
    project.release.writes.versions.clear()
    assert "0.15.0-SNAPSHOT is not higher than the current version" in project.refused("minor")


def test_a_snapshot_needs_no_tag(project: Snapshots) -> None:
    """Without any release, a snapshot goes to an explicit version, and a level counts from zero."""
    project.simulation.point("refs/tags/v0.14.0", None)
    assert project.committed("0.15.1-SNAPSHOT") == "0.15.1-SNAPSHOT"
    assert project.committed("major") == "1.0.0-SNAPSHOT"


@pytest.mark.parametrize("name", ["0.16.0", "v0.16.0"])
@pytest.mark.parametrize("message", [UNVALIDATED, HISTORICAL])
def test_a_reserved_version_is_refused(project: Snapshots, name: str, message: str) -> None:
    """Whatever its spelling and its class, and wherever it is."""
    project.tag(name, message, on=project.elsewhere())
    assert f"version 0.16.0 is reserved: tag {name} already names it" in project.refused(NEXT)


def test_ineligible_releases_are_no_base(project: Snapshots) -> None:
    """An unvalidated release HEAD reaches counts for nothing but its own version."""
    project.at("0.14.1-SNAPSHOT -- Lantern")
    project.tag("v0.17.0", UNVALIDATED)
    assert project.committed("minor") == "0.15.0-SNAPSHOT"


def _detached(project: Snapshots) -> None:
    project.simulation.detach(project.root)


def _rebasing(project: Snapshots) -> None:
    project.simulation.facts.operations[project.root.resolve()] = "rebase"


def _pending(project: Snapshots) -> None:
    directory = project.root / ".reviews" / directory_name(ID)
    directory.mkdir(parents=True)
    (directory / RECORD_NAME).write_bytes(first_record(project.root).encode())


def _nobody(project: Snapshots) -> None:
    project.simulation.fail("identities", GitPolicyError("Please tell me who you are"))


def _unsigned(project: Snapshots) -> None:
    project.simulation.facts.signing = SigningReadiness(required=True, problem="the key is missing")


def _reused(project: Snapshots) -> None:
    directory = project.root / ".reviews" / directory_name(ID)
    directory.mkdir(parents=True)
    (directory / RECORD_NAME).write_bytes(replace(record_at(project.root, State.RESTORED), invocation=INVOCATION).encode())
    project.request = InvocationRequest(invocation=INVOCATION)


_REFUSED_STARTS = pytest.mark.parametrize(("arrange", "message"), [
    (_detached, "HEAD is detached"), (_rebasing, "a rebase is in progress"), (_pending, f"the release {ID} of v0.15.0 is pending"),
    (_nobody, "Please tell me who you are"), (_unsigned, "the key is missing"), (_reused, f"already belongs to {ID}"),
], ids=["detached", "rebase", "pending", "identity", "signing", "invocation"])


@_REFUSED_STARTS
def test_a_refused_start_asks_nothing_and_fetches_nothing(project: Snapshots, arrange: Callable[[Snapshots], None], message: str) -> None:
    """The person is not asked for a text that could not be used, and the tooling is left as it is."""
    project.requires("0.14.5")
    project.answers = []
    arrange(project)
    assert message in project.refused()
    assert (project.questions, "fetch_tags" in project.names()) == ([], False)


@pytest.mark.parametrize("name", [VERSION, "package.json"])
def test_a_dirty_version_source_is_refused(project: Snapshots, name: str) -> None:
    """The file is named, and `--allow-unrelated-dirty` would not change it."""
    project.release.project.commit({"package.json": PACKAGE, ".release.ini": NPM_INI})
    (project.root / name).write_bytes((project.root / name).read_bytes() + b"\n")
    project.request = InvocationRequest(allow_unrelated_dirty=True)
    assert f"files the snapshot writes or reads differ from the last commit: {name} (.M)" in project.refused(NEXT)


def test_a_missing_version_file_is_refused(project: Snapshots) -> None:
    """A snapshot never invents a first version, and asks nothing about it."""
    (project.root / VERSION).unlink()
    project.answers = []
    assert "version.txt does not exist" in project.refused()


# The commit.


def test_every_source_moves_in_one_commit(project: Snapshots) -> None:
    """The subject, the owned paths alone, the text kept, the unrelated work left where it was, and no tag touched."""
    project.release.project.commit({"package.json": PACKAGE, ".release.ini": NPM_INI, "staged.txt": b"old\n"})
    files, index, refs = project.release.state()
    (project.root / "notes.txt").write_bytes(b"changed\n")
    staged = project.simulation.hashed("staged.txt", b"new\n")
    (project.root / "staged.txt").write_bytes(b"new\n")
    project.simulation.stage(project.root, {**index, "staged.txt": replace(index["staged.txt"], object_id=staged)})
    result = project.run(NEXT)
    assert result.status == 0, result.diagnostics
    after, entries, now = project.release.state()
    commit = project.simulation.facts.commits[now[MAIN]]
    assert (commit.message, commit.parent, commit.signed) == ("chore(release): prepare for new '0.16.0-SNAPSHOT'\n", refs[MAIN], False)
    assert after == {**files, VERSION: SNAPSHOT_TEXT.replace(b"0.15.0", b"0.16.0"), "package.json": PACKAGE.replace(b"0.15.0", b"0.16.0"),
                     "notes.txt": b"changed\n", "staged.txt": b"new\n"}
    made, before = project.simulation.files_of(now[MAIN]), project.simulation.files_of(refs[MAIN])
    assert {name for name in made if made[name] != before.get(name)} == {VERSION, "package.json"}
    assert entries["staged.txt"].object_id == staged
    assert {name: ref for name, ref in now.items() if name != MAIN} == {name: ref for name, ref in refs.items() if name != MAIN}
    assert not {"tag", "create", "delete", "delete_all"}.intersection(project.names())
    assert "left out of the snapshot: notes.txt (.M)" in result.diagnostics
    assert "version.txt version: 0.15.0-SNAPSHOT -> 0.16.0-SNAPSHOT" in result.diagnostics


def test_the_record_is_finished_and_the_lock_free(project: Snapshots) -> None:
    """A snapshot is a transaction without a gate, a tag, a date or, here, an owner."""
    project.request = InvocationRequest(invocation=INVOCATION, admission_file=str(project.root / ".reviews/a.admission.txt"))
    project.committed(NEXT)
    record = project.release.disk()
    assert (record.kind, record.state, record.owner, record.invocation) == (Kind.SNAPSHOT, State.COMMITTED, None, INVOCATION)
    assert (record.target.version, record.target.tag, record.target.date, record.original.branch) == ("0.16.0-SNAPSHOT", None, None, "main")
    assert project.release.lock().state is LockState.ABSENT
    assert (project.root / ".reviews/a.admission.txt").read_text(encoding="ascii") == f"{record.transaction}\n"


def test_the_tags_are_read_again_until_the_branch_moved(project: Snapshots) -> None:
    """One section of the repository mutex holds the last reading of the tags and the move."""
    project.committed(NEXT)
    names = project.names()
    start, end = names.index("mutex"), names.index("released")
    assert names[start + 1:end] == ["tag_records", "tag_records", "move"]
    assert names.count("mutex") == 1


def test_a_snapshot_is_made_on_any_branch(project: Snapshots) -> None:
    """The branch of HEAD moves, and `main` stays."""
    project.simulation.switch("refs/heads/develop")
    main = project.simulation.facts.refs[MAIN]
    project.committed(NEXT)
    assert project.simulation.facts.refs[MAIN] == main
    assert project.simulation.facts.commits[project.simulation.facts.refs["refs/heads/develop"]].parent == main
    assert project.release.disk().original.branch == "develop"


def test_a_required_signature_is_asked_for(project: Snapshots) -> None:
    """And a setting that asks for signed tags changes nothing: no tag is made."""
    project.simulation.facts.signing = SigningReadiness(required=True)
    project.simulation.facts.tag_signing = "tag.gpgSign"
    project.committed(NEXT)
    assert project.simulation.facts.commits[project.simulation.facts.refs[MAIN]].signed


# The title and the notes.


@pytest.mark.parametrize(("payload", "text"), [
    ("Next", b"0.16.0-SNAPSHOT -- Next\n\nThe ledger is signed.\n"), ("Next\r\n", b"0.16.0-SNAPSHOT -- Next\n\nThe ledger is signed.\n"),
    ("Ne\txt\n\n- one\n\n- two\n", b"0.16.0-SNAPSHOT -- Ne\txt\n\n- one\n\n- two\n"),
])
def test_a_payload_replaces_the_text_in_the_same_write(project: Snapshots, payload: str, text: bytes) -> None:
    """One write of `version.txt` holds the version, the title and the notes."""
    project.payload = payload
    project.committed(NEXT)
    assert project.text == text
    assert project.release.recorder.events == [("write", VERSION)]


def test_what_is_replaced_is_reported(project: Snapshots) -> None:
    """By field, never the text."""
    project.payload = "Next\nnotes\n"
    diagnostics = project.run(NEXT).diagnostics
    assert "version.txt: new title" in diagnostics
    assert "version.txt: new notes" in diagnostics


def test_a_console_is_asked_once_and_its_answers_are_written_as_typed(project: Snapshots) -> None:
    """The level, the title and the notes, before the lock and never again under it."""
    project.answers = [NEXT, " Next one ", ("- one", " - two ")]
    assert project.committed() == "0.16.0-SNAPSHOT"
    assert project.questions == ["Level", "title", "notes"]
    assert project.text == b"0.16.0-SNAPSHOT --  Next one \n- one\n - two \n"


def test_empty_console_answers_keep_the_text(project: Snapshots) -> None:
    """Only the version changes."""
    project.answers = ["", ()]
    project.committed(NEXT)
    assert project.text == SNAPSHOT_TEXT.replace(b"0.15.0", b"0.16.0")


# The size of the title, which a handoff must carry.


@pytest.mark.parametrize("kept", [True, False], ids=["kept", "replaced"])
def test_a_title_at_the_limit_is_committed(project: Snapshots, *, kept: bool) -> None:
    """A percent sign counts twice, as the batch file writes it."""
    _titled(project, "t" * (LIMIT - 2) + "%", kept=kept)
    project.committed(NEXT)


@pytest.mark.parametrize("kept", [True, False], ids=["kept", "replaced"])
def test_a_title_over_the_limit_is_refused_without_a_fetch(project: Snapshots, *, kept: bool) -> None:
    """A snapshot never commits a title its handoff must refuse."""
    project.requires("0.14.5")
    _titled(project, "t" * (LIMIT - 1) + "%", kept=kept)
    assert "is too long for a batch file: 7001 UTF-16 code units once encoded" in project.refused(NEXT)
    assert "fetch_tags" not in project.names()


def _titled(project: Snapshots, title: str, *, kept: bool) -> None:
    """Commit this title, or give it as the new one."""
    if kept:
        project.at(f"0.15.0-SNAPSHOT -- {title}")
    else:
        project.payload = title


def test_a_title_that_grew_is_refused_under_the_lock(project: Snapshots, monkeypatch: pytest.MonkeyPatch) -> None:
    """The kept title is measured again, before any record."""

    def grow() -> None:
        project.at("0.15.0-SNAPSHOT -- " + "t" * (LIMIT + 1))

    _when_locked(project, grow, monkeypatch)
    result = project.run(NEXT)
    assert result.status == INVALID
    assert "is too long for a batch file" in result.diagnostics[-1]
    assert (project.release.writes.versions, project.release.lock().state) == ([], LockState.ABSENT)


def _when_locked(project: Snapshots, change: Callable[[], None], patch: pytest.MonkeyPatch) -> None:
    """Change the project at the second reading of the branch, which comes under the lock."""
    before, readings = project.simulation.facts.before, list[str]()

    def watched(operation: str, *details: str) -> None:
        before(operation, *details)
        if operation == "symbolic_head":
            readings.append(operation)
            if len(readings) == SECOND:
                change()

    patch.setattr(project.simulation.facts, "before", watched)


# The fetch of the tooling's tags.


@pytest.fixture(params=[False, True], ids=["separate", "shared"])
def below(request: pytest.FixtureRequest, git_sandbox: GitSandbox, lock_facts: LockFacts) -> Snapshots:
    """A project below its minimum until the fetch, its tooling of its own repository or sharing the project's."""
    found = snapshots(git_sandbox, lock_facts, shared=bool(request.param))
    found.requires("0.14.5")
    return found


@pytest.mark.parametrize(("answers", "payload", "message"), [
    (["next"], None, "is not a level"), (["minor", "   "], None, "the new title from the console is blank"),
    (["minor", "", (" ",)], None, "the new notes from the console are blank"), (["minor"], "\t\nnotes\n", "the new title from the payload is blank"),
    (None, "Title\n \n", "the new notes from the payload are blank"), (None, None, "a snapshot needs a level"),
])
def test_an_input_that_is_refused_prevents_the_fetch(below: Snapshots, answers: list[str | tuple[str, ...]] | None, payload: str | None,
                                                     message: str) -> None:
    """No tag, no private ref, and nothing written, in either layout."""
    below.answers, below.payload = None if answers is None else list(answers), payload
    assert message in below.refused(*(["minor"] if payload == "Title\n \n" else []))
    assert "fetch_tags" not in below.names()


@pytest.mark.parametrize("answers", [["Next", ("- one",)], ["", ()]], ids=["replaced", "kept"])
def test_a_valid_input_is_asked_before_the_only_fetch(below: Snapshots, answers: list[str | tuple[str, ...]]) -> None:
    """Each question comes once, the tags are fetched once, and no private tag stays."""
    below.answers = list(answers)
    below.committed(NEXT)
    names = below.names()
    assert (below.questions, names.count("fetch_tags")) == (["title", "notes"], 1)
    assert names.index("signing_readiness") < names.index("fetch_tags") < names.index("status")
    assert not [name for name in below.simulation.facts.refs if name.startswith(NAMESPACE)]


def test_the_private_tags_are_no_base(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """llm-shared fetches its own tags in private, so the base and the target come from the local ones."""
    found = snapshots(git_sandbox, lock_facts, shared=True)
    found.at("0.14.0 -- Lantern")
    found.requires("0.14.5")
    before = {name for name in found.simulation.facts.refs if name.startswith("refs/tags/")}
    assert found.committed("patch") == "0.14.1-SNAPSHOT"
    assert {name for name in found.simulation.facts.refs if name.startswith("refs/tags/")} == before


def test_a_dirty_source_is_refused_after_the_fetch(below: Snapshots) -> None:
    """The managed paths come from the declarations, which only a satisfied minimum lets the engine read."""
    (below.root / VERSION).write_bytes(SNAPSHOT_TEXT + b"more\n")
    result = below.run(NEXT)
    assert (result.status, below.release.writes.versions) == (INVALID, [])
    assert "differ from the last commit: version.txt" in result.diagnostics[-1]
    assert below.names().count("fetch_tags") == 1


def test_the_shipped_boundaries_are_the_real_ones() -> None:
    """The project's own writers and the questions of the console."""
    ports = SnapshotCommand().ports
    assert (ports.preparation, ports.ask) == (PreparationPorts.of, Asker())


@pytest.mark.parametrize("level", ["minor", None])
def test_the_shipped_handler_reaches_the_command(git_sandbox: GitSandbox, level: str | None) -> None:
    """The public registry runs it on the real adapters, which find no identity here: status 2, and no trace."""
    project = git_sandbox.home / "A"
    (project / VERSION).write_bytes(SNAPSHOT_TEXT)
    run = run_command(git_sandbox, ["snapshot"] if level is None else ["snapshot", level])
    assert (run.status, run.out, (project / ".reviews").exists()) == (INVALID, "", False)
    assert run.err.startswith("snapshot failed: Git exited 1")
    assert (project / VERSION).read_bytes() == SNAPSHOT_TEXT


# eof
