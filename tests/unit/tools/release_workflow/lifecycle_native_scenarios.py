"""The native scenarios of the release lifecycle: real launchers, builds and repositories in a scratch directory.

Step 10 of v0.14.0 build-release-lifecycle (plan decision Q03). The recorder
`lifecycle_native_checks.py` runs each function below in its own bounded process
and records what it returns; no test imports this module.

`cmd` runs every batch file in a console of its own, without a window: the code
page belongs to the console, so two runs in one would change each other's. The
runs of a scenario are independent, `_WORKERS` at a time.

The launcher scenarios give the production `bin/release_workflow.bat` a stand-in
engine, which prints chosen bytes: only so can the launcher meet an output the
real engine never writes. The build scenarios run the representative
`lifecycle_consuming_project/build.bat` with the engine of this checkout on a new
repository; a stand-in `pytest` module records what reaches the gate, and ends
with the status and the side effect a scenario asks for.

Step 11 ships `post`, so such a build ends with the status of its gate. The
scenarios of complete releases are in `lifecycle_native_releases.py`, with that of
the snapshot of Step 12. The snapshot refused here has no level.

Step 14 adds the scenarios of the aliases, of a real prompt, of repositories and
of signing, each in a module of its own beside this one, which keeps the helpers.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from itertools import chain
from pathlib import Path
from types import MappingProxyType
from typing import TYPE_CHECKING, Any

from tools.release_workflow.lifecycle.handoff import Handoff, handoff_name

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable, Mapping

ROOT = Path(__file__).resolve().parents[4]
CONSUMER = ROOT / "tests/unit/tools/release_workflow/lifecycle_consuming_project/build.bat"
LAUNCHER = ROOT / "bin/release_workflow.bat"
_WORKERS = 4
LIMIT = 60
_SYSTEM = Path(os.environ.get("SYSTEMROOT", "C:\\Windows"))
_CMD = _SYSTEM / "System32/cmd.exe"
_TRANSACTION, _BUILD, _OLDER = "20261216T101502-8f3c2a91d04e7b65", "0123456789abcdef" * 2, "f" * 32
_TOKEN = "5a" * 16
CODEPAGE = "437"
AWKWARD = "h\u00e9 a%b!c&d^e"
_MODES = ("off", "on")
_OWN = ("_release_", "release_handoff_mode", "release_handoff_path", "release_handoff_expected", "release_handoff_codepage")
_INHERITED = re.compile(r"(?i)git_|_?release_|build_|project_|pytest|python|errorlevel|prj_|llm_shared")
_ENGINE = """import os, pathlib, sys
sys.stdout.buffer.write(pathlib.Path(os.environ["stand_in_output"]).read_bytes())
sys.exit(int(os.environ.get("stand_in_status", "0")))
"""
_GATE = """import json, os, pathlib, sys, time
from tools.release_workflow.process_ancestry import ancestors
if not os.environ.get("PYTEST_DUMMY_FAIL"):
    processor = next(a for a in ancestors() if a.executable and a.executable.lower().endswith("cmd.exe"))
    names = ("project_version", "project_title", "build_params", "build_must_fail", "release_gate_token")
    pathlib.Path(os.environ["gate_report"]).write_text(json.dumps({
        "arguments": sys.argv[sys.argv.index("-q") + 1:], "processor": [processor.identity.pid, processor.identity.created],
        "values": {name: os.environ.get(name, "") for name in names}}), encoding="utf-8")
    action = os.environ.get("gate_action", "")
    if action == "edit":
        pathlib.Path("version.txt").write_text("mine\\n", encoding="utf-8")
    elif action == "unplug":
        pathlib.Path(os.environ["gate_target"]).unlink()
    elif action == "kill":
        os.kill(processor.identity.pid, 9)
    elif action == "stall":
        time.sleep(60)
    sys.exit(int(os.environ.get("gate_status", "0")))
