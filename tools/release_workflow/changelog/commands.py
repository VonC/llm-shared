"""The `changelog` command: its tokens and options, its output contract and its public statuses.

Step 13 of v0.14.0 changelog-management (design "Command surface of
changelog management", "Output contract of the changelog commands" and
"Public statuses of the changelog commands"; design decisions Q01 to Q03;
plan decision Q10). Like `versions`, the module imports only the result type
at load time, so the dispatcher's table costs nothing until a changelog
command runs:

- `validate_changelog` accepts no token, `latest`, or one stable version,
  `vX.Y.Z` or `X.Y.Z`; a snapshot token, a malformed version and an extra
  token fail with status 2 before any read. `validate_options` refuses
  `--commit-list-lines` without a version token, and one that does not read
  as `<start>:<end>`, also before any read; whether the version names a
  revision is known only once `version.txt` and the history are read.
- `ChangelogCommand` reads the mode. A curated changelog is validated, which
  prints `valid sections=<n>`, or one version's section is looked up and
  printed with LF line endings; neither provisions git-cliff, and
  `--commit-list-lines` fails there since no curated section is revised.
  A generated changelog runs Step 11's transition with the production
  git-cliff starter, the console prompt and the transition's ports, each
  replaceable for tests.
- A written plan prints one record per affected file, `created`, `replaced`
  or `deleted` with its root-relative path, in write order, then one
  `rendered <version> range=<range> commits=<n>` record per rendered range;
  a run that writes nothing prints `unchanged`. A preview is printed on
  stdout first line to last. Notices, residue notes and failures go to
  stderr, each failure with the status its error carries.
- `console_confirm` shows the preview and its question on stderr and reads
  one answer from stdin, defaulting to no.

Code review round 1 of Step 13: the lookup reads the root, then the
destination archive only when the root lacks the section, never another
archive, and its section is printed `verbatim`, so a lone carriage return
inside a line stays as it is. `production_starter` resolves the pin and the
download budget at its first call, inside the transition's reconciled check,
so a refused budget gives way to leftover evidence or another operation's
lock, as any check failure does.

Code review round 2 of Step 13: the looked-up section is decoded strictly.
The lookup has already refused bytes that are not UTF-8 with status 2 and
nothing on stdout, so no replacement character is ever printed.

Step 6 of v0.14.0 build-release-lifecycle: below the project's tooling minimum,
the command is admitted under the operation lock and fetches the tooling's tags
once before it reads its mode.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from typing import TYPE_CHECKING

from tools.release_workflow.results import OperationResult

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from tools.release_workflow.changelog.render import GitCliffStarter
    from tools.release_workflow.changelog.settings import ChangelogSettings
    from tools.release_workflow.changelog.transition import ChangelogResult
    from tools.release_workflow.git_cliff.invocation import GitCliffInvocation
    from tools.release_workflow.invocation import InvocationContext, InvocationRequest
    from tools.release_workflow.managed_transition import TransitionPorts
    from tools.release_workflow.sources.model import VersionToken

_TOKENS = "expected no token, latest, or one released or prepared version such as v0.13.0 or 0.13.0"
_QUESTION = "Write these changes? [y/N] "
_ACCEPTED = frozenset({"y", "yes"})
_IGNORED = "--accept is ignored: this run needs no confirmation"
_CURATED_LINES = ("--commit-list-lines applies only to the revision of a generated section; .release.ini sets "
                  "[changelog] mode = curated, whose sections the engine never writes; run the command without it")
_RECORDS = {"create": "created", "replace": "replaced", "delete": "deleted"}


def _version(token: str) -> VersionToken:
    """Read a version token: `vX.Y.Z` or `X.Y.Z`, never a snapshot."""
    from tools.release_workflow import tags  # noqa: PLC0415

    name = tags.parse_name(token)
    if isinstance(name, tags.StableName):
        return name.token
    why = "a snapshot names no section to render or look up" if isinstance(name, tags.SnapshotName) else "not a version"
    msg = f"changelog {token}: {why}; {_TOKENS}, for example: changelog v0.13.0"
    raise ValueError(msg)


def _target(tokens: tuple[str, ...]) -> VersionToken | None:
    """Return the version the tokens name, `None` for no token or `latest`."""
    return None if not tokens or tokens == ("latest",) else _version(tokens[0])


def validate_changelog(tokens: tuple[str, ...]) -> None:
    """Accept no token, `latest`, or one stable version; raise `ValueError` for anything else, before any read."""
    if len(tokens) > 1:
        msg = f"changelog {' '.join(tokens)}: one token at most; {_TOKENS}"
        raise ValueError(msg)
    _target(tokens)


def validate_options(request: InvocationRequest) -> None:
    """Refuse `--commit-list-lines` with no version to revise, or not read as `<start>:<end>`, before any read."""
    if request.commit_list_lines is None:
        return
    from tools.release_workflow.changelog import revision  # noqa: PLC0415

    if _target(request.operation) is None:
        msg = ("--commit-list-lines applies only to the revision of a released section: name its version, for example "
               f"changelog v0.13.0 --commit-list-lines {request.commit_list_lines}")
        raise ValueError(msg)
    revision.parse_lines_option(request.commit_list_lines)


def _command(context: InvocationContext) -> str:
    """Name the command as typed, its tokens included, for failure messages."""
    return " ".join(("changelog", *context.operation))


def failed(command: str, exc: ValueError) -> OperationResult:
    """Report a failure with the status its error carries (1 without one), then the notes it gathered."""
    status: int = getattr(exc, "exit_code", 1)
    return OperationResult(status, diagnostics=(f"{command} failed: {exc}", *getattr(exc, "__notes__", ())))


def console_confirm(preview: str) -> bool:
    """Show the preview and the question on stderr, read one answer from stdin; only `y` or `yes` confirms."""
    sys.stderr.write(preview)
    sys.stderr.write(_QUESTION)
    sys.stderr.flush()
    return sys.stdin.readline().strip().lower() in _ACCEPTED


def production_starter(context: InvocationContext) -> GitCliffStarter:
    """Bind item 3's provisioning to the project's pin, the caller's budget and this checkout's cache.

    The pin and the budget are resolved once, at the first call, which the transition makes inside its reconciled
    check: a refused pin or budget then meets leftover evidence and another operation's lock as any check failure does.
    """
    bound: list[GitCliffStarter] = []

    def start() -> GitCliffInvocation:
        if not bound:
            bound.append(_bound_starter(context))
        return bound[0]()

    return start


def _bound_starter(context: InvocationContext) -> GitCliffStarter:
    """Resolve the project's pin and the caller's budget, then bind the provisioning starter to them."""
    from tools.release_workflow.changelog import render  # noqa: PLC0415
    from tools.release_workflow.git_cliff import manifest, provisioning  # noqa: PLC0415

    version = provisioning.configured_pin(context.configuration)
    pin = None if version is None else manifest.admitted(version, manifest.ADMITTED_PINS)
    root = context.runtime.root
    budget = provisioning.provisioning_budget(context.git.environment.values, tooling_root=root, pin=pin)
    return render.changelog_starter(root, pin, budget, seams=provisioning.production_seams(context.runtime.executable))


def written_records(root: Path, result: ChangelogResult) -> str:
    """Print the files a plan wrote in write order, then its renders, or `unchanged` for a plan with no write."""
    from tools.release_workflow.changelog import transition  # noqa: PLC0415

    plan = result.written
    if plan is None:
        return ""
    if not plan.writes:
        return "unchanged\n"
    files = [f"{_RECORDS[write.action.value]} {write.path.relative_to(root).as_posix()}"
             for write in transition.ordered_writes(root, plan)]
    renders = [f"rendered {item.version} range={item.range} commits={item.commits}" for item in plan.renders]
    return "".join(f"{line}\n" for line in (*files, *renders))


@dataclass(frozen=True)
class ChangelogCommand:
    """The `changelog` operation; `None` binds the production starter, the console prompt and the transition's ports."""

    starter: Callable[[InvocationContext], GitCliffStarter] | None = None
    confirm: Callable[[str], bool] | None = None
    ports: TransitionPorts | None = None

    def __call__(self, context: InvocationContext) -> OperationResult:
        """Run the command once the tooling reaches the minimum the project declares."""
        from tools.release_workflow.lifecycle import admission  # noqa: PLC0415

        try:
            return admission.prepare_minimum(context, self.ports).run(self._run)
        except ValueError as exc:
            return failed(_command(context), exc)

    def _run(self, context: InvocationContext) -> OperationResult:
        """Validate or look up a curated changelog, or run the generated transition."""
        from tools.release_workflow.changelog import settings  # noqa: PLC0415

        declared = settings.settings_from(context.configuration.sections)
        return _curated(context, declared) if declared.mode is settings.Mode.CURATED else self._generated(context)

    def _generated(self, context: InvocationContext) -> OperationResult:
        """Run the transition, then print its written records or its preview, its notices and diagnostics on stderr."""
        from tools.release_workflow import managed_transition  # noqa: PLC0415
        from tools.release_workflow.changelog import (  # noqa: PLC0415
            planning,
            revision,
            transition,
        )

        option = context.commit_list_lines
        lines = None if option is None else revision.parse_lines_option(option)
        request = planning.ChangelogRequest(_target(context.operation), lines, accept=context.accept,
                                            interactive=not context.non_interactive)
        starter = (production_starter if self.starter is None else self.starter)(context)
        ports = transition.ChangelogPorts(starter, console_confirm if self.confirm is None else self.confirm,
                                          managed_transition.DEFAULT_PORTS if self.ports is None else self.ports)
        result = transition.run_changelog(context, request, ports)
        data = written_records(context.project.root, result) if result.preview is None else result.preview
        return OperationResult(result.status, data, (*result.notices, *result.diagnostics))


def _curated(context: InvocationContext, settings: ChangelogSettings) -> OperationResult:
    """Validate a curated changelog and print `valid sections=<n>`, or print one version's section; nothing is written."""
    from tools.release_workflow.changelog import curated, text  # noqa: PLC0415
    from tools.release_workflow.sources import model  # noqa: PLC0415

    if context.commit_list_lines is not None:
        raise text.ChangelogError(_CURATED_LINES)
    notices = (_IGNORED,) if context.accept else ()
    root, version = context.project.root, _target(context.operation)
    if version is not None:
        found = curated.lookup_section(root, settings, model.FileView(), version)
        return OperationResult(0, found.decode("utf-8"), notices, verbatim=True)
    report = curated.validate(curated.read_inputs(root, settings, context.git))
    return OperationResult(0, f"valid sections={report.checked}\n", (*notices, *report.notices))


# eof
