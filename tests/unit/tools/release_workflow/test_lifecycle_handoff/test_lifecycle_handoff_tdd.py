"""Check the handoff file: its assignments, its limits, its publication and its strict reader.

Step 5 of v0.14.0 build-release-lifecycle. The model of `cmd` in
`command_expansion_model` reads the encoded file in both expansion modes. A
file cut short or edited is undecodable, never an ordinary build's handoff,
and a failed publication leaves nothing a build could call.
"""

from __future__ import annotations

import os
from dataclasses import replace
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow import command_expansion_model as model
from tests.unit.tools.release_workflow.version_support import project_identity
from tools.release_workflow.artifacts import PreparedArtifacts
from tools.release_workflow.lifecycle.handoff import (
    SIZE_LIMIT,
    VARIABLES,
    Handoff,
    HandoffError,
    check_size,
)
from tools.release_workflow.managed_files import (
    DestinationExistsError,
    ManagedWriteError,
    authorize_write,
)
from tools.release_workflow.windows_process import ProcessIdentity

if TYPE_CHECKING:
    from pathlib import Path

_BUILD = "0123456789abcdef" * 2
_TRANSACTION = "20261216T101502-8f3c2a91d04e7b65"
_TOKEN = "ab" * 32
_TITLE = 'Fast & "100%" safe! ^_^ <é>'
_ORDINARY = Handoff(_BUILD, "0.15.0-SNAPSHOT", _TITLE, ProcessIdentity(42, 133_000_000_000_000_000), '"-k" "x y"', must_fail=True)
_RELEASE = Handoff(_TRANSACTION, "0.15.0", _TITLE, ProcessIdentity(42, 7), '"-x"', gate_token=_TOKEN, non_interactive=True)
_SNAPSHOT = Handoff(_TRANSACTION, "0.16.0-SNAPSHOT", "Next", ProcessIdentity(42, 7), snapshot_done=True)
_KINDS = {"ordinary": _ORDINARY, "release": _RELEASE, "snapshot": _SNAPSHOT, "ownerless": replace(_ORDINARY, owner=None)}
_EXPECTED = {
    "ordinary": ("0.15.0-SNAPSHOT", _TITLE, '"-k" "x y"', "‟-k‟ ‟x y‟", "fail", "", "", "", "", "", _BUILD),
    "release": ("0.15.0", _TITLE, '"-x"', "‟-x‟", "", _TITLE, _TRANSACTION, _TOKEN, "", "1", _TRANSACTION),
    "snapshot": ("0.16.0-SNAPSHOT", "Next", "", "", "", "", "", "", "1", "", _TRANSACTION),
}


@pytest.fixture
def prepared(tmp_path: Path) -> PreparedArtifacts:
    """Prepare an empty artifact home."""
    home = tmp_path / ".reviews"
    home.mkdir()
    project = project_identity(tmp_path)
    return PreparedArtifacts(project, authorize_write(project, home))


@pytest.mark.parametrize("delayed", [False, True])
@pytest.mark.parametrize("kind", _EXPECTED)
def test_every_variable_is_assigned(kind: str, *, delayed: bool) -> None:
    """Each kind gives the values of the design's table; no inherited value survives."""
    inherited = dict.fromkeys(VARIABLES, "stale") | {"PATH": "kept"}
    after = model.call(_KINDS[kind].encode(), inherited, delayed=delayed)
    assert tuple(after.get(name, "") for name in VARIABLES) == _EXPECTED[kind]
    assert after["PATH"] == "kept"


@pytest.mark.parametrize("delayed", [False, True])
@pytest.mark.parametrize("start", range(0, 0x3000, 0x1000))
def test_every_character_of_whole_blocks_survives(start: int, *, delayed: bool) -> None:
    """Each supported character of the first Unicode blocks, beside an exclamation mark that enables the delayed phase."""
    title = "!" + "".join(map(chr, range(start, start + 0x1000))).translate(dict.fromkeys(map(ord, "\r\n\x00\x1a")))
    after = model.call(replace(_ORDINARY, title=title).encode(), {}, delayed=delayed)
    assert after["project_title"] == title


@pytest.mark.parametrize("delayed", [False, True])
def test_a_file_cut_before_its_last_assignment_leaves_no_id(*, delayed: bool) -> None:
    """The id comes last in the block of either mode, so the launcher sees the cut."""
    content = _RELEASE.encode()
    marker = b"@set release_handoff_id="
    cut = content[:content.rindex(marker) if delayed else content.index(marker)]
    assert "release_handoff_id" not in model.call(cut, {}, delayed=delayed)


def test_the_first_line_names_the_owner() -> None:
    """The cleanup reads it from there; a build without an owner says so."""
    first, ownerless = (_KINDS[kind].encode().split(b"\r\n", 1)[0] for kind in ("ordinary", "ownerless"))
    assert first == b"@rem release build owner: pid=42 created=133000000000000000"
    assert ownerless == b"@rem release build owner: unknown"


@pytest.mark.parametrize("kind", _KINDS)
def test_a_complete_handoff_is_read_back(kind: str) -> None:
    """Every field returns, and only a release or a snapshot belongs to a transaction."""
    handoff = Handoff.decode(_KINDS[kind].encode())
    assert handoff == _KINDS[kind]
    assert handoff.belongs_to_transaction is (kind in {"release", "snapshot"})


