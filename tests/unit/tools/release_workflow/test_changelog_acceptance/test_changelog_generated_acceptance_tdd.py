"""Generated-mode acceptance rows (AC1, AC2, AC6) through `cli.main`.

Step 13 of v0.14.0 changelog-management (design "Acceptance cases for the
changelog-management design"; plan acceptance ownership map; plan decision
Q08). Each case writes a generated project in the sandbox's repository `A`,
`version.txt` at `0.0.25-SNAPSHOT` with tags `v0.0.23` and `v0.0.24` on `c4`
and `c5` and HEAD on `c6` unless stated, and runs `changelog` through the
shipped handler over the fake starter, whose default run lists one feature.
The design's rows name llm-shared versions; the cases keep their shapes on
these versions:

- Refresh: a second run prints `unchanged` with the notes once; a
  hash-bearing unreleased heading is rebuilt; a release version without its
  tag keeps the unreleased form; the tag on HEAD renders and writes nothing;
  an old version's unreleased section is dropped and named.
- Ranges: a snapshot marker below or on HEAD and an unvalidated engine
  release never bound the range, the latter with the selector's warning;
  project tag keys are neutralized on git-cliff's command line.
- Refusals with status 2 and nothing written, each named: a released
  version behind HEAD, a version reserved elsewhere, the closed
  `cliff.toml` keys, a duplicated release, a heading outside the forms, a
  header that differs, a fence the notes or the root leave open, a
  released-form target heading, a revision while a repartition is pending.
- git-cliff's configuration: the shipped default renders; discovered files
  git-cliff would read are named as not read; one provisioning and one
  render when nothing changes between the passes.
- Provisioning (AC6): a failed provisioning is status 2 and leaves no rules
  file, on an ordinary run, on a rerun on the tagged HEAD and on a pure
  repartition; once available, those runs write only the rules file or the
  converted one.
- Between the passes, the ordering keys and the frozen llm-shared inputs: a
  renamed group stops the write and a comment keeps the confirmation; Step
  12's recorded outputs replayed through the command (plan decision Q08).
  Since code review round 1, each of the four recorded orderings
  (`topo_order = false` or `true`, `topo_order_commits`, `sort_commits =
  "newest"`) writes exactly its recorded list, in order, every entry kept.

The revision and first-render rows live in
`test_changelog_history_acceptance_tdd.py`, split out by the plan's split
guidance when this file passed 550 lines.
"""

from __future__ import annotations

import json
import re
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.changelog_cliff_fake import (
    FakeStarter,
    Run,
    output,
)
from tests.unit.tools.release_workflow.changelog_command_support import (
    HOME,
    Commands,
    tree,
)
from tests.unit.tools.release_workflow.changelog_history_support import (
    UNVALIDATED,
    Tag,
    annotated,
    message,
)
from tests.unit.tools.release_workflow.changelog_parity_support import (
    RECORDED,
    load_index,
    stored,
)
from tests.unit.tools.release_workflow.changelog_support import (
    HASH,
    HEADER,
    RELEASES,
    PlanningProject,
    archive_ini,
    archive_range,
    archive_text,
    released,
    released_sections,
    root_text,
    unreleased,
)
from tests.unit.tools.release_workflow.changelog_transition_support import (
    NOTES,
    RELEASED,
    RULES,
    STANDARD,
    TARGET,
    files,
    linked_project,
)
from tests.unit.tools.release_workflow.managed_transition_support import (
    Recorder,
    write_plainly,
)
from tools.release_workflow.changelog.cliff_config import DEFAULT_CONFIG, PROJECT_NAME
from tools.release_workflow.changelog.inputs import HEADER_FILE, STARTER
from tools.release_workflow.changelog.legacy_rules import LEGACY_FILE
from tools.release_workflow.changelog.placement import ROOT
from tools.release_workflow.changelog.rules import RULES_FILE
from tools.release_workflow.git import TaggerDate, TagRecord
from tools.release_workflow.git_cliff.messages import ProvisioningError, Stage

if TYPE_CHECKING:
    from collections.abc import Callable

    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow.git_cliff.invocation import GitCliffInvocation

