"""The native scenarios of complete releases: a gate, a killed build, a launcher that cannot run `post`, a retry, and the next snapshot.

Step 11 of v0.14.0 build-release-lifecycle (plan decision Q03). The recorder
`lifecycle_native_checks.py` runs each `check_` function in its own bounded
process; no test imports this module. The projects, the stand-in gate and the
stand-in engine are those of `lifecycle_native_scenarios.py`.

A release here has a curated changelog and declares no minimum, so nothing is
downloaded and no remote is contacted. `--allow-modified-tooling` lets the record
be made before the sources it binds are committed.

`check_release_gate` alone runs the real `pytest`, on a small suite in the scratch
project, to prove the gate's last-failed rule. A build whose launcher stops
working gets a tooling whose engine forwards to the real one, and whose setup
record the gate removes.

Step 12 adds the snapshot that follows a release: `build.bat snap` ends without a
gate, and the build after it runs its gate again.
"""

from __future__ import annotations

import re
import subprocess
import sys
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from tests.unit.tools.release_workflow.lifecycle_native_scenarios import (
    CALLER,
    CODEPAGE,
    LAUNCHER,
    LIMIT,
    ROOT,
    Project,
    Ran,
    each,
    environment,
    project,
    run_cmd,
    stand_in,
    write_batch,
)
from tools.release_workflow.lifecycle.record import TransactionRecord

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

_RELEASE = "rel --allow-modified-tooling"
_TITLE = "100% d\u00e9j\u00e0 vu & co!"
_SETUP = "venvs/release-runtime.v1.txt"
_TRANSACTION = "20261216T101502-8f3c2a91d04e7b65"
_RAW = ("0", "1", "2", "3", "4", "9009", "-1")
_ENGINES = ("0", "1", "2", "3", "absent")
_FORMS = {"handoff": "post --project-root-env release_build_root 0", "option-first": f"post --transaction {_TRANSACTION} 0",
          "option-last": f"post 0 --transaction {_TRANSACTION}", "option-joined": f"post --transaction={_TRANSACTION} 0"}
_FORWARD = """import subprocess, sys
sys.exit(subprocess.run([{python!r}, "-I", "-X", "utf8", {bootstrap!r}, *sys.argv[1:]], check=False).returncode)
"""
_FILES = {".gitignore": ".reviews/\n.pytest_cache/\n__pycache__/\n", ".release.ini": "[changelog]\nmode = curated\n",
          "CHANGELOG.md": "# Changelog\n\n## 1.2.0\n\n- Added.\n"}
_SUITE = {
    "tests/conftest.py": """import os, pathlib

def _note(text):
    if not os.environ.get("PYTEST_DUMMY_FAIL"):
        with pathlib.Path(os.environ["gate_report"]).open("a", encoding="utf-8") as report:
            report.write(text)

def pytest_sessionstart(session):
    _note("")

def pytest_runtest_call(item):
    _note(item.name + "\\n")
""",
    "tests/test_dummy.py": 'import os\n\ndef test_dummy():\n    assert not os.environ.get("PYTEST_DUMMY_FAIL")\n',
    "tests/test_other.py": "def test_one():\n    pass\n\ndef test_two():\n    pass\n",
}


# The exit status of the launcher, in front of an engine that ends as the scenario wants.


@dataclass(frozen=True)
class _Post:
    """One call of `post`: its arguments, what the engine does, and the handoff of a release or none."""

    name: str
    arguments: str
    engine: str
    transaction: str = ""


def _returned(here: Path) -> tuple[int, str, tuple[str, ...]]:
    """Read what the caller saw afterwards: the status, the code page and the launcher's own variables."""
    lines = (here / "variables.txt").read_text(encoding="utf-8").splitlines()
    codepage = re.findall(r"\d+", (here / "codepage.txt").read_text(encoding="ascii", errors="replace"))[-1]
    status = next(int(line.partition("=")[2]) for line in lines if line.startswith("caller_status="))
    return status, codepage, tuple(line.partition("=")[0] for line in lines if line.lower().startswith("_release_"))


