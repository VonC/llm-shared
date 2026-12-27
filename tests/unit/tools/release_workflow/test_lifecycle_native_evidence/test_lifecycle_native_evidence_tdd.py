"""The committed native record of the lifecycle passes every check due at its milestone, for the current sources.

Step 10 of v0.14.0 build-release-lifecycle (plan decision Q03). The record
`lifecycle_checks.v1.json` is written by `lifecycle_native_checks.py`, started by
hand; no test starts a process or imports the recorder. The catalog below repeats
what each check must observe, so an expectation changed in the recorder alone is
found. Each due check needs the outcome `passed`, that observation, a duration
within its bound, and the LF-normalized SHA-256 of every file it exercises as the
file is now. Records broken in memory are each refused. Step 11 records complete
releases, and the milestone `step-11`; Step 12 the snapshot after one, and `step-12`.
Step 13 binds the modules that count and list the engine files.
"""

from __future__ import annotations

import copy
import hashlib
import json
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

_ROOT = Path(__file__).resolve().parents[5]
_RECORD = Path(__file__).with_name("lifecycle_checks.v1.json")
_MILESTONES = ("step-10", "step-11", "step-12")
_HOST_PATH = re.compile(r"[A-Za-z]:[\\/]|[\\/](?:Users|home)[\\/]")
_COMMIT = re.compile(r"[0-9a-f]{40}")
_NAME_LENGTH = 3
_TIMEOUT_BOUND = 3
_TIMEOUT_LIMIT = 15
_TIMEOUT_EXPECTED = {"timed_out": True, "helper_alive_at_bound": True, "helper_tree_ended": True}
_TESTS = "tests/unit/tools/release_workflow"
_RELEASE = "tools/release_workflow"
_RECORDER = (f"{_TESTS}/lifecycle_native_checks.py", f"{_TESTS}/lifecycle_native_scenarios.py", f"{_TESTS}/lifecycle_native_releases.py")
_LAUNCHER = (*_RECORDER, "bin/release_workflow.bat", f"{_RELEASE}/lifecycle/handoff.py")
_BUILD = (*_LAUNCHER, f"{_TESTS}/lifecycle_consuming_project/build.bat")
_ENGINE = (*_BUILD, f"{_RELEASE}/bootstrap.py", f"{_RELEASE}/executable_inputs.py", f"{_RELEASE}/cli.py", f"{_RELEASE}/results.py",
           f"{_RELEASE}/process_ancestry.py", f"{_RELEASE}/lifecycle/pre.py", f"{_RELEASE}/lifecycle/owner.py", f"{_RELEASE}/lifecycle/words.py",
           f"{_RELEASE}/lifecycle/post.py", f"{_RELEASE}/lifecycle/pending.py", f"{_RELEASE}/lifecycle/inventory.py")
_SETTLED = (*_ENGINE, *(f"{_RELEASE}/lifecycle/{name}.py" for name in (
    "validation", "annotation", "preparation", "restoration", "recover", "record", "transaction", "cleanup")))
_SNAPSHOT = (*_SETTLED, f"{_RELEASE}/inputs.py", f"{_RELEASE}/version_transition.py", *(f"{_RELEASE}/lifecycle/{name}.py" for name in (
    "snapshot", "snapshot_inputs", "trusted_context", "preflight", "committer")))
_FORMS: dict[str, object] = {"called": ["transaction", "build"], "refused": 26, "unexpected": [], "codepages_after": ["437"], "variables_left": [],
                             "directories_left": []}
_CALLED: dict[str, object] = {"status": 0, "version": "called", "codepage_after": "437", "variables_left": [], "directories_left": []}
_CHECK_REFUSED: dict[str, object] = {"status": 2, "gate": False, "directories_left": 0}
_GATED: dict[str, object] = {"gate_arguments": [], "version": "1.2.0-SNAPSHOT", "owner_runs_the_gate": True, "status": 0}
_ENGINES = 5
_ORDINARY: dict[str, object] = {"0": [0, 1, 1, 1, 1], "2": [2] * _ENGINES, "3": [3] * _ENGINES, **dict.fromkeys(("1", "4", "9009", "-1"), [1] * _ENGINES)}
_START: dict[str, object] = {"version": "1.2.0-SNAPSHOT", "commits": 1, "tag": "none", "clean": True}
_RELEASED: dict[str, object] = {"version": "1.2.0", "commits": 2, "tag": "unvalidated", "clean": True, "record": "awaiting-gate"}
_VALIDATED = {**_RELEASED, "tag": "valid", "record": "validated"}
_RESTORED = {**_START, "record": "restored"}
_EDITED = {**_RELEASED, "version": "mine", "clean": False}
_COMMITTED: dict[str, object] = {"version": "1.3.0-SNAPSHOT", "commits": 3, "tag": "valid", "clean": True, "record": "committed"}
_NO_GATE: dict[str, object] = {"gate_version": None, "gate_title": False, "after": _COMMITTED}


