"""The git-cliff configuration of a changelog run: chosen, checked against closed keys, copied privately.

Step 6 of v0.14.0 changelog-management (design "Configuration file
selection"; decisions Q12 and Q26):

- The root `cliff.toml` wins over llm-shared's default; `.cliff.toml`,
  `.config/cliff.toml` and the git-cliff tables of `pyproject.toml` and
  `Cargo.toml` are each named as not read when their dotted path names a
  table, while an ordinary manifest, or a scalar at that path, gives no
  notice.
- Every accepted key passes; each refused `[git]` key, `replace_command` in
  any entry, `[changelog] output`, an unknown table, key or entry key, a
  table nested in an accepted value at any depth, `replace_command` there
  included, and a file that is not UTF-8 TOML fail with status 2 before any
  run, naming the file, the table, the dotted key and why.
- The shipped default passes, keeps dev_workflow's groups and skips and adds
  the `build` group after every other one.
- The private copy holds exactly the validated bytes, outside the project,
  and is removed after the pass, also on failure.
"""

from __future__ import annotations

import hashlib
import re
import tomllib
from typing import TYPE_CHECKING, cast

import pytest

from tools.release_workflow.changelog.cliff_config import (
    DEFAULT_CONFIG,
    DEFAULT_NAME,
    ValidatedConfig,
    private_copy,
    select_and_validate,
)
from tools.release_workflow.changelog.text import ChangelogError
from tools.release_workflow.git_cliff.config_keys import ACCEPTED_KEYS, GIT
from tools.release_workflow.git_cliff.manifest import ADMITTED_PINS

if TYPE_CHECKING:
    from pathlib import Path

PIN = "2.14.2"
INVALID = 2
GIT_KEYS = 23
EVERY_KEY = """\
[changelog]
header = "h"
body = "b"
footer = "f"
trim = true
render_always = false
postprocessors = [{ pattern = "a", replace = "b" }]

[git]
conventional_commits = true
require_conventional = false
filter_unconventional = true
split_commits = false
protect_breaking_commits = false
filter_commits = false
fail_on_unmatched_commit = false
commit_parsers = [{ message = "^feat", body = "x", footer = "y", group = "g", scope = "s", default_scope = "d", skip = false, field = "author.name", pattern = "p", sha = "abc" }]
commit_preprocessors = [{ pattern = "a", replace = "b" }]
link_parsers = [{ pattern = "a", href = "h", text = "t" }]
sort_commits = "oldest"
topo_order = false
topo_order_commits = false
tag_pattern = "v.*"
skip_tags = ""
ignore_tags = ""
count_tags = ""
"""
REFUSED_GIT = {
    "limit_commits": ("limit_commits = 42", "truncates the range"),
    "limit_tags": ("limit_tags = 2", "limits the releases"),
    "use_branch_tags": ("use_branch_tags = true", "current branch"),
    "include_paths": ('include_paths = ["docs/**"]', "files it touches"),
    "exclude_paths": ('exclude_paths = ["src/**"]', "files it touches"),
    "recurse_submodules": ("recurse_submodules = true", "submodules"),
}


def _project(root: Path, files: dict[str, str]) -> Path:
    """Write the project files, LF only, and return the root."""
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode())
    return root


def _refusal(root: Path, text: str) -> ChangelogError:
    """Validate a project `cliff.toml` that must be refused, and return the failure."""
    _project(root, {"cliff.toml": text})
    with pytest.raises(ChangelogError) as caught:
        select_and_validate(root, pin=PIN)
    assert caught.value.exit_code == INVALID
    return caught.value


def test_the_root_file_wins_over_the_default(tmp_path: Path) -> None:
    """A root `cliff.toml` is chosen, its bytes kept as read, with no notice."""
    root = _project(tmp_path, {"cliff.toml": '[git]\nsort_commits = "newest"\n'})
    config = select_and_validate(root, pin=PIN)
    assert config == ValidatedConfig("cliff.toml", b'[git]\nsort_commits = "newest"\n', ())


def test_without_a_root_file_the_default_is_read(tmp_path: Path) -> None:
    """Without a root file, llm-shared's default is chosen; its digest is the SHA-256 of its bytes."""
    config = select_and_validate(tmp_path, pin=PIN)
    assert (config.source, config.content) == (DEFAULT_NAME, DEFAULT_CONFIG.read_bytes())
    assert config.sha256 == hashlib.sha256(DEFAULT_CONFIG.read_bytes()).hexdigest()


