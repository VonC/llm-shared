"""Detect and parse test runner specifications for pytest and non-pytest projects.

Pytest remains the zero-config default whenever pytest markers exist or tests
inject ``pytest_project``. Non-pytest runners (Jest, Vitest, Flutter) resolve
either from an explicit ``.ghog-runner`` INI file at the project root or by
auto-detecting standard config files in the root or ``backend`` subfolder.
"""

from __future__ import annotations

import configparser
import shlex
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import TYPE_CHECKING, Final

from tools.groundhog import group_patterns, runner

if TYPE_CHECKING:
    from collections.abc import Callable

RUNNER_FILE: Final = ".ghog-runner"
_SECTION: Final = "runner"
_JEST_CONFIGS: Final = (
    "jest.config.js",
    "jest.config.cjs",
    "jest.config.mjs",
    "jest.config.ts",
    "jest.config.json",
)
_VITEST_CONFIGS: Final = (
    "vitest.config.ts",
    "vitest.config.mts",
    "vitest.config.js",
    "vitest.config.mjs",
)
_KNOWN_WORKDIRS: Final = (".", "backend")


class RunnerKind(StrEnum):
    """Supported test runner adapters."""

    PYTEST = "pytest"
    JEST = "jest"
    VITEST = "vitest"
    FLUTTER = "flutter"


@dataclass(frozen=True)
class RunnerSpec:
    """Resolved runner metadata controlling discovery, execution and coverage."""

    kind: RunnerKind
    workdir: str = "."
    source_extensions: tuple[str, ...] = (".py",)
    test_patterns: tuple[str, ...] = ()
    source_patterns: tuple[str, ...] = ()
    omit_patterns: tuple[str, ...] = ()
    coverage_gate: float | None = None
    check_command: tuple[str, ...] = ()

    def workdir_path(self, root: Path) -> Path:
        """Return the resolved runner working directory inside ``root``."""
        return root if self.workdir == "." else root / self.workdir


def _prefix(workdir: str, pattern: str) -> str:
    """Anchor a workdir-relative glob pattern to the repository root."""
    if workdir == ".":
        return pattern
    return f"{workdir}/{pattern}"


def default_spec(kind: RunnerKind, workdir: str = ".") -> RunnerSpec:
    """Return the built-in extensions and discovery rules for ``kind``."""
    if kind is RunnerKind.PYTEST:
        return RunnerSpec(kind=RunnerKind.PYTEST, workdir=workdir)
    if kind is RunnerKind.JEST:
        return RunnerSpec(
            kind=RunnerKind.JEST,
            workdir=workdir,
            source_extensions=(".ts", ".tsx", ".js", ".jsx", ".mts", ".mjs", ".cjs"),
            test_patterns=(
                _prefix(workdir, "tests/**/*.test.*"),
                _prefix(workdir, "tests/**/*.spec.*"),
                _prefix(workdir, "**/*.test.*"),
                _prefix(workdir, "**/*.spec.*"),
            ),
            source_patterns=(_prefix(workdir, "src/**"),),
            omit_patterns=("**/*.d.ts", "**/types/**"),
        )
    if kind is RunnerKind.VITEST:
        return RunnerSpec(
            kind=RunnerKind.VITEST,
            workdir=workdir,
            source_extensions=(".ts", ".tsx", ".js", ".jsx", ".mts", ".mjs"),
            test_patterns=(
                _prefix(workdir, "tests/**/*.test.*"),
                _prefix(workdir, "tests/**/*.spec.*"),
                "!tests/e2e/**",
                f"!{_prefix(workdir, 'tests/e2e/**')}",
            ),
            source_patterns=(_prefix(workdir, "src/**"),),
            omit_patterns=("**/*.d.ts", "**/types/**"),
        )
    return RunnerSpec(
        kind=RunnerKind.FLUTTER,
        workdir=workdir,
        source_extensions=(".dart",),
        test_patterns=(_prefix(workdir, "test/**/*_test.dart"),),
        source_patterns=(_prefix(workdir, "lib/**"),),
        omit_patterns=("**/*.g.dart", "**/*.freezed.dart", "**/l10n/generated/**", "**/*app_localizations*"),
    )


def _detect_config(root: Path, filenames: tuple[str, ...]) -> str | None:
    """Return the first workdir containing one of ``filenames``, or ``None``."""
    for candidate in _KNOWN_WORKDIRS:
        base = root if candidate == "." else root / candidate
        if any((base / name).is_file() for name in filenames):
            return candidate
    return None


def _is_flutter_root(root: Path) -> bool:
    """Return True when ``pubspec.yaml`` declares a Flutter dependency."""
    pubspec = root / "pubspec.yaml"
    if not pubspec.is_file():
        return False
    text = pubspec.read_text(encoding="utf-8", errors="replace")
    return "flutter" in text


