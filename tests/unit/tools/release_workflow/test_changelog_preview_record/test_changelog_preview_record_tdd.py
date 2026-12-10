"""The preview record and its bytes in `a.changelog-preview.local.json`.

Step 10 of v0.14.0 changelog-management (design "Commands, operation tokens
and options"; design decision Q01):

- Encoding then decoding gives the same record; the bytes are UTF-8 JSON
  with LF lines holding exactly the digest and its time, with no path, user
  name or host name.
- A record refuses a digest other than 64 lowercase hexadecimal characters
  and a time without an offset.
- Decoding refuses, with status 2 and the way out, bytes that are not UTF-8
  JSON, another value than an object, another set of keys, values that are
  not strings, and the values a record refuses.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

import pytest

from tools.release_workflow.changelog.preview_record import (
    RECORD_FILE,
    PreviewRecord,
    decode_record,
    encode_record,
)
from tools.release_workflow.changelog.text import ChangelogError

_INVALID = 2
_DIGEST = "0123456789abcdef" * 4
_CREATED = datetime(2026, 12, 10, 8, 30, 15, 123456, tzinfo=timezone(timedelta(hours=1)))


def test_encoding_then_decoding_gives_the_same_record() -> None:
    """The record comes back equal, its time with the same offset and microseconds."""
    record = PreviewRecord(_DIGEST, _CREATED)
    assert decode_record(encode_record(record)) == record


def test_the_bytes_hold_only_the_digest_and_its_time() -> None:
    """Two keys, sorted, two-space indentation and LF lines: nothing else is remembered."""
    content = encode_record(PreviewRecord(_DIGEST, _CREATED))
    assert content == (b'{\n  "created": "2026-12-10T08:30:15.123456+01:00",\n  "digest": "' + _DIGEST.encode()
                       + b'"\n}\n')
    assert set(json.loads(content)) == {"created", "digest"}


@pytest.mark.parametrize(("digest", "created", "expected"), [
    (_DIGEST.upper(), _CREATED, "the digest is not 64 lowercase hexadecimal characters"),
    (_DIGEST[:-1], _CREATED, "the digest is not 64 lowercase hexadecimal characters"),
    (_DIGEST, datetime(2026, 12, 10, 8, 30), "the time 2026-12-10T08:30:00 has no offset"),  # noqa: DTZ001 - the naive time under test
], ids=["uppercase", "short", "naive"])
def test_a_record_refuses_another_digest_or_a_time_without_offset(digest: str, created: datetime, expected: str) -> None:
    """Only a plan digest and a time with its offset make a record."""
    with pytest.raises(ValueError, match=expected):
        PreviewRecord(digest, created)


@pytest.mark.parametrize(("content", "expected"), [
    (b"\xff", "not UTF-8 JSON"),
    (b"{", "not UTF-8 JSON"),
    (b"[]", "an object with exactly the keys created and digest is expected"),
    (b'{"digest": "' + _DIGEST.encode() + b'"}', "an object with exactly the keys created and digest is expected"),
    (b'{"created": "2026-12-10T08:30:00+01:00", "digest": "' + _DIGEST.encode() + b'", "path": "C:/x"}',
     "an object with exactly the keys created and digest is expected"),
    (b'{"created": 1, "digest": "' + _DIGEST.encode() + b'"}', "created and digest must be strings"),
    (b'{"created": "2026-12-10T08:30:00", "digest": "' + _DIGEST.encode() + b'"}', "has no offset"),
    (b'{"created": "yesterday", "digest": "' + _DIGEST.encode() + b'"}', "Invalid isoformat string"),
    (b'{"created": "2026-12-10T08:30:00+01:00", "digest": "abc"}', "the digest is not 64 lowercase"),
], ids=["not-utf8", "not-json", "list", "missing-key", "extra-key", "not-string", "naive", "not-a-time", "bad-digest"])
def test_decoding_refuses_anything_else(content: bytes, expected: str) -> None:
    """Each refusal has status 2, names the file and says to preview again."""
    with pytest.raises(ChangelogError) as caught:
        decode_record(content)
    assert caught.value.exit_code == _INVALID
    message = str(caught.value)
    assert message.startswith(f"{RECORD_FILE} holds no preview record: ")
    assert expected in message
    assert message.endswith("; run the changelog command once without --accept to preview again")


# eof
