"""Acceptance-style unit tests for non-pytest runner execution in groundhog."""

from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass, replace
from pathlib import Path
from typing import TYPE_CHECKING, cast

from tests.unit.tools.groundhog_acceptance_support import (
    Spawns,
    closing_line_of,
    make_deps,
)
from tools.groundhog import cli, non_pytest_runner, runner_spec
from tools.groundhog.models import (
    EXIT_COVERAGE_GAP,
    EXIT_DURATION_OUTLIERS,
    EXIT_OBJECTIVE_MET,
    EXIT_SETUP_ERROR,
    EXIT_SUITE_CRASH,
    EXIT_TEST_FAILURES,
)
from tools.groundhog.runner_spec import RunnerKind

if TYPE_CHECKING:
    from collections.abc import Callable

    import pytest

    from tools.groundhog.context import Deps

_GAP_COV_PCT = 50.0
_SLOW_MS = 1500.0
_FULL_COV_PCT = 100.0
_CRASH_EXIT = 2


@dataclass(frozen=True)
class _Behavior:
    """Configurable fake spawn outputs for non-pytest tests."""

    exit_fn: Callable[[list[str]], int] | None = None
    failed: bool = False
    duration_ms: float = 50.0
    cov_pct: float = 100.0
    related_lines: tuple[str, ...] = ()


def _write_jest_project(root: Path, *, with_check: bool = True) -> None:
    """Create a minimal Jest project under ``backend/`` with one group."""
    (root / "backend" / "src" / "auth").mkdir(parents=True)
    (root / "backend" / "tests" / "unit").mkdir(parents=True)
    (root / "backend" / "node_modules" / "jest" / "bin").mkdir(parents=True)
    (root / "backend" / "node_modules" / "jest" / "bin" / "jest.js").write_text("", encoding="utf-8")
    (root / "backend" / "jest.config.js").write_text("module.exports = {};\n", encoding="utf-8")
    (root / "backend" / "src" / "auth" / "login.ts").write_text("export const a = 1;\n", encoding="utf-8")
    (root / "backend" / "tests" / "unit" / "login.test.ts").write_text("test('x', () => {});\n", encoding="utf-8")
    if with_check:
        (root / ".ghog-runner").write_text(
            "[runner]\nkind = jest\nworkdir = backend\ncheck_command = npm run typecheck\n",
            encoding="utf-8",
        )
    (root / ".ghog-groups").write_text(
        "[auth]\ntests =\n    backend/tests/unit/**\nsources =\n    backend/src/auth/**\n",
        encoding="utf-8",
    )


def _write_report_from_cmd(command: list[str], root: Path, behavior: _Behavior) -> None:
    """Write Jest/Vitest JSON and coverage summary artifacts matching CLI flags."""
    if "--outputFile" in command:
        report_path = Path(command[command.index("--outputFile") + 1])
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(
            json.dumps({
                "numTotalTests": 1,
                "numFailedTests": 1 if behavior.failed else 0,
                "success": not behavior.failed,
                "testResults": [{
                    "name": str(root / "backend" / "tests" / "unit" / "login.test.ts"),
                    "status": "failed" if behavior.failed else "passed",
                    "assertionResults": [{
                        "fullName": "login works",
                        "status": "failed" if behavior.failed else "passed",
                        "duration": behavior.duration_ms,
                        "failureMessages": ["expected true"] if behavior.failed else [],
                    }],
                }],
            }),
            encoding="utf-8",
        )
    for arg in command:
        if arg.startswith("--outputFile.json="):
            report_path = Path(arg.split("=", 1)[1])
            report_path.parent.mkdir(parents=True, exist_ok=True)
            report_path.write_text(
                json.dumps({
                    "numTotalTests": 1,
                    "numFailedTests": 0,
                    "success": True,
                    "testResults": [{
                        "name": str(root / "tests" / "unit" / "a.test.ts"),
                        "status": "passed",
                        "assertionResults": [{"fullName": "ok", "status": "passed", "duration": behavior.duration_ms}],
                    }],
                }),
                encoding="utf-8",
            )
        if arg.startswith(("--coverageDirectory=", "--coverage.reportsDirectory=")):
            _write_cov_summary(Path(arg.split("=", 1)[1]), root, behavior.cov_pct)


