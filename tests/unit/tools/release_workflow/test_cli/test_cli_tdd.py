"""Dispatch isolates Git probes while preserving real context and failure policies.

Step 1 of v0.14.0 version-sources: trailing operation tokens parse around the
options, reach a handler's argument validator and the invocation context, and
are rejected with status 2 by a handler without a validator. A validator
failure stops before any identity load or Git context creation. Step 9 ships
exactly `version` and `versions`.

Step 13 of v0.14.0 changelog-management ships `changelog` and `fixes`: their
tokens and `--accept` and `--commit-list-lines` reach the handler; a
snapshot token, a malformed version, an extra token, an unknown `fixes`
operation, either option on another handler, a lone or malformed
`--commit-list-lines` and a repeated one fail with status 2 before any
identity load or Git context creation.

Step 4 of v0.14.0 build-release-lifecycle: each lifecycle option reaches a
handler that declares it and is refused by every other one, naming the commands
that take it. Each shipped operation has one class below the tooling minimum:
writers stop, readers warn and trust no declaration. Step 14 adds `build`, which
only the alias launcher reaches.
"""

from __future__ import annotations

import io
from dataclasses import replace
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.launcher_simulation import patch_git
from tests.unit.tools.release_workflow.minimum_support import separate_world
from tools.release_workflow import cli
from tools.release_workflow.git import GitExecutionContext
from tools.release_workflow.invocation import InvocationRequest
from tools.release_workflow.lifecycle import admission
from tools.release_workflow.lifecycle.minimum_class import MinimumClass
from tools.release_workflow.results import OperationResult
from tools.release_workflow.runtime_identity import RuntimeIdentity

if TYPE_CHECKING:
    from typing import NoReturn

    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow.invocation import InvocationContext

_INVALID = 2
_TOKENS = ("set", "0.14.0")


