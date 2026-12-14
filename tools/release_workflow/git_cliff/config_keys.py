"""The `cliff.toml` tables and keys the changelog engine accepts, for each admitted git-cliff pin.

Step 6 of v0.14.0 changelog-management (design "Configuration file
selection", decision Q12). The set is closed and recorded beside the pin
manifest, changed only with a new pin:

- The 2.14.2 binary declares 23 `[git]` keys. Seventeen are accepted: the
  commit-group policy read from each commit's message, the parser,
  preprocessor and link-parser lists, the three ordering keys and the four
  tag patterns, which the engine's arguments override. Six are refused,
  each with its reason, since they change which commits or releases a range
  holds.
- Outside `[git]` only `[changelog]` is accepted, with six keys; its
  `output` is refused, since git-cliff would write that file itself.
- The entries of `commit_parsers`, `commit_preprocessors`, `link_parsers`
  and `postprocessors` may hold only their listed keys. `replace_command` is
  refused wherever it appears, since it makes git-cliff run a command.

This module imports nothing from the package, so reading it loads no other
module.
"""

from __future__ import annotations

from dataclasses import dataclass
from types import MappingProxyType
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Mapping

GIT = "git"
CHANGELOG = "changelog"
REPLACE_COMMAND = "replace_command"
REPLACE_COMMAND_REASON = ("it makes git-cliff run a command and use its output as the text, which the declarative fix rules "
                          "exist to avoid; remove it")
_RANGE = "; it changes which commits or releases a range holds: express such a policy as commit parsers"
_REPLACEMENT = frozenset({"pattern", "replace"})


@dataclass(frozen=True)
class KeySet:
    """The accepted keys of each table, the refused keys with their reasons, and the keys an entry of each list may hold."""

    tables: Mapping[str, frozenset[str]]
    refused: Mapping[tuple[str, str], str]
    entries: Mapping[str, frozenset[str]]


_V2_14_2 = KeySet(
    tables=MappingProxyType({
        CHANGELOG: frozenset({"header", "body", "footer", "trim", "render_always", "postprocessors"}),
        GIT: frozenset({
            "conventional_commits", "require_conventional", "filter_unconventional", "split_commits",
            "protect_breaking_commits", "filter_commits", "fail_on_unmatched_commit",
            "commit_parsers", "commit_preprocessors", "link_parsers",
            "sort_commits", "topo_order", "topo_order_commits",
            "tag_pattern", "skip_tags", "ignore_tags", "count_tags",
        }),
    }),
    refused=MappingProxyType({
        (GIT, "limit_commits"): "it truncates the range by count" + _RANGE,
        (GIT, "limit_tags"): "it limits the releases git-cliff renders" + _RANGE,
        (GIT, "use_branch_tags"): "it keeps only the tags of the current branch" + _RANGE,
        (GIT, "include_paths"): "it drops a commit by the files it touches before any parser sees it" + _RANGE,
        (GIT, "exclude_paths"): "it drops a commit by the files it touches before any parser sees it" + _RANGE,
        (GIT, "recurse_submodules"): "it adds the commits of submodules" + _RANGE,
        (CHANGELOG, "output"): ("git-cliff would write that file itself, outside the engine's transition, and print "
                                "nothing; remove it, since the engine writes the changelog"),
    }),
    entries=MappingProxyType({
        "commit_parsers": frozenset({"message", "body", "footer", "group", "scope", "default_scope", "skip", "field", "pattern", "sha"}),
        "commit_preprocessors": _REPLACEMENT,
        "link_parsers": frozenset({"pattern", "href", "text"}),
        "postprocessors": _REPLACEMENT,
    }),
)

ACCEPTED_KEYS: Mapping[str, KeySet] = MappingProxyType({"2.14.2": _V2_14_2})


# eof
