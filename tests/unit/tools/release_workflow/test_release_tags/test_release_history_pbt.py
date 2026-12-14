"""Property of the release history over generated linear histories.

Step 1 of v0.14.0 changelog-management. For generated linear chains of at
most fifteen commits, each commit carrying no tag, a stable `vX.Y.Z` release,
a snapshot marker or a plain `X.Y.Z` historical release, the history lists
the stable releases newest first; each range starts at the next older release
(the oldest at nothing), so the ranges are contiguous, and the counts of all
entries add up to the position of the newest release while the HEAD range
counts the rest of the chain. Markers never appear. The history always makes
three Git calls. Each example draws one bit field decoded by the test, so the
property stays inside the lifecycle limit.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from hypothesis import given, settings
from hypothesis import strategies as st

from tests.unit.tools.release_workflow.repository_simulation import RepositoryFacts
from tests.unit.tools.release_workflow.version_support import chain
from tools.release_workflow import tags

if TYPE_CHECKING:
    from pathlib import Path

    from tests.unit.tools.release_workflow.git_test_support import GitSandbox

_MAX_CHAIN = 15
_CHOICE_BITS = 2
_MARKER = 2
_PLAIN = 3


def test_linear_histories_give_contiguous_ranges(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """Predecessors chain the releases, and the counts partition the commits."""
    base = git_sandbox.context()

    @settings(max_examples=25)
    @given(length=st.integers(min_value=1, max_value=_MAX_CHAIN), layout=st.integers(min_value=0, max_value=(1 << (_CHOICE_BITS * _MAX_CHAIN)) - 1))
    def check(length: int, layout: int) -> None:
        git = replace(base, facts=RepositoryFacts())
        history = git.facts.history
        commits = chain(history, length)
        releases: list[tuple[int, str]] = []
        for position, commit in enumerate(commits, 1):
            choice = (layout >> (_CHOICE_BITS * (position - 1))) & ((1 << _CHOICE_BITS) - 1)
            if choice:
                name = f"{'' if choice == _PLAIN else 'v'}0.{position}.0" + ("-SNAPSHOT" if choice == _MARKER else "")
                history.tag(name, commit)
                if choice != _MARKER:
                    releases.append((position, name))
        result = tags.release_history(git, cwd=tmp_path)
        newest = releases[-1][0] if releases else 0
        assert [entry.boundary.name for entry in result.entries] == [name for _position, name in reversed(releases)]
        assert [entry.predecessor for entry in result.entries] == [name for _position, name in reversed(releases[:-1])] + ([None] if releases else [])
        assert sum(entry.commits for entry in result.entries) == newest
        assert result.head.commits == length - newest
        assert [call[0] for call in history.calls] == ["tag_records", "head_commit", "commit_graph"]

    check()


# eof
