"""The `fixes` command: `init`, `convert` and `dry-run` of the fix rules, and their curated notices.

Step 13 of v0.14.0 changelog-management (design "fixes init, convert and
dry-run"; design decision Q22; requirement Q17, Q20 and Q24). Like
`commands`, the module imports only the result type at load time:

- `validate_fixes` accepts exactly one of `init`, `convert` and `dry-run`.
- In generated mode, `init` creates `.changelog-fixes.toml` when it is
  missing, converted from `.changelog.fixes` when that file exists, else the
  commented starter; over an existing file it prints `unchanged`. `convert`
  fails with status 2 when the TOML exists, naming it, or when there is no
  legacy file to convert. Either reads its rules back before writing, then
  writes through the changelog transition under the operation lock: another
  operation's lock is status 1, leftover evidence status 2, completed
  standalone residue is removed with a notice, and a rules file that
  appeared meanwhile is checked again under the lock. A written file prints
  `created .changelog-fixes.toml`; the conversion's notices go to stderr.
  The evidence is labelled with the rules file, the one file it writes.
- `dry-run` applies the built-ins then the project rules, read as a release
  reads them, to the whole root and every declared archive that exists, and
  prints the report; it writes nothing and needs no git-cliff.
- In curated mode, each operation reads no rules or changelog file, writes
  nothing, exits 0 and explains on stderr in plain words why nothing
  happened and what to change; `init` and `convert` print `unchanged`.
  `convert` first fails with status 2 when `.changelog-fixes.toml` exists,
  testing only that the file exists.

Step 6 of v0.14.0 build-release-lifecycle: `init` and `convert` stop with status 2
on a pending release or snapshot, checked under the operation lock. Below the
project's tooling minimum they fetch the tooling's tags once, before any read.
"""

from __future__ import annotations

import contextlib
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING

from tools.release_workflow.changelog.commands import failed
from tools.release_workflow.results import OperationResult

if TYPE_CHECKING:
    from tools.release_workflow.artifacts import PreparedArtifacts
    from tools.release_workflow.invocation import InvocationContext
    from tools.release_workflow.managed_transition import TransitionPorts
    from tools.release_workflow.sources.model import FileView

_OPERATIONS = frozenset({"init", "convert", "dry-run"})
_USAGE = "expected fixes init, fixes convert or fixes dry-run"
_CREATED = "created .changelog-fixes.toml\n"
_UNCHANGED = "unchanged\n"
_HAND_WRITTEN = (
    "  .release.ini sets [changelog] mode = curated: you write CHANGELOG.md\n"
    "  yourself and the engine never changes a line of it."
)
_CURATED = {
    "init": (
        "fixes init: nothing to do, this changelog is written by hand.\n"
        f"{_HAND_WRITTEN} So it never applies\n"
        "  fix rules, the find-and-replace corrections that .changelog-fixes.toml\n"
        "  holds for generated changelogs.\n"
        "  No changelog or rules file was read; nothing was created or changed.\n"
        "  To use fix rules, set mode = generated in .release.ini, then run\n"
        "  fixes init again."
    ),
    "convert": (
        "fixes convert: nothing to do, this changelog is written by hand.\n"
        f"{_HAND_WRITTEN} So it never applies\n"
        "  fix rules, the find-and-replace corrections that .changelog-fixes.toml\n"
        "  holds for generated changelogs.\n"
        "  No changelog or rules file was read; nothing was converted or created.\n"
        "  To convert .changelog.fixes, set mode = generated in .release.ini, then\n"
        "  run fixes convert again."
    ),
    "dry-run": (
        "fixes dry-run: nothing to preview, this changelog is written by hand.\n"
        f"{_HAND_WRITTEN} So no fix rule, a\n"
        "  find-and-replace correction of .changelog-fixes.toml, ever applies here.\n"
        "  No changelog or rules file was read; nothing was changed."
    ),
}