@pytest.mark.parametrize(("name", "text", "named"), [
    (".cliff.toml", "[git]\n", ".cliff.toml"),
    (".config/cliff.toml", "[git]\n", ".config/cliff.toml"),
    ("pyproject.toml", '[project]\nname = "x"\n[tool.git-cliff.git]\nsort_commits = "newest"\n', "[tool.git-cliff] table of pyproject.toml"),
    ("Cargo.toml", '[package]\nname = "x"\n[package.metadata.git-cliff.git]\ntopo_order = true\n', "[package.metadata.git-cliff] table of Cargo.toml"),
    ("Cargo.toml", "[workspace.metadata.git-cliff.changelog]\ntrim = true\n", "[workspace.metadata.git-cliff] table of Cargo.toml"),
])
def test_each_discovered_configuration_is_named_as_not_read(tmp_path: Path, name: str, text: str, named: str) -> None:
    """Each configuration git-cliff would discover is named as not read, with the file the engine passes."""
    root = _project(tmp_path, {name: text})
    (notice,) = select_and_validate(root, pin=PIN).notices
    assert notice.startswith(f"{named} is not read")
    assert f"passes {DEFAULT_NAME} to git-cliff with -c" in notice


def test_notices_follow_discovery_order_and_name_the_chosen_file(tmp_path: Path) -> None:
    """Several discovered configurations are named in git-cliff's order, each naming the root file passed instead."""
    root = _project(tmp_path, {
        "cliff.toml": "[git]\n", ".cliff.toml": "", ".config/cliff.toml": "",
        "pyproject.toml": "[tool.git-cliff]\n", "Cargo.toml": "[package.metadata.git-cliff]\n[workspace.metadata.git-cliff]\n",
    })
    notices = select_and_validate(root, pin=PIN).notices
    assert [notice.split(" is not read")[0] for notice in notices] == [
        ".cliff.toml", ".config/cliff.toml", "[tool.git-cliff] table of pyproject.toml",
        "[package.metadata.git-cliff] table of Cargo.toml", "[workspace.metadata.git-cliff] table of Cargo.toml",
    ]
    assert all("passes cliff.toml to git-cliff with -c" in notice for notice in notices)


def test_an_ordinary_manifest_gives_no_notice(tmp_path: Path) -> None:
    """A manifest without a git-cliff table and an unrelated file give no notice."""
    root = _project(tmp_path, {
        "pyproject.toml": '[project]\nname = "x"\n[tool.ruff]\nline-length = 9\n',
        "Cargo.toml": '[package]\nname = "x"\nmetadata = 1\n',
        ".config/other.toml": "",
    })
    assert select_and_validate(root, pin=PIN).notices == ()


@pytest.mark.parametrize(("pyproject", "cargo"), [
    ('[tool]\ngit-cliff = "x"\n', '[package.metadata]\ngit-cliff = 1\n[workspace]\nmetadata = ["git-cliff"]\n'),
    ("[tool]\ngit-cliff = [{ git = 1 }]\n", '[package]\nmetadata = "git-cliff"\n'),
])
def test_a_scalar_or_array_at_a_discovered_path_gives_no_notice(tmp_path: Path, pyproject: str, cargo: str) -> None:
    """Only a table at the whole dotted path is a configuration git-cliff would read; a scalar or an array is not."""
    root = _project(tmp_path, {"pyproject.toml": pyproject, "Cargo.toml": cargo})
    assert select_and_validate(root, pin=PIN).notices == ()


def test_a_manifest_that_is_not_toml_gives_no_notice(tmp_path: Path) -> None:
    """A manifest that is not UTF-8 TOML gives no notice, since git-cliff could not read it either."""
    root = _project(tmp_path, {"pyproject.toml": "[[tool.git-cliff\n", "Cargo.toml": ""})
    (root / "Cargo.toml").write_bytes(b"\xff[package.metadata.git-cliff]\n")
    assert select_and_validate(root, pin=PIN).notices == ()


def test_every_accepted_key_passes(tmp_path: Path) -> None:
    """A file holding every accepted table, key and entry key passes unchanged."""
    root = _project(tmp_path, {"cliff.toml": EVERY_KEY})
    assert select_and_validate(root, pin=PIN).content == EVERY_KEY.encode()


def test_the_key_set_classifies_the_23_git_keys_of_every_admitted_pin() -> None:
    """Every admitted pin classifies the 23 `[git]` keys: 17 accepted, the 6 range-changing ones refused."""
    for pin in ADMITTED_PINS:
        keys = ACCEPTED_KEYS[pin.version]
        refused = {key for table, key in keys.refused if table == GIT}
        assert len(keys.tables[GIT]) + len(refused) == GIT_KEYS
        assert refused == set(REFUSED_GIT)
        assert not keys.tables[GIT] & refused
    git = cast("dict[str, object]", tomllib.loads(EVERY_KEY)["git"])
    assert set(git) == set(ACCEPTED_KEYS[PIN].tables[GIT])


