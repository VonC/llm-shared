"""Encode, publish and strictly decode the batch file that hands the values of `pre` to a consuming build.

Step 5 of v0.14.0 build-release-lifecycle (design decisions Q05 and Q11, plan
decision Q10). `build.bat` gets its version, title and arguments by calling a
batch file, so each value is written for `cmd` to read back exactly as it was.
`cmd` reads a line differently when the caller enabled delayed expansion: the
file holds one block of assignments for each mode and picks its own.

The first line names the build owner in a comment. Every variable is assigned
in both blocks, empty ones included, so no inherited value survives, and
`release_handoff_id` comes last: a file cut short leaves it unset.

`decode` accepts only the bytes `encode` writes. It reads the values of one
block and encodes them again; any difference makes the file undecodable, never
an ordinary build's handoff.

A character `cmd` cannot carry inside a line, a line break first of all, is
refused, and so is a value whose encoding passes `SIZE_LIMIT`: later command
lines that repeat it would silently lose text.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING

from tools.release_workflow.invocation import BUILD_ID, TRANSACTION_ID
from tools.release_workflow.managed_files import authorize_write, create_bytes
from tools.release_workflow.windows_process import ProcessIdentity

if TYPE_CHECKING:
    from pathlib import Path

    from tools.release_workflow.artifacts import PreparedArtifacts

# In UTF-16 code units, the unit of `cmd`, over the longer encoded form of one value.
SIZE_LIMIT = 7000
VARIABLES = (
    "project_version", "project_title", "build_params", "build_params_echos", "build_must_fail", "PRJ_REL_TITLE",
    "release_transaction", "release_gate_token", "release_snapshot_done", "release_non_interactive", "release_handoff_id",
)
_SHOWN_QUOTE = "\u201f"
_UNSUPPORTED = re.compile(r"[\r\n\x00\x1a]")
_SPECIAL = re.compile(r'[\^&|<>()"!]')
_DELAYED_SPECIAL = re.compile(r"[\^!]")
_ENCODED = re.compile(r"\^(.)|%%", re.DOTALL)
_GATE_TOKEN = re.compile(r"[0-9a-f]{32,128}")
_OWNER = re.compile(r"@rem release build owner: (?:unknown|pid=([1-9][0-9]{0,9}) created=([1-9][0-9]{0,19}))")
_LABEL = "release_handoff_delayed"
_DETECTION = f'@if "!!"=="" goto {_LABEL}'
_END = "@goto :eof"


class HandoffError(ValueError):
    """A value no handoff can carry, or a file that is not a complete handoff: status 2."""

    exit_code = 2


def _encoded(value: str, *, delayed: bool) -> str:
    """Write a value so that `cmd` reads it back unchanged in one expansion mode."""
    if delayed and "!" in value:
        # Delayed expansion removes one level of carets, only where the value holds an exclamation mark.
        value = _DELAYED_SPECIAL.sub(r"^\g<0>", value)
    return _SPECIAL.sub(r"^\g<0>", value).replace("%", "%%")


def check_size(name: str, value: str) -> None:
    """Refuse a value that a batch line cannot carry whole.

    Raises:
        HandoffError: The value holds a line break or another character `cmd`
            cannot read inside a line, or its longer encoding passes `SIZE_LIMIT`.
    """
    if _UNSUPPORTED.search(value):
        msg = f"{name} holds a line break or a control character that a batch file cannot carry: {value[:80]!r}"
        raise HandoffError(msg)
    try:
        size = max(len(_encoded(value, delayed=delayed).encode("utf-16-le")) // 2 for delayed in (False, True))
    except UnicodeEncodeError as exc:
        msg = f"{name} is not valid Unicode text: {value[:80]!r}"
        raise HandoffError(msg) from exc
    if size > SIZE_LIMIT:
        msg = f"{name} is too long for a batch file: {size} UTF-16 code units once encoded, at most {SIZE_LIMIT}"
        raise HandoffError(msg)


def handoff_name(identifier: str) -> str:
    """Name the handoff of one transaction or ordinary build."""
    return f"a.release-handoff.{identifier}.bat"


@dataclass(frozen=True)
class Handoff:
    """The values one successful `pre` hands to its build.

    A `gate_token` makes it a release's handoff and `snapshot_done` a
    snapshot's; `identifier` is then the transaction id. Without either it is an
    ordinary build's, under a build id. `owner` is `None` when no build owner
    was found.
    """

    identifier: str
    version: str
    title: str
    owner: ProcessIdentity | None = None
    build_params: str = ""
    must_fail: bool = False
    gate_token: str = ""
    snapshot_done: bool = False
    non_interactive: bool = False

    def __post_init__(self) -> None:
        """Refuse a combination that the three kinds of handoff do not have."""
        form = TRANSACTION_ID if self.belongs_to_transaction else BUILD_ID
        if form.fullmatch(self.identifier) is None:
            msg = f"Invalid handoff id {self.identifier!r} for this kind of build"
            raise HandoffError(msg)
        if self.gate_token and _GATE_TOKEN.fullmatch(self.gate_token) is None:
            msg = "Invalid gate token form"
            raise HandoffError(msg)
        if self.snapshot_done and (self.gate_token or self.build_params or self.must_fail):
            msg = "A snapshot handoff has no gate token, build argument or deliberate failure"
            raise HandoffError(msg)

    @property
    def belongs_to_transaction(self) -> bool:
        """Tell a release's or a snapshot's handoff from an ordinary build's."""
        return bool(self.gate_token) or self.snapshot_done

    def _values(self) -> tuple[str, ...]:
        """Return the value of each of `VARIABLES`, in order."""
        release = bool(self.gate_token)
        return (
            self.version, self.title, self.build_params, self.build_params.replace('"', _SHOWN_QUOTE),
            "fail" if self.must_fail else "", self.title if release else "", self.identifier if release else "", self.gate_token,
            "1" if self.snapshot_done else "", "1" if self.non_interactive else "", self.identifier,
        )

    def encode(self) -> bytes:
        """Return the complete batch file.

        Raises:
            HandoffError: A value cannot be carried; see `check_size`.
        """
        assignments = tuple(zip(VARIABLES, self._values(), strict=True))
        for name, value in assignments:
            check_size(name, value)
        owner = "unknown" if self.owner is None else f"pid={self.owner.pid} created={self.owner.created}"
        plain, delayed = ([f"@set {name}={_encoded(value, delayed=mode)}" for name, value in assignments] for mode in (False, True))
        lines = (f"@rem release build owner: {owner}", _DETECTION, *plain, _END, f":{_LABEL}", *delayed, _END)
        return "".join(f"{line}\r\n" for line in lines).encode("utf-8")

    @classmethod
    def decode(cls, content: bytes) -> Handoff:
        """Read back a handoff that `encode` wrote.

        Raises:
            HandoffError: The bytes are not exactly a complete handoff.
        """
        try:
            handoff = cls._read(content.decode("utf-8").split("\r\n"))
            complete = handoff.encode() == content
        except ValueError as exc:
            msg = f"Undecodable release handoff: {exc}"
            raise HandoffError(msg) from exc
        if not complete:
            msg = "Undecodable release handoff: it is not the complete file the engine writes"
            raise HandoffError(msg)
        return handoff

    @classmethod
    def _read(cls, lines: list[str]) -> Handoff:
        """Read the owner and the first block; `decode` then proves everything else by encoding again."""
        owner = _OWNER.fullmatch(lines[0])
        block = lines[2:2 + len(VARIABLES)]
        if owner is None or len(block) != len(VARIABLES):
            msg = "its owner line or an assignment is missing"
            raise HandoffError(msg)
        values = {name: _ENCODED.sub(lambda match: match[1] or "%", line.removeprefix(f"@set {name}="))
                  for name, line in zip(VARIABLES, block, strict=True)}
        return cls(
            values["release_handoff_id"], values["project_version"], values["project_title"],
            None if owner[1] is None else ProcessIdentity(int(owner[1]), int(owner[2])),
            values["build_params"], bool(values["build_must_fail"]), values["release_gate_token"],
            bool(values["release_snapshot_done"]), bool(values["release_non_interactive"]),
        )

    def publish(self, prepared: PreparedArtifacts) -> Path:
        """Write the file under a temporary name in the artifact home, then rename it; an existing one is never replaced.

        Raises:
            HandoffError: A value cannot be carried; nothing was written.
            ManagedWriteError: The write or the rename failed; no handoff of this name was made.
        """
        content = self.encode()
        target = authorize_write(prepared.project, prepared.destination.revalidate() / handoff_name(self.identifier))
        create_bytes(target, content)
        return target.path


# eof
