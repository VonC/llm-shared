"""Exact vectors and input bytes of the blob, tree, commit and tag writers.

Step 3 of v0.14.0 build-release-lifecycle: objects are written with the path's
attributes, on a private index without hooks, signed only when asked and never
waiting for a prompt without a console; a tag body is verbatim.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.git_vector_support import ID_A, ID_B, ID_C
from tools.release_workflow.git import GitCommandError
from tools.release_workflow.git_environment import GitPolicyError
from tools.release_workflow.git_index import IndexEntry
from tools.release_workflow.git_objects import SIGNING_WRAPPER, GitObjects, RawTag

if TYPE_CHECKING:
    from collections.abc import Callable

    from tests.unit.tools.release_workflow.git_vector_support import VectorGit

_TAGGER = "Zoé <z@example.invalid> 1766000000 +0100"
_FAILURES: list[tuple[str, Callable[[GitObjects], object]]] = [
    ("hash-object", lambda objects: objects.blob("a", b"")),
    ("read-tree", lambda objects: objects.tree(ID_A, {})),
    ("commit-tree", lambda objects: objects.commit(ID_A, ID_B, "m", sign=False, interactive=False)),
    ("mktag", lambda objects: objects.tag(ID_A, "v1", _TAGGER, "m")),
    ("cat-file", lambda objects: objects.read_tag(ID_A)),
]
_MESSAGE = "2026-12-16 -- Title\n\n# heading\n\n  spaces  \r\nno final newline"


def _objects(recorder: VectorGit, *, non_interactive: bool = True) -> GitObjects:
    """Build the adapter over the recorder."""
    return GitObjects(recorder.context(non_interactive=non_interactive), recorder.root)


def test_a_blob_is_hashed_with_its_path(vector_git: VectorGit) -> None:
    """The path selects the clean filter, and the bytes arrive unchanged."""
    vector_git.reply("hash-object", f"{ID_A}\n")
    assert _objects(vector_git).blob("d/uv é.lock", b"\xff\r\n\0") == ID_A
    call = vector_git.calls[0]
    assert call.words == ("hash-object", "-w", "--stdin", "--path=d/uv é.lock")
    assert call.stream == b"\xff\r\n\0"


def test_a_tree_starts_from_its_base_on_a_private_index(vector_git: VectorGit) -> None:
    """Replacements and removals go in one call, and no command sees the user's index or hooks."""
    vector_git.reply("read-tree")
    vector_git.reply("ls-files", f"100644 {ID_A} 0\told\0")
    vector_git.reply("update-index")
    vector_git.reply("write-tree", f"{ID_C}\n")
    assert _objects(vector_git).tree(ID_A, {"new": IndexEntry("100644", ID_B), "old": None}) == ID_C
    assert [call.words for call in vector_git.calls] == [
        ("read-tree", ID_A), ("ls-files", "--stage", "-z", "--"), ("update-index", "-z", "--index-info"), ("write-tree",),
    ]
    assert vector_git.calls[2].stream == f"0 {'0' * 40}\told\x00100644 {ID_B}\tnew\0".encode()
    for call in vector_git.calls:
        assert set(call.option_values) == {"core.hooksPath", "core.splitIndex"}
        assert call.environment["GIT_INDEX_FILE"] != str(vector_git.root / ".git/index")


@pytest.mark.parametrize(("listed", "path"), [("d/x", "d"), ("d", "d/x")])
def test_a_tree_never_loses_a_path_silently(vector_git: VectorGit, listed: str, path: str) -> None:
    """A file and a directory of one name need an explicit removal of the old one."""
    vector_git.reply("read-tree")
    vector_git.reply("ls-files", f"100644 {ID_A} 0\t{listed}\0")
    vector_git.reply("update-index")
    vector_git.reply("write-tree", f"{ID_C}\n")
    objects, new = _objects(vector_git), IndexEntry("100644", ID_B)
    with pytest.raises(GitPolicyError, match=f"silently remove {listed}$"):
        objects.tree(ID_A, {path: new})
    assert not vector_git.named("update-index")
    assert objects.tree(ID_A, {path: new, listed: None}) == ID_C


@pytest.mark.parametrize("digit_count", [40, 64])
def test_a_removal_alone_has_the_width_of_the_base(vector_git: VectorGit, digit_count: int) -> None:
    """The base id tells the object format when no entry is added."""
    vector_git.reply("read-tree")
    vector_git.reply("ls-files")
    vector_git.reply("update-index")
    vector_git.reply("write-tree", f"{ID_C}\n")
    _objects(vector_git).tree("a" * digit_count, {"old": None})
    assert vector_git.named("update-index")[0].stream == f"0 {'0' * digit_count}\told\0".encode()


def test_an_unchanged_tree_updates_nothing(vector_git: VectorGit) -> None:
    """Without entries the base tree is written as it is."""
    vector_git.reply("read-tree")
    vector_git.reply("write-tree", f"{ID_C}\n")
    assert _objects(vector_git).tree(ID_A, {}) == ID_C
    assert not vector_git.named("update-index")


@pytest.mark.parametrize("interactive", [False, True])
def test_an_unsigned_commit_reads_no_signing_setting(vector_git: VectorGit, *, interactive: bool) -> None:
    """The message is UTF-8 whatever encoding the user declares, and `-S` is absent."""
    vector_git.settings = {"commit.gpgSign": "true"}
    vector_git.reply("commit-tree", f"{ID_C}\n")
    assert _objects(vector_git).commit(ID_A, ID_B, "chore: é\n", sign=False, interactive=interactive) == ID_C
    (call,) = vector_git.calls
    assert call.words == ("commit-tree", "-p", ID_B, ID_A)
    assert call.option_values == {"i18n.commitEncoding": "UTF-8"}
    assert call.stream == "chore: é\n".encode()


