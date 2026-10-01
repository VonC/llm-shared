"""Execute groundhog subcommands on Jest, Vitest and Flutter projects."""

from __future__ import annotations

import os
import re
import subprocess
from collections import deque
from typing import TYPE_CHECKING

from tools.artifact_home import artifact_path
from tools.groundhog import (
    baseline,
    durations_report,
    durations_summary,
    evidence,
    group_patterns,
    progress,
    reporting,
    reporting_nextstep,
    runner,
    runner_reports,
    verdicts,
)
from tools.groundhog.levels import effective_level
from tools.groundhog.models import (
    EXIT_COVERAGE_GAP,
    EXIT_DURATION_OUTLIERS,
    EXIT_OBJECTIVE_MET,
    EXIT_SETUP_ERROR,
    EXIT_SUITE_CRASH,
    EXIT_TEST_FAILURES,
    RunResult,
    RunStats,
)
from tools.groundhog.proof import earned_by_direct_full, judges_gate
from tools.groundhog.runner_spec import RunnerKind, RunnerSpec
from tools.scope_capture import ScopeKind

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence
    from pathlib import Path

    from tools.groundhog.context import Deps, Invocation
    from tools.groundhog.evidence import RunOutcome

_DART_IMPORT_RE = re.compile(r"""import\s+['"]([^'"]+)['"]""")


def run_check_command(invocation: Invocation, deps: Deps, spec: RunnerSpec) -> int:
    """Execute ``spec.check_command`` in ``spec.workdir`` when declared."""
    workdir = spec.workdir_path(invocation.root)
    command = _resolve_executable(list(spec.check_command), deps)
    config = runner.StreamConfig(command=command, cwd=workdir, popen_factory=deps.popen_factory)
    return runner.run_streaming(config, _emit_plain)


def _emit_plain(line: str) -> None:
    """Forward one output line through the groundhog logger."""
    from tools.groundhog import commands  # noqa: PLC0415

    commands.emit_line(line)


def _resolve_executable(command: list[str], deps: Deps) -> list[str]:
    """Resolve Windows batch/executable wrappers through ``deps.which``."""
    resolved = deps.which(command[0])
    if resolved is not None:
        return [resolved, *command[1:]]
    return command


def run_tests(invocation: Invocation, deps: Deps, spec: RunnerSpec) -> RunOutcome:
    """Execute ``single``, ``affected`` or ``full`` on a non-pytest runner."""
    try:
        workdir = spec.workdir_path(invocation.root)
        test_targets = _select_targets(invocation, deps, spec, workdir)
    except (OSError, ValueError) as error:
        return _setup_failure(invocation, f"ghog: run setup failed: {error}")
    if test_targets is None:
        return _no_tests_affected(invocation)
    if invocation.sub == runner.SUB_SINGLE and not test_targets:
        return _setup_failure(invocation, "ghog: no test files specified")
    return _execute_and_judge(invocation, deps, spec, test_targets)


def _select_targets(
    invocation: Invocation,
    deps: Deps,
    spec: RunnerSpec,
    workdir: Path,
) -> tuple[str, ...] | None:
    """Return relative test targets, or ``None`` when affected finds none."""
    if invocation.sub == runner.SUB_SINGLE:
        return tuple(_to_workdir_rel(f, invocation.root, workdir) for f in invocation.files)
    if invocation.sub == runner.SUB_FULL:
        if invocation.scope.kind is ScopeKind.GROUP:
            return tuple(_to_workdir_rel(f, invocation.root, workdir) for f in invocation.scope.test_files)
        return ()
    return _affected_targets(invocation, deps, spec, workdir)


def _affected_targets(
    invocation: Invocation,
    deps: Deps,
    spec: RunnerSpec,
    workdir: Path,
) -> tuple[str, ...] | None:
    """Find affected test files from git working tree changes."""
    changed = _git_changed_files(invocation.root)
    if not changed:
        return None
    if spec.kind is RunnerKind.JEST:
        selected = _jest_affected(invocation, deps, workdir, changed)
    elif spec.kind is RunnerKind.VITEST:
        selected = _vitest_affected(invocation, deps, workdir, changed)
    else:
        selected = _flutter_affected(invocation, spec, workdir, changed)
    return selected or None


