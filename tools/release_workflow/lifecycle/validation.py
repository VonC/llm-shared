"""Prove that a release is still the one its gate tested, before its tag is marked valid.

Step 11 of v0.14.0 build-release-lifecycle (design section "Identity checks
before the valid marker"; decisions Q15 and Q16). `observe` reads everything
once: HEAD, the branch, the tag, the owned files with their index entries, and
the tooling. `check_identity` compares that with the record and names each
difference. One is enough to refuse the validation.

A tooling that releases itself moves its own HEAD. That move is expected only
as the release commit: one parent, the captured HEAD, and no changed path but
the owned ones, none of which runs. Everything else in the tooling is compared
as Git would store it.

`gate_changes` is no refusal. It names what a consumer's gate did to other
tracked files, since the gate entry was recorded. In the tooling's own release
the same edit is a change of the tooling, which the identity already refuses.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import TYPE_CHECKING

from tools.release_workflow.executable_inputs import is_executable_input
from tools.release_workflow.lifecycle import messages
from tools.release_workflow.lifecycle.dirty import captured
from tools.release_workflow.lifecycle.record import IntentKind
from tools.release_workflow.lifecycle.restoration import (
    branch_ref,
    expected_file,
    tag_ref,
)
from tools.release_workflow.managed_restoration import FileState, read_file

if TYPE_CHECKING:
    from collections.abc import Mapping

    from tools.release_workflow.git_index import IndexEntry
    from tools.release_workflow.git_queries import CommitChange, GitQueries
    from tools.release_workflow.lifecycle.record import KeptPath, TransactionRecord
    from tools.release_workflow.lifecycle.restoration import ProjectAccess
    from tools.release_workflow.lifecycle.tooling import ToolingFingerprint
    from tools.release_workflow.managed_restoration import FileReading


@dataclass(frozen=True)
class Finding:
    """One part of the release that is not what the engine wrote."""

    element: str
    expected: str
    found: str

    def __str__(self) -> str:
        """Name the element and both values."""
        return f"{self.element}: expected {self.expected}, found {self.found}"


@dataclass(frozen=True)
class ReleaseView:
    """One reading of a release and of the tooling that made it.

    Attributes:
        head: The branch HEAD is attached to, `None` when detached.
        branch: The commit of the release's branch.
        tag: The object its tag names.
        files: What the disk holds for each owned path, in the record's order.
        index: The index entry of each owned path.
        tooling: The fingerprint of the tooling that runs now.
        kept: A consumer's other tracked differences, none for the tooling's own release.
        change: The release commit as Git describes it, only for the tooling's own release.
    """

    head: str | None
    branch: str | None
    tag: str | None
    files: tuple[FileReading, ...]
    index: Mapping[str, IndexEntry | None]
    tooling: ToolingFingerprint
    kept: tuple[KeptPath, ...] = ()
    change: CommitChange | None = None


def written(record: TransactionRecord, kind: IntentKind, element: str) -> str:
    """Return the object the release wrote to a ref.

    Raises:
        ValueError: The record names none, so nothing can be proved with it.
    """
    intent = record.intent(kind, element)
    if intent is None or intent.intended is None:
        msg = f"the record of {record.transaction} names no object for {element}"
        raise ValueError(msg)
    return intent.intended


def observe(record: TransactionRecord, access: ProjectAccess, tooling: GitQueries) -> ReleaseView:
    """Read the release and the tooling at `tooling.cwd`, with one status listing for each repository.

    Raises:
        ValueError: Git refused a question.
        OSError: A file or a directory cannot be read.
    """
    project, tag, branch = access.declaration.project, tag_ref(record), branch_ref(record)
    own = tooling.cwd.samefile(project.root)
    kept = () if own else captured(project.root, (difference for difference in access.queries.status() if not difference.untracked))
    return ReleaseView(
        access.queries.symbolic_head(), access.refs.read(branch), None if tag is None else access.refs.read(tag),
        tuple(read_file(project, expected_file(owned)) for owned in record.paths),
        access.queries.index_entries([owned.path for owned in record.paths]), record.fingerprint.recapture(tooling), kept,
        access.queries.commit_change(written(record, IntentKind.BRANCH, branch)) if own else None)


def check_identity(record: TransactionRecord, view: ReleaseView) -> tuple[Finding, ...]:
    """Name everything that no longer is what this release wrote: branch, tag, owned paths, tooling."""
    return (*_refs(record, view), *_owned(record, view), *_tooling(record, view))


def _refs(record: TransactionRecord, view: ReleaseView) -> list[Finding]:
    """Compare HEAD, the branch and the tag; another branch at the same commit is another release."""
    branch, tag = branch_ref(record), tag_ref(record)
    found = [] if view.head == branch else [Finding("HEAD", branch, view.head or "a detached commit")]
    refs = [(IntentKind.BRANCH, branch, view.branch), *([] if tag is None else [(IntentKind.TAG, tag, view.tag)])]
    for kind, ref, value in refs:
        expected = written(record, kind, ref)
        if value != expected:
            found.append(Finding(ref, expected, value or messages.ABSENT))
    return found


def _owned(record: TransactionRecord, view: ReleaseView) -> list[Finding]:
    """Compare each owned path on disk and in the index, where an edit can be staged alone."""
    found: list[Finding] = []
    for owned, reading in zip(record.paths, view.files, strict=True):
        if reading.state is not FileState.WRITTEN:
            digest = owned.planned.sha256
            found.append(Finding(owned.path, messages.ABSENT if digest is None else f"SHA-256 {digest}", str(reading)))
        entry = view.index.get(owned.path)
        if entry != owned.planned.index:
            found.append(Finding(f"index entry of {owned.path}", messages.shown_entry(owned.planned.index), messages.shown_entry(entry)))
    return found


def _tooling(record: TransactionRecord, view: ReleaseView) -> list[Finding]:
    """Compare the tooling with the one that made the release; its own release commit is the one expected move."""
    before, now = record.fingerprint, view.tooling
    found = [] if os.path.normcase(before.root) == os.path.normcase(now.root) else [Finding("the release tooling", str(before.root), str(now.root))]
    if view.change is not None:
        found += _own_commit(record, view, view.change)
    changes = now.differences(before, self_release=view.change is not None)
    return found + [Finding("the release tooling", "no change since the release was prepared", change) for change in changes]


def _own_commit(record: TransactionRecord, view: ReleaseView, change: CommitChange) -> list[Finding]:
    """Accept the tooling's new HEAD only as the release commit, on the captured one, with owned paths that do not run."""
    commit = written(record, IntentKind.BRANCH, branch_ref(record))
    found = [] if view.tooling.head == commit else [Finding("HEAD of the tooling", commit, view.tooling.head)]
    if change.parents != (record.fingerprint.head,):
        found.append(Finding(f"the parent of {commit}", record.fingerprint.head, ", ".join(change.parents) or messages.ABSENT))
    owned = {path.path for path in record.paths}
    foreign = [path for path in change.paths if path not in owned or is_executable_input(path)]
    if foreign:
        found.append(Finding(f"the paths of {commit}", "the files of the release alone, none of them code", ", ".join(foreign)))
    return found


def gate_changes(record: TransactionRecord, view: ReleaseView) -> tuple[str, ...]:
    """Name what the gate of a consumer did to tracked files the release does not own; they stay as they are."""
    if view.change is not None:
        return ()
    owned = {path.path for path in record.paths}
    before = {kept.path: kept for kept in record.gate_entry or ()}
    now = {kept.path: kept for kept in view.kept}
    paths = sorted(path for path in before.keys() | now.keys() if path not in owned and before.get(path) != now.get(path))
    return tuple(f"warning: {path} changed during the gate and is left as it is" for path in paths)


# eof
