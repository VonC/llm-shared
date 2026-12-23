"""Variants of the pinned Git context that one adapter call needs, and typed reads of effective settings.

Step 3 of v0.14.0 build-release-lifecycle. `git.py` stays unchanged: every
call still goes through `GitExecutionContext.run`. The objects, refs, index and
query adapters share four things here:

- `with_variables` copies a context with extra child variables, set after the
  controlled environment removed any inherited one, such as `GIT_INDEX_FILE`;
- `unattended` makes every prompt of a call fail at once: SSH otherwise reads
  the console directly, whatever Git's own prompt variables say;
- `private_index` gives a call its own index file, with an empty hooks path,
  since index commands run `post-index-change` on a private index too, and with
  the split index off, which would otherwise write into the Git directory;
- `setting` asks Git for one effective value, so Git parses it.
"""

from __future__ import annotations

import re
import shutil
import tempfile
from contextlib import contextmanager
from dataclasses import dataclass, replace
from pathlib import Path
from types import MappingProxyType
from typing import TYPE_CHECKING

from tools.release_workflow.git import GitCommandError
from tools.release_workflow.git_environment import GitEnvironment, GitPolicyError

if TYPE_CHECKING:
    import subprocess
    from collections.abc import Generator, Sequence

    from tools.release_workflow.git import GitExecutionContext

_OBJECT_ID = re.compile(r"[0-9a-f]{40}|[0-9a-f]{64}")
_UNSET_STATUS = 1
_UNATTENDED = {
    "GIT_TERMINAL_PROMPT": "0", "GIT_ASKPASS": "false", "SSH_ASKPASS": "false", "SSH_ASKPASS_REQUIRE": "force",
    "GCM_INTERACTIVE": "never", "GCM_GUI_PROMPT": "false",
}


def checked_id(object_id: str) -> str:
    """Return a full object id other than the all-zero one, which Git reads as "no object".

    Raises:
        GitPolicyError: The text is no such id. An empty expected value would
            make a ref update unconditional.
    """
    if _OBJECT_ID.fullmatch(object_id) is None or not object_id.strip("0"):
        msg = f"Not a full Git object id: {object_id[:80]!r}"
        raise GitPolicyError(msg)
    return object_id


def with_variables(git: GitExecutionContext, **variables: str) -> GitExecutionContext:
    """Return the same pinned Git with extra child variables, replacing any other spelling of their names."""
    kept = {name: value for name, value in git.environment.values.items() if name.upper() not in variables}
    return replace(git, environment=GitEnvironment(MappingProxyType({**kept, **variables}), git.environment.diagnostics))


def unattended(git: GitExecutionContext) -> GitExecutionContext:
    """Return the same pinned Git with every credential and passphrase prompt failing at once."""
    return with_variables(git, **_UNATTENDED)


@dataclass(frozen=True)
class PrivateIndex:
    """One index file of our own: commands on it run no hook and leave the user's index alone."""

    git: GitExecutionContext
    path: Path
    hooks: Path

    def run(self, arguments: Sequence[str], *, cwd: Path, stream: bytes | None = None) -> str:
        """Run one Git command on this index and return its output."""
        options = ["-c", f"core.hooksPath={self.hooks}", "-c", "core.splitIndex=false"]
        return self.git.run([*options, *arguments], cwd=cwd, input=stream).stdout


@contextmanager
def private_index(git: GitExecutionContext, source: Path | None = None) -> Generator[PrivateIndex]:
    """Provide a temporary index, empty or copied from an existing index file, and remove it afterwards.

    A copied split index still finds its shared part, which Git looks up in the
    Git directory. The copy keeps the file's time, by which Git tells a tracked
    file changed just after the index was written. A missing source is an empty index.
    """
    with tempfile.TemporaryDirectory(prefix="llm-shared-release-", ignore_cleanup_errors=True) as name:
        directory = Path(name)
        hooks, index = directory / "hooks", directory / "index"
        hooks.mkdir()
        if source is not None and source.exists():
            shutil.copy2(source, index)
        yield PrivateIndex(with_variables(git, GIT_INDEX_FILE=str(index)), index, hooks)


def _value(result: subprocess.CompletedProcess[str]) -> str | None:
    """Return the output of a `git config` read, or `None` for exit 1: the setting is unset."""
    if result.returncode == _UNSET_STATUS:
        return None
    if result.returncode:
        raise GitCommandError(result)
    return result.stdout


def setting(git: GitExecutionContext, key: str, *, cwd: Path, kind: str | None = None) -> str | None:
    """Return the effective value of one setting, read by Git as `kind` (`bool` or `path`), or `None` when unset."""
    typed = [] if kind is None else [f"--type={kind}"]
    output = _value(git.run(["config", "--null", *typed, "--get", key], cwd=cwd, check=False))
    return None if output is None else output.removesuffix("\0")


def enabled(git: GitExecutionContext, key: str, *, cwd: Path) -> bool:
    """Tell whether a yes-or-no setting is on in the effective configuration."""
    return setting(git, key, cwd=cwd, kind="bool") == "true"


def signing_format(git: GitExecutionContext, *, cwd: Path) -> str:
    """Return the configured signature format, `openpgp` by default as in Git."""
    return setting(git, "gpg.format", cwd=cwd) or "openpgp"


def openpgp_program(git: GitExecutionContext, *, cwd: Path) -> str:
    """Return the configured OpenPGP program: the last of its two setting names wins, as in Git."""
    names = r"^gpg\.(openpgp\.)?program$"
    output = _value(git.run(["config", "--null", "--type=path", "--get-regexp", names], cwd=cwd, check=False))
    return "gpg" if output is None else output.removesuffix("\0").rpartition("\0")[2].partition("\n")[2]


# eof
