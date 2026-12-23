"""Conditional ref writes, typed refusals, ref reads and the constrained tag fetch.

Step 3 of v0.14.0 build-release-lifecycle: each write names the expected
object or absence, keeps the user's hooks, and tells a refusal from an unknown
outcome; the fetch follows one explicit mapping. Step 4 adds the deletion of
several refs in one transaction.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.git_vector_support import ID_A, ID_B
from tools.release_workflow.git import GitCommandError
from tools.release_workflow.git_environment import GitPolicyError
from tools.release_workflow.git_refs import (
    GitRefs,
    NoUpstreamError,
    RefRefusedError,
    TagFetchError,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from tests.unit.tools.release_workflow.git_vector_support import VectorGit

_TAG = "refs/tags/v1.2.3"
_INTERRUPTED = 0xC000013A
_WRITES: list[Callable[[GitRefs], None]] = [
    lambda refs: refs.create(_TAG, ID_A), lambda refs: refs.move(_TAG, ID_A, ID_B), lambda refs: refs.delete(_TAG, ID_B),
]


def _refs(recorder: VectorGit, *, non_interactive: bool = True) -> GitRefs:
    """Build the adapter over the recorder."""
    return GitRefs(recorder.context(non_interactive=non_interactive), recorder.root)


def test_every_write_names_its_expected_value(vector_git: VectorGit) -> None:
    """A creation requires absence; a move and a deletion require the old object."""
    vector_git.reply("update-ref")
    for write in _WRITES:
        write(_refs(vector_git))
    assert [call.words for call in vector_git.calls] == [
        ("update-ref", "--no-deref", _TAG, ID_A, "0" * 40),
        ("update-ref", "--no-deref", _TAG, ID_A, ID_B),
        ("update-ref", "--no-deref", "-d", _TAG, ID_B),
    ]


def test_absence_has_the_width_of_the_object_format(vector_git: VectorGit) -> None:
    """A SHA-256 repository needs a 64-digit zero id."""
    vector_git.reply("update-ref")
    _refs(vector_git).create(_TAG, "a" * 64)
    assert vector_git.calls[0].words[-1] == "0" * 64


def test_ref_writes_keep_the_user_hooks(vector_git: VectorGit) -> None:
    """No call-scoped setting replaces the hooks path."""
    vector_git.reply("update-ref")
    for write in _WRITES:
        write(_refs(vector_git))
    assert all(call.options == () for call in vector_git.calls)


@pytest.mark.parametrize("write", _WRITES)
@pytest.mark.parametrize(("status", "reason"), [
    (128, f"cannot lock ref '{_TAG}': reference already exists"), (1, f"is at {ID_A} but expected {ID_B}"),
    (128, "in 'preparing' phase, update aborted by the reference-transaction hook"),
])
def test_a_refusal_is_typed(vector_git: VectorGit, write: Callable[[GitRefs], None], status: int, reason: str) -> None:
    """A changed ref and a refusing hook are both refused writes that keep Git's reason."""
    vector_git.reply("update-ref", status=status, stderr=f"fatal: {reason}")
    with pytest.raises(RefRefusedError) as caught:
        write(_refs(vector_git))
    assert reason in str(caught.value)
    assert caught.value.ref == _TAG


def test_an_interrupted_write_is_not_a_refusal(vector_git: VectorGit) -> None:
    """The ref may have moved, so the outcome stays unknown."""
    vector_git.reply("update-ref", status=_INTERRUPTED)
    with pytest.raises(GitCommandError) as caught:
        _refs(vector_git).move(_TAG, ID_A, ID_B)
    assert not isinstance(caught.value, RefRefusedError)


@pytest.mark.parametrize("expected", ["", "0" * 40, "HEAD"])
def test_an_unconditional_value_is_refused(vector_git: VectorGit, expected: str) -> None:
    """Git would read an empty expected value as no condition."""
    for write in (lambda: _refs(vector_git).move(_TAG, ID_A, expected), lambda: _refs(vector_git).delete(_TAG, expected)):
        with pytest.raises(GitPolicyError, match="Not a full Git object id"):
            write()
    assert not vector_git.calls


