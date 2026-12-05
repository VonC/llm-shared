"""The changelog domain of `.release.ini`: defaults, values and cross-section validation.

Step 1 of v0.14.0 changelog-management (design "The changelog domain of
.release.ini"; requirement "Per-project changelog settings and their
defaults" and Q10). Without declarations the mode is `generated`, with no
`recent-from` and no archive. `mode = curated` is read; another mode, and a
`recent-from` of `v0.14.0`, `0.14`, `0.14.0-rc` or nothing, are refused. An
archive whose section name, bounds and `file` disagree, `from` above `to`,
two overlapping ranges, an archive without `recent-from`, a `recent-from` not
above every `to`, a `file` with backslashes and a missing key are each
refused naming the section and key; a gap between ranges is accepted, since
placement checks it. Archives come sorted by range. Invalid settings fail
every engine command, `version` included, with status 2 before any write.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.version_support import (
    command_project,
    project_identity,
    run_command,
    write_release_ini,
)
from tools.release_workflow.changelog.settings import (
    ArchiveRange,
    ChangelogSettings,
    Mode,
    settings_from,
)
from tools.release_workflow.configuration import ConfigurationError, load_configuration
from tools.release_workflow.sources.model import VersionToken

if TYPE_CHECKING:
    from pathlib import Path

    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

_INVALID = 2
_ARCHIVE = "[changelog-archive:0.1.0-0.13.9]\nfrom = 0.1.0\nto = 0.13.9\nfile = docs/CHANGELOG.v0.1.0-v0.13.9.md\n"


def _settings(root: Path, text: str | None = None) -> ChangelogSettings:
    """Load the project's configuration, written first when given, and read its changelog settings."""
    if text is not None:
        write_release_ini(root, text)
    return settings_from(load_configuration(project_identity(root)).sections)


def _refused(root: Path, text: str, named: str) -> ConfigurationError:
    """Expect the load to fail with status 2, naming `named` and the configuration file."""
    write_release_ini(root, text)
    with pytest.raises(ConfigurationError) as caught:
        load_configuration(project_identity(root))
    assert named in str(caught.value), str(caught.value)
    assert ".release.ini" in str(caught.value)
    assert caught.value.exit_code == _INVALID
    return caught.value


@pytest.mark.parametrize("text", [None, "", "[changelog]\n"])
def test_defaults_are_generated_without_recent_from_or_archives(tmp_path: Path, text: str | None) -> None:
    """No file, an empty file or an empty section: generated mode, nothing else."""
    assert _settings(tmp_path, text) == ChangelogSettings(Mode.GENERATED, None, ())


def test_curated_mode_and_a_recent_from_are_read(tmp_path: Path) -> None:
    """The declared mode and the first version of the recent root are kept."""
    found = _settings(tmp_path, "[changelog]\nmode = curated\nrecent-from = 0.14.0\n")
    assert found == ChangelogSettings(Mode.CURATED, VersionToken(0, 14, 0), ())


def test_an_unknown_mode_is_refused(tmp_path: Path) -> None:
    """Only generated and curated exist."""
    _refused(tmp_path, "[changelog]\nmode = manual\n", "[changelog] mode='manual': expected generated or curated")


@pytest.mark.parametrize("value", ["v0.14.0", "0.14", "0.14.0-rc", "", "0.14.0-SNAPSHOT", "00.14.0"])
def test_recent_from_is_a_plain_release_version(tmp_path: Path, value: str) -> None:
    """No `v`, no suffix, three numbers, never empty."""
    _refused(tmp_path, f"[changelog]\nrecent-from = {value}\n", f"[changelog] recent-from={value!r}: expected X.Y.Z")


def test_a_declared_archive_is_read_with_its_range_and_file(tmp_path: Path) -> None:
    """The llm-shared shape: one archive below a recent root starting at 0.14.0."""
    found = _settings(tmp_path, "[changelog]\nrecent-from = 0.14.0\n" + _ARCHIVE)
    archive = ArchiveRange(VersionToken(0, 1, 0), VersionToken(0, 13, 9), "docs/CHANGELOG.v0.1.0-v0.13.9.md")
    assert found == ChangelogSettings(Mode.GENERATED, VersionToken(0, 14, 0), (archive,))


