"""Trust the project's declarations for a release or a snapshot: compare the tooling minimum, fetch once, load, and compare again.

Step 8 of v0.14.0 build-release-lifecycle wrote this inside the release
preflight; Step 12 moves it here, since a snapshot follows the same rules.

`compare` runs before any lock. When the tooling is below the project's minimum,
the caller's early refusals come first, then `MinimumCheck` fetches the tooling's
tags, once, under the repository mutex, which it releases before returning.
`compare_again` runs under the operation lock, on declarations read again, and
never fetches. `load` validates the declarations the last comparison accepted.

The private tags of a fetch are deleted after the second comparison, or on
leaving the `with` block when it never ran.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING, Self

from tools.release_workflow.configuration import (
    UntrustedConfigurationError,
    load_configuration,
    read_declarations,
)
from tools.release_workflow.lifecycle.tooling_minimum import MinimumCheck

if TYPE_CHECKING:
    from collections.abc import Callable

    from tools.release_workflow.invocation import InvocationContext
    from tools.release_workflow.lifecycle.tooling_minimum import MinimumPorts


class TrustedContext:
    """The declarations of one invocation, whose domains are read only once the tooling reaches their minimum."""

    def __init__(self, context: InvocationContext, ports: MinimumPorts) -> None:
        """Read the declared minimum; nothing is compared yet."""
        self._context = context
        self._declared = read_declarations(context.project)
        self._required = self._declared.minimum
        self._minimum = MinimumCheck(context.project, self._required, context.runtime.root, context.git, ports=ports)

    def __enter__(self) -> Self:
        """Return the declarations, whose private tags are deleted on leaving."""
        return self

    def __exit__(self, *_error: object) -> None:
        """Delete the private tags of a fetch that no second comparison followed."""
        self._minimum.__exit__()

    @property
    def diagnostics(self) -> tuple[str, ...]:
        """Return what the fetch and its cleanup had to say, for stderr, after a refusal too."""
        return self._minimum.diagnostics

    def compare(self, before_fetch: Callable[[], None]) -> None:
        """Require the minimum, fetching the tooling's tags at most once; no lock may be held.

        Args:
            before_fetch: The caller's refusals that read no tag, no declaration
                and nothing remote. They run only before a fetch, and one that
                raises prevents it.

        Raises:
            UntrustedConfigurationError: The tooling is below the minimum, or its fetch failed.
            MutexBusyError: Another run kept the repository for the whole wait.
        """
        verdict = self._minimum.fetch_once(before_fetch)
        if not verdict.satisfied:
            raise verdict.refusal()

    def compare_again(self) -> None:
        """Read the declarations again under the caller's operation lock and require the minimum, without a fetch.

        Raises:
            UntrustedConfigurationError: The tooling is below the minimum, or the project now requires more than was compared.
        """
        declared, checked = read_declarations(self._context.project), self._required
        if declared.minimum is not None and (checked is None or declared.minimum.key > checked.key):
            msg = f"{declared.source} now requires tooling {declared.minimum}, which this run has not compared with its own; run the command again"
            raise UntrustedConfigurationError(msg)
        with self._minimum:
            verdict = self._minimum.compare()
        if not verdict.satisfied:
            raise verdict.refusal()
        self._declared = declared

    def load(self) -> InvocationContext:
        """Validate the declarations that were just compared."""
        return replace(self._context, declared=load_configuration(self._context.project, declarations=self._declared))


# eof
