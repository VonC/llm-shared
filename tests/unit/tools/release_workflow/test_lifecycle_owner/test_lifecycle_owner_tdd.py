"""Check which command processor counts as the build owner, and everything that must not.

Step 5 of v0.14.0 build-release-lifecycle. Declared ancestors stand for the
process chain, with the command lines `cmd` really gets: the owner that
`build.bat` starts, a prompt, a nested `cmd /c`, and processes that cannot be
read. No process is started or queried.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tools.release_workflow.lifecycle.owner import build_owner
from tools.release_workflow.process_ancestry import Ancestor
from tools.release_workflow.windows_process import ProcessIdentity

if TYPE_CHECKING:
    from pathlib import Path

_CMD = "C:\\Windows\\System32\\cmd.exe"
_IDIOM = '/d /v:on /s /c "!_release_owner_self! !_release_owner_args!"'
_OWNER = ProcessIdentity(20, 200)
_PYTHON = Ancestor(ProcessIdentity(30, 300), "C:\\venv\\Scripts\\python.exe", "python bootstrap.py")
_PROMPT = Ancestor(ProcessIdentity(10, 100), _CMD, f'"{_CMD}"')


def _processor(command_line: str | None, executable: str | None = _CMD) -> Ancestor:
    """Declare the nearest command processor."""
    return Ancestor(_OWNER, executable, command_line)


def _found(root: Path, *chain: Ancestor, declared: str | None = None) -> ProcessIdentity | None:
    """Look the owner up with the root `build.bat` sets, which ends with a backslash."""
    value = f"{root}\\" if declared is None else declared
    return build_owner(chain, {"PATH": "x", "RELEASE_BUILD_ROOT": value}, root)


@pytest.mark.parametrize("command_line", [f'"{_CMD}" {_IDIOM}', f'"{_CMD}"  {_IDIOM} ', f"{_CMD} {_IDIOM}"])
def test_the_owner_is_found_behind_the_redirecting_python(command_line: str, tmp_path: Path) -> None:
    """Other programs are skipped, and the prompt above the owner is not reached."""
    root = tmp_path.resolve()
    assert _found(root, _PYTHON, _processor(command_line, "C:\\WINDOWS\\system32\\CMD.EXE"), _PROMPT) == _OWNER


@pytest.mark.parametrize("command_line", [
    None, f'"{_CMD}"', f'"{_CMD}" /k', f'"{_CMD}" /d /c "build.bat"', f'"{_CMD}" /k echo {_IDIOM}', f'"{_CMD}" {_IDIOM} & crel',
])
def test_another_command_processor_is_no_owner(command_line: str | None, tmp_path: Path) -> None:
    """Neither a prompt, a nested processor nor an unreadable command line, even below a real owner."""
    above = Ancestor(ProcessIdentity(5, 50), _CMD, f'"{_CMD}" {_IDIOM}')
    assert _found(tmp_path.resolve(), _PYTHON, _processor(command_line), above) is None


def test_an_unreadable_process_ends_the_search(tmp_path: Path) -> None:
    """It might be a nearer command processor."""
    unknown = Ancestor(ProcessIdentity(25, 250), None, None)
    assert _found(tmp_path.resolve(), _PYTHON, unknown, _processor(f'"{_CMD}" {_IDIOM}')) is None


def test_no_command_processor_at_all(tmp_path: Path) -> None:
    """An engine started from another program has no build."""
    assert _found(tmp_path.resolve(), _PYTHON) is None
    assert _found(tmp_path.resolve()) is None


def test_the_owner_of_another_root_is_refused(tmp_path: Path) -> None:
    """A build of another project, a relative root and a missing variable name no owner here."""
    root = (tmp_path / "here").resolve()
    owner = _processor(f'"{_CMD}" {_IDIOM}')
    assert _found(root, owner, declared=f"{tmp_path}\\there\\") is None
    assert _found(root, owner, declared=".") is None
    assert build_owner([owner], {}, root) is None


# eof
