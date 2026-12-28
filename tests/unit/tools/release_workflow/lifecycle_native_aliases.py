"""The native scenarios of the alias launcher's build route, and of a consuming build without any tooling.

Step 14 of v0.14.0 build-release-lifecycle (plan decision Q03). The production
`bin/release_alias.bat` runs in front of a stand-in engine that prints chosen
bytes, and of a stand-in `build.bat` that records what it was called with. An
inherited variable names the root of another project each time, so a launcher that
kept it would build there. The aliases typed at a prompt are in
`lifecycle_native_console.py`.

Without tooling no engine runs at all, so only the consuming `build.bat` can be
observed: its warning, its gate's own status, and its refusal of a release word.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING

from tests.unit.tools.release_workflow.lifecycle_native_releases import (
    ask_git,
    releasable,
)
from tests.unit.tools.release_workflow.lifecycle_native_scenarios import (
    AWKWARD,
    CALLER,
    CODEPAGE,
    ROOT,
    each,
    environment,
    run_cmd,
    stand_in,
    write_batch,
)

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

_ALIAS = ROOT / "bin/release_alias.bat"
_STATUSES = ("0", "1", "2", "3", "4", "9009", "-1")
_WORDS = 'build rel_x "a b" --x="c  d" (e) ;f'
_BUILD = """@echo off
>> "%called%" echo [%*]
"%SystemRoot%\\System32\\chcp.com" > "%called%.codepage"
set _release_ > "%called%.variables" 2>nul
exit /b %build_ends_with%
"""


@dataclass(frozen=True)
class _Case:
    """What the engine prints, its status, the words typed, and the status the stand-in build ends with."""

    name: str
    content: bytes
    engine: str = "0"
    words: str = "build"
    build: str = "0"


@dataclass(frozen=True)
class _Seen:
    """What one call of the alias launcher left."""

    status: int
    calls: tuple[str, ...]
    codepages: tuple[str, ...]
    left: tuple[str, ...]


def _codepage(path: Path) -> str:
    """Read the number `chcp` printed."""
    return re.findall(r"\d+", path.read_text(encoding="ascii", errors="replace"))[-1]


def _launch(scratch: Path, tooling: Path, other: Path, case: _Case) -> _Seen:
    """Call the launcher from a batch file, with the root of another project left in every variable it uses."""
    here = scratch / case.name
    here.mkdir()
    (here / "output.txt").write_bytes(case.content)
    called = here / "called.txt"
    write_batch(here / "caller.bat", CALLER.format(scope="Disable", codepage=CODEPAGE, arguments=case.words))
    values = environment(here / "temp", {
        "launcher": str(tooling / "bin" / _ALIAS.name), "stand_in_output": str(here / "output.txt"), "stand_in_status": case.engine,
        "called": str(called), "build_ends_with": case.build, "ERRORLEVEL": "7",
        **dict.fromkeys(("_release_project", "_release_line", "_release_root", "release_build_root"), str(other))})
    run_cmd(".\\caller.bat", here, values)
    return _seen(here, called, str(other))


def _inside(called: Path) -> tuple[list[str], list[str], list[str]]:
    """Read what the stand-in build noted: its calls, its code page, and the launcher's variables it could see."""
    if not called.exists():
        return [], [], []
    return (called.read_text(encoding="utf-8").splitlines(), [_codepage(called.with_name("called.txt.codepage"))],
            called.with_name("called.txt.variables").read_text(encoding="utf-8").splitlines())


def _seen(here: Path, called: Path, inherited: str) -> _Seen:
    """Read what the caller has afterwards, and what the build saw."""
    lines = (here / "variables.txt").read_text(encoding="utf-8").splitlines()
    status = next(int(line.partition("=")[2]) for line in lines if line.startswith("caller_status="))
    changed = [name for name, _, value in (line.partition("=") for line in lines) if name.lower().startswith("_release_") and value != inherited]
    calls, inside, own = _inside(called)
    directories = [path.name for path in (here / "temp").iterdir()]
    return _Seen(status, tuple(calls), (*inside, _codepage(here / "codepage.txt")), (*changed, *own, *directories))


