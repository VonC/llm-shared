"""The simulated writes answer as Git did: conditional refs, a locked index, a computed status and constrained fetches.

Step 3 of v0.14.0 build-release-lifecycle. Later steps trust this simulation,
so each behavior observed on real Git is checked here once, through the
interfaces of the production adapters.
"""

from __future__ import annotations

from datetime import timedelta
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.git_write_simulation import (
    MAIN,
    WriteSimulation,
)
from tools.release_workflow.git import GitCommandError
from tools.release_workflow.git_environment import GitPolicyError
from tools.release_workflow.git_index import (
    IndexChange,
    IndexConflictError,
    IndexEntry,
    IndexLockedError,
)
from tools.release_workflow.git_queries import SigningReadiness, StatusRecord
from tools.release_workflow.git_refs import (
    NoUpstreamError,
    RefRefusedError,
    TagFetchError,
)

if TYPE_CHECKING:
    from pathlib import Path

    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

_FILES = {"a.txt": b"a\n", "d/b.txt": b"b\n"}
_TAG = "refs/tags/v1.0.0"
_PRIVATE = "refs/release-workflow/tooling-tags/7-9"


@pytest.fixture
def root(git_sandbox: GitSandbox) -> Path:
    """Use project B, which holds no nested repository."""
    return git_sandbox.home / "B"


@pytest.fixture
def simulation(git_sandbox: GitSandbox, root: Path) -> WriteSimulation:
    """Declare one commit whose files, index and disk are equal."""
    simulated = WriteSimulation(git_sandbox.context())
    simulated.facts.ignored.add("B.txt")
    simulated.declare_commit(root, _FILES)
    return simulated


def _tag(simulation: WriteSimulation, root: Path, message: str = "2026 -- T\n") -> str:
    """Store an annotated tag of the current commit."""
    return simulation.objects(root).tag(simulation.facts.refs[MAIN], "v1.0.0", "T <t@example.invalid> 1766000000 -0330", message)


def test_a_commit_holds_only_the_given_changes(simulation: WriteSimulation, root: Path) -> None:
    """The tree starts from the parent, and a staged file of the user stays out."""
    parent = simulation.facts.refs[MAIN]
    simulation.facts.filters["a.txt"] = bytes.upper
    objects = simulation.objects(root)
    blob = objects.blob("a.txt", b"new\n")
    assert simulation.facts.blobs[blob] == b"NEW\n"
    commit = objects.commit(objects.tree(parent, {"a.txt": IndexEntry("100644", blob), "d/b.txt": None}), parent, "m\n", sign=True, interactive=False)
    assert simulation.files_of(commit) == {"a.txt": IndexEntry("100644", blob)}
    assert simulation.facts.commits[commit].signed
    simulation.refs(root).move(MAIN, commit, parent)
    history = simulation.git.facts.history
    assert (history.head, history.main, history.parents[commit]) == (commit, commit, (parent,))


def test_unknown_objects_are_refused(simulation: WriteSimulation, root: Path) -> None:
    """Trees, commits and tags are built on stored objects only, and a refusal is the production one."""
    objects, main, missing = simulation.objects(root), simulation.facts.refs[MAIN], "a" * 40
    tree = simulation.facts.commits[main].tree
    stored = (dict(simulation.facts.trees), dict(simulation.facts.commits))
    for action, reason in (
        (lambda: objects.tree(missing, {}), "failed to unpack tree"),
        (lambda: objects.tree(main, {"n": IndexEntry("100644", missing)}), "invalid object 100644"),
        (lambda: objects.commit(missing, main, "m", sign=False, interactive=True), "not a valid 'tree'"),
        (lambda: objects.commit(tree, missing, "m", sign=False, interactive=True), "not a valid 'commit'"),
        (lambda: objects.tag(missing, "v1", "T <t@example.invalid> 1766000000 +0100", "m"), "could not read tagged"),
        (lambda: objects.read_tag(missing), "bad file"),
    ):
        with pytest.raises(GitCommandError, match=reason) as caught:
            action()
        assert type(caught.value) is GitCommandError
    assert (simulation.facts.trees, simulation.facts.commits, simulation.facts.tags) == (*stored, {})


