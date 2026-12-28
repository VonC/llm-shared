"""What a release must still be when its gate ends, for a consumer and for a tooling that releases itself.

Step 11 of v0.14.0 build-release-lifecycle (design section "Identity checks
before the valid marker"). Each case changes one thing after a complete release
and reads the findings; an untouched release has none.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.git_write_simulation import (
    MAIN,
    SimulatedCommit,
)
from tests.unit.tools.release_workflow.lifecycle_support import (
    CREATED,
    DELETED,
    TAG,
    UNRELATED,
    VERSION,
    WRITTEN,
)
from tests.unit.tools.release_workflow.post_support import (
    ENGINE,
    NOTES,
    TEMPLATE,
    Posts,
    posts,
)
from tools.release_workflow.git_index import IndexEntry
from tools.release_workflow.git_queries import CommitChange, StatusRecord
from tools.release_workflow.lifecycle.record import IntentKind, KeptPath
from tools.release_workflow.lifecycle.validation import (
    Finding,
    check_identity,
    gate_changes,
    written,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

_CHANGE = "no change since the release was prepared"


@pytest.fixture
def consumer(git_sandbox: GitSandbox, lock_facts: LockFacts) -> Posts:
    """A released project beside its tooling."""
    return posts(git_sandbox, lock_facts, saved=False)


@pytest.fixture
def own(git_sandbox: GitSandbox, lock_facts: LockFacts) -> Posts:
    """A tooling that released itself."""
    return posts(git_sandbox, lock_facts, own=True, saved=False)


def _findings(release: Posts) -> list[str]:
    """Name the elements that differ."""
    return [finding.element for finding in check_identity(release.project.record, release.view())]


# A consumer.


def test_an_untouched_release_is_proved_with_one_status_for_each_repository(consumer: Posts) -> None:
    """Nothing differs, and each repository was listed once."""
    view = consumer.view()
    assert (check_identity(consumer.project.record, view), gate_changes(consumer.project.record, view)) == ((), ())
    assert view.change is None
    for simulation in (consumer.project.simulation, consumer.tooling_simulation):
        assert [call[0] for call in simulation.facts.calls].count("status") == 1


def test_another_branch_at_the_same_commit_is_no_longer_the_release(consumer: Posts) -> None:
    """HEAD must be attached to the branch the release was made on."""
    record, view = consumer.project.record, consumer.view()
    assert check_identity(record, replace(view, head="refs/heads/other")) == (Finding("HEAD", MAIN, "refs/heads/other"),)
    assert str(check_identity(record, replace(view, head=None))[0]) == f"HEAD: expected {MAIN}, found a detached commit"


def test_a_moved_branch_and_a_replaced_tag_are_named(consumer: Posts) -> None:
    """Each with both objects."""
    record, view, project = consumer.project.record, consumer.view(), consumer.project
    assert check_identity(record, replace(view, branch=project.head)) == (Finding(MAIN, project.commit, project.head),)
    assert check_identity(record, replace(view, branch=None)) == (Finding(MAIN, project.commit, "absent"),)
    assert check_identity(record, replace(view, tag=None)) == (Finding(TAG, project.tag, "absent"),)


@pytest.mark.parametrize(("name", "content"), [(VERSION, b"0.15.0 -- Other\n"), (VERSION, None), (CREATED, None), (DELETED, b"# Old\n")])
def test_an_owned_file_that_changed_is_named(consumer: Posts, name: str, content: bytes | None) -> None:
    """Edited, removed, or back although the release deleted it."""
    consumer.project.write(name, content)
    assert _findings(consumer) == [name]


def test_an_edit_that_is_only_staged_is_found_in_the_index(consumer: Posts) -> None:
    """The file on disk still holds the release."""
    entry = consumer.project.entry(b"staged\n")
    consumer.project.stage(VERSION, entry)
    finding, = check_identity(consumer.project.record, consumer.view())
    assert (finding.element, entry is not None and entry.object_id in finding.found) == (f"index entry of {VERSION}", True)
    consumer.project.stage(VERSION, consumer.project.entry(WRITTEN[VERSION]))
    consumer.project.stage(DELETED, entry)
    assert _findings(consumer) == [f"index entry of {DELETED}"]


@pytest.mark.parametrize(("path", "words"), [
    (NOTES, "a tracked difference appeared"), (ENGINE, "a tracked difference appeared"),
    ("tools/release_workflow/extra.py", "an untracked executable input appeared"),
    ("tools/review_exchange_models/__init__.py", "an alternative of a bound module appeared"),
])
def test_a_tooling_that_changed_during_the_gate_is_named(consumer: Posts, path: str, words: str) -> None:
    """Whatever the file, since the release names that tooling."""
    consumer.edit_tooling(path, b"changed\n")
    finding, = check_identity(consumer.project.record, consumer.view())
    assert (finding.element, finding.expected) == ("the release tooling", _CHANGE)
    assert words in finding.found


def test_a_tooling_that_moved_or_is_another_one_is_named(consumer: Posts) -> None:
    """A new commit there, and another checkout that runs `post`."""
    consumer.tooling_simulation.declare_commit(consumer.tooling, {ENGINE: b"MAIN = 2\n"})
    assert "HEAD moved from" in check_identity(consumer.project.record, consumer.view())[0].found
    record = consumer.project.record
    moved = replace(record, fingerprint=replace(record.fingerprint, root=consumer.tooling / "other"))
    assert check_identity(moved, consumer.view())[0] == Finding("the release tooling", str(consumer.tooling / "other"), str(consumer.tooling))


def test_tags_fetched_into_the_tooling_change_nothing(consumer: Posts) -> None:
    """Another description of the same code is no difference, and Git is not even asked for one."""
    consumer.tooling_simulation.facts.description = "v0.15.0-0-gabc1234"
    assert _findings(consumer) == []
    assert "describe" not in [call[0] for call in consumer.tooling_simulation.facts.calls]


def test_a_record_that_names_no_object_proves_nothing(consumer: Posts) -> None:
    """A release without its branch move cannot be compared."""
    record = replace(consumer.project.record, intents=())
    with pytest.raises(ValueError, match="names no object for refs/heads/main"):
        written(record, IntentKind.BRANCH, MAIN)


# Other tracked files of a consumer.


def test_what_the_gate_did_to_other_tracked_files_is_a_warning(consumer: Posts) -> None:
    """The file is named and kept, an untracked output is ignored, and the identity still holds."""
    consumer.project.write(UNRELATED, b"written by the gate\n")
    consumer.project.write("report.txt", b"output\n")
    view = consumer.view()
    assert gate_changes(consumer.project.record, view) == (f"warning: {UNRELATED} changed during the gate and is left as it is",)
    assert check_identity(consumer.project.record, view) == ()


def test_a_difference_older_than_the_gate_is_named_only_when_it_changed(consumer: Posts) -> None:
    """The same digest, status and entry say nothing; another digest, or none any more, does."""
    entry = IndexEntry("100644", "b" * 40)
    before = KeptPath(UNRELATED, ".M", entry, "1" * 64)
    record, view = replace(consumer.project.record, gate_entry=(before,)), consumer.view()
    assert gate_changes(record, replace(view, kept=(before,))) == ()
    assert len(gate_changes(record, replace(view, kept=(replace(before, digest="2" * 64),)))) == 1
    assert len(gate_changes(record, replace(view, kept=()))) == 1


def test_an_owned_path_is_never_only_a_warning(consumer: Posts) -> None:
    """The identity refuses it, so it is not said twice."""
    consumer.project.write(VERSION, b"0.15.0 -- Other\n")
    assert gate_changes(consumer.project.record, consumer.view()) == ()


# A tooling that releases itself.


def test_the_release_commit_is_the_one_expected_move_of_the_tooling(own: Posts) -> None:
    """The project is listed once, as the tooling; its own commit is accepted."""
    view = own.view()
    assert check_identity(own.project.record, view) == ()
    assert view.change == CommitChange((own.project.head,), tuple(sorted(WRITTEN)))
    assert [call[0] for call in own.project.simulation.facts.calls].count("status") == 1


@pytest.mark.parametrize("path", [NOTES, ENGINE, TEMPLATE, UNRELATED])
def test_any_tracked_edit_refuses_a_release_of_the_tooling_by_itself(own: Posts, path: str) -> None:
    """The rules template is an input of the engine, and any other file belongs to the tooling too: no mere warning."""
    own.edit_tooling(path, b"changed\n")
    view = own.view()
    assert check_identity(own.project.record, view) == (Finding("the release tooling", _CHANGE, f"{path}: a tracked difference appeared"),)
    assert gate_changes(own.project.record, view) == ()


def test_an_untracked_engine_module_refuses_it_too(own: Posts) -> None:
    """Python would load it."""
    own.edit_tooling("tools/release_workflow/extra.py", b"")
    assert _findings(own) == ["the release tooling"]


def test_a_later_commit_is_no_release_commit(own: Posts) -> None:
    """The branch and the tooling's own HEAD both moved."""
    own.project.simulation.point(MAIN, own.project.user_commit(own.project.commit))
    assert _findings(own) == [MAIN, "HEAD of the tooling"]


