"""Commit-signing readiness and the settings that ask for signed tags.

Step 3 of v0.14.0 build-release-lifecycle (design decisions Q02 and Q03): the
program and the configured key are looked for, nothing is signed, and no
program runs when no scope asks for signing.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tools.release_workflow.git_queries import (
    GitQueries,
    SigningReadiness,
    command_words,
)

if TYPE_CHECKING:
    from pathlib import Path

    from tests.unit.tools.release_workflow.git_vector_support import VectorGit

_PROGRAM = "llm-shared-release-program"
_KEY = "ssh-ed25519 AAAAkey"
_READY = SigningReadiness(required=True)
_LISTED = "sec:-:255:22:AE872540122E9169:1:2::u:::{caps}:::{held}::ed25519:::0:\n"


def _ready(recorder: VectorGit, **settings: str) -> SigningReadiness:
    """Ask for the readiness of a configuration that signs commits."""
    recorder.settings = {"commit.gpgSign": "true", **{name.replace("__", "."): value for name, value in settings.items()}}
    return GitQueries(recorder.context(), recorder.root).signing_readiness()


def _programs(recorder: VectorGit) -> list[tuple[str, ...]]:
    """Return the external programs asked for, in order."""
    return [call.words[1:] for call in recorder.named(_PROGRAM)]


@pytest.mark.parametrize("settings", [{}, {"commit.gpgSign": "false", "gpg.format": "ssh"}])
def test_unsigned_commits_need_no_check(vector_git: VectorGit, settings: dict[str, str]) -> None:
    """One setting is read; no agent and no program is needed."""
    vector_git.settings = settings
    assert GitQueries(vector_git.context(), vector_git.root).signing_readiness() == SigningReadiness(required=False)
    assert [call.words[-1] for call in vector_git.calls] == ["commit.gpgSign"]


@pytest.mark.parametrize("value", [f"{_KEY} comment", f"key::{_KEY}"])
def test_a_literal_ssh_key_held_by_the_agent_is_ready(vector_git: VectorGit, value: str) -> None:
    """Comments differ between the setting and the agent; the key itself is compared."""
    vector_git.reply(_PROGRAM)
    vector_git.reply(_PROGRAM, f"ssh-rsa AAAAother x\n{_KEY} other comment\n")
    assert _ready(vector_git, gpg__format="ssh", user__signingKey=value) == _READY
    assert _programs(vector_git) == [("command", "-v", "ssh-keygen"), ("ssh-add", "-L")]
    call = vector_git.named(_PROGRAM)[0]
    assert call.option_values == {"alias.llm-shared-release-program": '!f() { "$@"; }; f'}
    assert call.environment["SSH_ASKPASS_REQUIRE"] == "force"


@pytest.mark.parametrize("named", ["key", "key.pub"])
def test_an_ssh_key_file_is_read_through_its_public_half(vector_git: VectorGit, named: str) -> None:
    """A private key path leads to the public file beside it."""
    (vector_git.root / "key").write_text("-----BEGIN OPENSSH PRIVATE KEY-----\n", encoding="utf-8")
    (vector_git.root / "key.pub").write_text(f"{_KEY} me\n", encoding="utf-8")
    vector_git.reply(_PROGRAM, f"{_KEY}\n")
    assert _ready(vector_git, gpg__format="ssh", user__signingKey=str(vector_git.root / named)) == _READY


def test_a_default_key_command_supplies_the_key(vector_git: VectorGit) -> None:
    """Without a configured key, Git takes the first line of that command."""
    vector_git.reply(_PROGRAM)
    vector_git.reply(_PROGRAM, f"key::{_KEY}\nsecond\n")
    vector_git.reply(_PROGRAM, f"{_KEY}\n")
    assert _ready(vector_git, gpg__format="ssh", gpg__ssh__defaultKeyCommand="ssh-add -L") == _READY
    assert _programs(vector_git)[1] == ("ssh-add", "-L")


@pytest.mark.parametrize(("text", "words"), [
    ("a $HOME ';' `id` $(id) b|c", ["a", "$HOME", ";", "`id`", "$(id)", "b|c"]),
    ('"a b" \'c d\' e\\ f "q\\"r" "C:\\new" \'x\\y\' ""', ["a b", "c d", "e f", 'q"r', "C:new", "x\\y", ""]),
    ("a  tail\t", ["a", "tail", ""]), ("a 'open", None), ("a\\", None),
])
def test_a_key_command_is_split_as_git_splits_it(text: str, words: list[str] | None) -> None:
    """The expected words are those Git 2.56.1 passed: quotes and escapes count, and nothing is expanded."""
    assert command_words(text) == words


@pytest.mark.parametrize(("command", "status", "started"), [("key-tool 'a b' $HOME", 1, True), ("key-tool 'open", 0, False), (" key-tool", 0, False)])
def test_a_key_command_that_fails_supplies_no_key(vector_git: VectorGit, command: str, status: int, *, started: bool) -> None:
    """A key printed before the failure is ignored, as in Git, and a malformed command is not started."""
    vector_git.reply(_PROGRAM)
    vector_git.reply(_PROGRAM, f"key::{_KEY}\n", status)
    problem = _ready(vector_git, gpg__format="ssh", gpg__ssh__defaultKeyCommand=command).problem
    assert problem is not None
    assert "no SSH signing key is configured" in problem
    assert _programs(vector_git)[1:] == ([("key-tool", "a b", "$HOME")] if started else [])


@pytest.mark.parametrize(("kind", "key", "listed"), [("ssh", _KEY, f"{_KEY}\n"), ("openpgp", "ABCD", _LISTED.format(caps="scSC", held="+"))])
def test_a_listing_that_fails_proves_nothing(vector_git: VectorGit, kind: str, key: str, listed: str) -> None:
    """The right key followed by a failure is no usable key."""
    vector_git.reply(_PROGRAM)
    vector_git.reply(_PROGRAM, listed, 2)
    assert _ready(vector_git, gpg__format=kind, user__signingKey=key).problem is not None

def test_the_agent_of_the_configured_ssh_program_is_asked(vector_git: VectorGit) -> None:
    """Windows ships its own OpenSSH, whose agent is not the one of Git's tools."""
    tools: Path = vector_git.root / "Open SSH"
    tools.mkdir()
    for name in ("ssh-keygen.exe", "ssh-add.exe"):
        (tools / name).touch()
    vector_git.reply(_PROGRAM, f"{_KEY}\n")
    assert _ready(vector_git, gpg__format="ssh", user__signingKey=_KEY, gpg__ssh__program=str(tools / "ssh-keygen.exe")) == _READY
    assert _programs(vector_git)[1] == (str(tools / "ssh-add.exe"), "-L")


