"""The closed set of files Python loads for the release engine, and the exact binding of its two outside modules.

Step 1 of v0.14.0 build-release-lifecycle (design decisions Q15 and Q29).
`inventory` names every executable input of a tooling checkout: the whole
`tools/release_workflow` package with its data files, the `tools` package file
above it, the two shared review modules the artifact adapter imports, both
release launchers and the starter configuration of the changelog rules. A test
derives the engine's imports and data files from the sources and fails when one
leaves this set.

`bind_review_modules` loads the two review modules from their exact source
files before any engine code runs, so a later `import` reuses them and never
searches. A missing source is refused before either module runs, with no
fallback to bytecode. `alternatives` names what Python would have loaded in
their place; the binding ignores such a file, and a release refuses it.
Step 4 adds `is_executable_input`, the same set as a rule on a path, which also
covers a file that is gone.

This module imports the standard library only: the bootstrap loads it by exact
path, before `tools` can be trusted.
"""

from __future__ import annotations

import importlib.util
import os
import sys
from dataclasses import dataclass
from importlib.machinery import (
    BYTECODE_SUFFIXES,
    EXTENSION_SUFFIXES,
    SOURCE_SUFFIXES,
    ModuleSpec,
    SourceFileLoader,
)
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from types import ModuleType

_PACKAGE = "tools/release_workflow"
# In dependency order: the second imports the first.
_REVIEW_MODULES = ("review_exchange_models", "review_artifact_configuration")
_FIXED = frozenset((
    "tools/__init__.py", *(f"tools/{name}.py" for name in _REVIEW_MODULES),
    "bin/release_workflow.bat", "bin/release_alias.bat", "templates/changelog-fixes.template.toml",
))
_CACHE = "__pycache__"


@dataclass(frozen=True)
class ExecutableInputs:
    """The executable inputs of one tooling checkout, as paths relative to its root with forward slashes."""

    root: Path
    files: frozenset[str]


def _unreadable(error: OSError) -> None:
    """Refuse a directory that cannot be listed, which `os.walk` would skip."""
    raise error


def inventory(root: Path) -> ExecutableInputs:
    """Name every executable input of `root`, present or not for the files outside the package.

    The walk covers the engine's package only and leaves out bytecode caches.
    It does not enter a linked directory, so the link is listed by its own name.
    """
    found: list[str] = []
    for directory, folders, names in os.walk(root / _PACKAGE, onerror=_unreadable):
        here = Path(directory)
        linked = {name for name in folders if (here / name).is_symlink() or (here / name).is_junction()}
        folders[:] = [name for name in folders if name != _CACHE and name not in linked]
        prefix = here.relative_to(root).as_posix()
        found.extend(f"{prefix}/{name}" for name in (*names, *linked))
    return ExecutableInputs(root, _FIXED.union(found))


def is_executable_input(path: str) -> bool:
    """Tell whether a path relative to the root belongs to the set, whether or not the file exists."""
    return path in _FIXED or (path.startswith(f"{_PACKAGE}/") and _CACHE not in path.split("/"))


def _load(name: str, source: Path) -> ModuleType:
    """Run one exact source file as the module `name`; a failed load leaves no registration."""
    loader = SourceFileLoader(name, str(source))
    spec = ModuleSpec(name, loader, origin=str(source))
    spec.has_location = True
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        loader.exec_module(module)
    except BaseException:
        del sys.modules[name]
        raise
    return module


def bind_review_modules(root: Path) -> None:
    """Bind both shared review modules to their exact sources under `root`, on the registered `tools` package.

    Raises:
        ImportError: a source is missing, in which case neither module ran, or
            a later import would not return the module of the expected file.
    """
    sources = {name: root / "tools" / f"{name}.py" for name in _REVIEW_MODULES}
    for source in sources.values():
        if not source.is_file():
            msg = f"Missing release module source: {source}"
            raise ImportError(msg)
    package = sys.modules["tools"]
    for name, source in sources.items():
        setattr(package, name, _load(f"tools.{name}", source))
    for name, source in sources.items():
        origin = getattr(getattr(sys.modules.get(f"tools.{name}"), "__spec__", None), "origin", None)
        if origin != str(source):
            msg = f"Release module tools.{name} has an unexpected origin: {origin}, not {source}"
            raise ImportError(msg)


def alternatives(root: Path) -> tuple[Path, ...]:
    """Return the package directories and extension modules Python would resolve before either review source."""
    initializers = [f"__init__{suffix}" for suffix in (*EXTENSION_SUFFIXES, *SOURCE_SUFFIXES, *BYTECODE_SUFFIXES)]
    found: list[Path] = []
    for name in _REVIEW_MODULES:
        package = root / "tools" / name
        if any((package / initializer).is_file() for initializer in initializers):
            found.append(package)
        found.extend(path for path in (package.with_name(f"{name}{suffix}") for suffix in EXTENSION_SUFFIXES) if path.is_file())
    return tuple(found)


# eof
