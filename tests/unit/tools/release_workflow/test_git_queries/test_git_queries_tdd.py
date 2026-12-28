"""Status records, HEAD, operations in progress, index entries, identities and describe.

Step 3 of v0.14.0 build-release-lifecycle: each query has its exact vector, a
failure and its parsing. Signing readiness has its own file.

Step 11 adds the parents and the changed paths of one commit.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.git_vector_support import ID_A, ID_B, ID_C
from tools.release_workflow.git import GitCommandError
from tools.release_workflow.git_environment import GitPolicyError
from tools.release_workflow.git_index import IndexEntry
from tools.release_workflow.git_queries import (
    CommitChange,
    GitQueries,
    Identities,
    Identity,
    IdentityMissingError,
    StatusRecord,
    parse_status,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from tests.unit.tools.release_workflow.git_vector_support import VectorGit

_FAILED = 128
_FAILURES: list[tuple[str, Callable[[GitQueries], object]]] = [
    ("--no-optional-locks", lambda queries: queries.status()), ("ls-files", lambda queries: queries.index_entries(["a"])),
    ("describe", lambda queries: queries.describe()), ("config", lambda queries: queries.tag_signing_setting()),
    ("config", lambda queries: queries.signing_readiness()), ("hash-object", lambda queries: queries.content_ids(["a"])),
    ("diff-tree", lambda queries: queries.commit_change(ID_A)),
]


def _queries(recorder: VectorGit) -> GitQueries:
    """Build the adapter over the recorder."""
    return GitQueries(recorder.context(), recorder.root)


def test_status_lists_the_whole_worktree_without_refreshing_the_index(vector_git: VectorGit) -> None:
    """Explicit flags override the user's status settings, and the call takes no lock."""
    vector_git.reply("--no-optional-locks")
    assert _queries(vector_git).status() == ()
    assert vector_git.calls[0].words == (
        "--no-optional-locks", "status", "--porcelain=v2", "-z", "--untracked-files=all", "--ignored=no",
        "--find-renames", "--ignore-submodules=none",
    )


def test_status_records_keep_every_name_and_state() -> None:
    """Staged, unstaged, deleted, renamed, copied, unmerged and untracked entries, with odd names."""
    output = "\0".join((
        f"1 M. N... 100644 100644 100644 {ID_A} {ID_B} staged é",
        f"1 .M N... 100644 100755 100644 {ID_A} {ID_A} un\nstaged",
        f"1 D. N... 100644 000000 000000 {ID_A} {'0' * 40} deleted",
        f"2 RM N... 100644 100644 100644 {ID_A} {ID_C} R087 new name", "old name",
        f"2 C. N... 100644 100644 100644 {ID_A} {ID_A} C100 copy", "source",
        f"u UU N... 100644 100644 100644 100644 {ID_A} {ID_B} {ID_C} both sides",
        f"1 .M SC.. 160000 160000 160000 {ID_A} {ID_A} moved", f"u UU S.MU 160000 160000 160000 160000 {ID_A} {ID_B} {ID_C} both commits",
        "? un tracked", "",
    ))
    records = parse_status(output)
    assert records == (
        StatusRecord("staged é", "M.", IndexEntry("100644", ID_B)), StatusRecord("un\nstaged", ".M", IndexEntry("100755", ID_A)),
        StatusRecord("deleted", "D."), StatusRecord("new name", "RM", IndexEntry("100644", ID_C), "old name"),
        StatusRecord("copy", "C.", IndexEntry("100644", ID_A), "source"), StatusRecord("both sides", "UU", unmerged=True),
        StatusRecord("moved", ".M", IndexEntry("160000", ID_A), submodule="SC.."), StatusRecord("both commits", "UU", unmerged=True, submodule="S.MU"),
        StatusRecord("un tracked", "??"),
    )
    assert [record.path for record in records if record.untracked] == ["un tracked"]


@pytest.mark.parametrize("output", [
    "? cut", "x unknown\0", "\0", "? \0", "1 M. N... 100644\0", f"2 R. N... 100644 100644 100644 {ID_A} {ID_A} R100 new\0",
    f"1 .M SX.. 160000 160000 160000 {ID_A} {ID_A} odd\0",
])
def test_a_malformed_status_is_refused(output: str) -> None:
    """A cut listing never passes as a clean worktree."""
    with pytest.raises(GitPolicyError, match="valid status record"):
        parse_status(output)


