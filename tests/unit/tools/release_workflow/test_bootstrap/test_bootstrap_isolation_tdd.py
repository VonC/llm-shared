"""The bootstrap loads the engine without putting the tooling root on the import path.

Step 1 of v0.14.0 build-release-lifecycle (design decisions Q15 and Q29). Each
root is a small checkout in `tmp_path`: the real `executable_inputs.py`, a stub
engine and two stub review sources that report what they loaded. `bootstrap.main`
runs for real on it, with its readiness gate declared passed. The fixture
removes the test process's own `tools` modules first and restores them after,
so nothing already imported hides a wrong resolution, and the import system
reads the scenario files, so a shadow is really there to be found.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.acceptance_support import consumer
from tests.unit.tools.release_workflow.launcher_simulation import tooling
from tests.unit.tools.release_workflow.memory_imports import (
    import_state,
    memory_imports,
    sourceless,
)
from tools.release_workflow import bootstrap
from tools.release_workflow.runtime_identity import RuntimeIdentity

if TYPE_CHECKING:
    from collections.abc import Iterator

    from tests.unit.tools.release_workflow.repository_simulation import GitSandbox
    from tools.release_workflow import cli

_ROOT = Path(__file__).resolve().parents[5]
_INVALID = 2
_UNAVAILABLE = 69
_REPORT = "import sys\nsys.stderr.write({label!r} + '\\n')\n"
_ENGINE = """import argparse
import sys

from tools import review_artifact_configuration
from tools.review_exchange_models import NAME


def main(arguments, **facts):
    sys.stderr.write(f"engine {argparse.ArgumentParser.__name__} {NAME} {review_artifact_configuration.NAME}\\n")
    return 0
"""
_WORKER = "import sys\n\n\ndef main(arguments):\n    sys.stderr.write('worker\\n')\n    return 0\n"
_LAUNCHER = "def main(arguments, **facts):\n    return 0\n"


def _selected(name: str) -> bool:
    """Name the modules a run may load or replace."""
    return name in {"tools", "argparse"} or name.startswith(("tools.", "_release_bootstrap_"))


@pytest.fixture
def checkout(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    """Point the bootstrap at a small checkout, with no `tools` module or `argparse` loaded yet."""
    release = tmp_path / "tools/release_workflow"
    (release / "git_cliff").mkdir(parents=True)
    for package in (tmp_path / "tools", release, release / "git_cliff"):
        (package / "__init__.py").write_text("", encoding="utf-8")
    (release / "cli.py").write_text(_ENGINE, encoding="utf-8")
    (release / "git_cliff/download_worker.py").write_text(_WORKER, encoding="utf-8")
    (release / "git_cliff/launcher.py").write_text(_LAUNCHER, encoding="utf-8")
    shutil.copyfile(_ROOT / "tools/release_workflow/executable_inputs.py", release / "executable_inputs.py")
    for name in ("review_exchange_models", "review_artifact_configuration"):
        (tmp_path / f"tools/{name}.py").write_text(_REPORT.format(label=name) + f"NAME = {name!r}\n", encoding="utf-8")

    def passed(root: Path) -> bootstrap.Identity:
        return RuntimeIdentity(root, "venvs/prepared")

    monkeypatch.setattr(bootstrap, "__file__", str(release / "bootstrap.py"))
    monkeypatch.setattr(bootstrap, "check", passed)
    memory_imports(monkeypatch)
    with import_state(_selected) as saved:
        for name in saved:
            del sys.modules[name]
        yield tmp_path


def _run(kind: str = "explicit-native") -> int:
    """Run one entry kind of the selected checkout."""
    return bootstrap.main(["--entry-kind", kind, "--"])


def test_a_root_module_never_shadows_a_standard_one(checkout: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """An `argparse.py` at the tooling root does not run, and the import path is the same list with the same entries."""
    (checkout / "argparse.py").write_text(_REPORT.format(label="shadow argparse"), encoding="utf-8")
    search_path, entries = sys.path, list(sys.path)
    assert _run() == 0
    assert sys.path is search_path
    assert sys.path == entries
    assert capsys.readouterr().err.splitlines() == [
        "review_exchange_models", "review_artifact_configuration",
        "engine ArgumentParser review_exchange_models review_artifact_configuration"]


def test_the_shadow_would_load_from_the_import_path(checkout: Path, monkeypatch: pytest.MonkeyPatch,
                                                    capsys: pytest.CaptureFixture[str]) -> None:
    """Control case: with the tooling root on the import path, as before this step, the same file does run."""
    (checkout / "argparse.py").write_text(_REPORT.format(label="shadow argparse"), encoding="utf-8")
    monkeypatch.setattr(sys, "path", [str(checkout), *sys.path])
    assert _run() == 1
    assert "shadow argparse" in capsys.readouterr().err


def test_the_engine_comes_from_the_selected_checkout(checkout: Path) -> None:
    """`tools` is registered from its exact file and searches only the checkout's `tools` directory."""
    assert _run() == 0
    package = sys.modules["tools"]
    assert package.__file__ == str(checkout / "tools/__init__.py")
    assert list(package.__path__) == [str(checkout / "tools")]
    assert sys.modules["tools.release_workflow.cli"].__file__ == str(checkout / "tools/release_workflow/cli.py")


