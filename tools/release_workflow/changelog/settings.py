"""The changelog domain of `.release.ini`: mode, recent root and archive ranges.

Step 1 of v0.14.0 changelog-management (design "The changelog domain of
.release.ini"; requirement decision Q10). The schema itself is
`schemas.CHANGELOG_SCHEMA`; this module reads its values into
`ChangelogSettings` and validates them across sections:

- `[changelog] mode` is `generated` (the default) or `curated`;
  `recent-from`, when declared, is a plain `X.Y.Z` release version.
- Each `[changelog-archive:<from>-<to>]` repeats one range three times: its
  section name, its `from` and `to` keys, and its `file`, which must be
  `docs/CHANGELOG.v<from>-v<to>.md` with forward slashes; `from` is not above
  `to`.
- Sorted by range, no two archives share a version; a gap between them is
  accepted, since placing each release in its file checks it.
- With any archive, `recent-from` is required and higher than every `to`.

Every refusal names the section and key; the loader adds the configuration
file and the domain, with status 2. Validation sorts the archives once:
O(A log A) for A archives.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import StrEnum
from itertools import pairwise
from typing import TYPE_CHECKING

from tools.release_workflow.sources.model import VersionToken

if TYPE_CHECKING:
    from collections.abc import Mapping

    from tools.release_workflow.schemas import ConfigSections, ConfigValue

_RELEASE = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
_SECTION = "changelog"
_ARCHIVE = "changelog-archive:"


class SettingsError(ValueError):
    """Changelog settings that disagree with themselves: status 2."""

    exit_code = 2


class Mode(StrEnum):
    """Who writes the changelog: the engine from Git, or a person the engine assists."""

    GENERATED = "generated"
    CURATED = "curated"


@dataclass(frozen=True)
class ArchiveRange:
    """One archived range of releases, from `first` to `last` included, and its project-relative file."""

    first: VersionToken
    last: VersionToken
    file: str


@dataclass(frozen=True)
class ChangelogSettings:
    """The mode, the first version of the recent root (or `None`) and the archives sorted by range."""

    mode: Mode
    recent_from: VersionToken | None
    archives: tuple[ArchiveRange, ...]


def _release(section: str, value: ConfigValue) -> VersionToken:
    """Read a plain `X.Y.Z` release version, naming the section and key when it is not one."""
    match = _RELEASE.fullmatch(value.raw)
    if match is None:
        msg = f"[{section}] {value.key}={value.raw!r}: expected X.Y.Z, a release version without v prefix or suffix"
        raise SettingsError(msg)
    return VersionToken(int(match[1]), int(match[2]), int(match[3]))


def _archive(name: str, values: Mapping[str, ConfigValue]) -> ArchiveRange:
    """Check that the section name, the bounds and the file name one range, `from` not above `to`."""
    first, last = _release(name, values["from"]), _release(name, values["to"])
    bounds = f"from={values['from'].raw!r} to={values['to'].raw!r}"
    if name != f"{_ARCHIVE}{first}-{last}":
        msg = f"[{name}] {bounds}: the section must be named [{_ARCHIVE}{first}-{last}]"
        raise SettingsError(msg)
    expected = f"docs/CHANGELOG.v{first}-v{last}.md"
    if values["file"].raw != expected:
        msg = f"[{name}] file={values['file'].raw!r}: expected {expected!r}, the file of its range"
        raise SettingsError(msg)
    if first.key > last.key:
        msg = f"[{name}] from={values['from'].raw!r}: higher than to={values['to'].raw!r}"
        raise SettingsError(msg)
    return ArchiveRange(first, last, expected)


def _archives(sections: ConfigSections) -> tuple[ArchiveRange, ...]:
    """Read every archive, sort them by range and refuse two that share a version."""
    found = sorted(((name, _archive(name, values)) for name, values in sections.items() if name.startswith(_ARCHIVE)),
                   key=lambda item: (item[1].first.key, item[1].last.key))
    for (before, earlier), (name, later) in pairwise(found):
        if later.first.key <= earlier.last.key:
            msg = f"[{name}] from={str(later.first)!r}: overlaps [{before}], which ends at to={str(earlier.last)!r}"
            raise SettingsError(msg)
    return tuple(archive for _name, archive in found)


def _recent_from(declared: ConfigValue | None, archives: tuple[ArchiveRange, ...]) -> VersionToken | None:
    """Read `recent-from`, required above the last archived version when an archive is declared."""
    recent = None if declared is None else _release(_SECTION, declared)
    if not archives:
        return recent
    if recent is None:
        msg = f"[{_SECTION}] recent-from: required when an archive is declared"
        raise SettingsError(msg)
    last = archives[-1]
    if recent.key <= last.last.key:
        msg = (f"[{_SECTION}] recent-from={str(recent)!r}: must be higher than to={str(last.last)!r} of "
               f"[{_ARCHIVE}{last.first}-{last.last}]")
        raise SettingsError(msg)
    return recent


def settings_from(sections: ConfigSections) -> ChangelogSettings:
    """Read and validate the changelog settings from loaded sections; without declarations, generated mode alone."""
    own = sections.get(_SECTION, {})
    mode = own.get("mode")
    raw = Mode.GENERATED.value if mode is None else mode.raw
    if raw not in set(Mode):
        msg = f"[{_SECTION}] mode={raw!r}: expected generated or curated"
        raise SettingsError(msg)
    archives = _archives(sections)
    return ChangelogSettings(Mode(raw), _recent_from(own.get("recent-from"), archives), archives)


def validate_settings(sections: ConfigSections) -> None:
    """Refuse changelog settings that disagree with themselves; the deferred validator of the domain."""
    settings_from(sections)


# eof
