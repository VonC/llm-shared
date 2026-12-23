"""Serialize tag decisions across every worktree of one repository.

Step 2 of v0.14.0 build-release-lifecycle (design decision Q20). The operation
lock covers one project root; linked worktrees have different roots but share
their tags. This mutex is named from the file identity of the common Git
directory, as the per-root transition mutex is named from the root's, so all
worktrees of a repository wait for each other and two repositories never do.
A caller always takes the operation lock first, then this mutex.

A first attempt does not wait. When another run holds the mutex, one line on
stderr says so before the bounded wait: a tag fetch can hold it for a while.
"""

from __future__ import annotations

import sys
from contextlib import ExitStack, contextmanager
from typing import TYPE_CHECKING

from tools.release_workflow.windows_process import MutexBusyError, transition_mutex

if TYPE_CHECKING:
    from collections.abc import Generator
    from pathlib import Path

REPOSITORY_WAIT_MS = 60_000
_MS_PER_SECOND = 1000


def mutex_name(common_directory: Path) -> str:
    """Name the mutex of a repository from the physical identity of its common Git directory."""
    identity = common_directory.stat()
    return f"Global\\llm-shared-release-repository-{identity.st_dev:x}-{identity.st_ino:x}"


@contextmanager
def repository_mutex(common_directory: Path, *, wait_ms: int = REPOSITORY_WAIT_MS) -> Generator[None]:
    """Hold the repository's mutex, waiting at most `wait_ms` once another run is found holding it.

    Raises:
        ValueError: `wait_ms` is outside 0 to `REPOSITORY_WAIT_MS`; Windows
            would take a negative one for an endless wait.
        MutexBusyError: Another run still holds the mutex after the bound.
        OSError: The common directory or the mutex cannot be used.
    """
    if not 0 <= wait_ms <= REPOSITORY_WAIT_MS:
        msg = f"the repository wait must be between 0 and {REPOSITORY_WAIT_MS} milliseconds, not {wait_ms}"
        raise ValueError(msg)
    name = mutex_name(common_directory)
    with ExitStack() as held:
        try:
            held.enter_context(transition_mutex(name, wait_ms=0))
        except MutexBusyError:
            seconds = f"{wait_ms / _MS_PER_SECOND:g}"
            sys.stderr.write(f"Another release operation is using {common_directory}; waiting up to {seconds} seconds.\n")
            sys.stderr.flush()
            try:
                held.enter_context(transition_mutex(name, wait_ms=wait_ms))
            except MutexBusyError as exc:
                msg = f"Another release operation still holds {common_directory} after {seconds} seconds; try again once it has ended"
                raise MutexBusyError(msg) from exc
        yield


# eof