def test_head_is_attached_or_detached(vector_git: VectorGit) -> None:
    """A detached HEAD is exit 1 with nothing printed; any other failure is raised."""
    vector_git.reply("symbolic-ref", "refs/heads/main\n")
    vector_git.reply("symbolic-ref", status=1)
    vector_git.reply("symbolic-ref", status=_FAILED, stderr="fatal: not a git repository")
    assert _queries(vector_git).symbolic_head() == "refs/heads/main"
    assert _queries(vector_git).symbolic_head() is None
    with pytest.raises(GitCommandError):
        _queries(vector_git).symbolic_head()
    assert vector_git.calls[0].words == ("symbolic-ref", "--quiet", "HEAD")


@pytest.mark.parametrize(("marker", "operation"), [
    ("MERGE_HEAD", "merge"), ("rebase-merge", "rebase"), ("rebase-apply", "rebase"), ("BISECT_LOG", "bisect"), ("sequencer", "cherry-pick or revert"),
])
def test_marker_files_name_the_operation(vector_git: VectorGit, marker: str, operation: str) -> None:
    """The markers are read in this worktree's own Git directory."""
    linked = vector_git.root / ".git/worktrees/linked"
    linked.mkdir(parents=True)
    (vector_git.root / ".git/MERGE_HEAD").touch()
    (linked / marker).touch()
    vector_git.reply("rev-parse", f"{vector_git.root}\n{linked}\n{vector_git.root / '.git'}\n")
    vector_git.reply("rev-parse", status=1)
    assert _queries(vector_git).operation_in_progress() == operation


@pytest.mark.parametrize(("statuses", "operation"), [((0,), "cherry-pick"), ((1, 0), "revert"), ((1, 1), None)])
def test_pseudo_refs_are_asked_to_git(vector_git: VectorGit, statuses: tuple[int, ...], operation: str | None) -> None:
    """Git may keep these two outside plain files."""
    vector_git.reply("rev-parse", f"{vector_git.root}\n{vector_git.root / '.git'}\n{vector_git.root / '.git'}\n")
    for status in statuses:
        vector_git.reply("rev-parse", status=status)
    assert _queries(vector_git).operation_in_progress() == operation
    asked = [call.words[-1] for call in vector_git.calls[1:]]
    assert asked == ["CHERRY_PICK_HEAD", "REVERT_HEAD"][:len(statuses)]


def test_an_unanswered_marker_is_a_failure(vector_git: VectorGit) -> None:
    """A Git failure never reads as "nothing in progress"."""
    vector_git.reply("rev-parse", f"{vector_git.root}\n{vector_git.root / '.git'}\n{vector_git.root / '.git'}\n")
    vector_git.reply("rev-parse", status=_FAILED, stderr="fatal: bad")
    with pytest.raises(GitCommandError):
        _queries(vector_git).operation_in_progress()


def test_index_entries_come_from_one_call(vector_git: VectorGit) -> None:
    """An absent path is `None`, and no path needs no call."""
    vector_git.reply("ls-files", f"100644 {ID_A} 0\ta\0")
    assert _queries(vector_git).index_entries([]) == {}
    assert _queries(vector_git).index_entries(["a", "b"]) == {"a": IndexEntry("100644", ID_A), "b": None}
    assert [call.words for call in vector_git.calls] == [("ls-files", "--stage", "-z", "--", "a", "b")]


@pytest.mark.parametrize(("output", "change"), [
    (f"{ID_B}\0\nversion.txt\0docs/a b.md\0", CommitChange((ID_B,), ("version.txt", "docs/a b.md"))),
    (f"{ID_B} {ID_C}\0", CommitChange((ID_B, ID_C), ())), (f"{ID_B}\0", CommitChange((ID_B,), ())), ("\0\nfirst\0", CommitChange((), ("first",))),
])
def test_a_commit_names_its_parents_and_paths(vector_git: VectorGit, output: str, change: CommitChange) -> None:
    """One plumbing call, which no configuration changes: an ordinary commit, a merge, an empty one and a first one."""
    vector_git.reply("diff-tree", output)
    assert _queries(vector_git).commit_change(ID_A) == change
    assert vector_git.calls[0].words == ("diff-tree", "--root", "--always", "-r", "-z", "--no-renames", "--name-only", "--format=%P", ID_A)