def _write_cov_summary(cov_dir: Path, root: Path, cov_pct: float) -> None:
    """Write a Jest/Vitest ``coverage-summary.json`` fixture."""
    cov_dir.mkdir(parents=True, exist_ok=True)
    covered = int(cov_pct / 10)
    entry: dict[str, object] = {
        "lines": {"total": 10, "covered": covered, "pct": cov_pct},
        "branches": {"total": 10, "covered": covered, "pct": cov_pct},
        "functions": {"total": 1, "covered": 1, "pct": cov_pct},
        "statements": {"total": 10, "covered": covered, "pct": cov_pct},
    }
    (cov_dir / "coverage-summary.json").write_text(
        json.dumps({
            "total": entry,
            str(root / "backend" / "src" / "auth" / "login.ts"): entry,
            str(root / "src" / "app.ts"): entry,
        }),
        encoding="utf-8",
    )


class _FakeProc:
    """Minimal Popen double."""

    def __init__(self, lines: list[str], code: int) -> None:
        self.stdout = iter(f"{line}\n" for line in lines)
        self._code = code

    def wait(self) -> int:
        return self._code


class _ScriptedSpawns(Spawns):
    """Fake spawn factory emitting JSON/coverage files according to command args."""

    def __init__(self, root: Path, behavior: _Behavior | None = None) -> None:
        super().__init__([], 0)
        self._root = root
        self._behavior = behavior or _Behavior()
        self.cwds: list[Path] = []

    def __call__(self, command: list[str], cwd: Path) -> subprocess.Popen[str]:
        self.commands.append(command)
        self.cwds.append(cwd)
        if "--listTests" in command:
            code = 1 if self._behavior.exit_fn and self._behavior.exit_fn(command) else 0
            return cast("subprocess.Popen[str]", _FakeProc(list(self._behavior.related_lines), code))
        _write_report_from_cmd(command, self._root, self._behavior)
        _write_flutter_from_cmd(command, self._root, self._behavior)
        code = (
            self._behavior.exit_fn(command)
            if self._behavior.exit_fn
            else (1 if self._behavior.failed else 0)
        )
        return cast("subprocess.Popen[str]", _FakeProc(["runner line"], code))


def _write_flutter_from_cmd(command: list[str], root: Path, behavior: _Behavior) -> None:
    """Write Flutter JSON events and LCOV files when matching flags appear."""
    for arg in command:
        if arg.startswith("--file-reporter=json:"):
            report = Path(arg.split(":", 1)[1])
            report.parent.mkdir(parents=True, exist_ok=True)
            report.write_text(
                "\n".join([
                    json.dumps({"type": "allSuites", "count": 1}),
                    json.dumps({"type": "suite", "suite": {"id": 0, "path": str(root / "test" / "a_test.dart")}}),
                    json.dumps({
                        "type": "testStart",
                        "time": 100,
                        "test": {"id": 1, "suiteID": 0, "name": "t", "metadata": {"skip": False}},
                    }),
                    json.dumps({
                        "type": "testDone",
                        "time": 150,
                        "testID": 1,
                        "result": "failure" if behavior.failed else "success",
                        "hidden": False,
                    }),
                    json.dumps({"type": "done", "success": not behavior.failed}),
                ]),
                encoding="utf-8",
            )
        if arg.startswith("--coverage-path="):
            lcov = Path(arg.split("=", 1)[1])
            lcov.parent.mkdir(parents=True, exist_ok=True)
            hits = "1" if behavior.cov_pct >= _FULL_COV_PCT else "0"
            lcov.write_text(f"SF:{root / 'lib' / 'a.dart'}\nDA:1,{hits}\nend_of_record\n", encoding="utf-8")


def _deps_with_tools(spawns: Spawns, which_map: dict[str, str] | None = None) -> Deps:
    """Build Deps with predictable tool lookup."""
    mapping = which_map if which_map is not None else {"node": "node", "npm": "npm", "flutter": "flutter"}
    return replace(make_deps(spawns), which=mapping.get)


