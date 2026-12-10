"""One read of a generated plan's inputs.

Step 10 of v0.14.0 changelog-management (design "Target flow of the
changelog commands" and "Planning, locking and the confirmed plan"). The
plan's split guidance moved this reading out of `planning.py`. Each project
is written under `tmp_path` by `changelog_support.planning_context`, with
`v0.0.23` and `v0.0.24` tagged on `c4` and `c5` and HEAD on `c6`:

- Every file is read as bytes: the header, the root, a declared archive,
  the provenance record, read once into its record, and the rules file, or
  `.changelog.fixes` only without it; an undeclared archive-named file is
  a candidate with its ownership; the starter is the shipped template. The
  history, the
  reservation of the `version.txt` version and the HEAD commit come from
  the Git port.
- A missing file reads as `None`, a missing record as an empty one.
- The invocation's settings are taken as loaded; `fresh_settings` reads
  `.release.ini` again, so a range declared after loading shows only then.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from tests.unit.tools.release_workflow.changelog_support import (
    HEADER,
    PlanningProject,
    archive_ini,
    archive_range,
    archive_text,
    planning_context,
    planning_inputs,
    released_sections,
    root_text,
)
from tests.unit.tools.release_workflow.version_support import write_release_ini
from tools.release_workflow.changelog.inputs import HEADER_FILE, STARTER, read_inputs
from tools.release_workflow.changelog.legacy_rules import LEGACY_FILE
from tools.release_workflow.changelog.placement import ROOT
from tools.release_workflow.changelog.provenance import (
    RECORD,
    ArchiveEntry,
    Ownership,
    ProvenanceRecord,
    encode,
)
from tools.release_workflow.changelog.rules import RULES_FILE
from tools.release_workflow.sources.model import VersionToken

if TYPE_CHECKING:
    from pathlib import Path

    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

_ARCHIVE = archive_range("0.0.20", "0.0.23")
_INI = "[changelog]\nrecent-from = 0.0.24\n" + archive_ini("0.0.20", "0.0.23")
_UNOWNED = "docs/CHANGELOG.v0.0.1-v0.0.9.md"
_RECORD = encode(ProvenanceRecord((ArchiveEntry("docs/CHANGELOG.v0.0.10-v0.0.19.md", "0" * 64),), ()))


def test_every_file_is_read_with_gits_answers(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """Each input comes back once: the files' bytes, the record read, a candidate, the history, the HEAD commit."""
    files = {HEADER_FILE: HEADER, ROOT: root_text(released_sections(["0.0.24"]), [_ARCHIVE]),
             _ARCHIVE.file: archive_text(_ARCHIVE, released_sections(["0.0.23"])), _UNOWNED: "# Kept by hand\n"}
    raw = {RECORD: _RECORD, RULES_FILE: b"# rules\n", LEGACY_FILE: b"a => b\n"}
    inputs = planning_inputs(git_sandbox, tmp_path, PlanningProject(files, _INI, raw=raw))
    assert inputs.settings.archives == (_ARCHIVE,)
    assert inputs.document.token == VersionToken.parse("0.0.25-SNAPSHOT")
    assert inputs.header == HEADER.encode()
    assert set(inputs.files) == {ROOT, _ARCHIVE.file}
    assert (inputs.record, inputs.provenance.archives[0].file) == (_RECORD, "docs/CHANGELOG.v0.0.10-v0.0.19.md")
    assert [(candidate.file, candidate.ownership) for candidate in inputs.candidates] == [(_UNOWNED, Ownership.UNOWNED)]
    assert (inputs.rules, inputs.legacy, inputs.starter) == (b"# rules\n", None, STARTER.read_bytes())
    assert [entry.boundary.name for entry in inputs.history.entries] == ["v0.0.24", "v0.0.23"]
    assert (inputs.reservations, inputs.head) == ((), "c6")


def test_the_legacy_rules_are_read_only_without_the_rules_file(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """`.changelog.fixes` matters only to the automatic `init`, so it is read only when the rules file is missing."""
    inputs = planning_inputs(git_sandbox, tmp_path, PlanningProject({}, raw={LEGACY_FILE: b"a => b\n"}))
    assert (inputs.rules, inputs.legacy) == (None, b"a => b\n")


def test_missing_files_read_as_none(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """With only version.txt, every file is absent and the record reads as empty."""
    inputs = planning_inputs(git_sandbox, tmp_path, PlanningProject({}))
    assert (inputs.header, inputs.files, inputs.record, inputs.rules, inputs.legacy) == (None, {}, None, None, None)
    assert inputs.provenance == ProvenanceRecord((), ())
    assert inputs.candidates == ()


def test_fresh_settings_read_release_ini_again(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """An archive declared after loading shows in a fresh read only."""
    context = planning_context(git_sandbox, tmp_path, PlanningProject({}))
    write_release_ini(tmp_path, _INI)
    assert read_inputs(context, fresh_settings=False).settings.archives == ()
    assert read_inputs(context, fresh_settings=True).settings.archives == (_ARCHIVE,)


# eof
