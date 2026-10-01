"""Unit tests for Jest, Vitest and Flutter report/coverage/LCOV parsers."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from tools.groundhog import group_patterns, runner_reports
from tools.scope_capture import WHOLE_SCOPE, ResolvedScope, ScopeKind

if TYPE_CHECKING:
    from pathlib import Path

_THREE_TESTS = 3
_TWO_DONE = 2
_TWO_FAILED = 2
_SEVENTY_FIVE_PCT = 75.0
_TWENTY_FIVE_PCT = 25.0
_QUARTER_SEC = 0.25
_ONE_HALF_SEC = 1.5
_FULL_PCT = 100.0


def _group_scope(sources: tuple[str, ...]) -> ResolvedScope:
    """Build a minimal group scope for coverage evaluation tests."""
    return ResolvedScope(
        ScopeKind.GROUP,
        "demo",
        ("tests/**",),
        ("src/**",),
        ("tests/a.test.ts",),
        sources,
        "f" * 64,
        {"declaration": ".ghog-groups"},
    )


def test_parse_js_json_report_pass_fail_suite_error_and_durations(tmp_path: Path) -> None:
    """JS JSON parsing handles passing, failing, suite-level errors, pending and durations."""
    payload: dict[str, object] = {
        "numTotalTests": _THREE_TESTS,
        "numFailedTests": 1,
        "numFailedTestSuites": 1,
        "success": False,
        "testResults": [
            "ignored-non-dict",
            {
                "name": str(tmp_path / "tests" / "ok.test.ts"),
                "status": "passed",
                "assertionResults": [
                    "ignored-non-dict",
                    {"fullName": "ok works", "status": "passed", "duration": 250},
                    {"title": "todo item", "status": "pending", "duration": None},
                    {"title": "", "status": "passed", "duration": -1},
                ],
            },
            {
                "name": "tests/fail.test.ts",
                "status": "failed",
                "assertionResults": [
                    {"fullName": "bad case", "status": "failed", "failureMessages": ["boom"], "duration": 1500},
                ],
            },
            {
                "name": "tests/compile.test.ts",
                "status": "failed",
                "message": "SyntaxError",
                "assertionResults": [],
            },
            {
                "name": "tests/empty_msg.test.ts",
                "status": "failed",
                "message": "",
                "assertionResults": [],
            },
        ],
    }
    stats, failures = runner_reports.parse_js_json_report(json.dumps(payload), tmp_path)
    assert stats.total == _THREE_TESTS
    assert stats.done == _THREE_TESTS
    assert stats.failed == _THREE_TESTS
    assert stats.failed_ids == ["tests/fail.test.ts::bad case", "tests/compile.test.ts", "tests/empty_msg.test.ts"]
    assert stats.durations == {
        "tests/ok.test.ts::ok works": _QUARTER_SEC,
        "tests/fail.test.ts::bad case": _ONE_HALF_SEC,
    }
    assert any("boom" in block for block in failures)
    assert any("SyntaxError" in block for block in failures)

    empty_fail = json.dumps({"success": False, "numFailedTestSuites": 1, "testResults": []})
    stats2, _ = runner_reports.parse_js_json_report(empty_fail, tmp_path)
    assert stats2.failed == 1
    assert runner_reports.relative_posix("C:/other/place.ts", tmp_path) == "C:/other/place.ts"


def test_evaluate_json_coverage_group_and_whole(tmp_path: Path) -> None:
    """JSON coverage summary evaluation catches gaps, missing files and malformed JSON."""
    missing = tmp_path / "missing.json"
    pct, _gaps, err = runner_reports.evaluate_json_coverage(missing, tmp_path, WHOLE_SCOPE, _FULL_PCT)
    assert pct is None
    assert "unusable" in err

    bad_type = tmp_path / "list.json"
    bad_type.write_text("[]", encoding="utf-8")
    pct, _gaps, err = runner_reports.evaluate_json_coverage(bad_type, tmp_path, WHOLE_SCOPE, _FULL_PCT)
    assert pct is None
    assert "expected JSON object" in err

    no_total = tmp_path / "nototal.json"
    no_total.write_text("{}", encoding="utf-8")
    pct, _gaps, err = runner_reports.evaluate_json_coverage(no_total, tmp_path, WHOLE_SCOPE, _FULL_PCT)
    assert pct is None
    assert "missing 'total'" in err

    summary = tmp_path / "coverage-summary.json"
    summary.write_text(
        json.dumps({
            "total": {
                "lines": {"total": 10, "covered": 10, "pct": 100},
                "branches": {"total": 4, "covered": 3, "pct": 75},
                "functions": {"total": 2, "covered": 2, "pct": 100},
                "statements": {"total": 10, "covered": 10, "pct": 100},
            },
            str(tmp_path / "src" / "a.ts"): {
                "lines": {"total": 10, "covered": 10, "pct": 100},
                "branches": {"total": 4, "covered": 3, "pct": 75},
                "functions": {"total": 2, "covered": 2, "pct": 100},
                "statements": {"total": 10, "covered": 10, "pct": 100},
            },
            str(tmp_path / "src" / "empty.ts"): {
                "lines": {"total": 0, "covered": 0, "pct": "Unknown"},
                "branches": "bad",
                "functions": {"total": 0, "covered": 0, "pct": 100},
                "statements": {"total": 0, "covered": 0, "pct": 100},
            },
        }),
        encoding="utf-8",
    )
    pct, gaps, err = runner_reports.evaluate_json_coverage(summary, tmp_path, WHOLE_SCOPE, _FULL_PCT)
    assert err == ""
    assert pct == _SEVENTY_FIVE_PCT
    assert any("branches=75.0%" in row for row in gaps)

    scope = _group_scope(("src/a.ts", "src/unexecuted.ts"))
    pct, gaps, err = runner_reports.evaluate_json_coverage(summary, tmp_path, scope, _FULL_PCT)
    assert err == ""
    assert pct == 0.0
    assert any("not executed" in row for row in gaps)

    clean_summary = tmp_path / "clean.json"
    clean_summary.write_text(
        json.dumps({
            "total": {
                "lines": {"total": 2, "covered": 2, "pct": 100},
                "branches": {"total": 2, "covered": 2, "pct": 100},
                "functions": {"total": 1, "covered": 1, "pct": 100},
                "statements": {"total": 2, "covered": 2, "pct": 100},
            },
            str(tmp_path / "src" / "a.ts"): {
                "lines": {"total": 2, "covered": 2, "pct": 100},
                "branches": {"total": 2, "covered": 2, "pct": 100},
                "functions": {"total": 1, "covered": 1, "pct": 100},
                "statements": {"total": 2, "covered": 2, "pct": 100},
            },
        }),
        encoding="utf-8",
    )
    pct, gaps, err = runner_reports.evaluate_json_coverage(
        clean_summary, tmp_path, _group_scope(("src/a.ts",)), _FULL_PCT,
    )
    assert (pct, gaps, err) == (_FULL_PCT, (), "")


def test_parse_flutter_events_and_lcov_coverage(tmp_path: Path) -> None:
    """Flutter NDJSON events and LCOV files report stats, durations and line ranges."""
    events = "\n".join([
        "plain noise",
        "{bad json",
        json.dumps({"type": "allSuites", "count": 2}),
        json.dumps({"type": "suite", "suite": {"id": 0, "path": str(tmp_path / "test" / "a_test.dart")}}),
        json.dumps({
            "type": "testStart",
            "time": 100,
            "test": {"id": 1, "suiteID": 0, "name": "loading", "metadata": {"skip": False}},
        }),
        json.dumps({"type": "testDone", "time": 200, "testID": 1, "result": "success", "hidden": True}),
        json.dumps({
            "type": "testStart",
            "time": 200,
            "test": {"id": 2, "suiteID": 0, "name": "ok", "metadata": {"skip": False}},
        }),
        json.dumps({"type": "testDone", "time": 450, "testID": 2, "result": "success", "hidden": False}),
        json.dumps({
            "type": "testStart",
            "time": 450,
            "test": {"id": 3, "suiteID": 0, "name": "fail", "metadata": {"skip": False}},
        }),
        json.dumps({"type": "error", "testID": 3, "error": "Expected 1", "stackTrace": "line 10"}),
        json.dumps({"type": "testDone", "time": 500, "testID": 3, "result": "failure", "hidden": False}),
        json.dumps({
            "type": "testStart",
            "time": 500,
            "test": {"id": 4, "suiteID": 0, "name": "skipped", "metadata": {"skip": True}},
        }),
        json.dumps({"type": "testDone", "time": 510, "testID": 4, "result": "success", "hidden": False}),
        json.dumps({"type": "testDone", "time": 520, "testID": 999, "result": "failure", "hidden": False}),
        json.dumps({"type": "other"}),
        json.dumps({"type": "done", "success": False}),
    ])
    stats, failures, completed = runner_reports.parse_flutter_events(events, tmp_path)
    assert completed is True
    assert stats.total == _TWO_DONE + 2
    assert stats.done == _TWO_DONE + 2
    assert stats.failed == _TWO_FAILED
    assert stats.failed_ids == ["test/a_test.dart::fail"]
    assert stats.durations == {"test/a_test.dart::ok": _QUARTER_SEC}
    assert any("Expected 1" in block for block in failures)

    lcov = tmp_path / "lcov.info"
    pct, _, err = runner_reports.evaluate_lcov_coverage(lcov, tmp_path, WHOLE_SCOPE, ())
    assert pct is None
    assert "unusable" in err

    lcov.write_text(
        "DA:1,1\n"
        f"SF:{tmp_path / 'lib' / 'a.dart'}\n"
        "DA:1,1\nDA:2,0\nDA:3,0\nDA:5,0\nDA:bad,1\nDA:6\n"
        "OTHER:line\n"
        "end_of_record\n"
        f"SF:{tmp_path / 'lib' / 'b.dart'}\n"
        "DA:1,1\nDA:2,1\n"
        "end_of_record\n"
        f"SF:{tmp_path / 'lib' / 'c.dart'}\n"
        "LF:2\nLH:1\n"
        "end_of_record\n"
        f"SF:{tmp_path / 'lib' / 'empty.dart'}\n"
        "end_of_record\n"
        f"SF:{tmp_path / 'lib' / 'gen.g.dart'}\n"
        "LF:1\nLH:0\nend_of_record\n",
        encoding="utf-8",
    )
    omits = group_patterns.compile_patterns(("**/*.g.dart",))
    pct, gaps, err = runner_reports.evaluate_lcov_coverage(lcov, tmp_path, WHOLE_SCOPE, omits)
    assert err == ""
    assert pct is not None
    assert pct < _FULL_PCT
    assert "lib/a.dart 25.0% missing: 2-3, 5" in gaps
    assert "lib/c.dart 50.0%" in gaps
    assert runner_reports.evaluate_lcov_coverage(lcov, tmp_path, _group_scope(("lib/b.dart",)), omits) == (
        _FULL_PCT, (), "",
    )
    pct_cap, _, _ = runner_reports.evaluate_lcov_coverage(
        lcov, tmp_path, _group_scope(("lib/empty.dart", "lib/b.dart")), omits,
    )
    assert pct_cap == _FULL_PCT
    # Trigger >=100.0 cap when rounding / tiny unexecuted line occurs with LF=0
    lcov_tiny = tmp_path / "tiny.info"
    big_hits = "\n".join(f"DA:{idx},1" for idx in range(1, 20))
    lcov_tiny.write_text(
        f"SF:{tmp_path / 'lib' / 'big.dart'}\n{big_hits}\nend_of_record\n"
        f"SF:{tmp_path / 'lib' / 'tiny.dart'}\nLF:0\nLH:0\nend_of_record\n",
        encoding="utf-8",
    )
    pct_tiny, _, _ = runner_reports.evaluate_lcov_coverage(
        lcov_tiny, tmp_path, _group_scope(("lib/big.dart", "lib/tiny.dart")), omits,
    )
    assert pct_tiny == _FULL_PCT

    pct, gaps, err = runner_reports.evaluate_lcov_coverage(
        lcov, tmp_path, _group_scope(("lib/a.dart", "lib/missing.dart")), omits,
    )
    assert err == ""
    assert pct is not None
    assert pct < _FULL_PCT
    assert any("not executed" in row for row in gaps)

    empty_lcov = tmp_path / "empty.info"
    empty_lcov.write_text("", encoding="utf-8")
    pct, _, err = runner_reports.evaluate_lcov_coverage(empty_lcov, tmp_path, WHOLE_SCOPE, omits)
    assert pct is None
    assert "no source files" in err
