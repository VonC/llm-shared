"""The inventory holds every local module and data file the engine loads.

Step 1 of v0.14.0 build-release-lifecycle (design decision Q29, plan decision
Q02). The proof reads syntax trees, never `sys.modules`: each import of
`tools` found in an inventory module, at module level, inside a function or
under `TYPE_CHECKING`, names an inventory file. Each file is one case, so a
failure names the file and no case parses the whole package.

What an import statement does not show is declared here, use by use: module
loaders, file locations, the paths derived from them, the tooling root and the
`tools` package object, whose attributes load modules on demand. A use is
recorded with its whole expression, whether the name is called, aliased,
imported under another name or written as a string, so a new or a changed one
fails until someone classifies it.

The check follows names, not values: a path passed to a function under another
name is seen where it is handed over, not where it is read.

Step 3 of v0.14.0 build-release-lifecycle declares the signing wrapper that
the Git object writer hands to Git. Step 4 declares the checkout whose version
the tooling minimum reads through Git.
"""

from __future__ import annotations

import ast
from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from tools.release_workflow import bootstrap, executable_inputs, git_objects
from tools.release_workflow.changelog import cliff_config, inputs

if TYPE_CHECKING:
    from collections.abc import Iterable

_ROOT = Path(__file__).resolve().parents[5]
_FILES = executable_inputs.inventory(_ROOT).files
_RELEASE = "tools/release_workflow"
_PACKAGE_FILE = "tools/__init__.py"
_LAZY_EXPORTS = {(_PACKAGE_FILE, f"tools.{name}") for name in (
    "_models", "review_exchange_models_coordination", "review_exchange_models_envelope", "review_exchange_publication",
    "spec_review_answer", "spec_review_request")}
