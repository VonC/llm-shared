"""Each check of the release preflight, refused and passed, and the plan it returns.

Step 8 of v0.14.0 build-release-lifecycle.
"""

from __future__ import annotations

import re
from datetime import UTC
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.git_write_simulation import SimulatedQueries
from tests.unit.tools.release_workflow.lifecycle_support import ID, first_record
from tests.unit.tools.release_workflow.preflight_support import (
    NOW,
    RELEASED_TAG,
    SNAPSHOT_TEXT,
    Preflights,
    releasable_project,
)
from tests.unit.tools.release_workflow.version_support import EVIDENCE_NAME
from tools.release_workflow.changelog.provenance import RECORD
from tools.release_workflow.changelog.rules import RULES_FILE
from tools.release_workflow.git import GitPolicyError
from tools.release_workflow.git_queries import SigningReadiness, StatusRecord
from tools.release_workflow.invocation import InvocationRequest
from tools.release_workflow.lifecycle.preflight import PreflightError, PreflightPorts
from tools.release_workflow.lifecycle.transaction import RECORD_NAME, directory_name
from tools.release_workflow.managed_evidence import EvidenceManifest, EvidenceState

if TYPE_CHECKING:
    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

ALLOWED = InvocationRequest(allow_unrelated_dirty=True)


@pytest.fixture
def generated(git_sandbox: GitSandbox, lock_facts: LockFacts) -> Preflights:
    """A project whose changelog the engine writes."""
    return Preflights(releasable_project(git_sandbox), lock_facts)


@pytest.fixture
def curated(git_sandbox: GitSandbox, lock_facts: LockFacts) -> Preflights:
    """A project whose changelog a person writes, the cheaper one when a check does not look at it."""
    return Preflights(releasable_project(git_sandbox, curated=True), lock_facts)


def _text(preflights: Preflights, text: bytes) -> Preflights:
    """Commit another `version.txt`."""
    preflights.project.commit({"version.txt": text})
    return preflights


def test_generated_release_is_planned(generated: Preflights) -> None:
    """The plan holds the dated target, the commit it starts from, the changelog to write and the tag message."""
    plan = generated.run()
    assert (str(plan.target), plan.date, plan.title, plan.trailer) == (
        "0.15.0", "2026-12-16", "Groundhog Signs the Ledger", "llm-shared v0.14.0-4-gabc1234")
    assert plan.head == generated.project.simulation.facts.refs["refs/heads/main"]
    assert plan.message.decode() == ("2026-12-16 -- Groundhog Signs the Ledger\n\nThe ledger is signed.\n\n"
                                     "Release tooling: llm-shared v0.14.0-4-gabc1234\n")
    assert plan.changelog is not None
    written = next(write for write in plan.changelog.writes if write.path == "CHANGELOG.md")
    assert b"## [v0.15.0] - 2026-12-16 - Groundhog Signs the Ledger" in (written.new or b"")
    assert plan.describe(generated.project.root) == ("version.txt version: 0.15.0-SNAPSHOT -> 0.15.0", "replace CHANGELOG.md", f"create {RECORD}")


def test_owned_paths_hold_their_baseline(generated: Preflights) -> None:
    """Each path to write is recorded with its domain, its index entry and its content now, absent for a new file."""
    plan = generated.run()
    index = generated.project.simulation.index(generated.project.root)
    assert [(owned.path, owned.domain, owned.baseline.index, owned.physical) for owned in plan.owned] == [
        ("version.txt", "version", index["version.txt"], None), ("CHANGELOG.md", "changelog", index["CHANGELOG.md"], None),
        (RECORD, "changelog", None, None)]
    assert [owned.baseline.sha256 is None for owned in plan.owned] == [False, False, True]
    assert not any(owned.planned.indexed for owned in plan.owned)


