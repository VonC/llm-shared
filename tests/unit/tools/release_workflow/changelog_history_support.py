"""Shared changelog history builders: tags, tagger dates and aliases over the repository simulation.

Step 4 of v0.14.0 changelog-management (plan decision Q09: tags, tagger
dates and aliases, extended by Step 8). A test declares a linear history and
its tags once, then reads the release history and the version reservation
through `tags.release_history` and `tags.version_reservation`, as the engine
will, so the classification and agreement tests run on the selector's own
answers rather than on hand-built results:

- `HISTORICAL`, `VALID`, `UNVALIDATED` and `AMBIGUOUS` are the four
  annotations that decide a tag's class: a plain note, an engine trailer
  followed by `[valid]`, a trailer as the last line, and a trailer followed
  by other text.
- `Tag` declares one tag: its name, commit, annotation (`None` for a
  lightweight tag), tagger date and tag object.
- `tagger` writes a tagger date as Git records it: the instant and the
  offset of the person who tagged.
- `aliases` declares several tag refs on one commit, by default two refs to
  one annotated tag object, as `git tag <alias> <tag>` makes them.
- `repository` declares `c1 <- c2 <- ... <- cN` with HEAD and `main` on
  `cN`, side commits HEAD does not reach, then the tags; `Repository.observe`
  returns the release history and the reservation of a version.
- `WORKSPACE_HALO` holds workspace-halo's tags: `v0.0.20`, `0.0.21`,
  `0.0.22`, `v0.0.23` and `v0.0.24`, the older ones unprefixed.

Step 8 adds what the first render reads from tags. `aliases` already
declares two refs to one tag object; `annotated` declares a tag with its
own tag object made at a chosen instant in a chosen offset, so two of them
on one commit are distinct tag objects; `lightweight` declares a ref to the
commit itself; `message` writes a tag message as item 5 does, the title
line, an empty line and the body, then the engine trailer and `[valid]`
when validated; `release_entry` observes the history and returns one
eligible release with its aliases.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING

from tests.unit.tools.release_workflow.version_support import (
    ENGINE_TRAILER,
    annotation,
    chain,
)
from tools.release_workflow import tags
from tools.release_workflow.sources.model import VersionToken

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence
    from pathlib import Path

    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tests.unit.tools.release_workflow.repository_simulation import (
        ReleaseHistory,
        RepositoryObservations,
    )
    from tools.release_workflow.tags import (
        ReleaseEntry,
        ReleaseHistoryResult,
        Reservation,
    )

HISTORICAL = annotation()
VALID = annotation(trailer=True, valid=True)
UNVALIDATED = annotation(trailer=True)
AMBIGUOUS = f"Notes\n{ENGINE_TRAILER}\nMore notes\n"


@dataclass(frozen=True)
class Tag:
    """One tag to declare: name, commit, annotation (`None` for lightweight), tagger date and tag object."""

    name: str
    commit: str
    annotation: str | None = HISTORICAL
    tagger: tuple[datetime, timedelta] | None = None
    tag_object: str | None = None


def tagger(moment: str, offset_hours: int = 1) -> tuple[datetime, timedelta]:
    """Read `YYYY-MM-DDTHH:MM` as the tagger's local time and return its instant in UTC with the recorded offset."""
    offset = timedelta(hours=offset_hours)
    local = datetime.fromisoformat(moment).replace(tzinfo=UTC)
    return local - offset, offset


def aliases(names: Sequence[str], commit: str, text: str = HISTORICAL, *, date: tuple[datetime, timedelta] | None = None,
            shared: bool = True) -> tuple[Tag, ...]:
    """Declare several annotated tag refs on one commit; `shared` points them all at the first one's tag object."""
    tag_object = f"t:{names[0]}" if shared else None
    return tuple(Tag(name, commit, text, date, tag_object) for name in names)


def annotated(name: str, commit: str, text: str, moment: str, offset_hours: int = 1) -> Tag:
    """Declare an annotated tag with its own tag object, made at `moment` (`YYYY-MM-DDTHH:MM`) in the tagger's offset."""
    return Tag(name, commit, text, tagger(moment, offset_hours))


def lightweight(name: str, commit: str) -> Tag:
    """Declare a lightweight tag: a ref to the commit itself, with no message, tagger date or tag object."""
    return Tag(name, commit, None)


def message(title: str, body: str = "", *, validated: bool = False) -> str:
    """Write a tag message: the title line, an empty line and the body, then the trailer and `[valid]` when validated."""
    text = f"{title}\n\n{body}" if body else f"{title}\n"
    return text + (f"{ENGINE_TRAILER}\n[valid]\n" if validated else "")


@dataclass(frozen=True)
class Repository:
    """A declared repository and the folder the selector runs in."""

    git: RepositoryObservations
    history: ReleaseHistory
    cwd: Path

    def observe(self, version: VersionToken) -> tuple[ReleaseHistoryResult, tuple[Reservation, ...]]:
        """Read the release history and the reservation of the version's `X.Y.Z`, as the engine will."""
        found = tags.release_history(self.git, cwd=self.cwd)
        return found, tags.version_reservation(self.git, cwd=self.cwd, version=version.core)


def repository(sandbox: GitSandbox, cwd: Path, length: int, declared: Sequence[Tag], *,
               side: Mapping[str, str] | None = None) -> Repository:
    """Declare `c1 <- ... <- cN` with HEAD and `main` on `cN`, side commits by name and parent, then the tags."""
    git = sandbox.context()
    history = git.facts.history
    chain(history, length)
    for name, parent in (side or {}).items():
        history.commit(name, parent)
    for tag in declared:
        history.tag(tag.name, tag.commit, tag.annotation, tagger=tag.tagger, tag_object=tag.tag_object)
    return Repository(git, history, cwd)


def release_entry(sandbox: GitSandbox, cwd: Path, declared: Sequence[Tag], version: str, length: int = 3) -> ReleaseEntry:
    """Declare `c1 <- ... <- c<length>` with the tags, read the release history, and return the release of `version`."""
    found = tags.release_history(repository(sandbox, cwd, length, declared).git, cwd=cwd)
    key = VersionToken.parse(version).key
    return next(entry for entry in found.entries if entry.boundary.version.key == key)


WORKSPACE_HALO = (Tag("v0.0.20", "c1"), Tag("0.0.21", "c2", None), Tag("0.0.22", "c3", None), Tag("v0.0.23", "c4"),
                  Tag("v0.0.24", "c5"))


# eof