@dataclass(frozen=True)
class _Due:
    """A check of the catalog: its milestone, expected observation, bound in seconds and exercised sources."""

    milestone: str
    expected: dict[str, object]
    bound: float
    sources: tuple[str, ...]


_CHECKS = {
    "launcher-output-forms": _Due("step-10", {"off": _FORMS, "on": _FORMS, "home_unchanged": True}, 90, _LAUNCHER),
    "launcher-boundary": _Due("step-10",
           {"whole-off": _CALLED, "whole-on": _CALLED, "truncated-off": {**_CALLED, "status": 1}, "truncated-on": {**_CALLED, "status": 1, "version": ""}},
           60, _LAUNCHER),
    "launcher-other-commands": _Due("step-10",
           {"output_is_the_engines": True, "status": "0", "codepage_after": "437", "variables_left": [], "directories_left": 0}, 60, _ENGINE),
    "build-owner": _Due("step-10",
           {"build": _GATED, "awkward": _GATED, "refused-snapshot": {"status": 2, "gate": False, "home": False},
            "outside-a-build": {"status": 0, "owner_known": [False]}}, 60, _ENGINE),
    "build-arguments": _Due("step-10",
           {"arrived_unchanged": ["words", "spaces", "empty", "backslash", "punctuation", "star", "accent", "must-fail"],
            "refused": ["ampersand", "caret", "escaped-quote", "exclamation", "greater", "less", "odd-quote", "percent", "pipe", "quoted-ampersand"],
            "reached_the_gate": [], "markers": [], "directories_left": []}, 90, _ENGINE),
    "build-argument-check": _Due("step-10",
           dict.fromkeys(("missing-capture", "empty-capture", "cut-capture", "no-directory", "absent-checker", "failing-checker"), _CHECK_REFUSED),
           60, _BUILD),
    "launcher-post-status": _Due("step-11",
           {"ordinary": _ORDINARY, "released": {form: [0, 1, 2, 3, 2] for form in ("handoff", "option-first", "option-last", "option-joined")},
            "codepages_after": ["437"], "variables_left": []}, 60, _LAUNCHER),
    "release-gate": _Due("step-11",
           {"green": {"status": 0, "tests": ["test_dummy"], "after": _VALIDATED}, "none-failed": {"status": 0, "tests": [], "after": _VALIDATED},
            "red": {"status": 1, "tests": ["test_dummy"], "after": _RESTORED}}, 90, _SETTLED),
    "release-killed": _Due("step-11",
           {"after": _RELEASED, "gate_version": "1.2.0", "retry": 2, "after_retry": _RELEASED, "recover": 1, "recovered": _RESTORED},
           60, _SETTLED),
    "post-unavailable": _Due("step-11",
           {"release": {"status": 2, "after": _RELEASED, "recover": 1, "recovered": _RESTORED}, "green": 1, "red": 3}, 60, _SETTLED),
    "release-retry": _Due("step-11",
           {"unvalidated": {"build": 1, "after": {**_EDITED, "record": "unvalidated"}, "conflict": 2, "again": 1, "repaired": 0, "finished": _VALIDATED},
            "incomplete": {"build": 3, "conflict": 2, "again": 3, "after": {**_EDITED, "record": "restoration-incomplete"}}}, 60, _SETTLED),
    "build-snapshot": _Due("step-12",
           {"release": {"status": 0, "gate_version": "1.2.0", "gate_title": False, "after": _VALIDATED}, "snapshot": {"status": 0, **_NO_GATE},
            "again": {"status": 2, **_NO_GATE},
            "build": {"status": 0, "gate_version": "1.3.0-SNAPSHOT", "gate_title": True, "after": _COMMITTED}}, 90, _SNAPSHOT),
}

type Record = dict[str, Any]


def _due(milestone: str) -> list[str]:
    """Return the checks due at a milestone: its own and those of every earlier one."""
    position = _MILESTONES.index(milestone)
    return [identifier for identifier, check in _CHECKS.items() if _MILESTONES.index(check.milestone) <= position]


def _check_refusals(check: Mapping[str, Any], due: _Due, digests: Mapping[str, str]) -> list[str]:
    """Return why one recorded check does not prove its catalog entry."""
    reasons = [] if check.get("outcome") == "passed" else [f"outcome {check.get('outcome')}"]
    if check.get("expected") != due.expected or check.get("observed") != due.expected:
        reasons.append("observation")
    duration = check.get("duration_seconds")
    if check.get("bound_seconds") != due.bound or not isinstance(duration, (int, float)) or not 0 <= duration <= due.bound:
        reasons.append("duration")
    if check.get("sources") != {path: digests[path] for path in due.sources}:
        reasons.append("stale source digest")
    return reasons


