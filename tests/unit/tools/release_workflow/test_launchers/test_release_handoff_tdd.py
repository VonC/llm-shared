"""The `pre` channel of the release launcher and the representative consuming build, as text; no shell runs here.

Step 10 of v0.14.0 build-release-lifecycle. The engine prints one path, which
the launcher reads from a private file, checks and calls in the scope of
`build.bat`. These tests hold the order and the wording of both batch files; the
native record of `lifecycle_native_checks.py` holds what `cmd` makes of them.
One run goes through the real bootstrap, for the exact bytes the launcher reads.
"""

from __future__ import annotations

import re
from dataclasses import replace
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.lifecycle_support import BUILD
from tests.unit.tools.release_workflow.pre_support import BUILD_PROCESS, builds
from tools.release_workflow import cli
from tools.release_workflow.lifecycle.handoff import handoff_name
from tools.release_workflow.lifecycle.owner import build_owner

if TYPE_CHECKING:
    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tests.unit.tools.release_workflow.launcher_simulation import ToolingSimulation

_ROOT = Path(__file__).resolve().parents[5]
_LAUNCHER = (_ROOT / "bin/release_workflow.bat").read_text(encoding="utf-8")
_BUILD_FILE = "tests/unit/tools/release_workflow/lifecycle_consuming_project/build.bat"
_CONSUMER = (_ROOT / _BUILD_FILE).read_text(encoding="utf-8")
_ENGINE = 'python.exe" -I -X utf8 "%_release_root%\\tools\\release_workflow\\bootstrap.py" --entry-kind explicit-batch -- %*'
_CALL = 'call "%%release_handoff_path%%"\n'
_OWN = ("release_handoff_mode", "release_handoff_path", "release_handoff_expected", "release_handoff_codepage")


def _block(text: str, label: str, end: str) -> str:
    """Return the lines after a label, up to the line that starts with `end`."""
    first = text.index(f"\n{label}\n") + 1
    return text[first:text.index(f"\n{end}", first) + 1]


def _in_order(text: str, *parts: str) -> bool:
    """Tell whether these parts follow each other."""
    positions = [text.index(part) for part in parts]
    return positions == sorted(positions)


# The launcher.


def test_only_pre_has_its_output_redirected() -> None:
    """Both engine lines are direct children of this processor, and only the one behind the `pre` branch writes to a file."""
    engines = [line for line in _LAUNCHER.splitlines() if _ENGINE in line]
    assert [line.partition("-- %*")[2] for line in engines] == ["", ' > "%_release_out%" && goto handoff_read']
    assert all(line.startswith('"%_release_root%\\%_release_environment%\\Scripts\\') for line in engines)
    assert engines[1] in _block(_LAUNCHER, ":handoff_engine", ":new_directory")
    assert 'if not "%~1"=="pre" goto launch\n' in _LAUNCHER
    assert f"if defined _release_pre goto handoff_engine\n{engines[0]}\n" in _LAUNCHER
    assert not [line for line in _LAUNCHER.splitlines() if "for /f" in line and ("python" in line or "bootstrap" in line)]
    assert "2>" not in engines[1]


def test_the_expansion_mode_of_the_caller_is_read_outside_the_own_scope() -> None:
    """The first scope ends before the question and a new one starts after it."""
    assert ('endlocal\nset "release_handoff_mode=0"\nif "!!"=="" set "release_handoff_mode=1"\n'
            'setlocal DisableDelayedExpansion\nset "_release_pre=1"\ngoto launch\n:gate_status\n') in _LAUNCHER


def test_an_inherited_errorlevel_variable_hides_no_status() -> None:
    """It is dropped inside the own scope, before anything reads a status."""
    assert _LAUNCHER.count('set "ERRORLEVEL="\n') == 1
    assert _in_order(_LAUNCHER, 'set "ERRORLEVEL="\n', "%ERRORLEVEL%")


