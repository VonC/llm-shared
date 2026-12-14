"""The provenance record and commit-list baselines: schema 1, LF digests, named refusals.

Step 7 of v0.14.0 changelog-management (design "Ownership evidence for
obsolete archives", decisions Q15 and Q17). `encode` writes schema 1 with LF
lines, archives sorted by path and sections by numeric version, and
`read_record` reads it back. A missing record proves nothing; a record that is
not UTF-8 JSON, has another schema, a missing or extra key, a value of another
type, a path outside the archive naming rule, or one path or version twice
fails with status 2 naming the record, and no message shows a digest. LF and
CRLF bytes give one digest, and any other byte, a trailing blank line or a
final line ending included, gives another. `baseline_of` binds the span as
assembled, separator included.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any

import pytest

from tests.unit.tools.release_workflow.changelog_support import digit_limit, encoded
from tools.release_workflow.changelog.compose import ComposedSection
from tools.release_workflow.changelog.provenance import (
    RECORD,
    ArchiveEntry,
    ProvenanceRecord,
    SectionBaseline,
    baseline_of,
    encode,
    normalized_sha256,
    read_record,
)
from tools.release_workflow.changelog.text import ChangelogError, LineEnding
from tools.release_workflow.sources.model import VersionToken

_USAGE = 2
_ONE = "ab" * 32
_TWO = "cd" * 32
_OLD = "docs/CHANGELOG.v0.1.0-v0.9.9.md"
_NEW = "docs/CHANGELOG.v0.10.0-v0.13.9.md"
_SECTION = ("## [v0.9.0] - 2026-11-12 - Groundhog Shares the Stopwatch\n\nConsumer runs choose their budgets.\n\n"
            "### Features\n\n- feat: share the stopwatch\n- feat: keep the budget\n\n")
_LIST = "### Features\n\n- feat: share the stopwatch\n- feat: keep the budget\n"
_COMPOSED = _SECTION.removesuffix("\n")
_HEADING = "## [v0.9.0] - 2026-11-12 - Groundhog Shares the Stopwatch"


def _baseline(version: str, digest: str = _ONE) -> SectionBaseline:
    """Build a section baseline with one digest everywhere."""
    return SectionBaseline(VersionToken.parse(version), digest, 4, 4, digest)


def _valid() -> dict[str, Any]:
    """Return a valid schema 1 record as JSON values, one archive and one section."""
    return {"schema": 1, "archives": [{"file": _OLD, "sha256": _ONE}],
            "sections": [{"version": "0.9.0", "section_sha256": _ONE, "commit_list_offset": 4, "commit_list_lines": 4,
                          "commit_list_sha256": _TWO}]}


def test_encode_writes_schema_one_sorted_with_lf_and_reads_back() -> None:
    """Archives sort by path and sections by numeric version, one entry per line, LF only; reading gives them back."""
    record = ProvenanceRecord((ArchiveEntry(_NEW, _TWO), ArchiveEntry(_OLD, _ONE)),
                              (_baseline("0.10.0", _TWO), _baseline("0.9.0")))
    written = encode(record)
    expected = (
        '{\n  "schema": 1,\n  "archives": [\n'
        f'    {{"file": "{_OLD}", "sha256": "{_ONE}"}},\n'
        f'    {{"file": "{_NEW}", "sha256": "{_TWO}"}}\n'
        '  ],\n  "sections": [\n'
        f'    {{"version": "0.9.0", "section_sha256": "{_ONE}", "commit_list_offset": 4, "commit_list_lines": 4, '
        f'"commit_list_sha256": "{_ONE}"}},\n'
        f'    {{"version": "0.10.0", "section_sha256": "{_TWO}", "commit_list_offset": 4, "commit_list_lines": 4, '
        f'"commit_list_sha256": "{_TWO}"}}\n'
        "  ]\n}\n"
    )
    assert written == expected.encode()
    found = read_record(written)
    assert found == ProvenanceRecord((ArchiveEntry(_OLD, _ONE), ArchiveEntry(_NEW, _TWO)),
                                     (_baseline("0.9.0"), _baseline("0.10.0", _TWO)))
    assert found.archive(_NEW) == ArchiveEntry(_NEW, _TWO)
    assert found.baseline(VersionToken.parse("0.10.0-SNAPSHOT")) == _baseline("0.10.0", _TWO)
    assert encode(ProvenanceRecord()) == b'{\n  "schema": 1,\n  "archives": [],\n  "sections": []\n}\n'


def test_a_missing_record_proves_nothing() -> None:
    """No record reads as an empty one: no archive is the engine's, no section has a baseline."""
    record = read_record(None)
    assert record == ProvenanceRecord()
    assert record.archive(_OLD) is None
    assert record.baseline(VersionToken.parse("0.9.0")) is None


