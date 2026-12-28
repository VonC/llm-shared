"""Read every input of a generated changelog plan once: settings, version.txt, the changelog files and Git's answers.

Step 10 of v0.14.0 changelog-management (design "Target flow of the
changelog commands" and "Planning, locking and the confirmed plan"). The
plan's split guidance applies: `planning.py` passed 550 lines, so the input
reading lives here and `planning.py` keeps the plan assembly. Reading takes
no lock and writes nothing:

- `PlanningContext` is what reading needs from an invocation: the project,
  its loaded configuration and its Git port. `InvocationContext` provides
  it, and so does a test's small context.
- `read_inputs(context, *, fresh_settings)` reads the changelog settings,
  from the invocation's configuration or from `.release.ini` read again as
  the locked pass does, then `version.txt`, `changelog-header.md`, the
  root, each declared archive that exists, the provenance record, every
  undeclared archive-named file with its Git status in one status call,
  the rules file, or `.changelog.fixes` only when the rules file is
  missing, as the plan's IO table says, the commented starter, the release
  history, the reservation of the `version.txt` version and the HEAD
  commit, which the history does not keep.
- `ChangelogInputs` holds them: each file's bytes or its absence, the
  provenance record read once, and Git's answers.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Protocol

from tools.release_workflow import tags
from tools.release_workflow.changelog.legacy_rules import LEGACY_FILE
from tools.release_workflow.changelog.placement import ROOT
from tools.release_workflow.changelog.provenance import (
    RECORD,
    classify_candidates,
    read_record,
)
from tools.release_workflow.changelog.rules import RULES_FILE
from tools.release_workflow.changelog.settings import settings_from
from tools.release_workflow.configuration import read_domain
from tools.release_workflow.schemas import CHANGELOG_SCHEMA
from tools.release_workflow.sources.anchor import read_document
from tools.release_workflow.sources.model import FileView

if TYPE_CHECKING:
    from collections.abc import Mapping

    from tools.release_workflow.changelog.provenance import Candidate, ProvenanceRecord
    from tools.release_workflow.changelog.settings import ChangelogSettings
    from tools.release_workflow.configuration import Configuration
    from tools.release_workflow.git import GitExecutionContext
    from tools.release_workflow.paths import ProjectIdentity
    from tools.release_workflow.sources.anchor import VersionDocument
    from tools.release_workflow.tags import ReleaseHistoryResult, Reservation

HEADER_FILE = "changelog-header.md"
STARTER = Path(__file__).resolve().parents[3] / "templates" / "changelog-fixes.template.toml"


class PlanningContext(Protocol):
    """What reading the inputs needs from an invocation: the project, its loaded configuration and its Git port."""

    @property
    def project(self) -> ProjectIdentity:
        """Return the selected project."""
        ...

    @property
    def configuration(self) -> Configuration:
        """Return the configuration loaded for the invocation."""
        ...

    @property
    def git(self) -> GitExecutionContext:
        """Return the Git port of the invocation."""
        ...


@dataclass(frozen=True)
class ChangelogInputs:
    """Every input of a plan, read once: settings, version.txt, the files' bytes or absence, Git's answers."""

    settings: ChangelogSettings
    document: VersionDocument
    header: bytes | None
    files: Mapping[str, bytes]
    record: bytes | None
    provenance: ProvenanceRecord
    candidates: tuple[Candidate, ...]
    rules: bytes | None
    legacy: bytes | None
    starter: bytes
    history: ReleaseHistoryResult
    reservations: tuple[Reservation, ...]
    head: str


def read_inputs(context: PlanningContext, *, fresh_settings: bool) -> ChangelogInputs:
    """Read every input of a plan once, from the settings to the HEAD commit.

    Args:
        context: The invocation's project, configuration and Git port.
        fresh_settings: Read `.release.ini` again rather than take the invocation's first read, as the locked pass does.

    Raises:
        ConfigurationError: `.release.ini` read again fails, status 2.
        SourceError: version.txt is missing or malformed, status 2.
        ChangelogError: The provenance record does not read, status 2.
        RangeError: The selector refuses the history, status 2.
    """
    root = context.project.root
    sections = read_domain(context.project, CHANGELOG_SCHEMA, checked=context.configuration.minimum) if fresh_settings else context.configuration.sections
    settings = settings_from(sections)
    view = FileView()
    document = read_document(root, view)
    declared = [archive.file for archive in settings.archives]
    files = {path: content for path in (ROOT, *declared) if (content := view.read(root / path)) is not None}
    record = view.read(root / RECORD)
    provenance = read_record(record)
    rules = view.read(root / RULES_FILE)
    legacy = view.read(root / LEGACY_FILE) if rules is None else None
    return ChangelogInputs(settings, document, view.read(root / HEADER_FILE), files, record, provenance,
                           classify_candidates(root, provenance, context.git, declared=declared),
                           rules, legacy, STARTER.read_bytes(), tags.release_history(context.git, cwd=root),
                           tags.version_reservation(context.git, cwd=root, version=document.token.core),
                           context.git.head_commit(cwd=root))


# eof