def test_a_console_signature_keeps_the_user_program(vector_git: VectorGit) -> None:
    """In a console the signing program may ask, as `git commit` would."""
    vector_git.reply("commit-tree", f"{ID_C}\n")
    _objects(vector_git, non_interactive=False).commit(ID_A, ID_B, "m", sign=True, interactive=True)
    (call,) = vector_git.calls
    assert call.words == ("commit-tree", "-S", "-p", ID_B, ID_A)
    assert set(call.option_values) == {"i18n.commitEncoding"}
    assert "SSH_ASKPASS_REQUIRE" not in call.environment


def test_an_unattended_openpgp_signature_uses_the_wrapper(vector_git: VectorGit) -> None:
    """The wrapper replaces the program for that call and receives the configured one."""
    vector_git.settings = {"gpg.program": "C:/a b/gpg.exe"}
    vector_git.reply("commit-tree", f"{ID_C}\n")
    _objects(vector_git).commit(ID_A, ID_B, "m", sign=True, interactive=False)
    (call,) = vector_git.named("commit-tree")
    assert call.option_values["gpg.program"] == str(SIGNING_WRAPPER)
    assert call.environment["LLM_SHARED_RELEASE_GPG"] == "C:/a b/gpg.exe"
    assert call.words[1] == "-S"


def test_the_wrapper_forbids_prompts() -> None:
    """Git's shell needs LF line endings, and the program and its arguments stay quoted."""
    text = SIGNING_WRAPPER.read_bytes().decode("utf-8")
    assert text.startswith("#!/bin/sh\n")
    assert "\r" not in text
    assert text.endswith('exec "${LLM_SHARED_RELEASE_GPG:-gpg}" --batch --pinentry-mode error "$@"\n')


def test_an_unattended_ssh_signature_fails_its_prompt(vector_git: VectorGit) -> None:
    """SSH keeps its program and asks a failing askpass, never the console."""
    vector_git.settings = {"gpg.format": "ssh"}
    vector_git.reply("commit-tree", f"{ID_C}\n")
    _objects(vector_git, non_interactive=False).commit(ID_A, ID_B, "m", sign=True, interactive=False)
    (call,) = vector_git.named("commit-tree")
    assert "gpg.program" not in call.option_values
    assert (call.environment["SSH_ASKPASS"], call.environment["SSH_ASKPASS_REQUIRE"]) == ("false", "force")


def test_another_format_is_refused_without_a_console(vector_git: VectorGit) -> None:
    """No commit is attempted when a prompt cannot be excluded."""
    vector_git.settings = {"gpg.format": "x509"}
    with pytest.raises(GitPolicyError, match="x509"):
        _objects(vector_git).commit(ID_A, ID_B, "m", sign=True, interactive=False)
    assert not vector_git.named("commit-tree")


def test_a_tag_body_is_sent_verbatim(vector_git: VectorGit) -> None:
    """No cleanup touches `#` lines, spaces or the end of the message."""
    vector_git.reply("mktag", f"{ID_C}\n")
    assert _objects(vector_git).tag(ID_A, "v1.2.3", _TAGGER, _MESSAGE) == ID_C
    (call,) = vector_git.calls
    assert call.words == ("mktag",)
    assert call.stream == f"object {ID_A}\ntype commit\ntag v1.2.3\ntagger {_TAGGER}\n\n{_MESSAGE}".encode()


@pytest.mark.parametrize(("name", "tagger"), [("", _TAGGER), ("v1\ntagger x", _TAGGER), ("v1", "a\nb"), ("v1", "a\0b")])
def test_a_header_value_cannot_add_a_header(vector_git: VectorGit, name: str, tagger: str) -> None:
    """A newline in the name or tagger is refused before Git starts."""
    with pytest.raises(GitPolicyError, match="Not a valid tag"):
        _objects(vector_git).tag(ID_A, name, tagger, "m")
    assert not vector_git.calls


def test_a_stored_tag_is_read_back_exactly(vector_git: VectorGit) -> None:
    """Every part returns unchanged, blank lines of the message included."""
    vector_git.reply("cat-file", f"object {ID_A}\ntype commit\ntag v1.2.3\ntagger {_TAGGER}\n\n{_MESSAGE}")
    assert _objects(vector_git).read_tag(ID_B) == RawTag(ID_A, "commit", "v1.2.3", _TAGGER, _MESSAGE)
    assert vector_git.calls[0].words == ("cat-file", "tag", ID_B)


@pytest.mark.parametrize("text", ["", f"object {ID_A}\ntype commit\ntag v1\n\nmessage", f"object {ID_A}\ntype commit\ntag v1\ntagger x"])
def test_an_unexpected_tag_object_is_refused(vector_git: VectorGit, text: str) -> None:
    """A missing header or separator is never guessed."""
    vector_git.reply("cat-file", text)
    with pytest.raises(GitPolicyError, match="expected headers"):
        _objects(vector_git).read_tag(ID_B)


@pytest.mark.parametrize(("command", "action"), _FAILURES)
def test_each_failed_command_keeps_its_reason(vector_git: VectorGit, command: str, action: Callable[[GitObjects], object]) -> None:
    """A refusal by Git is raised with its own message."""
    vector_git.reply(command, status=128, stderr="fatal: reason")
    with pytest.raises(GitCommandError, match="fatal: reason"):
        action(_objects(vector_git))


# eof
