"""The prepared and finalized messages of a release tag, and the notes that would mislead its reader.

Step 8 of v0.14.0 build-release-lifecycle.
"""

from __future__ import annotations

import pytest

from tools.release_workflow.lifecycle import annotation
from tools.release_workflow.sources.model import SourceError
from tools.release_workflow.tags import Eligibility, eligibility

DATE = "2026-12-16"
_INVALID = 2
TRAILER = annotation.tooling_trailer("v0.14.0-4-gabc1234")
NOTES = "\n# Heading\n\n- first  \n\ttabbed é\n"
MESSAGE = f"2026-12-16 -- Groundhog Signs the Ledger\n{NOTES}\nRelease tooling: llm-shared v0.14.0-4-gabc1234\n"


def _text(notes: str = NOTES, version: str = "0.15.0-SNAPSHOT", title: str = "Groundhog Signs the Ledger") -> bytes:
    """Write a `version.txt` document."""
    return f"{version} -- {title}\n{notes}".encode()


def _refusal(notes: str, trailer: str = TRAILER) -> str:
    """Return the message that refuses these notes."""
    with pytest.raises(annotation.AnnotationError) as caught:
        annotation.check_verbatim(annotation.prepared(_text(notes), DATE, trailer))
    assert caught.value.exit_code == _INVALID
    return str(caught.value)


def test_prepared_message_keeps_the_notes() -> None:
    """The first line is dated and every byte of the notes is kept, before the trailer."""
    assert annotation.prepared(_text(), DATE, TRAILER).decode() == MESSAGE


@pytest.mark.parametrize("text", [
    _text(version="0.15.0"), _text().replace(b"\n", b"\r\n"), b"\xef\xbb\xbf" + _text(),
], ids=["release form", "CRLF", "byte-order mark"])
def test_prepared_message_is_the_same_for_each_form(text: bytes) -> None:
    """The release form, CRLF endings and a byte-order mark give the same message."""
    assert annotation.prepared(text, DATE, TRAILER).decode() == MESSAGE


@pytest.mark.parametrize(("notes", "expected"), [("last", "last\n\n"), ("last\n\n", "last\n\n\n")], ids=["no line feed", "empty line"])
def test_notes_end_before_the_empty_line(notes: str, expected: str) -> None:
    """Notes without a last line feed get one, and the empty lines they end with stay."""
    message = annotation.prepared(_text(notes), DATE, TRAILER).decode()
    assert message == f"2026-12-16 -- Groundhog Signs the Ledger\n{expected}Release tooling: {TRAILER}\n"


def test_text_that_is_no_document_is_refused() -> None:
    """A malformed first line is the reader's own refusal."""
    with pytest.raises(SourceError, match=r"version\.txt first line"):
        annotation.prepared(b"0.15.0 Title\n", DATE, TRAILER)


def test_both_forms_classify_as_the_engine_reads_them() -> None:
    """The prepared message is an unvalidated release, and the finalized one a validated release."""
    message = annotation.prepared(_text(), DATE, TRAILER)
    annotation.check_verbatim(message)
    assert eligibility(message.decode()) is Eligibility.UNVALIDATED
    assert eligibility(annotation.finalized(message).decode()) is Eligibility.VALIDATED
    assert annotation.finalized(message) == message + b"[valid]\n"


@pytest.mark.parametrize("notes", [
    "\nThe Release tooling: line names the engine.\n", "\n  Release tooling: indented\n", "\n- [valid] is one word\n", "\n [valid]\n",
    "\nRelease tooling:\n",
], ids=["inside a line", "indented trailer", "inside an item", "indented mark", "no value"])
def test_notes_that_only_mention_the_lines_pass(notes: str) -> None:
    """A mention that is not a whole line of the form changes nothing."""
    annotation.check_verbatim(annotation.prepared(_text(notes), DATE, TRAILER))


@pytest.mark.parametrize(("notes", "line"), [
    ("\nNotes\nRelease tooling: llm-shared v9\nMore\n", "line 4 of the release message, 'Release tooling: llm-shared v9'"),
    ("\nNotes\n[valid]\n", "line 4 of the release message, '[valid]'"),
    ("\nNotes\r\n[valid]\r\n", "line 4 of the release message, '[valid]'"),
    ("\nNotes\u2028[valid]\n", "line 4 of the release message, '[valid]'"),
], ids=["trailer", "validation", "CRLF", "line separator"])
def test_misleading_line_is_named(notes: str, line: str) -> None:
    """A whole trailer or validation line in the notes is refused by name, whatever ends it."""
    message = _refusal(notes)
    assert line in message
    assert "reword that line of version.txt" in message


def test_nul_is_refused() -> None:
    """Git ends a message at a NUL, which would hide the trailer."""
    assert "line 3 of the release message, 'cut\\x00here'" in _refusal("\ncut\0here\n")


def test_broken_trailer_is_named_itself() -> None:
    """When no line of the notes misleads, the trailer is what the reader does not accept."""
    assert "line 5 of the release message, 'Release tooling: '" in _refusal("\nNotes", "")


def test_representative_trailer_has_the_form_of_a_real_one() -> None:
    """The early check and the final one classify the same way."""
    annotation.check_verbatim(annotation.prepared(_text(), DATE, annotation.REPRESENTATIVE))


# eof