@pytest.mark.parametrize("ref", ["HEAD", "main", "-d", "refs/tags/*", "refs/tags/v1^{}", "refs/tags/a b", "refs/"])
def test_only_a_full_ref_name_is_written(vector_git: VectorGit, ref: str) -> None:
    """Short names, patterns and revision expressions are refused before Git starts."""
    with pytest.raises(GitPolicyError, match="Not a full Git ref name"):
        _refs(vector_git).create(ref, ID_A)
    assert not vector_git.calls


def test_a_ref_is_read_by_its_exact_name(vector_git: VectorGit) -> None:
    """A ref below the name is not the ref itself."""
    vector_git.reply("for-each-ref", f"{_TAG} {ID_A}\n")
    vector_git.reply("for-each-ref", f"{_TAG}/x {ID_A}\n")
    assert _refs(vector_git).read(_TAG) == ID_A
    assert _refs(vector_git).read(_TAG) is None
    assert vector_git.calls[0].words == ("for-each-ref", "--format=%(refname) %(objectname)", _TAG)


def test_a_namespace_is_listed_in_one_call(vector_git: VectorGit) -> None:
    """Every private ref returns with its object."""
    prefix = "refs/release-workflow/tooling-tags/7-9"
    vector_git.reply("for-each-ref", f"{prefix}/v1 {ID_A}\n{prefix}/v2 {ID_B}\n")
    assert _refs(vector_git).under(prefix) == {f"{prefix}/v1": ID_A, f"{prefix}/v2": ID_B}
    assert len(vector_git.calls) == 1


def test_a_failed_listing_is_not_an_absent_ref(vector_git: VectorGit) -> None:
    """Git's failure is raised, never read as "no such ref"."""
    vector_git.reply("for-each-ref", status=128, stderr="fatal: missing object")
    with pytest.raises(GitCommandError, match="missing object"):
        _refs(vector_git).read(_TAG)


def test_the_upstream_of_main_is_its_configured_remote(vector_git: VectorGit) -> None:
    """The remote is read from the configuration and not contacted."""
    vector_git.settings = {"branch.main.remote": "up", "remote.up.url": "https://example.invalid/r"}
    assert _refs(vector_git).upstream_of_main() == "up"
    assert {call.words[0] for call in vector_git.calls} == {"config"}


@pytest.mark.parametrize(("settings", "reason"), [
    ({}, "no configured remote"), ({"branch.main.remote": ""}, "no configured remote"),
    ({"branch.main.remote": "."}, "local repository"), ({"branch.main.remote": "gone"}, "'gone'"),
    ({"branch.main.remote": "--upload-pack=x", "remote.--upload-pack=x.url": "u"}, "not a configured remote"),
])
def test_an_unusable_upstream_is_refused_without_a_fetch(vector_git: VectorGit, settings: dict[str, str], reason: str) -> None:
    """Unset, local, missing and option-like remotes are never guessed around."""
    vector_git.settings = settings
    with pytest.raises(NoUpstreamError, match=reason):
        _refs(vector_git).upstream_of_main()
    assert not vector_git.named("fetch")


def test_the_fetch_has_exactly_the_planned_flags(vector_git: VectorGit) -> None:
    """One mapping, no forced update, no pruning, and no prompt without a console."""
    vector_git.reply("fetch")
    _refs(vector_git).fetch_tags("up", "refs/release-workflow/tooling-tags/7-9/*")
    (call,) = vector_git.calls
    assert call.words == (
        "fetch", "--no-tags", "--no-prune", "--no-recurse-submodules", "--no-write-fetch-head", "--no-auto-maintenance", "--refmap=",
        "up", "refs/tags/*:refs/release-workflow/tooling-tags/7-9/*",
    )
    assert call.option_values == {"credential.interactive": "false"}
    assert (call.environment["GIT_TERMINAL_PROMPT"], call.environment["SSH_ASKPASS_REQUIRE"]) == ("0", "force")


