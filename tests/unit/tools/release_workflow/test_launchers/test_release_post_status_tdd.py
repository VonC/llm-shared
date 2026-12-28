"""How the release launcher keeps the gate status of an ordinary build, as text; no shell runs here.

Step 11 of v0.14.0 build-release-lifecycle. `build.bat` ends with what its last
call returns. When that call cannot run the engine, only the launcher still knows
the status of the gate, its last argument. The model below reads the launcher's
own lines and applies them; the native record of `lifecycle_native_checks.py`
holds what `cmd` makes of them.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from tools.release_workflow.lifecycle.post import map_gate_status

_LAUNCHER = (Path(__file__).resolve().parents[5] / "bin/release_workflow.bat").read_text(encoding="utf-8")
_START = _LAUNCHER[_LAUNCHER.index("\n:gate_status\n"):_LAUNCHER.index("\n:launch\n")]
_END = _LAUNCHER[_LAUNCHER.index("\nif not defined _release_gate goto finish\n"):]


def _gate(arguments: tuple[str, ...], *, handoff: bool = False) -> str | None:
    """Follow the loop over the arguments: the gate status of an ordinary build, `None` for a release."""
    kept = re.search(r"for %%S in \(([0-9 ]+)\) do", _START)
    assert kept is not None
    if handoff:
        return None
    gate = "1"
    for word in arguments:
        if word[:13] == "--transaction":
            return None
        gate = word if word in kept[1].split() else "1"
    return gate


def _exit(arguments: tuple[str, ...], engine: int, *, handoff: bool = False) -> int:
    """Return the status of the launcher after an engine that ended, or failed to start, with this one."""
    gate = _gate(arguments, handoff=handoff)
    if gate is None:
        return engine
    return 1 if gate == "0" and engine else int(gate)


_ORDINARY = ("post", "--project-root-env", "release_build_root")


@pytest.mark.parametrize("raw", [0, 1, 2, 3, 4, 255, 9009, -1, -1073741510])
@pytest.mark.parametrize("engine", [0, 1, 2, 3])
def test_no_failure_of_an_ordinary_build_is_lost(raw: int, engine: int) -> None:
    """The mapped gate status whatever the engine returned, and 1 when only the engine failed."""
    mapped = map_gate_status(raw)
    assert _exit((*_ORDINARY, str(raw)), engine) == (mapped or min(engine, 1))


@pytest.mark.parametrize("engine", [0, 1, 2, 3])
@pytest.mark.parametrize("raw", ["0", "1"])
def test_a_release_always_ends_with_the_engine_s_status(raw: str, engine: int) -> None:
    """Named by its handoff or by the option, before or after the status."""
    assert _exit((*_ORDINARY, raw), engine, handoff=True) == engine
    assert _exit(("post", "--transaction", "20261216T101502-8f3c2a91d04e7b65", raw), engine) == engine
    assert _exit(("post", raw, "--transaction=20261216T101502-8f3c2a91d04e7b65"), engine) == engine


def test_a_call_without_a_status_is_never_a_success() -> None:
    """The engine refuses it, and the launcher does not turn that into 0."""
    assert _exit(_ORDINARY, 2) == 1


def test_only_post_as_first_word_looks_at_its_arguments() -> None:
    """The decision comes before `pre`, in the own scope, and a handoff ends it at once."""
    head = _LAUNCHER[:_LAUNCHER.index("\n:launch\n")]
    assert 'setlocal DisableDelayedExpansion\nset "_release_pre="\nset "_release_gate="\nif "%~1"=="post" goto gate_status\n' in head
    assert _START.index("if defined release_transaction goto launch\n") < _START.index('set "_release_gate=1"\n:gate_word\n')


def test_the_loop_keeps_the_arguments_of_the_engine() -> None:
    """`shift /1` moves the words, neither `%0`, which locates the tooling, nor `%*`, which the engine receives."""
    assert _START.count("shift") == 1
    assert "\nshift /1\ngoto gate_word\n" in _START
    assert _START.count('if "%~1"=="" goto launch\n') == 1
    assert 'if "%_release_word:~0,13%"=="--transaction" goto gate_of_release\n' in _START
    assert len("--transaction") == 13  # noqa: PLR2004 - the length the launcher compares
    assert _START.endswith(':gate_of_release\nset "_release_gate="')


def test_every_way_out_applies_the_rule() -> None:
    """A runtime that is missing passes there too, after the code page is back."""
    before = _LAUNCHER[:_LAUNCHER.index(_END)]
    assert before.index("\n:runtime_error\n") < before.index("\n:cleanup\n") < before.rindex("chcp.com")
    assert before.endswith("if defined _release_pre goto handoff_exit")
    assert 'if "%_release_gate%"=="0" if not "%_release_status%"=="0" set "_release_gate=1"\n' in _END
    assert _END.index("with status %_release_status%; with its gate") < _END.index('set "_release_status=%_release_gate%"\n:finish\n')
    assert _END.rstrip().endswith("endlocal & exit /b %_release_status%")


# eof
