"""The tooling fingerprint, its comparison and the policy for a modified tooling.

Step 4 of v0.14.0 build-release-lifecycle (design decisions Q15, Q16 and Q29).
The tooling is a small tree in the simulated repository, with the outside
inputs, one engine module and one file that is no executable input.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.git_write_simulation import (
    FILE_MODE,
    WriteSimulation,
)
from tools.release_workflow.git_index import IndexEntry
from tools.release_workflow.git_queries import StatusRecord
from tools.release_workflow.lifecycle.tooling import (
    ToolingFingerprint,
    ToolingRefusedError,
    accept_tooling,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

_INVALID = 2
_ENGINE = "tools/release_workflow/cli.py"
_MODELS = "tools/review_exchange_models.py"
_TEMPLATE = "templates/changelog-fixes.template.toml"
_NOTES = "docs/notes.md"
_SUB = "tools/batcolors"
_COLORS = {"colors.bat": b"@echo off\n"}
_FILES = {
    "tools/__init__.py": b"", _MODELS: b"MODELS = 1\n", "tools/review_artifact_configuration.py": b"VALUE = 1\n",
    "bin/release_workflow.bat": b"@echo off\n", "bin/release_alias.bat": b"@echo off\n", _TEMPLATE: b"# rules\n",
    _ENGINE: b"MAIN = 1\n", _NOTES: b"notes\n",
}


class Tooling:
    """One tooling checkout with everything committed."""

    def __init__(self, root: Path, simulation: WriteSimulation) -> None:
        """Commit the files of a clean tooling."""
        self.root, self.simulation = root, simulation
        simulation.declare_commit(root, _FILES)
        simulation.facts.calls.clear()

    def write(self, path: str, content: bytes) -> None:
        """Change one file on disk."""
        (self.root / path).parent.mkdir(parents=True, exist_ok=True)
        (self.root / path).write_bytes(content)

    def stage(self, path: str, content: bytes) -> None:
        """Change one index entry, not the file."""
        entry = IndexEntry(FILE_MODE, self.simulation.hashed(path, content))
        self.simulation.stage(self.root, {**self.simulation.index(self.root), path: entry})

    def capture(self) -> ToolingFingerprint:
        """Take the fingerprint now."""
        return ToolingFingerprint.capture(self.simulation.queries(self.root))


@pytest.fixture
def tooling(git_sandbox: GitSandbox) -> Tooling:
    """A clean tooling checkout."""
    root = git_sandbox.home / "A"
    (root / "A.txt").unlink()
    (root / "B.txt").unlink()
    return Tooling(root, WriteSimulation(git_sandbox.context()))


def _accept(fingerprint: ToolingFingerprint, *, self_release: bool = False, opted_in: bool = False,
            confirm: Callable[[str], bool] | None = None) -> tuple[str, ...]:
    """Apply the policy, by default for a non-interactive consumer release without the option."""
    return accept_tooling(fingerprint, self_release=self_release, opted_in=opted_in, confirm=confirm)


def _never(question: str) -> bool:
    """Fail when a question is asked."""
    raise AssertionError(question)


def test_a_clean_tooling_holds_its_commit_and_description(tooling: Tooling) -> None:
    """Nothing differs, one status listing is enough, and nobody is asked."""
    tooling.simulation.facts.description = "v1.2.0-0-gabc1234"
    fingerprint = tooling.capture()
    assert (fingerprint.root, fingerprint.head, fingerprint.description) == (
        tooling.root, tooling.simulation.facts.refs["refs/heads/main"], "v1.2.0-0-gabc1234")
    assert (dict(fingerprint.tracked), dict(fingerprint.untracked), fingerprint.alternatives) == ({}, {}, ())
    assert [name for name, *_ in tooling.simulation.facts.calls].count("status") == 1
    for self_release in (False, True):
        assert _accept(fingerprint, self_release=self_release, confirm=_never) == ()


@pytest.mark.parametrize("where", ["disk", "index", "deleted"])
def test_a_tracked_difference_is_recorded_with_both_sides(tooling: Tooling, where: str) -> None:
    """An edit, a staged edit and a deletion each change the fingerprint; another edit of the same file changes it again."""
    clean = tooling.capture()
    if where == "disk":
        tooling.write(_NOTES, b"edited\n")
    elif where == "index":
        tooling.stage(_NOTES, b"staged\n")
    else:
        (tooling.root / _NOTES).unlink()
    changed = tooling.capture()
    assert set(changed.tracked) == {_NOTES}
    assert (changed.tracked[_NOTES].digest is None) is (where == "deleted")
    assert changed.differences(clean) == (f"{_NOTES}: a tracked difference appeared",)
    assert clean.differences(changed) == (f"{_NOTES}: a tracked difference disappeared",)
    tooling.write(_NOTES, b"edited again\n")
    assert tooling.capture().differences(changed) == (f"{_NOTES}: a tracked difference changed",)


@pytest.mark.parametrize("ignored", [False, True])
def test_an_untracked_executable_input_is_seen_ignored_or_not(tooling: Tooling, *, ignored: bool) -> None:
    """Python would load it, so the opt-in never covers it; an unrelated untracked file is no input."""
    clean = tooling.capture()
    path = "tools/release_workflow/extra.py"
    tooling.write(path, b"EXTRA = 1\n")
    tooling.write("argparse.py", b"raise SystemExit\n")
    if ignored:
        tooling.simulation.facts.ignored.update({path, "argparse.py"})
    found = tooling.capture()
    assert set(found.untracked) == {path}
    assert found.differences(clean) == (f"{path}: an untracked executable input appeared",)
    with pytest.raises(ToolingRefusedError, match=rf"{path}.*untracked") as caught:
        _accept(found, opted_in=True, confirm=_never)
    assert caught.value.exit_code == _INVALID


def test_an_alternative_of_a_review_module_is_refused(tooling: Tooling) -> None:
    """A package of the same name would load first; the opt-in does not cover it either."""
    clean = tooling.capture()
    tooling.write("tools/review_exchange_models/__init__.py", b"OTHER = 1\n")
    tooling.simulation.facts.ignored.add("tools/review_exchange_models")
    found = tooling.capture()
    assert found.alternatives == ("tools/review_exchange_models",)
    assert found.differences(clean) == ("tools/review_exchange_models: an alternative of a bound module appeared",)
    with pytest.raises(ToolingRefusedError, match="tools/review_exchange_models"):
        _accept(found, opted_in=True)


def test_an_untracked_folder_link_is_an_input(tooling: Tooling, git_sandbox: GitSandbox) -> None:
    """A linked folder in the package is named itself, since its content is not walked."""
    git_sandbox.junction("A/tools/release_workflow/linked", git_sandbox.home / "B")
    assert dict(tooling.capture().untracked) == {"tools/release_workflow/linked": "not a regular file"}


def test_a_new_description_alone_is_no_difference(tooling: Tooling) -> None:
    """Another project may fetch tags into the shared tooling during a gate."""
    before = tooling.capture()
    tooling.simulation.facts.description = "v9.9.9-0-gabc1234"
    after = tooling.capture()
    assert after.description != before.description
    assert after.differences(before) == ()


def test_a_moved_head_is_a_difference(tooling: Tooling) -> None:
    """Both commits are named."""
    before = tooling.capture()
    tooling.simulation.declare_commit(tooling.root, {**_FILES, _NOTES: b"later\n"})
    after = tooling.capture()
    assert after.differences(before) == (f"HEAD moved from {before.head} to {after.head}",)


def test_a_consumer_needs_the_option_for_a_modified_tooling(tooling: Tooling) -> None:
    """Without a console, the refusal names the edit and the option."""
    tooling.write(_NOTES, b"edited\n")
    with pytest.raises(ToolingRefusedError) as caught:
        _accept(tooling.capture())
    assert caught.value.exit_code == _INVALID
    assert _NOTES in str(caught.value)
    assert "--allow-modified-tooling" in str(caught.value)


def test_an_accepted_modification_is_reported(tooling: Tooling) -> None:
    """The option answers in advance; the report names the files and the description."""
    tooling.simulation.facts.description = "v1.2.0-0-gabc1234-dirty"
    tooling.write(_MODELS, b"MODELS = 2\n")
    (notice,) = _accept(tooling.capture(), opted_in=True, confirm=_never)
    assert _MODELS in notice
    assert "v1.2.0-0-gabc1234-dirty" in notice


@pytest.mark.parametrize("answer", [True, False])
def test_a_console_asks_about_the_modification(tooling: Tooling, *, answer: bool) -> None:
    """The question lists the differences; a refusal stops the release."""
    tooling.write(_NOTES, b"edited\n")
    asked: list[str] = []

    def confirm(question: str) -> bool:
        asked.append(question)
        return answer

    if answer:
        assert _NOTES in _accept(tooling.capture(), confirm=confirm)[0]
    else:
        with pytest.raises(ToolingRefusedError, match="declined"):
            _accept(tooling.capture(), confirm=confirm)
    assert [_NOTES in question for question in asked] == [True]


@pytest.mark.parametrize("path", [_ENGINE, _MODELS, _TEMPLATE])
@pytest.mark.parametrize("change", ["edited", "staged", "deleted"])
def test_a_self_release_refuses_any_changed_input(tooling: Tooling, path: str, change: str) -> None:
    """The engine that releases itself must be the committed one, whatever the option or an answer says."""
    if change == "edited":
        tooling.write(path, b"changed\n")
    elif change == "staged":
        tooling.stage(path, b"changed\n")
    else:
        (tooling.root / path).unlink()
    with pytest.raises(ToolingRefusedError, match=path):
        _accept(tooling.capture(), self_release=True, opted_in=True, confirm=lambda _question: True)


def test_a_self_release_sees_an_input_renamed_away(tooling: Tooling) -> None:
    """The other side of a rename counts too."""
    tooling.simulation.facts.declared_status.append(StatusRecord("docs/old.py", "R.", original=_ENGINE))
    with pytest.raises(ToolingRefusedError, match=_ENGINE):
        _accept(tooling.capture(), self_release=True)


def test_a_self_release_leaves_other_edits_to_the_dirty_policy(tooling: Tooling) -> None:
    """A changed document is not the engine; a cached bytecode file is not either."""
    tooling.write(_NOTES, b"edited\n")
    tooling.write("tools/release_workflow/__pycache__/cli.pyc", b"\0")
    assert _accept(tooling.capture(), self_release=True, confirm=_never) == ()


def test_the_template_alone_is_a_tooling_difference_for_a_consumer(tooling: Tooling) -> None:
    """The engine reads this file from the checkout, so its edit shows."""
    tooling.write(_TEMPLATE, b"# other rules\n")
    with pytest.raises(ToolingRefusedError, match=_TEMPLATE):
        _accept(tooling.capture())


def test_a_second_capture_never_asks_for_the_description(tooling: Tooling) -> None:
    """The first one is kept while the tags change, a failing `describe` does not matter, and an edit still shows."""
    tooling.simulation.facts.description = "v1.2.0-0-gabc1234"
    first = tooling.capture()
    tooling.simulation.facts.description = "v9.9.9-0-gabc1234"
    tooling.simulation.fail("describe", AssertionError("describe ran again"))
    again = first.recapture(tooling.simulation.queries(tooling.root))
    assert (again.description, again.differences(first)) == ("v1.2.0-0-gabc1234", ())
    tooling.write(_NOTES, b"edited\n")
    assert first.recapture(tooling.simulation.queries(tooling.root)).differences(first) == (f"{_NOTES}: a tracked difference appeared",)


def test_a_self_release_compares_files_as_git_stores_them(tooling: Tooling) -> None:
    """Another line ending of a kept edit is no change there, while a consumer's comparison names it."""
    tooling.simulation.facts.filters[_NOTES] = lambda content: content.replace(b"\r\n", b"\n")
    tooling.write(_NOTES, b"kept edit\r\n")
    first = tooling.capture()
    tooling.write(_NOTES, b"kept edit\n")
    rewritten = tooling.capture()
    assert rewritten.differences(first, self_release=True) == ()
    assert rewritten.differences(first) == (f"{_NOTES}: a tracked difference changed",)


