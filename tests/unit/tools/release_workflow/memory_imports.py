"""Let Python's own import system read the scenario files, and restore what a bootstrap run registers.

Step 1 of v0.14.0 build-release-lifecycle. Scratch trees live in memory
(`tests/memory_filesystem.py`), but the frozen import system calls the native
file functions directly, so it would never see a file written there: a test of
a shadowing module would pass for lack of a shadow. `memory_imports` gives that
system the routed `os` and `io` functions instead. The real path finder, source
loader and bytecode rules stay in charge, and a path outside the scratch tree
still reaches the disk.

`import_state` restores the `tools` package and the modules bound to it, which
each bootstrap run replaces, with the private bootstrap helpers.
"""

from __future__ import annotations

import importlib.util
import io
import marshal
import os
import sys
from contextlib import contextmanager
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Callable, Generator
    from pathlib import Path

    import pytest

_BOUND = ("tools", "tools.review_exchange_models", "tools.review_artifact_configuration")
_PYC_HEADER = bytes(12)


class _Routed:
    """A native module whose named functions go to the routed ones; everything else is unchanged."""

    def __init__(self, native: Any, **functions: Callable[..., Any]) -> None:  # noqa: ANN401 - a module seen as an attribute table
        """Keep the native module and the replaced functions."""
        self._native = native
        self.__dict__.update(functions)

    def __getattr__(self, name: str) -> Any:  # noqa: ANN401 - the native attribute, whatever its type
        """Return the native attribute of every function that is not routed."""
        return getattr(self._native, name)


def _open_bytes(path: str, _mode: str = "r") -> io.BufferedIOBase:
    """Open a source or bytecode file for reading through the routed `open`."""
    return io.open(path, "rb")  # noqa: PTH123, SIM115, UP020 - the routed function, closed by the import system


def memory_imports(patch: pytest.MonkeyPatch) -> None:
    """Route the import system's file reads to the scenario storage until `patch` is undone; it caches no finder for later."""
    external: Any = sys.modules["_frozen_importlib_external"]
    patch.setattr(external, "_os", _Routed(external._os, stat=os.stat, listdir=os.listdir))  # noqa: SLF001 - the boundary under simulation
    patch.setattr(external, "_io", _Routed(external._io, open_code=_open_bytes, FileIO=_open_bytes))  # noqa: SLF001 - same boundary
    patch.setattr(sys, "path_importer_cache", dict(sys.path_importer_cache))


def sourceless(path: Path) -> Path:
    """Replace a source file by the bytecode file Python would load without it."""
    code = compile(path.read_text(encoding="utf-8"), str(path), "exec")
    compiled = path.with_suffix(".pyc")
    compiled.write_bytes(importlib.util.MAGIC_NUMBER + _PYC_HEADER + marshal.dumps(code))
    path.unlink()
    return compiled


def _run_scoped(name: str) -> bool:
    """Name the modules one bootstrap run registers or replaces."""
    return name in _BOUND or name.startswith("_release_bootstrap_")


@contextmanager
def import_state(selected: Callable[[str], bool] = _run_scoped) -> Generator[dict[str, Any]]:
    """Restore the bytecode setting and the selected modules on exit; the yielded mapping holds the saved modules."""
    bytecode = sys.dont_write_bytecode
    saved: dict[str, Any] = {name: module for name, module in sys.modules.items() if selected(name)}
    try:
        yield saved
    finally:
        sys.dont_write_bytecode = bytecode
        for name in [name for name in sys.modules if selected(name)]:
            del sys.modules[name]
        sys.modules.update(saved)


# eof
