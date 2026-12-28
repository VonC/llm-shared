"""Parse release input and dispatch only source-owned handlers after preflight.

No plugin, configuration or environment mechanism registers handlers. Tests may
inject a registry in process; real callers always use the shipped source table.
Verified bootstrap data becomes the public runtime type without another read.
Invocation configuration loads only when the command is parsed and dispatched.

Step 1 of v0.14.0 version-sources: trailing operation tokens, such as
``set 0.14.0`` after ``versions``, parse around the options and reach the
handler's argument validator before any identity load, Git process or file
read. A handler without a validator still rejects every extra token.

Step 9 ships `version` and `versions`, built here from the `versions` module's
functions (that module cannot import this one, which imports it). Only those
two names are shipped; every other operation stays unavailable.

Step 13 of v0.14.0 changelog-management ships `changelog` and `fixes`, and
parses `--accept` (no value) and `--commit-list-lines <start>:<end>` (once).
Each handler names the options it takes in `options`; every other handler
rejects them with status 2 before any read, as it rejects a stray token.
`validate_options` then checks the options against the tokens, also before
any read: `--commit-list-lines` needs the version a revision names.

Step 4 of v0.14.0 build-release-lifecycle parses the lifecycle options, which
only the commands of Steps 10 to 13 take. Every other handler refuses them,
naming the commands. Each handler also declares its class below the project's
tooling minimum; `reads` names the operations of a writer that only read, so
they warn instead of stopping.

Step 5 sends the tokens of `pre` through its own scanner before `argparse`,
which then sees the engine options alone: a build argument such as `-k` is
never a parser error. The words travel on as ordinary operation tokens.

Step 7 ships `recover`, which reads no declaration of the project: a release
must stay recoverable whatever `.release.ini` says.

Step 10 ships `pre`. An ordinary build warns below the tooling minimum, while a
release or a snapshot stops, so a handler also names the operations that stop
in `stops`. Its module loads when it runs, since most commands never need it.

Step 11 ships `post`. For an ordinary build it warns below the minimum too. For
a release it reads no declaration, and only the request and the environment tell
the two apart, so a handler may name that case in `record_only`.

Step 12 ships `snapshot`, which stops below the minimum as the other writers do.

Step 13 ships `status` and `cleanup`. Both work from the artifact home alone, so
they only warn below the minimum. Every lifecycle option now has its command.

Step 14 ships `build`, which only the alias launcher may call: a handler can name
the `entries` that reach it, and the others are refused before any read.
"""

from __future__ import annotations

import argparse
import os
import sys
from dataclasses import dataclass, replace
from pathlib import Path
from types import MappingProxyType
from typing import TYPE_CHECKING

from tools.release_workflow import versions
from tools.release_workflow.changelog import commands, fixes_command
from tools.release_workflow.inputs import read_payload, stdin_is_console
from tools.release_workflow.lifecycle.minimum_class import MinimumClass
from tools.release_workflow.lifecycle.recover import RecoverCommand
from tools.release_workflow.results import OperationResult, configure_stream, render
from tools.release_workflow.runtime_identity import RuntimeIdentity

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping, Sequence
    from typing import NoReturn

    from tools.release_workflow.bootstrap import Identity
    from tools.release_workflow.invocation import InvocationContext, InvocationRequest
    from tools.release_workflow.lifecycle.words import BuildWords


@dataclass(frozen=True)
class Handler:
    """A shipped operation, its required-input policy, its token validator and the options it takes.

    `validate_arguments` receives the trailing operation tokens right after
    parsing and raises `ValueError` to reject them (status 2). Without a
    validator, the operation takes no token. `options` names the
    operation-specific options it accepts, among those of `_OPTIONS`;
    `validate_options` then checks the parsed request, still before any read.
    `minimum` is what it does below the project's tooling minimum: it stops
    unless declared otherwise, except for the operations `reads` names, which
    only warn, and those `stops` names, which stop whatever is declared.
    `record_only` recognizes a call that works from a transaction's record
    alone, whatever the rest says. `entries` names the entry kinds that reach
    the operation, when not all of them do.
    """

    execute: Callable[[InvocationContext], OperationResult]
    requires_input: bool = False
    validate_arguments: Callable[[tuple[str, ...]], None] | None = None
    options: frozenset[str] = frozenset()
    validate_options: Callable[[InvocationRequest], None] | None = None
    minimum: MinimumClass = MinimumClass.STOPS
    reads: frozenset[str] = frozenset()
    stops: frozenset[str] = frozenset()
    record_only: Callable[[InvocationRequest, Mapping[str, str]], bool] | None = None
    entries: frozenset[str] | None = None

    def minimum_class(self, operation: tuple[str, ...]) -> MinimumClass:
        """Return the class of one operation, by its first token."""
        if self.stops.intersection(operation[:1]):
            return MinimumClass.STOPS
        return MinimumClass.WARNS if self.reads.intersection(operation[:1]) else self.minimum

    def call_class(self, request: InvocationRequest, environment: Mapping[str, str]) -> MinimumClass:
        """Return the class of one call, from its options and environment too."""
        if self.record_only is not None and self.record_only(request, environment):
            return MinimumClass.RECORD_ONLY
        return self.minimum_class(request.operation)