@pytest.mark.parametrize("where", ["disk", "index", "deleted"])
def test_a_self_release_still_sees_a_real_change(tooling: Tooling, where: str) -> None:
    """New content, a staged-only change and a deletion of a file that was already edited."""
    tooling.write(_NOTES, b"kept edit\n")
    first = tooling.capture()
    if where == "disk":
        tooling.write(_NOTES, b"another edit\n")
    elif where == "index":
        tooling.stage(_NOTES, b"staged\n")
    else:
        (tooling.root / _NOTES).unlink()
    assert tooling.capture().differences(first, self_release=True) == (f"{_NOTES}: a tracked difference changed",)


def test_a_self_release_leaves_its_own_commit_to_the_caller(tooling: Tooling) -> None:
    """The release moves HEAD, which the caller checks as the expected transition."""
    first = tooling.capture()
    tooling.simulation.declare_commit(tooling.root, {**_FILES, _NOTES: b"released\n"})
    assert tooling.capture().differences(first, self_release=True) == ()


def _move(submodule: WriteSimulation, folder: Path, content: bytes) -> None:
    """Commit in the submodule, whose entry in the tooling's index stays."""
    submodule.declare_commit(folder, {"colors.bat": content})


@pytest.mark.parametrize("self_release", [False, True])
@pytest.mark.parametrize("second", ["none", "commit", "edit", "untracked"])
def test_a_moved_submodule_is_followed_to_its_commit(tooling: Tooling, second: str, *, self_release: bool) -> None:
    """Git reports the same status for any other commit: a second move, edit or new file there still shows."""
    submodule, folder = tooling.simulation.add_submodule(tooling.root, _SUB, _COLORS), tooling.root / _SUB
    assert dict(tooling.capture().tracked) == {}
    _move(submodule, folder, b"B\n")
    first = tooling.capture()
    if second == "commit":
        _move(submodule, folder, b"C\n")
    elif second == "edit":
        (folder / "colors.bat").write_bytes(b"edited\n")
    elif second == "untracked":
        (folder / "new.bat").write_bytes(b"new\n")
    again = tooling.capture()
    assert again.tracked[_SUB].index == first.tracked[_SUB].index
    assert again.differences(first, self_release=self_release) == (() if second == "none" else (f"{_SUB}: a tracked difference changed",))


