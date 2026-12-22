"""Isolated stdlib bootstrap: validate the runtime before importing tools.

Helpers are loaded by exact sibling paths under private module names. Capture
cwd and authenticate the reserved entry prefix before readiness or dispatch.
Only a successful gate exposes the selected checkout to the release engine,
and only its `tools` package: since Step 1 of v0.14.0 build-release-lifecycle,
`register_tools` loads that package from its exact file, whose directory is its
only search location, and the import path stays as Python made it. A file at
the tooling root named like a standard module never loads. `load_engine` then
binds the two shared review modules from their exact files, through the
`executable_inputs` helper, before the engine module is imported; the download
worker uses neither and skips that binding.
Early diagnostics use UTF-8/LF; interruption remains an execution failure.
The engine's public statuses are 0, 1, 2 and 3 (an incomplete restoration,
since Step 1 of v0.14.0 version-sources); any other value becomes 1.

Step 4 of v0.14.0 git-cliff-provisioning adds the internal `git-cliff-worker`
entry kind (plan decision Q15). It passes the same readiness gate, then
`_ENGINES` loads the download worker instead of the command dispatcher, and
`_UNNORMALIZED_KINDS` returns the worker's own status (0, 75 or 65)
unchanged. Both tables are module level, so `main` keeps its single status
set, which the release kinds still apply.

Step 8 adds the `gcliff-batch` kind: after the same gate, `_ENGINES` loads the
gcliff launcher, which receives the git-cliff arguments with the original
cwd, the tooling root and the verified identity, and `_UNNORMALIZED_KINDS`
returns its status unchanged, git-cliff's own or 69. `_FAILURE_STATUS` gives,
by kind, the status of a readiness or invocation failure and of an execution
failure before the selected module returns: 69 and 69 for `gcliff-batch`,
since git-cliff never started, 2 and 1 for every other kind.

Since code review round 1 of Step 8, `requested_kind` reads the kind a
well-formed prefix requests before any fallible step, so a valid gcliff call
whose cwd capture or stream setup fails also returns 69, as does a reserved
`--entry-kind` repeated in its arguments; a malformed prefix keeps the release
statuses.
"""

from __future__ import annotations

import importlib
import importlib.metadata
import importlib.util
import io
import os
import platform
import struct
import sys
from pathlib import Path
from typing import TYPE_CHECKING, Protocol, cast

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping
    from types import ModuleType

_X64_POINTER_BYTES = 8
_ENTRY_PREFIX_LENGTH = 3
_GCLIFF = "gcliff-batch"
_WORKER = "git-cliff-worker"
_ENGINES = {
    "explicit-batch": "tools.release_workflow.cli",
    "alias-batch": "tools.release_workflow.cli",
    "explicit-native": "tools.release_workflow.cli",
    _WORKER: "tools.release_workflow.git_cliff.download_worker",
    _GCLIFF: "tools.release_workflow.git_cliff.launcher",
}
_UNNORMALIZED_KINDS = frozenset((_WORKER, _GCLIFF))
# By entry kind: the status of a readiness or invocation failure, then of an execution failure, before the module returns.
_GCLIFF_UNAVAILABLE = 69
_FAILURE_STATUS: dict[str | None, tuple[int, int]] = {_GCLIFF: (_GCLIFF_UNAVAILABLE, _GCLIFF_UNAVAILABLE)}
_RELEASE_FAILURE = (2, 1)


class InvocationError(ValueError):
    """Reserved entry syntax errors require caller repair, not environment setup."""


class Identity(Protocol):
    """Verified private identity whose data the CLI normalizes to its public type."""

    @property
    def root(self) -> Path:
        """Return the verified tooling checkout without reloading its record."""
        ...

    @property
    def environment(self) -> str:
        """Return the verified environment relative to the tooling checkout."""
        ...

    def verify(self, executable: Path, prefix: Path) -> None:
        """Validate measured runtime paths."""
        ...


class IdentityFactory(Protocol):
    """Typed loader boundary without importing the package module twin."""

    def load(self, root: Path) -> Identity:
        """Load the setup-owned designation."""
        ...