sys.exit(1)
"""
CALLER = """@echo off
setlocal {scope}DelayedExpansion
"%SystemRoot%\\System32\\chcp.com" {codepage} >nul
call "%launcher%" {arguments}
set "ERRORLEVEL="
set "caller_status=%ERRORLEVEL%"
"%SystemRoot%\\System32\\chcp.com" > codepage.txt
"%SystemRoot%\\System32\\chcp.com" 65001 >nul
set > variables.txt
"""


@dataclass(frozen=True)
class Ran:
    """One finished batch run."""

    status: int
    out: str
    err: str


def environment(temp: Path, extra: Mapping[str, str]) -> dict[str, str]:
    """Return an environment without anything of the project that started the recorder."""
    kept = {name: value for name, value in os.environ.items() if _INHERITED.match(name) is None}
    temp.mkdir(parents=True, exist_ok=True)
    return {**kept, "TEMP": str(temp), "TMP": str(temp), "GIT_CONFIG_GLOBAL": "NUL", "GIT_CONFIG_NOSYSTEM": "1", **extra}


def run_cmd(line: str, cwd: Path, values: Mapping[str, str], *, delayed: bool = False) -> Ran:
    """Run one line in a command processor that has its own console."""
    done = subprocess.run(f'"{_CMD}" /d /v:{"on" if delayed else "off"} /s /c "{line}"', cwd=cwd, env=dict(values), capture_output=True,  # noqa: S603
                          stdin=subprocess.DEVNULL, timeout=LIMIT, creationflags=subprocess.CREATE_NO_WINDOW, check=False)
    return Ran(done.returncode, done.stdout.decode("utf-8", "replace"), done.stderr.decode("utf-8", "replace"))


def each[T, R](cases: Iterable[T], run: Callable[[T], R]) -> list[R]:
    """Run independent cases, a few at a time, and keep their order."""
    with ThreadPoolExecutor(_WORKERS) as pool:
        return list(pool.map(run, cases))


def write_batch(path: Path, text: str) -> None:
    """Write a batch file with its own line endings."""
    path.write_bytes(text.replace("\n", "\r\n").encode("utf-8"))


# The launcher, in front of an engine that prints what the scenario wants.


def stand_in(scratch: Path, launcher: Path = LAUNCHER) -> Path:
    """Build a tooling that holds a production launcher, a copy of this environment's interpreter and the stand-in engine."""
    tooling = scratch / "tooling"
    scripts = tooling / "venvs/stand-in/Scripts"
    for directory in (tooling / "bin", scripts, tooling / "tools/release_workflow"):
        directory.mkdir(parents=True)
    shutil.copyfile(launcher, tooling / "bin" / launcher.name)
    shutil.copyfile(Path(sys.prefix) / "Scripts/python.exe", scripts / "python.exe")
    shutil.copyfile(Path(sys.prefix) / "pyvenv.cfg", scripts.parent / "pyvenv.cfg")
    (tooling / "tools/release_workflow/bootstrap.py").write_text(_ENGINE, encoding="utf-8")
    (tooling / "venvs/release-runtime.v1.txt").write_text("1\nvenvs/stand-in\n", encoding="utf-8", newline="\n")
    return tooling


@dataclass(frozen=True)
class _Output:
    """What the engine prints in one case, whether its handoff is called, and the engine's status."""

    name: str
    content: bytes
    called: bool = False
    status: int = 0


@dataclass(frozen=True)
class _Call:
    """What the caller of the launcher sees once it returned."""

    status: int
    version: str
    codepage: str
    left: tuple[str, ...]
    directories: tuple[str, ...]


def _launch(scratch: Path, tooling: Path, home: Path, output: _Output, mode: str) -> _Call:
    """Call the launcher from a batch file in one expansion mode, with the traces of an older build in its environment."""
    here = scratch / f"{mode}-{output.name}"
    here.mkdir()
    (here / "output.txt").write_bytes(output.content)
    write_batch(here / "caller.bat", CALLER.format(scope="Enable" if mode == "on" else "Disable", codepage=CODEPAGE, arguments="pre"))
    older = str(home / handoff_name(_OLDER))
    values = environment(here / "temp", {
        "launcher": str(tooling / "bin" / LAUNCHER.name), "stand_in_output": str(here / "output.txt"), "stand_in_status": str(output.status),
        "_release_handoff": older, "release_handoff_path": older, "release_handoff_id": _OLDER, "ERRORLEVEL": "7"})
    run_cmd(".\\caller.bat", here, values)
    lines = (here / "variables.txt").read_text(encoding="utf-8").splitlines()
    seen = dict(line.split("=", 1) for line in lines if "=" in line[1:])
    left = tuple(sorted(name for name in seen if name.lower().startswith(_OWN) and (name, seen[name]) != ("_release_handoff", older)))
    directories = tuple(path.name for path in (here / "temp").iterdir())
    codepage = re.findall(r"\d+", (here / "codepage.txt").read_text(encoding="ascii", errors="replace"))
    return _Call(int(seen["caller_status"]), seen.get("project_version", ""), codepage[-1], left, directories)