_TOOLING = "tooling_root"
_WATCHED = {
    # What loads a module or runs code.
    "__import__", "exec", "eval", "exec_module", "import_module", "load_module", "module_from_spec", "run_module", "run_path",
    "spec_from_file_location", "spec_from_loader", "SourceFileLoader", "SourcelessFileLoader", "ExtensionFileLoader", "ModuleSpec",
    "find_spec", "resolve_name",
    # What locates a file from a module.
    "__file__", "__path__", "__spec__", "__cached__", "getfile", "getsourcefile", "get_data", "resources",
    # The paths the engine's modules derive from their own location, and the tooling root handed to them.
    "DEFAULT_CONFIG", "STARTER", "SIGNING_WRAPPER", "_PACKAGE_ROOT", _TOOLING,
    # The package whose attributes load modules on demand.
    "tools",
}
_DECLARED = Counter({
    # The bootstrap loads its helpers and `tools` by exact path, then one engine module named by `_ENGINES`.
    (f"{_RELEASE}/bootstrap.py", "_load", "importlib.util.spec_from_file_location(name, path)"): 1,
    (f"{_RELEASE}/bootstrap.py", "_load", "importlib.util.module_from_spec(spec)"): 1,
    (f"{_RELEASE}/bootstrap.py", "_load", "spec.loader.exec_module(module)"): 1,
    (f"{_RELEASE}/bootstrap.py", "helper", "Path(__file__).with_name(f'{name}.py')"): 1,
    (f"{_RELEASE}/bootstrap.py", "register_tools", "'tools'"): 1,
    (f"{_RELEASE}/bootstrap.py", "register_tools", "root / 'tools' / '__init__.py'"): 1,
    (f"{_RELEASE}/bootstrap.py", "load_engine", "importlib.import_module(_ENGINES[kind])"): 1,
    # The binding of the two review modules, both in the inventory, and the search for what Python would load instead.
    (f"{_RELEASE}/executable_inputs.py", "<module>", "import ModuleSpec"): 1,
    (f"{_RELEASE}/executable_inputs.py", "<module>", "import SourceFileLoader"): 1,
    (f"{_RELEASE}/executable_inputs.py", "_load", "SourceFileLoader(name, str(source))"): 1,
    (f"{_RELEASE}/executable_inputs.py", "_load", "ModuleSpec(name, loader, origin=str(source))"): 1,
    (f"{_RELEASE}/executable_inputs.py", "_load", "importlib.util.module_from_spec(spec)"): 1,
    (f"{_RELEASE}/executable_inputs.py", "_load", "loader.exec_module(module)"): 1,
    (f"{_RELEASE}/executable_inputs.py", "bind_review_modules", "root / 'tools' / f'{name}.py'"): 1,
    (f"{_RELEASE}/executable_inputs.py", "bind_review_modules", "sys.modules['tools']"): 1,
    (f"{_RELEASE}/executable_inputs.py", "bind_review_modules", "'__spec__'"): 1,
    (f"{_RELEASE}/executable_inputs.py", "alternatives", "root / 'tools' / name"): 1,
    # The lazy exports, pinned by `_LAZY_EXPORTS`.
    (_PACKAGE_FILE, "<module>", "import import_module"): 1,
    (_PACKAGE_FILE, "__getattr__", "import_module(module)"): 1,
    # Two data files, both in the inventory, and their reads.
    (f"{_RELEASE}/changelog/cliff_config.py", "<module>", "Path(__file__).with_name(PROJECT_NAME)"): 1,
    (f"{_RELEASE}/changelog/cliff_config.py", "select_and_validate", "DEFAULT_CONFIG"): 1,
    (f"{_RELEASE}/changelog/inputs.py", "<module>",
     "Path(__file__).resolve().parents[3] / 'templates' / 'changelog-fixes.template.toml'"): 1,
    (f"{_RELEASE}/changelog/inputs.py", "read_inputs", "STARTER.read_bytes()"): 1,
    (f"{_RELEASE}/changelog/fixes_command.py", "_content", "import STARTER"): 1,
    (f"{_RELEASE}/changelog/fixes_command.py", "_content", "STARTER.read_bytes()"): 1,
    # The shell wrapper Git starts for an OpenPGP signature without a console, in the inventory as a package file.
    (f"{_RELEASE}/git_objects.py", "<module>", "Path(__file__).with_name('signing_batch.sh')"): 1,
    (f"{_RELEASE}/git_objects.py", "_unattended_signing", "SIGNING_WRAPPER"): 1,
    # Where the review exchange finds its shipped `.review-exchange.ini`; the engine takes only the error class and the
    # artifact-home reader from the two modules, and neither opens that settings file.
    ("tools/review_exchange_models.py", "<module>", "Path(__file__).resolve().parents[1]"): 1,
    ("tools/review_exchange_models.py", "_default_wait_seconds", "_PACKAGE_ROOT / _SETTINGS_NAME"): 1,
    # The tooling root, which each entry point finds from its own file and hands over.
    (f"{_RELEASE}/bootstrap.py", "main", "Path(__file__).resolve().parents[2]"): 1,
    (f"{_RELEASE}/cli.py", "main", "Path(__file__).resolve().parents[2]"): 1,
    (f"{_RELEASE}/cli.py", "main", "tooling_root"): 2,
    # The download worker's bootstrap, in the inventory (two watched names in one expression), and the provisioning
    # cache, whose executables have their own trust record.
    (f"{_RELEASE}/git_cliff/download_worker.py", "worker_command", "tooling_root / 'tools' / 'release_workflow' / 'bootstrap.py'"): 2,
    (f"{_RELEASE}/git_cliff/cache.py", "root", "self.tooling_root.joinpath(*_CACHE)"): 1,
    # The maintainer's comparison harness, which no release runs: the bundle it is given and the submodule's committed `cliff.toml`.
    (f"{_RELEASE}/git_cliff/harness.py", "production_context", "Path(__file__).resolve().parents[3]"): 1,
    (f"{_RELEASE}/git_cliff/harness.py", "_cliff_toml", "self._context.tooling_root"): 1,
    (f"{_RELEASE}/git_cliff/harness.py", "_cliff_toml", "root / 'tools' / 'dev_workflow'"): 1,
    (f"{_RELEASE}/git_cliff/harness.py", "_inputs", "self._context.tooling_root"): 1,
    (f"{_RELEASE}/git_cliff/harness.py", "main", "active.tooling_root / options.bundle"): 1,
    # The checkout whose HEAD, tags and refs the minimum reads through Git; no file of it is opened.
    (f"{_RELEASE}/lifecycle/tooling_minimum.py", "__init__", "tooling_root"): 1,
    # A folder of the released project, not of the tooling.
    (f"{_RELEASE}/invocation.py", "dev_workflow", "self.project.root / 'tools' / 'dev_workflow'"): 1,
})


def _file_of(module: str, files: frozenset[str]) -> str | None:
    """Return the inventory file of a dotted module name, or None."""
    stem = module.replace(".", "/")
    return next((name for name in (f"{stem}.py", f"{stem}/__init__.py") if name in files), None)


def _local(module: str) -> bool:
    """Tell whether a dotted name is `tools` or lies below it."""
    return module.partition(".")[0] == "tools"


def _taken_from(node: ast.ImportFrom, files: frozenset[str]) -> list[str]:
    """Return the modules one `from` import loads; a name taken from a package counts when it is a submodule."""
    module = node.module or ""
    if node.level:
        return [f"<relative import {'.' * node.level}{module}>"]
    taken = [f"{module}.{alias.name}" for alias in node.names]
    if module == "tools":
        return taken
    return [module, *(name for name in taken if _file_of(name, files))] if _local(module) else []