def _damaged() -> dict[str, bytes]:
    """Damage a release's handoff in ways that could pass for another file."""
    content = _RELEASE.encode()
    lines = content.split(b"\r\n")
    return {
        "empty": b"", "first line": lines[0], "cut": content[:-1], "cut block": b"\r\n".join(lines[:9]),
        "extra line": content + b"\r\n", "line feeds": content.replace(b"\r\n", b"\n"),
        "no transaction": content.replace(_TRANSACTION.encode(), b""), "no token": content.replace(_TOKEN.encode(), b""),
        "ordinary id": content.replace(_TRANSACTION.encode(), _BUILD.encode()),
        "one block edited": content.replace(b"project_version=0.15.0", b"project_version=0.15.1", 1),
        "short token": content.replace(_TOKEN.encode(), b"ab"), "owner": content.replace(b"pid=42", b"pid=0"),
        "swapped": b"\r\n".join([*lines[:2], lines[3], lines[2], *lines[4:]]), "not utf-8": content + b"\xff",
        "failure value": _ORDINARY.encode().replace(b"build_must_fail=fail", b"build_must_fail=yes"),
        "plain spelling": _ORDINARY.encode().replace(b'^"-k^"', b'"-k"'),
    }


@pytest.mark.parametrize("damage", _damaged())
def test_a_damaged_handoff_is_undecodable(damage: str) -> None:
    """One error type, never an ordinary build's handoff."""
    with pytest.raises(HandoffError, match="Undecodable release handoff"):
        Handoff.decode(_damaged()[damage])


@pytest.mark.parametrize("fields", [
    {"identifier": _TRANSACTION}, {"identifier": _BUILD, "gate_token": _TOKEN}, {"identifier": _BUILD, "snapshot_done": True},
    {"identifier": _TRANSACTION, "gate_token": "short"}, {"identifier": _TRANSACTION, "snapshot_done": True, "gate_token": _TOKEN},
    {"identifier": _TRANSACTION, "snapshot_done": True, "build_params": '"-x"'},
    {"identifier": _TRANSACTION, "snapshot_done": True, "must_fail": True},
])
def test_a_mixed_kind_is_refused(fields: dict[str, object]) -> None:
    """Each kind has its own id form and its own values."""
    with pytest.raises(HandoffError):
        replace(Handoff(_BUILD, "1.0.0", "Title"), **fields)


# Each unit costs one, two, or two against four code units in the modes without and with delayed expansion.
@pytest.mark.parametrize(("longest", "added"), [
    ("a" * SIZE_LIMIT, "a"), ("%" * (SIZE_LIMIT // 2), "a"), ("&" * (SIZE_LIMIT // 2), "a"),
    ("🐍" * (SIZE_LIMIT // 2), "a"), ("!" * (SIZE_LIMIT // 4), "a"), ("^" * (SIZE_LIMIT // 2), "a"),
])
def test_the_longer_encoding_is_limited(longest: str, added: str) -> None:
    """Exactly the limit passes, in UTF-16 code units, and one more is refused with both numbers."""
    check_size("project_title", longest)
    with pytest.raises(HandoffError, match=f"project_title is too long for a batch file: {SIZE_LIMIT + 1} .* at most {SIZE_LIMIT}"):
        check_size("project_title", longest + added)


@pytest.mark.parametrize("value", ["a\nb", "a\rb", "a\x00b", "a\x1ab", "a\ud800b"])
def test_a_value_no_line_can_carry_is_refused(value: str, prepared: PreparedArtifacts) -> None:
    """Refused before anything is written."""
    with pytest.raises(HandoffError, match="project_title"):
        replace(_ORDINARY, title=value).publish(prepared)
    assert list(prepared.home.iterdir()) == []


def test_a_published_handoff_has_its_name_and_bytes(prepared: PreparedArtifacts) -> None:
    """Nothing else stays in the home, and an existing file of that name is never replaced."""
    path = _RELEASE.publish(prepared)
    assert path == prepared.home / f"a.release-handoff.{_TRANSACTION}.bat"
    assert Handoff.decode(path.read_bytes()) == _RELEASE
    with pytest.raises(DestinationExistsError):
        replace(_RELEASE, title="Other").publish(prepared)
    assert Handoff.decode(path.read_bytes()) == _RELEASE
    assert list(prepared.home.iterdir()) == [path]


def test_a_failed_rename_leaves_no_usable_file(prepared: PreparedArtifacts, monkeypatch: pytest.MonkeyPatch) -> None:
    """The complete text was only ever under a temporary name, which is removed."""
    def refused(_source: object, _destination: object) -> None:
        raise PermissionError

    monkeypatch.setattr(os, "rename", refused)
    with pytest.raises(ManagedWriteError):
        _RELEASE.publish(prepared)
    assert list(prepared.home.iterdir()) == []


@pytest.mark.parametrize(("line", "delayed", "expected"), [
    ("@set v=%PATH%", False, "p"), ("@set v=a%", False, "a"), ("@set v=!PATH!", True, "p"), ("@set v=!PATH!", False, "!PATH!"),
    ("@set v=a^b", False, "ab"), ("@set v=a^^b!", True, "ab"), ('@set v="a&b"', False, '"a&b"'),
])
def test_the_model_expands_what_is_not_escaped(line: str, *, delayed: bool, expected: str) -> None:
    """A model that ignored a phase would prove nothing about the encoder."""
    assert model.call(line.encode(), {"PATH": "p"}, delayed=delayed)["v"] == expected


@pytest.mark.parametrize("line", ["@set v=a&b", "@echo on", '@if "a"=="" goto x'])
def test_the_model_refuses_another_command(line: str) -> None:
    """Text that would run is an error, not a value."""
    with pytest.raises(model.UnexpectedCommandError):
        model.call(line.encode(), {}, delayed=False)


# eof
