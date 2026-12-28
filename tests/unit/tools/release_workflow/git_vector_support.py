"""Record the exact Git calls of the lifecycle adapters and answer them from declared replies, without a process.

Step 3 of v0.14.0 build-release-lifecycle. `VectorGit` replaces
`subprocess.run` under a real `GitExecutionContext`, so argument vectors, child
variables and input bytes are the ones a process would receive. A call nobody
declared fails the test.
"""

from __future__ import annotations

import subprocess
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, cast

from tools.release_workflow.git import GitExecutionContext
from tools.release_workflow.git_environment import controlled_environment

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping, Sequence
    from pathlib import Path

ID_A, ID_B, ID_C = "a" * 40, "b" * 40, "c" * 40
_FIXED_OPTIONS = 6


@dataclass(frozen=True)
class GitCall:
    """One recorded call: its `-c` options, command words, child variables and input bytes."""

    options: tuple[str, ...]
    words: tuple[str, ...]
    environment: Mapping[str, str]
    stream: bytes | None

    @property
    def option_values(self) -> dict[str, str]:
        """Return the settings given to this call alone."""
        return dict(value.split("=", 1) for value in self.options[1::2])


@dataclass(frozen=True)
class Reply:
    """One declared answer; the effect runs before it, as a side effect of the command."""

    stdout: str = ""
    status: int = 0
    stderr: str = ""
    effect: Callable[[GitCall], None] | None = None


@dataclass
class VectorGit:
    """Declared settings and replies by command name, and every call received."""

    root: Path
    settings: dict[str, str] = field(default_factory=dict[str, str])
    replies: dict[str, list[Reply]] = field(default_factory=dict[str, list[Reply]])
    calls: list[GitCall] = field(default_factory=list[GitCall])

    def context(self, *, non_interactive: bool = True, **source: str) -> GitExecutionContext:
        """Return a real context whose processes this recorder answers."""
        environment = controlled_environment(source, non_interactive=non_interactive)
        return GitExecutionContext(self.root / "git.exe", (2, 45, 0), environment, self.root, non_interactive)

    def reply(self, name: str, stdout: str = "", status: int = 0, stderr: str = "",
              effect: Callable[[GitCall], None] | None = None) -> None:
        """Declare the next answer of one command; the last declared one repeats."""
        self.replies.setdefault(name, []).append(Reply(stdout, status, stderr, effect))

    def named(self, name: str) -> list[GitCall]:
        """Return the recorded calls of one command."""
        return [call for call in self.calls if call.words[0] == name]

    def _setting(self, words: Sequence[str]) -> Reply:
        """Answer a `git config` read from the declared settings, exit 1 when unset."""
        if "--get-regexp" in words:
            found = "".join(f"{key}\n{value}\0" for key, value in self.settings.items() if key in {"gpg.program", "gpg.openpgp.program"})
        else:
            value = self.settings.get(words[-1])
            found = "" if value is None else f"{value}\0"
        return Reply(found, 0 if found else 1)

    def _answer(self, words: Sequence[str]) -> Reply:
        """Choose the declared reply; metadata and settings have a built-in one."""
        declared = self.replies.get(words[0])
        if declared:
            return declared.pop(0) if len(declared) > 1 else declared[0]
        if words[0] == "config":
            return self._setting(words)
        if words[:2] == ("rev-parse", "--path-format=absolute"):
            return Reply(f"{self.root}\n{self.root / '.git'}\n{self.root / '.git'}\n")
        message = f"undeclared Git call: {words}"
        raise AssertionError(message)

    def __call__(self, command: Sequence[str], **policy: object) -> subprocess.CompletedProcess[bytes]:
        """Record one process start and return its declared result."""
        words = list(command[1 + _FIXED_OPTIONS:])
        options: list[str] = []
        while words[0] == "-c":
            options += words[:2]
            del words[:2]
        call = GitCall(tuple(options), tuple(words), cast("Mapping[str, str]", policy["env"]), cast("bytes | None", policy.get("input")))
        self.calls.append(call)
        answer = self._answer(call.words)
        if answer.effect is not None:
            answer.effect(call)
        return subprocess.CompletedProcess(list(command), answer.status, answer.stdout.encode("utf-8"), answer.stderr.encode("utf-8"))


# eof