def test_an_edited_submodule_shows_its_next_edit(tooling: Tooling) -> None:
    """Its flags and commit stay the same; another line ending counts for a consumer only."""
    submodule, file = tooling.simulation.add_submodule(tooling.root, _SUB, _COLORS), tooling.root / _SUB / "colors.bat"
    submodule.facts.filters["colors.bat"] = lambda content: content.replace(b"\r\n", b"\n")
    file.write_bytes(b"one\r\n")
    first = tooling.capture()
    file.write_bytes(b"one\n")
    rewritten = tooling.capture()
    assert rewritten.differences(first, self_release=True) == ()
    assert rewritten.differences(first) == (f"{_SUB}: a tracked difference changed",)
    file.write_bytes(b"two\n")
    assert tooling.capture().differences(rewritten, self_release=True) == (f"{_SUB}: a tracked difference changed",)


def test_a_submodule_that_is_not_checked_out_has_no_commit(tooling: Tooling) -> None:
    """It is staged at another commit, and nothing is asked in its empty folder."""
    tooling.simulation.facts.declared_status.append(StatusRecord(_SUB, "M.", IndexEntry("160000", "a" * 40), submodule="S..."))
    (tooling.root / _SUB).mkdir(parents=True)
    state = tooling.capture().tracked[_SUB].submodule
    assert state is not None
    assert (state.flags, state.head, dict(state.tracked)) == ("S...", None, {})