def test_curated_release_is_validated_and_writes_no_changelog(curated: Preflights) -> None:
    """The section is checked, git-cliff is never provisioned, and only the version changes."""
    plan = curated.run()
    assert plan.changelog is None
    assert [owned.path for owned in plan.owned] == ["version.txt"]
    assert "provision" not in curated.names()
    assert plan.describe(curated.project.root) == ("version.txt version: 0.15.0-SNAPSHOT -> 0.15.0",)


def test_numbered_order_without_a_fetch(generated: Preflights) -> None:
    """With the minimum satisfied, the worktree is listed before the changelog and the committer checked after it."""
    generated.run()
    names = generated.names()
    assert names.index("operation_in_progress") < names.index("describe") < names.index("status") < names.index("provision")
    assert names.index("provision") < names.index("identities")


def test_each_pass_lists_each_repository_once(generated: Preflights) -> None:
    """One listing of the project and one of the tooling, before the lock and again under it."""
    with generated.start() as preflight:
        for plan in (preflight.run, preflight.replan):
            generated.project.calls.clear()
            plan()
            assert generated.names().count("status") == 2  # noqa: PLR2004 - the project and its tooling


@pytest.mark.parametrize(("operation", "expected"), [("merge", "a merge is in progress"), ("rebase", "a rebase is in progress")])
def test_operation_in_progress_is_refused(curated: Preflights, operation: str, expected: str) -> None:
    """Check 2 names what Git is in the middle of, before the detached HEAD a rebase leaves."""
    simulation, root = curated.project.simulation, curated.project.root
    simulation.facts.operations[root.resolve()] = operation
    simulation.detach(root)
    assert expected in curated.refused()


def test_detached_head_is_refused(curated: Preflights) -> None:
    """Check 2 asks for `main`."""
    curated.project.simulation.detach(curated.project.root)
    assert "HEAD is detached" in curated.refused()


def test_other_branch_is_refused(curated: Preflights, monkeypatch: pytest.MonkeyPatch) -> None:
    """Check 2 names the branch and `main`."""

    def develop(_self: object) -> str:
        return "refs/heads/develop"

    monkeypatch.setattr(SimulatedQueries, "symbolic_head", develop)
    message = curated.refused()
    assert "the current branch is `develop`" in message
    assert "switch to `main` first" in message


def test_pending_transaction_is_refused(curated: Preflights) -> None:
    """Check 3 names the transaction and how to recover it."""
    root = curated.project.root
    directory = root / ".reviews" / directory_name(ID)
    directory.mkdir(parents=True)
    (directory / RECORD_NAME).write_bytes(first_record(root).encode())
    message = curated.refused()
    assert ID in message
    assert "recover it with crel" in message


def test_unverifiable_record_is_refused(curated: Preflights) -> None:
    """Check 3 takes a record it cannot read for a pending one."""
    directory = curated.project.root / ".reviews" / directory_name(ID)
    directory.mkdir(parents=True)
    (directory / RECORD_NAME).write_bytes(b"{}")
    assert "counts as pending" in curated.refused()


def test_interrupted_writer_is_refused(curated: Preflights) -> None:
    """Check 3 stops on the evidence of a `versions set` that did not end, which would stop the release after its first write."""
    directory = curated.project.root / ".reviews" / EVIDENCE_NAME
    directory.mkdir(parents=True)
    manifest = EvidenceManifest("standalone", "0.15.0", EvidenceState.WRITING, "2026-12-16T10:00:00+01:00", ())
    (directory / "manifest.json").write_bytes(manifest.encode())
    assert f"{EVIDENCE_NAME}: interrupted version-transition evidence" in curated.refused()


