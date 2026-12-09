"""First render of missing history: the releases no source file holds, their render ranges and their tag metadata.

Step 8 of v0.14.0 changelog-management (design "First render of missing
history"; design decisions Q14, Q27 and Q32; plan decision Q11; requirement
Q07):

- `missing_releases` keeps each eligible release HEAD reaches that no source
  file holds as a released section, newest first, and `render_requests`
  gives one git-cliff render per such release over its selector range, its
  baseline and target as peeled commit ids.
- `release_metadata` reads one release's tag aliases, at most two, `vX.Y.Z`
  and `X.Y.Z`. Git object types decide what an alias is: an annotated alias
  is a tag object with a message and a tagger date, a lightweight one a ref
  to the commit itself, with neither. The date is the calendar day, in its
  own recorded offset, of the annotated alias tagged first, compared as
  instants, the naming alias on a tie (Q27), so an alias added later never
  gives the release its own date. The title is the whole first line of the
  message of the naming alias when it is annotated, otherwise of the
  annotated alias (Q32), and the notes are that message below its first
  line, without its terminal metadata. A release whose aliases are all
  lightweight, or whose annotated aliases carry no tagger date, stops the
  run naming them.
- `trim_terminal_metadata` removes only a `Release tooling:` trailer that is
  the last nonempty line, or the last but one before a final `[valid]`
  line, with that `[valid]` line and the lines after it (Q14); the same text
  anywhere else stays. Lines are read as the tag classifier reads them.
- A notice names both aliases when they differ: a lightweight alias beside
  an annotated one, or two tag objects whose messages or tagger dates
  differ; two refs to one tag object share one message and one date, so
  they give none. A notice shows tag dates only when the two were tagged at
  different instants: each a readable local time with its offset, labelled
  with its alias, in `local_zone`, by default the zone of the computer
  running the command, with the offset in effect at that instant (Q11). The
  raw tagger date read from Git is never shown.

`ReleaseMetadata` also names the tag its title and notes come from, so a
composed section numbers the notes as lines of that tag's message. Every
pass is linear in the releases and their aliases.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, cast

from tools.release_workflow.changelog.compose import released_heading
from tools.release_workflow.changelog.headings import SectionKind
from tools.release_workflow.changelog.render import RenderRequest
from tools.release_workflow.changelog.text import ChangelogError

if TYPE_CHECKING:
    import datetime as dt
    from collections.abc import Sequence

    from tools.release_workflow.changelog.document import Section
    from tools.release_workflow.git import TaggerDate
    from tools.release_workflow.sources.model import VersionToken
    from tools.release_workflow.tags import (
        Boundary,
        ClassifiedTag,
        ReleaseEntry,
        ReleaseHistoryResult,
    )

_TRAILER = "Release tooling: "
_VALID = "[valid]"
_LOCAL_TIME = "%Y-%m-%d %H:%M:%S %:z"
_NAMES_IT = "the tag that names the release"
_REMEDY = ("a first render takes a release's date from the tagger date of an annotated tag, and its title and notes from "
           "that tag's message: re-create one of these tags as an annotated tag on the same commit (git tag -a), or write "
           "the section by hand, then rerun")


@dataclass(frozen=True)
class ReleaseMetadata:
    """A missing release's title, calendar date, notes and alias notices, and the tag its title and notes come from."""

    title: str
    date: dt.date
    notes: str
    notices: tuple[str, ...]
    source: str

    def heading(self, version: VersionToken) -> str:
        """Write the release's heading, always with `v`: `## [vX.Y.Z] - YYYY-MM-DD - <title>`."""
        return released_heading(version, self.date.isoformat(), self.title)


def missing_releases(history: ReleaseHistoryResult, sections: Sequence[Section]) -> tuple[ReleaseEntry, ...]:
    """Keep each eligible release HEAD reaches that no source file holds as a released section, newest first.

    Args:
        history: The eligible releases HEAD reaches, newest first.
        sections: Every section of the source files, root and archives.
    """
    present = {section.key for section in sections if section.kind is SectionKind.RELEASED}
    return tuple(entry for entry in history.entries if entry.boundary.version.key not in present)


def render_requests(history: ReleaseHistoryResult, releases: Sequence[ReleaseEntry]) -> tuple[RenderRequest, ...]:
    """Give one render per release over its selector range, its baseline release and target as peeled commit ids.

    Args:
        history: The release history the releases come from; it names each baseline's commit.
        releases: The releases to render, such as the missing ones.
    """
    commits = {entry.boundary.name: entry.boundary.commit for entry in history.entries}
    return tuple(RenderRequest(entry.range, None if entry.predecessor is None else commits[entry.predecessor],
                               entry.boundary.commit, entry.commits) for entry in releases)


def _trailer(line: str) -> bool:
    """Tell whether a line is a tooling trailer, as the tag classifier reads it: the prefix and a nonempty value."""
    return line.startswith(_TRAILER) and bool(line[len(_TRAILER):].strip())


def _terminal(lines: Sequence[str]) -> int | None:
    """Return the index of the first line of the terminal metadata, or `None` when the lines end otherwise."""
    filled = [index for index, line in enumerate(lines) if line.strip()]
    if not filled:
        return None
    last = filled[-1]
    if lines[last] == _VALID and len(filled) > 1 and _trailer(lines[filled[-2]]):
        return filled[-2]
    return last if _trailer(lines[last]) else None