def _imported(node: ast.AST, files: frozenset[str]) -> list[str]:
    """Return the `tools` modules one node imports, in either form of the statement."""
    if isinstance(node, ast.ImportFrom):
        return _taken_from(node, files)
    return [alias.name for alias in node.names if _local(alias.name)] if isinstance(node, ast.Import) else []


def _parents(text: str) -> dict[ast.AST, ast.AST]:
    """Parse one source and map each node to its parent, in a single walk."""
    parents: dict[ast.AST, ast.AST] = {}
    pending: list[ast.AST] = [ast.parse(text)]
    for node in pending:
        for child in ast.iter_child_nodes(node):
            parents[child] = node
            pending.append(child)
    return parents


def _outside(name: str, nodes: Iterable[ast.AST], files: frozenset[str]) -> set[tuple[str, str]]:
    """Return each (importing file, module) pair of one file that leaves the inventory."""
    return {(name, module) for node in nodes for module in _imported(node, files) if _file_of(module, files) is None}


def _named(node: ast.AST) -> str:
    """Return the name a node reads: a variable, an attribute, or a string that could be looked up as one."""
    if isinstance(node, ast.Name):
        return node.id if isinstance(node.ctx, ast.Load) else ""
    if isinstance(node, ast.Attribute):
        return node.attr
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else ""


def _grows(parent: ast.AST | None, node: ast.AST) -> bool:
    """Tell whether the parent expression derives a value from the node: a member, an item, a joined path, its call."""
    if isinstance(parent, ast.Call):
        return parent.func is node or (isinstance(parent.func, ast.Name) and parent.func.id == "Path")
    return isinstance(parent, (ast.Attribute, ast.Subscript, ast.BinOp))


def _use(node: ast.AST, parents: dict[ast.AST, ast.AST]) -> str:
    """Return the whole expression derived from a watched name; empty for a tooling root only handed to a call."""
    grown = node
    while _grows(parents.get(grown), grown):
        grown = parents[grown]
    if grown is node and _named(node) == _TOOLING and isinstance(parents.get(node), (ast.Call, ast.keyword)):
        return ""
    return ast.unparse(grown)


def _bound(node: ast.AST) -> list[str]:
    """Return the imports of one node that bind a watched name, every name of a module, or the `tools` package object."""
    if isinstance(node, ast.ImportFrom):
        return [f"import {ast.unparse(alias)}" for alias in node.names if alias.name in _WATCHED or alias.name == "*"]
    if isinstance(node, ast.Import):
        return [f"import {ast.unparse(alias)}" for alias in node.names
                if _local(alias.name) and (alias.asname is None or alias.name == "tools")]
    return []


def _scope(node: ast.AST, parents: dict[ast.AST, ast.AST]) -> str:
    """Return the name of the enclosing function."""
    above = parents.get(node)
    while above is not None and not isinstance(above, (ast.FunctionDef, ast.AsyncFunctionDef)):
        above = parents.get(above)
    return "<module>" if above is None else above.name


def _sites(name: str, parents: dict[ast.AST, ast.AST]) -> Counter[tuple[str, str, str]]:
    """Count each use of a watched name in a file, by enclosing function and by the whole expression it takes part in."""
    found: Counter[tuple[str, str, str]] = Counter()
    for node in parents:
        uses = [_use(node, parents)] if _named(node) in _WATCHED else _bound(node)
        found.update((name, _scope(node, parents), use) for use in uses if use)
    return found


def _undeclared(name: str, text: str) -> set[tuple[str, ...]]:
    """Check one source as the input `name`: what it loads outside the inventory, and each use that is new, changed or gone."""
    parents = _parents(text)
    expected = Counter({site: count for site, count in _DECLARED.items() if site[0] == name})
    sites = _sites(name, parents)
    outside = _outside(name, parents, _FILES) ^ {pair for pair in _LAZY_EXPORTS if pair[0] == name}
    return {pair[1:] for pair in outside} | {site[1:] for site in (*(sites - expected), *(expected - sites))}


def _source(name: str) -> str:
    """Read one input of this checkout."""
    return (_ROOT / name).read_text(encoding="utf-8-sig")


@pytest.mark.parametrize("name", sorted(name for name in _FILES if name.endswith(".py")))
def test_every_input_loads_only_inventory_files(name: str) -> None:
    """One file at a time: its imports stay in the inventory, and its other uses are the declared ones, no more and no fewer."""
    assert _undeclared(name, _source(name)) == set()