def test_every_line_of_the_output_counts() -> None:
    """The lines are numbered first; one line of the right form is wanted, and what an earlier build left is cleared."""
    block = _block(_LAUNCHER, ":handoff_read", ":handoff_id_parts")
    cleared = [f'set "{name}="\n' for name in ("_release_handoff", "_release_id", "_release_line", "_release_extra")]
    assert _in_order(block, *cleared, 'findstr.exe" /n "^"', 'findstr.exe" /r /c:"^1:', "for /f", "if not defined _release_line goto handoff_refused",
                     "if defined _release_extra goto handoff_refused", 'if not exist "%_release_handoff%" goto handoff_refused',
                     'if exist "%_release_handoff%\\" goto handoff_refused', "_release_name:~18,-4")
    assert len("a.release-handoff.") == 18  # noqa: PLR2004 - the offset of the id in the name
    pattern = re.search(r'/r /c:"\^1:\.\*\\\\(.+)\$"', block)
    assert pattern is not None
    for identifier in (BUILD, "20261216T101502-8f3c2a91d04e7b65"):
        assert re.fullmatch(pattern[1], handoff_name(identifier))


def test_every_refusal_of_the_output_comes_before_the_call() -> None:
    """Each check of the path and of its id jumps to the one refusal, which gives status 1."""
    checks = _LAUNCHER[_LAUNCHER.index("\n:handoff_read\n"):_LAUNCHER.index(_CALL)]
    assert checks.count("goto handoff_refused") == 10  # noqa: PLR2004 - two for each of: the form, the lines, the file, the length of the id, its parts
    refusal = _block(_LAUNCHER, ":handoff_refused", ":handoff_exit")
    assert 'set "_release_status=1"\ngoto cleanup\n' in refusal
    assert "crel" in refusal


def test_the_boundary_takes_fresh_values_and_compares_the_completion_id() -> None:
    """One line ends the scope and sets the path, the expected id and the code page; the id of an earlier handoff is cleared."""
    start = _LAUNCHER.index("\n:handoff_ready\n") + 1
    lines = _LAUNCHER[start:].splitlines()[1:4]
    assert lines == [
        'endlocal & set "release_handoff_path=%_release_handoff%" & set "release_handoff_expected=%_release_id%"'
        ' & set "release_handoff_codepage=%_release_cp%"',
        'set "release_handoff_id="', _CALL.rstrip("\n")]
    assert _LAUNCHER.count(_CALL) == 1
    after = _LAUNCHER[_LAUNCHER.index(_CALL) + len(_CALL):]
    assert _in_order(after, "setlocal DisableDelayedExpansion\n", 'set "_release_cp=%release_handoff_codepage%"\n', 'set "_release_status=0"\n',
                     'if "%release_handoff_id%"=="%release_handoff_expected%" goto cleanup\n', ":handoff_refused\n")


def test_a_path_is_escaped_only_for_a_caller_with_delayed_expansion() -> None:
    """Only when it holds an exclamation mark, carets first."""
    assert ('if "%release_handoff_mode%"=="0" goto handoff_ready\nif "%_release_handoff:!=%"=="%_release_handoff%" goto handoff_ready\n'
            'set "_release_handoff=%_release_handoff:^=^^%"\nset "_release_handoff=%_release_handoff:!=^!%"\n:handoff_ready\n') in _LAUNCHER


def test_every_way_out_restores_the_code_page_then_cleans_up() -> None:
    """The restoration comes after the call, then the directory goes and the four variables of the boundary."""
    assert ("%_release_cp% >nul 2>&1\nif defined _release_pre goto handoff_exit\n") in _LAUNCHER
    assert _LAUNCHER.endswith("\n:finish\nendlocal & exit /b %_release_status%\n")
    way_out = _block(_LAUNCHER, ":handoff_exit", ":invalid_version")
    assert _in_order(way_out, 'if defined _release_out_dir rd /s /q "%_release_out_dir%"', "endlocal & ", "exit /b %_release_status%")
    assert [name for name in _OWN if f'set "{name}="' not in way_out] == []
    assert set(re.findall(r'set "(release_\w+)=', _LAUNCHER)) == {*_OWN, "release_handoff_id"}
    assert _LAUNCHER.count("exit /b %_release_status%") == 2  # noqa: PLR2004 - with and without `pre`