def _projects(scratch: Path) -> tuple[Path, Path, Path]:
    """Create the project of the build, another one with a build of its own, and one that has no build file but a directory of that name."""
    root, other, without = scratch / AWKWARD / "project", scratch / "other", scratch / "without"
    for project in (root, other):
        project.mkdir(parents=True)
        write_batch(project / "build.bat", _BUILD)
    (without / "build.bat").mkdir(parents=True)
    return root, other, without


def _refused(scratch: Path, good: bytes, other: Path, without: Path) -> list[_Case]:
    """List the outputs that name no project to build."""
    return [_Case(name, content) for name, content in {
        "empty": b"", "blank": b"\r\n", "two-roots": good + f"{other}\r\n".encode(), "blank-before": b"\r\n" + good, "blank-after": good + b"\r\n",
        "semicolon-before": b";x\r\n" + good, "semicolon-after": good + b";x\r\n", "relative": b"project\r\n", "unreadable": b"\xff\xfe\x00\x01\r\n",
        "missing": f"{scratch / 'missing'}\r\n".encode(), "build-directory": f"{without}\r\n".encode()}.items()]


def check_root_channel(scratch: Path) -> dict[str, object]:
    """Only one complete root with a build file is built, with its words and status unchanged; nothing else runs and nothing is left."""
    tooling = stand_in(scratch, _ALIAS)
    root, other, without = _projects(scratch)
    good = f"{root}\r\n".encode()
    refused = _refused(scratch, good, other, without)
    failed = [_Case(f"engine-{status}", good, engine=status) for status in ("1", "2", "3", "9")]
    built = [_Case(f"build-{status}", good, build=status) for status in _STATUSES]
    cases = [*refused, *failed, *built, _Case("words", good, words=_WORDS), _Case("odd-quote", good, words='build -k "a'),
             _Case("refused-character", good, words='build -k "a&b"')]
    seen = dict(zip([case.name for case in cases], each(cases, lambda case: _launch(scratch, tooling, other, case)), strict=True))

    def statuses(cases: list[_Case]) -> list[int]:
        return [seen[case.name].status for case in cases]

    def gathered(read: Callable[[_Seen], tuple[str, ...]]) -> list[str]:
        return sorted({value for call in seen.values() for value in read(call)})

    return {
        "refused": {case.name: seen[case.name].status for case in refused}, "engine": statuses(failed),
        "words_refused": [seen[name].status for name in ("odd-quote", "refused-character")],
        "called": sorted(name for name, call in seen.items() if call.calls), "statuses": statuses(built),
        "words": list(seen["words"].calls), "no_words": list(seen["build-0"].calls),
        "codepages": gathered(lambda call: call.codepages), "left": gathered(lambda call: call.left),
    }


def check_missing_tooling(scratch: Path) -> dict[str, object]:
    """Without the tooling a build warns once and keeps its gate's status, and a release word anywhere is refused before any change."""
    lines = {"build": "-k name", "release": "rel", "second-word": "-k x rel", "snapshot": "snap minor"}

    def run(name: str) -> dict[str, object]:
        held = releasable(scratch, name, gate_status="4", LLM_SHARED_DIR=str(scratch / "absent"))
        before = ask_git(held, "for-each-ref"), ask_git(held, "ls-files", "-s")
        done = held.build(lines[name])
        gate = held.gate()
        return {"status": done.status, "names_the_folder": "LLM_SHARED_DIR" in done.err, "warnings": done.err.count("warning:"),
                "version": None if gate is None else gate["values"]["project_version"], "arguments": None if gate is None else gate["arguments"],
                "unchanged": before == (ask_git(held, "for-each-ref"), ask_git(held, "ls-files", "-s")) and not ask_git(held, "status", "--porcelain")}

    return dict(zip(lines, each(lines, run), strict=True))


# eof