def trim_terminal_metadata(body: str) -> str:
    """Remove a terminal `Release tooling:` trailer and the `[valid]` line after it, and nothing else.

    Args:
        body: A tag message below its first line.

    Returns:
        The body up to the trailer's line, or the body itself when it does not end with that metadata.
    """
    cut = _terminal(body.splitlines())
    return body if cut is None else "".join(body.splitlines(keepends=True)[:cut])


def _annotated(alias: ClassifiedTag) -> bool:
    """Tell whether an alias is an annotated tag, which has a message, rather than a lightweight ref."""
    return alias.record.annotation is not None


def _tags(aliases: Sequence[ClassifiedTag], one: str, several: str) -> str:
    """Name the aliases, sorted, with the description that agrees with their number."""
    names = " and ".join(sorted(alias.record.name for alias in aliases))
    return f"{names} {one if len(aliases) == 1 else several}"


def _stop(boundary: Boundary, problem: str) -> ChangelogError:
    """Stop the run on a release its tags cannot render, naming them and the way out."""
    return ChangelogError(f"release {boundary.name} cannot be rendered from its tags: {problem}; {_REMEDY}")


def _dating(boundary: Boundary, naming: ClassifiedTag) -> ClassifiedTag:
    """Return the annotated alias tagged first, the naming alias on a tie, or stop when none has a tagger date."""
    annotated = [alias for alias in boundary.aliases if _annotated(alias)]
    if not annotated:
        raise _stop(boundary, _tags(boundary.aliases, "is a lightweight tag", "are lightweight tags")
                    + ", with no tagger date or message")
    dated = [(when.instant, alias is not naming, alias) for alias in annotated if (when := alias.record.tagger_date) is not None]
    if not dated:
        raise _stop(boundary, _tags(annotated, "is an annotated tag", "are annotated tags") + " without a tagger date")
    return min(dated, key=lambda item: item[:2])[2]


def _local(alias: ClassifiedTag, zone: dt.tzinfo | None) -> str:
    """Write when an annotated alias was tagged as a readable local time with its offset, never as Git reported it."""
    return cast("TaggerDate", alias.record.tagger_date).instant.astimezone(zone).strftime(_LOCAL_TIME)


def _differing(boundary: Boundary, naming: ClassifiedTag, other: ClassifiedTag, dating: ClassifiedTag,
               zone: dt.tzinfo | None) -> str:
    """Explain two annotated aliases that differ: where the date and where the title and notes come from."""
    lead = f"release {boundary.name} has two different annotated tags, {boundary.spelled}"
    first, second = naming.record.tagger_date, other.record.tagger_date
    if first is not None and second is not None and first.instant != second.instant:
        later = other if dating is naming else naming
        return (f"{lead}: its date comes from {dating.record.name}, tagged first, at {_local(dating, zone)}, while "
                f"{later.record.name} was tagged at {_local(later, zone)}; its title and notes come from "
                f"{naming.record.name}, {_NAMES_IT}")
    if dating is naming:
        same = ", tagged at the same instant" if first is not None and second is not None else ""
        return f"{lead}{same}: its date, title and notes come from {naming.record.name}, {_NAMES_IT}"
    return (f"{lead}: its date comes from {dating.record.name}, the one with a tagger date, and its title and notes from "
            f"{naming.record.name}, {_NAMES_IT}")


def _notices(boundary: Boundary, naming: ClassifiedTag, text: ClassifiedTag, dating: ClassifiedTag,
             zone: dt.tzinfo | None) -> tuple[str, ...]:
    """Name both aliases when they differ: a lightweight beside an annotated alias, or two different tag objects."""
    other = next((alias for alias in boundary.aliases if alias is not naming), None)
    if other is None:
        return ()
    if not _annotated(other) or not _annotated(naming):
        lightweight = other if text is naming else naming
        return (f"release {boundary.name} mixes the annotated tag {text.record.name} with the lightweight tag "
                f"{lightweight.record.name}, which has no date or message: its date, title and notes come from "
                f"{text.record.name}",)
    if (other.record.annotation, other.record.tagger_date) == (naming.record.annotation, naming.record.tagger_date):
        return ()
    return (_differing(boundary, naming, other, dating, zone),)


def release_metadata(entry: ReleaseEntry, *, local_zone: dt.tzinfo | None = None) -> ReleaseMetadata:
    """Read a missing release's title, date, notes and alias notices from its tags.

    Args:
        entry: The eligible release, with its aliases.
        local_zone: The zone a notice shows tag dates in; `None` converts each instant to the local time of the
            computer running the command, with the offset in effect at that instant.

    Raises:
        ChangelogError: Status 2: every alias is a lightweight tag, or no annotated alias has a tagger date.
    """
    boundary = entry.boundary
    naming = next(alias for alias in boundary.aliases if alias.record.name == boundary.name)
    dating = _dating(boundary, naming)
    text = naming if _annotated(naming) else next(alias for alias in boundary.aliases if _annotated(alias))
    message = cast("str", text.record.annotation)
    lines = message.splitlines(keepends=True)
    title = message.splitlines()[0] if lines else ""
    return ReleaseMetadata(title, cast("TaggerDate", dating.record.tagger_date).calendar_date(),
                           trim_terminal_metadata("".join(lines[1:])), _notices(boundary, naming, text, dating, local_zone),
                           f"tag {text.record.name}")


# eof
