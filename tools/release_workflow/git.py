"""Pin one Windows Git executable and run explicit native subprocesses.

The release adapter does not change the legacy cross-platform Git helper.
Every invocation, including version/config probes, has a fixed executable,
copied environment and absolute cwd. Child failures retain status and stderr.

Step 1 of v0.14.0 version-sources adds typed release observations, each one
`run` call: tag records with their peeled commit and own annotation,
independent tips, tag names between two revisions, a commit count and the
candidate listing. A reachability filter naming no object raises
`GitRevisionNotFoundError` from that same call, and the tips query refuses a
command line longer than Windows accepts before any process starts.

The Git floor is 2.44.0 since that step: range selection reads every tag with
its commit in one `for-each-ref` call, and only from Git 2.44 does `%(*...)`
peel a tag of a tag to its commit (older Git stops at the inner tag object,
which no listing row explains once the inner ref is deleted). An older Git is
refused at selection with that reason, and a record still dereferenced to a
tag fails closed with it.

Step 6 of v0.14.0 git-cliff-provisioning (plan decision Q09): `run` takes
optional input bytes for Git's input stream, such as the one `fast-import`
stream of the evidence fixture. They are passed through
`subprocess.run(input=...)`, which then owns standard input, so no `stdin` is
set beside them; a call without input keeps the existing stdin rule.

Step 8 of v0.14.0 git-cliff-provisioning: `worktree_presence` tells, from one
`rev-parse --is-inside-work-tree` call through `run`, whether a directory is
inside a worktree (`true`), in Git metadata without one, a bare repository or
a `.git` directory (`false`), or in no repository (exit 128 whose stderr,
untranslated under `LC_ALL=C`, starts with `fatal: not a git repository`).
Every other answer, such as a dubious ownership refusal, is a
`GitCommandError`, never an absence. Only `gcliff` asks it.

Step 1 of v0.14.0 changelog-management adds, each in one call: the tagger
date (`TaggerDate`) and own tag object of an annotated tag in the same tag
listing, both `None` for a lightweight tag; `path_status`, whose explicit
`status` flags report every untracked and ignored candidate whatever the
user's configuration, a directory record covering its descendants and no
record meaning clean tracked, a staged deletion with `??` or `!!` one state;
`commit_graph`, one `rev-list --parents`; and `head_commit`, where exit 1
with nothing on either stream (an unborn HEAD) is a missing revision. The
simulation reads its raw output through the public parsers.

Step 4 of v0.14.0 build-release-lifecycle: the tag listing reads any ref
namespace, so the tooling's private tags go through the same parser.
"""

from __future__ import annotations

import os
import re
import subprocess
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta, timezone
from enum import Enum
from pathlib import Path
from types import MappingProxyType
from typing import TYPE_CHECKING

from tools.release_workflow.git_environment import (
    ConfigEntry,
    GitEnvironment,
    GitPolicyError,
    controlled_environment,
    validate_config,
    validate_entry,
)

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

_MINIMUM_VERSION = (2, 44, 0)
_FLOOR_REASON = (
    "release range selection reads every tag with its commit in one `git for-each-ref` call, "
    "and only Git 2.44 or later peels a tag of a tag to its commit there (older Git stops at the inner tag)"
)
_METADATA_PATH_COUNT = 3
_VERSION = re.compile(r"git version (\d+)\.(\d+)\.(\d+)(?:\.windows\.\d+)?\s*")
# Output-only options of every domain command, also measured by the tips guard.
_RUN_OPTIONS = ("--no-pager", "--literal-pathspecs", "-c", "color.ui=false", "-c", "core.quotepath=false")
# CreateProcess accepts 32,767 UTF-16 code units, the terminating NUL included.
_COMMAND_LINE_LIMIT = 32_767
_USAGE_STATUS = 129
_TAGS = "refs/tags"
# The fields after the name, which loses its namespace.
_TAG_FIELDS = ("%(objecttype)", "%(objectname)", "%(*objecttype)", "%(*objectname)", "%(taggerdate:raw)", "%(contents)")
_TAG_FORMAT = "".join(f"{name}%00" for name in _TAG_FIELDS)
# Seconds since the epoch (ten digits reach 2286), one space, then the recorded `+HHMM` or `-HHMM` offset.
_TAGGER_DATE = re.compile(r"(\d{1,10}) ([+-])([01]\d|2[0-3])([0-5]\d)")
_NO_REPOSITORY_STATUS = 128
_NO_REPOSITORY = "fatal: not a git repository"
_UNBORN_STATUS = 1
_STATUS_FLAGS = ("status", "--porcelain=v1", "-z", "--untracked-files=all", "--ignored=traditional", "--no-renames", "--")
_UNTRACKED, _IGNORED = "??", "!!"
_RECORD_START = 3


