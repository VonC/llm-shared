"""The fake git-cliff starter of the changelog renderer: scripted runs, recorded requests, no process.

Step 6 of v0.14.0 changelog-management (plan "Shared test architecture",
decision Q07). Every render test but one uses it:

- `Run`: one scripted git-cliff run: its status, its output and error
  output, and whether it timed out.
- `FakeStarter`: the `GitCliffStarter` seam. Each call counts one
  provisioning and returns a real `GitCliffInvocation` over a fake guard,
  whose launch plays the next scripted run, or `default` once none is left.
  `preflight()` builds the invocation the preflight hands over, which counts
  no provisioning. Each launch first runs the `before_child` hook, such as
  an edit of the project's `cliff.toml`, then records the request, the bytes
  found at its `-c` path while the child runs, and the guard it ran on.
- `output(*lines)` writes git-cliff output as the shipped template does: the
  release heading, an empty line, then the given lines.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from tests.unit.tools.release_workflow.git_cliff_support import (
    PROBE_IDENTITY,
    FakeGuard,
)
from tools.release_workflow.git_cliff.invocation import GitCliffInvocation
from tools.release_workflow.windows_child import ChildOutcome, ChildRequest

if TYPE_CHECKING:
    from collections.abc import Callable

PIN = "2.14.2"
EXECUTABLE = Path("C:/llm-shared/.tools/git-cliff/2.14.2/x86_64-pc-windows-msvc/git-cliff.exe")


def output(*lines: str) -> bytes:
    """Write the output of one run: the template's release heading, an empty line, then the lines."""
    return "".join(f"{line}\n" for line in ("## [unreleased] - ", "", *lines)).encode()


@dataclass(frozen=True)
class Run:
    """One scripted git-cliff run."""

    stdout: bytes = b""
    status: int = 0
    stderr: bytes = b""
    timed_out: bool = False


@dataclass
class FakeStarter:
    """The starter seam: each call provisions one invocation whose launch plays a scripted run and records it."""

    runs: list[Run] = field(default_factory=list[Run])
    default: Run = field(default_factory=lambda: Run(output("### Features", "- one")))
    before_child: Callable[[], object] | None = None
    provisions: int = 0
    requests: list[ChildRequest] = field(default_factory=list[ChildRequest])
    configs: list[bytes] = field(default_factory=list[bytes])
    guards: list[FakeGuard] = field(default_factory=list[FakeGuard])
    ran_on: list[FakeGuard] = field(default_factory=list[FakeGuard])

    def __call__(self) -> GitCliffInvocation:
        """Provision one invocation, as `provision` does for the changelog caller."""
        self.provisions += 1
        return self.preflight()

    def preflight(self) -> GitCliffInvocation:
        """Build an invocation without counting a provisioning: the one the preflight hands over."""
        guard = FakeGuard(EXECUTABLE, 2000 + len(self.guards))
        self.guards.append(guard)

        def launch(request: ChildRequest) -> ChildOutcome:
            return self._launch(request, guard)

        return GitCliffInvocation(EXECUTABLE, PIN, guard, launch=launch)

    def _launch(self, request: ChildRequest, guard: FakeGuard) -> ChildOutcome:
        """Run the hook, record the request and the configuration bytes at `-c`, and play the next run."""
        if self.before_child is not None:
            self.before_child()
        self.requests.append(request)
        self.ran_on.append(guard)
        self.configs.append(Path(request.arguments[request.arguments.index("-c") + 1]).read_bytes())
        run = self.runs.pop(0) if self.runs else self.default
        return ChildOutcome(status=run.status, stdout=run.stdout, stderr=run.stderr, timed_out=run.timed_out, identity=PROBE_IDENTITY)


# eof