@pytest.mark.parametrize(("section", "keys", "named"), [
    ("0.1.0-0.13.8", "from = 0.1.0\nto = 0.13.9\nfile = docs/CHANGELOG.v0.1.0-v0.13.9.md\n", "[changelog-archive:0.1.0-0.13.8] from='0.1.0' to='0.13.9'"),
    ("0.1.0-0.13.9", "from = 0.1.1\nto = 0.13.9\nfile = docs/CHANGELOG.v0.1.0-v0.13.9.md\n", "[changelog-archive:0.1.0-0.13.9] from='0.1.1' to='0.13.9'"),
    ("0.1.0-0.13.9", "from = 0.1.0\nto = 0.13.9\nfile = docs/CHANGELOG.v0.1.0-v0.13.8.md\n", "[changelog-archive:0.1.0-0.13.9] file='docs/CHANGELOG.v0.1.0-v0.13.8.md'"),
    ("0.1.0-0.13.9", "from = 0.1.0\nto = 0.13.9\nfile = docs\\CHANGELOG.v0.1.0-v0.13.9.md\n", "[changelog-archive:0.1.0-0.13.9] file='docs\\\\CHANGELOG.v0.1.0-v0.13.9.md'"),
    ("0.2.0-0.1.0", "from = 0.2.0\nto = 0.1.0\nfile = docs/CHANGELOG.v0.2.0-v0.1.0.md\n", "[changelog-archive:0.2.0-0.1.0] from='0.2.0': higher than to='0.1.0'"),
    ("0.1.0-0.13.9", "from = v0.1.0\nto = 0.13.9\nfile = docs/CHANGELOG.v0.1.0-v0.13.9.md\n", "[changelog-archive:0.1.0-0.13.9] from='v0.1.0': expected X.Y.Z"),
    ("0.1.0-0.13.9", "from = 0.1.0\nfile = docs/CHANGELOG.v0.1.0-v0.13.9.md\n", "[changelog-archive:0.1.0-0.13.9] to: required value is missing"),
    ("0.1.0-0.13.9", "from = 0.1.0\nto = 0.13.9\n", "[changelog-archive:0.1.0-0.13.9] file: required value is missing"),
])
def test_an_archive_that_disagrees_with_itself_is_refused(tmp_path: Path, section: str, keys: str, named: str) -> None:
    """Section name, bounds and file repeat one range; `from` is not above `to`; every key is required."""
    _refused(tmp_path, f"[changelog]\nrecent-from = 0.14.0\n[changelog-archive:{section}]\n{keys}", named)


def test_overlapping_archives_are_refused_naming_both(tmp_path: Path) -> None:
    """`0.5.0` belongs to both declared ranges."""
    second = "[changelog-archive:0.5.0-0.9.0]\nfrom = 0.5.0\nto = 0.9.0\nfile = docs/CHANGELOG.v0.5.0-v0.9.0.md\n"
    first = "[changelog-archive:0.1.0-0.5.0]\nfrom = 0.1.0\nto = 0.5.0\nfile = docs/CHANGELOG.v0.1.0-v0.5.0.md\n"
    _refused(tmp_path, "[changelog]\nrecent-from = 0.10.0\n" + second + first,
             "[changelog-archive:0.5.0-0.9.0] from='0.5.0': overlaps [changelog-archive:0.1.0-0.5.0], which ends at to='0.5.0'")


@pytest.mark.parametrize(("changelog", "named"), [
    ("", "[changelog] recent-from: required when an archive is declared"),
    ("recent-from = 0.13.9\n", "[changelog] recent-from='0.13.9': must be higher than to='0.13.9' of [changelog-archive:0.1.0-0.13.9]"),
    ("recent-from = 0.9.0\n", "[changelog] recent-from='0.9.0': must be higher than to='0.13.9' of [changelog-archive:0.1.0-0.13.9]"),
])
def test_recent_from_is_required_above_every_archive(tmp_path: Path, changelog: str, named: str) -> None:
    """Requirement Q10: the recent root starts above the last archived version."""
    _refused(tmp_path, f"[changelog]\n{changelog}" + _ARCHIVE, named)


def test_a_gap_between_ranges_is_accepted_and_archives_come_sorted(tmp_path: Path) -> None:
    """`0.6.0` to `0.9.9` is in no archive: placement, not the validator, checks it."""
    later = "[changelog-archive:0.10.0-0.13.9]\nfrom = 0.10.0\nto = 0.13.9\nfile = docs/CHANGELOG.v0.10.0-v0.13.9.md\n"
    earlier = "[changelog-archive:0.1.0-0.5.0]\nfrom = 0.1.0\nto = 0.5.0\nfile = docs/CHANGELOG.v0.1.0-v0.5.0.md\n"
    found = _settings(tmp_path, "[changelog]\nrecent-from = 0.14.0\n" + later + earlier)
    assert [(archive.first, archive.last) for archive in found.archives] == [
        (VersionToken(0, 1, 0), VersionToken(0, 5, 0)), (VersionToken(0, 10, 0), VersionToken(0, 13, 9))]


def test_an_invalid_archive_fails_the_version_command_before_any_write(git_sandbox: GitSandbox) -> None:
    """Every engine command validates every domain: `version` stops with status 2 and changes no file."""
    root = command_project(git_sandbox, {"version.txt": b"0.14.0\n"}, ini="[changelog]\nrecent-from = 0.14.0\n" + _ARCHIVE.replace("to = 0.13.9", "to = 0.13.8"))
    before = sorted(path.relative_to(root).as_posix() for path in root.rglob("*"))
    run = run_command(git_sandbox, ["version"])
    assert (run.status, run.out) == (_INVALID, "")
    assert "domain changelog: [changelog-archive:0.1.0-0.13.9] from='0.1.0' to='0.13.8'" in run.err
    assert sorted(path.relative_to(root).as_posix() for path in root.rglob("*")) == before


# eof