def detect_non_pytest_runner(root: Path) -> RunnerSpec | None:
    """Detect a non-pytest runner from ``.ghog-runner`` or standard configs."""
    marker = root / RUNNER_FILE
    if marker.is_file():
        spec = _read_runner_file(marker)
        return None if spec.kind is RunnerKind.PYTEST else spec
    vitest_dir = _detect_config(root, _VITEST_CONFIGS)
    if vitest_dir is not None:
        return default_spec(RunnerKind.VITEST, vitest_dir)
    jest_dir = _detect_config(root, _JEST_CONFIGS)
    if jest_dir is not None:
        return default_spec(RunnerKind.JEST, jest_dir)
    if _is_flutter_root(root):
        return default_spec(RunnerKind.FLUTTER, ".")
    return None


def read_runner_spec(root: Path, pytest_probe: Callable[[Path], bool] | None = None) -> RunnerSpec | None:
    """Resolve the active runner specification, honoring explicit ``.ghog-runner``."""
    marker = root / RUNNER_FILE
    if marker.is_file():
        return _read_runner_file(marker)
    if runner.is_pytest_project(root):
        return default_spec(RunnerKind.PYTEST, ".")
    detected = detect_non_pytest_runner(root)
    if detected is not None:
        return detected
    if pytest_probe is not None and pytest_probe(root):
        return default_spec(RunnerKind.PYTEST, ".")
    return None


def try_read_runner_spec(root: Path) -> RunnerSpec | None:
    """Best-effort runner resolution for snapshot walks before strict validation."""
    try:
        return read_runner_spec(root)
    except ValueError:
        return None


def _read_runner_file(path: Path) -> RunnerSpec:
    """Parse and validate ``.ghog-runner`` strictly."""
    parser = configparser.ConfigParser(interpolation=None)
    try:
        text = path.read_text(encoding="utf-8")
        parser.read_string(text)
    except (OSError, ValueError, configparser.Error) as error:
        message = f"malformed {RUNNER_FILE}: {error}"
        raise ValueError(message) from error
    if not parser.has_section(_SECTION):
        message = f"malformed {RUNNER_FILE}: missing [{_SECTION}] section"
        raise ValueError(message)
    raw_kind = parser.get(_SECTION, "kind", fallback="").strip().lower()
    try:
        kind = RunnerKind(raw_kind)
    except ValueError as error:
        message = f"invalid runner kind in {RUNNER_FILE}: {raw_kind!r}"
        raise ValueError(message) from error
    workdir = _clean_workdir(parser.get(_SECTION, "workdir", fallback=".").strip())
    base = default_spec(kind, workdir)
    return RunnerSpec(
        kind=kind,
        workdir=workdir,
        source_extensions=base.source_extensions,
        test_patterns=_patterns_or(parser, "test_patterns", base.test_patterns),
        source_patterns=_patterns_or(parser, "source_patterns", base.source_patterns),
        omit_patterns=_patterns_or(parser, "omit_patterns", base.omit_patterns),
        coverage_gate=_parse_gate(parser.get(_SECTION, "coverage_gate", fallback="").strip()),
        check_command=_parse_command(parser.get(_SECTION, "check_command", fallback="").strip()),
    )


def _clean_workdir(raw: str) -> str:
    """Normalize workdir and reject escaping paths."""
    normalized = raw.replace("\\", "/").strip("/") or "."
    parts = Path(normalized).parts
    if Path(normalized).is_absolute() or ".." in parts:
        message = f"invalid runner workdir in {RUNNER_FILE}: {raw!r}"
        raise ValueError(message)
    return normalized


def _patterns_or(
    parser: configparser.ConfigParser,
    option: str,
    default: tuple[str, ...],
) -> tuple[str, ...]:
    """Read multiline pattern overrides when declared, else keep defaults."""
    if not parser.has_option(_SECTION, option):
        return default
    return group_patterns.normalized_patterns(parser.get(_SECTION, option).splitlines())


def _parse_gate(raw: str) -> float | None:
    """Parse an optional numeric coverage threshold."""
    if not raw:
        return None
    try:
        value = float(raw)
    except ValueError as error:
        message = f"invalid coverage_gate in {RUNNER_FILE}: {raw!r}"
        raise ValueError(message) from error
    if not 0.0 <= value <= 100.0:  # noqa: PLR2004
        message = f"invalid coverage_gate in {RUNNER_FILE}: {raw!r}"
        raise ValueError(message)
    return value


def _parse_command(raw: str) -> tuple[str, ...]:
    """Parse an optional shell-split check command."""
    if not raw:
        return ()
    try:
        return tuple(shlex.split(raw))
    except ValueError as error:
        message = f"invalid check_command in {RUNNER_FILE}: {error}"
        raise ValueError(message) from error


# eof
