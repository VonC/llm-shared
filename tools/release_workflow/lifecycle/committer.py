"""The commit of a transaction: its object, the branch move and the owned index entries, each a durable intent.

Step 9 of v0.14.0 build-release-lifecycle (design decisions Q01 and Q20),
shared by the release and the snapshot. `git commit` is not used: it runs the
project's hooks and commits whatever is staged. The tree starts from the
captured HEAD and takes the planned bytes of the owned paths, filtered as
`git add` would, so nothing else a person staged or edited can enter it.

The order is fixed. The files must still hold what the transaction wrote. The
blobs and the tree are stored, and the entries they give are in the record
before the first intent. Then come the commit object, the branch by compare and
swap from the captured HEAD, and the index entries, each compared with its
recorded baseline under Git's own lock. A failure leaves this module as an
error, and the caller restores.

Step 12 lets a snapshot give a `guard`: it is entered just before the branch
moves and left just after, so what it checks still holds when the commit is
published.
"""

from __future__ import annotations

from contextlib import nullcontext
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Self

from tools.release_workflow.git_index import IndexChange, IndexEntry
from tools.release_workflow.git_objects import GitObjects
from tools.release_workflow.lifecycle.record import Intent, IntentKind, PathState
from tools.release_workflow.lifecycle.restoration import (
    INDEX_ELEMENT,
    ProjectAccess,
    branch_ref,
    expected_file,
)
from tools.release_workflow.lifecycle.transaction import TransactionError
from tools.release_workflow.managed_restoration import FileState, read_file

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping
    from contextlib import AbstractContextManager

    from tools.release_workflow.artifacts import ArtifactDeclaration
    from tools.release_workflow.git import GitExecutionContext
    from tools.release_workflow.lifecycle.record import OwnedPath, TransactionRecord
    from tools.release_workflow.lifecycle.transaction import Transaction
    from tools.release_workflow.paths import ProjectIdentity

_CREATED_MODE = "100644"


@dataclass(frozen=True)
class CommitRequest:
    """What to commit: the captured HEAD, the planned bytes of each owned path (`None` for a deleted one), the subject, whether to sign.

    `guard` stands around the move of the branch.
    """

    baseline: str
    paths: Mapping[str, bytes | None]
    subject: str
    sign: bool
    guard: Callable[[], AbstractContextManager[None]] = nullcontext


def require_files(record: TransactionRecord, project: ProjectIdentity, state: FileState) -> None:
    """Require every owned file to hold its original or its written value.

    Raises:
        TransactionError: The message names each other file and what it holds.
    """
    readings = ((owned.path, read_file(project, expected_file(owned))) for owned in record.paths)
    changed = [f"{path} ({reading})" for path, reading in readings if reading.state is not state]
    if changed:
        msg = f"files changed while the {record.kind} was prepared: {', '.join(changed)}"
        raise TransactionError(msg)


@dataclass(frozen=True)
class Committer:
    """Commit for the transactions of one project, through its adapters."""

    access: ProjectAccess
    objects: GitObjects

    @classmethod
    def of(cls, declaration: ArtifactDeclaration, git: GitExecutionContext) -> Self:
        """Bind the production adapters to the root of a project."""
        return cls(ProjectAccess.of(declaration, git), GitObjects(git, declaration.project.root))

    def commit(self, transaction: Transaction, request: CommitRequest) -> str:
        """Commit the owned paths, move the branch and update their index entries; return the commit.

        Raises:
            TransactionError: A file no longer holds what the transaction wrote; nothing was stored.
            RefRefusedError: The branch no longer names the captured HEAD.
            IndexConflictError: An owned entry was staged meanwhile; no entry changed.
            ValueError: Git refused another write, a signature included, or the guard refused the branch move.
        """
        require_files(transaction.record, self.access.declaration.project, FileState.WRITTEN)
        built = tuple(self._built(owned, request.paths[owned.path]) for owned in transaction.record.paths)
        tree = self.objects.tree(request.baseline, {owned.path: owned.planned.index for owned in built})
        transaction.save(replace(transaction.record, paths=built))
        commit = transaction.perform(
            Intent(IntentKind.COMMIT, tree, request.baseline),
            lambda: self.objects.commit(tree, request.baseline, f"{request.subject}\n", sign=request.sign,
                                        interactive=not self.objects.git.non_interactive))
        branch = branch_ref(transaction.record)
        with request.guard():
            transaction.perform(Intent(IntentKind.BRANCH, branch, request.baseline, commit),
                                lambda: self.access.refs.move(branch, commit, request.baseline))
        changes = [IndexChange(owned.path, owned.baseline.index, owned.planned.index) for owned in built]
        transaction.perform(Intent(IntentKind.INDEX, INDEX_ELEMENT), lambda: self.access.index.apply(changes))
        return commit

    def _built(self, owned: OwnedPath, content: bytes | None) -> OwnedPath:
        """Store the planned bytes of one path, and give the path the index entry they make; a file keeps its mode."""
        if content is None:
            return owned
        mode = _CREATED_MODE if owned.baseline.index is None else owned.baseline.index.mode
        return replace(owned, planned=PathState(owned.planned.sha256, IndexEntry(mode, self.objects.blob(owned.path, content))))


# eof