def refusals(record: Mapping[str, Any], digests: Mapping[str, str]) -> list[str]:
    """Return every reason the record does not pass its milestone; empty when it passes."""
    milestone = record.get("milestone")
    if milestone not in _MILESTONES:
        return [f"unknown milestone {milestone!r}"]
    reasons = [] if _COMMIT.fullmatch(str(record.get("commit", ""))) else ["commit"]
    host = record.get("host", {})
    if set(host) != {"windows_build", "architecture"} or not all(host.values()):
        reasons.append("host facts")
    checks = {check.get("id"): check for check in record.get("checks", [])}
    for identifier in _due(str(milestone)):
        found = [f"missing {identifier}"] if identifier not in checks else [
            f"{identifier}: {reason}" for reason in _check_refusals(checks[identifier], _CHECKS[identifier], digests)]
        reasons.extend(found)
    return reasons + _timeout_refusals(record.get("recorder_timeout", {}))


def _timeout_refusals(timeout: Mapping[str, Any]) -> list[str]:
    """Return why the runner that stalls on purpose does not prove the bound of the recorder."""
    duration = timeout.get("duration_seconds")
    proven = (timeout.get("observed") == _TIMEOUT_EXPECTED and timeout.get("bound_seconds") == _TIMEOUT_BOUND
              and isinstance(duration, (int, float)) and _TIMEOUT_BOUND <= duration <= _TIMEOUT_LIMIT)
    return [] if proven else ["recorder timeout"]


@pytest.fixture(scope="session")
def digests() -> dict[str, str]:
    """Hash every source a check exercises with LF line endings, once per session."""
    return {path: hashlib.sha256((_ROOT / path).read_bytes().replace(b"\r\n", b"\n")).hexdigest() for path in _SNAPSHOT}


@pytest.fixture(scope="session")
def record() -> Record:
    """Read the committed record once per session."""
    return json.loads(_RECORD.read_bytes())


def test_the_committed_record_passes_its_milestone(record: Record, digests: dict[str, str]) -> None:
    """Every due check passed, as expected, within its bound, against the current sources."""
    assert (record["format"], record["milestone"]) == (1, "step-12")
    assert refusals(record, digests) == []


def test_the_record_holds_no_path_user_or_host_name(record: Record) -> None:
    """Only the build and the architecture describe the host."""
    text = json.dumps(record)
    assert _HOST_PATH.search(text) is None
    names = [os.environ.get(variable, "") for variable in ("USERNAME", "COMPUTERNAME")]
    assert not [name for name in names if len(name) >= _NAME_LENGTH and name.lower() in text.lower()]


def _set(path: tuple[str | int, ...], value: object) -> Callable[[Record], None]:
    """Return a change that replaces one nested value of a record."""
    def change(record: Record) -> None:
        target: Any = record
        for key in path[:-1]:
            target = target[key]
        target[path[-1]] = value
    return change


def _drop_first(record: Record) -> None:
    """Remove the first due check."""
    del record["checks"][0]


def _valid(digests: Mapping[str, str]) -> Record:
    """Build a passing record in memory from the catalog."""
    checks = [{"id": identifier, "outcome": "passed", "expected": due.expected, "observed": due.expected, "bound_seconds": due.bound,
               "duration_seconds": due.bound / 2, "sources": {path: digests[path] for path in due.sources}} for identifier, due in _CHECKS.items()]
    return {"format": 1, "milestone": "step-12", "commit": "0" * 40, "host": {"windows_build": "10.0.26200", "architecture": "AMD64"},
            "checks": checks, "recorder_timeout": {"bound_seconds": _TIMEOUT_BOUND, "duration_seconds": 3.5, "observed": dict(_TIMEOUT_EXPECTED)}}


_FIRST = "launcher-output-forms"


@pytest.mark.parametrize(("change", "reason"), [
    (_set(("milestone",), "step-9"), "unknown milestone 'step-9'"),
    (_drop_first, f"missing {_FIRST}"),
    (_set(("checks", 0, "outcome"), "failed"), f"{_FIRST}: outcome failed"),
    (_set(("checks", 0, "outcome"), "timed-out"), f"{_FIRST}: outcome timed-out"),
    (_set(("checks", 0, "observed", "home_unchanged"), value=False), f"{_FIRST}: observation"),
    (_set(("checks", 0, "expected", "home_unchanged"), value=False), f"{_FIRST}: observation"),
    (_set(("checks", 0, "duration_seconds"), 91.0), f"{_FIRST}: duration"),
    (_set(("checks", 0, "sources", "bin/release_workflow.bat"), "0" * 64), f"{_FIRST}: stale source digest"),
    (_set(("commit",), "HEAD"), "commit"),
    (_set(("host",), {"windows_build": "10.0.26200", "architecture": "AMD64", "host": "x"}), "host facts"),
    (_set(("recorder_timeout", "observed", "helper_tree_ended"), value=False), "recorder timeout"),
    (_set(("recorder_timeout", "duration_seconds"), 16.0), "recorder timeout"),
])
def test_each_defect_refuses_the_record(digests: dict[str, str], change: Callable[[Record], None], reason: str) -> None:
    """An unknown milestone, a missing check, another outcome or observation, an overrun or a stale digest."""
    valid = _valid(digests)
    assert refusals(valid, digests) == []
    broken = copy.deepcopy(valid)
    change(broken)
    assert refusals(broken, digests) == [reason]


# eof
