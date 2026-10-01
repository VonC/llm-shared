"""Parse test, coverage and duration outputs for Jest, Vitest and Flutter."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import TYPE_CHECKING, cast

from tools.groundhog.models import RunStats
from tools.scope_capture import ScopeKind

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

    from tools.scope_capture import ResolvedScope


def relative_posix(raw_path: str, root: Path) -> str:
    """Normalize an absolute or workdir-relative path against ``root``."""
    candidate = Path(raw_path)
    if candidate.is_absolute():
        resolved_root = root.resolve()
        resolved = candidate.resolve()
        try:
            return resolved.relative_to(resolved_root).as_posix()
        except ValueError:
            pass
    return raw_path.replace("\\", "/").lstrip("./")


def parse_js_json_report(raw: str, root: Path) -> tuple[RunStats, tuple[str, ...]]:
    """Parse Jest or Vitest JSON output into groundhog stats and failure text."""
    data = cast("dict[str, object]", json.loads(raw))
    stats = RunStats()
    stats.total = _as_int(data.get("numTotalTests"))
    stats.failed = _as_int(data.get("numFailedTests"))
    failures: list[str] = []
    suites = cast("list[object]", data.get("testResults") or [])
    for entry in suites:
        if not isinstance(entry, dict):
            continue
        _consume_js_suite(cast("dict[str, object]", entry), root, stats, failures)
    if not data.get("success", True) and stats.failed == 0:
        stats.failed = max(1, _as_int(data.get("numFailedTestSuites")))
    return stats, tuple(failures)


def _consume_js_suite(
    suite: dict[str, object],
    root: Path,
    stats: RunStats,
    failures: list[str],
) -> None:
    """Accumulate assertions, failures and durations for one JS/TS test file."""
    rel_file = relative_posix(str(suite.get("name", "")), root)
    assertions = cast("list[object]", suite.get("assertionResults") or [])
    if suite.get("status") == "failed" and not assertions:
        stats.failed += 1
        stats.failed_ids.append(rel_file)
        message = str(suite.get("message") or "").strip()
        if message:
            failures.append(f"FAIL {rel_file}\n{message}")
        return
    for raw_assertion in assertions:
        if not isinstance(raw_assertion, dict):
            continue
        assertion = cast("dict[str, object]", raw_assertion)
        _consume_js_assertion(assertion, rel_file, stats, failures)


def _consume_js_assertion(
    assertion: dict[str, object],
    rel_file: str,
    stats: RunStats,
    failures: list[str],
) -> None:
    """Accumulate one Jest/Vitest test case status and duration."""
    title = str(assertion.get("fullName") or assertion.get("title") or "").strip()
    node = f"{rel_file}::{title}" if title else rel_file
    status = str(assertion.get("status", "")).lower()
    if status != "pending":
        stats.done += 1
    stats.total = max(stats.total, stats.done)
    if status == "failed":
        stats.failed_ids.append(node)
        stats.failed = max(stats.failed, len(stats.failed_ids))
        messages = cast("list[object]", assertion.get("failureMessages") or [])
        text = "\n".join(str(item) for item in messages).strip()
        failures.append(f"FAIL {node}\n{text}" if text else f"FAIL {node}")
    duration = assertion.get("duration")
    if isinstance(duration, (int, float)) and not isinstance(duration, bool) and duration >= 0:
        stats.durations[node] = float(duration) / 1000.0


def evaluate_json_coverage(
    summary_path: Path,
    root: Path,
    scope: ResolvedScope,
    gate_value: float,
) -> tuple[float | None, tuple[str, ...], str]:
    """Judge Jest/Vitest ``coverage-summary.json`` against ``gate_value``."""
    try:
        raw = json.loads(summary_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        return None, (), f"coverage evidence unusable: {summary_path}: {error}"
    if not isinstance(raw, dict):
        return None, (), f"coverage evidence unusable: {summary_path}: expected JSON object"
    summary = cast("dict[str, object]", raw)
    by_path = _index_json_summary(summary, root)
    if scope.kind is ScopeKind.GROUP:
        return _judge_json_targets(scope.source_files, by_path, gate_value)
    return _judge_json_whole(summary, by_path, gate_value)


def _index_json_summary(
    summary: Mapping[str, object],
    root: Path,
) -> dict[str, dict[str, object]]:
    """Index per-file metrics by normalized case-folded repository path."""
    indexed: dict[str, dict[str, object]] = {}
    for key, value in summary.items():
        if key == "total" or not isinstance(value, dict):
            continue
        rel = relative_posix(key, root)
        indexed[os.path.normcase(rel)] = cast("dict[str, object]", value)
    return indexed


def _judge_json_whole(
    summary: Mapping[str, object],
    by_path: Mapping[str, dict[str, object]],
    gate_value: float,
) -> tuple[float | None, tuple[str, ...], str]:
    """Judge whole-suite summary using ``total`` and per-file gaps."""
    total_entry = summary.get("total")
    if not isinstance(total_entry, dict):
        return None, (), "coverage summary missing 'total' entry"
    total_map = cast("dict[str, object]", total_entry)
    line_pct = _metric_pct(total_map, "lines")
    min_pct = min(_metric_pct(total_map, key) for key in ("lines", "branches", "functions", "statements"))
    gaps = [
        row
        for rel, metrics in sorted(by_path.items())
        if (row := _json_gap_row(rel, metrics, gate_value)) is not None
    ]
    effective = min(line_pct, min_pct)
    return effective, tuple(gaps), ""


def _judge_json_targets(
    targets: Sequence[str],
    by_path: Mapping[str, dict[str, object]],
    gate_value: float,
) -> tuple[float | None, tuple[str, ...], str]:
    """Judge exact declared group sources at ``gate_value`` (100%)."""
    total_lines = 0
    covered_lines = 0
    min_metric = 100.0
    gaps: list[str] = []
    for rel in targets:
        metrics = by_path.get(os.path.normcase(rel))
        if metrics is None:
            total_lines += 1
            min_metric = 0.0
            gaps.append(f"{rel} 0.0% (not executed)")
            continue
        lines_obj = cast("dict[str, object]", metrics.get("lines") or {})
        file_total = _as_int(lines_obj.get("total"))
        file_covered = _as_int(lines_obj.get("covered"))
        total_lines += file_total
        covered_lines += file_covered
        file_min = min(_metric_pct(metrics, key) for key in ("lines", "branches", "functions", "statements"))
        min_metric = min(min_metric, file_min)
        if (row := _json_gap_row(rel, metrics, gate_value)) is not None:
            gaps.append(row)
    percent = 100.0 if total_lines == 0 else (covered_lines / total_lines) * 100.0
    if gaps:
        percent = min(percent, min_metric)
    return percent, tuple(gaps), ""


def _json_gap_row(rel: str, metrics: Mapping[str, object], gate_value: float) -> str | None:
    """Format one uncovered JS/TS file row when any metric falls under gate."""
    values = {key: _metric_pct(metrics, key) for key in ("lines", "branches", "functions", "statements")}
    if all(value >= gate_value for value in values.values()):
        return None
    return (
        f"{rel} lines={values['lines']:.1f}% branches={values['branches']:.1f}% "
        f"funcs={values['functions']:.1f}% stmts={values['statements']:.1f}%"
    )


def _metric_pct(metrics: Mapping[str, object], key: str) -> float:
    """Read a numeric percentage from one coverage metric entry."""
    entry = metrics.get(key)
    if not isinstance(entry, dict):
        return 0.0
    pct = cast("dict[str, object]", entry).get("pct")
    if isinstance(pct, (int, float)) and not isinstance(pct, bool):
        return float(pct)
    return 100.0


def parse_flutter_events(raw: str, root: Path) -> tuple[RunStats, tuple[str, ...], bool]:
    """Parse ``flutter test --file-reporter=json`` NDJSON lines."""
    stats = RunStats()
    suites: dict[int, str] = {}
    tests: dict[int, tuple[str, str, int, bool]] = {}
    failures: list[str] = []
    completed = False
    for line in raw.splitlines():
        text = line.strip()
        if not text.startswith("{"):
            continue
        try:
            event = cast("dict[str, object]", json.loads(text))
        except ValueError:
            continue
        kind = str(event.get("type", ""))
        if kind == "allSuites":
            stats.total = _as_int(event.get("count"))
        elif kind == "suite":
            suite = cast("dict[str, object]", event.get("suite") or {})
            suites[_as_int(suite.get("id"))] = relative_posix(str(suite.get("path", "")), root)
        elif kind == "testStart":
            _on_flutter_start(event, suites, tests)
        elif kind == "testDone":
            _on_flutter_done(event, tests, stats)
        elif kind == "error":
            _on_flutter_error(event, tests, failures)
        elif kind == "done":
            completed = True
    return stats, tuple(failures), completed


def _on_flutter_start(
    event: dict[str, object],
    suites: Mapping[int, str],
    tests: dict[int, tuple[str, str, int, bool]],
) -> None:
    """Record one started Flutter test entry."""
    test = cast("dict[str, object]", event.get("test") or {})
    test_id = _as_int(test.get("id"))
    suite_id = _as_int(test.get("suiteID"))
    name = str(test.get("name", ""))
    meta = cast("dict[str, object]", test.get("metadata") or {})
    skipped = bool(meta.get("skip", False))
    rel_file = suites.get(suite_id, "")
    node = f"{rel_file}::{name}" if rel_file else name
    tests[test_id] = (node, name, _as_int(event.get("time")), skipped)


def _on_flutter_done(
    event: dict[str, object],
    tests: Mapping[int, tuple[str, str, int, bool]],
    stats: RunStats,
) -> None:
    """Record one completed Flutter test result and duration."""
    if event.get("hidden"):
        return
    stats.done += 1
    stats.total = max(stats.total, stats.done)
    test_id = _as_int(event.get("testID"))
    node, _, started_ms, skipped = tests.get(test_id, ("", "", 0, False))
    result = str(event.get("result", ""))
    if result in ("failure", "error"):
        stats.failed += 1
        if node:
            stats.failed_ids.append(node)
    elif not skipped and not event.get("skipped") and node:
        elapsed_ms = max(0, _as_int(event.get("time")) - started_ms)
        stats.durations[node] = elapsed_ms / 1000.0


def _on_flutter_error(
    event: dict[str, object],
    tests: Mapping[int, tuple[str, str, int, bool]],
    failures: list[str],
) -> None:
    """Capture Flutter test failure messages and stack traces."""
    test_id = _as_int(event.get("testID"))
    node = tests.get(test_id, ("", "", 0, False))[0]
    err = str(event.get("error", "")).strip()
    trace = str(event.get("stackTrace", "")).strip()
    header = f"FAIL {node}" if node else "FAIL"
    body = "\n".join(part for part in (header, err, trace) if part)
    failures.append(body)


def evaluate_lcov_coverage(
    lcov_path: Path,
    root: Path,
    scope: ResolvedScope,
    omit_compiled: object,
) -> tuple[float | None, tuple[str, ...], str]:
    """Evaluate LCOV coverage against ``scope.source_files`` or whole LCOV."""
    from tools.groundhog import group_patterns  # noqa: PLC0415

    try:
        content = lcov_path.read_text(encoding="utf-8")
    except (OSError, ValueError) as error:
        return None, (), f"coverage evidence unusable: {lcov_path}: {error}"
    records = _parse_lcov(content, root)
    omits = cast("tuple[group_patterns.Pattern, ...]", omit_compiled)
    filtered = {
        rel: data for rel, data in records.items()
        if not group_patterns.matches(omits, rel)
    }
    targets = list(scope.source_files) if scope.kind is ScopeKind.GROUP else sorted(filtered)
    if not targets:
        return None, (), f"coverage evidence unusable: {lcov_path}: no source files covered"
    return _score_lcov_targets(targets, filtered)


def _parse_lcov(content: str, root: Path) -> dict[str, tuple[int, int, tuple[int, ...]]]:
    """Parse LCOV records into ``{rel_posix: (found, hit, missed_lines)}``."""
    records: dict[str, tuple[int, int, tuple[int, ...]]] = {}
    state = _LcovRecordState(root=root)
    for raw_line in content.splitlines():
        _consume_lcov_line(raw_line.strip(), state, records)
    return records


class _LcovRecordState:
    """Mutable accumulator for a single LCOV ``SF:...end_of_record`` block."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.current: str | None = None
        self.hits: dict[int, int] = {}
        self.lf = 0
        self.lh = 0

    def reset(self, path: str | None) -> None:
        """Start or clear the current file record."""
        self.current = path
        self.hits = {}
        self.lf = 0
        self.lh = 0