def test_a_package_of_the_same_name_never_runs(checkout: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """The bound source wins over the package directory Python would load first."""
    shadow = checkout / "tools/review_exchange_models/__init__.py"
    shadow.parent.mkdir()
    shadow.write_text(_REPORT.format(label="shadow package"), encoding="utf-8")
    assert _run() == 0
    assert "shadow" not in capsys.readouterr().err


@pytest.mark.parametrize(("kind", "status"), [("explicit-batch", _INVALID), ("alias-batch", _INVALID), ("explicit-native", _INVALID),
                                              ("gcliff-batch", _UNAVAILABLE)])
def test_a_missing_source_refuses_before_either_module_runs(kind: str, status: int, checkout: Path,
                                                            capsys: pytest.CaptureFixture[str]) -> None:
    """With only its bytecode left, the source is named and nothing ran; `gcliff` keeps its own status."""
    source = checkout / "tools/review_artifact_configuration.py"
    sourceless(source)
    assert _run(kind) == status
    (line,) = capsys.readouterr().err.splitlines()
    assert line.startswith("Release readiness failed:")
    assert str(source) in line
    assert "tools.release_workflow" not in sys.modules


def test_the_worker_binds_neither_module(checkout: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """The download worker needs no review module, so a missing one does not stop it."""
    (checkout / "tools/review_exchange_models.py").unlink()
    assert _run("git-cliff-worker") == 0
    assert capsys.readouterr().err.splitlines() == ["worker"]
    assert "tools.review_artifact_configuration" not in sys.modules


@pytest.mark.parametrize("content", [None, "raise ValueError('broken package file')\n"])
def test_an_unusable_package_file_is_a_readiness_failure(content: str | None, checkout: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """A missing or failing `tools/__init__.py` stops with status 2 and leaves no registration."""
    package = checkout / "tools/__init__.py"
    package.unlink()
    if content is not None:
        package.write_text(content, encoding="utf-8")
    assert _run() == _INVALID
    assert "Release readiness failed:" in capsys.readouterr().err
    assert "tools" not in sys.modules


def test_the_artifact_home_lookup_uses_the_bound_modules(tmp_path: Path, git_sandbox: GitSandbox,
                                                         acceptance_registry: dict[str, cli.Handler]) -> None:
    """A mutation that resolves and prepares the artifact home through the production adapter never runs the shadow package."""
    simulation = tooling(tmp_path / "shadowed tooling")
    marker = tmp_path / "shadow ran"
    shadow = simulation.root / "tools/review_exchange_models/__init__.py"
    shadow.parent.mkdir()
    shadow.write_text(f"open({str(marker)!r}, 'w').close()\n", encoding="utf-8")
    registered = sys.modules["tools"]
    result = simulation.run(["write", "--project-root", str(consumer(git_sandbox.home / "A")), "--input-stdin"], sandbox=git_sandbox,
                            cwd=git_sandbox.home, payload=b"written", handlers=acceptance_registry)
    assert result.returncode == 0, result.stderr.decode("utf-8", errors="replace")
    assert not marker.exists()
    assert sys.modules["tools"] is registered


# eof