def _other_parent(own: Posts) -> CommitChange:
    """Give the release commit another parent."""
    return CommitChange((own.project.commit,), (VERSION,))


def _orphan(_own: Posts) -> CommitChange:
    """Give it none."""
    return CommitChange((), (VERSION,))


def _foreign_path(own: Posts) -> CommitChange:
    """Let it change a file the release does not own."""
    return CommitChange((own.project.head,), (NOTES, VERSION))


@pytest.mark.parametrize(("change", "element", "found"), [
    (_other_parent, "the parent of", None), (_orphan, "the parent of", "absent"), (_foreign_path, "the paths of", NOTES)])
def test_a_release_commit_of_another_content_is_refused(own: Posts, change: Callable[[Posts], CommitChange], element: str, found: str | None) -> None:
    """One parent, the captured HEAD, and only the owned paths."""
    finding, = check_identity(own.project.record, replace(own.view(), change=change(own)))
    assert finding.element == f"{element} {own.project.commit}"
    assert finding.found == (own.project.commit if found is None else found)


def test_a_release_that_owns_code_is_refused(own: Posts) -> None:
    """The commit may hold no executable input, even one the record owns."""
    record = own.project.record
    owned = replace(record, paths=(*record.paths, replace(record.paths[0], path=ENGINE)))
    view = own.view()
    entry = record.paths[0].planned.index
    seen = replace(view, files=(*view.files, view.files[0]), index={**view.index, ENGINE: entry}, change=CommitChange((own.project.head,), (ENGINE,)))
    finding, = check_identity(owned, seen)
    assert (finding.element, finding.found) == (f"the paths of {own.project.commit}", ENGINE)


def test_a_change_the_simulation_reads_comes_from_the_stored_trees(own: Posts) -> None:
    """The first commit of a repository has no parent and changes everything it holds."""
    simulation = own.project.simulation
    tree = simulation.store_tree({VERSION: IndexEntry("100644", simulation.hashed(VERSION, b"x\n"))})
    first = simulation.store_commit(SimulatedCommit(tree, None, "first\n"))
    assert simulation.queries(own.project.root).commit_change(first) == CommitChange((), (VERSION,))


def test_a_renamed_tracked_file_is_named_by_its_new_name(consumer: Posts) -> None:
    """A gate that renames a file changed two paths; the status gives one record."""
    consumer.project.simulation.facts.declared_status.append(StatusRecord("new.txt", "R.", None, UNRELATED))
    assert gate_changes(consumer.project.record, consumer.view())[-1] == "warning: new.txt changed during the gate and is left as it is"


# eof