def _git_changed_files(root: Path) -> tuple[str, ...]:
    """Return modified and untracked repository-relative POSIX paths."""
    git_exe = "git"
    proc = subprocess.run(  # noqa: S603
        [git_exe, "-C", str(root), "status", "--porcelain"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if proc.returncode != 0:
        return ()
    paths: list[str] = []
    for line in proc.stdout.splitlines():
        if len(line) < 4:  # noqa: PLR2004
            continue
        entry = line[3:].strip()
        if " -> " in entry:
            entry = entry.split(" -> ", 1)[1].strip()
        if entry:
            paths.append(entry.strip('"').replace("\\", "/"))
    return tuple(dict.fromkeys(paths))


def _jest_affected(
    invocation: Invocation,
    deps: Deps,
    workdir: Path,
    changed: Sequence[str],
) -> tuple[str, ...]:
    """Ask Jest ``--findRelatedTests --listTests`` and intersect with scope."""
    workdir_changed = [
        rel for item in changed
        if (rel := _inside_workdir(item, invocation.root, workdir)) is not None
    ]
    if not workdir_changed:
        return ()
    cmd = [*_node_script(deps, workdir, "node_modules/jest/bin/jest.js", "jest"), "--findRelatedTests",
           *workdir_changed, "--passWithNoTests", "--listTests"]
    lines: list[str] = []
    config = runner.StreamConfig(command=cmd, cwd=workdir, popen_factory=deps.popen_factory)
    code = runner.run_streaming(config, lines.append)
    if code != 0:
        return _scope_or_all_tests(invocation, workdir)
    listed = tuple(
        _to_workdir_rel(runner_reports.relative_posix(line.strip(), invocation.root), invocation.root, workdir)
        for line in lines
        if line.strip() and (invocation.root / runner_reports.relative_posix(line.strip(), invocation.root)).is_file()
    )
    return _filter_to_group(invocation, workdir, listed)


def _vitest_affected(
    invocation: Invocation,
    deps: Deps,
    workdir: Path,
    changed: Sequence[str],
) -> tuple[str, ...]:
    """Use ``vitest related`` for whole-suite or group intersection for grouped."""
    del deps
    workdir_changed = tuple(
        rel for item in changed
        if (rel := _inside_workdir(item, invocation.root, workdir)) is not None
    )
    if not workdir_changed:
        return ()
    if invocation.scope.kind is ScopeKind.GROUP:
        group_set = {os.path.normcase(p) for p in (*invocation.scope.test_files, *invocation.scope.source_files)}
        if not any(os.path.normcase(path) in group_set for path in changed):
            return ()
        return tuple(_to_workdir_rel(f, invocation.root, workdir) for f in invocation.scope.test_files)
    return ("__vitest_related__", *workdir_changed)


def _flutter_affected(
    invocation: Invocation,
    spec: RunnerSpec,
    workdir: Path,
    changed: Sequence[str],
) -> tuple[str, ...]:
    """Map changed Dart tests and imports back to affected Flutter test files."""
    tests_pattern = group_patterns.compile_patterns(spec.test_patterns)
    changed_tests = {
        path for path in changed
        if path.endswith(".dart") and group_patterns.matches(tests_pattern, path)
    }
    changed_lib = {path.removeprefix("lib/") for path in changed if path.startswith("lib/") and path.endswith(".dart")}
    if changed_lib:
        for test_file in workdir.rglob("*_test.dart"):
            rel = test_file.relative_to(invocation.root).as_posix()
            text = test_file.read_text(encoding="utf-8", errors="replace")
            if any(imp.endswith(target) for imp in _DART_IMPORT_RE.findall(text) for target in changed_lib):
                changed_tests.add(rel)
    ordered = tuple(sorted(_to_workdir_rel(f, invocation.root, workdir) for f in changed_tests))
    return _filter_to_group(invocation, workdir, ordered)


def _filter_to_group(
    invocation: Invocation,
    workdir: Path,
    candidates: tuple[str, ...],
) -> tuple[str, ...]:
    """Intersect candidate workdir-relative test paths with the active group."""
    if invocation.scope.kind is not ScopeKind.GROUP:
        return candidates
    allowed = {
        os.path.normcase(_to_workdir_rel(f, invocation.root, workdir))
        for f in invocation.scope.test_files
    }
    return tuple(item for item in candidates if os.path.normcase(item) in allowed)


def _scope_or_all_tests(invocation: Invocation, workdir: Path) -> tuple[str, ...]:
    """Fall back to the group's tests when related-test lookup fails."""
    if invocation.scope.kind is ScopeKind.GROUP:
        return tuple(_to_workdir_rel(f, invocation.root, workdir) for f in invocation.scope.test_files)
    return ()


def _execute_and_judge(
    invocation: Invocation,
    deps: Deps,
    spec: RunnerSpec,
    targets: tuple[str, ...],
) -> RunOutcome:
    """Spawn the non-pytest runner, parse report & coverage, and emit summary."""
    from tools.groundhog import commands  # noqa: PLC0415

    workdir = spec.workdir_path(invocation.root)
    scope_token = invocation.scope.name or "whole"
    report_file = artifact_path(invocation.root, f"a.ghog.report.{scope_token}.json")
    cov_target = artifact_path(
        invocation.root,
        f"a.ghog.lcov.{scope_token}.info" if spec.kind is RunnerKind.FLUTTER else f"a.ghog.cov.{scope_token}",
    )
    _clean_artifacts(report_file, cov_target)
    measures_cov = verdicts.measures_coverage(invocation)
    command, env_overrides = _build_command(
        invocation, deps, spec, targets, report_file, cov_target, measures_cov=measures_cov,
    )
    tail: deque[str] = deque(maxlen=15)
    config = runner.StreamConfig(
        command=command,
        cwd=workdir,
        popen_factory=deps.popen_factory,
        env_overrides=env_overrides,
    )
    child_exit = runner.run_streaming(config, lambda line: _stream_line(line, tail, commands.emit_line))
    return _judge_run(
        invocation, spec, child_exit, tuple(tail), report_file, cov_target, measures_cov=measures_cov,
    )


def _stream_line(line: str, tail: deque[str], emit_fn: Callable[[str], None]) -> None:
    """Capture output tail while streaming child lines live."""
    tail.append(line)
    emit_fn(line)


def _build_command(  # noqa: PLR0913
    invocation: Invocation,
    deps: Deps,
    spec: RunnerSpec,
    targets: tuple[str, ...],
    report_file: Path,
    cov_target: Path,
    *,
    measures_cov: bool,
) -> tuple[list[str], dict[str, str]]:
    """Build runner CLI command and spawn environment overrides."""
    workdir = spec.workdir_path(invocation.root)
    if spec.kind is RunnerKind.JEST:
        return _jest_command(invocation, deps, workdir, targets, report_file, cov_target, measures_cov=measures_cov)
    if spec.kind is RunnerKind.VITEST:
        return _vitest_command(invocation, deps, workdir, targets, report_file, cov_target, measures_cov=measures_cov)
    return _flutter_command(deps, targets, report_file, cov_target, measures_cov=measures_cov), {}


def _jest_command(  # noqa: PLR0913
    invocation: Invocation,
    deps: Deps,
    workdir: Path,
    targets: tuple[str, ...],
    report_file: Path,
    cov_dir: Path,
    *,
    measures_cov: bool,
) -> tuple[list[str], dict[str, str]]:
    """Build a Jest CLI invocation with JSON and optional group coverage."""
    cmd = [*_node_script(deps, workdir, "node_modules/jest/bin/jest.js", "jest"),
           "--json", "--outputFile", str(report_file)]
    if targets:
        cmd.extend(["--runTestsByPath", *targets])
    env: dict[str, str] = {}
    if measures_cov:
        env["JEST_NO_GATE"] = "true"
        cmd.extend([
            "--coverage",
            "--coverageReporters=json-summary",
            "--coverageReporters=text",
            f"--coverageDirectory={cov_dir}",
            "--coverageThreshold={}",
        ])
        if invocation.scope.kind is ScopeKind.GROUP:
            cmd.extend(
                f"--collectCoverageFrom={_to_workdir_rel(src, invocation.root, workdir)}"
                for src in invocation.scope.source_files
            )
    return cmd, env


def _vitest_command(  # noqa: PLR0913
    invocation: Invocation,
    deps: Deps,
    workdir: Path,
    targets: tuple[str, ...],
    report_file: Path,
    cov_dir: Path,
    *,
    measures_cov: bool,
) -> tuple[list[str], dict[str, str]]:
    """Build a Vitest CLI invocation with JSON and optional group coverage."""
    if targets and targets[0] == "__vitest_related__":
        sub_args = ["related", *targets[1:], "--run", "--passWithNoTests"]
    else:
        sub_args = ["run", *targets]
    cmd = [*_node_script(deps, workdir, "node_modules/vitest/vitest.mjs", "vitest"),
           *sub_args, "--reporter=default", "--reporter=json", f"--outputFile.json={report_file}"]
    if measures_cov:
        cmd.extend([
            "--coverage",
            "--coverage.reporter=json-summary",
            "--coverage.reporter=text",
            f"--coverage.reportsDirectory={cov_dir}",
            "--coverage.thresholds.lines=0",
            "--coverage.thresholds.branches=0",
            "--coverage.thresholds.functions=0",
            "--coverage.thresholds.statements=0",
        ])
        if invocation.scope.kind is ScopeKind.GROUP:
            cmd.extend(
                f"--coverage.include={_to_workdir_rel(src, invocation.root, workdir)}"
                for src in invocation.scope.source_files
            )
    return cmd, {}


def _flutter_command(
    deps: Deps,
    targets: tuple[str, ...],
    report_file: Path,
    lcov_path: Path,
    *,
    measures_cov: bool,
) -> list[str]:
    """Build a Flutter test CLI invocation with JSON reporter and optional LCOV."""
    flutter_exe = deps.which("flutter") or "flutter"
    cmd = [flutter_exe, "test", f"--file-reporter=json:{report_file}"]
    if measures_cov:
        cmd.extend(["--coverage", f"--coverage-path={lcov_path}"])
    cmd.extend(targets)
    return cmd


def _node_script(deps: Deps, workdir: Path, script_rel: str, fallback: str) -> list[str]:
    """Prefer ``node <local-bin>`` on Windows to skip npm/npx wrapper overhead."""
    local_script = workdir / script_rel
    node_exe = deps.which("node")
    if local_script.is_file() and node_exe is not None:
        return [node_exe, str(local_script)]
    tool_exe = deps.which(fallback) or fallback
    return [tool_exe]


def _judge_run(  # noqa: PLR0913
    invocation: Invocation,
    spec: RunnerSpec,
    child_exit: int,
    tail: tuple[str, ...],
    report_file: Path,
    cov_target: Path,
    *,
    measures_cov: bool,
) -> RunOutcome:
    """Parse runner results, evaluate coverage & durations, and report outcome."""
    stats, failure_block, crashed = _parse_report(spec, invocation.root, report_file, child_exit, tail)
    cov_gaps: tuple[str, ...] = ()
    evidence_error = ""
    gate_value: float | None = None
    if measures_cov and not crashed and stats.failed == 0 and child_exit == 0:
        gate_value = 100.0 if invocation.scope.kind is ScopeKind.GROUP else (spec.coverage_gate or 100.0)
        cov_pct, cov_gaps, evidence_error = _judge_coverage(spec, invocation, cov_target, gate_value)
        stats.cov_percent = cov_pct
    result = RunResult(
        stats=stats,
        pytest_exit=child_exit,
        crashed=crashed,
        failure_block=failure_block,
        tail=tail,
        coverage_block=cov_gaps,
    )
    base_code = _classify_result(result, gate_value, evidence_error)
    summary = durations_summary.judge(invocation, result, base_code)
    flagged = 0 if summary is None else len(summary.outliers) + reporting.excluded_count(summary)
    exit_code = _classify_result(result, gate_value, evidence_error, flagged)
    if invocation.sub == runner.SUB_FULL and not crashed:
        baseline.write_baseline(invocation.root, stats.failed_ids)
    earned = earned_by_direct_full(effective_level(invocation.level, invocation.sub), exit_code) if (
        invocation.sub == runner.SUB_FULL and not invocation.in_walk
    ) else None
    run_evidence = evidence.for_invocation(invocation, earned)
    metrics = _emit_report(invocation, result, exit_code, summary, run_evidence, evidence_error)
    return evidence.RunOutcome(
        exit_code, run_evidence, stats, metrics, judged=judges_gate(exit_code, interrupted=False),
    )


def _parse_report(
    spec: RunnerSpec,
    root: Path,
    report_file: Path,
    child_exit: int,
    tail: tuple[str, ...],
) -> tuple[RunStats, tuple[str, ...], bool]:
    """Parse structured test output or report a crashed runner."""
    if not report_file.is_file():
        return RunStats(), tail, child_exit != 0
    raw = report_file.read_text(encoding="utf-8", errors="replace")
    if spec.kind is RunnerKind.FLUTTER:
        stats, failures, completed = runner_reports.parse_flutter_events(raw, root)
        return stats, failures, child_exit != 0 and not completed and stats.failed == 0
    try:
        stats, failures = runner_reports.parse_js_json_report(raw, root)
    except (ValueError, KeyError):
        return RunStats(), tail, child_exit != 0
    return stats, failures, False


def _judge_coverage(
    spec: RunnerSpec,
    invocation: Invocation,
    cov_target: Path,
    gate_value: float,
) -> tuple[float | None, tuple[str, ...], str]:
    """Read runner coverage evidence and compare against ``gate_value``."""
    if spec.kind is RunnerKind.FLUTTER:
        omits = group_patterns.compile_patterns(spec.omit_patterns)
        return runner_reports.evaluate_lcov_coverage(cov_target, invocation.root, invocation.scope, omits)
    return runner_reports.evaluate_json_coverage(
        cov_target / "coverage-summary.json", invocation.root, invocation.scope, gate_value,
    )


def _classify_result(
    result: RunResult,
    gate_value: float | None,
    evidence_error: str,
    flagged: int = 0,
) -> int:
    """Map non-pytest run results onto groundhog's exit-code contract."""
    if result.crashed:
        return EXIT_SUITE_CRASH
    if evidence_error:
        return EXIT_SETUP_ERROR
    if result.stats.failed > 0 or result.pytest_exit != 0:
        return EXIT_TEST_FAILURES
    if gate_value is not None:
        if result.stats.cov_percent is None:
            return EXIT_SETUP_ERROR
        if result.stats.cov_percent < gate_value:
            return EXIT_COVERAGE_GAP
    return EXIT_DURATION_OUTLIERS if flagged > 0 else EXIT_OBJECTIVE_MET


def _emit_report(  # noqa: PLR0913
    invocation: Invocation,
    result: RunResult,
    exit_code: int,
    summary: object,
    run_evidence: evidence.RunEvidence,
    evidence_error: str,
) -> reporting.ClosingMetrics:
    """Emit failures, coverage gaps, durations, next-step and closing line."""
    from tools.groundhog import commands  # noqa: PLC0415
    from tools.groundhog.durations import DurationSummary  # noqa: PLC0415

    typed_summary = summary if isinstance(summary, DurationSummary) else None
    if result.failure_block:
        commands.emit(["", *result.failure_block])
    if exit_code == EXIT_COVERAGE_GAP and result.coverage_block:
        commands.emit(["", reporting_nextstep.MSG_GAP_LINES_HEADER, *result.coverage_block])
    if typed_summary is not None:
        commands.emit(["", *durations_report.window_lines(typed_summary)])
        commands.emit(durations_report.exclusion_block(typed_summary))
        if exit_code == EXIT_DURATION_OUTLIERS:
            commands.emit(durations_report.action_block(typed_summary))
    next_lines = _next_lines(invocation, result, exit_code, typed_summary)
    if next_lines:
        commands.emit_summary(["", *next_lines])
    if exit_code == EXIT_SETUP_ERROR and evidence_error:
        commands.emit_summary(["", evidence_error])
    times_calls = durations_summary.measures_durations(invocation)
    metrics = reporting.ClosingMetrics(
        reporting.cov_text(result.stats, measured=verdicts.measures_coverage(invocation)),
        reporting.outliers_text(result.stats, typed_summary, measured=times_calls),
        reporting.excluded_text(result.stats, typed_summary, measured=times_calls),
        run_evidence.closing_keys(),
    )
    closing = reporting.closing_line(
        invocation.root.name, progress.sub_label(invocation), result.stats, exit_code, metrics,
    )
    commands.emit_summary(["", closing])
    return metrics


def _next_lines(
    invocation: Invocation,
    result: RunResult,
    exit_code: int,
    summary: object,
) -> list[str]:
    """Select the next-step block for a non-pytest run."""
    from tools.groundhog.durations import DurationSummary  # noqa: PLC0415

    typed_summary = summary if isinstance(summary, DurationSummary) else None
    context = reporting_nextstep.StepContext(
        effective_level(invocation.level, invocation.sub),
        in_walk=invocation.in_walk,
        scope=invocation.scope,
    )
    if invocation.sub == runner.SUB_FULL:
        failing = baseline.failing_files(result.stats.failed_ids)
        return reporting_nextstep.next_after_full(exit_code, failing, typed_summary, context)
    if invocation.sub == runner.SUB_AFFECTED:
        if invocation.no_cov:
            return reporting_nextstep.next_after_affected_nocov(failed=exit_code != 0, context=context)
        return reporting_nextstep.next_after_affected_cov(exit_code, context.level, context.scope)
    return reporting_nextstep.comparison_lines(None, failed=exit_code != 0, level=context.level, scope=context.scope)


def _no_tests_affected(invocation: Invocation) -> RunOutcome:
    """Return green 0-test outcome when no changed files affect the suite."""
    from tools.groundhog import commands  # noqa: PLC0415

    run_evidence = evidence.for_invocation(invocation)
    metrics = reporting.ClosingMetrics(reporting.COV_SKIPPED, evidence=run_evidence.closing_keys())
    commands.emit(["", reporting_nextstep.MSG_NO_TESTS_RUN])
    if not invocation.in_walk:
        next_lines = reporting_nextstep.next_after_affected_nocov(
            failed=False,
            context=reporting_nextstep.StepContext(
                effective_level(invocation.level, invocation.sub), scope=invocation.scope,
            ),
        )
        commands.emit_summary(["", *next_lines])
    closing = reporting.closing_line(
        invocation.root.name, progress.sub_label(invocation), RunStats(), EXIT_OBJECTIVE_MET, metrics,
    )
    commands.emit_summary(["", closing])
    return evidence.RunOutcome(EXIT_OBJECTIVE_MET, run_evidence, RunStats(), metrics, judged=True)


def _setup_failure(invocation: Invocation, message: str) -> RunOutcome:
    """Return a setup error outcome before spawning a non-pytest runner."""
    from tools.groundhog import commands  # noqa: PLC0415

    run_evidence = evidence.for_invocation(invocation)
    metrics = reporting.ClosingMetrics(reporting.COV_SKIPPED, evidence=run_evidence.closing_keys())
    commands.emit_summary(["", message])
    closing = reporting.closing_line(
        invocation.root.name, progress.sub_label(invocation), RunStats(), EXIT_SETUP_ERROR, metrics,
    )
    commands.emit_summary(["", closing])
    return evidence.RunOutcome(EXIT_SETUP_ERROR, run_evidence, RunStats(), metrics, judged=False)


def _to_workdir_rel(repo_rel: str, root: Path, workdir: Path) -> str:
    """Convert a repository-relative POSIX path to a workdir-relative path."""
    if workdir == root:
        return repo_rel
    try:
        return (root / repo_rel).resolve().relative_to(workdir.resolve()).as_posix()
    except ValueError:
        return repo_rel


def _inside_workdir(repo_rel: str, root: Path, workdir: Path) -> str | None:
    """Return a workdir-relative path when ``repo_rel`` sits inside ``workdir``."""
    if workdir == root:
        return repo_rel
    try:
        return (root / repo_rel).resolve().relative_to(workdir.resolve()).as_posix()
    except ValueError:
        return None


def _clean_artifacts(report_file: Path, cov_target: Path) -> None:
    """Remove stale report and coverage artifacts before spawning."""
    report_file.unlink(missing_ok=True)
    if cov_target.is_dir():
        for entry in cov_target.rglob("*"):
            if entry.is_file():
                entry.unlink(missing_ok=True)
    else:
        cov_target.unlink(missing_ok=True)


# eof
