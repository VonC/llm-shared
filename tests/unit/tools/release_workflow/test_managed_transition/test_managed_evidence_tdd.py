"""Shared evidence: domains, per-file actions, fixed manifest bytes and the listing of both prefixes.

Step 2 of v0.14.0 changelog-management (design decision Q23, plan decisions
Q01 and Q02). Two manifests the version encoder wrote before the extraction
are kept as fixed bytes: the shared decoder reads them to the expected records
and the version layer's encoder writes each back byte for byte, so a defect
shared by the new encoder and decoder cannot make both sides agree. A created
or a deleted file alone carries an `action` member; decoding refuses an
unknown action, an explicit `replace` and an action contradicting the
recorded existence. The listing reads the artifact home once for both
prefixes, each entry naming its domain, and an unreadable manifest keeps the
names of the files its directory holds. The version layer keeps its call
contract: `allocate(prepared, now, pid)` creates a version directory and
still stops after two taken names with `attempts=2`, and `find_evidence`
ignores changelog directories and returns item 2's `EvidenceEntry(path,
manifest, empty)`, which still builds directly.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.managed_transition_support import (
    CHANGELOG_EVIDENCE,
    Recorder,
    changelog_manifest,
    digest,
    managed_project,
)
from tests.unit.tools.release_workflow.version_support import (
    EVIDENCE_NAME,
    FIXED_NOW,
    TRANSITION_PID,
    declare_evidence,
)
from tools.release_workflow import managed_evidence, version_evidence
from tools.release_workflow.managed_evidence import (
    CHANGELOG_DOMAIN,
    STANDALONE,
    VERSION_DOMAIN,
    Capture,
    EvidenceDirectory,
    EvidenceDomain,
    EvidenceError,
    EvidenceFile,
    EvidenceKind,
    EvidenceManifest,
    EvidenceState,
    FileAction,
    allocate,
    evidence_files,
    find_all_evidence,
    remove_managed,
    write_evidence,
)
from tools.release_workflow.managed_files import replace_bytes

if TYPE_CHECKING:
    from collections.abc import Iterator

_CREATED = "2026-11-09T12:00:00+01:00"


def _hex(content: bytes) -> bytes:
    """Return the SHA-256 of fixed bytes as the ASCII the encoder writes."""
    return digest(content).encode("ascii")


# Written by the version_evidence encoder of item 2 before the extraction (2026-12-06). Each digest is the SHA-256
# of the fixed bytes named beside it, inserted at its place so that no opaque value is spelled in the source.
_STANDALONE_BYTES = (
    b'{\n  "version": 1,\n  "owner": "standalone",\n  "target": "0.14.0",\n  "state": "writing",\n'
    b'  "created": "2026-11-09T12:00:00+01:00",\n  "files": [\n'
    b'    {\n      "path": "version.txt",\n      "sha256": "%b",\n      "exists": true,\n      "copy": "original.1"\n    },\n'
    b'    {\n      "path": "docs/Caf\xc3\xa9.env",\n      "sha256": "%b",\n      "exists": true,\n      "copy": "original.2"\n    },\n'
    b'    {\n      "path": "gone.txt",\n      "sha256": null,\n      "exists": false,\n      "copy": null\n    }\n  ]\n}\n'
) % (_hex(b"0.13.0\n"), _hex(b"V=0.13.0\r\n"))
_LIFECYCLE_BYTES = (
    b'{\n  "version": 1,\n  "owner": "release-0.14.0",\n  "target": "0.14.0-SNAPSHOT",\n  "state": "complete",\n'
    b'  "created": "2026-11-09T12:00:00+01:00",\n  "files": [\n'
    b'    {\n      "path": "package.json",\n      "sha256": "%b",\n      "exists": true,\n      "copy": "original.1"\n    }\n  ]\n}\n'
) % (_hex(b'{"version": "0.13.0"}\n'),)
_STANDALONE_RECORD = EvidenceManifest(STANDALONE, "0.14.0", EvidenceState.WRITING, _CREATED, (
    EvidenceFile("version.txt", digest(b"0.13.0\n"), exists=True, copy="original.1"),
    EvidenceFile("docs/Café.env", digest(b"V=0.13.0\r\n"), exists=True, copy="original.2"),
    EvidenceFile("gone.txt", None, exists=False, copy=None),
))
_LIFECYCLE_RECORD = EvidenceManifest("release-0.14.0", "0.14.0-SNAPSHOT", EvidenceState.COMPLETE, _CREATED, (
    EvidenceFile("package.json", digest(b'{"version": "0.13.0"}\n'), exists=True, copy="original.1"),
))


@pytest.mark.parametrize(("content", "record"), [(_STANDALONE_BYTES, _STANDALONE_RECORD), (_LIFECYCLE_BYTES, _LIFECYCLE_RECORD)])
def test_fixed_version_manifests_decode_and_encode_back_byte_for_byte(content: bytes, record: EvidenceManifest) -> None:
    """The shared decoder reads item 2's bytes; the version layer's encoder writes them back unchanged."""
    decoded = EvidenceManifest.decode(content)
    assert decoded == record
    assert {item.action for item in decoded.files} == {FileAction.REPLACE}
    assert version_evidence.EvidenceManifest.decode(content).encode() == content
    assert record.encode() == content


def test_domains_name_their_prefix_and_the_version_layer_reexports_the_shared_names() -> None:
    """Two domains, one prefix each; the version layer's names are the shared objects."""
    assert (EvidenceDomain("version", "a.version-transition."),
                                                  EvidenceDomain("changelog", "a.changelog-transition.")) == (VERSION_DOMAIN, CHANGELOG_DOMAIN)
    assert VERSION_DOMAIN.prefix == version_evidence.EVIDENCE_PREFIX
    shared = ("STANDALONE", "ATTEMPT_LIMIT", "EvidenceManifest", "EvidenceState", "EvidenceKind", "EvidenceFile",
              "EvidenceError", "EvidenceDirectory", "evidence_files", "remove_managed", "write_evidence")
    assert all(getattr(version_evidence, name) is getattr(managed_evidence, name) for name in shared)