def test_both_identities_are_resolved(vector_git: VectorGit) -> None:
    """The name and email are those of a commit made now."""
    vector_git.reply("var", "Zoé <z@example.invalid> 1766000000 +0100\n")
    vector_git.reply("var", "Bot <> 1766000000 -0330\n")
    assert _queries(vector_git).identities() == Identities(Identity("Zoé", "z@example.invalid"), Identity("Bot", ""))
    assert [call.words for call in vector_git.calls] == [("var", "GIT_AUTHOR_IDENT"), ("var", "GIT_COMMITTER_IDENT")]


def test_a_missing_identity_keeps_the_advice_of_git(vector_git: VectorGit) -> None:
    """The refusal says what to configure."""
    vector_git.reply("var", "Zoé <z@example.invalid> 1766000000 +0100\n")
    vector_git.reply("var", status=_FAILED, stderr="Committer identity unknown\n\n*** Please tell me who you are.")
    with pytest.raises(IdentityMissingError, match="Committer identity unknown"):
        _queries(vector_git).identities()


def test_an_unreadable_identity_is_refused(vector_git: VectorGit) -> None:
    """Unexpected output is not split by guess."""
    vector_git.reply("var", "nobody")
    with pytest.raises(GitPolicyError, match="valid identity for GIT_AUTHOR_IDENT"):
        _queries(vector_git).identities()


def test_describe_runs_on_a_private_index(vector_git: VectorGit) -> None:
    """The refresh `--dirty` makes cannot rewrite the user's index or run its hook."""
    vector_git.reply("describe", "v0.14.0-4-gabc1234-dirty\n")
    assert _queries(vector_git).describe() == "v0.14.0-4-gabc1234-dirty"
    (call,) = vector_git.named("describe")
    assert call.words == ("describe", "--tags", "--long", "--dirty", "--always")
    assert call.environment["GIT_INDEX_FILE"] != str(vector_git.root / ".git/index")
    assert "core.hooksPath" in call.option_values


@pytest.mark.parametrize(("command", "ask"), _FAILURES)
def test_each_failed_query_keeps_its_reason(vector_git: VectorGit, command: str, ask: Callable[[GitQueries], object]) -> None:
    """A failure is raised with Git's message, never an empty answer."""
    vector_git.reply(command, status=_FAILED, stderr="fatal: reason")
    with pytest.raises(GitCommandError, match="fatal: reason"):
        ask(_queries(vector_git))


def test_content_ids_are_those_git_would_store(vector_git: VectorGit) -> None:
    """One call hashes every path with its own filters and stores nothing; no path needs no call."""
    vector_git.reply("hash-object", f"{ID_A}\n{ID_B}\n")
    assert _queries(vector_git).content_ids([]) == {}
    assert _queries(vector_git).content_ids(["a b", "é"]) == {"a b": ID_A, "é": ID_B}
    assert [(call.words, call.stream) for call in vector_git.calls] == [(("hash-object", "--stdin-paths"), "a b\né\n".encode())]


@pytest.mark.parametrize("path", ["a\nb", '"a'])
def test_a_path_git_would_read_as_another_is_refused(vector_git: VectorGit, path: str) -> None:
    """A line feed separates paths and a leading quote starts an escaped one."""
    with pytest.raises(GitPolicyError, match="Cannot hash a path"):
        _queries(vector_git).content_ids([path])
    assert not vector_git.calls


def test_a_submodule_is_asked_in_its_own_checkout(vector_git: VectorGit) -> None:
    """Without its own Git data, a question there would be answered by the repository around it."""
    folder = vector_git.root / "tools/sub"
    folder.mkdir(parents=True)
    assert _queries(vector_git).submodule("tools/sub") is None
    (folder / ".git").write_text("gitdir: elsewhere\n", encoding="utf-8")
    inside = _queries(vector_git).submodule("tools/sub")
    assert inside is not None
    assert inside.cwd == folder


# eof