def test_jest_grouped_day_walk_green_gap_fail_and_outlier(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Jest grouped day runs check_command, affected, full cov, and speed outliers."""
    _write_jest_project(tmp_path)

    def _clean_git(*_args: object, **_kwargs: object) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess([], 0, stdout="", stderr="")

    monkeypatch.setattr(subprocess, "run", _clean_git)
    spawns = _ScriptedSpawns(tmp_path)
    deps = _deps_with_tools(spawns)
    assert cli.main(["day", "--full=speed", "--group=auth", "--root", str(tmp_path)], deps) == EXIT_OBJECTIVE_MET
    assert spawns.commands[0] == ["npm", "run", "typecheck"]
    assert spawns.cwds[0] == tmp_path / "backend"
    assert "--collectCoverageFrom=src/auth/login.ts" in spawns.commands[1]
    assert "proof=speed" in closing_line_of(capsys.readouterr().out)

    spawns_gap = _ScriptedSpawns(tmp_path, _Behavior(cov_pct=_GAP_COV_PCT))
    assert cli.main(["full", "--full=cov", "--group=auth", "--root", str(tmp_path)], _deps_with_tools(spawns_gap)) == EXIT_COVERAGE_GAP

    spawns_slow = _ScriptedSpawns(tmp_path, _Behavior(duration_ms=_SLOW_MS))
    assert cli.main(["full", "--full=speed", "--group=auth", "--root", str(tmp_path)], _deps_with_tools(spawns_slow)) == EXIT_DURATION_OUTLIERS

    spawns_fail = _ScriptedSpawns(tmp_path, _Behavior(failed=True))
    assert cli.main(["full", "--full=pass", "--group=auth", "--root", str(tmp_path)], _deps_with_tools(spawns_fail)) == EXIT_TEST_FAILURES


def test_jest_affected_selection_and_vitest_flutter_flows(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Affected tests work across Jest, Vitest and Flutter."""
    _write_jest_project(tmp_path, with_check=False)

    def _jest_git(*_args: object, **_kwargs: object) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(
            [], 0, stdout=" M backend/src/auth/login.ts\nR  a.ts -> backend/tests/unit/login.test.ts\n", stderr="",
        )

    monkeypatch.setattr(subprocess, "run", _jest_git)
    spawns = _ScriptedSpawns(
        tmp_path,
        _Behavior(related_lines=(str(tmp_path / "backend" / "tests" / "unit" / "login.test.ts"),)),
    )
    assert cli.main(["affected", "--no-cov", "--group=auth", "--root", str(tmp_path)], _deps_with_tools(spawns)) == 0
    assert any("--findRelatedTests" in cmd for cmd in spawns.commands)
    assert any("--runTestsByPath" in cmd for cmd in spawns.commands)

    web = tmp_path / "web"
    (web / "src").mkdir(parents=True)
    (web / "tests" / "unit").mkdir(parents=True)
    (web / "vitest.config.ts").write_text("export default {};\n", encoding="utf-8")
    (web / "src" / "app.ts").write_text("export const x = 1;\n", encoding="utf-8")
    (web / "tests" / "unit" / "a.test.ts").write_text("test('ok', () => {});\n", encoding="utf-8")
    (web / ".ghog-groups").write_text("[core]\ntests =\n    tests/unit/**\nsources =\n    src/**\n", encoding="utf-8")

    def _web_git(*_args: object, **_kwargs: object) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess([], 0, stdout=" M src/app.ts\n", stderr="")

    monkeypatch.setattr(subprocess, "run", _web_git)
    web_spawns = _ScriptedSpawns(web)
    assert cli.main(["affected", "--no-cov", "--whole-suite", "--root", str(web)], _deps_with_tools(web_spawns)) == 0
    assert "related" in web_spawns.commands[0]
    assert cli.main(["affected", "--no-cov", "--group=core", "--root", str(web)], _deps_with_tools(web_spawns)) == 0

    app = tmp_path / "app"
    (app / "lib").mkdir(parents=True)
    (app / "test").mkdir(parents=True)
    (app / "pubspec.yaml").write_text("name: my_app\ndependencies:\n  flutter:\n    sdk: flutter\n", encoding="utf-8")
    (app / "lib" / "a.dart").write_text("int f() => 1;\n", encoding="utf-8")
    (app / "test" / "a_test.dart").write_text("import 'package:my_app/a.dart';\n", encoding="utf-8")
    (app / ".ghog-groups").write_text("[core]\ntests =\n    test/**\nsources =\n    lib/**\n", encoding="utf-8")

    def _app_git(*_args: object, **_kwargs: object) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess([], 0, stdout=" M lib/a.dart\n", stderr="")

    monkeypatch.setattr(subprocess, "run", _app_git)
    app_spawns = _ScriptedSpawns(app)
    assert cli.main(["day", "--full=cov", "--group=core", "--root", str(app)], _deps_with_tools(app_spawns)) == 0
    assert cli.main(["single", "test/a_test.dart", "--root", str(app)], _deps_with_tools(app_spawns)) == 0


def test_non_pytest_crash_and_setup_errors(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Missing reports on nonzero exits classify as crashes and edge branches behave cleanly."""
    _write_jest_project(tmp_path, with_check=False)

    def _fail_git(*_args: object, **_kwargs: object) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess([], 1, stdout="", stderr="")

    monkeypatch.setattr(subprocess, "run", _fail_git)

    class _CrashSpawns(Spawns):
        def __init__(self, lines: list[str], code: int) -> None:
            super().__init__(lines, code)
            self.cwds: list[Path] = []

        def __call__(self, command: list[str], cwd: Path) -> subprocess.Popen[str]:
            self.commands.append(command)
            self.cwds.append(cwd)
            return cast("subprocess.Popen[str]", _FakeProc(["fatal error"], 2))

    crash = _CrashSpawns([], 0)
    assert cli.main(["full", "--full=pass", "--root", str(tmp_path)], _deps_with_tools(crash)) == EXIT_SUITE_CRASH
    inv = cli._build_invocation(cli._parse_args(["single", "a.test.ts", "--root", str(tmp_path)]), tmp_path)
    empty_inv = replace(inv, files=())
    assert non_pytest_runner.run_tests(
        empty_inv, _deps_with_tools(crash), runner_spec.default_spec(RunnerKind.JEST, "backend"),
    ).code == EXIT_SETUP_ERROR
    assert cli.main(["affected", "--no-cov", "--root", str(tmp_path)], _deps_with_tools(crash, {})) == 0

    class _BadJsonSpawns(Spawns):
        def __call__(self, command: list[str], cwd: Path) -> subprocess.Popen[str]:
            del cwd
            self.commands.append(command)
            if "--outputFile" in command:
                p = Path(command[command.index("--outputFile") + 1])
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text("{not json", encoding="utf-8")
            return cast("subprocess.Popen[str]", _FakeProc(["boom"], 1))

    assert cli.main(["full", "--full=pass", "--root", str(tmp_path)], _deps_with_tools(_BadJsonSpawns([], 0))) == EXIT_SUITE_CRASH

    class _NoCovFileSpawns(_ScriptedSpawns):
        def __call__(self, command: list[str], cwd: Path) -> subprocess.Popen[str]:
            self.commands.append(command)
            self.cwds.append(cwd)
            _write_report_from_cmd(command, self._root, self._behavior)
            for arg in command:
                if arg.startswith("--coverageDirectory="):
                    (Path(arg.split("=", 1)[1]) / "coverage-summary.json").unlink(missing_ok=True)
            return cast("subprocess.Popen[str]", _FakeProc(["ok"], 0))

    assert cli.main(["full", "--full=cov", "--root", str(tmp_path)], _deps_with_tools(_NoCovFileSpawns(tmp_path))) == EXIT_SETUP_ERROR

    check_inv = cli._build_invocation(cli._parse_args(["check", "--root", str(tmp_path)]), tmp_path)
    assert non_pytest_runner.run_check_command(
        check_inv, _deps_with_tools(crash, {}), runner_spec.RunnerSpec(RunnerKind.JEST, check_command=("missing-bin",)),
    ) == _CRASH_EXIT

    def _boom_select(*_args: object, **_kwargs: object) -> tuple[str, ...] | None:
        raise ValueError

    monkeypatch.setattr(non_pytest_runner, "_select_targets", _boom_select)
    assert non_pytest_runner.run_tests(
        inv, _deps_with_tools(crash), runner_spec.default_spec(RunnerKind.JEST, "backend"),
    ).code == EXIT_SETUP_ERROR
    monkeypatch.undo()


def test_jest_affected_fallback_and_cleanup(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Jest affected handles outside changes, listTests errors and stale cov cleanup."""
    _write_jest_project(tmp_path, with_check=False)

    def _outside_git(*_args: object, **_kwargs: object) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess([], 0, stdout=" M README.md\n\nXY\n", stderr="")

    monkeypatch.setattr(subprocess, "run", _outside_git)
    assert cli.main(["affected", "--no-cov", "--root", str(tmp_path)], _deps_with_tools(_ScriptedSpawns(tmp_path))) == 0

    def _inside_git(*_args: object, **_kwargs: object) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess([], 0, stdout=" M backend/src/auth/login.ts\n", stderr="")

    monkeypatch.setattr(subprocess, "run", _inside_git)
    fail_list = _ScriptedSpawns(tmp_path, _Behavior(exit_fn=lambda cmd: 1 if "--listTests" in cmd else 0))
    assert cli.main(["affected", "--no-cov", "--group=auth", "--root", str(tmp_path)], _deps_with_tools(fail_list)) == 0
    assert cli.main(["affected", "--no-cov", "--whole-suite", "--root", str(tmp_path)], _deps_with_tools(fail_list)) == 0
    (tmp_path / ".reviews" / "a.ghog.cov.auth" / "sub").mkdir(parents=True, exist_ok=True)
    (tmp_path / ".reviews" / "a.ghog.cov.auth" / "old.json").write_text("old", encoding="utf-8")
    assert cli.main(["affected", "--group=auth", "--root", str(tmp_path)], _deps_with_tools(fail_list)) == 0


def test_non_pytest_vitest_and_flutter_edges(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Vitest cov, Flutter unaffected files, exclusions and missing-coverage guards work."""
    _write_jest_project(tmp_path, with_check=False)

    def _fl_git(*_args: object, **_kwargs: object) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess([], 0, stdout=" M lib/a.dart\n", stderr="")

    fl_app = tmp_path / "fl_app"
    (fl_app / "lib").mkdir(parents=True)
    (fl_app / "test").mkdir(parents=True)
    (fl_app / "pubspec.yaml").write_text("name: fl_app\ndependencies:\n  flutter:\n    sdk: flutter\n", encoding="utf-8")
    (fl_app / "lib" / "a.dart").write_text("int a() => 1;\n", encoding="utf-8")
    (fl_app / "lib" / "unused.dart").write_text("int u() => 2;\n", encoding="utf-8")
    (fl_app / "test" / "a_test.dart").write_text("import 'package:fl_app/a.dart';\n", encoding="utf-8")
    (fl_app / "test" / "other_test.dart").write_text("void main() {}\n", encoding="utf-8")
    monkeypatch.setattr(subprocess, "run", _fl_git)
    assert cli.main(["affected", "--no-cov", "--whole-suite", "--root", str(fl_app)], _deps_with_tools(_ScriptedSpawns(fl_app))) == 0

    def _fl_test_only(*_args: object, **_kwargs: object) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess([], 0, stdout=" M test/other_test.dart\n M   \n", stderr="")

    monkeypatch.setattr(subprocess, "run", _fl_test_only)
    assert cli.main(["affected", "--no-cov", "--whole-suite", "--root", str(fl_app)], _deps_with_tools(_ScriptedSpawns(fl_app))) == 0

    def _none_cov(*_args: object, **_kwargs: object) -> tuple[float | None, tuple[str, ...], str]:
        return None, (), ""

    monkeypatch.setattr(non_pytest_runner.runner_reports, "evaluate_json_coverage", _none_cov)
    assert cli.main(["full", "--full=cov", "--root", str(tmp_path)], _deps_with_tools(_ScriptedSpawns(tmp_path))) == EXIT_SETUP_ERROR
    monkeypatch.undo()

    web = tmp_path / "web_cov"
    (web / "src").mkdir(parents=True)
    (web / "tests" / "unit").mkdir(parents=True)
    (web / "vitest.config.ts").write_text("export default {};\n", encoding="utf-8")
    (web / "src" / "app.ts").write_text("export const x = 1;\n", encoding="utf-8")
    (web / "tests" / "unit" / "a.test.ts").write_text("test('ok', () => {});\n", encoding="utf-8")
    (web / ".ghog-groups").write_text("[core]\ntests =\n    tests/unit/**\nsources =\n    src/**\n", encoding="utf-8")
    web_spawns = _ScriptedSpawns(web)
    assert cli.main(["full", "--full=cov", "--group=core", "--root", str(web)], _deps_with_tools(web_spawns, {})) == 0
    assert cli.main(["full", "--full=cov", "--whole-suite", "--root", str(web)], _deps_with_tools(web_spawns, {})) == 0

    def _web_outside_git(*_args: object, **_kwargs: object) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess([], 0, stdout=" M ../outside.ts\n", stderr="")

    monkeypatch.setattr(subprocess, "run", _web_outside_git)
    assert cli.main(["affected", "--no-cov", "--group=core", "--root", str(web)], _deps_with_tools(web_spawns, {})) == 0
    assert cli.main(["affected", "--no-cov", "--whole-suite", "--root", str(web)], _deps_with_tools(web_spawns, {})) == 0

    def _web_other_git(*_args: object, **_kwargs: object) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess([], 0, stdout=" M README.md\n", stderr="")

    monkeypatch.setattr(subprocess, "run", _web_other_git)
    assert cli.main(["affected", "--no-cov", "--group=core", "--root", str(web)], _deps_with_tools(web_spawns, {})) == 0

    assert non_pytest_runner._to_workdir_rel("../outside.ts", tmp_path, tmp_path / "backend") == "../outside.ts"
    assert non_pytest_runner._inside_workdir("README.md", tmp_path, tmp_path / "backend") is None
    exclusions_path = tmp_path / ".reviews" / "a.ghog.outliers"
    exclusions_path.write_text("0.0\n1.0\n[exclusion]\nbackend/tests/unit/login.test.ts::login works = 2.0\n", encoding="utf-8")
    slow_ok = _ScriptedSpawns(tmp_path, _Behavior(duration_ms=1500.0))
    assert cli.main(["full", "--full=speed", "--group=auth", "--root", str(tmp_path)], _deps_with_tools(slow_ok)) == 0


def test_vitest_nested_workdir_and_bad_runner_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Vitest nested workdirs ignore outside changes and bad .ghog-runner exits 5."""
    def _outside(*_args: object, **_kwargs: object) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess([], 0, stdout=" M ../outside.ts\n", stderr="")

    monkeypatch.setattr(subprocess, "run", _outside)
    web_spawns = _ScriptedSpawns(tmp_path)
    sub_web = tmp_path / "sub_web"
    (sub_web / "frontend").mkdir(parents=True)
    (sub_web / ".ghog-runner").write_text("[runner]\nkind = vitest\nworkdir = frontend\n", encoding="utf-8")
    assert cli.main(["affected", "--no-cov", "--whole-suite", "--root", str(sub_web)], _deps_with_tools(web_spawns, {})) == 0

    bad_runner = tmp_path / "bad_runner"
    bad_runner.mkdir()
    (bad_runner / ".ghog-runner").write_text("not ini", encoding="utf-8")
    assert cli.main(["single", "a.test.ts", "--root", str(bad_runner)], _deps_with_tools(web_spawns, {})) == EXIT_SETUP_ERROR