_CREATE = EvidenceFile("docs/new.md", None, exists=False, copy=None, action=FileAction.CREATE)
_REPLACE = EvidenceFile("CHANGELOG.md", digest(b"root\n"), exists=True, copy="original.1")
_DELETE = EvidenceFile("docs/old.md", digest(b"old\n"), exists=True, copy="original.2", action=FileAction.DELETE)


def test_created_and_deleted_files_alone_carry_an_action() -> None:
    """The `action` member follows the four item 2 members, only for a create or a delete."""
    manifest = EvidenceManifest(STANDALONE, "0.14.0", EvidenceState.WRITING, _CREATED, (_CREATE, _REPLACE, _DELETE))
    entries = json.loads(manifest.encode())["files"]
    assert [list(entry) for entry in entries] == [["path", "sha256", "exists", "copy", "action"], ["path", "sha256", "exists", "copy"],
                                                  ["path", "sha256", "exists", "copy", "action"]]
    assert [entry.get("action") for entry in entries] == ["create", None, "delete"]
    assert EvidenceManifest.decode(manifest.encode()) == manifest


_VALID = json.loads(_LIFECYCLE_BYTES)
_ABSENT = {"path": "docs/new.md", "sha256": None, "exists": False, "copy": None}
_PRESENT = {"path": "docs/old.md", "sha256": "x", "exists": True, "copy": "original.1"}