def test_the_private_directory_is_a_new_one() -> None:
    """`md` fails on an existing name, which is then dropped, so nothing of another run is read or removed."""
    assert 'md "%_release_out_dir%" >nul 2>&1 || set "_release_out_dir="\n' in _block(_LAUNCHER, ":new_directory", ":handoff_read")


def test_the_engine_prints_one_complete_batch_line(launcher_tooling: ToolingSimulation, git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Through the bootstrap: the path in UTF-8 with a CRLF ending, nothing else on stdout, whatever the form of the build."""
    build = builds(git_sandbox, lock_facts)
    handler = replace(cli.SHIPPED_HANDLERS["pre"], execute=build.command())
    result = launcher_tooling.run(["pre", "--project-root-env", "release_build_root", "-q"], sandbox=git_sandbox, cwd=git_sandbox.home,
                                  environment={**git_sandbox.environment, "release_build_root": f"{build.root}\\"}, entry="explicit-batch",
                                  handlers={"pre": handler})
    assert (result.returncode, result.stdout) == (0, f"{build.home / handoff_name(BUILD)}\r\n".encode()), result.stderr


# The representative consuming build.


def test_the_owner_of_the_build_is_the_one_the_engine_looks_for(tmp_path: Path) -> None:
    """The line of `build.bat` is the command line the ancestry lookup matches."""
    line, = (line for line in _CONSUMER.splitlines() if "/v:on" in line)
    owner = replace(BUILD_PROCESS, command_line=line.replace("%SystemRoot%", "C:\\Windows"))
    root = tmp_path.resolve()
    assert build_owner((owner,), {"release_build_root": f"{root}\\"}, root) == BUILD_PROCESS.identity
    assert 'if not defined _release_owner_args set "_release_owner_args= "\n' in _CONSUMER


def test_the_arguments_are_checked_as_text_before_anything_repeats_them() -> None:
    """Only a complete line without a refused character goes on, and only then does a line copy the arguments."""
    assert _in_order(_CONSUMER, "rem [%*]#", '"^#rem \\[[^&|<>^%%!]*\\]# *$"', "&& goto release_text_checked\ngoto release_arguments_refused\n",
                     ":release_text_checked\n", '=%*"', "/v:on")
    assert _CONSUMER.index('set "ERRORLEVEL="\n') < _CONSUMER.index("%ERRORLEVEL%")


def test_the_contract_runs_pre_then_the_gate_then_post() -> None:
    """A failed `pre` ends the build before the gate, and the gate's own status goes to `post`, whose status is the build's."""
    owner = _block(_CONSUMER, ":release_owner", ":gate")
    assert _in_order(owner, 'set "_release_owner_root="\n', 'set "release_build_root=%~dp0"\n', "release_workflow.bat pre --project-root-env release_build_root %*\n",
                     'if not "%pre_status%"=="0" exit /b %pre_status%\n', 'if "%release_snapshot_done%"=="1" exit /b 0\n', "call :gate\n",
                     "release_workflow.bat post --project-root-env release_build_root %build_status%\n", "exit /b %post_status%\n")


@pytest.mark.parametrize("word", ["rel", "snap", "rel_title"])
def test_without_the_tooling_no_release_is_prepared(word: str) -> None:
    """Each release word is refused there; an ordinary build runs with its own status."""
    missing = _CONSUMER[_CONSUMER.index("\n:tooling_missing\n"):]
    assert f'=="{word}" goto tooling_missing_refused\n' in missing
    assert "call :gate\nexit /b %build_status%\n" in missing


def test_both_files_are_checked_out_with_crlf() -> None:
    """`cmd` finds the labels of a batch file reliably only with its own line endings."""
    attributes = set((_ROOT / ".gitattributes").read_text(encoding="utf-8").splitlines())
    assert {"bin/release_workflow.bat text eol=crlf", f"{_BUILD_FILE} text eol=crlf"} <= attributes


# eof