@pytest.mark.parametrize("self_release", [False, True])
@pytest.mark.parametrize("dangling", [False, True])
def test_a_link_is_known_by_its_target(tooling: Tooling, monkeypatch: pytest.MonkeyPatch, *, dangling: bool, self_release: bool) -> None:
    """Two missing targets, or two targets of equal content, are two states of the link."""
    link = tooling.root / "docs/link.md"
    targets = ["one.md"]
    if not dangling:
        link.write_bytes(b"equal\n")
    links, readlink = Path.is_symlink, Path.readlink

    def is_symlink(path: Path) -> bool:
        return path == link or links(path)

    def target_of(path: Path) -> Path:
        return Path(targets[-1]) if path == link else readlink(path)

    monkeypatch.setattr(Path, "is_symlink", is_symlink)
    monkeypatch.setattr(Path, "readlink", target_of)
    tooling.simulation.facts.declared_status.append(StatusRecord("docs/link.md", ".M", IndexEntry("120000", "a" * 40)))
    first = tooling.capture()
    assert tooling.capture().differences(first, self_release=self_release) == ()
    targets.append("two.md")
    assert tooling.capture().differences(first, self_release=self_release) == ("docs/link.md: a tracked difference changed",)


def test_a_link_written_as_a_file_is_compared_by_its_bytes(tooling: Tooling) -> None:
    """Without link support Git writes the target into a plain file and stores it unfiltered."""
    tooling.simulation.facts.declared_status.append(StatusRecord("docs/link.md", ".M", IndexEntry("120000", "a" * 40)))
    tooling.write("docs/link.md", b"one.md")
    first = tooling.capture()
    assert first.tracked["docs/link.md"].content is None
    tooling.write("docs/link.md", b"two.md")
    assert tooling.capture().differences(first, self_release=True) == ("docs/link.md: a tracked difference changed",)


# eof