class WorktreePresence(Enum):
    """Where a directory stands for Git: inside a worktree, in metadata without one, or in no repository."""

    INSIDE = "inside"
    NO_WORKTREE = "no-worktree"
    NO_REPOSITORY = "no-repository"


_PRESENCE_ANSWERS = {"true\n": WorktreePresence.INSIDE, "false\n": WorktreePresence.NO_WORKTREE}


class GitCommandError(GitPolicyError):
    """A failed child with its status and losslessly decoded output attached."""

    def __init__(self, result: subprocess.CompletedProcess[str]) -> None:
        """Keep the return code, stdout and stderr for the public result boundary."""
        self.result = result
        super().__init__(f"Git exited {result.returncode}: {result.stderr.rstrip()}")


class GitRevisionNotFoundError(GitCommandError):
    """A reachability filter names no object: a missing target, not a Git failure."""

    exit_code = 2

    def __init__(self, result: subprocess.CompletedProcess[str], revision: str) -> None:
        """Keep the missing revision beside the original failed command."""
        self.revision = revision
        super().__init__(result)


class GitCommandLineTooLongError(GitPolicyError):
    """A query whose Windows command line would exceed the process limit."""

    exit_code = 1

    def __init__(self, units: int, candidates: int) -> None:
        """Name the limit, the measured length and the candidate count."""
        self.units = units
        self.candidates = candidates
        super().__init__(
            f"Git command line of {units} UTF-16 code units exceeds the Windows limit of "
            f"{_COMMAND_LINE_LIMIT} for {candidates} candidate commits",
        )


@dataclass(frozen=True)
class TaggerDate:
    """When an annotated tag was made: the instant, in UTC, and the offset its tagger recorded."""

    instant: datetime
    offset: timedelta

    def calendar_date(self) -> date:
        """Return the tag's calendar day in its own recorded offset, not in UTC."""
        return self.instant.astimezone(timezone(self.offset)).date()


@dataclass(frozen=True)
class TagRecord:
    """One tag ref: its name, object type, peeled commit, own annotation, tagger date and tag object.

    A lightweight tag has none of the last three: `None`, their default; Git
    would otherwise report the message of the commit it names as annotation.
    """

    name: str
    object_type: str
    commit: str
    annotation: str | None
    tagger_date: TaggerDate | None = None
    tag_object: str | None = None


@dataclass(frozen=True)
class PathStatus:
    """How Git sees one path: tracked or not, with changes staged or not staged, and ignored when untracked."""

    tracked: bool
    staged: bool
    unstaged: bool
    ignored: bool


_CLEAN = PathStatus(tracked=True, staged=False, unstaged=False, ignored=False)


@dataclass(frozen=True)
class CommitGraph:
    """Every commit a revision reaches, with its parents in Git's order: a root commit has none, a merge several."""

    parents: Mapping[str, tuple[str, ...]]


def _absolute_directory(path: Path) -> Path:
    """Reject an implicit or invalid process cwd before invoking Git."""
    if not path.is_absolute() or not path.is_dir():
        msg = f"Git cwd must be an existing absolute directory: {path}"
        raise GitPolicyError(msg)
    return path.resolve(strict=True)


def _select_executable(source: Mapping[str, str], original_cwd: Path) -> Path:
    """Select the first eligible git.exe without cwd or PATHEXT fallback."""
    search = next((value for key, value in source.items() if key.upper() == "PATH"), "")
    for entry in search.split(os.pathsep):
        directory = Path(entry)
        if not entry or not directory.is_absolute():
            continue
        try:
            if not directory.is_dir() or directory.samefile(original_cwd):
                continue
            candidate = directory / "git.exe"
            if candidate.is_file():
                return candidate.resolve(strict=True)
        except OSError:
            # An inaccessible PATH entry is not an eligible executable.
            continue
    msg = "No eligible git.exe in absolute PATH directories outside the original cwd"
    raise GitPolicyError(msg)


