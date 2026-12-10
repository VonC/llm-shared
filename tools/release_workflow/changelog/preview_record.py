"""The record of a printed preview and its bytes in `a.changelog-preview.local.json`.

Step 10 of v0.14.0 changelog-management (design "Commands, operation tokens
and options"; design decision Q01). A non-interactive run that needs
confirmation remembers what it previewed, so a later `--accept` writes only
the plan it showed; reading and changing the file under the operation lock
come in Step 11:

- `PreviewRecord` holds the plan digest, 64 lowercase hexadecimal
  characters, and the time of the preview with its offset; it refuses
  anything else. It holds no path, user name or host name.
- `encode_record` writes the two values as JSON with sorted keys, two-space
  indentation and LF lines.
- `decode_record` reads such bytes back and refuses, with status 2, bytes
  that are not UTF-8 JSON, any other set of keys, and values `PreviewRecord`
  refuses, saying to preview again.

Step 11 adds the store, each function called under the held operation lock
in the prepared artifact home, its writes going through the transition's
ports, so every read and change of the file happens with the lock held:
`read_record` returns the record or `None`; `write_record` reads the record
again first and keeps one created later than the new one, so an older
invocation never erases a newer preview; a record of another plan created
at the same time cannot be ordered by the clock, so the caller plans again
from the project inputs, under the same lock, and the record of the plan
they give now is kept; a record that does not decode is replaced;
`remove_record` reads it again and removes it only while it holds the given
digest, or whatever it holds when no digest is given, the case of a locked
plan that needs no confirmation.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING, cast

from tools.release_workflow.changelog.text import ChangelogError
from tools.release_workflow.managed_files import authorize_write

if TYPE_CHECKING:
    from collections.abc import Callable

    from tools.release_workflow.artifacts import PreparedArtifacts
    from tools.release_workflow.managed_files import ManagedTarget

RECORD_FILE = "a.changelog-preview.local.json"
_KEYS = frozenset({"created", "digest"})
_DIGEST = re.compile(r"[0-9a-f]{64}")


@dataclass(frozen=True)
class PreviewRecord:
    """A printed preview: the digest of its plan and the time it was printed, with its offset."""

    digest: str
    created: datetime

    def __post_init__(self) -> None:
        """Refuse a digest other than 64 lowercase hexadecimal characters, or a time without an offset.

        Raises:
            ValueError: The digest or the time is not one a preview record holds.
        """
        if _DIGEST.fullmatch(self.digest) is None:
            msg = "the digest is not 64 lowercase hexadecimal characters"
            raise ValueError(msg)
        if self.created.utcoffset() is None:
            msg = f"the time {self.created.isoformat()} has no offset"
            raise ValueError(msg)


def encode_record(record: PreviewRecord) -> bytes:
    """Write the record as UTF-8 JSON: its two keys sorted, two-space indentation and a final LF."""
    return (json.dumps({"created": record.created.isoformat(), "digest": record.digest}, indent=2, sort_keys=True)
            + "\n").encode()


def _refused(reason: str) -> ChangelogError:
    """Explain why the bytes are no preview record, and the way out."""
    return ChangelogError(f"{RECORD_FILE} holds no preview record: {reason}; run the changelog command once without "
                          "--accept to preview again")


def decode_record(content: bytes) -> PreviewRecord:
    """Read the record back from its bytes.

    Raises:
        ChangelogError: Status 2: the bytes are not UTF-8 JSON, the keys are not exactly `created` and `digest`, or
            their values are not a digest and a time with its offset.
    """
    try:
        data: object = json.loads(content.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        reason = f"not UTF-8 JSON ({error})"
        raise _refused(reason) from error
    fields = cast("dict[str, object]", data) if isinstance(data, dict) else {}
    if frozenset(fields) != _KEYS:
        reason = "an object with exactly the keys created and digest is expected"
        raise _refused(reason)
    digest, created = fields["digest"], fields["created"]
    if not isinstance(digest, str) or not isinstance(created, str):
        reason = "created and digest must be strings"
        raise _refused(reason)
    try:
        return PreviewRecord(digest, datetime.fromisoformat(created))
    except ValueError as error:
        raise _refused(str(error)) from error


def _target(prepared: PreparedArtifacts) -> ManagedTarget:
    """Authorize the record's path in the prepared artifact home."""
    return authorize_write(prepared.project, prepared.home / RECORD_FILE)


def read_record(prepared: PreparedArtifacts) -> PreviewRecord | None:
    """Read the record of the last preview, `None` when there is none; call it under the held lock.

    Raises:
        ChangelogError: Status 2: the file holds no preview record.
    """
    try:
        content = _target(prepared).revalidate().read_bytes()
    except FileNotFoundError:
        return None
    return decode_record(content)


def write_record(prepared: PreparedArtifacts, record: PreviewRecord, *, replace: Callable[[ManagedTarget, bytes], None],
                 current_digest: Callable[[], str]) -> PreviewRecord:
    """Remember a preview under the held lock, unless the record holds a newer one; return the record kept.

    A record created later is kept. One of another plan created at the same time cannot be ordered by the clock:
    `current_digest`, called only then and under the same lock, plans again from the project inputs, and the new
    record replaces it only when it holds the plan they give now. An earlier record, one of the same plan or one
    that does not decode is replaced.
    """
    target = _target(prepared)
    try:
        current = decode_record(target.revalidate().read_bytes())
    except (FileNotFoundError, ChangelogError):
        current = None
    if current is not None and (current.created > record.created
                                or (current.created == record.created and current.digest != record.digest
                                    and current_digest() != record.digest)):
        return current
    replace(target, encode_record(record))
    return record


def remove_record(prepared: PreparedArtifacts, *, digest: str | None, remove: Callable[[ManagedTarget], None]) -> bool:
    """Remove the record under the held lock while it holds `digest`, or whatever it holds for `None`; tell whether it went."""
    target = _target(prepared)
    if digest is not None:
        try:
            current = read_record(prepared)
        except ChangelogError:
            return False
        if current is None or current.digest != digest:
            return False
    elif not target.revalidate().exists():
        return False
    remove(target)
    return True


# eof