@pytest.mark.parametrize("entry", [
    {**_ABSENT, "action": "replace"}, {**_ABSENT, "action": "move"}, {**_ABSENT, "action": 1}, {**_ABSENT, "action": None},
    {**_PRESENT, "action": "create"}, {**_ABSENT, "copy": "original.1", "action": "create"},
    {**_ABSENT, "action": "delete"}, {**_PRESENT, "copy": None, "action": "delete"}, {**_ABSENT, "action": "create", "extra": 1},
])
def test_decoding_refuses_an_unknown_or_contradicting_action(entry: dict[str, object]) -> None:
    """An action other than create or delete, or one the recorded existence contradicts, is unreadable."""
    with pytest.raises(ValueError, match="manifest"):
        EvidenceManifest.decode(json.dumps({**_VALID, "files": [entry]}).encode())


@pytest.mark.parametrize("content", [
    b"[]", b'{"version": 1, "version": 1}', json.dumps({**_VALID, "version": 2}).encode(), json.dumps({**_VALID, "owner": 1}).encode(),
    json.dumps({**_VALID, "files": ["x"]}).encode(), json.dumps({**_VALID, "files": [{**_ABSENT, "exists": 1}]}).encode(),
    json.dumps({**_VALID, "files": [{**_PRESENT, "copy": "../CHANGELOG.md"}]}).encode(),
])
def test_decoding_stays_strict_for_both_domains(content: bytes) -> None:
    """Item 2's refusals hold for every entry: shape, duplicates, version, types and copy names."""
    with pytest.raises(ValueError, match="manifest"):
        EvidenceManifest.decode(content)


def test_written_evidence_keeps_each_copy_and_each_absence(tmp_path: Path) -> None:
    """A copy per existing file, none for an absent one; a copy name leaving the directory is never removed."""
    project = managed_project(tmp_path, {"CHANGELOG.md": b"root\n"})
    captures = (Capture(tmp_path / "docs" / "new.md", None), Capture(tmp_path / "CHANGELOG.md", b"root\n"))
    manifest = EvidenceManifest.of(STANDALONE, "0.14.0", FIXED_NOW, evidence_files(tmp_path, captures, {captures[0].path: FileAction.CREATE}))
    directory = allocate(project.prepared, FIXED_NOW, TRANSITION_PID, domain=CHANGELOG_DOMAIN)
    evidence = write_evidence(directory, manifest, captures, replace=replace_bytes, remove=remove_managed)
    assert (evidence.copy_path("CHANGELOG.md"), evidence.copy_path("docs/new.md")) == (evidence.path / "original.1", None)
    assert (evidence.path / "original.1").read_bytes() == b"root\n"
    outside = EvidenceFile("CHANGELOG.md", None, exists=True, copy="../CHANGELOG.md")
    unsafe = EvidenceDirectory(directory, EvidenceManifest(STANDALONE, "0.14.0", EvidenceState.COMPLETE, _CREATED, (outside,)))
    with pytest.raises(EvidenceError, match="outside the evidence directory"):
        unsafe.delete(remove_managed)
    assert (tmp_path / "CHANGELOG.md").read_bytes() == b"root\n"


def test_a_failed_write_whose_cleanup_fails_names_what_remains(tmp_path: Path) -> None:
    """The manifest cannot be written and the copy cannot be removed: status 1 names the directory."""
    project = managed_project(tmp_path, {"CHANGELOG.md": b"root\n"})
    recorder = Recorder(project.home, fail_evidence=lambda name, content: name == "manifest.json" or (name == "original.1" and content is None))
    captures = (Capture(tmp_path / "CHANGELOG.md", b"root\n"),)
    manifest = EvidenceManifest.of(STANDALONE, "0.14.0", FIXED_NOW, evidence_files(tmp_path, captures))
    directory = allocate(project.prepared, FIXED_NOW, TRANSITION_PID, domain=CHANGELOG_DOMAIN)
    with pytest.raises(EvidenceError, match=r"manifest\.json.*with its copies and manifest remains") as caught:
        write_evidence(directory, manifest, captures, replace=recorder.replace, remove=recorder.remove)
    assert caught.value.exit_code == 1
    assert (directory.path / "original.1").read_bytes() == b"root\n"