# The commands that take each operation-specific option, in the order a refusal checks and names them.
_OPTIONS: Mapping[str, str] = MappingProxyType({
    "accept": "changelog, cleanup", "commit-list-lines": "changelog",
    "allow-unrelated-dirty": "pre", "allow-modified-tooling": "pre", "transaction": "post",
    "invocation": "pre, snapshot, status", "admission-file": "pre, snapshot", "listing": "cleanup", "discard": "cleanup",
})
_FLAGS = ("accept", "allow-unrelated-dirty", "allow-modified-tooling", "discard")


def _pre(context: InvocationContext) -> OperationResult:
    """Prepare a build."""
    from tools.release_workflow.lifecycle.pre import PreCommand  # noqa: PLC0415

    return PreCommand()(context)


def _scanned(tokens: tuple[str, ...]) -> None:
    """Accept the tokens of `pre`, which its scanner checked before the parser ran."""
    del tokens


def _post(context: InvocationContext) -> OperationResult:
    """Receive the result of a build's gate."""
    from tools.release_workflow.lifecycle.post import PostCommand  # noqa: PLC0415

    return PostCommand()(context)


def _gate_status(tokens: tuple[str, ...]) -> None:
    """Require the one gate status `post` takes."""
    from tools.release_workflow.lifecycle.post import validate_post  # noqa: PLC0415

    validate_post(tokens)


def _of_a_release(request: InvocationRequest, environment: Mapping[str, str]) -> bool:
    """Tell a `post` that settles a release from one that ends an ordinary build."""
    from tools.release_workflow.lifecycle.post import released  # noqa: PLC0415

    return released(request, environment) is not None


def _snapshot(context: InvocationContext) -> OperationResult:
    """Make the next snapshot."""
    from tools.release_workflow.lifecycle.snapshot import (  # noqa: PLC0415
        SnapshotCommand,
    )

    return SnapshotCommand()(context)


def _level(tokens: tuple[str, ...]) -> None:
    """Require one level at most, of a known form."""
    from tools.release_workflow.lifecycle.snapshot_inputs import (  # noqa: PLC0415
        validate_tokens,
    )

    validate_tokens(tokens)


def _status(context: InvocationContext) -> OperationResult:
    """Report how an invocation ended."""
    from tools.release_workflow.lifecycle.status import StatusCommand  # noqa: PLC0415

    return StatusCommand()(context)


def _cleanup(context: InvocationContext) -> OperationResult:
    """List the engine files, and delete those that were shown and agreed to."""
    from tools.release_workflow.lifecycle.cleanup import (  # noqa: PLC0415
        CleanupCommand,
    )

    return CleanupCommand()(context)


def _one_answer(request: InvocationRequest) -> None:
    """Refuse a cleanup that is accepted and discarded at once."""
    from tools.release_workflow.lifecycle.cleanup import (  # noqa: PLC0415
        validate_cleanup,
    )

    validate_cleanup(request)


def _build(context: InvocationContext) -> OperationResult:
    """Find the project of an aliased build."""
    from tools.release_workflow.lifecycle.build_route import (  # noqa: PLC0415
        BuildRoute,
    )

    return BuildRoute()(context)