def test_lf_and_crlf_bytes_give_one_digest() -> None:
    """A clean LF checkout and a clean CRLF checkout of one commit agree on every digest."""
    lf, crlf = encoded(_SECTION), encoded(_SECTION, LineEnding.CRLF)
    assert crlf != lf
    assert normalized_sha256(crlf) == normalized_sha256(lf) == hashlib.sha256(lf).hexdigest()


@pytest.mark.parametrize("edited", [
    _SECTION.replace("keep the budget\n\n", "keep the budget\n \n"),
    _SECTION + "\n",
    _COMPOSED,
    _COMPOSED.removesuffix("\n"),
])
def test_any_other_byte_changes_the_section_digest(edited: str) -> None:
    """A space-only trailing line, an extra blank line, a dropped separator or a dropped final line ending is an edit."""
    assert normalized_sha256(edited.encode()) != normalized_sha256(_SECTION.encode())


def _refusal(content: bytes) -> ChangelogError:
    """Read a bad record and return its refusal."""
    with pytest.raises(ChangelogError) as caught:
        read_record(content)
    assert caught.value.exit_code == _USAGE
    assert str(caught.value).startswith(f"{RECORD}: ")
    return caught.value


def _changed(path: tuple[str | int, ...], value: object) -> bytes:
    """Write the valid record with the value at `path` replaced, or the key removed when the value is `...`."""
    document: Any = _valid()
    holder: Any = document
    for key in path[:-1]:
        holder = holder[key]
    if value is ...:
        del holder[path[-1]]
    else:
        holder[path[-1]] = value
    return json.dumps(document).encode()


@pytest.mark.parametrize(("path", "value", "detail"), [
    (("schema",), 2, "schema 2 is unknown"),
    (("schema",), "1", 'schema "1" is unknown'),
    (("schema",), True, "schema true is unknown"),
    (("sections",), ..., "the record must be an object with exactly the keys schema, archives, sections"),
    (("extra",), 1, "the record must be an object"),
    (("archives",), {}, "archives must be an array"),
    (("sections",), "none", "sections must be an array"),
    (("archives", 0), [_OLD, _ONE], "archive entry 1 must be an object with exactly the keys file, sha256"),
    (("archives", 0, "file"), "CHANGELOG.v0.1.0-v0.9.9.md", "archive entry 1: file must follow the archive naming rule"),
    (("archives", 0, "file"), "docs/CHANGELOG.v0.1-v0.9.md", "archive entry 1: file must follow"),
    (("archives", 0, "file"), "docs/CHANGELOG.v01.0.0-v0.9.9.md", "archive entry 1: file must follow"),
    (("archives", 0, "file"), 7, "archive entry 1: file must follow"),
    (("archives", 0, "sha256"), _ONE.upper(), f"archive entry 1 ({_OLD}): sha256 must be a SHA-256 digest"),
    (("archives", 0, "sha256"), _ONE[:-1], "sha256 must be a SHA-256 digest"),
    (("sections", 0, "version"), "v0.9.0", "section entry 1: version must be a release version X.Y.Z"),
    (("sections", 0, "version"), "0.9.0-SNAPSHOT", "section entry 1: version must be a release version X.Y.Z"),
    (("sections", 0, "version"), 9, "section entry 1: version must be"),
    (("sections", 0, "commit_list_offset"), -1, "section entry 1 (0.9.0): commit_list_offset must be a whole number"),
    (("sections", 0, "commit_list_offset"), True, "commit_list_offset must be a whole number"),
    (("sections", 0, "commit_list_lines"), 1.5, "section entry 1 (0.9.0): commit_list_lines must be a whole number"),
    (("sections", 0, "section_sha256"), None, "section entry 1 (0.9.0): section_sha256 must be a SHA-256 digest"),
    (("sections", 0, "commit_list_sha256"), _TWO + "0", "commit_list_sha256 must be a SHA-256 digest"),
    (("sections", 0, "extra"), 0, "section entry 1 must be an object with exactly the keys version, section_sha256"),
])
def test_a_malformed_record_is_refused_by_name(path: tuple[str | int, ...], value: object, detail: str) -> None:
    """A wrong schema, key set, type, path or digest fails with status 2 naming the record and the entry."""
    message = str(_refusal(_changed(path, value)))
    assert detail in message
    assert "restore it from Git" in message