def _decode_stream(output: bytes | None, *, arguments: Sequence[str], name: str, lossless: bool) -> str:
    """Decode on the calling thread so a reader failure cannot become success."""
    if output is None:
        msg = f"Missing captured Git {name} for {arguments!r}"
        raise GitPolicyError(msg)
    try:
        return output.decode("utf-8", errors="surrogateescape" if lossless else "strict")
    except UnicodeDecodeError as exc:
        msg = f"Git {name} is not valid UTF-8 for {arguments!r}"
        raise GitPolicyError(msg) from exc


def _tagger_date(name: str, raw: str) -> TaggerDate | None:
    """Read `%(taggerdate:raw)`: epoch seconds, one space and the recorded offset; empty when the tag has no tagger."""
    if not raw:
        return None
    match = _TAGGER_DATE.fullmatch(raw)
    if match is None:
        msg = f"Git did not report a valid tagger date of tag {name}: {raw!r}"
        raise GitPolicyError(msg)
    offset = timedelta(hours=int(match[3]), minutes=int(match[4]))
    return TaggerDate(datetime.fromtimestamp(int(match[1]), UTC), -offset if match[2] == "-" else offset)


def _tag_records(output: str) -> tuple[TagRecord, ...]:
    """Split NUL-terminated seven-field records, each followed by a newline.

    The commit of an annotated tag is its dereferenced object, which Git 2.44
    or later peels fully, through a tag of a tag too. A dereferenced type
    `tag` means an older Git stopped at the inner tag object, so the record
    cannot name its commit and the listing is refused with the floor's reason.
    An annotated tag keeps its own object ID and tagger date: the outer ones
    for a tag of a tag.
    """
    *fields, tail = output.split("\0")
    width = 1 + len(_TAG_FIELDS)
    if (tail, len(fields) % width) != ("\n" if fields else "", 0):
        msg = f"Git did not report NUL-terminated tag records: {output[:80]!r}"
        raise GitPolicyError(msg)
    records: list[TagRecord] = []
    for start in range(0, len(fields), width):
        raw_name, object_type, target, kind, peeled, tagged, contents = fields[start:start + width]
        # The newline closing the previous record starts each later record's name.
        name = raw_name.removeprefix("\n")
        if object_type != "tag":
            records.append(TagRecord(name, object_type, target, None))
            continue
        if kind == "tag":
            msg = f"Git did not peel tag {name} to its commit (it reported the inner tag {peeled}); {_FLOOR_REASON}"
            raise GitPolicyError(msg)
        records.append(TagRecord(name, object_type, peeled, contents, _tagger_date(name, tagged), target))
    return tuple(records)


def _status_states(output: str) -> dict[str, PathStatus]:
    """Classify `XY path` records per path; `D ` then `??` or `!!` (a file kept on disk) combine, other repeats fail."""
    *records, tail = output.split("\0")
    if tail:
        msg = f"Git did not report NUL-terminated status records: {output[:80]!r}"
        raise GitPolicyError(msg)
    states: dict[str, PathStatus] = {}
    for record in records:
        if len(record) <= _RECORD_START or record[2] != " ":
            msg = f"Git did not report valid status records: {record[:80]!r}"
            raise GitPolicyError(msg)
        path, state, earlier = record[_RECORD_START:], _path_state(record[:2]), states.get(record[_RECORD_START:])
        if earlier is not None:
            if not earlier.tracked or state.tracked:
                msg = f"Git reported status path {path!r} twice"
                raise GitPolicyError(msg)
            state = PathStatus(tracked=False, staged=earlier.staged, unstaged=earlier.unstaged, ignored=state.ignored)
        states[path] = state
    return states


def _covering(path: str, directories: Mapping[str, PathStatus]) -> PathStatus | None:
    """Return the state of the outermost returned directory record above a path, one lookup per ancestor."""
    prefix = ""
    for part in path.split("/")[:-1]:
        prefix += part + "/"
        state = directories.get(prefix)
        if state is not None:
            return state
    return None


def _path_state(code: str) -> PathStatus:
    """Classify one two-letter code: untracked, ignored untracked, or tracked with its index and work-tree columns."""
    if code == _UNTRACKED:
        return PathStatus(tracked=False, staged=False, unstaged=False, ignored=False)
    if code == _IGNORED:
        return PathStatus(tracked=False, staged=False, unstaged=False, ignored=True)
    return PathStatus(tracked=True, staged=code[0] != " ", unstaged=code[1] != " ", ignored=False)


