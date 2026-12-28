"""Find the project an aliased build belongs to: the `build` handler of the alias launcher.

Step 14 of v0.14.0 build-release-lifecycle (design section "Aliases and the build
route of the alias launcher"). The alias `b` runs the `build.bat` of the worktree
that holds the current directory, whatever `PRJ_DIR` says. This handler validates
that worktree, checks that it has a `build.bat` and prints its root, nothing else.
`bin/release_alias.bat` then calls the build itself, in the console of its caller,
so the gate's output stays live and the status stays that of `build.bat`.

The words of the build never come here: the launcher checks them as text and gives
them to `build.bat` unchanged. The dispatcher refuses this handler to every other
entry, since a script calls its `build.bat` directly.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from tools.release_workflow.results import OperationResult

if TYPE_CHECKING:
    from tools.release_workflow.invocation import InvocationContext

BUILD_FILE = "build.bat"
_INVALID = 2


class BuildRoute:
    """The `build` command of the alias launcher."""

    def __call__(self, context: InvocationContext) -> OperationResult:
        """Print the root of the caller's worktree, or name the build file it lacks."""
        build = context.project.root / BUILD_FILE
        if not build.is_file():
            return OperationResult(_INVALID, diagnostics=(f"There is no {BUILD_FILE} at the root of this worktree: {build}",))
        # One line with the ending the launcher's checks expect of the engine.
        return OperationResult(data=f"{context.root_windows}\r\n", verbatim=True)


# eof
