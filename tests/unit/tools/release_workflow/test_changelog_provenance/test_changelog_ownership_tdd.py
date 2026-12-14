"""Ownership of obsolete archives: the record, one status call and the four classes.

Step 7 of v0.14.0 changelog-management (design "Ownership evidence for
obsolete archives", requirement Q12). The undeclared files of `docs/` named
`CHANGELOG.v<from>-v<to>.md` are candidates, found by one listing; one
`path_status` call reads them all, none runs without a candidate. A listed,
matching, tracked and clean candidate is a source the engine may delete, in a
CRLF checkout of LF-recorded bytes too. A listed candidate that is untracked
(ignored or not, under an ignored `docs/` included), staged, unstaged or both
stops the run naming which, its bytes kept, even with
`status.showUntrackedFiles=no` configured; one a commit changed stops saying
so. An unlisted candidate is kept with a notice, and fails when one of its
released sections is also placed or alone holds an eligible release; a file
recreated by hand with the engine's preamble is never the engine's.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.changelog_support import (
    archive_range,
    archive_text,
    encoded,
    released,
    unreleased,
)
from tools.release_workflow.changelog.document import parse_generated_file
from tools.release_workflow.changelog.provenance import (
    RECORD,
    ArchiveEntry,
    Candidate,
    Ownership,
    ProvenanceRecord,
    check_candidates,
    classify_candidates,
    list_candidates,
    normalized_sha256,
    unowned_notices,
)
from tools.release_workflow.changelog.text import ChangelogError, LineEnding
from tools.release_workflow.git_environment import ConfigEntry

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tests.unit.tools.release_workflow.repository_simulation import (
        RepositoryObservations,
    )

_USAGE = 2
_ARCHIVE = "docs/CHANGELOG.v0.1.0-v0.13.9.md"
_TEXT = archive_text(archive_range("0.1.0", "0.13.9"), [released("0.13.0"), released("0.12.0")])
_RECORD = ProvenanceRecord((ArchiveEntry(_ARCHIVE, normalized_sha256(encoded(_TEXT))),))
_DECLARED = ("docs/CHANGELOG.v0.1.0-v0.9.9.md", "docs/CHANGELOG.v0.10.0-v0.13.9.md")


def _project(sandbox: GitSandbox, files: Mapping[str, bytes], *, hidden: bool = False) -> tuple[Path, RepositoryObservations]:
    """Write the files under repository B and return its root and Git port, untracked files hidden when asked."""
    root = sandbox.home / "B"
    (root / "docs").mkdir(exist_ok=True)
    for name, content in files.items():
        (root / name).write_bytes(content)
    if hidden:
        sandbox.configure(root, ConfigEntry("local", f"file:{root / '.git/config'}", "status.showuntrackedfiles", "no"))
    return root, sandbox.context()


def _stopped(candidates: tuple[Candidate, ...]) -> str:
    """Run the stop check and return its status 2 message."""
    with pytest.raises(ChangelogError) as caught:
        check_candidates(candidates)
    assert caught.value.exit_code == _USAGE
    return str(caught.value)


@pytest.mark.parametrize("ending", list(LineEnding))
def test_a_listed_matching_tracked_clean_archive_is_a_source(git_sandbox: GitSandbox, ending: LineEnding) -> None:
    """Recorded LF bytes match an LF or a CRLF checkout; tracked and clean, the archive is a source."""
    content = encoded(_TEXT, ending)
    root, git = _project(git_sandbox, {_ARCHIVE: content})
    candidates = classify_candidates(root, _RECORD, git, declared=_DECLARED)
    assert candidates == (Candidate(_ARCHIVE, content, Ownership.SOURCE),)
    check_candidates(candidates)
    assert git.facts.history.calls == [("path_status", _ARCHIVE)]


@pytest.mark.parametrize(("codes", "detail", "said"), [
    (("??",), "untracked", "Git does not track it (untracked)"),
    (("!!",), "untracked and ignored", "Git does not track it (untracked and ignored)"),
    (("M ",), "staged changes", "it has staged changes in Git"),
    ((" M",), "unstaged changes", "it has unstaged changes in Git"),
    (("MM",), "staged and unstaged changes", "it has staged and unstaged changes in Git"),
])
def test_local_changes_stop_naming_which(git_sandbox: GitSandbox, codes: tuple[str, ...], detail: str, said: str) -> None:
    """Untracked, staged, unstaged or both stops the run naming which, even with the recorded bytes on disk."""
    content = encoded(_TEXT, LineEnding.CRLF)
    root, git = _project(git_sandbox, {_ARCHIVE: content})
    git.facts.history.status(_ARCHIVE, *codes)
    candidates = classify_candidates(root, _RECORD, git, declared=_DECLARED)
    assert candidates == (Candidate(_ARCHIVE, content, Ownership.LOCAL_CHANGES, detail),)
    message = _stopped(candidates)
    assert f"- {_ARCHIVE}: {RECORD} lists it as an archive the engine wrote, but {said}" in message
    assert message.startswith("obsolete archives the engine may not delete; it stops before any write")
    assert (root / _ARCHIVE).read_bytes() == content


def test_an_archive_a_commit_changed_stops_saying_so(git_sandbox: GitSandbox) -> None:
    """Tracked and clean but differing by more than line endings: a commit changed it after the engine wrote it."""
    content = encoded(_TEXT + "Edited by hand.\n", LineEnding.CRLF)
    root, git = _project(git_sandbox, {_ARCHIVE: content})
    candidates = classify_candidates(root, _RECORD, git, declared=_DECLARED)
    assert candidates == (Candidate(_ARCHIVE, content, Ownership.CHANGED_BY_COMMIT, "more than line endings"),)
    message = _stopped(candidates)
    assert "a commit changed it after the engine wrote it" in message
    assert "by more than line endings" in message


def test_an_unlisted_hand_recreated_archive_is_kept_with_a_notice(git_sandbox: GitSandbox) -> None:
    """The engine's own preamble proves nothing: an unlisted file is unowned, kept and reported."""
    content = encoded(_TEXT)
    root, git = _project(git_sandbox, {_ARCHIVE: content})
    candidates = classify_candidates(root, ProvenanceRecord(), git, declared=_DECLARED)
    assert candidates == (Candidate(_ARCHIVE, content, Ownership.UNOWNED),)
    check_candidates(candidates)
    parsed = parse_generated_file(_ARCHIVE, content)
    assert unowned_notices([parsed], {}, set()) == (
        f"{_ARCHIVE} is kept: {RECORD} does not list it as an archive the engine wrote, so the engine neither reads "
        "nor deletes it",)
    assert (root / _ARCHIVE).read_bytes() == content


