"""Unit tests for runner_spec, non-Python snapshot walks and group membership."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tools.groundhog import groups, runner_spec, snapshot
from tools.groundhog.runner_spec import RunnerKind

if TYPE_CHECKING:
    from pathlib import Path

_EXPECTED_GATE = 99.0


def test_detects_jest_vitest_flutter_and_pytest_roots(tmp_path: Path) -> None:
    """Auto-detection recognizes pytest, vitest, jest (root/backend), and flutter."""
    assert runner_spec.read_runner_spec(tmp_path) is None

    vitest_root = tmp_path / "web"
    vitest_root.mkdir()
    (vitest_root / "vitest.config.ts").write_text("export default {};\n", encoding="utf-8")
    spec = runner_spec.read_runner_spec(vitest_root)
    assert spec is not None
    assert spec.kind is RunnerKind.VITEST
    assert spec.workdir == "."

    jest_root = tmp_path / "infra"
    (jest_root / "backend").mkdir(parents=True)
    (jest_root / "backend" / "jest.config.js").write_text("module.exports = {};\n", encoding="utf-8")
    spec = runner_spec.read_runner_spec(jest_root)
    assert spec is not None
    assert spec.kind is RunnerKind.JEST
    assert spec.workdir == "backend"
    assert spec.workdir_path(jest_root) == jest_root / "backend"

    flutter_root = tmp_path / "app"
    flutter_root.mkdir()
    (flutter_root / "pubspec.yaml").write_text("dependencies:\n  flutter:\n    sdk: flutter\n", encoding="utf-8")
    spec = runner_spec.read_runner_spec(flutter_root)
    assert spec is not None
    assert spec.kind is RunnerKind.FLUTTER

    plain_yaml = tmp_path / "plain_dart"
    plain_yaml.mkdir()
    (plain_yaml / "pubspec.yaml").write_text("name: tool\n", encoding="utf-8")
    assert runner_spec.read_runner_spec(plain_yaml) is None

    py_root = tmp_path / "py"
    py_root.mkdir()
    (py_root / "pyproject.toml").write_text("[project]\nname='x'\n", encoding="utf-8")
    spec = runner_spec.read_runner_spec(py_root)
    assert spec is not None
    assert spec.kind is RunnerKind.PYTEST


def test_ghog_runner_file_and_overrides(tmp_path: Path) -> None:
    """Explicit .ghog-runner parses workdir, patterns, gate and check_command."""
    (tmp_path / ".ghog-runner").write_text(
        "[runner]\n"
        "kind = jest\n"
        "workdir = backend\n"
        "test_patterns =\n"
        "    backend/tests/**/*.test.ts\n"
        "source_patterns =\n"
        "    backend/src/**/*.ts\n"
        "omit_patterns =\n"
        "    **/types/**\n"
        "coverage_gate = 99\n"
        "check_command = npm run typecheck\n",
        encoding="utf-8",
    )
    spec = runner_spec.read_runner_spec(tmp_path)
    assert spec is not None
    assert spec.kind is RunnerKind.JEST
    assert spec.workdir == "backend"
    assert spec.test_patterns == ("backend/tests/**/*.test.ts",)
    assert spec.source_patterns == ("backend/src/**/*.ts",)
    assert spec.omit_patterns == ("**/types/**",)
    assert spec.coverage_gate == _EXPECTED_GATE
    assert spec.check_command == ("npm", "run", "typecheck")
    assert runner_spec.detect_non_pytest_runner(tmp_path) == spec

    (tmp_path / ".ghog-runner").write_text("[runner]\nkind = pytest\n", encoding="utf-8")
    assert runner_spec.detect_non_pytest_runner(tmp_path) is None


@pytest.mark.parametrize(("body", "expected"), [
    ("not ini", "malformed"),
    ("[other]\nkind = jest\n", "missing"),
    ("[runner]\nkind = mocha\n", "invalid runner kind"),
    ("[runner]\nkind = jest\nworkdir = ../escape\n", "invalid runner workdir"),
    ("[runner]\nkind = jest\ncoverage_gate = abc\n", "invalid coverage_gate"),
    ("[runner]\nkind = jest\ncoverage_gate = 120\n", "invalid coverage_gate"),
    ('[runner]\nkind = jest\ncheck_command = "unterminated\n', "invalid check_command"),
])
def test_invalid_ghog_runner_declarations(tmp_path: Path, body: str, expected: str) -> None:
    """Malformed .ghog-runner declarations raise descriptive ValueErrors and GroupErrors."""
    (tmp_path / ".ghog-runner").write_text(body, encoding="utf-8")
    with pytest.raises(ValueError, match=expected):
        runner_spec.read_runner_spec(tmp_path)
    assert runner_spec.try_read_runner_spec(tmp_path) is None
    (tmp_path / ".ghog-groups").write_text("[g]\ntests = tests/**\nsources = src/**\n", encoding="utf-8")
    with pytest.raises(groups.GroupError, match=expected):
        groups.resolve_group(tmp_path, "g", [])


def test_non_pytest_snapshot_and_group_membership(tmp_path: Path) -> None:
    """Snapshot pruning and group resolution work across Jest, Vitest and Flutter."""
    (tmp_path / "backend" / "src" / "auth").mkdir(parents=True)
    (tmp_path / "backend" / "src" / "types").mkdir(parents=True)
    (tmp_path / "backend" / "tests" / "unit").mkdir(parents=True)
    (tmp_path / "backend" / "node_modules" / "pkg").mkdir(parents=True)
    (tmp_path / ".reviews").mkdir()

    (tmp_path / "backend" / "jest.config.js").write_text("module.exports = {};\n", encoding="utf-8")
    (tmp_path / "backend" / "src" / "auth" / "login.ts").write_text("export const x = 1;\n", encoding="utf-8")
    (tmp_path / "backend" / "src" / "auth" / "extra.py").write_text("x = 1\n", encoding="utf-8")
    (tmp_path / "backend" / "src" / "types" / "auth.d.ts").write_text("export type T = string;\n", encoding="utf-8")
    (tmp_path / "backend" / "tests" / "unit" / "login.test.ts").write_text("test('a', () => {});\n", encoding="utf-8")
    (tmp_path / "backend" / "tests" / "helper.ts").write_text("export const h = 1;\n", encoding="utf-8")
    (tmp_path / "backend" / "node_modules" / "pkg" / "index.ts").write_text("ignored\n", encoding="utf-8")
    (tmp_path / ".reviews" / "scratch.ts").write_text("ignored\n", encoding="utf-8")
    (tmp_path / ".ghog-groups").write_text(
        "[auth]\ntests =\n    backend/tests/unit/**\nsources =\n    backend/src/auth/**\n    backend/src/types/**\n",
        encoding="utf-8",
    )

    files = snapshot.source_files(tmp_path)
    rel_files = {p.relative_to(tmp_path).as_posix() for p in files}
    assert "backend/src/auth/login.ts" in rel_files
    assert "backend/tests/unit/login.test.ts" in rel_files
    assert "backend/node_modules/pkg/index.ts" not in rel_files
    assert ".reviews/scratch.ts" not in rel_files

    scope = groups.resolve_group(tmp_path, "auth", files)
    assert scope.test_files == ("backend/tests/unit/login.test.ts",)
    assert scope.source_files == ("backend/src/auth/login.ts",)
    assert groups.list_groups(tmp_path, files) == [scope]

    # Also test root-workdir vitest and non-excluded subdir pruning in snapshot
    web = tmp_path / "web"
    (web / "src" / "sub").mkdir(parents=True)
    (web / "tests" / "unit").mkdir(parents=True)
    (web / "vitest.config.ts").write_text("export default {};\n", encoding="utf-8")
    (web / "src" / "sub" / "main.ts").write_text("export const m = 1;\n", encoding="utf-8")
    (web / "src" / "sub" / "readme.md").write_text("# doc\n", encoding="utf-8")
    (web / "tests" / "unit" / "main.test.ts").write_text("test('m', () => {});\n", encoding="utf-8")
    (web / ".ghog-groups").write_text(
        "[core]\ntests =\n    tests/unit/**\nsources =\n    src/**\n", encoding="utf-8",
    )
    web_files = snapshot.source_files(web)
    web_scope = groups.resolve_group(web, "core", web_files)
    assert web_scope.source_files == ("src/sub/main.ts",)
    assert runner_spec.default_spec(RunnerKind.PYTEST).kind is RunnerKind.PYTEST