@pytest.mark.parametrize(("text", "expected"), [
    (b"0.15.0 -- Title\n\nNotes\n", "holds 0.15.0, not a snapshot"),
    (b"0.15.0-SNAPSHOT\n\nNotes\n", "has no title"),
    (b"0.15.0-SNAPSHOT -- \n\nNotes\n", "run /prepare-release first"),
    (b"0.15.0-SNAPSHOT -- Title\n \n\n", "has no release notes"),
    (b"0.15.0-SNAPSHOT -- " + b"t" * 7001 + b"\n\nNotes\n", "7001 UTF-16 code units once encoded, at most 7000; shorten"),
    (b"0.15.0-SNAPSHOT -- Title\n\nRelease tooling: other v1\nNotes\n", "'Release tooling: other v1'"),
    (b"0.15.0-SNAPSHOT -- Title\n\n[valid]\n", "'[valid]'"),
], ids=["release form", "no separator", "no title", "no notes", "long title", "trailer line", "validation line"])
def test_version_text_is_refused(curated: Preflights, text: bytes, expected: str) -> None:
    """Check 4 names what `version.txt` lacks or holds, before a tag is read."""
    assert expected in _text(curated, text).refused()
    assert "tag_records" not in curated.names()


def test_longest_title_passes(curated: Preflights) -> None:
    """A title of exactly the limit is accepted, and stays whole in the plan."""
    assert _text(curated, b"0.15.0-SNAPSHOT -- " + b"t" * 7000 + b"\n\nNotes\n").run().title == "t" * 7000


def test_reserved_version_is_refused(curated: Preflights) -> None:
    """Check 5 names the legacy tag that already has the version."""
    simulation = curated.project.simulation
    simulation.point("refs/tags/0.15.0", simulation.facts.refs["refs/heads/main"])
    assert "version 0.15.0 is reserved: tag 0.15.0 already names it" in curated.refused()


def test_lower_version_is_refused(curated: Preflights) -> None:
    """Check 5 compares with the highest release of `main`."""
    message = _text(curated, SNAPSHOT_TEXT.replace(b"0.15.0", b"0.13.5")).refused()
    assert "version 0.13.5 is not higher than release v0.14.0" in message


def test_first_release_needs_no_earlier_one(curated: Preflights) -> None:
    """Without an eligible release, the full history applies and the release is planned."""
    curated.project.simulation.point(RELEASED_TAG, None)
    curated.project.commit({"CHANGELOG.md": b"# Changelog\n\n## 0.15.0\n\n- Signed.\n"})
    assert str(curated.run().target) == "0.15.0"


def test_modified_tooling_needs_the_option(curated: Preflights) -> None:
    """Check 6 refuses without a console, and the option accepts it with a dirty trailer and a notice."""
    (curated.project.tooling / "docs/notes.md").write_bytes(b"edited\n")
    curated.project.tooling_simulation.facts.description = "v0.14.0-4-gabc1234-dirty"
    message = curated.refused()
    assert "docs/notes.md" in message
    assert "--allow-modified-tooling" in message
    curated.request = InvocationRequest(allow_modified_tooling=True)
    plan = curated.run()
    assert plan.trailer == "llm-shared v0.14.0-4-gabc1234-dirty"
    assert [notice for notice in plan.notices if "docs/notes.md" in notice]


def test_console_accepts_a_modified_tooling(curated: Preflights) -> None:
    """Check 6 asks once in a console, and a no refuses."""
    (curated.project.tooling / "docs/notes.md").write_bytes(b"edited\n")
    curated.answer = False
    assert "the release was declined" in curated.refused()
    curated.answer = True
    curated.run()
    assert len(curated.questions) == 2  # noqa: PLR2004 - one question for each run