@pytest.mark.parametrize(("placed", "releases", "detail"), [
    ({(0, 13, 0): _DECLARED[1]}, set[tuple[int, int, int]](),
     f"{_ARCHIVE}:13: section 0.13.0 is also in {_DECLARED[1]}; {RECORD} does not list this file"),
    ({}, {(0, 12, 0)}, f"{_ARCHIVE}:21: this file holds the only copy of release 0.12.0, which its declared destination lacks"),
])
def test_an_unowned_section_placed_elsewhere_or_alone_fails(placed: dict[tuple[int, int, int], str],
                                                            releases: set[tuple[int, int, int]], detail: str) -> None:
    """An unowned copy of a placed section, or the only copy of an eligible release, fails naming its line."""
    text = archive_text(archive_range("0.1.0", "0.13.9"), [unreleased("0.14.0"), released("0.13.0"), released("0.12.0")])
    parsed = parse_generated_file(_ARCHIVE, encoded(text))
    with pytest.raises(ChangelogError) as caught:
        unowned_notices([parsed], placed, releases)
    assert caught.value.exit_code == _USAGE
    assert detail in str(caught.value)


def test_one_status_call_for_every_candidate_and_none_without(git_sandbox: GitSandbox) -> None:
    """Only undeclared archive-named files are candidates, read in one call; no candidate, no call."""
    other = "docs/CHANGELOG.v0.14.0-v0.14.9.md"
    root, git = _project(git_sandbox, {_ARCHIVE: encoded(_TEXT), other: encoded(_TEXT), _DECLARED[0]: b"declared",
                                       "docs/CHANGELOG.md": b"root", "docs/CHANGELOG.v0.1-v0.2.md": b"short",
                                       "docs/notes.md": b"notes"})
    (root / "docs/CHANGELOG.v1.0.0-v1.0.1.md").mkdir()
    candidates = classify_candidates(root, _RECORD, git, declared=_DECLARED)
    assert [(candidate.file, candidate.ownership) for candidate in candidates] == [
        (_ARCHIVE, Ownership.SOURCE), (other, Ownership.UNOWNED)]
    assert git.facts.history.calls == [("path_status", _ARCHIVE, other)]
    assert classify_candidates(root, _RECORD, git, declared=(*_DECLARED, _ARCHIVE, other)) == ()
    assert list_candidates(root / "B", ()) == ()
    assert len(git.facts.history.calls) == 1


def test_ignored_recreation_is_kept(git_sandbox: GitSandbox) -> None:
    """Deleted from the index and recreated with the recorded bytes at an ignored path, the archive stops the run."""
    content = encoded(_TEXT)
    root, git = _project(git_sandbox, {_ARCHIVE: content}, hidden=True)
    git.facts.history.status(_ARCHIVE, "D ", "!!")
    candidates = classify_candidates(root, _RECORD, git, declared=_DECLARED)
    assert candidates == (Candidate(_ARCHIVE, content, Ownership.LOCAL_CHANGES, "untracked and ignored"),)
    assert "Git does not track it (untracked and ignored)" in _stopped(candidates)
    assert (root / _ARCHIVE).read_bytes() == content


@pytest.mark.parametrize("ignored", [_ARCHIVE, "docs/"])
def test_ignored_parent_directory_is_kept(git_sandbox: GitSandbox, ignored: str) -> None:
    """Under an ignored `docs/`, by a file record or a directory record, the recorded archive stops the run."""
    content = encoded(_TEXT)
    root, git = _project(git_sandbox, {_ARCHIVE: content}, hidden=True)
    git.facts.history.status(ignored, "!!")
    candidates = classify_candidates(root, _RECORD, git, declared=_DECLARED)
    assert candidates == (Candidate(_ARCHIVE, content, Ownership.LOCAL_CHANGES, "untracked and ignored"),)
    assert "Git does not track it (untracked and ignored)" in _stopped(candidates)
    assert (root / _ARCHIVE).read_bytes() == content


# eof