SHIPPED_HANDLERS: Mapping[str, Handler] = MappingProxyType({
    "version": Handler(versions.show_version, minimum=MinimumClass.WARNS),
    "versions": Handler(versions.VersionsCommand(), validate_arguments=versions.validate_versions,
                        reads=frozenset({"list", "check", "range"})),
    "changelog": Handler(commands.ChangelogCommand(), validate_arguments=commands.validate_changelog,
                         options=frozenset({"accept", "commit-list-lines"}), validate_options=commands.validate_options),
    "fixes": Handler(fixes_command.FixesCommand(), validate_arguments=fixes_command.validate_fixes, reads=frozenset({"dry-run"})),
    "pre": Handler(_pre, validate_arguments=_scanned, minimum=MinimumClass.WARNS, stops=frozenset({"rel", "snap"}),
                   options=frozenset({"allow-unrelated-dirty", "allow-modified-tooling", "invocation", "admission-file"})),
    "post": Handler(_post, validate_arguments=_gate_status, minimum=MinimumClass.WARNS, options=frozenset({"transaction"}), record_only=_of_a_release),
    "snapshot": Handler(_snapshot, validate_arguments=_level, options=frozenset({"invocation", "admission-file"})),
    "recover": Handler(RecoverCommand(), minimum=MinimumClass.RECORD_ONLY),
    "status": Handler(_status, minimum=MinimumClass.WARNS, options=frozenset({"invocation"})),
    "cleanup": Handler(_cleanup, minimum=MinimumClass.WARNS, options=frozenset({"accept", "listing", "discard"}), validate_options=_one_answer),
    "build": Handler(_build, minimum=MinimumClass.WARNS, entries=frozenset({"alias-batch"})),
})


class _Parser(argparse.ArgumentParser):
    """Return parser failures through the public result boundary."""

    def error(self, message: str) -> NoReturn:
        """Raise input failure instead of terminating the host process."""
        raise ValueError(message)


class _Arguments(argparse.Namespace):
    """Typed parser destinations; repeated sources remain visible for rejection."""

    command: str
    operation: list[str]
    project_root: list[str] | None
    project_root_env: list[str] | None
    input_file: list[str] | None
    input_file_env: list[str] | None
    text: list[str] | None
    input_stdin: bool
    non_interactive: bool
    accept: bool
    commit_list_lines: list[str] | None
    allow_unrelated_dirty: bool
    allow_modified_tooling: bool
    transaction: list[str] | None
    invocation: list[str] | None
    admission_file: list[str] | None
    listing: list[str] | None
    discard: bool


def _single(values: list[str] | None, name: str) -> str | None:
    """Reject duplicate selectors even when their values happen to match."""
    if values is None:
        return None
    if len(values) != 1:
        msg = f"Conflicting repeated {name}: {values!r}"
        raise ValueError(msg)
    return values[0]


def _build_words(argv: Sequence[str]) -> BuildWords | None:
    """Scan the tokens of `pre`; any other command has no build words."""
    if "pre" not in argv:
        return None
    # Only `pre` pays for the import of its scanner.
    from tools.release_workflow.lifecycle.words import pre_tokens, scan  # noqa: PLC0415

    tokens = pre_tokens(argv)
    return None if tokens is None else scan(tokens)


def _parse(argv: Sequence[str]) -> tuple[str, InvocationRequest]:
    """Keep parsing separate from identity, input reads and domain dispatch."""
    # Parsing loads configuration types only when an invocation needs them.
    from tools.release_workflow.invocation import InvocationRequest  # noqa: PLC0415

    parser = _Parser(prog="release", allow_abbrev=False, add_help=False)
    parser.add_argument("command")
    parser.add_argument("operation", nargs="*")
    for option in ("project-root", "project-root-env", "input-file", "input-file-env", "text"):
        parser.add_argument(f"--{option}", action="append")
    parser.add_argument("--input-stdin", action="store_true")
    parser.add_argument("--non-interactive", action="store_true")
    for option in _OPTIONS:
        parser.add_argument(f"--{option}", action="store_true" if option in _FLAGS else "append")
    words = _build_words(argv)
    # Options may sit before, between or after the operation tokens.
    parsed = parser.parse_intermixed_args(argv if words is None else ("pre", *words.options), namespace=_Arguments())
    return parsed.command, InvocationRequest(
        _single(parsed.project_root, "project root"), _single(parsed.project_root_env, "project root selector"),
        _single(parsed.input_file, "input file"), _single(parsed.input_file_env, "input file selector"),
        _single(parsed.text, "text"), parsed.input_stdin, parsed.non_interactive,
        tuple(parsed.operation) if words is None else words.tokens,
        parsed.accept, _single(parsed.commit_list_lines, "--commit-list-lines"),
        parsed.allow_unrelated_dirty, parsed.allow_modified_tooling, _single(parsed.transaction, "--transaction"),
        _single(parsed.invocation, "--invocation"), _single(parsed.admission_file, "--admission-file"),
        _single(parsed.listing, "--listing"), parsed.discard,
    )


