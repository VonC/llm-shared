"""Package imports preserve public identities without unrelated startup work.

Step 7 of v0.14.0 build-release-lifecycle checks each module of the release
engine for its own imports, instead of loading the whole engine again.
"""

from __future__ import annotations

import builtins
import sys
from importlib import import_module
from importlib.util import find_spec, module_from_spec
from pkgutil import walk_packages
from typing import TYPE_CHECKING

import pytest

import tools
from tools.release_workflow import cli

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

_ENGINE = "tools.release_workflow"
_MODULES = tuple(sorted(found.name for found in walk_packages(import_module(_ENGINE).__path__, f"{_ENGINE}.")))


def _requested(name: str, monkeypatch: pytest.MonkeyPatch) -> set[str]:
    """Execute one module again, apart from the loaded one, and return each module or attribute it imports."""
    requested: set[str] = set()
    genuine = builtins.__import__

    def record(target: str, scope: Mapping[str, object] | None = None, local: Mapping[str, object] | None = None,
               fromlist: Sequence[str] | None = (), level: int = 0) -> object:
        """Note what the module itself asks for, then import it."""
        if scope is not None and scope.get("__name__") == name:
            requested.update({target, *(f"{target}.{item}" for item in fromlist or ())})
        return genuine(target, scope, local, fromlist, level)

    spec = find_spec(name)
    assert spec is not None
    assert spec.loader is not None
    module = module_from_spec(spec)
    with monkeypatch.context() as patched:
        patched.setitem(sys.modules, name, module)
        patched.setattr(builtins, "__import__", record)
        spec.loader.exec_module(module)
    return requested


def test_the_release_cli_is_among_the_checked_modules() -> None:
    """The list comes from the files of the package, its subpackages included."""
    assert {cli.__name__, f"{_ENGINE}.lifecycle.recover", f"{_ENGINE}.changelog.commands"} <= set(_MODULES)


def test_an_import_of_another_tool_is_seen(monkeypatch: pytest.MonkeyPatch) -> None:
    """The same reading finds the review modules a review tool imports."""
    assert any(found.startswith("tools.review_exchange") for found in _requested("tools.review_exchange_cli_result", monkeypatch))


@pytest.mark.parametrize("name", _MODULES)
def test_a_release_module_imports_no_unrelated_tool(name: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """No module of the engine imports another tool, so no command loads the review or Markdown graph.

    Loading the whole engine again to see its graph took longer with each new
    command. Each module is checked for what it asks for itself instead.
    """
    requested = _requested(name, monkeypatch)
    unrelated = {found for found in requested if found.startswith("tools.") and not found.startswith(_ENGINE)}
    assert unrelated == set()


@pytest.mark.parametrize("name", tools.__all__)
def test_public_exports_retain_original_identity(name: str) -> None:
    """Every declared export resolves to its defining object and remains cached."""
    resolved = tools.__getattr__(name)
    module = "tools._models" if name == "project_name" else resolved.__module__
    assert resolved is getattr(import_module(module), name)
    assert getattr(tools, name) is resolved
    assert tools.__getattr__(name) is resolved


def test_unknown_attribute_and_submodule_import() -> None:
    """Missing attributes still fail while Python can import a real submodule."""
    with pytest.raises(AttributeError, match="has no attribute 'missing_export'"):
        tools.__getattr__("missing_export")
    from tools import release_workflow  # noqa: PLC0415 - exercise from-package fallback

    assert release_workflow is import_module("tools.release_workflow")


# eof
