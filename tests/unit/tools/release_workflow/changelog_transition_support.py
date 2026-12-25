"""Shared builders of the changelog transition tests: projects, ports, prompts and a lock that fails to release.

Step 11 of v0.14.0 changelog-management. Each project is written in the
sandbox's repository `A` by `changelog_support.transition_context`, so its
artifact home can be prepared and locked: `version.txt` holds
`0.0.25-SNAPSHOT` with one line of notes, `v0.0.23` and `v0.0.24` are tagged
on `c4` and `c5` with HEAD on `c6`, the root holds the target's unreleased
section and both releases (`STANDARD`), the rules file is present, and the
artifact home does not exist yet. `split_project` declares the archive split
of the Step 10 preview test, the old archive owned by the provenance record;
`linked_project` keeps the root's link to that archive, which no longer
exists or is declared, so the link goes: a repartition writing the root only.

- `ports` binds a `FakeStarter`, a confirm port and a `Recorder` of the
  managed writes, its probe replaced by the case's `lock_facts`.
- `Prompt` is an interactive answer: it records each preview it shows and
  whether the lock record exists while it asks, and may change a file
  before answering.
- `release_fails` builds real operation locks whose release fails after
  releasing.
- `record_bytes` reads the preview record, `None` when absent;
  `remembered` prepares the artifact home and writes a record of another
  plan (`OTHER_DIGEST`) made at a given time.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING

from tests.unit.tools.release_workflow.changelog_support import (
    HEADER,
    PlanningProject,
    archive_ini,
    archive_range,
    archive_text,
    released_sections,
    root_text,
    unreleased,
)
from tools.release_workflow.artifacts import prepare_artifacts
from tools.release_workflow.changelog.inputs import HEADER_FILE, STARTER
from tools.release_workflow.changelog.placement import ROOT
from tools.release_workflow.changelog.preview_record import (
    RECORD_FILE,
    PreviewRecord,
    encode_record,
)
from tools.release_workflow.changelog.provenance import (
    RECORD,
    ArchiveEntry,
    ProvenanceRecord,
    encode,
    normalized_sha256,
)
from tools.release_workflow.changelog.rules import RULES_FILE
from tools.release_workflow.changelog.transition import ChangelogPorts
from tools.release_workflow.operation_lock import OperationLock, OperationLockError

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import datetime
    from pathlib import Path

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.changelog_cliff_fake import FakeStarter
    from tests.unit.tools.release_workflow.managed_transition_support import Recorder
    from tools.release_workflow.artifacts import (
        ArtifactDeclaration,
        PreparedArtifacts,
    )
    from tools.release_workflow.changelog.transition import ChangelogContext
    from tools.release_workflow.windows_process import ProcessIdentity, ProcessState

TARGET = "0.0.25-SNAPSHOT"
NOTES = "\nTransition notes.\n"
RELEASED = released_sections(["0.0.24", "0.0.23"])
RULES = {RULES_FILE: STARTER.read_bytes()}
OLD = archive_range("0.0.20", "0.0.24")
SPLIT_INI = "[changelog]\nrecent-from = 0.0.25\n" + archive_ini("0.0.20", "0.0.23") + archive_ini("0.0.24", "0.0.24")
LOCK_RECORD = "a.release-operation.lock"
OTHER_DIGEST = "0" * 64


def files(*sections: str) -> dict[str, str]:
    """Return the header and a root holding the sections, without links."""
    return {HEADER_FILE: HEADER, ROOT: root_text(sections)}


STANDARD = PlanningProject(files(unreleased(TARGET), *RELEASED), notes=NOTES, raw=RULES)


def split_project() -> PlanningProject:
    """Split the declared `0.0.20-0.0.24` archive the engine wrote into `0.0.20-0.0.23` and `0.0.24-0.0.24`."""
    archive = archive_text(OLD, RELEASED)
    record = encode(ProvenanceRecord((ArchiveEntry(OLD.file, normalized_sha256(archive.encode())),), ()))
    project_files = {HEADER_FILE: HEADER, ROOT: root_text([unreleased(TARGET)], [OLD]), OLD.file: archive}
    return PlanningProject(project_files, SPLIT_INI, notes=NOTES, raw={**RULES, RECORD: record})


def linked_project() -> PlanningProject:
    """Keep every section in the root, which still links the undeclared `0.0.20-0.0.24` archive: the link goes.

    A repartition that writes the root alone, the cheapest plan that needs confirmation.
    """
    return PlanningProject({HEADER_FILE: HEADER, ROOT: root_text([unreleased(TARGET), *RELEASED], [OLD])}, notes=NOTES,
                           raw=RULES)


def never(preview: str) -> bool:
    """Fail: no prompt is expected."""
    msg = f"no prompt expected, got {preview!r}"
    raise AssertionError(msg)


@dataclass
class Prompt:
    """An interactive answer recording each preview, whether the lock record exists meanwhile, and an optional change."""

    answer: bool
    home: Path
    change: Callable[[], None] | None = None
    previews: list[str] = field(default_factory=list[str])
    locked: list[bool] = field(default_factory=list[bool])

    def __call__(self, preview: str) -> bool:
        """Record the preview and the lock state, make the change, then answer."""
        self.previews.append(preview)
        self.locked.append((self.home / LOCK_RECORD).exists())
        if self.change is not None:
            self.change()
        return self.answer


def ports(lock_facts: LockFacts, starter: FakeStarter, recorder: Recorder, *,
          confirm: Callable[[str], bool] = never) -> ChangelogPorts:
    """Bind the fake starter, the prompt and the recorded writes, with the case's lock probe."""
    return ChangelogPorts(starter, confirm, replace(recorder.ports(), probe=lock_facts.probe))


@dataclass(frozen=True)
class _FailingRelease:
    """A real operation lock whose release fails once it has released."""

    lock: OperationLock

    def acquire(self) -> _FailingRelease:
        """Take the real lock."""
        self.lock.acquire()
        return self

    def verify_held(self, declaration: ArtifactDeclaration) -> PreparedArtifacts:
        """Check the real lock."""
        return self.lock.verify_held(declaration)

    def release(self) -> None:
        """Release the real lock, then fail."""
        self.lock.release()
        msg = "injected release failure"
        raise OperationLockError(msg)


def release_fails(artifacts: PreparedArtifacts, *, probe: Callable[[ProcessIdentity], ProcessState]) -> _FailingRelease:
    """Build a real lock whose release fails after releasing, as a lock factory."""
    return _FailingRelease(OperationLock(artifacts, probe=probe))


def record_bytes(context: ChangelogContext) -> bytes | None:
    """Read the preview record in the artifact home, `None` when absent."""
    path = context.artifacts.home / RECORD_FILE
    return path.read_bytes() if path.exists() else None


def remembered(context: ChangelogContext, created: datetime) -> bytes:
    """Prepare the artifact home and remember a preview of another plan, made at `created`; return the record's bytes."""
    prepare_artifacts(context.artifacts, context.git)
    content = encode_record(PreviewRecord(OTHER_DIGEST, created))
    (context.artifacts.home / RECORD_FILE).write_bytes(content)
    return content


# eof
