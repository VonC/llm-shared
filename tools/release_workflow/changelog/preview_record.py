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
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import datetime
from typing import cast

from tools.release_workflow.changelog.text import ChangelogError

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


# eof
