"""Read-only Git questions of the release preflight: status, HEAD, identities and signing readiness.

Step 3 of v0.14.0 build-release-lifecycle (design decisions Q02 and Q03).
Nothing here writes in the repository. A plain `status` or `describe` may
refresh the user's index and run its hook: the first is told not to, and the
second, which has no such option, runs on a private copy of the index.

The signing question runs the user's own `ssh-add` or OpenPGP program through
Git's shell, so the program found is the one Git would start. Nothing is
signed. When `commit.gpgSign` is off, no such program runs at all. A key a
failed program printed does not count.

Step 4 adds `content_ids`, a file's content as Git would store it, and what a
status record says of a submodule, whose own queries `submodule` gives.

Step 11 adds `commit_change`, the parents of one commit and every path it
changes, which a release of the tooling by itself must prove at its end.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, replace
from pathlib import Path, PureWindowsPath
from typing import TYPE_CHECKING

from tools.release_workflow.git import GitCommandError
from tools.release_workflow.git_calls import (
    checked_id,
    enabled,
    openpgp_program,
    private_index,
    setting,
    signing_format,
    unattended,
)
from tools.release_workflow.git_environment import GitPolicyError
from tools.release_workflow.git_index import LIST_ENTRIES, IndexEntry, parse_entries

if TYPE_CHECKING:
    import subprocess
    from collections.abc import Sequence

    from tools.release_workflow.git import GitExecutionContext

_STATUS = (
    "--no-optional-locks", "status", "--porcelain=v2", "-z", "--untracked-files=all", "--ignored=no",
    "--find-renames", "--ignore-submodules=none",
)
_CHANGE = ("diff-tree", "--root", "--always", "-r", "-z", "--no-renames", "--name-only", "--format=%P")
# The fields before the path of each porcelain v2 record, its type letter included.
_RECORD_FIELDS = {"1": 8, "2": 9, "u": 10, "?": 1}
_SUBMODULE_FIELD, _INDEX_MODE, _INDEX_OBJECT = 2, 4, 7
_NO_SUBMODULE = "N..."
# What differs in a submodule: its commit, its tracked files, its untracked ones.
_SUBMODULE_FLAGS = re.compile(r"S[C.][M.][U.]")
_ABSENT_MODE = "000000"
_UNTRACKED = "??"
_DETACHED_STATUS = 1
_MISSING_REF_STATUS = 1
# A rebase that stopped can hold the marker of a merge or a cherry-pick too, so it comes first.
_FIRST_MARKERS = (("rebase-merge", "rebase"), ("rebase-apply", "rebase"), ("MERGE_HEAD", "merge"))
_LAST_MARKERS = (("sequencer", "cherry-pick or revert"), ("BISECT_LOG", "bisect"))
# Git keeps these two with the refs, which are not always files.
_PSEUDO_REFS = (("CHERRY_PICK_HEAD", "cherry-pick"), ("REVERT_HEAD", "revert"))
_IDENTITY = re.compile(r"(?P<name>.*) <(?P<email>[^<>]*)> \d+ [+-]\d{4}\n?")
_TAG_SIGNING = ("tag.gpgSign", "tag.forceSignAnnotated")
# Git's own shell runs the words after the alias name as one command.
_SHELL = ("-c", 'alias.llm-shared-release-program=!f() { "$@"; }; f', "llm-shared-release-program")
# One piece of a command as Git splits it without a shell: an escape, a gap, a quoted text or a plain one.
_PIECE = re.compile(
    r"""(?P<escaped>\\.)|(?P<gap>[ \t\r\n]+)|'(?P<raw>[^']*)'|"(?P<quoted>(?:[^"\\]|\\.)*)"|(?P<plain>[^\\ \t\r\n'"]+)""", re.DOTALL,
)
_SECRET_KEYS = frozenset({"sec", "ssb"})
_UNUSABLE = frozenset("deinr")
_VALIDITY, _CAPABILITIES, _TOKEN = 1, 11, 14


@dataclass(frozen=True)
class StatusRecord:
    """One difference of the worktree: its two-letter code, index entry, and other side when renamed or copied.

    The code has `.` for an unchanged side; it is `??` for an untracked file. A submodule has flags such as `SC..`,
    which tell that its commit moved, not where to.
    """

    path: str
    code: str
    index: IndexEntry | None = None
    original: str | None = None
    unmerged: bool = False
    submodule: str | None = None

    @property
    def untracked(self) -> bool:
        """Tell whether Git does not track the file."""
        return self.code == _UNTRACKED


