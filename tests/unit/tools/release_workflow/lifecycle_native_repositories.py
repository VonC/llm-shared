"""The native scenarios of real repositories: an awkward title, linked worktrees, the fetch of the tooling's tags, and hooks.

Step 14 of v0.14.0 build-release-lifecycle (plan decision Q03). Each scenario runs
the consuming `build.bat` with the engine of this checkout on a new repository.

The fetch needs a tooling whose tags can change, so it runs a copy of the engine in
a repository of its own, with a small environment made for it: the engine refuses
an interpreter behind a link. Its remote is a directory beside it: nothing leaves
the machine. The race starts a release and a snapshot of one version together in two
linked worktrees; which one is first is not decided here, so the scenario observes
that each result agrees with the order the repository shows.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from tests.unit.tools.release_workflow.lifecycle_native_releases import (
    RELEASE,
    after,
    ask_git,
    releasable,
)
from tests.unit.tools.release_workflow.lifecycle_native_scenarios import (
    LIMIT,
    ROOT,
    Project,
    each,
    environment,
)

if TYPE_CHECKING:
    from collections.abc import Sequence

_TITLE = '100% done %PATH% & echo ran > marker.txt | "x" !y! ^z <w'
_HOOKS = ("applypatch-msg", "commit-msg", "post-checkout", "post-commit", "post-index-change", "post-merge", "post-rewrite", "pre-auto-gc",
          "pre-commit", "pre-merge-commit", "pre-push", "prepare-commit-msg", "reference-transaction")
_USER = ("-c", "user.name=Release User", "-c", "user.email=user@example.invalid")
_ENGINE_FILES = ("tools/__init__.py", "tools/review_exchange_models.py", "tools/review_artifact_configuration.py", "bin/release_workflow.bat",
                 "bin/release_alias.bat", "templates/changelog-fixes.template.toml", "pyproject.toml", "uv.lock")
_RECORD = "venvs/release-runtime.v1.txt"
_NEWER = "99.0.0"


def _title_reached(held: Project) -> bool:
    """Tell whether the gate received the title as `version.txt` holds it."""
    return (held.gate() or {"values": {}})["values"].get("project_title") == _TITLE


def check_title(scratch: Path) -> dict[str, object]:
    """A title made of batch characters reaches the gate and the tag unchanged, in both expansion modes, and runs nothing."""
    text = f"1.2.0-SNAPSHOT -- {_TITLE}\n\nNotes\n"
    cases = {"build": ("", False), "delayed": ("", True), "release": (RELEASE, False)}

    def run(name: str) -> dict[str, object]:
        arguments, delayed = cases[name]
        held = releasable(scratch, name, {"version.txt": text})
        done = held.build(arguments, delayed=delayed)
        return {"status": done.status, "title_at_the_gate": _title_reached(held), "marker": any(held.root.rglob("marker.txt")),
                "title_in_the_tag": name == "release" and _TITLE in ask_git(held, "cat-file", "tag", "v1.2.0")}

    return dict(zip(cases, each(cases, run), strict=True))


def check_hooks(scratch: Path) -> dict[str, object]:
    """A release and its undoing run no commit, checkout or index hook of the project, but Git's own `reference-transaction`."""
    def run(name: str) -> list[str]:
        held = releasable(scratch, name)
        ran = scratch / f"{name}-hooks"
        ran.mkdir()
        for hook in _HOOKS:
            (held.root / ".git/hooks" / hook).write_text(f"#!/bin/sh\n: > '{ran.as_posix()}/{hook}'\n", encoding="utf-8", newline="\n")
        held.build(RELEASE if name == "green" else f"{RELEASE} prj_error")
        return sorted(path.name for path in ran.iterdir())

    return dict(zip(("green", "red"), each(("green", "red"), run), strict=True))


def _linked(scratch: Path, name: str) -> tuple[Project, Project]:
    """Create a project whose `main` can release 1.2.0, with a second worktree still on 1.1.0."""
    held = releasable(scratch, name)
    place = scratch / f"{name}-linked"
    ask_git(held, "worktree", "add", "-q", "-b", "next", str(place / "project"))
    linked = Project(place / "project", place / "temp", held.extra)
    shutil.copytree(held.temp.parent / "gate", place / "gate")
    (linked.root / "version.txt").write_text("1.1.0-SNAPSHOT -- A title\n\nNotes\n", encoding="utf-8", newline="\n")
    ask_git(linked, "commit", "-q", "-a", "-m", "older")
    return held, linked


_SNAPSHOT = "snap 1.2.0-SNAPSHOT --allow-modified-tooling --non-interactive"


def _version(held: Project) -> str:
    """Read the version of a worktree."""
    return (held.root / "version.txt").read_text(encoding="utf-8").split()[0]


