"""Create, move and delete refs by compare-and-swap, and fetch the tooling's tags.

Step 3 of v0.14.0 build-release-lifecycle (design decisions Q01, Q20 and Q25).
Every write names the object the ref must hold, or its absence. An expected
value is always a full object id, because Git reads an empty one as "no
condition". The user's hooks stay active: `reference-transaction` may refuse a
write, which is then a refused write like any other. Step 4 adds `delete_all`,
one transaction for the many tags a private fetch leaves.

`fetch_tags` is the engine's only remote operation. It follows one explicit
mapping without a forced update, and prunes nothing. A refusal can still leave
the other tags of that mapping in place, since Git applies them one by one.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING

from tools.release_workflow.git import GitCommandError
from tools.release_workflow.git_calls import checked_id, setting, unattended
from tools.release_workflow.git_environment import GitPolicyError

if TYPE_CHECKING:
    import subprocess
    from collections.abc import Mapping
    from pathlib import Path

    from tools.release_workflow.git import GitExecutionContext

# `update-ref` ends with 128 for a refused creation or move and 1 for a refused deletion.
_REFUSED = frozenset({1, 128})
# Git forbids the ASCII space and control characters in a name, and allows every other space.
_REF = re.compile(r"refs/[^\x00-\x20\x7f*?\[\\^~:]+")
_LOCAL_REMOTE = "."
_FETCH = ("fetch", "--no-tags", "--no-prune", "--no-recurse-submodules", "--no-write-fetch-head", "--no-auto-maintenance", "--refmap=")


class RefRefusedError(GitCommandError):
    """Git refused a ref write, so the ref was not changed by it."""

    exit_code = 1

    def __init__(self, result: subprocess.CompletedProcess[str], ref: str) -> None:
        """Keep the ref beside Git's own reason."""
        self.ref = ref
        super().__init__(result)


class NoUpstreamError(GitPolicyError):
    """The `main` branch names no remote a fetch could use."""

    exit_code = 2


class TagFetchError(GitCommandError):
    """The tag fetch failed, or a tag of the same name was refused; other tags may have been added."""

    exit_code = 1


def checked_ref(ref: str) -> str:
    """Return a full ref name, refusing a short name, a pattern or a revision expression."""
    if _REF.fullmatch(ref) is None:
        msg = f"Not a full Git ref name: {ref[:80]!r}"
        raise GitPolicyError(msg)
    return ref


@dataclass(frozen=True)
class GitRefs:
    """Write and read refs of the repository holding `cwd`."""

    git: GitExecutionContext
    cwd: Path

    def _update(self, ref: str, *values: str, stream: bytes | None = None) -> None:
        """Run one conditional update on the ref itself, never on a ref it names.

        Raises:
            RefRefusedError: Git refused the update.
            GitCommandError: Git ended in another way, such as an interruption:
                whether the ref changed is unknown.
        """
        result = self.git.run(["update-ref", "--no-deref", *values], cwd=self.cwd, check=False, input=stream)
        if result.returncode in _REFUSED:
            raise RefRefusedError(result, ref)
        if result.returncode:
            raise GitCommandError(result)

    def create(self, ref: str, new: str) -> None:
        """Create a ref that must be absent."""
        self._update(ref, checked_ref(ref), checked_id(new), "0" * len(new))

    def move(self, ref: str, new: str, expected: str) -> None:
        """Move a ref that must hold `expected`."""
        self._update(ref, checked_ref(ref), checked_id(new), checked_id(expected))

    def delete(self, ref: str, expected: str) -> None:
        """Delete a ref that must hold `expected`."""
        self._update(ref, "-d", checked_ref(ref), checked_id(expected))

    def delete_all(self, expected: Mapping[str, str]) -> None:
        """Delete every ref in one transaction, or none when one of them does not hold its expected object; no ref, no call."""
        if expected:
            lines = [f"delete {checked_ref(ref)} {checked_id(held)}\n" for ref, held in expected.items()]
            self._update(", ".join(expected), "--stdin", stream="".join(lines).encode("utf-8"))

    def under(self, prefix: str) -> dict[str, str]:
        """Return the refs named `prefix` or below it, with the object each one names."""
        output = self.git.run(["for-each-ref", "--format=%(refname) %(objectname)", checked_ref(prefix)], cwd=self.cwd).stdout
        # Only a line feed ends a record: a name may hold what `splitlines` also reads as a line end.
        records = (line.partition(" ") for line in output.split("\n") if line)
        return {name: checked_id(object_id) for name, _, object_id in records}

    def read(self, ref: str) -> str | None:
        """Return the object a ref names, a tag object for an annotated tag, or `None` when it is absent."""
        return self.under(ref).get(ref)

    def upstream_of_main(self) -> str:
        """Return the remote `branch.main.remote` names, without contacting it.

        Raises:
            NoUpstreamError: The setting is unset, names the local repository
                or names no configured remote.
        """
        remote = setting(self.git, "branch.main.remote", cwd=self.cwd)
        if not remote:
            msg = "the branch `main` has no configured remote"
        elif remote == _LOCAL_REMOTE:
            msg = "the branch `main` follows the local repository, not a remote"
        elif remote.startswith("-") or not setting(self.git, f"remote.{remote}.url", cwd=self.cwd):
            msg = f"the branch `main` follows {remote!r}, which is not a configured remote"
        else:
            return remote
        raise NoUpstreamError(msg)

    def fetch_tags(self, remote: str, destination: str) -> None:
        """Fetch the remote's tags into `destination`, a full ref name ending with `/*`, never replacing one.

        Raises:
            TagFetchError: The remote cannot be read, or a tag was refused.
        """
        checked_ref(destination.removesuffix("/*"))
        if not destination.endswith("/*") or remote.startswith("-"):
            msg = f"Not a tag fetch: {remote!r} into {destination!r}"
            raise GitPolicyError(msg)
        git, options = (unattended(self.git), ["-c", "credential.interactive=false"]) if self.git.non_interactive else (self.git, [])
        result = git.run([*options, *_FETCH, remote, f"refs/tags/*:{destination}"], cwd=self.cwd, check=False)
        if result.returncode:
            raise TagFetchError(result)


# eof