def _handoffs(home: Path) -> dict[str, Path]:
    """Write the handoffs the outputs name: two valid ones, an older one, and files only the launcher's checks refuse."""
    home.mkdir(parents=True)
    paths: dict[str, Path] = {}

    def write(name: str, file: str) -> None:
        paths[name] = home / file
        content = Handoff(_BUILD, "called", "Title").encode()
        if name == "transaction":
            content = Handoff(_TRANSACTION, "called", "Title", gate_token=_TOKEN).encode()
        elif name == "older":
            content = Handoff(_OLDER, "older", "Title").encode()
        paths[name].write_bytes(content)

    for name, identifier in {"transaction": _TRANSACTION, "build": _BUILD, "older": _OLDER, "hyphen": "-", "hyphens": "-" * 32, "digits-31": "1" * 31,
                             "digits-33": "1" * 33, "letter-in-date": "2026121aT101502-8f3c2a91d04e7b65", "letter-in-time": "20261216T10a502-8f3c2a91d04e7b65",
                             "no-hyphen": "20261216T101502T8f3c2a91d04e7b65", "hyphen-in-digits": "20261216T101502-8f3c2a91-04e7b65",
                             "separator-in-digits": "0123456789abcdefT123456789abcdef", "short-transaction": "20261216T101502-8f3c2a91d04e7b6"}.items():
        write(name, handoff_name(identifier))
    write("wrong-name", f"a.handoff.{_BUILD}.bat")
    write("command-extension", f"a.release-handoff.{_BUILD}.cmd")
    (home / handoff_name("a" * 32)).mkdir()
    paths["directory"] = home / handoff_name("a" * 32)
    paths["missing"] = home / handoff_name("b" * 32)
    return paths


def _outputs(home: Path) -> list[_Output]:
    """List every output the launcher may read, and which of them it calls."""
    paths = _handoffs(home)

    def line(name: str) -> bytes:
        return f"{paths[name]}\r\n".encode()

    good = line("build")
    lines = {"empty": b"", "blank": b"\r\n", "unreadable": b"\xff\xfe\x00\x01\r\n", "two-paths": good + line("transaction"),
             "same-path-twice": good * 2, "blank-before": b"\r\n" + good, "blank-after": good + b"\r\n", "semicolon-before": b";x\r\n" + good,
             "semicolon-after": good + b";x\r\n", "text-after": good.rstrip() + b" x\r\n", "relative": handoff_name(_BUILD).encode() + b"\r\n"}
    named = [name for name in paths if name not in ("transaction", "build", "older")]
    return [_Output("transaction", line("transaction"), called=True), _Output("build", good, called=True),
            *(_Output(name, content) for name, content in lines.items()), *(_Output(name, line(name)) for name in named),
            _Output("failed-engine", good, status=2)]


def _went_as_planned(output: _Output, call: _Call) -> bool:
    """Tell whether a called handoff set its version with status 0, or a refused one nothing with the status it must have."""
    return (call.status, call.version) == ((0, "called") if output.called else (output.status or 1, ""))


def _summary(results: list[tuple[_Output, _Call]]) -> dict[str, object]:
    """Reduce the runs of one mode to what the record keeps; `unexpected` names each case that went another way."""
    called = [output.name for output, _call in results if output.called]
    return {"called": called, "refused": len(results) - len(called),
            "unexpected": [output.name for output, call in results if not _went_as_planned(output, call)],
            "codepages_after": sorted({call.codepage for _output, call in results}),
            "variables_left": sorted(set(chain.from_iterable(call.left for _output, call in results))),
            "directories_left": sorted(set(chain.from_iterable(call.directories for _output, call in results)))}