_INVALID = 2
_EXECUTION = 1
_TWO_RENDERS = 2
_LINES = "19:22"
_FEATURES = '"<!-- 0 -->🚀 Features"'.encode()
_HASHED = re.compile(r"^(## \[[^\]\n]+ unreleased\] .*) - [0-9a-f]{40}$", re.MULTILINE)
_ON_HEAD = (*RELEASES, annotated("v0.0.25", "c6", message("Next Steps"), "2026-11-14T09:30"))
_TAGGED = PlanningProject(files(*released_sections(["0.0.25", "0.0.24", "0.0.23"])), version="0.0.25", declared=_ON_HEAD,
                          raw=RULES)
_PENDING = "[changelog]\nrecent-from = 0.0.24\n" + archive_ini("0.0.20", "0.0.23")
_OLD = archive_range("0.0.20", "0.0.24")


def _commands(sandbox: GitSandbox, lock_facts: LockFacts, project: PlanningProject, *,
              starter: FakeStarter | None = None) -> Commands:
    """Write the project and bind the case's seams."""
    commands = Commands(sandbox, lock_facts, starter=FakeStarter() if starter is None else starter)
    commands.write(project)
    return commands


def _with_cliff(project: PlanningProject, cliff: str) -> PlanningProject:
    """Add a project `cliff.toml` to the project's raw files."""
    return replace(project, raw={**project.raw, PROJECT_NAME: cliff.encode()})


