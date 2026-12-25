"""Recognize the build owner: the command processor `build.bat` starts for one build, never a prompt.

Step 5 of v0.14.0 build-release-lifecycle (design decision Q23). A release waits
for the result of one build, so the engine records which process runs it. A
consuming `build.bat` starts `cmd` on itself with one fixed command line; a
prompt, or a `cmd /c` some script started, has another.

The nearest command processor among the ancestors must carry that whole command
line. A process whose executable cannot be read might be a nearer one, so the
search stops there: unknown is never a match. The owner also names its project
in `release_build_root`, which must be the root of this invocation.
"""

from __future__ import annotations

import re
from pathlib import Path, PureWindowsPath
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

    from tools.release_workflow.process_ancestry import Ancestor
    from tools.release_workflow.windows_process import ProcessIdentity

ROOT_VARIABLE = "release_build_root"
# The child expands both names itself, so its command line keeps them as written in `build.bat`.
_IDIOM = re.compile(r'(?:"[^"]+"|[^\s"]+)\s+/d /v:on /s /c "!_release_owner_self! !_release_owner_args!"\s*')


def _nearest_processor(ancestors: Iterable[Ancestor]) -> Ancestor | None:
    """Return the nearest `cmd.exe`, or `None` without one or behind a process that cannot be read."""
    for ancestor in ancestors:
        if ancestor.executable is None:
            return None
        if PureWindowsPath(ancestor.executable).name.lower() == "cmd.exe":
            return ancestor
    return None


def _names_root(environment: Mapping[str, str], root: Path) -> bool:
    """Tell whether the owner set `release_build_root` to this physical root; names ignore case, as in Windows."""
    declared = next((value for name, value in environment.items() if name.lower() == ROOT_VARIABLE), "")
    path = Path(declared)
    return path.is_absolute() and path.resolve() == root


def build_owner(ancestors: Iterable[Ancestor], environment: Mapping[str, str], root: Path) -> ProcessIdentity | None:
    """Return the identity of the build owner of `root`, or `None` when this process runs under none.

    Args:
        ancestors: The ancestors of the current process, nearest first.
        environment: The environment of the invocation.
        root: The validated physical root of the project.
    """
    processor = _nearest_processor(ancestors)
    if processor is None or processor.command_line is None or _IDIOM.fullmatch(processor.command_line) is None:
        return None
    return processor.identity if _names_root(environment, root) else None


# eof