def check_output_forms(scratch: Path) -> dict[str, object]:
    """Only an output of one complete path to a file with an id of one of the two forms is called."""
    tooling, home = stand_in(scratch), scratch / "home/.reviews"
    outputs = _outputs(home)
    before = sorted(path.name for path in home.iterdir())
    cases = [(output, mode) for mode in _MODES for output in outputs]
    calls = each(cases, lambda case: _launch(scratch, tooling, home, *case))
    found: dict[str, object] = {mode: _summary([(output, call) for (output, held), call in zip(cases, calls, strict=True) if held == mode])
                                for mode in _MODES}
    return {**found, "home_unchanged": before == sorted(path.name for path in home.iterdir())}


def check_boundary(scratch: Path) -> dict[str, object]:
    """A handoff in a home with every awkward character is called whole, a truncated one stops the build, whatever an older build left."""
    tooling, home = stand_in(scratch), scratch / AWKWARD / ".reviews"
    home.mkdir(parents=True)
    whole = Handoff(_BUILD, "called", "100% done! a & b ^ c")
    (home / handoff_name(_BUILD)).write_bytes(whole.encode())
    cut = Handoff(_TRANSACTION, "called", "Title", gate_token=_TOKEN).encode().split(b"@set release_handoff_id=")
    (home / handoff_name(_TRANSACTION)).write_bytes(cut[0])
    (home / handoff_name(_OLDER)).write_bytes(Handoff(_OLDER, "older", "Title").encode())
    outputs = [_Output("whole", f"{home / handoff_name(_BUILD)}\r\n".encode(), called=True),
               _Output("truncated", f"{home / handoff_name(_TRANSACTION)}\r\n".encode())]
    cases = [(output, mode) for mode in _MODES for output in outputs]
    calls = each(cases, lambda case: _launch(scratch, tooling, home, *case))
    return {f"{output.name}-{mode}": {"status": call.status, "version": call.version, "codepage_after": call.codepage, "variables_left": list(call.left),
                                      "directories_left": list(call.directories)} for (output, mode), call in zip(cases, calls, strict=True)}


# The representative build, with the engine of this checkout.


@dataclass(frozen=True)
class Project:
    """One new repository that builds with the representative `build.bat`."""

    root: Path
    temp: Path
    extra: Mapping[str, str] = field(default_factory=dict[str, str])

    @property
    def report(self) -> Path:
        """Return the file the gate writes when it runs."""
        return self.temp.parent / "gate.json"

    def build(self, arguments: str = "", *, delayed: bool = False) -> Ran:
        """Run `build.bat` with arguments spelled as a person types them."""
        return run_cmd(f".\\build.bat {arguments}", self.root, build_values(self), delayed=delayed)

    def gate(self) -> dict[str, Any] | None:
        """Read what reached the gate, or `None` when it never ran."""
        return json.loads(self.report.read_text(encoding="utf-8")) if self.report.exists() else None

    def handoffs(self) -> list[Handoff]:
        """Read every handoff of the project."""
        return [Handoff.decode(path.read_bytes()) for path in sorted((self.root / ".reviews").glob("a.release-handoff.*.bat"))]


def build_values(held: Project) -> dict[str, str]:
    """Return the environment of a build of this project, with the tooling of this checkout and the stand-in gate."""
    return environment(held.temp, {"LLM_SHARED_DIR": str(ROOT), "gate_python": sys.executable, "gate_report": str(held.report),
                                   "PYTHONPATH": os.pathsep.join((str(held.temp.parent / "gate"), str(ROOT))), **held.extra})


