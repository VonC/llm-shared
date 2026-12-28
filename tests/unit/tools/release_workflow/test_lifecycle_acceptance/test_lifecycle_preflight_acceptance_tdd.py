"""What stops a release before its first write, each case through `pre rel` as `build.bat` calls it.

Step 14 of v0.14.0 build-release-lifecycle, acceptance criterion AC1 with the
notes of AC16. A refusal leaves the project, its artifact home and its tags as
they were; what is accepted goes on to an unvalidated release.
"""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.changelog_support import root_text, unreleased
from tests.unit.tools.release_workflow.git_write_simulation import (
    MAIN,
)
from tests.unit.tools.release_workflow.launcher_simulation import tooling
from tests.unit.tools.release_workflow.lifecycle_acceptance_support import (
    CHANGELOG,
    EXECUTION,
    INVALID,
    MODIFIED,
    NOTES,
    RELEASE_TAG,
    SHARED_MODULES,
    SNAPSHOT_TEXT,
    UNRELATED,
    VERSION,
    World,
    own_release,
    world,
)
from tests.unit.tools.release_workflow.memory_imports import sourceless
from tests.unit.tools.release_workflow.preflight_support import RELEASED_TAG
from tests.unit.tools.release_workflow.test_lifecycle_acceptance.acceptance_rows import (
    case,
    rows,
)
from tools.release_workflow.git import GitPolicyError
from tools.release_workflow.git_queries import SigningReadiness
from tools.release_workflow.lifecycle.record import State
from tools.release_workflow.windows_process import ProcessIdentity

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

_POM = b"<project><modelVersion>4.0.0</modelVersion><groupId>g</groupId><artifactId>a</artifactId><version>0.15.0-SNAPSHOT</version></project>\n"
_NEWER = "v0.14.5"
_OTHER = ProcessIdentity(8, 1)


@pytest.fixture
def project(git_sandbox: GitSandbox, lock_facts: LockFacts) -> World:
    """A project whose changelog a person writes."""
    return world(git_sandbox, lock_facts)


@pytest.fixture
def generated(git_sandbox: GitSandbox, lock_facts: LockFacts) -> World:
    """A project whose changelog the engine writes."""
    return world(git_sandbox, lock_facts, curated=False)


@pytest.fixture
def own(git_sandbox: GitSandbox, lock_facts: LockFacts) -> World:
    """A project that is its own tooling."""
    return own_release(git_sandbox, lock_facts)


def _text(text: bytes) -> Callable[[World], object]:
    """Commit another `version.txt`."""
    return lambda project: project.release.project.commit({VERSION: text})


def _on_develop(project: World) -> None:
    """Work on another branch."""
    project.simulation.switch("refs/heads/develop")


def _reserved(project: World) -> None:
    """Give the version to a tag of the older spelling."""
    project.simulation.point("refs/tags/0.15.0", project.simulation.facts.refs[MAIN])


def _merging(project: World) -> None:
    """Leave a merge in progress."""
    project.simulation.facts.operations[project.root.resolve()] = "merge"


def _signing(project: World) -> None:
    """Ask for a signature by a key the agent does not hold."""
    project.simulation.facts.signing = SigningReadiness(required=True, problem="the SSH agent does not hold the configured signing key")


def _nobody(project: World) -> None:
    """Leave the committer unknown."""
    project.simulation.fail("identities", GitPolicyError("Please tell me who you are"))


def _signed_tags(project: World) -> None:
    """Ask for signed tags."""
    project.simulation.facts.tag_signing = "tag.gpgSign"


def _dirty_pom(project: World) -> None:
    """Edit a version source."""
    project.release.project.commit({"pom.xml": _POM})
    (project.root / "pom.xml").write_bytes(_POM + b"\n")


def _exempt_version(project: World) -> None:
    """Edit the version behind an exemption for the hygiene checks."""
    project.release.project.commit({".exempt-files": b"version.txt\n"})
    (project.root / VERSION).write_bytes(SNAPSHOT_TEXT + b"more\n")


def _staged(project: World) -> None:
    """Stage a file that has nothing to do with the release."""
    (project.root / "src").mkdir()
    (project.root / "src/a.py").write_bytes(b"mine\n")
    entries = project.simulation.index(project.root)
    project.simulation.stage(project.root, {**entries, "src/a.py": entries[NOTES]})


def _edited_tooling(project: World) -> None:
    """Edit a tracked file of the tooling."""
    (project.tooling / "docs/notes.md").write_bytes(b"edited\n")
    project.release.project.tooling_simulation.facts.description = "v0.14.0-4-gabc1234-dirty"


