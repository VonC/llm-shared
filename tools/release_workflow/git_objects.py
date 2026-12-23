"""Write blobs, trees, commits and annotated tags into the object store, without moving any ref.

Step 3 of v0.14.0 build-release-lifecycle (design decisions Q01 and Q03). An
object nobody references changes nothing a person can see, so a caller records
its id as an intent before `git_refs` publishes it.

- A blob is hashed with its path, so clean filters apply as `git add` would.
- A tree is built on a private index: the user's index and hooks are not used.
  A new entry never displaces a file or directory the caller did not remove.
- `commit-tree` ignores `commit.gpgSign`, so the caller says whether to sign.
  Without a console, OpenPGP signing goes through `signing_batch.sh` and SSH
  signing through a failing askpass, so a missing passphrase never waits.
- A tag is written by `mktag`, byte for byte and always unsigned.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from tools.release_workflow.git_calls import (
    checked_id,
    openpgp_program,
    private_index,
    signing_format,
    unattended,
    with_variables,
)
from tools.release_workflow.git_environment import GitPolicyError
from tools.release_workflow.git_index import (
    LIST_ENTRIES,
    displaced,
    index_records,
    parse_listing,
)

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

    from tools.release_workflow.git import GitExecutionContext
    from tools.release_workflow.git_index import IndexEntry

SIGNING_WRAPPER = Path(__file__).with_name("signing_batch.sh")
_TAG_HEADERS = ("object", "type", "tag", "tagger")
# A commit is recorded as UTF-8, whatever encoding the user declares for messages of their own.
_UTF8_COMMIT = ("-c", "i18n.commitEncoding=UTF-8")


@dataclass(frozen=True)
class RawTag:
    """One annotated tag as stored: its target and type, name, tagger line and message."""

    target: str
    target_type: str
    name: str
    tagger: str
    message: str


def _one_line(field: str, value: str) -> str:
    """Refuse a header value that is empty or would start another header."""
    if not value or "\n" in value or "\0" in value:
        msg = f"Not a valid tag {field}: {value[:80]!r}"
        raise GitPolicyError(msg)
    return value


def tag_body(target: str, name: str, tagger: str, message: str) -> str:
    """Return the exact text of a tag object naming a commit; the message is not cleaned up."""
    return (f"object {checked_id(target)}\ntype commit\ntag {_one_line('name', name)}\n"
            f"tagger {_one_line('tagger', tagger)}\n\n{message}")


def parse_tag(output: str) -> RawTag:
    """Read the text of a tag object holding the four headers Git writes, in order."""
    header, separator, message = output.partition("\n\n")
    fields = [line.partition(" ") for line in header.split("\n")]
    if not separator or tuple(field[0] for field in fields) != _TAG_HEADERS:
        msg = f"Git did not report a tag object with the expected headers: {output[:80]!r}"
        raise GitPolicyError(msg)
    target, target_type, name, tagger = (field[2] for field in fields)
    return RawTag(checked_id(target), target_type, name, tagger, message)


def refuse_displaced(names: Iterable[str], entries: Mapping[str, IndexEntry | None]) -> None:
    """Refuse a tree change that would drop a path nobody asked to remove."""
    lost = displaced(names, entries)
    if lost:
        msg = f"The tree change would silently remove {', '.join(lost)}"
        raise GitPolicyError(msg)


@dataclass(frozen=True)
class GitObjects:
    """Write and read objects of the repository whose worktree root is `cwd`."""

    git: GitExecutionContext
    cwd: Path

    def blob(self, path: str, content: bytes) -> str:
        """Store the given bytes as `git add` would store the file `path`, and return the blob id."""
        return checked_id(self.git.run(["hash-object", "-w", "--stdin", f"--path={path}"], cwd=self.cwd, input=content).stdout.strip())

    def tree(self, base: str, entries: Mapping[str, IndexEntry | None]) -> str:
        """Store the tree of `base` with the given entries replaced, or removed for `None`, and return its id.

        Raises:
            GitPolicyError: An entry would displace a path of `base` that is not
                among the given ones, or Git refused.
        """
        with private_index(self.git) as private:
            private.run(["read-tree", checked_id(base)], cwd=self.cwd)
            if entries:
                refuse_displaced(parse_listing(private.run(LIST_ENTRIES, cwd=self.cwd)), entries)
                records = index_records(entries, width=len(base))
                private.run(["update-index", "-z", "--index-info"], cwd=self.cwd, stream=records)
            return checked_id(private.run(["write-tree"], cwd=self.cwd).strip())

    def _unattended_signing(self) -> tuple[GitExecutionContext, list[str]]:
        """Return a context and options under which signing never waits for an answer."""
        git, kind = unattended(self.git), signing_format(self.git, cwd=self.cwd)
        if kind == "ssh":
            return git, []
        if kind == "openpgp":
            program = openpgp_program(self.git, cwd=self.cwd)
            return with_variables(git, LLM_SHARED_RELEASE_GPG=program), ["-c", f"gpg.program={SIGNING_WRAPPER}"]
        msg = f"Commits signed in the {kind} format cannot be made without a possible prompt; use a console, or SSH or OpenPGP signing"
        raise GitPolicyError(msg)

    def commit(self, tree: str, parent: str, message: str, *, sign: bool, interactive: bool) -> str:
        """Store a commit with one parent and the user's identities, and return its id.

        Raises:
            GitCommandError: Git refused, a failed signature included.
        """
        git, options = self._unattended_signing() if sign and not interactive else (self.git, [])
        arguments = [*_UTF8_COMMIT, *options, "commit-tree", *(["-S"] if sign else []), "-p", checked_id(parent), checked_id(tree)]
        return checked_id(git.run(arguments, cwd=self.cwd, input=message.encode("utf-8")).stdout.strip())

    def tag(self, target: str, name: str, tagger: str, message: str) -> str:
        """Store an unsigned annotated tag of a commit, its message verbatim, and return its id."""
        body = tag_body(target, name, tagger, message)
        return checked_id(self.git.run(["mktag"], cwd=self.cwd, input=body.encode("utf-8")).stdout.strip())

    def read_tag(self, object_id: str) -> RawTag:
        """Return the parts of a stored annotated tag."""
        return parse_tag(self.git.run(["cat-file", "tag", checked_id(object_id)], cwd=self.cwd).stdout)


# eof