@pytest.mark.parametrize("key", sorted(REFUSED_GIT))
def test_a_refused_git_key_fails_before_any_run_naming_file_table_key_and_why(tmp_path: Path, key: str) -> None:
    """Each refused `[git]` key fails with status 2, naming file, table, key, why, and the parser remedy."""
    line, why = REFUSED_GIT[key]
    message = str(_refusal(tmp_path, f'[git]\nsort_commits = "oldest"\n{line}\n'))
    assert message.startswith(f"cliff.toml: [git] {key}: refused: ")
    assert why in message
    assert "express such a policy as commit parsers" in message


@pytest.mark.parametrize(("table", "key"), [("git", "commit_preprocessors"), ("changelog", "postprocessors")])
def test_replace_command_fails_in_any_entry(tmp_path: Path, table: str, key: str) -> None:
    """`replace_command` in a preprocessor or postprocessor entry fails naming the entry and that it runs a command."""
    text = f"[{table}]\n{key} = [{{ pattern = 'a', replace = 'b' }}, {{ pattern = '.*', replace_command = 'echo ran' }}]\n"
    message = str(_refusal(tmp_path, text))
    assert message.startswith(f"cliff.toml: [{table}] {key} entry 2: replace_command: refused: it makes git-cliff run a command")


def test_replace_command_fails_outside_an_entry_too(tmp_path: Path) -> None:
    """`replace_command` as a table key fails with the same reason."""
    assert "[git] replace_command: refused: it makes git-cliff run a command" in str(_refusal(tmp_path, "[git]\nreplace_command = 'x'\n"))


def test_changelog_output_fails_naming_the_write_outside_the_transition(tmp_path: Path) -> None:
    """`[changelog] output` fails, since git-cliff would write that file itself."""
    message = str(_refusal(tmp_path, '[changelog]\ntrim = true\noutput = "CHANGELOG.md"\n'))
    assert message.startswith("cliff.toml: [changelog] output: refused: git-cliff would write that file itself")


@pytest.mark.parametrize(("text", "expected"), [
    ("[remote.github]\nowner = 'o'\n", "cliff.toml: [remote]: refused: only the [changelog] and [git] tables are accepted"),
    ("trim = true\n", "cliff.toml: top-level key trim: refused: only the [changelog] and [git] tables are accepted"),
    ("[changelog]\nheaders = 'h'\n", "cliff.toml: [changelog] headers: refused: not a key the engine accepts for git-cliff 2.14.2"),
    ("[git]\ncommit_parsers = [{ message = '^a', regex = 'x' }]\n",
     "cliff.toml: [git] commit_parsers entry 1: regex: refused: an entry may hold only body, default_scope, field"),
    ("[git]\nlink_parsers = { pattern = 'a' }\n", "cliff.toml: [git] link_parsers: refused: it must be an array of tables"),
    ("[changelog]\npostprocessors = ['a']\n", "cliff.toml: [changelog] postprocessors: refused: it must be an array of tables"),
])
def test_an_unknown_table_key_or_entry_fails_naming_it(tmp_path: Path, text: str, expected: str) -> None:
    """An unknown table, key or entry key, and an entry list that is no array of tables, fail naming it."""
    assert str(_refusal(tmp_path, text)).startswith(expected)


@pytest.mark.parametrize(("text", "expected"), [
    ("[git]\ntag_pattern = { extra = 'x' }\n",
     "cliff.toml: [git] tag_pattern.extra: refused: not a key the engine accepts for git-cliff 2.14.2; remove it"),
    ("[git.sort_commits]\nreplace_command = 'echo ran'\n",
     "cliff.toml: [git] sort_commits.replace_command: refused: it makes git-cliff run a command"),
    ("[changelog]\nheader = [['a', { b = 1 }]]\n",
     "cliff.toml: [changelog] header.b: refused: not a key the engine accepts for git-cliff 2.14.2"),
    ("[changelog]\nbody = {}\n", "cliff.toml: [changelog] body: refused: it must be a value, not a table; remove the table"),
    ("[git]\ncommit_parsers = [{ message = '^a', group = { replace_command = 'echo ran' } }]\n",
     "cliff.toml: [git] commit_parsers entry 1: group.replace_command: refused: it makes git-cliff run a command"),
    ("[[git.link_parsers]]\npattern = 'a'\nhref = 'b'\n[git.link_parsers.text]\nx = 1\n",
     "cliff.toml: [git] link_parsers entry 1: text.x: refused: not a key the engine accepts for git-cliff 2.14.2"),
])
def test_a_table_nested_in_an_accepted_value_fails_naming_its_dotted_key(tmp_path: Path, text: str, expected: str) -> None:
    """A table at any depth below an accepted key or entry key fails with status 2, `replace_command` with its reason."""
    assert str(_refusal(tmp_path, text)).startswith(expected)


