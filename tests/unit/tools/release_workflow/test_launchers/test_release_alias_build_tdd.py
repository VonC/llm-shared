"""The seven release aliases and the build route of the alias launcher, as text; no shell runs here.

Step 14 of v0.14.0 build-release-lifecycle. `bin/release_alias.bat` checks the words
after `build` before any line repeats them, reads the project's root from a private
file as `bin/release_workflow.bat` reads its handoff, and hands its console to that
project's `build.bat`. These tests hold the order and the wording; the native record
of `lifecycle_native_checks.py` holds what `cmd` and a prompt make of them.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[5]
_ALIAS = (_ROOT / "bin/release_alias.bat").read_text(encoding="utf-8")
_CONSUMER = (_ROOT / "tests/unit/tools/release_workflow/lifecycle_consuming_project/build.bat").read_text(encoding="utf-8")
_ENGINE = 'python.exe" -I -X utf8 "%_release_root%\\tools\\release_workflow\\bootstrap.py" --entry-kind alias-batch -- '
_LAUNCHER = '="%LLM_SHARED_DIR%\\bin\\release_alias.bat" '
_ALIASES = {"b": "build $*", "br": "build rel $*", "brel": "build rel $*", "uverr": "build rel $*", "gv": "version", "uver": "snapshot $*", "crel": "recover"}


def _block(label: str, end: str) -> str:
    """Return the lines after a label, up to the line that starts with `end`."""
    first = _ALIAS.index(f"\n{label}\n") + 1
    return _ALIAS[first:_ALIAS.index(f"\n{end}", first) + 1]


def _in_order(text: str, *parts: str) -> bool:
    """Tell whether these parts follow each other."""
    positions = [text.index(part) for part in parts]
    return positions == sorted(positions)


def test_the_fragment_holds_the_seven_aliases_and_no_other() -> None:
    """In particular neither `uv` nor `uvr`, which belong to another program."""
    text = (_ROOT / "bin/release.doskey").read_bytes().decode("utf-8")
    assert text == "".join(f"{name}{_LAUNCHER}{command}\n" for name, command in _ALIASES.items())


def test_only_a_build_leaves_the_usual_way() -> None:
    """The first word decides before anything else; every other command still writes to the console of its caller."""
    assert _ALIAS.index('if "%~1"=="build" goto build_words\n:launch\n') < _ALIAS.index("REM Self-locate")
    engines = [line.partition("-- ")[2] for line in _ALIAS.splitlines() if _ENGINE in line]
    assert engines == ["%*", 'build > "%_release_out%" && goto build_root']
    assert f'if defined _release_build goto build_engine\n"%_release_root%\\%_release_environment%\\Scripts\\{_ENGINE}%*\n:engine_status\n' in _ALIAS


def test_what_an_earlier_command_left_is_cleared_first() -> None:
    """Inherited values can neither name a project nor hide a status."""
    start = _ALIAS[:_ALIAS.index('if "%~1"=="build"')]
    assert re.findall(r'set "(\w+)="\n', start) == ["ERRORLEVEL", "_release_cp", "_release_build", "_release_out_dir", "_release_project"]


@pytest.mark.parametrize("line", [
    'set "prompt=#"', "    for %%b in (1) do rem [%*]#", ') > "%_release_args_file%" 2>nul', ">&2 echo The build arguments cannot be passed on unchanged: use pairs of quotes"])
def test_the_words_are_checked_as_the_consuming_build_checks_them(line: str) -> None:
    """Both files hold the same capture and the same refusal."""
    found = [[text for text in source.splitlines() if text.startswith(line)] for source in (_ALIAS, _CONSUMER)]
    assert len(found[0]) == 1
    assert found[0] == found[1]


def test_the_words_are_repeated_only_after_their_check() -> None:
    """One positive test on one complete line, the quotes in pairs, then the words without `build`."""
    words = _block(":build_words", "REM ---- A fresh directory")
    assert _in_order(words, "rem [%*]#", '"^#rem \\[build[^&|<>^%%!]*\\]# *$"', "&& goto build_text_checked\ngoto build_words_refused\n",
                     ':build_text_checked\nset "_release_rest=%*"\n', "goto build_quotes_refused", 'set "_release_rest=%*"\nset "_release_rest=%_release_rest:~5%"\n',
                     'set "_release_build=1"\ngoto launch\n', ":build_words_refused\n", 'set "_release_status=2"\ngoto cleanup\n')
    assert words.count('rd /s /q "%_release_args_dir%"') == 2  # noqa: PLR2004 - after a passed and a refused check
    assert len("build") == 5  # noqa: PLR2004 - the offset of the words


def test_the_root_is_one_line_that_names_an_existing_build_file() -> None:
    """The lines are numbered first, each refusal jumps to one place, and nothing is built from there."""
    block = _block(":build_root", ":build_start")
    assert _in_order(block, 'set "_release_line="\n', 'set "_release_extra="\n', 'findstr.exe" /n "^"', 'findstr.exe" /r /c:"^1:', "for /f",
                     "if not defined _release_line goto build_root_refused", "if defined _release_extra goto build_root_refused",
                     'if not exist "%_release_project%\\build.bat" goto build_root_refused', 'if not exist "%_release_project%\\build.bat\\" goto cleanup\n',
                     ":build_root_refused\n", 'set "_release_project="\nset "_release_status=1"\ngoto cleanup\n')


def test_the_build_starts_last_and_keeps_its_own_status() -> None:
    """The code page is back and the directory gone; the variables go on the line that hands the console over, without `call`."""
    way_out = _ALIAS[_ALIAS.index("\n:cleanup\n"):]
    assert _in_order(way_out, "%_release_cp% >nul 2>&1\n", 'rd /s /q "%_release_out_dir%"', "if defined _release_project goto build_start\n",
                     "endlocal & exit /b %_release_status%\n")
    assert _block(":build_start", ":invalid_version").endswith(
        '\nset "_release_project=" & set "_release_rest=" & "%_release_project%\\build.bat"%_release_rest%\n')
    assert not [line for line in _ALIAS.splitlines() if line.startswith("call ") and "build.bat" in line]


# eof