def project(scratch: Path, name: str, *, folder: str = "project", extra: Mapping[str, str] | None = None, files: Mapping[str, str] = MappingProxyType({})) -> Project:
    """Create a committed repository at 1.2.0-SNAPSHOT below a directory of its own, with the stand-in gate beside it and more files if given."""
    place = scratch / name
    root = place / folder
    (place / "gate").mkdir(parents=True)
    (place / "gate/pytest.py").write_text(_GATE, encoding="utf-8")
    root.mkdir()
    shutil.copyfile(CONSUMER, root / "build.bat")
    (root / "version.txt").write_text("1.2.0-SNAPSHOT -- A title\n\nNotes\n", encoding="utf-8", newline="\n")
    for path, text in {".gitignore": ".reviews/\n", **files}.items():
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(text, encoding="utf-8", newline="\n")
    values = environment(place / "temp", {})
    for arguments in (("init", "-q", "-b", "main"), ("add", "-A"),
                      ("-c", "user.name=Release User", "-c", "user.email=user@example.invalid", "commit", "-q", "-m", "start")):
        subprocess.run(["git", *arguments], cwd=root, env=values, check=True, capture_output=True, stdin=subprocess.DEVNULL, timeout=LIMIT)  # noqa: S603, S607
    return Project(root, place / "temp", {} if extra is None else extra)


def check_owner(scratch: Path) -> dict[str, object]:
    """The build owner the engine finds is the processor that runs the gate; statuses and an empty argument list survive."""
    names: tuple[str, ...] = ("build", "awkward", "status", "outside")
    projects: dict[str, Project] = dict(zip(names, each(names, lambda name: project(
        scratch, name, folder=AWKWARD if name == "awkward" else "project", extra={"ERRORLEVEL": "7"})), strict=True))
    lines = {"build": "", "awkward": "", "status": "snap"}

    def run(name: str) -> Ran:
        if name != "outside":
            return projects[name].build(lines[name], delayed=name == "awkward")
        held = projects[name]
        values = environment(held.temp, {"release_build_root": f"{held.root}\\", "launcher": str(LAUNCHER)})
        return run_cmd('call "%launcher%" pre --project-root-env release_build_root', held.root, values)

    ran = dict(zip(names, each(names, run), strict=True))
    found: dict[str, object] = {}
    for name in ("build", "awkward"):
        gate, handoffs = projects[name].gate(), projects[name].handoffs()
        owner = handoffs[0].owner if len(handoffs) == 1 else None
        found[name] = {"gate_arguments": None if gate is None else gate["arguments"], "version": None if gate is None else gate["values"]["project_version"],
                       "owner_runs_the_gate": gate is not None and owner is not None and gate["processor"] == [owner.pid, owner.created],
                       "status": ran[name].status}
    found["refused-snapshot"] = {"status": ran["status"].status, "gate": projects["status"].gate() is not None,
                                "home": (projects["status"].root / ".reviews").exists()}
    found["outside-a-build"] = {"status": ran["outside"].status, "owner_known": [handoff.owner is not None for handoff in projects["outside"].handoffs()]}
    return found


_ARGUMENTS = {
    "words": ("-k name -x", ["-k", "name", "-x"]), "spaces": ('-k "a b" "c  d"', ["-k", "a b", "c  d"]), "empty": ('-k ""', ["-k", ""]),
    "backslash": ("C:\\x\\ d\\e", ["C:\\x\\", "d\\e"]), "punctuation": ("--a=b (c) [d] ;e ,f", ["--a=b", "(c)", "[d]", ";e", ",f"]), "star": ("tests\\*.py ?", ["tests\\*.py", "?"]),
    "accent": ('-k "\u00e9t\u00e9"', ["-k", "\u00e9t\u00e9"]), "must-fail": ("prj_error -q2", ["-q2"]),
}
_REFUSED = {"ampersand": "-k ^& echo ran ^> marker.txt", "quoted-ampersand": '-k "a&b"', "pipe": "-k ^| echo ran ^> marker.txt", "less": "-k ^< version.txt",
            "greater": "-k ^> marker.txt", "caret": '-k "a^b"', "percent": '-k "100%"', "exclamation": '-k "a!b"', "odd-quote": '-k "a',
            "escaped-quote": '-k "a\\"b\\"c"'}


def _matching(ran: Mapping[str, tuple[Project, Ran]], names: Iterable[str], test: Callable[[Project, Ran], bool]) -> list[str]:
    """Name the cases whose project and result pass a test, sorted."""
    return sorted(name for name in names if test(*ran[name]))