@pytest.mark.parametrize(("name", "added", "found"), [
    ("artifacts.py", "from importlib import import_module as load\nload('tools.groundhog')\n",
     {("<module>", "import import_module as load")}),
    ("artifacts.py", "import importlib\nload = importlib.import_module\n", {("<module>", "importlib.import_module")}),
    ("artifacts.py", "import importlib\ngetattr(importlib, 'import_module')('tools.groundhog')\n", {("<module>", "'import_module'")}),
    ("artifacts.py", "from runpy import *\n", {("<module>", "import *")}),
    ("artifacts.py", "import tools\ntools.FileAnalysis\n", {("<module>", "import tools"), ("<module>", "tools.FileAnalysis")}),
    ("artifacts.py", "import tools as package\npackage.FileAnalysis\n", {("<module>", "import tools as package")}),
    ("artifacts.py", "import tools.release_workflow.paths\ntools.FileAnalysis\n",
     {("<module>", "import tools.release_workflow.paths"), ("<module>", "tools.FileAnalysis")}),
    ("artifacts.py", "import sys\nsys.modules['tools'].FileAnalysis\n", {("<module>", "sys.modules['tools'].FileAnalysis")}),
    ("artifacts.py", "from tools import FileAnalysis\n", {("tools.FileAnalysis",)}),
    ("changelog/inputs.py", "STARTER.with_name('other.toml').read_bytes()\n",
     {("<module>", "STARTER.with_name('other.toml').read_bytes()")}),
    ("changelog/inputs.py", "source = STARTER\nsource.with_name('other.toml').read_bytes()\n", {("<module>", "STARTER")}),
    ("changelog/planning.py", "from tools.release_workflow.changelog.inputs import STARTER as source\n",
     {("<module>", "import STARTER as source")}),
    ("changelog/render.py", "def _late(tooling_root: Path) -> bytes:\n    return (tooling_root / 'other.toml').read_bytes()\n",
     {("_late", "(tooling_root / 'other.toml').read_bytes()")}),
])
def test_an_input_that_grows_is_refused(name: str, added: str, found: set[tuple[str, ...]]) -> None:
    """A copy of a real input with one more dependency fails the check it passes today, on that dependency only."""
    path = f"{_RELEASE}/{name}"
    assert _undeclared(path, f"{_source(path)}\n{added}") == found


def test_a_changed_use_is_refused() -> None:
    """A declared read turned into another one in place keeps the number of uses, and is still refused with the missing one."""
    path = f"{_RELEASE}/changelog/inputs.py"
    source = _source(path)
    assert source.count("STARTER.read_bytes()") == 1
    changed = source.replace("STARTER.read_bytes()", "STARTER.with_name('other.toml').read_bytes()")
    assert _undeclared(path, changed) == {("read_inputs", "STARTER.with_name('other.toml').read_bytes()"),
                                          ("read_inputs", "STARTER.read_bytes()")}


def test_the_declared_sites_name_inventory_files() -> None:
    """Every declared site, engine entry and `__file__`-based data file is in the inventory, and every input exists in this checkout."""
    assert {name for name, _function, _expression in _DECLARED} <= _FILES
    engines = {str(value) for value in vars(bootstrap)["_ENGINES"].values()}
    assert {module for module in engines if _file_of(module, _FILES) is None} == set()
    assert {path.relative_to(_ROOT).as_posix() for path in (cliff_config.DEFAULT_CONFIG, inputs.STARTER, git_objects.SIGNING_WRAPPER)} <= _FILES
    assert [name for name in _FILES if not (_ROOT / name).is_file()] == []


@pytest.mark.parametrize(("line", "module"), [
    ("from tools import groundhog\n", "tools.groundhog"),
    ("def late() -> None:\n    from tools.groundhog import cli\n", "tools.groundhog"),
    ("if TYPE_CHECKING:\n    import tools.groundhog.cli\n", "tools.groundhog.cli"),
    ("from . import markers\n", "<relative import .>"),
])
def test_an_undeclared_import_fails_the_check(line: str, module: str, tmp_path: Path) -> None:
    """A seeded import outside the inventory is found at module level, in a function and under `TYPE_CHECKING`."""
    seeded = tmp_path / _RELEASE / "seeded.py"
    seeded.parent.mkdir(parents=True)
    seeded.write_text(line, encoding="utf-8")
    files = executable_inputs.inventory(tmp_path).files
    name = f"{_RELEASE}/seeded.py"
    assert name in files
    assert _outside(name, _parents(seeded.read_text(encoding="utf-8")), files) == {(name, module)}


# eof
