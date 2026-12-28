"""What a person reads after a restoration or a recovery: outcomes, manual steps and commands to type.

Step 7 of v0.14.0 build-release-lifecycle (design decisions Q06, Q22, Q23 and
Q27). Every text that proposes a command stands here, so a report and a later
command never word the same step in two ways. Nothing here reads or changes
anything, and the engine runs none of these commands: each one is for the
person, on a value the engine must not decide about.

A manual step only brings one element back to a value the restoration accepts.
Typing `crel` again then does the rest under the usual checks.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

    from tools.release_workflow.git_index import IndexEntry
    from tools.release_workflow.lifecycle.record import Outcome, TransactionRecord

AGAIN = "then type crel again"
RECOVER = "recover it with crel"
ABSENT = "absent"
ARCHIVE = "a.release-archive"
NOTHING_PENDING = "there is nothing to recover: no release or snapshot of this project is pending"


def finish(identifier: str) -> str:
    """Say how to end a release whose gate passed: validate it again, or undo it."""
    return f"finish it with post --transaction {identifier} 0, or {RECOVER}"


def shown_entry(entry: IndexEntry | None) -> str:
    """Show an index entry, or its absence."""
    if entry is None:
        return ABSENT
    stage = f" at stage {entry.stage}" if entry.stage else ""
    return f"{entry.mode} {entry.object_id}{stage}"


def target_name(record: TransactionRecord) -> str:
    """Name what a transaction makes: the tag of a release, the version of a snapshot."""
    return record.target.tag or record.target.version


def outcome_line(record: TransactionRecord, outcome: Outcome) -> str:
    """Report how a transaction ended or where it stopped, with its normalized status and the raw one of its gate."""
    gate = "" if record.gate is None else f", gate status {record.gate.raw}"
    return f"{record.kind} outcome: {outcome} {target_name(record)} (status {outcome.status}{gate})"


def attach_head(branch: str) -> str:
    """Say how to return to the branch of the transaction."""
    return f"return to it with: git switch {branch}, {AGAIN}"


def free_index(lock: Path) -> str:
    """Say what to do about a lock file of the index, which the engine never deletes."""
    return f"check that no Git process works in this repository, delete {lock}, {AGAIN}"


def free_tag(ref: str, found: str) -> str:
    """Say how to delete exactly the tag that was found, once a person knows whose it is."""
    return f"look at it with: git show {found}; once you know that nobody needs it, delete it with: git update-ref -d {ref} {found}, {AGAIN}"


def return_branch(ref: str, baseline: str, found: str | None) -> str:
    """Say how to bring the branch back to where the transaction started, keeping later commits under another name."""
    if found is None:
        return f"create it again with: git update-ref {ref} {baseline}, {AGAIN}"
    return (f"keep its commits under a name of your choice with: git branch NAME {found}; "
            f"move it back with: git update-ref {ref} {baseline} {found}, {AGAIN}")


def return_entry(path: str, baseline: IndexEntry | None) -> str:
    """Say how to bring one index entry back, leaving the file on disk alone."""
    if baseline is None:
        return f'take it out of the index with: git update-index --force-remove -- "{path}", {AGAIN}'
    return f'put it back with: git update-index --add --cacheinfo "{baseline.mode},{baseline.object_id},{path}", {AGAIN}'


def return_file(path: Path, baseline: str | None, retained: Path | None) -> str:
    """Say how to bring one file back: from its retained copy, by setting it aside, or from a source of the person's own."""
    if retained is not None:
        return f'keep what you need of it, put the original back with: copy /y "{retained}" "{path}", {AGAIN}'
    if baseline is None:
        return f"it did not exist before: move it out of the project, {AGAIN}"
    return f"put its original back from a backup or from Git (its SHA-256 is {baseline}), {AGAIN}"


def abandoned_question(lock: Path, handoff: str) -> str:
    """Ask for the removal of a lock whose record is lost, with what the lock cannot prove."""
    return (f"The operation lock {lock} is kept for {handoff}, whose record cannot be read. The lock alone does not prove that its gate "
            "ended. Answer yes only after checking yourself that no build of this project still runs. Remove this lock?")


def manual_path(home: Path, identifier: str) -> tuple[str, ...]:
    """Give the way out of a transaction whose record is lost; the engine never moves or deletes its files."""
    return (
        f"to settle {identifier} by hand:",
        "  1. copy the files named above to another place, unchanged",
        "  2. compare the project's files with the original.* copies of that evidence; check the index, the branch, the release tag and the "
        "commits against something else, such as git reflog, the tag's message or a backup: the evidence does not prove them",
        f"  3. if you have a backup of its record, put it back at {home / f'a.release-transaction.{identifier}' / 'record.json'}, {AGAIN}",
        f"  4. without one, and only once everything is settled, no build runs and no lock is kept, move the whole set into a new directory "
        f"{home / ARCHIVE / f'<timestamp>-{identifier}'}",
    )


# eof
