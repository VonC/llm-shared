"""Build the two annotations of a release tag, and prove that the notes cannot change how they are read.

Step 8 of v0.14.0 build-release-lifecycle. The message of a release tag is
`version.txt` with LF line endings, its first line dated, then the trailer that
names the tooling. That prepared message classifies as an unvalidated release in
any clone. The finalized one adds the `[valid]` line after a green gate.

The notes are written verbatim, so a line of theirs could be taken for one of
those two. `check_verbatim` asks the classifier of `tags` about both messages
and names the line that misleads it. It also refuses a NUL character, where Git
ends a message: the trailer after it would be lost to every reader.

The byte-order mark of `version.txt` is left out, since the date comes first.
"""

from __future__ import annotations

from tools.release_workflow.sources.anchor import parse_document
from tools.release_workflow.tags import Eligibility, eligibility

_TRAILER = "Release tooling: "
_FINAL = "[valid]"
_NUL = "\0"


class AnnotationError(ValueError):
    """The notes hold a line that would change how the release tag is read: status 2."""

    exit_code = 2


def tooling_trailer(description: str) -> str:
    """Return the value of the trailer line for a tooling described by Git."""
    return f"llm-shared {description}"


# Same form as a real trailer, for a check made before the tooling is described.
REPRESENTATIVE = tooling_trailer("v0.0.0-0-g0000000")


def prepared(text: bytes, date: str, trailer: str) -> bytes:
    """Return the message of an unvalidated release.

    Args:
        text: The bytes of `version.txt`, in its snapshot or its release form.
        date: The release date, `YYYY-MM-DD`.
        trailer: What `tooling_trailer` returned.

    Raises:
        SourceError: The text is not a `version.txt` document.
    """
    document = parse_document(text)
    message = f"{date} -- {document.title}\n{document.notes}".replace("\r\n", "\n")
    ending = "" if message.endswith("\n") else "\n"
    return f"{message}{ending}\n{_TRAILER}{trailer}\n".encode()


def finalized(message: bytes) -> bytes:
    """Return the message of the same release once it is validated."""
    return message + f"{_FINAL}\n".encode()


def _misleads(line: str) -> bool:
    """Tell whether a line alone would be read as a trailer or as the validation, or would end the message."""
    return line == _FINAL or _NUL in line or eligibility(line) is not Eligibility.HISTORICAL


def check_verbatim(message: bytes) -> None:
    """Require a prepared message to be read as unvalidated, and its finalized form as validated.

    Raises:
        AnnotationError: One of them is read otherwise; the error names the line.
    """
    text = message.decode("utf-8")
    if (_NUL not in text and eligibility(text) is Eligibility.UNVALIDATED
            and eligibility(finalized(message).decode("utf-8")) is Eligibility.VALIDATED):
        return
    lines = text.splitlines()
    number, line = next(((number, line) for number, line in enumerate(lines[:-1], 1) if _misleads(line)), (len(lines), lines[-1]))
    msg = (f"line {number} of the release message, {line!r}, would change how the release tag is read: a release adds its own "
           f"`{_TRAILER.rstrip()}` and `{_FINAL}` lines; reword that line of version.txt")
    raise AnnotationError(msg)


# eof