def _consume_lcov_line(
    line: str,
    state: _LcovRecordState,
    records: dict[str, tuple[int, int, tuple[int, ...]]],
) -> None:
    """Apply one LCOV line to ``state`` and finalize records on ``end_of_record``."""
    if line.startswith("SF:"):
        state.reset(relative_posix(line[3:].strip(), state.root))
        return
    if state.current is None:
        return
    if line.startswith("DA:"):
        _record_lcov_da(line[3:], state.hits)
    elif line.startswith("LF:"):
        state.lf = _safe_int(line[3:]) or 0
    elif line.startswith("LH:"):
        state.lh = _safe_int(line[3:]) or 0
    elif line == "end_of_record":
        found = state.lf if state.lf > 0 else len(state.hits)
        hit = state.lh if state.lh > 0 else sum(1 for count in state.hits.values() if count > 0)
        missed = tuple(sorted(num for num, count in state.hits.items() if count == 0))
        records[state.current] = (found, hit, missed)
        state.reset(None)


def _record_lcov_da(payload: str, hits: dict[int, int]) -> None:
    """Parse a ``line,count`` payload into ``hits``."""
    parts = payload.split(",")
    if len(parts) < 2:  # noqa: PLR2004
        return
    line_num = _safe_int(parts[0])
    count = _safe_int(parts[1])
    if line_num is not None and count is not None:
        hits[line_num] = count