def test_allocation_failure_other_than_a_taken_name_fails_at_once(tmp_path: Path) -> None:
    """A home removed after preparation cannot hold evidence: status 1, nothing created."""
    project = managed_project(tmp_path, {})
    (project.home / ".gitignore").unlink()
    project.home.rmdir()
    with pytest.raises(EvidenceError, match=r"cannot create evidence directory a\.changelog-transition\.") as caught:
        allocate(project.prepared, FIXED_NOW, TRANSITION_PID, domain=CHANGELOG_DOMAIN)
    assert caught.value.exit_code == 1
    assert not project.home.exists()


def test_evidence_files_record_each_planned_action(tmp_path: Path) -> None:
    """A copy is numbered for each existing file; a planned create or delete is recorded with it."""
    created, root_file, deleted = tmp_path / "docs" / "new.md", tmp_path / "CHANGELOG.md", tmp_path / "docs" / "old.md"
    captures = (Capture(created, None), Capture(root_file, b"root\n"), Capture(deleted, b"old\n"))
    actions = {created: FileAction.CREATE, deleted: FileAction.DELETE}
    assert evidence_files(tmp_path, captures, actions) == (_CREATE, _REPLACE, _DELETE)
    assert evidence_files(tmp_path, captures[1:]) == (_REPLACE, EvidenceFile("docs/old.md", digest(b"old\n"), exists=True, copy="original.2"))


def _complete(owner: str = STANDALONE) -> bytes:
    """Encode a complete manifest with no file."""
    return EvidenceManifest(owner, "0.14.0", EvidenceState.COMPLETE, FIXED_NOW.isoformat(), ()).encode()


def test_listing_finds_both_prefixes_each_naming_its_domain(tmp_path: Path) -> None:
    """One sorted listing of the home; other names, files and nested directories are ignored."""
    project = managed_project(tmp_path, {})
    home = project.home
    declare_evidence(home, EVIDENCE_NAME, _complete())
    declare_evidence(home, CHANGELOG_EVIDENCE, changelog_manifest(), {"original.1": b"root", "original.2": b"old"})
    declare_evidence(home, "a.changelog-transition.x", b"{not json", {"original.1": b"root"})
    declare_evidence(home, "a.changelog-transition.y", None)
    declare_evidence(home, "a.changelog-transition.z", _complete("release-0.14.0"))
    declare_evidence(home, "a.other-transition.1", _complete())
    declare_evidence(home / "nested", "a.changelog-transition.n", changelog_manifest())
    (home / "a.changelog-transition.file").write_bytes(b"not a directory")
    entries = find_all_evidence(project.declaration)
    assert [(entry.path.name, entry.domain, entry.kind, entry.owner) for entry in entries] == [
        (CHANGELOG_EVIDENCE, CHANGELOG_DOMAIN, EvidenceKind.INTERRUPTED, STANDALONE),
        ("a.changelog-transition.x", CHANGELOG_DOMAIN, EvidenceKind.UNREADABLE, None),
        ("a.changelog-transition.y", CHANGELOG_DOMAIN, EvidenceKind.RESIDUE, None),
        ("a.changelog-transition.z", CHANGELOG_DOMAIN, EvidenceKind.LIFECYCLE, "release-0.14.0"),
        (EVIDENCE_NAME, VERSION_DOMAIN, EvidenceKind.RESIDUE, STANDALONE),
    ]
    assert [None if entry.held is None else sorted(entry.held) for entry in entries] == [None, ["manifest.json", "original.1"], [], None, None]
    only = find_all_evidence(project.declaration, domains=(VERSION_DOMAIN,))
    assert [entry.path.name for entry in only] == [EVIDENCE_NAME]
    listed = version_evidence.find_evidence(project.declaration)
    assert [(entry.path, entry.manifest, entry.empty) for entry in listed] == [(entry.path, entry.manifest, False) for entry in only]