class RuntimeModule(Protocol):
    """Minimum interface needed from the standalone identity helper."""

    RuntimeIdentity: IdentityFactory


class MarkersModule(Protocol):
    """Closed marker and version interfaces loaded before tools."""

    def evaluate(self, text: str, environment: Mapping[str, str]) -> bool:
        """Evaluate a supported marker."""
        ...

    def satisfies(self, version: str, specifier: str) -> bool:
        """Check supported interpreter clauses."""
        ...


class ReadinessModule(Protocol):
    """Explicitly wired helper interface using only standard data types."""

    def validate(self, root: Path, environment: Mapping[str, str], installed: Callable[[str], str],
                 marker: Callable[[str, Mapping[str, str]], bool],
                 satisfies: Callable[[str, str], bool]) -> tuple[str, ...]:
        """Validate the release dependency closure."""
        ...


class InputsModule(Protocol):
    """The binding of the shared review modules, loaded before `tools` is searched."""

    def bind_review_modules(self, root: Path) -> None:
        """Load both modules from their exact files."""
        ...


class Engine(Protocol):
    """The post-gate CLI receives original arguments and structural identity data."""

    def main(self, argv: list[str], *, entry_kind: str, original_cwd: Path, tooling_root: Path, runtime: Identity) -> int:
        """Run a release command."""
        ...


class Worker(Protocol):
    """An internal worker receives only its own arguments and returns its own status."""

    def main(self, arguments: list[str]) -> int:
        """Run one worker attempt."""
        ...


class Launcher(Protocol):
    """The gcliff launcher receives git-cliff's arguments and the bootstrap facts, and returns git-cliff's status or 69."""

    def main(self, arguments: list[str], *, original_cwd: Path, tooling_root: Path, runtime: Identity) -> int:
        """Run git-cliff once."""
        ...


def _load(name: str, path: Path) -> ModuleType:
    """Load one exact file as the module `name`, without a search; a failed load leaves no registration."""
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        msg = f"Cannot load release module: {path}"
        raise ImportError(msg)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        del sys.modules[name]
        raise
    return module


def helper(name: str) -> ModuleType:
    """Load one exact sibling without changing the import search path."""
    sys.dont_write_bytecode = True
    return _load(f"_release_bootstrap_{name}", Path(__file__).with_name(f"{name}.py"))


def register_tools(root: Path) -> None:
    """Register the `tools` package of the checkout; its own directory is where its submodules are searched."""
    _load("tools", root / "tools" / "__init__.py")


def load_engine(root: Path, kind: str) -> ModuleType:
    """Expose only the `tools` package, bind the review modules a release or gcliff run can reach, then import the engine."""
    register_tools(root)
    if kind != _WORKER:
        cast("InputsModule", helper("executable_inputs")).bind_review_modules(root)
    return importlib.import_module(_ENGINES[kind])


def environment() -> dict[str, str]:
    """Measure the supported Windows x64 interpreter and marker variables."""
    machine = platform.machine()
    if sys.platform != "win32" or machine.lower() not in {"amd64", "x86_64"} or struct.calcsize("P") != _X64_POINTER_BYTES:
        msg = "Release tooling requires Windows x64"
        raise ValueError(msg)
    return {
        "sys_platform": sys.platform, "os_name": os.name,
        "platform_system": platform.system(), "platform_machine": machine,
        "implementation_name": sys.implementation.name,
        "python_version": f"{sys.version_info.major}.{sys.version_info.minor}",
        "python_full_version": platform.python_version(),
    }


def check(root: Path) -> Identity:
    """Finish pre-import checks and retain the identity verified by this gate."""
    runtime = cast("RuntimeModule", helper("runtime_identity"))
    identity = runtime.RuntimeIdentity.load(root)
    identity.verify(Path(sys.executable), Path(sys.prefix))
    measured = environment()
    markers = cast("MarkersModule", helper("markers"))
    readiness = cast("ReadinessModule", helper("readiness"))
    readiness.validate(root, measured, importlib.metadata.version, markers.evaluate, markers.satisfies)
    return identity


