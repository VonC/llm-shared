"""The preview record store: read, write and remove `a.changelog-preview.local.json` in the artifact home.

Step 11 of v0.14.0 changelog-management (design "Commands, operation tokens
and options"). The store's callers hold the operation lock; here a prepared
home stands for it (`managed_transition_support.managed_project`), and the
writes go through the transition's default ports:

- No file reads as `None`; a written record reads back.
- A write reads the record again first: a later record is kept, so an older
  invocation never erases a newer preview, with no replan asked; a record of
  another plan with the same time is settled by the caller's replan, the
  record of the plan it gives staying, whichever of the two or neither; the
  same plan at the same time, an earlier or an undecodable record is
  replaced.
- Removing for one digest leaves a record holding another, an absent one or
  an undecodable one; removing for no digest removes whatever is there and
  says when there was nothing.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.managed_transition_support import managed_project
from tools.release_workflow.changelog.preview_record import (
    RECORD_FILE,
    PreviewRecord,
    encode_record,
    read_record,
    remove_record,
    write_record,
)
from tools.release_workflow.managed_evidence import remove_managed
from tools.release_workflow.managed_files import replace_bytes

if TYPE_CHECKING:
    from pathlib import Path

    from tools.release_workflow.artifacts import PreparedArtifacts

_ZONE = timezone(timedelta(hours=1))
_EARLY = PreviewRecord("a" * 64, datetime(2026, 12, 10, 8, 0, tzinfo=_ZONE))
_LATE = PreviewRecord("b" * 64, datetime(2026, 12, 10, 9, 0, tzinfo=_ZONE))
_SAME_TIME = PreviewRecord("c" * 64, _EARLY.created)
_THIRD = "d" * 64


def _prepared(tmp_path: Path) -> PreparedArtifacts:
    """Prepare an artifact home holding no record."""
    return managed_project(tmp_path, {}).prepared


def _unasked() -> str:
    """Stand for a replan the write must not ask for: no record of another plan has the same time."""
    msg = "no replan expected"
    raise AssertionError(msg)


def test_a_written_record_reads_back(tmp_path: Path) -> None:
    """Nothing reads as `None`; a written record reads back equal, as its encoded bytes."""
    prepared = _prepared(tmp_path)
    assert read_record(prepared) is None
    assert write_record(prepared, _EARLY, replace=replace_bytes, current_digest=_unasked) == _EARLY
    assert read_record(prepared) == _EARLY
    assert (prepared.home / RECORD_FILE).read_bytes() == encode_record(_EARLY)


def test_a_write_keeps_a_later_record_and_replaces_an_earlier_one(tmp_path: Path) -> None:
    """An older invocation's write after a newer preview keeps the newer one; a newer write replaces an older one."""
    prepared = _prepared(tmp_path)
    write_record(prepared, _LATE, replace=replace_bytes, current_digest=_unasked)
    assert write_record(prepared, _EARLY, replace=replace_bytes, current_digest=_unasked) == _LATE
    assert read_record(prepared) == _LATE
    other = _prepared(tmp_path / "other")
    write_record(other, _EARLY, replace=replace_bytes, current_digest=_unasked)
    assert write_record(other, _LATE, replace=replace_bytes, current_digest=_unasked) == _LATE


@pytest.mark.parametrize(("current", "kept"), [(_EARLY.digest, _EARLY), (_THIRD, _EARLY), (_SAME_TIME.digest, _SAME_TIME)],
                         ids=["record-current", "neither-current", "new-current"])
def test_an_equal_time_keeps_the_record_of_the_current_plan(tmp_path: Path, current: str, kept: PreviewRecord) -> None:
    """Another plan at the same time: the replan's digest decides, and the record of the current plan stays."""
    prepared = _prepared(tmp_path)
    write_record(prepared, _EARLY, replace=replace_bytes, current_digest=_unasked)
    asked: list[str] = []

    def current_digest() -> str:
        asked.append(current)
        return current

    assert write_record(prepared, _SAME_TIME, replace=replace_bytes, current_digest=current_digest) == kept
    assert (read_record(prepared), asked) == (kept, [current])


def test_an_equal_time_of_the_same_plan_needs_no_replan(tmp_path: Path) -> None:
    """The same plan at the same time is written again with no replan."""
    prepared = _prepared(tmp_path)
    write_record(prepared, _EARLY, replace=replace_bytes, current_digest=_unasked)
    assert write_record(prepared, _EARLY, replace=replace_bytes, current_digest=_unasked) == _EARLY


def test_a_write_replaces_an_undecodable_record(tmp_path: Path) -> None:
    """Bytes that hold no record give way to the new one."""
    prepared = _prepared(tmp_path)
    (prepared.home / RECORD_FILE).write_bytes(b"{")
    assert write_record(prepared, _EARLY, replace=replace_bytes, current_digest=_unasked) == _EARLY
    assert read_record(prepared) == _EARLY


def test_removing_for_one_digest_leaves_another(tmp_path: Path) -> None:
    """Only the record holding the given digest goes; another, an absent or an undecodable one stays as it is."""
    prepared = _prepared(tmp_path)
    assert not remove_record(prepared, digest=_EARLY.digest, remove=remove_managed)
    write_record(prepared, _LATE, replace=replace_bytes, current_digest=_unasked)
    assert not remove_record(prepared, digest=_EARLY.digest, remove=remove_managed)
    assert read_record(prepared) == _LATE
    assert remove_record(prepared, digest=_LATE.digest, remove=remove_managed)
    assert read_record(prepared) is None
    (prepared.home / RECORD_FILE).write_bytes(b"{")
    assert not remove_record(prepared, digest=_LATE.digest, remove=remove_managed)
    assert (prepared.home / RECORD_FILE).read_bytes() == b"{"


def test_removing_for_no_digest_removes_whatever_is_there(tmp_path: Path) -> None:
    """A locked plan that needs no confirmation forgets any record, a damaged one included; none is a no-op."""
    prepared = _prepared(tmp_path)
    assert not remove_record(prepared, digest=None, remove=remove_managed)
    (prepared.home / RECORD_FILE).write_bytes(b"{")
    assert remove_record(prepared, digest=None, remove=remove_managed)
    assert not (prepared.home / RECORD_FILE).exists()


# eof