def check_post_status(scratch: Path) -> dict[str, object]:
    """The launcher keeps the gate status of an ordinary build whatever the engine does, and the engine's for a release."""
    tooling, broken = stand_in(scratch / "whole"), stand_in(scratch / "broken")
    (broken / _SETUP).unlink()
    (scratch / "nothing.txt").write_bytes(b"")
    ordinary = [_Post(raw, f"post --project-root-env release_build_root {raw}", engine) for raw in _RAW for engine in _ENGINES]
    released = [_Post(form, line, engine, _TRANSACTION if form == "handoff" else "") for form, line in _FORMS.items() for engine in _ENGINES]
    seen: list[tuple[str, tuple[str, ...]]] = []

    def run(post: _Post) -> int:
        here = scratch / f"{post.name}-{post.engine}"
        here.mkdir()
        write_batch(here / "caller.bat", CALLER.format(scope="Disable", codepage=CODEPAGE, arguments=post.arguments))
        values = environment(here / "temp", {
            "launcher": str((broken if post.engine == "absent" else tooling) / "bin" / LAUNCHER.name), "stand_in_output": str(scratch / "nothing.txt"),
            "stand_in_status": "0" if post.engine == "absent" else post.engine, "release_transaction": post.transaction, "ERRORLEVEL": "7"})
        run_cmd(".\\caller.bat", here, {name: value for name, value in values.items() if value})
        status, codepage, left = _returned(here)
        seen.append((codepage, left))
        return status

    def statuses(posts: list[_Post]) -> dict[str, list[int]]:
        found: dict[str, list[int]] = {}
        for post, status in zip(posts, each(posts, run), strict=True):
            found.setdefault(post.name, []).append(status)
        return found

    return {"ordinary": statuses(ordinary), "released": statuses(released), "codepages_after": sorted({codepage for codepage, _left in seen}),
            "variables_left": sorted({name for _codepage, left in seen for name in left})}


# Complete releases, with the engine of this checkout.


def _git(held: Project, *arguments: str) -> str:
    """Ask Git about the scratch project."""
    done = subprocess.run(["git", *arguments], cwd=held.root, env=environment(held.temp, {}), capture_output=True, check=True,  # noqa: S603, S607
                          stdin=subprocess.DEVNULL, timeout=LIMIT)
    return done.stdout.decode("utf-8")


def _releasable(scratch: Path, name: str, files: Mapping[str, str] | None = None, **extra: str) -> Project:
    """Create a project whose 1.2.0 can be released."""
    held = project(scratch, name, extra=extra, files={**_FILES, **(files or {})})
    for key, value in (("user.name", "Release User"), ("user.email", "user@example.invalid")):
        _git(held, "config", key, value)
    return held


def _record(held: Project) -> TransactionRecord:
    """Read the last transaction of the project; their names start with the time."""
    paths = sorted((held.root / ".reviews").glob("a.release-transaction.*/record.json"))
    return TransactionRecord.decode(paths[-1].read_bytes())


def _after(held: Project) -> dict[str, object]:
    """Reduce the project to what a release changes."""
    tag = "none"
    if _git(held, "tag", "--list"):
        tag = "valid" if _git(held, "cat-file", "tag", "v1.2.0").endswith("\n[valid]\n") else "unvalidated"
    return {"version": (held.root / "version.txt").read_text(encoding="utf-8").split()[0], "commits": int(_git(held, "rev-list", "--count", "HEAD")),
            "tag": tag, "clean": not _git(held, "status", "--porcelain"), "record": str(_record(held).state)}


def _shell(held: Project, arguments: str) -> int:
    """Call the launcher as a fresh shell does, without anything of the build."""
    values = environment(held.temp, {"release_build_root": f"{held.root}\\", "launcher": str(LAUNCHER)})
    return run_cmd(f'call "%launcher%" {arguments}', held.root, values).status


def _retry(held: Project, raw: int) -> int:
    """Give a result again, with the id the project's record holds."""
    return _shell(held, f"post --project-root-env release_build_root --transaction {_record(held).transaction} {raw}")


def _recover(held: Project) -> int:
    """Undo what is pending, as `crel` does."""
    return _shell(held, "recover --project-root-env release_build_root")