def _dispatch(context: InvocationContext, handler: Handler) -> OperationResult:
    """Execution exceptions never masquerade as invalid-input success paths."""
    try:
        result = handler.execute(context)
    except (Exception, KeyboardInterrupt) as exc:  # noqa: BLE001 - public operation boundary
        detail = "interrupted" if isinstance(exc, KeyboardInterrupt) else str(exc)
        return OperationResult(1, diagnostics=(*context.diagnostics, f"Release execution failed: {detail}"))
    return replace(result, diagnostics=(*context.diagnostics, *result.diagnostics))


def _check_tokens(command: str, request: InvocationRequest, handler: Handler) -> None:
    """Let the handler validate its operation tokens; a handler without a validator takes none."""
    if handler.validate_arguments is not None:
        handler.validate_arguments(request.operation)
    elif request.operation:
        msg = f"Release operation {command!r} takes no arguments: {' '.join(request.operation)}"
        raise ValueError(msg)


def _check_options(command: str, request: InvocationRequest, handler: Handler) -> None:
    """Refuse an option the handler does not declare, check the form of each identifier, then let the handler validate the rest."""
    from tools.release_workflow.invocation import validate_identifiers  # noqa: PLC0415

    for option, commands_taking_it in _OPTIONS.items():
        if option not in handler.options and getattr(request, option.replace("-", "_")) not in (None, False):
            msg = f"Release operation {command!r} takes no --{option} option; it applies to {commands_taking_it}"
            raise ValueError(msg)
    validate_identifiers(request)
    if handler.validate_options is not None:
        handler.validate_options(request)


def _select(command: str, request: InvocationRequest, entry_kind: str, registry: Mapping[str, Handler]) -> Handler:
    """Reject unshipped operations, free text, invalid tokens and undeclared options before reads."""
    handler = registry.get(command)
    if handler is None:
        msg = f"Release operation {command!r} is unavailable in this tooling checkout"
        raise ValueError(msg)
    if handler.entries is not None and entry_kind not in handler.entries:
        msg = f"Release operation {command!r} belongs to the aliases; a script calls the project's own build.bat"
        raise ValueError(msg)
    if request.text is not None and entry_kind != "explicit-native":
        msg = "Batch free text requires UTF-8 file/stdin input"
        raise ValueError(msg)
    _check_tokens(command, request, handler)
    _check_options(command, request, handler)
    return handler


def main(argv: list[str], *, entry_kind: str, original_cwd: Path,  # noqa: PLR0913 - bootstrap facts and in-process seams
         tooling_root: Path | None = None, runtime: Identity | None = None,
         environment: Mapping[str, str] | None = None, handlers: Mapping[str, Handler] | None = None) -> int:
    """Normalize verified identity, freeze input, dispatch and render one outcome."""
    # Keep the import-only public surface independent of preflight dependencies.
    from tools.release_workflow.invocation import create_context  # noqa: PLC0415

    configure_stream(sys.stdout)
    configure_stream(sys.stderr)
    try:
        command, request = _parse(argv)
        registry = SHIPPED_HANDLERS if handlers is None else handlers
        handler = _select(command, request, entry_kind, registry)
        if runtime is None:
            identity = RuntimeIdentity.load(Path(__file__).resolve().parents[2] if tooling_root is None else tooling_root)
        else:
            identity = RuntimeIdentity(runtime.root, runtime.environment)
        inherited = dict(os.environ if environment is None else environment)
        context = create_context(
            request, runtime=identity, entry_kind=entry_kind, original_argv=tuple(argv),
            original_cwd=original_cwd, environment=inherited,
            stdin_console=stdin_is_console(), minimum=handler.call_class(request, inherited),
        )
        payload = read_payload(
            context.input_file, use_stdin=request.input_stdin, text=request.text,
            source=context.input_source, required=handler.requires_input, non_interactive=context.non_interactive,
        )
        context = replace(context, payload=payload)
    except (OSError, ValueError) as exc:
        return render(OperationResult(2, diagnostics=(f"Release preflight failed: {exc}",)))
    except (Exception, KeyboardInterrupt) as exc:  # noqa: BLE001 - public operation boundary
        detail = "interrupted" if isinstance(exc, KeyboardInterrupt) else str(exc)
        return render(OperationResult(1, diagnostics=(f"Release execution failed: {detail}",)))
    return render(_dispatch(context, handler))


# eof