def parse_path_status(paths: Sequence[str], output: str) -> Mapping[str, PathStatus]:
    """Classify each path from `status --porcelain=v1 -z` output: its own record, a covering directory record, or clean tracked."""
    states = _status_states(output)
    directories = {name: state for name, state in states.items() if name.endswith("/")}
    found: dict[str, PathStatus] = {}
    for path in paths:
        state = states.get(path) or _covering(path, directories)
        found[path] = _CLEAN if state is None else state
    return MappingProxyType(found)


def parse_commit_graph(output: str) -> CommitGraph:
    """Read `rev-list --parents` output: each line one new commit, then its parents, every parent listed too."""
    parents: dict[str, tuple[str, ...]] = {}
    for line in output.splitlines():
        fields = line.split()
        if not fields or fields[0] in parents:
            msg = f"Git did not report a valid commit graph line: {line[:80]!r}"
            raise GitPolicyError(msg)
        parents[fields[0]] = tuple(fields[1:])
    unlisted = next(((commit, parent) for commit, own in parents.items() for parent in own if parent not in parents), None)
    if unlisted is not None:
        msg = f"Git did not report a commit graph listing parent {unlisted[1]} of commit {unlisted[0]}"
        raise GitPolicyError(msg)
    return CommitGraph(MappingProxyType(parents))


def missing_revision(revision: str) -> GitRevisionNotFoundError:
    """Build the failure Git gives a reachability filter naming no object, for an observer answering from memory."""
    result = subprocess.CompletedProcess(["for-each-ref", f"--merged={revision}"], _USAGE_STATUS, "", f"error: malformed object name {revision}\n")
    return GitRevisionNotFoundError(result, revision)


