"""Render one selector range into a commit list with git-cliff: exact arguments, one provisioning, a render cache.

Step 6 of v0.14.0 changelog-management (design "git-cliff arguments and
release boundaries" and "Reading the commit list from git-cliff output";
decisions Q07, Q11 and Q26):

- `arguments` is the whole vector, separate values and never a command
  line: the validated private copy at `-c`, the root at `-w`,
  `--strip all`, the four tag patterns matching no tag, so git-cliff opens
  no release inside the range and drops no commit for a tag, then `--` and
  the range as peeled commit ids, `<baseline>..<target>` or the target
  alone.
- `Renderer` starts each render through a `GitCliffInvocation` under
  `Policy.ENGINE`, in the root, with the output captured and the
  `RENDER_SECONDS` bound. The preflight's invocation serves the first
  render; each further one provisions its own through the starter, the
  production one as the `changelog` caller; `close` releases an unused
  preflight.
- The output must be UTF-8 (CRLF read as LF). Its first non-blank line is
  discarded when it is a level-two heading, the template's release heading,
  and the rest, without leading and trailing blank lines, is the commit
  list; empty output is an empty list. Any other level-two line outside a
  fenced block fails with status 2 naming the configuration, which must
  render one release per run; a `##` line inside a closed block is kept as
  it is, and a block the output leaves open fails naming its line.
  A non-zero status, a timeout or output that is not UTF-8 fails with
  status 1, the range, the configuration and git-cliff's error output.
- A render is kept in the caller's cache under its `RenderKey`: the range's
  commit ids, the SHA-256 of the configuration bytes and the pin. A later
  render with the same key, in this pass or the locked one, reuses it and
  provisions nothing.
- Step 11 adds `rebound`: the locked pass validates and copies the
  configuration again, and gets a renderer over that copy which shares the
  cache, the starter and the pin, and takes over a preflight invocation the
  first pass left unused, so the second pass provisions nothing more.

Parsing the output is one pass over its lines: linear in its size.
"""

from __future__ import annotations

import copy
from dataclasses import dataclass
from typing import TYPE_CHECKING, Protocol

from tools.release_workflow.changelog.headings import is_level_two
from tools.release_workflow.changelog.text import (
    ChangelogError,
    FenceTracker,
    shown,
    split_lines,
)
from tools.release_workflow.git_cliff.invocation import Policy
from tools.release_workflow.git_cliff.provisioning import provision

if TYPE_CHECKING:
    from collections.abc import MutableMapping
    from pathlib import Path

    from tools.release_workflow.changelog.cliff_config import ValidatedConfig
    from tools.release_workflow.git_cliff.budget import BudgetPolicy
    from tools.release_workflow.git_cliff.invocation import GitCliffInvocation
    from tools.release_workflow.git_cliff.manifest import AdmittedPin
    from tools.release_workflow.git_cliff.provisioning import ProvisioningSeams
    from tools.release_workflow.windows_child import ChildOutcome

CALLER = "changelog"
RENDER_SECONDS = 120.0
_NO_TAG = "^$"
_RERUN = "rerun once the cause is fixed"


@dataclass(frozen=True)
class RenderRequest:
    """One range to render: its printed name, its peeled baseline (or `None`) and target, and the selector's count."""

    range: str
    baseline: str | None
    target: str
    commits: int


@dataclass(frozen=True)
class RenderKey:
    """What a render depends on: the range's commit ids, the configuration bytes' SHA-256 and the pin."""

    baseline: str | None
    target: str
    config_sha256: str
    pin: str


@dataclass(frozen=True)
class RenderedList:
    """A rendered commit list: its key, its text with LF lines (empty for no commit) and the selector's count."""

    key: RenderKey
    content: str
    commits: int


class GitCliffStarter(Protocol):
    """Provision a fresh invocation of the pinned git-cliff."""

    def __call__(self) -> GitCliffInvocation:
        """Return a verified, guarded invocation for one run."""
        ...


def changelog_starter(tooling_root: Path, pin: AdmittedPin | None, budget: BudgetPolicy, *,
                      seams: ProvisioningSeams) -> GitCliffStarter:
    """Bind item 3's provisioning to the changelog caller: each call provisions one invocation."""

    def start() -> GitCliffInvocation:
        return provision(tooling_root, pin, budget, seams=seams, caller=CALLER)

    return start


def arguments(config_path: Path, root: Path, key: RenderKey) -> tuple[str, ...]:
    """Return git-cliff's arguments for one range, each a separate value."""
    span = key.target if key.baseline is None else f"{key.baseline}..{key.target}"
    tags = ("--tag-pattern", _NO_TAG, "--skip-tags", _NO_TAG, "--ignore-tags", _NO_TAG, "--count-tags", _NO_TAG)
    return ("-c", str(config_path), "-w", str(root), "--strip", "all", *tags, "--", span)