def _score_lcov_targets(
    targets: Sequence[str],
    records: Mapping[str, tuple[int, int, tuple[int, ...]]],
) -> tuple[float, tuple[str, ...], str]:
    """Compute aggregate percentage and missing-line rows for ``targets``."""
    by_norm = {os.path.normcase(key): value for key, value in records.items()}
    total_found = 0
    total_hit = 0
    gaps: list[str] = []
    for rel in targets:
        record = by_norm.get(os.path.normcase(rel))
        if record is None:
            total_found += 1
            gaps.append(f"{rel} 0.0% (not executed)")
            continue
        found, hit, missed = record
        total_found += found
        total_hit += hit
        if hit < found:
            pct = 0.0 if found == 0 else (hit / found) * 100.0
            ranges = _format_ranges(missed)
            detail = f" missing: {ranges}" if ranges else ""
            gaps.append(f"{rel} {pct:.1f}%{detail}")
    percent = 100.0 if total_found == 0 else (total_hit / total_found) * 100.0
    return percent, tuple(gaps), ""


def _format_ranges(lines: Sequence[int]) -> str:
    """Compress sorted line numbers into ``12, 15-18`` ranges."""
    if not lines:
        return ""
    ranges: list[str] = []
    start = end = lines[0]
    for num in lines[1:]:
        if num == end + 1:
            end = num
        else:
            ranges.append(f"{start}" if start == end else f"{start}-{end}")
            start = end = num
    ranges.append(f"{start}" if start == end else f"{start}-{end}")
    return ", ".join(ranges)


def _as_int(value: object) -> int:
    """Convert an arbitrary JSON number to int safely."""
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return int(value)
    return 0


def _safe_int(raw: str) -> int | None:
    """Parse an integer token or return ``None``."""
    try:
        return int(raw.strip())
    except ValueError:
        return None


# eof