def test_a_ref_names_a_stored_object(simulation: WriteSimulation, root: Path) -> None:
    """A missing object is refused everywhere, and a branch takes nothing but a commit."""
    refs, main, blob = simulation.refs(root), simulation.facts.refs[MAIN], simulation.hashed("a.txt", b"a\n")
    with pytest.raises(RefRefusedError, match="unsuitable"):
        refs.create(_TAG, "a" * 40)
    with pytest.raises(RefRefusedError, match="unsuitable"):
        refs.move(MAIN, blob, main)
    refs.create(_TAG, blob)
    assert simulation.facts.refs == {MAIN: main, _TAG: blob}


def test_a_file_and_a_directory_never_displace_each_other(simulation: WriteSimulation, root: Path) -> None:
    """The simulated tree and index refuse what the production ones refuse, and allow an explicit exchange."""
    objects, update, main = simulation.objects(root), simulation.index_update(root), simulation.facts.refs[MAIN]
    before, new = simulation.index(root), IndexEntry("100644", simulation.hashed("d", b"d\n"))
    for path in ("d", "a.txt/x"):
        with pytest.raises(GitPolicyError, match="silently remove"):
            objects.tree(main, {path: new})
        with pytest.raises(IndexConflictError):
            update.apply([IndexChange(path, None, new)])
    assert simulation.index(root) == before
    update.apply([IndexChange("d", None, new), IndexChange("d/b.txt", before["d/b.txt"], None)])
    assert simulation.index(root) == {"a.txt": before["a.txt"], "d": new}
    assert simulation.files_of(objects.tree(main, {"d": new, "d/b.txt": None})) == simulation.index(root)


def test_a_tag_ref_reaches_the_version_readers(simulation: WriteSimulation, root: Path) -> None:
    """An annotated tag appears with its message, commit and tagger offset, and disappears with its ref."""
    refs, commit, tag = simulation.refs(root), simulation.facts.refs[MAIN], _tag(simulation, root)
    refs.create(_TAG, tag)
    (record,) = simulation.git.tag_records(cwd=root)
    assert (record.name, record.commit, record.annotation, record.tag_object) == ("v1.0.0", commit, "2026 -- T\n", tag)
    assert record.tagger_date is not None
    assert record.tagger_date.offset == -timedelta(hours=3, minutes=30)
    assert simulation.objects(root).read_tag(tag).message == "2026 -- T\n"
    refs.delete(_TAG, tag)
    refs.create(_TAG, commit)
    assert [entry.annotation for entry in simulation.git.tag_records(cwd=root)] == [None]


def test_a_ref_write_is_refused_unless_the_expected_object_is_held(simulation: WriteSimulation, root: Path) -> None:
    """An existing, missing or changed ref refuses the write and stays as it is."""
    refs, first, second = simulation.refs(root), _tag(simulation, root), _tag(simulation, root, "other")
    with pytest.raises(RefRefusedError, match="unable to resolve"):
        refs.move(_TAG, second, first)
    refs.create(_TAG, first)
    with pytest.raises(RefRefusedError, match="already exists"):
        refs.create(_TAG, second)
    with pytest.raises(RefRefusedError, match=f"is at {first}"):
        refs.delete(_TAG, second)
    assert refs.read(_TAG) == first


def test_an_injected_failure_comes_once_before_or_after_its_effect(simulation: WriteSimulation, root: Path) -> None:
    """A stop on each side of a write leaves the state of that side."""
    refs, tag = simulation.refs(root), _tag(simulation, root)
    simulation.fail("create", KeyboardInterrupt())
    with pytest.raises(KeyboardInterrupt):
        refs.create(_TAG, tag)
    assert refs.read(_TAG) is None
    simulation.fail("create", KeyboardInterrupt(), applied=True)
    with pytest.raises(KeyboardInterrupt):
        refs.create(_TAG, tag)
    assert refs.read(_TAG) == tag
    refs.move(_TAG, tag, tag)
    assert [call[0] for call in simulation.facts.calls] == ["tag", "create", "under", "create", "under", "move"]