def validate_fixes(tokens: tuple[str, ...]) -> None:
    """Accept exactly one of `init`, `convert` and `dry-run`; raise `ValueError` otherwise, before any read."""
    if len(tokens) == 1 and tokens[0] in _OPERATIONS:
        return
    msg = f"Invalid fixes operation {' '.join(tokens) or '(none)'!r}: {_USAGE}"
    raise ValueError(msg)


def _exists_failure() -> ValueError:
    """Refuse `convert` over an existing rules file, naming it and the ways on (requirement Q20)."""
    from tools.release_workflow.changelog.text import ChangelogError  # noqa: PLC0415

    return ChangelogError(".changelog-fixes.toml already exists, so nothing is converted: it holds the fix rules the "
                          "engine reads; edit it, or delete it first to convert .changelog.fixes again")


@dataclass(frozen=True)
class FixesCommand:
    """The `fixes` operations; `None` binds the transition's production ports."""

    ports: TransitionPorts | None = None

    def __call__(self, context: InvocationContext) -> OperationResult:
        """Run the operation the validator accepted, in the mode `.release.ini` sets."""
        from tools.release_workflow.lifecycle.admission import (  # noqa: PLC0415
            prepare_minimum,
        )

        operation = context.operation[0]
        try:
            if operation == "dry-run":
                return self._run(context, operation)
            return prepare_minimum(context, self.ports).run(lambda ready: self._run(ready, operation))
        except ValueError as exc:
            return failed(f"fixes {operation}", exc)

    def _run(self, context: InvocationContext, operation: str) -> OperationResult:
        """Run one operation on declarations the tooling can trust."""
        from tools.release_workflow.changelog.settings import (  # noqa: PLC0415
            Mode,
            settings_from,
        )
        from tools.release_workflow.managed_transition import (  # noqa: PLC0415
            DEFAULT_PORTS,
        )

        settings = settings_from(context.configuration.sections)
        if settings.mode is Mode.CURATED:
            return _curated(context, operation)
        if operation == "dry-run":
            return _dry_run(context, tuple(archive.file for archive in settings.archives))
        return _create(context, operation, DEFAULT_PORTS if self.ports is None else self.ports)


def _curated(context: InvocationContext, operation: str) -> OperationResult:
    """Explain why nothing happens in curated mode; `convert` over an existing rules file still fails."""
    from tools.release_workflow.changelog.rules import RULES_FILE  # noqa: PLC0415

    if operation == "convert" and (context.project.root / RULES_FILE).is_file():
        raise _exists_failure()
    return OperationResult(0, "" if operation == "dry-run" else _UNCHANGED, (_CURATED[operation],))


def _dry_run(context: InvocationContext, archives: tuple[str, ...]) -> OperationResult:
    """Report what the built-ins and each project rule would change in the root and each existing archive."""
    from tools.release_workflow.changelog.legacy_rules import (  # noqa: PLC0415
        release_rules,
    )
    from tools.release_workflow.changelog.placement import ROOT  # noqa: PLC0415
    from tools.release_workflow.changelog.rules import (  # noqa: PLC0415
        dry_run,
        run_order,
    )
    from tools.release_workflow.sources.model import FileView  # noqa: PLC0415

    root = context.project.root
    source = release_rules(root)
    view = FileView()
    files = [(path, content) for path in (ROOT, *archives) if (content := view.read(root / path)) is not None]
    report = dry_run(files, run_order(source.rules))
    return OperationResult(0, "".join(f"{line}\n" for line in report.lines()), source.notices)