def check_release_gate(scratch: Path) -> dict[str, object]:
    """A green gate validates and a red one restores; the gate runs the last failed test alone, or none, never the full suite."""
    passing = {**_SUITE, "tests/test_dummy.py": "def test_dummy():\n    pass\n"}
    cases = {"green": (_RELEASE, _SUITE), "none-failed": (_RELEASE, passing), "red": (f"{_RELEASE} prj_error", _SUITE)}

    def run(name: str) -> dict[str, object]:
        arguments, suite = cases[name]
        held = _releasable(scratch, name, suite)
        # Without the stand-in, `-m pytest` is the real one.
        (held.temp.parent / "gate/pytest.py").unlink()
        done = held.build(arguments)
        tests = held.report.read_text(encoding="utf-8").split() if held.report.exists() else None
        return {"status": done.status, "tests": tests, "after": _after(held)}

    return dict(zip(cases, each(cases, run), strict=True))


def check_killed(scratch: Path) -> dict[str, object]:
    """A build ended during its gate leaves a pending release, which a retry never validates and `recover` undoes."""
    held = _releasable(scratch, "killed", gate_action="kill")
    held.build(_RELEASE)
    gate: dict[str, Any] = held.gate() or {"values": {}}
    return {"after": _after(held), "gate_version": gate["values"].get("project_version"), "retry": _retry(held, 0), "after_retry": _after(held),
            "recover": _recover(held), "recovered": _after(held)}


def _forwarding(scratch: Path) -> Path:
    """Build a tooling whose engine is the real one, one process further."""
    tooling = stand_in(scratch)
    text = _FORWARD.format(python=sys.executable, bootstrap=str(ROOT / "tools/release_workflow/bootstrap.py"))
    (tooling / "tools/release_workflow/bootstrap.py").write_text(text, encoding="utf-8")
    return tooling


def check_unavailable(scratch: Path) -> dict[str, object]:
    """Once the launcher cannot run `post`, a green ordinary build fails, a red one keeps its status, and a release stays recoverable."""
    cases = {"release": (_RELEASE, "0"), "green": ("", "0"), "red": ("", "3")}

    def run(name: str) -> tuple[Project, Ran]:
        arguments, status = cases[name]
        tooling = _forwarding(scratch / f"{name}-tooling")
        held = _releasable(scratch, name, gate_action="unplug", gate_target=str(tooling / _SETUP), gate_status=status, LLM_SHARED_DIR=str(tooling))
        return held, held.build(arguments)

    ran = dict(zip(cases, each(cases, run), strict=True))
    held, done = ran["release"]
    release = {"status": done.status, "after": _after(held), "recover": _recover(held), "recovered": _after(held)}
    return {"release": release, "green": ran["green"][1].status, "red": ran["red"][1].status}


def check_retry(scratch: Path) -> dict[str, object]:
    """From a fresh shell, the id of the record continues a green result once the file is back, and a red one stays incomplete."""

    def unvalidated() -> dict[str, object]:
        held = _releasable(scratch, "unvalidated", gate_action="edit")
        found: dict[str, object] = {"build": held.build(_RELEASE).status, "after": _after(held), "conflict": _retry(held, 1), "again": _retry(held, 0)}
        _git(held, "checkout", "--", "version.txt")
        return {**found, "repaired": _retry(held, 0), "finished": _after(held)}

    def incomplete() -> dict[str, object]:
        held = _releasable(scratch, "incomplete", gate_action="edit", gate_status="1")
        return {"build": held.build(_RELEASE).status, "conflict": _retry(held, 0), "again": _retry(held, 1), "after": _after(held)}

    first, second = each((unvalidated, incomplete), lambda scenario: scenario())
    return {"unvalidated": first, "incomplete": second}


def check_snapshot(scratch: Path) -> dict[str, object]:
    """After a release, `snap` commits the next snapshot with its new title and runs no gate; the next build has one, with that title."""
    held = _releasable(scratch, "snapshot")
    payload = scratch / "text.txt"
    payload.write_bytes(f"{_TITLE}\n\n- Next.\n".encode())

    def build(arguments: str) -> dict[str, object]:
        held.report.unlink(missing_ok=True)
        done = held.build(arguments)
        gate = held.gate()
        values = None if gate is None else gate["values"]
        return {"status": done.status, "gate_version": None if values is None else values["project_version"],
                "gate_title": values is not None and values["project_title"] == _TITLE, "after": _after(held)}

    lines = {"release": _RELEASE, "snapshot": f'snap minor --input-file "{payload}"', "again": "snap minor", "build": ""}
    # One after another: each build starts from what the one before it left.
    return {name: build(line) for name, line in lines.items()}


# eof