@pytest.mark.parametrize("key", ["", "absent-file"])
def test_an_unknown_ssh_key_is_reported(vector_git: VectorGit, key: str) -> None:
    """No key, or a path without a readable public key, stops before the agent is asked."""
    vector_git.reply(_PROGRAM)
    problem = _ready(vector_git, gpg__format="ssh", user__signingKey=key).problem
    assert problem is not None
    assert "no SSH signing key is configured" in problem
    assert ("ssh-add", "-L") not in _programs(vector_git)


@pytest.mark.parametrize(("status", "listed"), [(0, "ssh-ed25519 AAAAother x\n"), (1, "The agent has no identities.\n"), (2, "")])
def test_a_key_outside_the_agent_is_reported(vector_git: VectorGit, status: int, listed: str) -> None:
    """Another key, an empty agent and no agent all prevent the signature."""
    vector_git.reply(_PROGRAM)
    vector_git.reply(_PROGRAM, listed, status)
    problem = _ready(vector_git, gpg__format="ssh", user__signingKey=_KEY).problem
    assert problem is not None
    assert "agent does not hold" in problem


@pytest.mark.parametrize(("kind", "name"), [("ssh", "SSH signing program ssh-keygen"), ("openpgp", "OpenPGP program gpg")])
def test_a_missing_program_is_reported(vector_git: VectorGit, kind: str, name: str) -> None:
    """The program is looked for where Git would find it."""
    vector_git.reply(_PROGRAM, status=1)
    assert _ready(vector_git, gpg__format=kind).problem == f"the {name} cannot be found"
    assert len(_programs(vector_git)) == 1


@pytest.mark.parametrize(("key", "asked"), [("ABCD", "ABCD"), ("", "Zoé <z@example.invalid>")])
def test_a_listed_openpgp_key_is_ready(vector_git: VectorGit, key: str, asked: str) -> None:
    """The configured key is asked for, or the committer's as Git does; no trust database is created."""
    vector_git.reply("var", "Zoé <z@example.invalid> 1766000000 +0100\n")
    vector_git.reply(_PROGRAM)
    vector_git.reply(_PROGRAM, _LISTED.format(caps="scSC", held="+"))
    assert _ready(vector_git, user__signingKey=key, gpg__program="C:/g/gpg.exe") == _READY
    assert _programs(vector_git)[1] == (
        "C:/g/gpg.exe", "--batch", "--trust-model", "always", "--with-colons", "--list-secret-keys", "--", asked,
    )


@pytest.mark.parametrize("listed", [
    "", "uid:-::::1::\n", _LISTED.format(caps="cSC", held="+"), _LISTED.format(caps="scSC", held="#"),
    _LISTED.format(caps="scSC", held="+").replace("sec:-", "sec:e"), _LISTED.format(caps="scSC", held="+").replace("sec:-", "sec:r"),
])
def test_an_unusable_openpgp_key_is_reported(vector_git: VectorGit, listed: str) -> None:
    """Absent, not signing, offline, expired and revoked keys cannot sign."""
    vector_git.reply(_PROGRAM)
    vector_git.reply(_PROGRAM, listed)
    assert _ready(vector_git, user__signingKey="ABCD").problem == "gpg lists no usable secret signing key for ABCD"


def test_another_format_is_not_supported(vector_git: VectorGit) -> None:
    """The release refuses what it cannot check, before any program runs."""
    assert _ready(vector_git, gpg__format="x509").problem == "signing commits in the x509 format is not supported by a release"
    assert not _programs(vector_git)


@pytest.mark.parametrize(("settings", "found"), [
    ({}, None), ({"tag.gpgSign": "true"}, "tag.gpgSign"), ({"tag.gpgSign": "false", "tag.forceSignAnnotated": "true"}, "tag.forceSignAnnotated"),
])
def test_the_setting_that_asks_for_signed_tags_is_named(vector_git: VectorGit, settings: dict[str, str], found: str | None) -> None:
    """The refusal of a release names it, whether commits are signed or not."""
    vector_git.settings = settings
    assert GitQueries(vector_git.context(), vector_git.root).tag_signing_setting() == found


# eof