def _content(context: InvocationContext, view: FileView, operation: str) -> tuple[bytes, tuple[str, ...]] | None:
    """Return the rules file to create, read back as rules, and the conversion's notices; `None` when `init` finds one."""
    from tools.release_workflow.changelog.inputs import STARTER  # noqa: PLC0415
    from tools.release_workflow.changelog.legacy_rules import (  # noqa: PLC0415
        LEGACY_FILE,
        convert,
    )
    from tools.release_workflow.changelog.rules import (  # noqa: PLC0415
        RULES_FILE,
        read_rules,
    )
    from tools.release_workflow.changelog.text import ChangelogError  # noqa: PLC0415

    root = context.project.root
    if view.read(root / RULES_FILE) is not None:
        if operation == "convert":
            raise _exists_failure()
        return None
    legacy = view.read(root / LEGACY_FILE)
    if legacy is None:
        if operation == "convert":
            msg = f"{LEGACY_FILE} does not exist, so there is nothing to convert; run fixes init to create the commented starter"
            raise ChangelogError(msg)
        content, notices = STARTER.read_bytes(), ()
    else:
        conversion = convert(legacy)
        content, notices = conversion.toml, conversion.notices
    read_rules(content, path=RULES_FILE)
    return content, notices


def _create(context: InvocationContext, operation: str, ports: TransitionPorts) -> OperationResult:
    """Plan the rules file, then create it under the operation lock, planning again there from a fresh read.

    The first plan, with no lock, refuses a conversion and reports `unchanged` without preparing the artifact home.
    """
    from tools.release_workflow.artifacts import prepare_artifacts  # noqa: PLC0415
    from tools.release_workflow.lifecycle.admission import admit_writer  # noqa: PLC0415
    from tools.release_workflow.managed_evidence import STANDALONE  # noqa: PLC0415
    from tools.release_workflow.managed_transition import (  # noqa: PLC0415
        TransitionError,
        check_leftover,
    )
    from tools.release_workflow.operation_lock import (  # noqa: PLC0415
        OperationLockError,
    )

    if _content(context, ports.view(), operation) is None:
        return OperationResult(0, _UNCHANGED)
    prepared = prepare_artifacts(context.artifacts, context.git)
    try:
        lock = ports.lock_factory(prepared, probe=ports.probe).acquire()
    except OperationLockError as exc:
        msg = f"another operation holds this project, so nothing is written: {exc}"
        raise TransitionError(msg, exit_code=1) from exc
    try:
        notices = check_leftover(context.artifacts, STANDALONE, ports, finished=admit_writer(context, lock, probe=ports.probe))
        planned = _content(context, ports.view(), operation)
        result = OperationResult(0, _UNCHANGED, notices) if planned is None else _write(prepared, planned, notices, ports)
    except BaseException:
        with contextlib.suppress(OperationLockError):
            lock.release()
        raise
    try:
        lock.release()
    except OperationLockError as exc:
        problem = f"releasing the operation lock failed and its record remains until this process ends: {exc}"
        return replace(result, status=max(result.status, 1), diagnostics=(*result.diagnostics, problem))
    return result


def _write(prepared: PreparedArtifacts, planned: tuple[bytes, tuple[str, ...]], notices: tuple[str, ...],
           ports: TransitionPorts) -> OperationResult:
    """Create the rules file alone through the shared transition, in the changelog domain, labelled with its name."""
    from tools.release_workflow.changelog.rules import RULES_FILE  # noqa: PLC0415
    from tools.release_workflow.managed_evidence import (  # noqa: PLC0415
        CHANGELOG_DOMAIN,
        STANDALONE,
        FileAction,
    )
    from tools.release_workflow.managed_transition import (  # noqa: PLC0415
        ManagedDomain,
        PlannedWrite,
        TransitionCall,
        apply_writes,
    )

    content, converted = planned
    domain = ManagedDomain(CHANGELOG_DOMAIN, restored=f"{RULES_FILE} was removed again ({{count}} files restored); "
                           "nothing is created", applied=f"{RULES_FILE} is created")
    write = PlannedWrite(prepared.project.root / RULES_FILE, FileAction.CREATE, None, content)
    managed = apply_writes(TransitionCall(prepared, domain, STANDALONE, RULES_FILE, ports), (write,), verify=_no_check)
    return OperationResult(managed.status, _CREATED if managed.outcome.applied else "",
                           (*notices, *converted, *managed.diagnostics))


def _no_check(view: FileView) -> None:
    """Accept the read-back: the transition already compared the file with its planned bytes."""
    del view


# eof
