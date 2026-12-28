"""Record the native checks of the release lifecycle on a real kernel, outside pytest.

Step 10 of v0.14.0 build-release-lifecycle (plan decision Q03). Started by hand
and never imported by a test, from the project root:

    python -m tests.unit.tools.release_workflow.lifecycle_native_checks --milestone step-10
        --output tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json

It holds the catalog, the runner and the record; the scenarios are in
`lifecycle_native_scenarios.py`. `--milestone` selects the cumulative due set,
and later steps add theirs. Step 11 adds complete releases, whose scenarios are in
`lifecycle_native_releases.py`, with the snapshot Step 12 adds: record them with
`--milestone step-12`. Step 13 adds no check, but binds the modules that count and
list the engine files, which every build and every validated release now runs.
Step 14 adds the milestone `final`: the aliases, a real prompt, linked worktrees,
the fetch, hooks and signatures, with every earlier check on the final sources.

Each check runs in its own process, this module started with `--run-check`,
through `run_contained` with the check's bound as deadline: a check that stalls
is ended with everything it started, and recorded `timed-out`. The
`recorder_timeout` entry shows that on a runner that stalls on purpose, whose
helper child is alive at the bound and ended after it.

The record holds each outcome, the expected and observed observation, the bound,
the duration and the LF-normalized SHA-256 of the sources the check exercises,
with the commit, the Windows build and the architecture. It is written with
sorted keys and LF endings, and refused when it holds a host path.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import re
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

from tests.unit.tools.release_workflow import lifecycle_native_aliases as aliases
from tests.unit.tools.release_workflow import lifecycle_native_console as console
from tests.unit.tools.release_workflow import lifecycle_native_releases as releases
from tests.unit.tools.release_workflow import (
    lifecycle_native_repositories as repositories,
)
from tests.unit.tools.release_workflow import lifecycle_native_scenarios as scenarios
from tests.unit.tools.release_workflow import lifecycle_native_signing as signing
from tests.unit.tools.release_workflow.git_cliff_native_probes import (
    KERNEL,
    SETTLE,
    Observed,
)
from tools.release_workflow.windows_child import (
    ChildRequest,
    ContainmentError,
    run_contained,
)

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

ROOT = scenarios.ROOT
_MODULE = "tests.unit.tools.release_workflow.lifecycle_native_checks"
_MILESTONES = ("step-10", "step-11", "step-12", "final")
_HOST_PATH = re.compile(r"[A-Za-z]:[\\/]\S*|[\\/](?:Users|home)[\\/]\S*")
_TESTS = "tests/unit/tools/release_workflow"
_RELEASE = "tools/release_workflow"
_RECORDER = tuple(f"{_TESTS}/lifecycle_native_{name}.py" for name in ("checks", "scenarios", "releases", "aliases", "console", "repositories", "signing"))
_LAUNCHER = (*_RECORDER, "bin/release_workflow.bat", f"{_RELEASE}/lifecycle/handoff.py")
_BUILD = (*_LAUNCHER, f"{_TESTS}/lifecycle_consuming_project/build.bat")
_ENGINE = (*_BUILD, f"{_RELEASE}/bootstrap.py", f"{_RELEASE}/executable_inputs.py", f"{_RELEASE}/cli.py", f"{_RELEASE}/results.py",
           f"{_RELEASE}/process_ancestry.py", f"{_RELEASE}/lifecycle/pre.py", f"{_RELEASE}/lifecycle/owner.py", f"{_RELEASE}/lifecycle/words.py",
           f"{_RELEASE}/lifecycle/post.py", f"{_RELEASE}/lifecycle/pending.py", f"{_RELEASE}/lifecycle/inventory.py")
_SETTLED = (*_ENGINE, *(f"{_RELEASE}/lifecycle/{name}.py" for name in (
    "validation", "annotation", "preparation", "restoration", "recover", "record", "transaction", "cleanup")))
_SNAPSHOT = (*_SETTLED, f"{_RELEASE}/inputs.py", f"{_RELEASE}/version_transition.py", *(f"{_RELEASE}/lifecycle/{name}.py" for name in (
    "snapshot", "snapshot_inputs", "trusted_context", "preflight", "committer")))
_ALIAS = ("bin/release_alias.bat", "bin/release.doskey", f"{_RELEASE}/lifecycle/build_route.py")
_WRITTEN = (*_SETTLED, *(f"{_RELEASE}/{name}.py" for name in ("git_index", "git_objects", "git_queries", "git_refs", "repository_mutex")),
            f"{_RELEASE}/signing_batch.sh", *(f"{_RELEASE}/lifecycle/{name}.py" for name in ("preflight", "committer", "trusted_context", "tooling_minimum")))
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
_ROOT_REFUSED: dict[str, object] = dict.fromkeys(("empty", "blank", "two-roots", "blank-before", "blank-after", "semicolon-before", "semicolon-after",
                                                 "relative", "unreadable", "missing", "build-directory"), 1)
_BUILDS = [f"build-{status}" for status in ("-1", "0", "1", "2", "3", "4", "9009")]
_TYPED: dict[str, object] = {"status": "3", "arguments": [], "version": "1.2.0-SNAPSHOT", "directories_left": 0}
_NOT_BUILT: dict[str, object] = {"status": "2", "arguments": None, "version": None, "directories_left": 0}
_UNPLUGGED: dict[str, object] = {"status": 2, "names_the_folder": True, "warnings": 1, "version": None, "arguments": None, "unchanged": True}
_TITLED: dict[str, object] = {"status": 0, "title_at_the_gate": True, "marker": False, "title_in_the_tag": False}
_SIGNED: dict[str, object] = {"status": 0, "in_time": True, "verified": True, "tag_signed": False, "names_the_agent": False, "after": _VALIDATED}
_NOT_FETCHED: dict[str, object] = {"status": 2, "tags_changed": False, "remote_refs": False, "fetch_head": False, "names_the_minimum": True, "trailer": False,
                                   "project_tags": []}
_STALLED = "stalled-runner"
_STALL_BOUND = 3
_STALL_SECONDS = 120
_ABOUT = ("Native checks of the v0.14.0 build-release-lifecycle batch files and engine, written by "
          "tests/unit/tools/release_workflow/lifecycle_native_checks.py on a real kernel with temporary repositories. A check passes when its "
          "observation equals its expectation within its bound; sources holds the LF-normalized SHA-256 of every repository file the check "
          "exercises.")


@dataclass(frozen=True)
class _Check:
    """One native check: its milestone, expected observation, bound, sources and run."""

    identifier: str
    milestone: str
    expected: dict[str, object]
    bound: float
    sources: tuple[str, ...]
    run: Callable[[Path], dict[str, object]]


_CHECKS = (
    _Check("launcher-output-forms", "step-10", {"off": _FORMS, "on": _FORMS, "home_unchanged": True}, 90, _LAUNCHER, scenarios.check_output_forms),
    _Check("launcher-boundary", "step-10",
           {"whole-off": _CALLED, "whole-on": _CALLED, "truncated-off": {**_CALLED, "status": 1}, "truncated-on": {**_CALLED, "status": 1, "version": ""}},
           60, _LAUNCHER, scenarios.check_boundary),
    _Check("launcher-other-commands", "step-10",
           {"output_is_the_engines": True, "status": "0", "codepage_after": "437", "variables_left": [], "directories_left": 0}, 60, _ENGINE,
           scenarios.check_other_commands),
    _Check("build-owner", "step-10",
           {"build": _GATED, "awkward": _GATED, "refused-snapshot": {"status": 2, "gate": False, "home": False},
            "outside-a-build": {"status": 0, "owner_known": [False]}}, 60, _ENGINE, scenarios.check_owner),
    _Check("build-arguments", "step-10",
           {"arrived_unchanged": ["words", "spaces", "empty", "backslash", "punctuation", "star", "accent", "must-fail"],
            "refused": ["ampersand", "caret", "escaped-quote", "exclamation", "greater", "less", "odd-quote", "percent", "pipe", "quoted-ampersand"],
            "reached_the_gate": [], "markers": [], "directories_left": []}, 90, _ENGINE, scenarios.check_arguments),
    _Check("build-argument-check", "step-10",
           dict.fromkeys(("missing-capture", "empty-capture", "cut-capture", "no-directory", "absent-checker", "failing-checker"), _CHECK_REFUSED),
           60, _BUILD, scenarios.check_argument_check),
    _Check("launcher-post-status", "step-11",
           {"ordinary": _ORDINARY, "released": {form: [0, 1, 2, 3, 2] for form in ("handoff", "option-first", "option-last", "option-joined")},
            "codepages_after": ["437"], "variables_left": []}, 60, _LAUNCHER, releases.check_post_status),
    _Check("release-gate", "step-11",
           {"green": {"status": 0, "tests": ["test_dummy"], "after": _VALIDATED}, "none-failed": {"status": 0, "tests": [], "after": _VALIDATED},
            "red": {"status": 1, "tests": ["test_dummy"], "after": _RESTORED}}, 90, _SETTLED, releases.check_release_gate),
    _Check("release-killed", "step-11",
           {"after": _RELEASED, "gate_version": "1.2.0", "retry": 2, "after_retry": _RELEASED, "recover": 1, "recovered": _RESTORED},
           60, _SETTLED, releases.check_killed),
    _Check("post-unavailable", "step-11",
           {"release": {"status": 2, "after": _RELEASED, "recover": 1, "recovered": _RESTORED}, "green": 1, "red": 3}, 60, _SETTLED, releases.check_unavailable),
    _Check("release-retry", "step-11",
           {"unvalidated": {"build": 1, "after": {**_EDITED, "record": "unvalidated"}, "conflict": 2, "again": 1, "repaired": 0, "finished": _VALIDATED},
            "incomplete": {"build": 3, "conflict": 2, "again": 3, "after": {**_EDITED, "record": "restoration-incomplete"}}}, 60, _SETTLED, releases.check_retry),
    _Check("build-snapshot", "step-12",
           {"release": {"status": 0, "gate_version": "1.2.0", "gate_title": False, "after": _VALIDATED}, "snapshot": {"status": 0, **_NO_GATE},
            "again": {"status": 2, **_NO_GATE},
            "build": {"status": 0, "gate_version": "1.3.0-SNAPSHOT", "gate_title": True, "after": _COMMITTED}}, 90, _SNAPSHOT, releases.check_snapshot),
    _Check("alias-root-channel", "final",
           {"refused": _ROOT_REFUSED, "engine": [1, 2, 3, 1], "words_refused": [2, 2], "called": [*_BUILDS, "words"], "statuses": [0, 1, 2, 3, 4, 9009, -1],
            "words": ['[rel_x "a b" --x="c  d" (e) ;f]'], "no_words": ["[]"], "codepages": ["437"], "left": []}, 60, (*_RECORDER, "bin/release_alias.bat"), aliases.check_root_channel),
    _Check("typed-aliases", "final",
           {"words": {**_TYPED, "arguments": ["-k", "x y", "-q2"]}, "refused": _NOT_BUILT, "gate-status": _TYPED, "version": "0", "no-alias": True, "marker": False,
            "snapshot": {**_NOT_BUILT, "status": "0"}, "build-after": {**_TYPED, "version": "1.3.0-SNAPSHOT"}, "outside": _NOT_BUILT,
            "other_project_built": False}, 90, (*_SNAPSHOT, *_ALIAS), console.check_typed_aliases),
    _Check("missing-tooling", "final",
           {"build": {**_UNPLUGGED, "status": 4, "version": "1.2.0-SNAPSHOT", "arguments": ["-k", "name"]}, "release": _UNPLUGGED, "second-word": _UNPLUGGED,
            "snapshot": _UNPLUGGED}, 60, _BUILD, aliases.check_missing_tooling),
    _Check("batch-title", "final",
           {"build": _TITLED, "delayed": _TITLED, "release": {**_TITLED, "title_in_the_tag": True}}, 60, _SETTLED, repositories.check_title),
    _Check("project-hooks", "final",
           {"green": ["reference-transaction"], "red": ["reference-transaction"]}, 60, _WRITTEN, repositories.check_hooks),
    _Check("linked-race", "final",
           {"release-first": {"release": 0, "snapshot": 2, "linked": "1.1.0-SNAPSHOT", "after": _VALIDATED},
            "snapshot-first": {"release": 0, "snapshot": 0, "linked": "1.2.0-SNAPSHOT", "after": _VALIDATED},
            "together": {"release": 0, "snapshot_agrees": True, "tags": ["v1.2.0"], "after": _VALIDATED}}, 90, (*_WRITTEN, f"{_RELEASE}/lifecycle/snapshot.py"), repositories.check_race),
    _Check("tooling-fetch", "final",
           {"sufficient": {**_NOT_FETCHED, "status": 0, "tags_changed": True, "names_the_minimum": False, "trailer": True, "project_tags": ["v1.2.0"]},
            "no-upstream": _NOT_FETCHED, "refused-update": _NOT_FETCHED}, 90, _WRITTEN, repositories.check_fetch),
    _Check("release-interrupted", "final",
           {"asked": True, "interrupted": True, "pending": _RELEASED, "recover": "1", "recovered": _RESTORED, "as_before": True, "again": "0"}, 60, (*_SETTLED, *_ALIAS), console.check_interrupted),
    _Check("signed-release", "final",
           {"ssh": _SIGNED, "openpgp": _SIGNED, "homes_left": [],
            "ssh-not-held": {**_SIGNED, "status": 2, "verified": False, "names_the_agent": True, "after": "nothing"},
            "openpgp-uncached": {**_SIGNED, "status": 1, "verified": False, "after": _RESTORED}}, 90, _WRITTEN, signing.check_signing),
)


def _run_check(identifier: str, scratch: Path, output: Path) -> int:
    """Runner mode: run one check and write its observation or failure; the stall check never returns."""
    if identifier == _STALLED:
        helper = subprocess.Popen([sys.executable, "-I", "-c", "import time; time.sleep(120)"])  # noqa: S603
        output.write_text(str(helper.pid), encoding="utf-8")
        time.sleep(_STALL_SECONDS)
        return 1
    check = next(check for check in _CHECKS if check.identifier == identifier)
    try:
        report: dict[str, object] = {"observed": check.run(scratch)}
    except (subprocess.TimeoutExpired, TimeoutError) as error:
        report = {"outcome": "timed-out", "reason": _HOST_PATH.sub("<path>", str(error))}
    except Exception as error:  # noqa: BLE001 - a check that cannot run is recorded, never raised
        report = {"outcome": "cannot-run", "reason": _HOST_PATH.sub("<path>", f"{type(error).__name__}: {error}")}
    output.write_text(json.dumps(report), encoding="utf-8")
    return 0


def _runner(identifier: str, scratch: Path, output: Path, bound: float, api: Observed | None = None) -> tuple[bool, str]:
    """Run a check in its own runner process, contained and ended job-wide at its bound; return expiry and stderr."""
    request = ChildRequest(Path(sys.executable), ("-m", _MODULE, "--run-check", identifier, str(scratch), str(output)), cwd=ROOT,
                           deadline=bound)
    outcome = run_contained(request, api=api)
    return outcome.timed_out, outcome.stderr.decode("utf-8", "replace")[-400:]


def _digest(path: str) -> str:
    """Hash a repository file with LF line endings."""
    return hashlib.sha256((ROOT / path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _outcome(check: _Check, scratch: Path) -> tuple[str, dict[str, object], dict[str, str]]:
    """Run a check under its bound and read its outcome, observation and details."""
    result = scratch / "result.json"
    try:
        timed_out, errors = _runner(check.identifier, scratch, result, check.bound)
    except ContainmentError as error:
        return "cannot-run", {}, {"reason": _HOST_PATH.sub("<path>", str(error))}
    if timed_out:
        return "timed-out", {}, {"reason": f"the check runner was ended job-wide at its {check.bound} s bound"}
    if not result.exists():
        return "cannot-run", {}, {"reason": _HOST_PATH.sub("<path>", errors) or "the check runner wrote no result"}
    report = json.loads(result.read_text(encoding="utf-8"))
    if "observed" not in report:
        return report["outcome"], {}, {"reason": report["reason"]}
    return ("passed" if report["observed"] == check.expected else "failed"), report["observed"], {}


def _record(check: _Check) -> dict[str, object]:
    """Run one check in its own scratch directory and runner process, and record its outcome."""
    start = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="lifecycle-native-", ignore_cleanup_errors=True) as scratch:
        outcome, observed, details = _outcome(check, Path(scratch))
    duration = round(time.monotonic() - start, 3)
    if outcome == "passed" and duration > check.bound:
        outcome = "timed-out"
    return {"id": check.identifier, "outcome": outcome, "expected": check.expected, "observed": observed, "details": details,
            "bound_seconds": check.bound, "duration_seconds": duration, "sources": {path: _digest(path) for path in check.sources}}


def _demonstrate_timeout() -> dict[str, object]:
    """Run a deliberately stalled runner with a helper child: alive at the bound, the whole tree ended after it."""
    seen: dict[str, Any] = {}
    start = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="lifecycle-native-", ignore_cleanup_errors=True) as scratch:
        pid_file = Path(scratch) / "stalled.pid"

        def before_terminate() -> None:
            seen["handle"] = KERNEL.open_process(int(pid_file.read_text(encoding="utf-8")))
            seen["alive"] = KERNEL.alive(seen["handle"])

        observed = Observed(before_terminate)
        timed_out, _errors = _runner(_STALLED, Path(scratch), pid_file, _STALL_BOUND, observed)
        observed.raise_hook_error()
        ended = KERNEL.ended(seen["handle"], SETTLE)
    return {"bound_seconds": _STALL_BOUND, "duration_seconds": round(time.monotonic() - start, 3),
            "observed": {"timed_out": timed_out, "helper_alive_at_bound": seen["alive"], "helper_tree_ended": ended}}


def main(argv: Sequence[str] | None = None) -> int:
    """Run the due checks of a milestone and write the record, or run one check runner."""
    parser = argparse.ArgumentParser(description="Record the native checks of the release lifecycle.")
    parser.add_argument("--milestone", choices=_MILESTONES)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--run-check", help=argparse.SUPPRESS)
    parser.add_argument("runner_arguments", nargs="*", help=argparse.SUPPRESS)
    arguments = parser.parse_args(argv)
    if arguments.run_check:
        return _run_check(arguments.run_check, Path(arguments.runner_arguments[0]), Path(arguments.runner_arguments[1]))
    if arguments.milestone is None or arguments.output is None:
        parser.error("--milestone and --output are required")
    return _record_milestone(arguments.milestone, Path(arguments.output))


def _record_milestone(milestone: str, output: Path) -> int:
    """Run the due checks of a milestone and the timeout demonstration, then write the record."""
    position = _MILESTONES.index(milestone)
    checks = [_record(check) for check in _CHECKS if _MILESTONES.index(check.milestone) <= position]
    timeout = _demonstrate_timeout()
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()  # noqa: S603, S607
    record = {"format": 1, "about": _ABOUT, "milestone": milestone, "commit": commit,
              "host": {"windows_build": platform.version(), "architecture": platform.machine()}, "checks": checks,
              "recorder_timeout": timeout}
    text = json.dumps(record, indent=2, sort_keys=True) + "\n"
    if _HOST_PATH.search(text) is not None:
        msg = "the record still holds a host path; nothing was written"
        raise SystemExit(msg)
    output.write_bytes(text.encode("utf-8"))
    for check in checks:
        sys.stdout.write(f"{check['outcome']:>10}  {check['duration_seconds']:>7.3f} s  {check['id']}\n")
    sys.stdout.write(f"  timeout:  {timeout['duration_seconds']:>7.3f} s  {timeout['observed']}\n")
    return 0 if all(check["outcome"] == "passed" for check in checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())


# eof
