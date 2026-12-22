"""The closed inventory, the exact binding of the review modules and the search for their alternatives.

Step 1 of v0.14.0 build-release-lifecycle (design decisions Q15 and Q29).
Every root is a small tree in `tmp_path` whose review sources log their own
execution, so a test sees which file ran and in which order. One case binds the
real sources of this checkout. The `bootstrap_state` fixture restores the
`tools` registration that each binding replaces.
"""

from __future__ import annotations

import importlib
import importlib.machinery
import sys
from pathlib import Path
from types import ModuleType

import pytest

from tests.unit.tools.release_workflow.memory_imports import (
    memory_imports,
    sourceless,
)
from tools.release_workflow import bootstrap, executable_inputs

pytestmark = pytest.mark.usefixtures("bootstrap_state", "scenario_imports")

_ROOT = Path(__file__).resolve().parents[5]
_MODELS = "tools.review_exchange_models"
_CONFIGURATION = "tools.review_artifact_configuration"
_FIXED = {
    "tools/__init__.py", "tools/review_exchange_models.py", "tools/review_artifact_configuration.py",
    "bin/release_workflow.bat", "bin/release_alias.bat", "templates/changelog-fixes.template.toml",
}
_LOG = "import sys\nsys.modules['tools'].executed.append({label!r})\n"


@pytest.fixture
def scenario_imports(monkeypatch: pytest.MonkeyPatch) -> None:
    """Let the import system read the scratch sources."""
    memory_imports(monkeypatch)


def _write(path: Path, text: str = "") -> Path:
    """Write one fixture file with its parents."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _root(tmp_path: Path) -> tuple[Path, ModuleType]:
    """Make a root whose two review sources log their execution on a fresh `tools` package."""
    package = ModuleType("tools")
    package.__path__ = [str(tmp_path / "tools")]
    package.__dict__["executed"] = []
    sys.modules["tools"] = package
    _write(tmp_path / "tools/review_exchange_models.py", _LOG.format(label="models") + "VALUE = 'models'\n")
    _write(tmp_path / "tools/review_artifact_configuration.py",
           _LOG.format(label="configuration") + "from tools.review_exchange_models import VALUE\n")
    return tmp_path, package


def test_the_inventory_lists_the_package_and_the_fixed_files(tmp_path: Path) -> None:
    """Every file of the package is an input, whatever its type; bytecode caches and neighbours are not."""
    package = {"tools/release_workflow/cli.py", "tools/release_workflow/stray.pyc", "tools/release_workflow/git_cliff/bundles/1/data.json"}
    outside = {"tools/release_workflow/__pycache__/cli.cpython-313.pyc", "tools/release_workflow/git_cliff/__pycache__/x.pyc",
               "tools/other.py", "argparse.py", "bin/other.bat"}
    for name in package | outside:
        _write(tmp_path / name)
    inputs = executable_inputs.inventory(tmp_path)
    assert inputs.root == tmp_path
    assert inputs.files == package | _FIXED


def test_a_directory_that_cannot_be_listed_is_an_error(tmp_path: Path) -> None:
    """A missing package never gives a short inventory that looks complete."""
    with pytest.raises(FileNotFoundError):
        executable_inputs.inventory(tmp_path)


def test_a_linked_directory_is_listed_by_its_own_name(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The walk enters regular folders and no junction beside them, so each junction itself is an input a fingerprint can see."""
    regular = ["changelog", "git_cliff", "sources"]
    linked = ["a_linked", "h_linked", "z_linked"]
    for folder in (*regular, *linked):
        _write(tmp_path / f"tools/release_workflow/{folder}/inner.py")
    _write(tmp_path / "tools/release_workflow/cli.py")

    def is_junction(path: Path) -> bool:
        return path.name.endswith("_linked")

    monkeypatch.setattr(Path, "is_junction", is_junction)
    files = executable_inputs.inventory(tmp_path).files
    listed = {"cli.py", *linked, *(f"{folder}/inner.py" for folder in regular)}
    assert files == {f"tools/release_workflow/{name}" for name in listed} | _FIXED