@pytest.mark.parametrize(("arrange", "said"), [
    case("`brel` on `develop`", _on_develop, "switch to `main` first"),
    case("`brel` during a merge in progress", _merging, "a merge is in progress"),
    case("`version.txt` `0.15.0-SNAPSHOT` without the `--` separator and title", _text(b"0.15.0-SNAPSHOT\n\nNotes\n"), "run /prepare-release first"),
    case("Title present, no notes", _text(b"0.15.0-SNAPSHOT -- Title\n"), "has no release notes"),
    case("Legacy tag `0.15.0` exists", _reserved, "version 0.15.0 is reserved: tag 0.15.0 already names it"),
    case("Target `0.13.5` with eligible `v0.14.0` on `main`", _text(SNAPSHOT_TEXT.replace(b"0.15.0", b"0.13.5")), "is not higher than release v0.14.0"),
    case("`commit.gpgsign` true, SSH signing key not held by the agent", _signing, "commit.gpgSign"),
    case("No `user.email` resolvable, signing off", _nobody, "Please tell me who you are"),
    case("`tag.gpgSign` true | Status 2", _signed_tags, "tag.gpgSign asks for signed tags"),
    case("Dirty `pom.xml`", _dirty_pom, "pom.xml (.M); prepare and commit them first"),
    case("Unrelated staged `src/a.py`, no option", _staged, UNRELATED),
    case("`.exempt-files` line matching `version.txt`, `version.txt` dirty", _exempt_version, "version.txt (.M); prepare and commit them first"),
    case("Consumer tooling with a tracked edit, non-interactive, no opt-in", _edited_tooling, MODIFIED),
    case("Notes holding a whole `Release tooling: x` line", _text(SNAPSHOT_TEXT + b"Release tooling: x\n"), "'Release tooling: x'"),
    case("Notes holding a standalone `[valid]` line", _text(SNAPSHOT_TEXT + b"[valid]\n"), "'[valid]'"),
])
def test_a_release_that_cannot_start(project: World, arrange: Callable[[World], object], said: str) -> None:
    """Status 2 with the cause, nothing written, no transaction for `status` to report, and an ordinary build still runs."""
    arrange(project)
    assert said in project.refused("pre", "rel")
    assert (project.answer()["answer"], project.stage()) == ("none", None)
    assert project.build.handoff(project.run("pre")).gate_token == ""


@rows("No eligible stable release")
def test_a_first_release_reads_the_whole_history(generated: World) -> None:
    """Without an earlier release, git-cliff gets no lower bound, and the release is made."""
    generated.simulation.point(RELEASED_TAG, None)
    generated.release.project.commit({CHANGELOG: root_text([unreleased("0.15.0-SNAPSHOT")]).encode()})
    generated.prepare("rel")
    assert not any(".." in request.arguments[-1] for request in generated.release.project.starter.requests)


@rows("Generated mode, git-cliff download fails")
def test_a_failed_download_of_git_cliff(generated: World, monkeypatch: pytest.MonkeyPatch) -> None:
    """The diagnostic of the provisioning, with nothing written."""
    def fail(_self: object) -> None:
        message = "git-cliff 2.14.2 cannot be downloaded"
        raise ValueError(message)

    monkeypatch.setattr(type(generated.release.project.starter), "__call__", fail)
    assert "git-cliff 2.14.2 cannot be downloaded" in generated.refused("pre", "rel")


@rows("`commit.gpgsign` true, OpenPGP key listed with its agent running, passphrase not cached")
def test_a_signature_that_fails_after_the_preflight(project: World) -> None:
    """The commit asked for one; without it, everything is restored with status 1."""
    before = project.release.state()
    project.simulation.facts.signing = SigningReadiness(required=True)
    project.simulation.fail("commit", GitPolicyError("gpg failed to sign the data"))
    run = project.run("pre", "rel")
    assert (run.status, run.out, project.release.state()) == (EXECUTION, "", before)
    assert "gpg failed to sign the data" in run.err
    assert (project.stage(), project.record().state) == (None, State.RESTORED)


@rows("`commit.gpgsign` unset in every scope", "`commit.gpgsign` true globally, false in the repository")
@pytest.mark.parametrize("command", [("pre", "rel"), ("snapshot", "patch")])
def test_no_signature_is_made_without_the_setting(project: World, command: tuple[str, ...]) -> None:
    """What Git resolves decides, wherever it is set: a release and a snapshot are then unsigned alike."""
    if command[0] == "snapshot":
        project.release.project.commit({VERSION: b"0.14.0 -- Lantern\n\nNotes\n"})
    assert project.run(*command).status == 0
    head = project.simulation.facts.commits[project.simulation.facts.refs[MAIN]]
    assert (head.message.startswith("chore(release): "), head.signed) == (True, False)