def test_the_index_keeps_unrelated_entries(simulation: WriteSimulation, root: Path) -> None:
    """The production lock and comparison run on the simulated file, which readers see at once."""
    queries, blob = simulation.queries(root), simulation.hashed("a.txt", b"new\n")
    old = queries.index_entries(["a.txt", "x"])
    changes = [IndexChange("a.txt", old["a.txt"], IndexEntry("100644", blob))]
    simulation.index_update(root).apply(changes)
    assert queries.index_entries(["a.txt", "x"]) == {"a.txt": IndexEntry("100644", blob), "x": None}
    assert simulation.git.index(cwd=root) == ("a.txt", "d/b.txt")
    with pytest.raises(IndexConflictError):
        simulation.index_update(root).apply(changes)
    lock = root / ".git/index.lock"
    lock.touch()
    with pytest.raises(IndexLockedError):
        simulation.index_update(root).apply(changes)
    assert lock.exists()


def test_status_compares_head_index_and_disk(simulation: WriteSimulation, root: Path) -> None:
    """Staged, unstaged, deleted and untracked paths are found; a filtered file and an ignored one are clean."""
    queries = simulation.queries(root)
    assert queries.status() == ()
    simulation.facts.filters["a.txt"] = lambda content: content.replace(b"\r\n", b"\n")
    (root / "a.txt").write_bytes(b"a\r\n")
    assert queries.status() == ()
    (root / "a.txt").write_bytes(b"edited\n")
    (root / "d/b.txt").unlink()
    (root / "é.txt").touch()
    entries = simulation.index(root)
    simulation.stage(root, {**entries, "added": IndexEntry("100644", simulation.hashed("added", b""))})
    assert [(record.path, record.code) for record in queries.status()] == [
        ("a.txt", ".M"), ("added", "AD"), ("d/b.txt", ".D"), ("é.txt", "??"),
    ]
    simulation.stage(root, {"a.txt": IndexEntry("100644", simulation.hashed("a.txt", b"edited\n"))})
    simulation.facts.declared_status.append(StatusRecord("é.txt", "UU", unmerged=True))
    assert [(record.path, record.code) for record in queries.status()] == [("é.txt", "UU"), ("a.txt", "M."), ("d/b.txt", "D.")]


def test_worktrees_share_refs_and_keep_their_own_index(simulation: WriteSimulation, git_sandbox: GitSandbox, root: Path) -> None:
    """A linked worktree has its own index, HEAD state and operation."""
    linked = git_sandbox.linked_worktree()
    assert simulation.index(linked) == {}
    simulation.detach(linked)
    simulation.facts.operations[linked.resolve()] = "merge"
    ours, theirs = simulation.queries(root), simulation.queries(linked)
    assert (ours.symbolic_head(), ours.operation_in_progress()) == (MAIN, None)
    assert (theirs.symbolic_head(), theirs.operation_in_progress()) == (None, "merge")
    assert [record.code for record in theirs.status()] == ["D.", "D."]


def test_declared_answers_are_returned(simulation: WriteSimulation, root: Path) -> None:
    """Identities, signing, tag signing and describe are facts of the scenario."""
    queries = simulation.queries(root)
    simulation.facts.signing = SigningReadiness(required=True, problem="no key")
    simulation.facts.tag_signing = "tag.gpgSign"
    assert queries.identities() == simulation.facts.identities
    assert queries.signing_readiness().problem == "no key"
    assert queries.tag_signing_setting() == "tag.gpgSign"
    assert queries.describe() == simulation.facts.description


def test_a_fetch_adds_missing_tags_and_refuses_a_replacement(simulation: WriteSimulation, root: Path) -> None:
    """The refused tag stays, the other ones are added, and a private destination leaves the tags alone."""
    refs, mine, other = simulation.refs(root), _tag(simulation, root), _tag(simulation, root, "other")
    refs.create(_TAG, mine)
    with pytest.raises(NoUpstreamError):
        refs.upstream_of_main()
    simulation.facts.upstream = "up"
    simulation.facts.remote_tags["up"] = {"v1.0.0": other, "v2.0.0": simulation.facts.refs[MAIN]}
    refs.fetch_tags(refs.upstream_of_main(), f"{_PRIVATE}/*")
    assert refs.under(_PRIVATE) == {f"{_PRIVATE}/v1.0.0": other, f"{_PRIVATE}/v2.0.0": simulation.facts.refs[MAIN]}
    assert [tag.name for tag in simulation.git.tag_records(cwd=root)] == ["v1.0.0"]
    with pytest.raises(TagFetchError, match="would clobber"):
        refs.fetch_tags("up", "refs/tags/*")
    assert refs.read(_TAG) == mine
    assert refs.read("refs/tags/v2.0.0") is not None


# eof