def requested_kind(arguments: list[str]) -> str | None:
    """Name the entry kind a well-formed prefix requests, without checking the user arguments; None otherwise."""
    if (len(arguments) < _ENTRY_PREFIX_LENGTH or arguments[0] != "--entry-kind"
            or arguments[1] not in _ENGINES or arguments[2] != "--"):
        return None
    return arguments[1]


def entry(arguments: list[str]) -> tuple[str, list[str]]:
    """Require exactly one trusted prefix, outside the original user arguments."""
    kind = requested_kind(arguments)
    if kind is None:
        msg = "Expected --entry-kind explicit-batch|alias-batch|explicit-native -- <arguments>"
        raise InvocationError(msg)
    supplied = arguments[3:]
    if any(argument == "--entry-kind" or argument.startswith("--entry-kind=") for argument in supplied):
        msg = "Duplicate reserved --entry-kind is forbidden in user arguments"
        raise InvocationError(msg)
    return kind, supplied


def configure_streams() -> None:
    """Use deterministic diagnostics before checking readiness or dispatching."""
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace", newline="\n")


def main(argv: list[str] | None = None) -> int:
    """Capture cwd first, then gate imports and normalize outer-boundary failure.

    The requested kind is read before the cwd capture, so its failure statuses apply from the first fallible step.
    """
    supplied = sys.argv[1:] if argv is None else argv
    kind = requested_kind(supplied)
    try:
        original_cwd = Path.cwd()
        configure_streams()
        kind, arguments = entry(supplied)
        root = Path(__file__).resolve().parents[2]
        identity = check(root)
        module = load_engine(root, kind)
    except InvocationError as exc:
        sys.stderr.write(f"Release invocation failed: {exc}\n")
        return _FAILURE_STATUS.get(kind, _RELEASE_FAILURE)[0]
    except (OSError, ValueError, ImportError, RuntimeError) as exc:
        sys.stderr.write(f"Release readiness failed: {exc}. Run this checkout's setup to repair it.\n")
        return _FAILURE_STATUS.get(kind, _RELEASE_FAILURE)[0]
    except (Exception, KeyboardInterrupt) as exc:  # noqa: BLE001 - pre-import process boundary
        return _execution_failure(exc, kind)
    try:
        if kind in _UNNORMALIZED_KINDS:
            return _unnormalized(kind, module, arguments, (original_cwd, root, identity))
        status = cast("Engine", module).main(arguments, entry_kind=kind, original_cwd=original_cwd, tooling_root=root, runtime=identity)
    except (Exception, KeyboardInterrupt) as exc:  # noqa: BLE001 - final process boundary
        return _execution_failure(exc, kind)
    return status if status in {0, 1, 2, 3} else _normalized(status)


def _unnormalized(kind: str, module: ModuleType, arguments: list[str], facts: tuple[Path, Path, Identity]) -> int:
    """Run the worker with its own arguments, or the gcliff launcher with the bootstrap facts, keeping their status."""
    if kind == _GCLIFF:
        original_cwd, root, identity = facts
        return cast("Launcher", module).main(arguments, original_cwd=original_cwd, tooling_root=root, runtime=identity)
    return cast("Worker", module).main(arguments)


def _execution_failure(exc: BaseException, kind: str | None) -> int:
    """Diagnose an interruption or an unexpected error and return the execution failure status of the kind."""
    detail = "interrupted" if isinstance(exc, KeyboardInterrupt) else str(exc)
    sys.stderr.write(f"Release execution failed: {detail}\n")
    return _FAILURE_STATUS.get(kind, _RELEASE_FAILURE)[1]


def _normalized(status: int) -> int:
    """Diagnose a release status outside the public set and return 1."""
    sys.stderr.write(f"Release operation exited with native status {status}; returning 1.\n")
    return 1


if __name__ == "__main__":  # pragma: no cover - thin launcher boundary
    raise SystemExit(main())


# eof