@dataclass(frozen=True)
class Identity:
    """One resolved name and email."""

    name: str
    email: str


@dataclass(frozen=True)
class Identities:
    """Who authors and commits; the committer is also the tagger."""

    author: Identity
    committer: Identity


@dataclass(frozen=True)
class SigningReadiness:
    """Whether commits must be signed, and what prevents it when something visibly does."""

    required: bool
    problem: str | None = None


@dataclass(frozen=True)
class CommitChange:
    """What one commit is made of: its parents, and each path that differs from the only one; a merge names no path."""

    parents: tuple[str, ...]
    paths: tuple[str, ...]


class IdentityMissingError(GitCommandError):
    """Git cannot resolve the author or the committer."""

    exit_code = 2


def _malformed(record: str) -> GitPolicyError:
    """Build the refusal of a status record this module cannot read."""
    return GitPolicyError(f"Git did not report a valid status record: {record[:80]!r}")


def _status_fields(record: str) -> list[str]:
    """Split one record at the spaces before its path, which keeps its own."""
    width = _RECORD_FIELDS.get(record[:1], 0)
    fields = record.split(" ", width) if width else []
    if len(fields) != width + 1 or not fields[-1]:
        raise _malformed(record)
    return fields


def _submodule_flags(fields: Sequence[str]) -> str | None:
    """Read the submodule field of a tracked record, `None` for a path that is no submodule."""
    flags = fields[_SUBMODULE_FIELD]
    if flags == _NO_SUBMODULE:
        return None
    if _SUBMODULE_FLAGS.fullmatch(flags) is None:
        raise _malformed(" ".join(fields))
    return flags


def _tracked_record(fields: Sequence[str], original: str | None) -> StatusRecord:
    """Read a changed or renamed entry, whose index side is absent for mode 000000."""
    mode, object_id = fields[_INDEX_MODE], fields[_INDEX_OBJECT]
    entry = None if mode == _ABSENT_MODE else IndexEntry(mode, object_id)
    return StatusRecord(fields[-1], fields[1], entry, original, submodule=_submodule_flags(fields))


def parse_status(output: str) -> tuple[StatusRecord, ...]:
    """Read `status --porcelain=v2 -z`: names keep every character, a rename being followed by its other side."""
    *records, tail = output.split("\0")
    if tail:
        raise _malformed(tail)
    found: list[StatusRecord] = []
    remaining = iter(records)
    for record in remaining:
        fields = _status_fields(record)
        if fields[0] == "?":
            found.append(StatusRecord(fields[-1], _UNTRACKED))
        elif fields[0] == "u":
            found.append(StatusRecord(fields[-1], fields[1], unmerged=True, submodule=_submodule_flags(fields)))
        elif fields[0] == "1":
            found.append(_tracked_record(fields, None))
        else:
            original = next(remaining, "")
            if not original:
                raise _malformed(record)
            found.append(_tracked_record(fields, original))
    return tuple(found)


def _marked(git_directory: Path, markers: Sequence[tuple[str, str]]) -> str | None:
    """Return the operation of the first marker present in a worktree's Git directory."""
    return next((operation for name, operation in markers if (git_directory / name).exists()), None)


def _public_key(text: str) -> tuple[str, ...] | None:
    """Return the type and body of an OpenSSH public key line, without its comment, or `None` for other text."""
    fields = text.split()
    return tuple(fields[:2]) if len(fields) > 1 and fields[0].startswith(("ssh-", "ecdsa-", "sk-")) else None


def _can_sign(line: str) -> bool:
    """Tell whether one `--with-colons` record is a present, valid secret key that signs."""
    fields = line.split(":")
    return (len(fields) > _TOKEN and fields[0] in _SECRET_KEYS and not _UNUSABLE.intersection(fields[_VALIDITY])
            and "s" in fields[_CAPABILITIES] and fields[_TOKEN] != "#")


def command_words(text: str) -> list[str] | None:
    """Split a command setting as Git does, no character being special to a shell; `None` for an open quote or a last backslash."""
    words, position = [""], 0
    while position < len(text):
        piece = _PIECE.match(text, position)
        if piece is None:
            return None
        position = piece.end()
        if piece["gap"]:
            words.append("")
        else:
            words[-1] += re.sub(r"\\(.)", r"\1", piece["escaped"] or piece["quoted"] or "", flags=re.DOTALL)
            words[-1] += piece["raw"] or piece["plain"] or ""
    return words