def test_binding_runs_the_dependency_first_and_later_imports_reuse_it(tmp_path: Path) -> None:
    """Both modules come from their exact files, once each, and every import form returns the bound objects."""
    root, package = _root(tmp_path)
    executable_inputs.bind_review_modules(root)
    models, configuration = sys.modules[_MODELS], sys.modules[_CONFIGURATION]
    assert package.__dict__["executed"] == ["models", "configuration"]
    assert importlib.import_module(_MODELS) is models
    assert importlib.import_module(_CONFIGURATION) is configuration
    assert (package.__dict__["review_exchange_models"], package.__dict__["review_artifact_configuration"]) == (models, configuration)
    assert [module.__file__ for module in (models, configuration)] == [
        str(root / "tools/review_exchange_models.py"), str(root / "tools/review_artifact_configuration.py")]
    assert package.__dict__["executed"] == ["models", "configuration"]


def test_the_real_sources_bind_to_this_checkout() -> None:
    """The shipped modules share one error class once bound, as the artifact adapter needs."""
    bootstrap.register_tools(_ROOT)
    executable_inputs.bind_review_modules(_ROOT)
    models, configuration = sys.modules[_MODELS], sys.modules[_CONFIGURATION]
    assert configuration.__dict__["ReviewExchangeError"] is models.__dict__["ReviewExchangeError"]
    assert Path(models.__file__ or "") == _ROOT / "tools/review_exchange_models.py"


@pytest.mark.parametrize("missing", ["review_exchange_models", "review_artifact_configuration"])
def test_a_missing_source_runs_nothing_and_ignores_its_bytecode(missing: str, tmp_path: Path) -> None:
    """A sourceless `.pyc` beside the missing source is no fallback, and the other module does not run either."""
    root, package = _root(tmp_path)
    sourceless(root / f"tools/{missing}.py")
    with pytest.raises(ImportError, match=f"{missing}.py"):
        executable_inputs.bind_review_modules(root)
    assert package.__dict__["executed"] == []


def test_a_failing_source_leaves_no_registration(tmp_path: Path) -> None:
    """A module that raises while loading is not left half initialized."""
    root, _package = _root(tmp_path)
    _write(root / "tools/review_exchange_models.py", "raise RuntimeError('broken source')\n")
    with pytest.raises(RuntimeError, match="broken source"):
        executable_inputs.bind_review_modules(root)
    assert _MODELS not in sys.modules


def test_a_module_that_replaces_itself_is_refused(tmp_path: Path) -> None:
    """The origin is checked after both modules ran, on what a later import would return."""
    root, _package = _root(tmp_path)
    _write(root / "tools/review_exchange_models.py",
           "import sys, types\nVALUE = 1\nother = types.ModuleType(__name__)\nother.VALUE = 2\nsys.modules[__name__] = other\n")
    with pytest.raises(ImportError, match="unexpected origin"):
        executable_inputs.bind_review_modules(root)


def test_a_clean_tree_has_no_alternative(tmp_path: Path) -> None:
    """A source, a namespace directory without `__init__` and a sourceless file all come after the source."""
    root, _package = _root(tmp_path)
    _write(root / "tools/review_exchange_models/data.txt")
    _write(root / "tools/review_artifact_configuration.pyc")
    assert executable_inputs.alternatives(root) == ()
    assert executable_inputs.alternatives(_ROOT) == ()


@pytest.mark.parametrize("initializer", ["__init__.py", "__init__.pyc", f"__init__{importlib.machinery.EXTENSION_SUFFIXES[0]}"])
def test_a_package_directory_is_an_alternative_that_never_runs(initializer: str, tmp_path: Path) -> None:
    """Python would prefer the package over the source; the binding does not, and the search names it."""
    root, package = _root(tmp_path)
    _write(root / "tools/review_exchange_models" / initializer, _LOG.format(label="shadow"))
    executable_inputs.bind_review_modules(root)
    assert package.__dict__["executed"] == ["models", "configuration"]
    assert executable_inputs.alternatives(root) == (root / "tools/review_exchange_models",)


@pytest.mark.parametrize("suffix", importlib.machinery.EXTENSION_SUFFIXES)
def test_an_extension_module_is_an_alternative(suffix: str, tmp_path: Path) -> None:
    """Every extension suffix this interpreter tries before `.py` is reported for either module."""
    root, _package = _root(tmp_path)
    extension = _write(root / f"tools/review_artifact_configuration{suffix}")
    executable_inputs.bind_review_modules(root)
    assert executable_inputs.alternatives(root) == (extension,)


# eof