def test_a_console_fetch_may_ask(vector_git: VectorGit) -> None:
    """In a console, Git asks for credentials as an ordinary fetch would."""
    vector_git.reply("fetch")
    _refs(vector_git, non_interactive=False).fetch_tags("up", "refs/tags/*")
    (call,) = vector_git.calls
    assert call.options == ()
    assert "GIT_TERMINAL_PROMPT" not in call.environment


def test_a_refused_tag_fails_the_fetch(vector_git: VectorGit) -> None:
    """An existing tag of the same name is never replaced."""
    vector_git.reply("fetch", status=1, stderr=" ! [rejected] v1 -> v1  (would clobber existing tag)")
    with pytest.raises(TagFetchError, match="would clobber"):
        _refs(vector_git).fetch_tags("up", "refs/tags/*")


@pytest.mark.parametrize(("remote", "destination"), [("up", "refs/tags/v1"), ("-x", "refs/tags/*"), ("up", "+refs/tags/*"), ("up", "tags/*")])
def test_another_mapping_is_refused(vector_git: VectorGit, remote: str, destination: str) -> None:
    """A forced or partial mapping and an option-like remote never reach Git."""
    with pytest.raises(GitPolicyError):
        _refs(vector_git).fetch_tags(remote, destination)
    assert not vector_git.calls


def test_several_refs_are_deleted_in_one_transaction(vector_git: VectorGit) -> None:
    """One call names every ref with its expected object; no ref needs no call."""
    vector_git.reply("update-ref")
    refs = _refs(vector_git)
    refs.delete_all({})
    assert not vector_git.calls
    refs.delete_all({_TAG: ID_A, f"{_TAG}4": ID_B})
    (call,) = vector_git.calls
    assert (call.words, call.options) == (("update-ref", "--no-deref", "--stdin"), ())
    assert call.stream == f"delete {_TAG} {ID_A}\ndelete {_TAG}4 {ID_B}\n".encode()


def test_a_refused_transaction_is_typed(vector_git: VectorGit) -> None:
    """One changed ref refuses them all; an interruption stays an unknown outcome."""
    vector_git.reply("update-ref", status=128, stderr=f"fatal: cannot lock ref '{_TAG}': is at {ID_B} but expected {ID_A}")
    with pytest.raises(RefRefusedError, match="cannot lock ref"):
        _refs(vector_git).delete_all({_TAG: ID_A})
    vector_git.replies.clear()
    vector_git.reply("update-ref", status=_INTERRUPTED)
    with pytest.raises(GitCommandError) as caught:
        _refs(vector_git).delete_all({_TAG: ID_A})
    assert not isinstance(caught.value, RefRefusedError)


@pytest.mark.parametrize("expected", [{"refs/tags/a b": ID_A}, {_TAG: ""}, {_TAG: "0" * 40}])
def test_a_transaction_checks_every_name_and_value(vector_git: VectorGit, expected: dict[str, str]) -> None:
    """A name with a space or an empty expected value never reaches Git."""
    with pytest.raises(GitPolicyError):
        _refs(vector_git).delete_all(expected)
    assert not vector_git.calls


def test_every_name_git_accepts_is_listed_and_deleted(vector_git: VectorGit) -> None:
    """A no-break space, a line separator and a next-line character are part of a name, not the end of a record."""
    names = [f"refs/tags/a{character}b" for character in ("\u00a0", "\u2028", "\u0085", "\u3000")]
    vector_git.reply("for-each-ref", "".join(f"{name} {ID_A}\n" for name in (*names, _TAG)))
    vector_git.reply("update-ref")
    held = _refs(vector_git).under("refs/tags")
    assert held == dict.fromkeys((*names, _TAG), ID_A)
    _refs(vector_git).delete_all(held)
    assert vector_git.calls[-1].stream == "".join(f"delete {name} {ID_A}\n" for name in (*names, _TAG)).encode()


@pytest.mark.parametrize("character", ["\n", "\t", "\x7f", "\x1f"])
def test_a_control_character_is_never_a_ref_name(vector_git: VectorGit, character: str) -> None:
    """It could start another command of the transaction."""
    with pytest.raises(GitPolicyError):
        _refs(vector_git).delete_all({f"refs/tags/a{character}b": ID_A})
    assert not vector_git.calls


# eof