def check_arguments(scratch: Path) -> dict[str, object]:
    """Each supported form arrives unchanged at the gate, and each other list stops before it, its commands never run."""
    cases = {**{name: line for name, (line, _expected) in _ARGUMENTS.items()}, **_REFUSED}

    def run(name: str) -> tuple[Project, Ran]:
        held = project(scratch, name)
        return held, held.build(cases[name])

    ran = dict(zip(cases, each(cases, run), strict=True))
    unchanged = [name for name, (_line, expected) in _ARGUMENTS.items() if (ran[name][0].gate() or {}).get("arguments") == expected]
    return {"arrived_unchanged": unchanged,
            "refused": _matching(ran, _REFUSED, lambda _held, done: done.status == 2 and "cannot be passed on unchanged" in done.err),  # noqa: PLR2004 - the refusal
            "reached_the_gate": _matching(ran, _REFUSED, lambda held, _done: held.report.exists()),
            "markers": _matching(ran, _REFUSED, lambda held, _done: (held.root / "marker.txt").exists()),
            "directories_left": _matching(ran, cases, lambda held, _done: any(held.temp.glob("release-*")))}


_CHECK_LINE = '"%SystemRoot%\\System32\\findstr.exe" /r /c:"^#rem'
_CAPTURES = {"missing-capture": 'del "%_release_args_file%"', "empty-capture": 'type nul > "%_release_args_file%"', "cut-capture": '> "%_release_args_file%" echo #rem [-k'}


def check_argument_check(scratch: Path) -> dict[str, object]:
    """When the check itself cannot be made, the build is refused: status 2, no gate, no directory left."""
    names = (*_CAPTURES, "no-directory", "absent-checker", "failing-checker")

    def run(name: str) -> dict[str, object]:
        held = project(scratch, name, extra={"ERRORLEVEL": "0"})
        if name in _CAPTURES:
            text = CONSUMER.read_text(encoding="utf-8")
            assert text.count(_CHECK_LINE) == 1  # noqa: S101 - the scenario changes that line's surroundings only
            write_batch(held.root / "build.bat", text.replace(_CHECK_LINE, f"{_CAPTURES[name]}\n{_CHECK_LINE}"))
        extra = dict(held.extra)
        if name == "no-directory":
            # `md` makes missing parents, but nothing below a file.
            extra["TEMP"] = str(held.root / "version.txt")
        elif name.endswith("checker"):
            tools = scratch / name / "system/System32"
            tools.mkdir(parents=True)
            extra["SYSTEMROOT"] = str(tools.parent)
            if name == "failing-checker":
                # A program that ends with a failure whatever it is given.
                shutil.copyfile(_SYSTEM / "System32/where.exe", tools / "findstr.exe")
        done = Project(held.root, held.temp, extra).build("-k name")
        return {"status": done.status, "gate": held.report.exists(), "directories_left": len(list(held.temp.glob("release-*")))}

    return dict(zip(names, each(names, run), strict=True))


def check_other_commands(scratch: Path) -> dict[str, object]:
    """A command other than `pre` still writes straight to its caller, and leaves its variables and code page alone."""
    held = project(scratch, "version")
    here = held.root
    write_batch(here / "caller.bat", CALLER.format(scope="Enable", codepage=CODEPAGE, arguments="version --project-root-env release_build_root"))
    values = environment(held.temp, {"launcher": str(LAUNCHER), "release_build_root": f"{here}\\", "ERRORLEVEL": "7"})
    done = run_cmd(".\\caller.bat", here, values)
    lines = (here / "variables.txt").read_text(encoding="utf-8").splitlines()
    engine = [sys.executable, "-I", "-X", "utf8", str(ROOT / "tools/release_workflow/bootstrap.py"), "--entry-kind", "explicit-native", "--",
              "version", "--project-root", str(here)]
    direct = subprocess.run(engine, cwd=here, env=values, capture_output=True, stdin=subprocess.DEVNULL, timeout=LIMIT, check=True)  # noqa: S603
    return {"output_is_the_engines": done.out == direct.stdout.decode("utf-8") != "", "status": next(line.partition("=")[2] for line in lines if line.startswith("caller_status=")),
            "codepage_after": re.findall(r"\d+", (here / "codepage.txt").read_text(encoding="ascii", errors="replace"))[-1],
            "variables_left": [line.partition("=")[0] for line in lines if line.lower().startswith(_OWN)],
            "directories_left": len(list(held.temp.glob("release-*")))}


# eof