def test_own_release_refuses_its_modified_code(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Check 6 knows that the project is its own tooling, where no option covers the engine's files."""
    preflights = Preflights(releasable_project(git_sandbox, curated=True), lock_facts, InvocationRequest(
        allow_unrelated_dirty=True, allow_modified_tooling=True))
    project = preflights.project
    project.commit({"tools/release_workflow/cli.py": b""})
    project.tooling, project.tooling_simulation = project.root, project.simulation
    (project.root / "tools/release_workflow/cli.py").write_bytes(b"edited\n")
    assert "the tooling releases itself" in preflights.refused()


@pytest.mark.parametrize("name", ["version.txt", "CHANGELOG.md", RULES_FILE, "pom.xml"])
def test_dirty_managed_path_is_refused(generated: Preflights, name: str) -> None:
    """Check 7 covers the version sources, the changelog and its rules, whatever the option and the patterns say."""
    pom = b"<project><modelVersion>4.0.0</modelVersion><groupId>g</groupId><artifactId>a</artifactId><version>0.15.0-SNAPSHOT</version></project>\n"
    generated.project.commit({"pom.xml": pom, ".exempt-files": b".*\n"})
    generated.request = ALLOWED
    path = generated.project.root / name
    path.write_bytes(path.read_bytes() + b"\n")
    assert f"{name} (.M); prepare and commit them first" in generated.refused()
    assert "provision" not in generated.names()


def test_legacy_rules_file_is_managed_while_it_is_the_one_read(generated: Preflights) -> None:
    """Check 7 covers `.changelog.fixes` only without the file that replaces it."""
    root, simulation = generated.project.root, generated.project.simulation
    (root / ".changelog.fixes").write_bytes(b"")
    generated.request = ALLOWED
    assert generated.run().kept.unrelated == (StatusRecord(".changelog.fixes", "??"),)
    (root / RULES_FILE).unlink()
    simulation.declare_commit(root, {name: (root / name).read_bytes() for name in simulation.index(root) if name != RULES_FILE})
    assert ".changelog.fixes (??); prepare and commit them first" in generated.refused()


def test_unrelated_work_needs_the_option_and_is_kept(curated: Preflights) -> None:
    """Check 7 names the staged file and the option, which then keeps it out of the release."""
    project = curated.project
    (project.root / "a.py").write_bytes(b"mine\n")
    project.simulation.stage(project.root, {**project.simulation.index(project.root), "a.py": project.simulation.index(project.root)["notes.txt"]})
    message = curated.refused()
    assert "a.py (A.)" in message
    assert "--allow-unrelated-dirty" in message
    curated.request = ALLOWED
    plan = curated.run()
    assert "a.py" not in {owned.path for owned in plan.owned}
    assert "left out of the release: a.py (A.)" in plan.describe(project.root)


def test_drifting_source_is_refused(curated: Preflights) -> None:
    """Check 8 names the source, both values and the command that aligns them."""
    curated.project.commit({"package.json": b'{\n  "name": "a",\n  "version": "0.14.0"\n}\n'})
    message = curated.refused()
    assert "package.json version is 0.14.0, not 0.15.0" in message
    assert "versions set 0.15.0-SNAPSHOT" in message


def test_invalid_rules_are_refused_before_git_cliff(generated: Preflights) -> None:
    """Check 9 reads the fix rules first."""
    generated.project.commit({RULES_FILE: b"[[rule]]\npattern = '('\n"})
    assert RULES_FILE in generated.refused()
    assert "provision" not in generated.names()


def test_failed_provisioning_is_refused(generated: Preflights, monkeypatch: pytest.MonkeyPatch) -> None:
    """Check 9 keeps the diagnostic of git-cliff's provisioning, with the status of a refusal."""

    def fail(_self: object) -> None:
        message = "git-cliff 2.14.2 cannot be downloaded"
        raise ValueError(message)

    monkeypatch.setattr(type(generated.project.starter), "__call__", fail)
    assert "nothing is written: git-cliff 2.14.2 cannot be downloaded" in generated.refused()


def test_pending_repartition_is_refused(generated: Preflights) -> None:
    """Check 9 shows the preview a person has to accept first."""
    changelog = (generated.project.root / "CHANGELOG.md").read_bytes()
    linked = changelog.replace(b"## [v0.15.0", b"Older releases:\n\n- [v0.1.0 to v0.2.0](docs/CHANGELOG.v0.1.0-v0.2.0.md)\n\n## [v0.15.0", 1)
    generated.project.commit({"CHANGELOG.md": linked})
    assert "a release cannot apply a pending repartition" in generated.refused()


def test_curated_section_is_required(curated: Preflights) -> None:
    """Check 9 asks a curated changelog for the target's section."""
    curated.project.commit({"CHANGELOG.md": b"# Changelog\n\n## 0.14.0\n\n- Lit.\n"})
    assert "0.15.0" in curated.refused()


def test_missing_identity_is_refused(curated: Preflights) -> None:
    """Check 10 keeps Git's own explanation."""
    curated.project.simulation.fail("identities", GitPolicyError("Please tell me who you are"))
    assert "Please tell me who you are" in curated.refused()


def test_unready_signing_is_refused(curated: Preflights) -> None:
    """Check 10 names the setting and what the signature lacks; a ready key and no signing at all both pass."""
    facts = curated.project.simulation.facts
    facts.signing = SigningReadiness(required=True, problem="the SSH agent does not hold the configured signing key")
    message = curated.refused()
    assert "commit.gpgSign" in message
    assert "the SSH agent does not hold the configured signing key" in message
    facts.signing = SigningReadiness(required=True)
    curated.run()


def test_signed_tags_are_refused(curated: Preflights) -> None:
    """Check 10 names the setting."""
    curated.project.simulation.facts.tag_signing = "tag.gpgSign"
    assert "tag.gpgSign asks for signed tags" in curated.refused()


def test_ignored_source_is_refused(curated: Preflights) -> None:
    """Check 11 refuses to commit a version source Git was told to ignore."""
    curated.project.simulation.facts.ignored.add("package.json")
    (curated.project.root / "package.json").write_bytes(b'{\n  "name": "a",\n  "version": "0.15.0-SNAPSHOT"\n}\n')
    curated.project.commit({".release.ini": b"[changelog]\nmode = curated\n[source:npm]\nform = snapshot\n"})
    assert "Git does not track package.json as a regular file" in curated.refused()


def test_source_inside_the_changelog_is_refused(generated: Preflights) -> None:
    """Check 11 refuses a file both domains would write."""
    ini = b"[source:heading]\nfile = CHANGELOG.md\npattern = ^## \\[v(0\\.15\\.0\\S*) unreleased\nform = snapshot\n"
    generated.project.commit({".release.ini": ini})
    assert "a version source lies in a changelog file the release writes: version.txt, CHANGELOG.md" in generated.refused()


def test_home_that_became_tracked_is_refused(curated: Preflights) -> None:
    """Check 11 asks again whether the artifact home can be prepared."""
    preflight = curated.start()
    (curated.project.root / ".reviews").write_bytes(b"a file\n")
    assert "artifact home" in curated.refused(preflight.run)


def test_linked_path_names_where_it_leads(generated: Preflights) -> None:
    """Check 11 records where a linked folder sends the bytes of an owned path, and a change there is managed."""
    project = generated.project
    (project.root / "real").mkdir()
    project.sandbox.junction("A/docs", project.root / "real")
    owned = generated.run().owned[-1]
    assert (owned.path, owned.physical) == (RECORD, "real/CHANGELOG.provenance.json")
    project.simulation.facts.declared_status.append(StatusRecord("real/CHANGELOG.provenance.json", "A."))
    generated.request = ALLOWED
    assert "real/CHANGELOG.provenance.json (A.); prepare and commit them first" in generated.refused()


@pytest.mark.parametrize("name", ["CHANGELOG.md", RULES_FILE])
def test_file_edited_while_the_changelog_is_planned_is_refused(generated: Preflights, name: str) -> None:
    """The listing vouches for the changelog files as they were just before it, so an edit after it stops the release."""
    path = generated.project.root / name
    committed = path.read_bytes()
    generated.project.starter.before_child = lambda: path.write_bytes(committed + b"\n")
    with pytest.raises(PreflightError, match=re.escape(f"files changed while the changelog was planned: {name}; release again")):
        generated.run()


def test_default_clock_is_local() -> None:
    """The release date is the calendar date of a clock that knows its offset."""
    assert PreflightPorts().clock().utcoffset() is not None
    assert NOW.astimezone(UTC).date() < NOW.date()


# eof