def check_race(scratch: Path) -> dict[str, object]:
    """A tag created first refuses the snapshot of its version; a snapshot first leaves the release free; together, the results agree with the tag."""
    def ordered(name: str) -> dict[str, object]:
        held, linked = _linked(scratch, name)
        runs = [(held, RELEASE), (linked, _SNAPSHOT)]
        statuses = {project.root: project.build(line).status for project, line in (runs if name == "release-first" else reversed(runs))}
        return {"release": statuses[held.root], "snapshot": statuses[linked.root], "linked": _version(linked), "after": after(held)}

    def together(name: str) -> dict[str, object]:
        held, linked = _linked(scratch, name)
        release, snapshot = each([(held, RELEASE), (linked, _SNAPSHOT)], lambda run: run[0].build(run[1]).status)
        clean = not ask_git(linked, "status", "--porcelain")
        agrees = (snapshot, _version(linked)) in {(0, "1.2.0-SNAPSHOT"), (2, "1.1.0-SNAPSHOT")}
        return {"release": release, "snapshot_agrees": agrees and clean, "tags": ask_git(held, "tag", "--list").split(), "after": after(held)}

    names = ("release-first", "snapshot-first", "together")
    return dict(zip(names, each(names, lambda name: together(name) if name == "together" else ordered(name)), strict=True))


def _run_git(cwd: Path, temp: Path, *arguments: str) -> str:
    """Run Git in a repository of the tooling."""
    done = subprocess.run(["git", *_USER, *arguments], cwd=cwd, env=environment(temp, {}), check=True, capture_output=True,  # noqa: S603, S607
                          stdin=subprocess.DEVNULL, timeout=LIMIT)
    return done.stdout.decode("utf-8")


def _tooling(place: Path) -> Path:
    """Build a tooling with a Git directory of its own, on `main`, whose remote is a bare repository beside it."""
    tooling, temp = place / "tooling", place / "tooling-temp"
    engine = [path.relative_to(ROOT).as_posix() for path in (ROOT / "tools/release_workflow").rglob("*")
              if path.is_file() and "__pycache__" not in path.parts]
    for name in (*_ENGINE_FILES, *engine):
        (tooling / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, tooling / name)
    own = tooling / "venvs/own"
    (own / "Scripts").mkdir(parents=True)
    for name in ("Scripts/python.exe", "pyvenv.cfg"):
        shutil.copyfile(Path(sys.prefix) / name, own / name)
    # What the engine's readiness check imports; the release group itself is empty.
    for folder in (Path(sys.prefix) / "Lib/site-packages").glob("packaging*"):
        shutil.copytree(folder, own / "Lib/site-packages" / folder.name)
    (tooling / _RECORD).write_text("1\nvenvs/own\n", encoding="utf-8", newline="\n")
    (tooling / ".gitignore").write_text("venvs/\n__pycache__/\n", encoding="utf-8", newline="\n")
    _run_git(tooling, temp, "init", "-q", "-b", "main")
    _run_git(tooling, temp, "config", "core.autocrlf", "false")
    _run_git(tooling, temp, "add", "-A")
    _run_git(tooling, temp, "commit", "-q", "-m", "tooling")
    _run_git(place, temp, "init", "-q", "--bare", "remote.git")
    _run_git(tooling, temp, "remote", "add", "origin", str(place / "remote.git"))
    _run_git(tooling, temp, "config", "remote.origin.tagOpt", "--tags")
    _run_git(tooling, temp, "tag", "-a", f"v{_NEWER}", "-m", f"v{_NEWER}")
    _run_git(tooling, temp, "push", "-q", "-u", "origin", "main", f"v{_NEWER}")
    _run_git(tooling, temp, "update-ref", "-d", "refs/remotes/origin/main")
    _run_git(tooling, temp, "tag", "-d", f"v{_NEWER}")
    return tooling


def _fetching(scratch: Path, name: str) -> dict[str, object]:
    """Release a project whose minimum this tooling reaches only once its remote's tag arrives, with one difference named by the case."""
    tooling = _tooling(scratch / f"{name}-place")
    temp = scratch / f"{name}-place/tooling-temp"
    held = releasable(scratch, name, {".release.ini": f"[changelog]\nmode = curated\n\n[tooling]\nminimum-version = {_NEWER}\n"},
                      LLM_SHARED_DIR=str(tooling))
    if name == "no-upstream":
        _run_git(tooling, temp, "config", "--remove-section", "branch.main")
    elif name == "refused-update":
        # Another object under the remote's name, which no validated release is: an update would have to replace it.
        _run_git(tooling, temp, "tag", "-a", f"v{_NEWER}", "-m", "mine\n\nRelease tooling: mine\n")
    before = _run_git(tooling, temp, "for-each-ref")
    done = held.build("rel")
    fetched = _run_git(tooling, temp, "for-each-ref")
    tag = "" if done.status else ask_git(held, "cat-file", "tag", "v1.2.0")
    return {"status": done.status, "tags_changed": before != fetched, "remote_refs": "refs/remotes" in fetched,
            "fetch_head": (tooling / ".git/FETCH_HEAD").exists(), "names_the_minimum": _NEWER in done.err,
            "trailer": f"Release tooling: llm-shared v{_NEWER}-0-g" in tag, "project_tags": ask_git(held, "tag", "--list").split()}


def check_fetch(scratch: Path) -> dict[str, object]:
    """One fetch of the tooling's tags lets a release proceed; without an upstream, or with a tag in the way, it is refused and nothing moves."""
    names: Sequence[str] = ("sufficient", "no-upstream", "refused-update")
    return dict(zip(names, each(names, lambda name: _fetching(scratch, name)), strict=True))


# eof