def test_version_entries_keep_their_former_shape(tmp_path: Path) -> None:
    """`EvidenceEntry(path, manifest, empty=False)` builds as before; the version listing marks an empty directory `empty`."""
    project = managed_project(tmp_path, {})
    empty = declare_evidence(project.home, EVIDENCE_NAME, None)
    unreadable = declare_evidence(project.home, EVIDENCE_NAME + "-2", b"{not json")
    complete = declare_evidence(project.home, EVIDENCE_NAME + "-3", _complete())
    entries = version_evidence.find_evidence(project.declaration)
    assert [(entry.path, entry.empty, entry.kind, entry.owner, entry.domain) for entry in entries] == [
        (empty, True, EvidenceKind.RESIDUE, None, VERSION_DOMAIN), (unreadable, False, EvidenceKind.UNREADABLE, None, VERSION_DOMAIN),
        (complete, False, EvidenceKind.RESIDUE, STANDALONE, VERSION_DOMAIN)]
    manifest = EvidenceManifest.decode((complete / "manifest.json").read_bytes())
    built = version_evidence.EvidenceEntry(complete, manifest)
    assert (built.empty, built.kind, version_evidence.EvidenceEntry(empty, None, empty=True).kind) == (False, EvidenceKind.RESIDUE, EvidenceKind.RESIDUE)
    built.delete(project.prepared.project, remove_managed)
    assert not complete.exists()


def test_a_directory_that_cannot_be_listed_is_unreadable(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """No manifest and no listing: unreadable, with no names held."""
    project = managed_project(tmp_path, {})
    evidence = declare_evidence(project.home, CHANGELOG_EVIDENCE, None)
    iterdir = Path.iterdir

    def denied(path: Path) -> Iterator[Path]:
        if path == evidence:
            msg = f"{path} is denied"
            raise PermissionError(msg)
        return iterdir(path)

    monkeypatch.setattr(Path, "iterdir", denied)
    (entry,) = find_all_evidence(project.declaration)
    assert (entry.kind, entry.held, entry.manifest) == (EvidenceKind.UNREADABLE, None, None)


def test_listing_without_a_home_finds_nothing(tmp_path: Path) -> None:
    """Read commands may run before any artifact home exists."""
    project = managed_project(tmp_path, {})
    (project.home / ".gitignore").unlink()
    project.home.rmdir()
    assert find_all_evidence(project.declaration) == ()


def test_allocation_names_the_directory_after_its_domain(tmp_path: Path) -> None:
    """The shared allocation takes the domain; the version wrapper keeps `allocate(prepared, now, pid)`."""
    project = managed_project(tmp_path, {})
    changelog = allocate(project.prepared, FIXED_NOW, TRANSITION_PID, domain=CHANGELOG_DOMAIN)
    version = version_evidence.allocate(project.prepared, FIXED_NOW, TRANSITION_PID)
    assert (changelog.path.name, version.path.name) == (CHANGELOG_EVIDENCE, EVIDENCE_NAME)
    assert version_evidence.allocate(project.prepared, FIXED_NOW, TRANSITION_PID).path.name == EVIDENCE_NAME + "-2"


def test_version_allocation_still_stops_after_two_taken_names(tmp_path: Path) -> None:
    """`attempts=2` passes through the wrapper: the existing error, status 1, nothing created."""
    project = managed_project(tmp_path, {})
    declare_evidence(project.home, EVIDENCE_NAME, None)
    declare_evidence(project.home, EVIDENCE_NAME + "-2", None)
    with pytest.raises(EvidenceError, match=r"no free evidence directory after 2 attempts") as caught:
        version_evidence.allocate(project.prepared, FIXED_NOW, TRANSITION_PID, attempts=2)
    assert caught.value.exit_code == 1
    assert sorted(path.name for path in project.home.iterdir()) == [".gitignore", EVIDENCE_NAME, EVIDENCE_NAME + "-2"]


# eof