@rows("Same with the option, interactive and non-interactive")
@pytest.mark.parametrize("console", [True, False])
def test_accepted_work_stays_out_of_the_release(project: World, *, console: bool) -> None:
    """The staged file keeps its entry and its bytes, outside the commit of the release."""
    _staged(project)
    project.agree = (lambda: False) if console else None
    entry = project.simulation.index(project.root)["src/a.py"]
    project.prepare("rel", UNRELATED)
    assert (project.simulation.index(project.root)["src/a.py"], (project.root / "src/a.py").read_bytes()) == (entry, b"mine\n")
    assert "src/a.py" not in project.simulation.files_of(project.simulation.facts.refs[MAIN])


# The tooling that releases.


@pytest.mark.parametrize("name", [
    case("Same with the opt-in", "docs/notes.md"),
    case("A consumer release with a tracked edit to `tools/review_artifact_configuration.py`", SHARED_MODULES[1]),
])
def test_an_accepted_tooling_edit_is_recorded(project: World, name: str) -> None:
    """The report names the file, and the trailer of the tag says that the tooling was modified."""
    simulation = project.release.project.tooling_simulation
    simulation.declare_commit(project.tooling, {**{path: (project.tooling / path).read_bytes() for path in simulation.index(project.tooling)}, name: b""})
    _edited_tooling(project)
    (project.tooling / name).write_bytes(b"edited\n")
    run = project.run("pre", "rel", MODIFIED)
    assert (run.status, name in run.err) == (0, True)
    tag = project.simulation.objects(project.root).read_tag(project.simulation.facts.refs[RELEASE_TAG])
    assert tag.message.endswith("Release tooling: llm-shared v0.14.0-4-gabc1234-dirty\n")
    assert project.stage() == "unvalidated"


@pytest.mark.parametrize("name", [
    case("Untracked `.py` file in the engine package", "tools/release_workflow/extra.py"),
    case("An ignored `tools/review_exchange_models/__init__.py`, consumer release", "tools/review_exchange_models/__init__.py"),
    case("An ignored `tools/review_artifact_configuration/__init__.py` that writes", "tools/review_artifact_configuration/__init__.py"),
])
def test_code_no_release_can_record_is_refused(project: World, name: str) -> None:
    """The opt-in does not cover it; the file is named, and it never runs, even when the artifact home is looked up."""
    marker = project.tooling / "marker.txt"
    path = project.tooling / name
    path.parent.mkdir(exist_ok=True)
    path.write_text(f"open({str(marker)!r}, 'w').close()\n", encoding="utf-8")
    if name.endswith("__init__.py"):
        project.release.project.tooling_simulation.facts.ignored.add(name)
    said = project.refused("pre", "rel", MODIFIED)
    assert name.removesuffix("/__init__.py") in said
    assert not marker.exists()


@rows("Ignored `argparse.py` at the tooling root")
def test_an_ignored_module_at_the_tooling_root(project: World) -> None:
    """It is no input of the engine: the parser of this run is Python's own, and the release goes on."""
    (project.tooling / "argparse.py").write_bytes(b"raise SystemExit(9)\n")
    project.release.project.tooling_simulation.facts.ignored.add("argparse.py")
    project.prepare("rel")
    assert project.tooling not in {parent for module in (sys.modules["argparse"],) for parent in project.tooling.joinpath(module.__file__ or "").parents}


@rows("llm-shared's own `brel` with an uncommitted edit to `tools/review_exchange_models.py`")
def test_the_tooling_never_releases_itself_with_edited_code(own: World) -> None:
    """Neither option covers it."""
    (own.root / SHARED_MODULES[0]).write_bytes(b"edited\n")
    assert SHARED_MODULES[0] in own.refused("pre", "rel", UNRELATED, MODIFIED)


@rows("`tools/review_exchange_models.py` missing, a sourceless")
def test_a_missing_source_stops_before_the_engine(tmp_path: Path, git_sandbox: GitSandbox) -> None:
    """The bootstrap names it, and no bytecode replaces it."""
    selected = tooling(tmp_path / "tooling")
    sourceless(selected.root / SHARED_MODULES[0])
    done = selected.run(["pre", "rel", "--project-root", str(git_sandbox.home / "A")], sandbox=git_sandbox, cwd=git_sandbox.home)
    assert (done.returncode, done.stdout) == (INVALID, b"")
    assert b"review_exchange_models.py" in done.stderr


# eof