def _blank(line: bytes) -> bool:
    """Tell whether a line holds only spaces, tabs and its terminator."""
    return not line.strip(b" \t\r\n")


def _refuse_headings(lines: tuple[bytes, ...], start: int, source: str, name: str) -> None:
    """Fail naming the configuration when a level-two line outside fenced blocks follows the discarded heading."""
    try:
        fences = FenceTracker("output", lines)
    except ChangelogError as error:
        msg = f"{source}: the git-cliff output for range {name} leaves a fenced code block open; {error}"
        raise ChangelogError(msg) from error
    for index in range(start, len(lines)):
        if not fences.inside(index) and is_level_two(lines[index]):
            msg = (f"{source}: the template rendered another level-two heading at line {index + 1} of the output for range "
                   f"{name}: {shown(lines[index])!r}; render one release per run, with its groups below level two")
            raise ChangelogError(msg)


def _commit_list(output: bytes, source: str, name: str) -> str:
    """Cut the commit list out of UTF-8 output: the release heading discarded, blank lines trimmed at both ends."""
    normalized = output.replace(b"\r\n", b"\n")
    lines = split_lines(normalized)
    filled = [index for index, line in enumerate(lines) if not _blank(line)]
    start = filled[0] + 1 if filled and is_level_two(lines[filled[0]]) else 0
    _refuse_headings(lines, start, source, name)
    kept = [index for index in filled if index >= start]
    if not kept:
        return ""
    text = normalized[sum(map(len, lines[: kept[0]])): sum(map(len, lines[: kept[-1] + 1]))]
    return (text if text.endswith(b"\n") else text + b"\n").decode()


class Renderer:
    """Render ranges for one planning pass: the preflight's invocation first, then one provisioning per render."""

    def __init__(self, starter: GitCliffStarter, preflight_invocation: GitCliffInvocation, config_path: Path,  # noqa: PLR0913 - the planned constructor, with the root and the configuration it renders
                 cache: MutableMapping[RenderKey, RenderedList], *, root: Path, config: ValidatedConfig) -> None:
        """Keep the seams, the private copy, the cache shared across passes, the root and the validated configuration."""
        self._starter = starter
        self._preflight: GitCliffInvocation | None = preflight_invocation
        self._pin = preflight_invocation.version
        self._config_path = config_path
        self._cache = cache
        self._root = root
        self._config = config

    def _invocation(self) -> GitCliffInvocation:
        """Hand over the preflight's invocation once, then provision a fresh one per render."""
        if self._preflight is not None:
            invocation, self._preflight = self._preflight, None
            return invocation
        return self._starter()

    def _failure(self, outcome: ChildOutcome, request: RenderRequest, problem: str) -> ChangelogError:
        """Describe a failed run with status 1: the problem, the range, the configuration and git-cliff's error output."""
        stderr = outcome.stderr.decode("utf-8", errors="backslashreplace").strip() or "no error output"
        message = f"git-cliff {self._pin} {problem} rendering range {request.range} with {self._config.source}: {stderr}; {_RERUN}"
        return ChangelogError(message, exit_code=1)

    def render(self, request: RenderRequest) -> RenderedList:
        """Return the commit list of one range, reused from the cache when its key is unchanged.

        Raises:
            ChangelogError: Status 1 for a failed, timed-out or non-UTF-8 run; status 2 for another level-two heading.
            ProvisioningError: A further render could not provision git-cliff.
        """
        key = RenderKey(request.baseline, request.target, self._config.sha256, self._pin)
        cached = self._cache.get(key)
        if cached is not None:
            return cached
        outcome = self._invocation().run(arguments(self._config_path, self._root, key), policy=Policy.ENGINE, cwd=self._root,
                                         deadline=RENDER_SECONDS)
        if outcome.timed_out:
            raise self._failure(outcome, request, f"did not end within {RENDER_SECONDS:g} s")
        if outcome.status != 0:
            raise self._failure(outcome, request, f"failed with status {outcome.status}")
        try:
            outcome.stdout.decode()
        except UnicodeDecodeError as error:
            raise self._failure(outcome, request, f"wrote output that is not UTF-8 at byte {error.start + 1}") from error
        rendered = RenderedList(key, _commit_list(outcome.stdout, self._config.source, request.range), request.commits)
        self._cache[key] = rendered
        return rendered

    def rebound(self, config_path: Path, config: ValidatedConfig) -> Renderer:
        """Return a renderer over another validated configuration and copy, sharing the cache, the starter and the pin.

        A preflight invocation this renderer has not used moves to the new one, which then releases it on `close`.
        """
        renderer = copy.copy(self)
        renderer._config_path, renderer._config = config_path, config  # noqa: SLF001 - the copy is this class's own instance
        self._preflight = None
        return renderer

    def close(self) -> None:
        """Release the preflight's invocation when no render used it; idempotent."""
        if self._preflight is not None:
            self._preflight.close()
            self._preflight = None


# eof