@pytest.mark.parametrize(("content", "detail"), [
    (b'{"schema": 1, "archives": [], "sections": [\xff]}', "not UTF-8 at byte 44"),
    (b'{"schema": 1, "archives": [],', "not valid JSON: "),
    (b"[]", "the record must be an object"),
    (b'{"schema": 1, "schema": 1, "archives": [], "sections": []}', "the key 'schema' appears twice in one object"),
])
def test_an_unparsable_record_is_refused_by_name(content: bytes, detail: str) -> None:
    """Bytes that are not UTF-8, not JSON, not an object, or repeat a key fail naming the record."""
    assert detail in str(_refusal(content))


def test_one_path_or_version_listed_twice_is_refused_without_digests() -> None:
    """Two entries for one archive or one version are refused; neither message shows a digest."""
    document: Any = _valid()
    document["archives"] = [{"file": _OLD, "sha256": _ONE}, {"file": _OLD, "sha256": _TWO}]
    document["sections"] = [*document["sections"], *document["sections"]]
    message = str(_refusal(json.dumps(document).encode()))
    assert f"0.9.0, {_OLD} listed more than once" in message
    assert _ONE not in message
    assert _TWO not in message
    assert _ONE.upper() not in str(_refusal(_changed(("archives", 0, "sha256"), _ONE.upper())))


def test_a_version_number_too_long_is_refused_by_name() -> None:
    """A version number Python cannot read is a record refusal, not a crash."""
    with digit_limit() as digits:
        message = str(_refusal(_changed(("sections", 0, "version"), f"{digits}.0.0")))
    assert "section entry 1: version: " in message


@pytest.mark.parametrize("ending", list(LineEnding))
def test_baseline_of_turns_the_raw_position_into_lf_digests(ending: LineEnding) -> None:
    """The baseline holds the section's digest, the list's offset and count, and the list's digest, all on LF lines."""
    section = ComposedSection(_HEADING, encoded(_COMPOSED, ending), 4, 4)
    listed = hashlib.sha256(_LIST.encode()).hexdigest()
    followed = baseline_of(VersionToken.parse("0.9.0-SNAPSHOT"), section, encoded(_SECTION, ending))
    assert followed == SectionBaseline(VersionToken.parse("0.9.0"), hashlib.sha256(_SECTION.encode()).hexdigest(), 4, 4,
                                       listed)
    last = baseline_of(VersionToken.parse("0.9.0"), section, encoded(_COMPOSED, ending))
    assert last == SectionBaseline(VersionToken.parse("0.9.0"), hashlib.sha256(_COMPOSED.encode()).hexdigest(), 4, 4,
                                   listed)


def test_baseline_of_clamps_the_list_to_the_written_lines() -> None:
    """A list counted with the section's trailing blank line ends at the last written line."""
    section = ComposedSection(_HEADING, _SECTION.encode(), 4, 5)
    assert baseline_of(VersionToken.parse("0.9.0"), section, _SECTION.encode()).commit_list_lines == len(_LIST.splitlines())
    beyond = ComposedSection(_HEADING, _SECTION.encode(), 12, 0)
    found = baseline_of(VersionToken.parse("0.9.0"), beyond, _SECTION.encode())
    assert (found.commit_list_offset, found.commit_list_lines) == (8, 0)
    assert found.commit_list_sha256 == hashlib.sha256(b"").hexdigest()


def test_baseline_of_refuses_a_section_without_a_list_position() -> None:
    """An unreleased section carries no commit-list position, so it has no baseline."""
    section = ComposedSection("## [v0.14.0 unreleased] Next Steps", b"## [v0.14.0 unreleased] Next Steps\n", None, 0)
    with pytest.raises(ValueError, match="only a released section gets a baseline"):
        baseline_of(VersionToken.parse("0.14.0"), section, section.content)


def test_baseline_of_refuses_a_span_that_is_not_the_section() -> None:
    """The span must be the composed section as assembled: only trailing blank lines may differ."""
    section = ComposedSection(_HEADING, _COMPOSED.encode(), 4, 4)
    with pytest.raises(ValueError, match="is not the section"):
        baseline_of(VersionToken.parse("0.9.0"), section, _SECTION.replace("keep", "hold").encode())


# eof