def test_uc_twice_prints_unchanged_with_the_notes_once(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: `uc` twice on unchanged inputs: the second run prints `unchanged`; the notes appear once."""
    commands = _commands(git_sandbox, lock_facts, STANDARD)
    assert commands.run("changelog").status == 0
    assert commands.run("changelog").out == "unchanged\n"
    assert (commands.root / ROOT).read_text(encoding="utf-8").count(NOTES.strip()) == 1


def test_a_hash_bearing_heading_is_rebuilt(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: the root holds the target's heading with a hash: replaced by the heading without it."""
    commands = _commands(git_sandbox, lock_facts, replace(STANDARD, files=files(unreleased(TARGET, commit=HASH), *RELEASED)))
    assert commands.run("changelog").status == 0
    root = (commands.root / ROOT).read_text(encoding="utf-8")
    assert (HASH in root, f"## [v{TARGET} unreleased] Next Steps\n" in root) == (False, True)


def test_a_release_version_without_its_tag_keeps_the_unreleased_form(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: `version.txt` holds `0.0.25` and no tag names it: heading `## [v0.0.25 unreleased] Next Steps`."""
    commands = _commands(git_sandbox, lock_facts, replace(STANDARD, version="0.0.25"))
    assert commands.run("changelog").status == 0
    assert "## [v0.0.25 unreleased] Next Steps\n" in (commands.root / ROOT).read_text(encoding="utf-8")


def test_the_tag_on_head_renders_and_writes_nothing(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: the tag on HEAD is the `version.txt` release, files agree, rules file present: `unchanged`, no render."""
    commands = _commands(git_sandbox, lock_facts, _TAGGED)
    before = tree(commands.root)
    assert (commands.run("changelog").out, commands.starter.requests, tree(commands.root)) == ("unchanged\n", [], before)


def test_an_old_versions_unreleased_section_is_dropped_and_named(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: the root holds the unreleased section of `0.0.25` while the target is `0.0.26-SNAPSHOT`: dropped, named."""
    commands = _commands(git_sandbox, lock_facts, replace(STANDARD, version="0.0.26-SNAPSHOT"))
    run = commands.run("changelog")
    assert run.status == 0
    assert "the unreleased section of v0.0.25 is dropped" in run.err
    root = (commands.root / ROOT).read_text(encoding="utf-8")
    assert ("v0.0.25-SNAPSHOT unreleased" in root, "## [v0.0.26-SNAPSHOT unreleased]" in root) == (False, True)


@pytest.mark.parametrize(("declared", "length", "expected"), [
    ((Tag("v0.0.24", "c1"), Tag("v0.0.25-SNAPSHOT", "c2")), 3, "range=v0.0.24..HEAD commits=2"),
    ((Tag("v0.0.24", "c1"), Tag("v0.0.25-SNAPSHOT", "c2")), 2, "range=v0.0.24..HEAD commits=1"),
], ids=["marker-below-head", "marker-on-head"])
def test_a_snapshot_marker_never_bounds_the_range(git_sandbox: GitSandbox, lock_facts: LockFacts,
                                                  declared: tuple[Tag, ...], length: int, expected: str) -> None:
    """Rows: a marker below HEAD or on HEAD: the range runs from the release before it; no marker section."""
    project = PlanningProject(files(unreleased(TARGET), released("0.0.24")), declared=declared, length=length, raw=RULES)
    commands = _commands(git_sandbox, lock_facts, project)
    run = commands.run("changelog")
    assert (run.status, run.out.splitlines()[-1]) == (0, f"rendered {TARGET} {expected}")
    root = (commands.root / ROOT).read_text(encoding="utf-8")
    assert root.count("## [") == 2  # noqa: PLR2004 - the target's section and v0.0.24's, no marker section
    assert f"## [v{TARGET} unreleased] Next Steps\n" in root


def test_an_unvalidated_engine_release_never_bounds_the_range(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: an unvalidated engine `v0.0.24` between `v0.0.23` and HEAD: range from `v0.0.23`, no `v0.0.24` section, warned."""
    declared = (Tag("v0.0.23", "c1"), Tag("v0.0.24", "c2", UNVALIDATED))
    project = PlanningProject(files(unreleased(TARGET), released("0.0.23")), declared=declared, length=3, raw=RULES)
    commands = _commands(git_sandbox, lock_facts, project)
    run = commands.run("changelog")
    assert (run.status, run.out.splitlines()[-1]) == (0, f"rendered {TARGET} range=v0.0.23..HEAD commits=2")
    assert "v0.0.24" in run.err
    assert "[v0.0.24]" not in (commands.root / ROOT).read_text(encoding="utf-8")


def test_project_tag_keys_are_neutralized_on_the_command_line(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: `tag_pattern`, `skip_tags`, `ignore_tags` and `count_tags` set: git-cliff renders the selector's range only."""
    cliff = ('[git]\ntag_pattern = "v[0-9]*"\nskip_tags = "beta"\nignore_tags = "rc"\ncount_tags = "v.*"\n'
             '[changelog]\nbody = "{% for commit in commits %}- {{ commit.message }}\\n{% endfor %}"\n')
    commands = _commands(git_sandbox, lock_facts, _with_cliff(STANDARD, cliff))
    assert commands.run("changelog").status == 0
    (request,) = commands.starter.requests
    arguments = list(request.arguments)
    assert arguments[-2:] == ["--", "c5..c6"]
    for option in ("--tag-pattern", "--skip-tags", "--ignore-tags", "--count-tags"):
        assert arguments[arguments.index(option) + 1] == "^$"


@pytest.mark.parametrize(("project", "fragments"), [
    (replace(STANDARD, version="0.0.24", files=files(*RELEASED)), ("v0.0.24", "uver")),
    (_with_cliff(STANDARD, "[git]\nlimit_commits = 3\n"), (PROJECT_NAME, "limit_commits")),
    (_with_cliff(STANDARD, '[git]\ninclude_paths = ["docs/**"]\n'), (PROJECT_NAME, "include_paths")),
    (_with_cliff(STANDARD, '[git]\ncommit_preprocessors = [{ pattern = "a", replace_command = "sed" }]\n'),
     (PROJECT_NAME, "replace_command")),
    (_with_cliff(STANDARD, '[changelog]\noutput = "CHANGELOG.md"\n'), (PROJECT_NAME, "output")),
    (replace(STANDARD, files=files(unreleased(TARGET), released("0.0.24").replace(
        "## [v0.0.24] - 2026-11-12", "## [v0.0.24] notes"), released("0.0.23"))), (f"{ROOT}:", "[v0.0.24] notes")),
    (replace(STANDARD, files={HEADER_FILE: HEADER, ROOT: root_text([unreleased(TARGET), *RELEASED], header="# Other\n")}),
     (f"{ROOT}:1", "changelog-header.md")),
    (replace(STANDARD, notes="\n```text\nopen fence\n"), ("version.txt",)),
    (replace(STANDARD, files=files(unreleased(TARGET), *RELEASED, "```text\nopen\n")), (f"{ROOT}:", "fence")),
    (replace(STANDARD, version="0.0.25", files=files(released("0.0.25"), *RELEASED)), (f"{ROOT}:", "v0.0.25")),
], ids=["released-behind-head", "limit-commits", "include-paths", "replace-command", "output-key",
        "bad-heading", "header-differs", "notes-open-fence", "root-open-fence", "released-form-target"])
def test_refusals_are_status_2_and_write_nothing(git_sandbox: GitSandbox, lock_facts: LockFacts, project: PlanningProject,
                                                 fragments: tuple[str, ...]) -> None:
    """Rows: each refusal fails with status 2 naming its cause, nothing on stdout and no file changed."""
    commands = _commands(git_sandbox, lock_facts, project)
    before = tree(commands.root)
    run = commands.run("changelog")
    assert (run.status, run.out) == (_INVALID, "")
    for fragment in fragments:
        assert fragment in run.err
    assert tree(commands.root) == before


def test_a_version_reserved_on_another_branch_fails(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: `0.0.25-SNAPSHOT` while `v0.0.25` sits on a branch HEAD does not reach: status 2 naming the tag and its state."""
    commands = _commands(git_sandbox, lock_facts, STANDARD)
    history = git_sandbox.verified_git.facts.history
    history.commit("s1", "c5")
    history.tag("v0.0.25", "s1", "Notes\n")
    before = tree(commands.root)
    run = commands.run("changelog")
    assert (run.status, run.out, tree(commands.root)) == (_INVALID, "", before)
    assert ("v0.0.25" in run.err, "HEAD does not reach" in run.err) == (True, True)


def test_a_released_form_target_heading_fails_during_a_revision(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: the same released-form heading for the untagged target during `changelog v0.0.24`: status 2."""
    project = replace(STANDARD, version="0.0.25", files=files(released("0.0.25"), *RELEASED))
    run = _commands(git_sandbox, lock_facts, project).run("changelog", "v0.0.24")
    assert (run.status, run.out) == (_INVALID, "")


def test_a_revision_while_a_repartition_is_pending_fails(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: `changelog v0.0.24` while a repartition is pending: status 2 asking for an ordinary run first."""
    project = replace(STANDARD, release_ini=_PENDING)
    run = _commands(git_sandbox, lock_facts, project).run("changelog", "v0.0.24", "--commit-list-lines", _LINES)
    assert (run.status, run.out) == (_INVALID, "")
    assert "a repartition is pending" in run.err


def test_a_duplicated_release_names_both_places(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: `## [v0.0.24]` in the root and in an archive: status 2 naming both; both kept."""
    ini = "[changelog]\nrecent-from = 0.0.25\n" + archive_ini("0.0.20", "0.0.24")
    project = replace(STANDARD, release_ini=ini, files={HEADER_FILE: HEADER, ROOT: root_text([unreleased(TARGET), *RELEASED], [_OLD]),
                                                         _OLD.file: archive_text(_OLD, RELEASED)})
    commands = _commands(git_sandbox, lock_facts, project)
    before = tree(commands.root)
    run = commands.run("changelog")
    assert (run.status, ROOT in run.err, _OLD.file in run.err) == (_INVALID, True, True)
    assert tree(commands.root) == before


def test_the_shipped_default_configuration_renders(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: no project `cliff.toml`: the shipped default passes the key check and is what git-cliff reads."""
    commands = _commands(git_sandbox, lock_facts, STANDARD)
    assert commands.run("changelog").status == 0
    assert commands.starter.configs == [DEFAULT_CONFIG.read_bytes()]


def test_files_git_cliff_would_discover_are_named_as_not_read(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Rows: `.cliff.toml`, `.config/cliff.toml`, `pyproject.toml` and `Cargo.toml` tables named; a plain pyproject not."""
    raw = {".cliff.toml": b"[git]\n", ".config/cliff.toml": b"[git]\n", "pyproject.toml": b"[tool.git-cliff.git]\n",
           "Cargo.toml": b"[package.metadata.git-cliff.git]\n"}
    commands = _commands(git_sandbox, lock_facts, _with_cliff(replace(STANDARD, raw={**RULES, **raw}), "[git]\n"))
    run = commands.run("changelog")
    assert run.status == 0
    for name in raw:
        assert f"{name} is not read" in run.err


def test_a_pyproject_without_a_git_cliff_table_gives_no_notice(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: `pyproject.toml` with no git-cliff table: no notice."""
    project = replace(STANDARD, raw={**RULES, "pyproject.toml": b"[project]\nname = 'demo'\n"})
    run = _commands(git_sandbox, lock_facts, project).run("changelog")
    assert (run.status, run.err) == (0, "")


def test_unchanged_inputs_provision_once_and_render_once(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: an ordinary refresh with unchanged inputs between the passes: one provisioning, one git-cliff run."""
    commands = _commands(git_sandbox, lock_facts, STANDARD)
    assert commands.run("changelog").status == 0
    assert (commands.starter.provisions, len(commands.starter.requests)) == (1, 1)


def _unavailable() -> GitCliffInvocation:
    """Fail as a provisioning whose download fails does."""
    raise ProvisioningError(Stage.DOWNLOAD, version="2.14.2", path=Path("git-cliffs/2.14.2"), detail="network unreachable")


class _Unavailable(FakeStarter):
    """A starter whose provisioning fails."""

    def __call__(self) -> GitCliffInvocation:
        """Fail every provisioning."""
        return _unavailable()


_REPARTITION = PlanningProject({HEADER_FILE: HEADER, ROOT: root_text([unreleased(TARGET), *RELEASED], [_OLD])}, notes=NOTES,
                               raw={LEGACY_FILE: b"v1\\.2 => version 1.2\n"})


@pytest.mark.parametrize("project", [replace(STANDARD, raw={}), replace(_TAGGED, raw={}), _REPARTITION],
                         ids=["ordinary", "tagged-head", "pure-repartition"])
def test_a_failed_provisioning_leaves_no_rules_file(git_sandbox: GitSandbox, lock_facts: LockFacts,
                                                    project: PlanningProject) -> None:
    """Rows (AC6): git-cliff unavailable: status 2 with the provisioning diagnostic; no rules file, nothing written."""
    commands = _commands(git_sandbox, lock_facts, project, starter=_Unavailable())
    before = tree(commands.root)
    run = commands.run("changelog")
    assert (run.status, run.out) == (_INVALID, "")
    assert "git-cliff 2.14.2 unavailable" in run.err
    assert (tree(commands.root), (commands.root / RULES_FILE).exists()) == (before, False)


def test_the_tagged_head_creates_the_starter_once_available(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row (AC6): tag on HEAD, no rules file, git-cliff available: one provisioning, no render, the starter created."""
    commands = _commands(git_sandbox, lock_facts, replace(_TAGGED, raw={}))
    run = commands.run("changelog")
    assert (run.status, run.out) == (0, f"created {RULES_FILE}\n")
    assert (commands.starter.provisions, commands.starter.requests) == (1, [])
    assert (commands.root / RULES_FILE).read_bytes() == STARTER.read_bytes()


def test_a_pure_repartition_converts_the_legacy_rules_once_available(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row (AC6): a pure repartition with `.changelog.fixes`: no render; the converted rules join its write set."""
    commands = Commands(git_sandbox, lock_facts, confirm=lambda _preview: True)
    commands.write(_REPARTITION)
    run = commands.run("changelog", console=True)
    assert run.status == 0
    assert f"created {RULES_FILE}" in run.out.splitlines()
    assert b"pattern = 'v1\\.2'" in (commands.root / RULES_FILE).read_bytes()


def _edited_between_passes(commands: Commands, edit: Callable[[bytes], bytes]) -> FakeStarter:
    """A starter whose first child, after validation, finds the project `cliff.toml` edited once."""
    target = commands.root / PROJECT_NAME
    done: list[bool] = []

    def before() -> None:
        if not done:
            target.write_bytes(edit(target.read_bytes()))
            done.append(True)

    return FakeStarter(runs=[Run(output("### Features", "- one")), Run(output("### New Features", "- one"))], before_child=before)


def _previewed(sandbox: GitSandbox, lock_facts: LockFacts) -> Commands:
    """A repartition writing the root alone, with its own copy of the default `cliff.toml`, previewed once."""
    commands = _commands(sandbox, lock_facts, linked_project())
    (commands.root / PROJECT_NAME).write_bytes(DEFAULT_CONFIG.read_bytes())
    assert commands.run("changelog").status == _EXECUTION
    return commands


def test_a_renamed_group_between_the_passes_stops_the_write(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: `cliff.toml` renames a group after validation, before git-cliff starts: the locked pass differs, status 1."""
    commands = _previewed(git_sandbox, lock_facts)
    before = (commands.root / ROOT).read_bytes()
    commands = replace(commands, starter=_edited_between_passes(commands, lambda text: text.replace(
        _FEATURES, '"<!-- 0 -->🚀 New Features"'.encode(), 1)))
    run = commands.run("changelog", "--accept")
    assert (run.status, run.out.startswith("preview: confirmation needed\n")) == (_EXECUTION, True)
    assert (commands.root / ROOT).read_bytes() == before


def test_a_comment_between_the_passes_keeps_the_confirmation(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: a comment added to `cliff.toml` between the passes: both render, the plan still matches, it is written."""
    commands = _previewed(git_sandbox, lock_facts)
    starter = _edited_between_passes(commands, lambda text: text + b"# a comment added between the passes\n")
    commands = replace(commands, starter=replace(starter, runs=[]))
    run = commands.run("changelog", "--accept")
    assert (run.status, run.out.splitlines()[0]) == (0, f"replaced {ROOT}")
    assert len(commands.starter.requests) == _TWO_RENDERS


def _tagger(recorded: list[int]) -> TaggerDate:
    """Rebuild a recorded tagger date from its epoch seconds and offset minutes."""
    epoch, minutes = recorded
    return TaggerDate(datetime.fromtimestamp(epoch, tz=UTC), timedelta(minutes=minutes))


def _recorded(relative: str) -> bytes:
    """Read one file of Step 12's recording."""
    return (RECORDED / relative).read_bytes()


# Step 12's recording is read once, when the module loads, as its replay tests read it.
_INDEX = load_index()
_HEAD_RUNS = {run["ordering"]: run for run in _INDEX["membership"]["runs"] if run["range"] == "head"}
_CASE = next(case for case in _INDEX["cases"] if case["name"] == "llm-shared")
_FROZEN_INPUTS = {path: _recorded(f"{_CASE['name']}/input/{stored(path)}") for path in _CASE["inputs"]}
_FROZEN_RENDERS = tuple(_recorded(render["output"]) for render in _CASE["renders"])
_OBSERVED = json.loads(_recorded(_CASE["git"]))
_FROZEN_GRAPH = tuple((commit, tuple(parents)) for commit, *parents in (line.split() for line in reversed(_OBSERVED["graph"])))
_FROZEN_TAGS = tuple(TagRecord(tag["name"], tag["type"], tag["commit"], tag["annotation"],
                               None if tag["tagger"] is None else _tagger(tag["tagger"]), tag["object"])
                     for tag in _OBSERVED["tags"])
_LEGACY = _recorded(_CASE["legacy"]).decode()
_ENGINE = _recorded(_CASE["engine"])


def _written_list(root: Path) -> list[str]:
    """Return every line of the target section after its group heading, up to the next released section."""
    target = (root / ROOT).read_text(encoding="utf-8").split("\n## [v0.0.24]", 1)[0]
    return target.split("\n### Features (v0.0.25)\n", 1)[1].strip("\n").split("\n")


@pytest.mark.parametrize("ordering", ["default", "topo_order", "topo_order_commits", "sort_commits"])
def test_ordering_keys_keep_commits(git_sandbox: GitSandbox, lock_facts: LockFacts, ordering: str) -> None:
    """Row: `topo_order = false` or `true`, `topo_order_commits`, `sort_commits = "newest"`: the recorded list, as rendered.

    The whole written list is compared with the recording, in its order and with its multiplicity; the `newest`
    recording runs in the reverse of the default's order, so a writer that restored the default order would fail.
    """
    recorded = _recorded(_HEAD_RUNS[ordering]["output"]).decode().splitlines()
    default = _recorded(_HEAD_RUNS["default"]["output"]).decode().splitlines()
    cliff = _recorded(_HEAD_RUNS[ordering]["configuration"]).decode()
    starter = FakeStarter(default=Run(output("### Features", *recorded)))
    commands = _commands(git_sandbox, lock_facts, _with_cliff(STANDARD, cliff), starter=starter)
    assert commands.run("changelog").status == 0
    assert commands.starter.configs == [cliff.encode()]
    assert _written_list(commands.root) == recorded
    assert ordering != "sort_commits" or recorded == default[::-1]


def test_frozen_inputs_root_only(git_sandbox: GitSandbox, lock_facts: LockFacts) -> None:
    """Row: llm-shared's frozen inputs over the recorded git-cliff output: legacy's root with its hash-free heading."""
    commands = _commands(git_sandbox, lock_facts, PlanningProject({}, declared=(), raw=_FROZEN_INPUTS),
                         starter=FakeStarter([Run(rendered) for rendered in _FROZEN_RENDERS]))
    commands.recorder = Recorder(commands.root / HOME, writer=write_plainly)
    history = git_sandbox.verified_git.facts.history
    history.parents = dict(_FROZEN_GRAPH)
    history.tags = list(_FROZEN_TAGS)
    history.head = history.main = _OBSERVED["head"]
    run = commands.run("changelog")
    assert run.status == 0
    written = (commands.root / ROOT).read_bytes()
    assert written == _ENGINE
    assert written.decode() == _HASHED.sub(r"\1", _LEGACY)

# eof