@pytest.mark.usefixtures("read_only_git")
def test_dispatch(git_sandbox: GitSandbox, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """Native text arrives unchanged and diagnostics remain outside command data."""
    monkeypatch.setattr(cli, "stdin_is_console", lambda: False)
    payload = 'Bonjour %PATH% ^ ! & "quoted" 🐍'

    def handler(context: InvocationContext) -> OperationResult:
        assert context.payload == payload
        return OperationResult(data="result\n", diagnostics=("warning",))

    status = cli.main(
        ["probe", "--project-root", str(git_sandbox.home / "B"), "--text", payload],
        entry_kind="explicit-native", original_cwd=git_sandbox.home,
        runtime=RuntimeIdentity(git_sandbox.home, "venvs/prepared"),
        environment=git_sandbox.environment, handlers={"probe": cli.Handler(handler, requires_input=True)},
    )
    assert status == 0
    captured = capsys.readouterr()
    assert captured.out == "result\n"
    assert captured.err.endswith("warning\n")
    assert "result" not in captured.err


@pytest.mark.parametrize("arguments", [[], ["missing"], ["probe", "--project-root", "A", "--project-root", "B"]])
def test_invalid_arguments(arguments: list[str], git_sandbox: GitSandbox, capsys: pytest.CaptureFixture[str]) -> None:
    """Unshipped domains and ambiguous arguments return input failure."""
    assert cli.main(arguments, entry_kind="explicit-native", original_cwd=git_sandbox.home,
                    runtime=RuntimeIdentity(git_sandbox.home, "venvs/prepared")) == _INVALID
    assert capsys.readouterr().err


@pytest.mark.usefixtures("read_only_git")
def test_missing_required_input(git_sandbox: GitSandbox, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """Redirected stdin never prompts or invents consent."""
    monkeypatch.setattr(cli, "stdin_is_console", lambda: False)
    monkeypatch.setattr(cli.sys, "stdin", io.StringIO("not implicitly consumed"))

    def handler(_context: InvocationContext) -> OperationResult:
        pytest.fail("handler must not run")

    assert cli.main(["probe", "--project-root", str(git_sandbox.home / "B")],
                    entry_kind="explicit-native", original_cwd=git_sandbox.home,
                    runtime=RuntimeIdentity(git_sandbox.home, "venvs/prepared"), environment=git_sandbox.environment,
                    handlers={"probe": cli.Handler(handler, requires_input=True)}) == _INVALID
    assert "required input" in capsys.readouterr().err

@pytest.mark.parametrize("failure", [KeyboardInterrupt(), RuntimeError("handler failed")])
@pytest.mark.usefixtures("read_only_git")
def test_handler_failure(failure: BaseException, git_sandbox: GitSandbox, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """Handler exceptions and cancellation are failures with original details."""
    monkeypatch.setattr(cli, "stdin_is_console", lambda: False)

    def handler(_context: InvocationContext) -> OperationResult:
        raise failure

    assert cli.main(["probe", "--project-root", str(git_sandbox.home / "B")],
                    entry_kind="explicit-native", original_cwd=git_sandbox.home,
                    runtime=RuntimeIdentity(git_sandbox.home, "venvs/prepared"), environment=git_sandbox.environment,
                    handlers={"probe": cli.Handler(handler)}) == 1
    expected = "interrupted" if isinstance(failure, KeyboardInterrupt) else "handler failed"
    assert expected in capsys.readouterr().err


@pytest.mark.parametrize("failure", [KeyboardInterrupt(), TypeError("preflight bug")])
def test_preflight_execution_failure(failure: BaseException, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """Unexpected preflight failure differs from rejected input."""
    def failed() -> bool:
        raise failure

    monkeypatch.setattr(cli, "stdin_is_console", failed)
    assert cli.main(["probe"], entry_kind="explicit-native", original_cwd=tmp_path,
                    runtime=RuntimeIdentity(tmp_path, "venvs/prepared"),
                    handlers={"probe": cli.Handler(lambda _context: OperationResult())}) == 1
    expected = "interrupted" if isinstance(failure, KeyboardInterrupt) else "preflight bug"
    assert expected in capsys.readouterr().err


@pytest.mark.parametrize("explicit", [False, True])
def test_runtime_load(*, explicit: bool, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """Default source ownership and explicitly selected tooling roots are exact."""
    expected = tmp_path if explicit else Path(cli.__file__).resolve().parents[2]

    def load(root: Path) -> RuntimeIdentity:
        assert root == expected
        message = "test readiness boundary"
        raise ValueError(message)

    monkeypatch.setattr(cli.RuntimeIdentity, "load", load)
    assert cli.main(["probe"], entry_kind="explicit-native", original_cwd=tmp_path,
                    tooling_root=tmp_path if explicit else None,
                    handlers={"probe": cli.Handler(lambda _context: OperationResult())}) == _INVALID
    assert "test readiness boundary" in capsys.readouterr().err


def test_batch_text_rejected(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Even apparently safe free text must use a documented batch data channel."""
    assert cli.main(["probe", "--text", "hello"], entry_kind="explicit-batch", original_cwd=tmp_path,
                    handlers={"probe": cli.Handler(lambda _context: OperationResult())}) == _INVALID
    assert "UTF-8 file/stdin" in capsys.readouterr().err


@pytest.mark.parametrize("layout", ["after", "before", "between", "first"])
@pytest.mark.usefixtures("read_only_git")
def test_operation_tokens_reach_validator_and_context(layout: str, git_sandbox: GitSandbox, monkeypatch: pytest.MonkeyPatch,
                                                      capsys: pytest.CaptureFixture[str]) -> None:
    """Options before, between and after the tokens parse the same way."""
    monkeypatch.setattr(cli, "stdin_is_console", lambda: False)
    root = ["--project-root", str(git_sandbox.home / "B")]
    argv = {"after": ["versions", *_TOKENS, *root], "before": ["versions", *root, *_TOKENS],
            "between": ["versions", "set", *root, "0.14.0"], "first": [*root, "versions", *_TOKENS]}[layout]
    validated: list[tuple[str, ...]] = []

    def handler(context: InvocationContext) -> OperationResult:
        return OperationResult(data=" ".join(context.operation) + "\n")

    status = cli.main(argv, entry_kind="explicit-native", original_cwd=git_sandbox.home,
                      runtime=RuntimeIdentity(git_sandbox.home, "venvs/prepared"), environment=git_sandbox.environment,
                      handlers={"versions": cli.Handler(handler, validate_arguments=validated.append)})
    assert status == 0, capsys.readouterr().err
    assert validated == [_TOKENS]
    assert capsys.readouterr().out == "set 0.14.0\n"


def test_handler_without_validator_rejects_tokens(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """An operation that declares no validator takes no trailing token."""
    assert cli.main(["probe", "extra"], entry_kind="explicit-native", original_cwd=tmp_path,
                    runtime=RuntimeIdentity(tmp_path, "venvs/prepared"),
                    handlers={"probe": cli.Handler(lambda _context: OperationResult())}) == _INVALID
    assert "Release operation 'probe' takes no arguments: extra" in capsys.readouterr().err


def test_validator_failure_precedes_identity_and_git(tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
                                                     capsys: pytest.CaptureFixture[str]) -> None:
    """A rejected token returns 2 before any identity load or Git process."""
    calls: list[str] = []

    def git_created(*_arguments: object, **_options: object) -> NoReturn:
        calls.append("git")
        raise AssertionError

    def identity_loaded(_root: Path) -> NoReturn:
        calls.append("identity")
        raise AssertionError

    def reject(tokens: tuple[str, ...]) -> None:
        message = f"Unsupported version token: {tokens[-1]}"
        raise ValueError(message)

    monkeypatch.setattr(GitExecutionContext, "create", git_created)
    monkeypatch.setattr(cli.RuntimeIdentity, "load", identity_loaded)
    assert cli.main(["versions", "set", "v0.14.0"], entry_kind="explicit-native", original_cwd=tmp_path,
                    handlers={"versions": cli.Handler(lambda _context: OperationResult(), validate_arguments=reject)}) == _INVALID
    assert calls == []
    assert "Unsupported version token: v0.14.0" in capsys.readouterr().err


def test_unavailable_operation_message_is_unchanged(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Tokens after an unshipped command keep the unavailable-operation message."""
    assert cli.main(["missing", "set", "0.14.0"], entry_kind="explicit-native", original_cwd=tmp_path,
                    runtime=RuntimeIdentity(tmp_path, "venvs/prepared"), handlers={}) == _INVALID
    assert "Release operation 'missing' is unavailable in this tooling checkout" in capsys.readouterr().err


def _echo(context: InvocationContext) -> OperationResult:
    """Print the tokens and the two changelog options the handler received."""
    return OperationResult(data=f"{' '.join(context.operation)}|{context.accept}|{context.commit_list_lines}\n")


@pytest.mark.parametrize(("argv", "expected"), [
    (["changelog"], "|False|None"), (["changelog", "latest"], "latest|False|None"),
    (["changelog", "v0.13.0"], "v0.13.0|False|None"), (["changelog", "0.13.0"], "0.13.0|False|None"),
    (["changelog", "--accept", "v0.13.0", "--commit-list-lines", "40:41"], "v0.13.0|True|40:41"),
    (["fixes", "init"], "init|False|None"), (["fixes", "convert"], "convert|False|None"),
    (["fixes", "dry-run"], "dry-run|False|None"),
])
@pytest.mark.usefixtures("read_only_git")
def test_changelog_tokens_and_options_reach_the_handler(argv: list[str], expected: str, git_sandbox: GitSandbox,
                                                        monkeypatch: pytest.MonkeyPatch,
                                                        capsys: pytest.CaptureFixture[str]) -> None:
    """The shipped validators and options of `changelog` and `fixes` pass the tokens and options on unchanged."""
    monkeypatch.setattr(cli, "stdin_is_console", lambda: False)
    registry = {name: replace(cli.SHIPPED_HANDLERS[name], execute=_echo) for name in ("changelog", "fixes")}
    status = cli.main([*argv, "--project-root", str(git_sandbox.home / "B")], entry_kind="explicit-native",
                      original_cwd=git_sandbox.home, runtime=RuntimeIdentity(git_sandbox.home, "venvs/prepared"),
                      environment=git_sandbox.environment, handlers=registry)
    assert (status, capsys.readouterr().out) == (0, f"{expected}\n")


@pytest.mark.parametrize(("argv", "message"), [
    (["changelog", "v0.15.0-SNAPSHOT"], "changelog v0.15.0-SNAPSHOT: a snapshot names no section"),
    (["changelog", "v0.13"], "changelog v0.13: not a version"),
    (["changelog", "v0.13.0", "latest"], "changelog v0.13.0 latest: one token at most"),
    (["fixes", "apply"], "Invalid fixes operation 'apply'"),
    (["fixes"], "Invalid fixes operation '(none)'"),
    (["versions", "list", "--accept"], "Release operation 'versions' takes no --accept option"),
    (["version", "--commit-list-lines", "40:41"], "Release operation 'version' takes no --commit-list-lines option"),
    (["fixes", "init", "--accept"], "Release operation 'fixes' takes no --accept option"),
    (["changelog", "--commit-list-lines", "40:41"], "--commit-list-lines applies only to the revision"),
    (["changelog", "latest", "--commit-list-lines", "40:41"], "--commit-list-lines applies only to the revision"),
    (["changelog", "v0.13.0", "--commit-list-lines", "41:40"], "expected <start>:<end>"),
    (["changelog", "v0.13.0", "--commit-list-lines", "1:2", "--commit-list-lines", "1:2"], "Conflicting repeated"),
])
def test_changelog_inputs_fail_before_any_read(argv: list[str], message: str, tmp_path: Path,
                                               monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """Status 2 with the shipped registry, before any identity load, Git context or project read."""
    calls: list[str] = []

    def git_created(*_arguments: object, **_options: object) -> NoReturn:
        calls.append("git")
        raise AssertionError

    def identity_loaded(_root: Path) -> NoReturn:
        calls.append("identity")
        raise AssertionError

    monkeypatch.setattr(GitExecutionContext, "create", git_created)
    monkeypatch.setattr(cli.RuntimeIdentity, "load", identity_loaded)
    assert cli.main(argv, entry_kind="explicit-native", original_cwd=tmp_path) == _INVALID
    assert calls == []
    assert message in capsys.readouterr().err


def test_only_the_finished_commands_ship() -> None:
    """`version`, `versions`, `changelog` and `fixes`, then `recover` with Step 7 of build-release-lifecycle, `pre`, `post`, `snapshot`, `status` and `cleanup` with Steps 10 to 13, `build` with Step 14."""
    assert set(cli.SHIPPED_HANDLERS) == {"version", "versions", "changelog", "fixes", "recover", "pre", "post", "snapshot", "status", "cleanup",
                                         "build"}


_TRANSACTION = "20261216T101502-8f3c2a91d04e7b65"
_LIFECYCLE: dict[str, tuple[list[str], str]] = {
    "allow-unrelated-dirty": ([], "pre"), "allow-modified-tooling": ([], "pre"), "transaction": ([_TRANSACTION], "post"),
    "invocation": (["0123456789abcdef"], "pre, snapshot, status"), "admission-file": (["admission.json"], "pre, snapshot"),
    "listing": (["listing-1"], "cleanup"), "discard": ([], "cleanup"),
}


@pytest.mark.parametrize(("tokens", "message"), [(["next"], "'next' is not a level of a snapshot"), (["0.16.0"], "'0.16.0' is not a level"),
                                                 (["minor", "patch"], "a snapshot takes one level at most, not minor patch")])
def test_snapshot_refuses_another_token_before_any_read(tokens: list[str], message: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Status 2 with the forms a level has."""
    assert cli.main(["snapshot", *tokens], entry_kind="explicit-native", original_cwd=tmp_path) == _INVALID
    err = capsys.readouterr().err
    assert message in err
    assert "patch, minor, major or an explicit X.Y.Z-SNAPSHOT" in err


@pytest.mark.parametrize("option", _LIFECYCLE)
@pytest.mark.parametrize("operation", [["version"], ["versions", "list"], ["changelog"], ["fixes", "init"], ["recover"]])
def test_a_lifecycle_option_is_refused_before_any_read(option: str, operation: list[str], tmp_path: Path,
                                                       monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    """No shipped handler takes one; the message names the commands that do."""
    def refused(*_arguments: object, **_options: object) -> NoReturn:
        raise AssertionError

    monkeypatch.setattr(GitExecutionContext, "create", refused)
    monkeypatch.setattr(cli.RuntimeIdentity, "load", refused)
    values, commands = _LIFECYCLE[option]
    assert cli.main([*operation, f"--{option}", *values], entry_kind="explicit-native", original_cwd=tmp_path) == _INVALID
    assert f"'{operation[0]}' takes no --{option} option; it applies to {commands}\n" in capsys.readouterr().err


@pytest.mark.usefixtures("read_only_git")
def test_declared_lifecycle_options_reach_the_handler(git_sandbox: GitSandbox, monkeypatch: pytest.MonkeyPatch) -> None:
    """Every value is passed on as typed."""
    monkeypatch.setattr(cli, "stdin_is_console", lambda: False)
    received: list[InvocationContext] = []

    def handler(context: InvocationContext) -> OperationResult:
        received.append(context)
        return OperationResult()

    argv = [word for option, (values, _) in _LIFECYCLE.items() for word in (f"--{option}", *values)]
    assert cli.main(["probe", *argv, "--project-root", str(git_sandbox.home / "B")], entry_kind="explicit-native",
                    original_cwd=git_sandbox.home, runtime=RuntimeIdentity(git_sandbox.home, "venvs/prepared"),
                    environment=git_sandbox.environment, handlers={"probe": cli.Handler(handler, options=frozenset(_LIFECYCLE))}) == 0
    request = received[0].request
    assert (request.allow_unrelated_dirty, request.allow_modified_tooling, request.discard) == (True, True, True)
    assert (request.transaction, request.invocation, request.admission_file, request.listing) == (
        _TRANSACTION, "0123456789abcdef", "admission.json", "listing-1")


@pytest.mark.parametrize(("option", "value"), [("transaction", "0123456789abcdef"), ("invocation", _TRANSACTION), ("listing", "UPPERCASE")])
def test_a_malformed_identifier_is_refused_before_any_read(option: str, value: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """A handler that takes the option still refuses another identifier's form."""
    registry = {"probe": cli.Handler(lambda _context: OperationResult(), options=frozenset({option}))}
    assert cli.main(["probe", f"--{option}", value], entry_kind="explicit-native", original_cwd=tmp_path, handlers=registry) == _INVALID
    assert f"Invalid --{option} {value!r}" in capsys.readouterr().err


def test_every_shipped_operation_has_one_class() -> None:
    """The writers stop below the minimum, the readers warn and `recover` needs the record alone, as the design's table lists."""
    operations = {
        ("version", ()): MinimumClass.WARNS, ("versions", ("list",)): MinimumClass.WARNS, ("versions", ("check",)): MinimumClass.WARNS,
        ("versions", ("range", "v1.0.0")): MinimumClass.WARNS, ("versions", ("set", "1.0.0")): MinimumClass.STOPS,
        ("changelog", ()): MinimumClass.STOPS, ("changelog", ("v1.0.0",)): MinimumClass.STOPS,
        ("fixes", ("init",)): MinimumClass.STOPS, ("fixes", ("convert",)): MinimumClass.STOPS, ("fixes", ("dry-run",)): MinimumClass.WARNS,
        ("pre", ()): MinimumClass.WARNS, ("pre", ("prj_error", "rel")): MinimumClass.WARNS,
        ("pre", ("rel",)): MinimumClass.STOPS, ("pre", ("snap", "minor")): MinimumClass.STOPS,
        ("snapshot", ("minor",)): MinimumClass.STOPS, ("post", ("0",)): MinimumClass.WARNS, ("recover", ()): MinimumClass.RECORD_ONLY,
        ("status", ()): MinimumClass.WARNS, ("cleanup", ()): MinimumClass.WARNS, ("build", ()): MinimumClass.WARNS,
    }
    assert {key: cli.SHIPPED_HANDLERS[key[0]].minimum_class(key[1]) for key in operations} == operations
    assert {name for name, _ in operations} == set(cli.SHIPPED_HANDLERS)
    assert cli.Handler(lambda _context: OperationResult()).minimum is MinimumClass.STOPS


@pytest.mark.parametrize(("transaction", "variable", "expected"), [
    (None, None, MinimumClass.WARNS), (None, "", MinimumClass.WARNS), (_TRANSACTION, None, MinimumClass.RECORD_ONLY),
    (None, _TRANSACTION, MinimumClass.RECORD_ONLY), (None, "-", MinimumClass.RECORD_ONLY)])
def test_the_post_of_a_release_reads_no_declaration(transaction: str | None, variable: str | None, expected: MinimumClass) -> None:
    """The option or the handoff makes it one, Windows giving the name in capitals; an ordinary build only warns."""
    request = InvocationRequest(operation=("0",), transaction=transaction)
    environment = {} if variable is None else {"RELEASE_TRANSACTION": variable}
    assert cli.SHIPPED_HANDLERS["post"].call_class(request, environment) is expected


def _below_minimum(sandbox: GitSandbox, monkeypatch: pytest.MonkeyPatch, argv: list[str]) -> int:
    """Run a shipped command in B, which requires more than its tooling A has, with a section only newer tooling knows."""
    world = separate_world(sandbox)
    world.tag("v1.1.0", world.commit("release"), local=True)
    root = sandbox.home / "B"
    (root / ".release.ini").write_text("[tooling]\nminimum-version = 1.2.0\n[future]\nx = 1\n", encoding="utf-8")
    (root / "version.txt").write_text("1.2.0-SNAPSHOT -- Title\n\nNotes\n", encoding="utf-8")
    monkeypatch.setattr(cli, "stdin_is_console", lambda: False)
    patch_git(monkeypatch, sandbox)
    return cli.main([*argv, "--project-root", str(root)], entry_kind="explicit-native", original_cwd=sandbox.home,
                    runtime=RuntimeIdentity(world.tooling, "venvs/prepared"), environment=sandbox.environment)


@pytest.mark.parametrize("argv", [["versions", "set", "1.3.0"], ["changelog"], ["fixes", "init"], ["fixes", "convert"]])
@pytest.mark.usefixtures("lock_facts")
def test_the_writers_stop_below_the_minimum(argv: list[str], git_sandbox: GitSandbox, monkeypatch: pytest.MonkeyPatch,
                                            capsys: pytest.CaptureFixture[str]) -> None:
    """Status 2 naming both versions once the tooling's remote gave nothing newer; only the artifact home is prepared."""
    world = separate_world(git_sandbox)
    monkeypatch.setattr(admission, "PRODUCTION", world.ports)
    assert _below_minimum(git_sandbox, monkeypatch, argv) == _INVALID
    err = capsys.readouterr().err
    assert "version 1.1.0" in err
    assert "minimum-version = 1.2.0" in err
    assert {path.name for path in (git_sandbox.home / "B").iterdir()} == {".git", ".release.ini", ".reviews", "B.txt", "sub", "version.txt"}
    assert [path.name for path in (git_sandbox.home / "B/.reviews").iterdir()] == [".gitignore"]
    assert world.names.count("fetch_tags") == 1


@pytest.mark.parametrize(("argv", "out"), [(["version"], "1.2.0-SNAPSHOT\nTitle\n"), (["versions", "range"], "target=HEAD\nbaseline=v1.1.0\n")])
def test_a_reader_without_declarations_warns_and_answers(argv: list[str], out: str, git_sandbox: GitSandbox, monkeypatch: pytest.MonkeyPatch,
                                                         capsys: pytest.CaptureFixture[str]) -> None:
    """One warning, status 0 and the usual data: no declaration is needed."""
    assert _below_minimum(git_sandbox, monkeypatch, argv) == 0
    captured = capsys.readouterr()
    assert captured.out.startswith(out)
    assert captured.err.count("warning: ") == 1


@pytest.mark.parametrize("argv", [["versions", "list"], ["versions", "check"], ["fixes", "dry-run"]])
def test_a_reader_of_declarations_says_it_cannot_trust_them(argv: list[str], git_sandbox: GitSandbox, monkeypatch: pytest.MonkeyPatch,
                                                            capsys: pytest.CaptureFixture[str]) -> None:
    """One warning, then status 2: the unknown newer section is never read."""
    assert _below_minimum(git_sandbox, monkeypatch, argv) == _INVALID
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err.count("warning: ") == 1
    assert f"{' '.join(argv)} failed: " in captured.err
    assert "cannot trust" in captured.err
    assert "[future]" not in captured.err


# eof