@dataclass(frozen=True)
class GitQueries:
    """Ask read-only questions of the repository whose worktree root is `cwd`."""

    git: GitExecutionContext
    cwd: Path

    def status(self) -> tuple[StatusRecord, ...]:
        """List every difference of the worktree in one call, untracked files included and ignored ones left out."""
        return parse_status(self.git.run(_STATUS, cwd=self.cwd).stdout)

    def symbolic_head(self) -> str | None:
        """Return the full name of the branch HEAD is attached to, or `None` when it is detached."""
        result = self.git.run(["symbolic-ref", "--quiet", "HEAD"], cwd=self.cwd, check=False)
        if result.returncode == _DETACHED_STATUS and not result.stderr:
            return None
        if result.returncode:
            raise GitCommandError(result)
        return result.stdout.removesuffix("\n")

    def operation_in_progress(self) -> str | None:
        """Name the merge, rebase, cherry-pick, revert or bisect this worktree is in the middle of, or `None`."""
        _, git_directory, _ = self.git.metadata(cwd=self.cwd)
        found = _marked(git_directory, _FIRST_MARKERS)
        if found is not None:
            return found
        for ref, operation in _PSEUDO_REFS:
            result = self.git.run(["rev-parse", "--verify", "--quiet", ref], cwd=self.cwd, check=False)
            if result.returncode == 0:
                return operation
            if result.returncode != _MISSING_REF_STATUS:
                raise GitCommandError(result)
        return _marked(git_directory, _LAST_MARKERS)

    def index_entries(self, paths: Sequence[str]) -> dict[str, IndexEntry | None]:
        """Return the index entry of each exact path from one call, `None` when absent; no path, no call."""
        return parse_entries(paths, self.git.run([*LIST_ENTRIES, *paths], cwd=self.cwd).stdout) if paths else {}

    def commit_change(self, commit: str) -> CommitChange:
        """Return the parents and the changed paths of a commit, from one call."""
        parents, _, paths = self.git.run([*_CHANGE, checked_id(commit)], cwd=self.cwd).stdout.partition("\0")
        return CommitChange(tuple(parents.split()), tuple(paths.removeprefix("\n").split("\0")[:-1]))

    def submodule(self, path: str) -> GitQueries | None:
        """Return the queries of a submodule's own checkout, or `None` when it is not checked out."""
        root = self.cwd / path
        return replace(self, cwd=root) if (root / ".git").exists() else None

    def content_ids(self, paths: Sequence[str]) -> dict[str, str]:
        """Return the blob id `git add` would give each file now, from one call that stores nothing; no path, no call.

        Raises:
            GitPolicyError: A path cannot be given to Git on a line of its own, or Git cannot read a file.
        """
        if not paths:
            return {}
        if any("\n" in path or path.startswith('"') for path in paths):
            msg = f"Cannot hash a path holding a line feed or starting with a quote: {[*paths]}"
            raise GitPolicyError(msg)
        output = self.git.run(["hash-object", "--stdin-paths"], cwd=self.cwd, input="".join(f"{path}\n" for path in paths).encode("utf-8")).stdout
        return {path: checked_id(line) for path, line in zip(paths, output.split(), strict=True)}

    def _identity(self, variable: str) -> Identity:
        """Resolve one identity exactly as a commit would."""
        result = self.git.run(["var", variable], cwd=self.cwd, check=False)
        if result.returncode:
            raise IdentityMissingError(result)
        match = _IDENTITY.fullmatch(result.stdout)
        if match is None:
            msg = f"Git did not report a valid identity for {variable}"
            raise GitPolicyError(msg)
        return Identity(match["name"], match["email"])

    def identities(self) -> Identities:
        """Return the author and the committer a commit would record now.

        Raises:
            IdentityMissingError: One of them cannot be resolved; Git's message says what to configure.
        """
        return Identities(self._identity("GIT_AUTHOR_IDENT"), self._identity("GIT_COMMITTER_IDENT"))

    def tag_signing_setting(self) -> str | None:
        """Return the first setting that asks for signed tags, or `None`."""
        return next((name for name in _TAG_SIGNING if enabled(self.git, name, cwd=self.cwd)), None)

    def _program(self, *command: str) -> subprocess.CompletedProcess[str]:
        """Run one program as Git would find it, with no prompt; its status is not checked."""
        return unattended(self.git).run([*_SHELL, *command], cwd=self.cwd, check=False)

    def _ssh_key_file(self) -> str:
        """Read the public half of the key file the configuration names: that file, or the `.pub` file beside it."""
        path = self.cwd / (setting(self.git, "user.signingKey", cwd=self.cwd, kind="path") or "")
        for candidate in (path, path.with_name(f"{path.name}.pub")):
            text = candidate.read_text(encoding="utf-8", errors="replace") if candidate.is_file() else ""
            if _public_key(text) is not None:
                return text
        return ""

    def _default_ssh_key(self) -> str:
        """Return the first line of the command that supplies a key when none is configured, as Git reads it.

        Git splits the setting into words itself and ignores a command that fails.
        """
        words = command_words(setting(self.git, "gpg.ssh.defaultKeyCommand", cwd=self.cwd) or "")
        if not words or not words[0]:
            return ""
        result = self._program(*words)
        return "" if result.returncode else result.stdout.partition("\n")[0]

    def _configured_ssh_key(self) -> str:
        """Return the public key text Git would sign with, or a text that is no key when none is known."""
        value = setting(self.git, "user.signingKey", cwd=self.cwd) or self._default_ssh_key()
        if not value or value.startswith(("key::", "ssh-")):
            return value.removeprefix("key::")
        return self._ssh_key_file()

    def _ssh_problem(self) -> str | None:
        """Say why SSH signing would fail: no program, no configured key, or a key its agent does not hold."""
        program = setting(self.git, "gpg.ssh.program", cwd=self.cwd, kind="path") or "ssh-keygen"
        if self._program("command", "-v", program).returncode:
            return f"the SSH signing program {program} cannot be found"
        key = _public_key(self._configured_ssh_key())
        if key is None:
            return "no SSH signing key is configured, or its public key cannot be read (user.signingKey)"
        # A program outside Git's own tools, such as the one Windows ships, talks to its own agent.
        sibling = Path(program).with_name(f"ssh-add{PureWindowsPath(program).suffix}")
        listed = self._program(str(sibling) if sibling.is_absolute() and sibling.is_file() else "ssh-add", "-L")
        if not listed.returncode and key in {_public_key(line) for line in listed.stdout.splitlines()}:
            return None
        return "the SSH agent does not hold the configured signing key (user.signingKey); load it with ssh-add"

    def _openpgp_problem(self) -> str | None:
        """Say why OpenPGP signing would fail: no program, or no usable secret key its agent reports."""
        program = openpgp_program(self.git, cwd=self.cwd)
        if self._program("command", "-v", program).returncode:
            return f"the OpenPGP program {program} cannot be found"
        key = setting(self.git, "user.signingKey", cwd=self.cwd)
        if not key:
            committer = self._identity("GIT_COMMITTER_IDENT")
            key = f"{committer.name} <{committer.email}>"
        # The program asks its agent which secret keys exist. The trust model keeps it from creating a trust database.
        listed = self._program(program, "--batch", "--trust-model", "always", "--with-colons", "--list-secret-keys", "--", key)
        if not listed.returncode and any(_can_sign(line) for line in listed.stdout.splitlines()):
            return None
        return f"{program} lists no usable secret signing key for {key}"

    def signing_readiness(self) -> SigningReadiness:
        """Tell whether commits must be signed and whether the configured key is there; nothing is signed.

        An OpenPGP passphrase that is not cached is not detected here: the
        signature itself then asks for it, or fails without a console.
        """
        if not enabled(self.git, "commit.gpgSign", cwd=self.cwd):
            return SigningReadiness(required=False)
        kind = signing_format(self.git, cwd=self.cwd)
        checks = {"ssh": self._ssh_problem, "openpgp": self._openpgp_problem}
        check = checks.get(kind)
        problem = f"signing commits in the {kind} format is not supported by a release" if check is None else check()
        return SigningReadiness(required=True, problem=problem)

    def describe(self) -> str:
        """Return `describe --tags --long --dirty --always`, computed on a private copy of the index."""
        _, git_directory, _ = self.git.metadata(cwd=self.cwd)
        with private_index(self.git, git_directory / "index") as private:
            return private.run(["describe", "--tags", "--long", "--dirty", "--always"], cwd=self.cwd).strip()


# eof