@dataclass(frozen=True)
class GitExecutionContext:
    """Immutable executable/version/environment selected once per operation."""

    executable: Path
    version: tuple[int, int, int]
    environment: GitEnvironment
    original_cwd: Path
    non_interactive: bool

    @property
    def diagnostics(self) -> tuple[str, ...]:
        """Return ignored-input diagnostics without exposing caller secrets."""
        return self.environment.diagnostics

    @classmethod
    def create(cls, source: Mapping[str, str], *, original_cwd: Path, non_interactive: bool) -> GitExecutionContext:
        """Select and verify the first eligible executable; never try a fallback."""
        cwd = _absolute_directory(original_cwd)
        executable = _select_executable(source, cwd)
        environment = controlled_environment(source, non_interactive=non_interactive)
        probe = cls(executable, (0, 0, 0), environment, cwd, non_interactive)
        version = probe.read_version(cwd=cwd)
        if version < _MINIMUM_VERSION:
            required, found = (".".join(map(str, numbers)) for numbers in (_MINIMUM_VERSION, version))
            msg = f"Git version {found} at {executable} is older than required {required}: {_FLOOR_REASON}. Upgrade Git to 2.44 or later."
            raise GitPolicyError(msg)
        return cls(executable, version, environment, cwd, non_interactive)

    def read_version(self, *, cwd: Path) -> tuple[int, int, int]:
        """Read the native version once at the executable adapter boundary."""
        result = self._execute(["--version"], cwd=cwd)
        match = _VERSION.fullmatch(result.stdout)
        if match is None:
            msg = f"Cannot establish Git version from {self.executable}: {result.stdout!r}"
            raise GitPolicyError(msg)
        return (int(match[1]), int(match[2]), int(match[3]))

    def _spawn(self, command: list[str], directory: Path, stream: bytes | None) -> subprocess.CompletedProcess[bytes]:
        """Start the pinned Git once: given bytes become its input stream, otherwise the stdin rule applies."""
        environment = dict(self.environment.values)
        if stream is not None:
            return subprocess.run(  # noqa: S603 - pinned absolute executable, native trusted arguments
                command, cwd=directory, env=environment, input=stream, shell=False, check=False, capture_output=True, text=False,
            )
        return subprocess.run(  # noqa: S603 - pinned absolute executable, native trusted arguments
            command, cwd=directory, env=environment, stdin=subprocess.DEVNULL if self.non_interactive else None,
            shell=False, check=False, capture_output=True, text=False,
        )

    def _execute(self, arguments: Sequence[str], *, cwd: Path, check: bool = True, lossless_stdout: bool = False,
                 stream: bytes | None = None) -> subprocess.CompletedProcess[str]:
        """Own the sole subprocess boundary, including startup/config probes."""
        directory = _absolute_directory(cwd)
        try:
            captured = self._spawn([str(self.executable), *arguments], directory, stream)
        except OSError as exc:
            msg = f"Cannot execute selected Git {self.executable}: {exc}"
            raise GitPolicyError(msg) from exc
        # Diagnostics and failed-command output retain every original byte.
        stdout = _decode_stream(captured.stdout, arguments=captured.args, name="stdout", lossless=lossless_stdout or captured.returncode != 0)
        stderr = _decode_stream(captured.stderr, arguments=captured.args, name="stderr", lossless=True)
        result = subprocess.CompletedProcess(captured.args, captured.returncode, stdout, stderr)
        if check and result.returncode:
            raise GitCommandError(result)
        return result

    def effective_config(self, *, cwd: Path) -> tuple[ConfigEntry, ...]:
        """Read effective values through the native config parser."""
        result = self._execute(["--no-pager", "config", "--null", "--list", "--includes", "--show-origin", "--show-scope"], cwd=cwd, lossless_stdout=True)
        return validate_config(result.stdout)

    def inspect_config(self, *, cwd: Path) -> tuple[ConfigEntry, ...]:
        """Inspect genuine scopes before adding our own output-only options."""
        entries = tuple(validate_entry(entry) for entry in self.effective_config(cwd=cwd))
        # Even an empty command-scoped selected file hides the normal config
        # chain. No emitted entry does not mean that chain was inspected.
        selector = next((value for key, value in self.environment.values.items() if key.upper() == "GIT_CONFIG"), None)
        if selector is not None:
            msg = f"Rejected Git configuration: command scope, file:{selector}, GIT_CONFIG selector"
            raise GitPolicyError(msg)
        return entries

    def metadata(self, *, cwd: Path) -> tuple[Path, Path, Path]:
        """Read typed worktree and Git metadata from the native adapter."""
        result = self.run(["rev-parse", "--path-format=absolute", "--show-toplevel", "--absolute-git-dir", "--git-common-dir"], cwd=cwd)
        lines = result.stdout.splitlines()
        if len(lines) != _METADATA_PATH_COUNT or any(not Path(line).is_absolute() for line in lines):
            msg = "Git did not report three absolute project metadata paths"
            raise GitPolicyError(msg)
        return Path(lines[0]), Path(lines[1]), Path(lines[2])

    def worktree_presence(self, *, cwd: Path) -> WorktreePresence:
        """Tell whether a directory is inside a worktree, in Git metadata without one, or in no repository, from one call.

        Raises:
            GitCommandError: Git answered anything else, such as a dubious ownership refusal.
        """
        result = self.run(["rev-parse", "--is-inside-work-tree"], cwd=cwd, check=False)
        answer = _PRESENCE_ANSWERS.get(result.stdout) if result.returncode == 0 else None
        if answer is not None:
            return answer
        if result.returncode == _NO_REPOSITORY_STATUS and result.stderr.startswith(_NO_REPOSITORY):
            return WorktreePresence.NO_REPOSITORY
        raise GitCommandError(result)

    def index(self, *, cwd: Path, directory: str | None = None) -> tuple[str, ...]:
        """Return tracked names without exposing NUL-delimited command output."""
        arguments = ["ls-files", "-z"]
        if directory is not None:
            arguments.extend(["--", directory])
        return tuple(filter(None, self.run(arguments, cwd=cwd).stdout.split("\0")))

    def tag_records(self, *, cwd: Path, merged: str | None = None, namespace: str = _TAGS) -> tuple[TagRecord, ...]:
        """List every tag ref of a namespace, or those reachable from one revision, in one call.

        Exit 129 reporting a malformed object name for the supplied filter is a
        missing target (`GitRevisionNotFoundError`); every other failure stays a
        `GitCommandError`, so the selector needs no second query.
        """
        selected = [] if merged is None else [f"--merged={merged}"]
        name = f"%(refname:strip={namespace.count('/') + 1})%00"
        result = self.run(["for-each-ref", f"--format={name}{_TAG_FORMAT}", *selected, namespace], cwd=cwd, check=False)
        if result.returncode:
            if merged is not None and result.returncode == _USAGE_STATUS and f"malformed object name {merged}" in result.stderr:
                raise GitRevisionNotFoundError(result, merged)
            raise GitCommandError(result)
        return _tag_records(result.stdout)

    def _independent_arguments(self, commits: Sequence[str]) -> list[str]:
        """Build the tips query, refusing a command line Windows cannot start.

        The measure is the exact line `_execute` would pass to CreateProcess:
        the selected executable, the fixed `run` options and the arguments,
        quoted by `subprocess.list2cmdline`, in UTF-16 units plus the NUL.
        """
        arguments = ["merge-base", "--independent", *commits]
        line = subprocess.list2cmdline([str(self.executable), *_RUN_OPTIONS, *arguments])
        units = len(line.encode("utf-16-le")) // 2 + 1
        if units > _COMMAND_LINE_LIMIT:
            raise GitCommandLineTooLongError(units, len(commits))
        return arguments

    def independent_commits(self, commits: Sequence[str], *, cwd: Path) -> tuple[str, ...]:
        """Return the candidates that are not ancestors of another, in one call."""
        return tuple(self.run(self._independent_arguments(commits), cwd=cwd).stdout.split())

    def tag_names(self, *, cwd: Path, merged: str, not_merged: str) -> tuple[str, ...]:
        """Name the tags reachable from one revision and not from another."""
        arguments = ["for-each-ref", "--format=%(refname:strip=2)", f"--merged={merged}", f"--no-merged={not_merged}", "refs/tags"]
        return tuple(self.run(arguments, cwd=cwd).stdout.splitlines())

    def commit_count(self, revision_range: str, *, cwd: Path) -> int:
        """Ask Git for the number of commits in a revision range."""
        output = self.run(["rev-list", "--count", revision_range], cwd=cwd).stdout.strip()
        if not output.isdigit():
            msg = f"Git did not report a commit count for {revision_range}: {output!r}"
            raise GitPolicyError(msg)
        return int(output)

    def listing(self, *, cwd: Path) -> tuple[str, ...]:
        """List tracked and unignored untracked names, without embedded repositories.

        Git reports an untracked nested repository as one name ending with
        `/`; it is dropped. A tracked gitlink stays an ordinary name.
        """
        output = self.run(["ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=cwd).stdout
        return tuple(name for name in output.split("\0") if name and not name.endswith("/"))

    def head_commit(self, *, cwd: Path) -> str:
        """Return the commit HEAD names, from one call; an unborn HEAD is a missing revision.

        Raises:
            GitRevisionNotFoundError: Git answered exit 1 with nothing on either stream: HEAD names no commit yet.
            GitCommandError: Git failed in any other way, its diagnostic kept.
        """
        result = self.run(["rev-parse", "--verify", "--quiet", "HEAD^{commit}"], cwd=cwd, check=False)
        if result.returncode == _UNBORN_STATUS and not result.stdout and not result.stderr:
            raise GitRevisionNotFoundError(result, "HEAD")
        if result.returncode:
            raise GitCommandError(result)
        fields = result.stdout.split()
        if len(fields) != 1:
            msg = f"Git did not report one HEAD commit: {result.stdout[:80]!r}"
            raise GitPolicyError(msg)
        return fields[0]

    def commit_graph(self, revision: str, *, cwd: Path) -> CommitGraph:
        """Return every commit the revision reaches with its parents, from one `rev-list --parents` call."""
        return parse_commit_graph(self.run(["rev-list", "--parents", revision], cwd=cwd).stdout)

    def _status_arguments(self, paths: Sequence[str]) -> list[str]:
        """Build the status query whose explicit flags report every untracked and ignored path, whatever the configuration."""
        return [*_STATUS_FLAGS, *paths]

    def path_status(self, paths: Sequence[str], *, cwd: Path) -> Mapping[str, PathStatus]:
        """Classify paths relative to the repository root from one status call; no path, no call."""
        if not paths:
            return MappingProxyType({})
        return parse_path_status(paths, self.run(self._status_arguments(paths), cwd=cwd).stdout)

    def run(self, arguments: Sequence[str], *, cwd: Path, check: bool = True,
            input: bytes | None = None) -> subprocess.CompletedProcess[str]:  # noqa: A002 - the name `subprocess.run` gives these bytes
        """Run a trusted domain command with explicit output and literal paths.

        Callers select the command's machine format (for example `-z` or
        porcelain). Internal color/quoting settings are added only after the
        independent effective-configuration inspection used by root validation.
        Given `input` bytes are Git's input stream, in place of the stdin rule.
        """
        return self._execute([*_RUN_OPTIONS, *arguments], cwd=cwd, check=check, stream=input)


# eof