def test_a_file_that_is_not_utf8_toml_fails_naming_it(tmp_path: Path) -> None:
    """Bytes that are not TOML, or not UTF-8, fail naming the file, the latter with the byte."""
    assert str(_refusal(tmp_path, "[git\n")).startswith("cliff.toml: not valid TOML: ")
    (tmp_path / "cliff.toml").write_bytes(b"[git]\n\xff = 1\n")
    with pytest.raises(ChangelogError, match=re.escape("cliff.toml: not UTF-8 at byte 7")):
        select_and_validate(tmp_path, pin=PIN)


def test_a_pin_without_a_recorded_key_set_fails(tmp_path: Path) -> None:
    """A pin without a recorded key set fails with status 2."""
    with pytest.raises(ChangelogError, match=r"no accepted cliff\.toml keys are recorded for git-cliff 9\.9\.9") as caught:
        select_and_validate(tmp_path, pin="9.9.9")
    assert caught.value.exit_code == INVALID


def _first_group(parsers: list[dict[str, object]], message: str) -> object:
    """Play git-cliff's first-match parser choice on a commit message: its group, `skip`, or `None`."""
    for parser in parsers:
        if re.search(cast("str", parser.get("message", "(?!)")), message):
            return "skip" if parser.get("skip") else parser["group"]
    return None


def _default_parsers() -> list[dict[str, object]]:
    """Return the commit parsers of the shipped default."""
    return cast("list[dict[str, object]]", tomllib.loads(DEFAULT_CONFIG.read_text(encoding="utf-8"))["git"]["commit_parsers"])


def test_the_shipped_default_is_dev_workflows_policy_plus_the_build_parser() -> None:
    """Apart from the `build` parser, the default's tables equal dev_workflow's `cliff.toml`."""
    default = tomllib.loads(DEFAULT_CONFIG.read_text(encoding="utf-8"))
    legacy = tomllib.loads((DEFAULT_CONFIG.parents[2] / "dev_workflow" / "cliff.toml").read_text(encoding="utf-8"))
    default["git"]["commit_parsers"] = [parser for parser in _default_parsers() if parser.get("message") != "^build"]
    assert default == legacy


def test_the_shipped_default_adds_build_after_every_other_group_and_skips_wip() -> None:
    """`build` commits land in a `Build` group sorted after every other group; `wip` is skipped."""
    parsers = _default_parsers()
    build = _first_group(parsers, "build: pin the toolchain")
    assert build == "<!-- 99 -->🔨 Build"
    assert re.sub(r"<[^>]*>", "", cast("str", build)).strip() == "🔨 Build"
    others = {parser["group"] for parser in parsers if "group" in parser and parser["group"] != build}
    assert all(cast("str", group) < cast("str", build) for group in others)
    assert _first_group(parsers, "wip: half done") == "skip"
    assert _first_group(parsers, "feat: x") == "<!-- 0 -->🚀 Features"


def test_the_shipped_default_passes(tmp_path: Path) -> None:
    """The shipped default passes the key check of the pin."""
    assert select_and_validate(tmp_path, pin=PIN).source == DEFAULT_NAME


def test_the_private_copy_holds_the_validated_bytes_outside_the_project_and_is_removed(tmp_path: Path) -> None:
    """The copy keeps the validated bytes despite a later edit, lies outside the project and goes after the pass."""
    root = _project(tmp_path / "project", {"cliff.toml": "[git]\n"})
    config = select_and_validate(root, pin=PIN)
    with private_copy(config) as copy:
        (root / "cliff.toml").write_bytes(b"[git]\nlimit_commits = 1\n")
        assert copy.read_bytes() == b"[git]\n"
        assert not copy.is_relative_to(root)
    assert not copy.parent.exists()


def test_the_private_copy_is_removed_on_failure_too(tmp_path: Path) -> None:
    """The copy is removed when the pass fails."""
    config = select_and_validate(tmp_path, pin=PIN)
    copies: list[Path] = []
    message = "render failed"

    def failing_pass() -> None:
        with private_copy(config) as copy:
            copies.append(copy)
            raise RuntimeError(message)

    with pytest.raises(RuntimeError, match=message):
        failing_pass()
    assert not copies[0].parent.exists()


# eof
