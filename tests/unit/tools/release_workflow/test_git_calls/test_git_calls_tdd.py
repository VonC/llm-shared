"""Call-scoped variables, prompts, private indexes and typed settings.

Step 3 of v0.14.0 build-release-lifecycle: what the lifecycle's four Git
adapters share is checked on the exact child environment and arguments.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.git_vector_support import ID_A
from tools.release_workflow.git import GitCommandError
from tools.release_workflow.git_calls import (
    checked_id,
    enabled,
    openpgp_program,
    private_index,
    setting,
    signing_format,
    unattended,
    with_variables,
)
from tools.release_workflow.git_environment import GitPolicyError

if TYPE_CHECKING:
    from pathlib import Path

    from tests.unit.tools.release_workflow.git_vector_support import VectorGit


@pytest.mark.parametrize("text", ["", "0" * 40, "a" * 39, "A" * 40, "main", "a" * 40 + "\n"])
def test_only_a_full_object_id_is_accepted(text: str) -> None:
    """An empty, zero, short or symbolic value never reaches a conditional write."""
    with pytest.raises(GitPolicyError, match="Not a full Git object id"):
        checked_id(text)


@pytest.mark.parametrize("width", [40, 64])
def test_both_object_formats_are_accepted(width: int) -> None:
    """SHA-1 and SHA-256 repositories are both supported."""
    assert checked_id("a" * width) == "a" * width


def test_a_private_index_variable_replaces_an_inherited_one(vector_git: VectorGit) -> None:
    """The inherited variable is removed, and the adapter's own value reaches the child."""
    git = vector_git.context(GIT_INDEX_FILE="inherited", Kept="yes")
    assert "GIT_INDEX_FILE" not in git.environment.values
    changed = with_variables(with_variables(git, SOME_NAME="1"), SOME_NAME="2")
    assert changed.environment.values["SOME_NAME"] == "2"
    assert changed.environment.values["Kept"] == "yes"
    assert changed.environment.diagnostics == git.environment.diagnostics
    assert "SOME_NAME" not in git.environment.values


def test_unattended_calls_replace_every_spelling_of_a_prompt_variable(vector_git: VectorGit) -> None:
    """An interactive context gains failing prompts, and a differently cased name does not survive beside them."""
    values = unattended(vector_git.context(non_interactive=False, ssh_askpass_require="never")).environment.values
    assert "ssh_askpass_require" not in values
    assert {name: values[name] for name in ("SSH_ASKPASS_REQUIRE", "SSH_ASKPASS", "GIT_ASKPASS", "GIT_TERMINAL_PROMPT", "GCM_INTERACTIVE")} == {
        "SSH_ASKPASS_REQUIRE": "force", "SSH_ASKPASS": "false", "GIT_ASKPASS": "false", "GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never",
    }


def test_a_private_index_runs_no_hook_and_is_removed(vector_git: VectorGit) -> None:
    """The call sees a copy of the index and an existing empty hooks path; nothing stays afterwards."""
    source = vector_git.root / ".git/index"
    vector_git.reply("ls-files", "listing")
    with private_index(vector_git.context(), source) as private:
        assert private.path.read_bytes() == b"original index"
        assert private.path.stat().st_mtime_ns == source.stat().st_mtime_ns
        assert list(private.hooks.iterdir()) == []
        assert private.run(["ls-files"], cwd=vector_git.root, stream=b"\xff\0") == "listing"
    call = vector_git.calls[0]
    assert call.environment["GIT_INDEX_FILE"] == str(private.path)
    assert call.option_values == {"core.hooksPath": str(private.hooks), "core.splitIndex": "false"}
    assert call.stream == b"\xff\0"
    assert not private.path.parent.exists()


@pytest.mark.parametrize("source", [None, "missing"])
def test_a_private_index_without_a_source_is_absent(vector_git: VectorGit, source: str | None) -> None:
    """Git reads an absent index file as an empty index."""
    path: Path | None = None if source is None else vector_git.root / source
    with private_index(vector_git.context(), path) as private:
        assert not private.path.exists()


def test_settings_are_parsed_by_git(vector_git: VectorGit) -> None:
    """The type is passed to Git, a value keeps its newlines, and an unset setting is `None`."""
    vector_git.settings = {"a.b": "x\ny", "commit.gpgSign": "true"}
    git, cwd = vector_git.context(), vector_git.root
    assert setting(git, "a.b", cwd=cwd) == "x\ny"
    assert setting(git, "a.c", cwd=cwd, kind="path") is None
    assert enabled(git, "commit.gpgSign", cwd=cwd)
    assert not enabled(git, "tag.gpgSign", cwd=cwd)
    assert [call.words for call in vector_git.calls][:3] == [
        ("config", "--null", "--get", "a.b"), ("config", "--null", "--type=path", "--get", "a.c"),
        ("config", "--null", "--type=bool", "--get", "commit.gpgSign"),
    ]


def test_an_invalid_setting_is_a_git_failure(vector_git: VectorGit) -> None:
    """A value Git cannot parse is never read as unset."""
    vector_git.reply("config", status=128, stderr="fatal: bad boolean config value 'maybe'")
    with pytest.raises(GitCommandError, match="bad boolean"):
        enabled(vector_git.context(), "commit.gpgSign", cwd=vector_git.root)


def test_the_last_openpgp_program_wins(vector_git: VectorGit) -> None:
    """Both setting names feed one program; `gpg` and `openpgp` are Git's defaults."""
    git, cwd = vector_git.context(), vector_git.root
    assert openpgp_program(git, cwd=cwd) == "gpg"
    assert signing_format(git, cwd=cwd) == "openpgp"
    vector_git.settings = {"gpg.program": "first", "gpg.openpgp.program": "C:/a b/gpg.exe", "gpg.format": "ssh"}
    assert openpgp_program(git, cwd=cwd) == "C:/a b/gpg.exe"
    assert signing_format(git, cwd=cwd) == "ssh"
    assert checked_id(ID_A) == ID_A


# eof
