"""The generated plan, its digest listing and its preview, from one read of a project's inputs.

Step 10 of v0.14.0 changelog-management (design "Target flow of the
changelog commands", "Commands, operation tokens and options", "Explicit
revision of a released section" and "Pending repartition, preview and
acceptance"; requirement Q11 and Q19). Each project is written under
`tmp_path` by `changelog_support.planning_context`: `version.txt` holds
`0.0.25-SNAPSHOT` and one line of notes unless stated, `v0.0.23` and
`v0.0.24` are tagged on `c4` and `c5` with HEAD on `c6`, the root holds the
target's unreleased section and both releases, and the rules file is
present unless stated. Planning runs over the fake git-cliff starter, whose
default run lists `### Features` and `- one`:

- An ordinary refresh: two plans of unchanged files are equal with the same
  digest, the notes once and one render on the preflight's invocation; a
  hash-bearing unreleased heading is replaced; an identical section plans
  nothing; another version's unreleased section is dropped and named.
- A first render creates the root, the starter rules file and the record of
  the baselines, needing no confirmation, even beside an archive that
  exists; the listing has one tab-separated line per path in byte order,
  `absent` where a side is missing.
- The automatic `init` converts `.changelog.fixes` or takes the starter and
  joins the write set, with its preview row.
- On the tagged HEAD (case 1) a rerun plans nothing but a missing rules file,
  and a stale unreleased section beside the release fails.
- The real request of a non-interactive split gives the design's preview
  bytes, a deletion line with `absent`, and a record of its digest that
  decodes back; neither module imports a lock or write module.
- A token naming a release revises its commit list only, the `version.txt`
  version tagged on HEAD included, every other byte kept, with its line
  differences after the rows and no digest; once written, the same revision
  plans nothing. The version being prepared plans an ordinary refresh.
- Step 11: a release date (item 5's request) gives the target's section the
  released heading with that date, and the record its baseline.
- Round 1 of the code review: a revision keeps every byte around its region,
  editorial text after the list, a space-only line, extra blank lines and an
  unterminated last line included; a release only an unowned file holds is
  named with that file, its line and the remedy; merging two archives the
  engine wrote deletes both and keeps an unrelated record entry.
- Round 2: that only-copy failure comes before any render without a root
  too, where a first render would otherwise recreate the release; an
  unowned copy of a held release still asks to delete one copy, and an
  unowned file holding no release is kept with a notice.
- Refusals with status 2: curated mode, a case the mode refuses, a missing
  header, a version that is neither, a region without a revision, a
  revision without a root, beside another unreleased section or while a
  repartition is pending.
"""

from __future__ import annotations

import ast
import hashlib
import re
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.changelog_cliff_fake import FakeStarter
from tests.unit.tools.release_workflow.changelog_history_support import (
    annotated,
    message,
)
from tests.unit.tools.release_workflow.changelog_support import (
    HASH,
    HEADER,
    RELEASES,
    PlanningProject,
    archive_ini,
    archive_range,
    archive_text,
    planning_context,
    planning_inputs,
    planning_renderer,
    released,
    released_sections,
    root_text,
    unreleased,
)
from tools.release_workflow.changelog import inputs, planning
from tools.release_workflow.changelog.inputs import HEADER_FILE, STARTER, read_inputs
from tools.release_workflow.changelog.legacy_rules import LEGACY_FILE, convert
from tools.release_workflow.changelog.placement import ROOT
from tools.release_workflow.changelog.planning import (
    ChangelogPlan,
    ChangelogRequest,
    PlannedWrite,
    WriteAction,
    plan_digest,
    plan_generated,
    plan_listing,
    preview_text,
)
from tools.release_workflow.changelog.preview_record import (
    PreviewRecord,
    decode_record,
    encode_record,
)
from tools.release_workflow.changelog.provenance import (
    RECORD,
    ArchiveEntry,
    ProvenanceRecord,
    encode,
    normalized_sha256,
    read_record,
)
from tools.release_workflow.changelog.revision import line_differences
from tools.release_workflow.changelog.rules import RULES_FILE
from tools.release_workflow.changelog.text import ChangelogError, split_lines
from tools.release_workflow.sources.model import VersionToken

if TYPE_CHECKING:
    from types import ModuleType

    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow.changelog.inputs import ChangelogInputs

_INVALID = 2
_TARGET = "0.0.25-SNAPSHOT"
_NOTES = "\nPlanning notes stay once.\n"
_RELEASED = released_sections(["0.0.24", "0.0.23"])
_RULES = {RULES_FILE: STARTER.read_bytes()}
_REGION = (19, 22)
_V24 = VersionToken.parse("0.0.24")
_OLD = archive_range("0.0.20", "0.0.24")
_UNOWNED = archive_range("0.0.20", "0.0.23")
_SPLIT = "[changelog]\nrecent-from = 0.0.25\n" + archive_ini("0.0.20", "0.0.23") + archive_ini("0.0.24", "0.0.24")
_PENDING = "[changelog]\nrecent-from = 0.0.24\n" + archive_ini("0.0.20", "0.0.23")
_ON_HEAD = (*RELEASES, annotated("v0.0.25", "c6", message("Next Steps"), "2026-11-14T09:30"))
_FORBIDDEN = re.compile(r"transition|operation_lock|managed_files|managed_evidence")
_SPLIT_PREVIEW = (
    "preview: confirmation needed\n"
    "replace  CHANGELOG.md                         link block: 1 link, now 2\n"
    "create   docs/CHANGELOG.v0.0.20-v0.0.23.md    v0.0.23, 1 section\n"
    "create   docs/CHANGELOG.v0.0.24-v0.0.24.md    v0.0.24, 1 section\n"
    "delete   docs/CHANGELOG.v0.0.20-v0.0.24.md    every section moved\n"
    "replace  docs/CHANGELOG.provenance.json       the provenance record of the archives and commit lists the engine wrote\n"
    "end of preview\n"
)


def _files(*sections: str) -> dict[str, str]:
    """Return the header and a root holding the sections, without links."""
    return {HEADER_FILE: HEADER, ROOT: root_text(sections)}


_STANDARD = PlanningProject(_files(unreleased(_TARGET), *_RELEASED), notes=_NOTES, raw=_RULES)
_EDITED = "Notes.\n\n### Features\n\n- feat: old\n\nEditorial after the list.\n \n\n"
_UNTERMINATED = root_text([unreleased(_TARGET), released("0.0.24"),
                           released("0.0.23", body="Notes.\n\n### Features\n\n- feat: old\n\nTrailing note")]).removesuffix("\n")


def _plan(sandbox: GitSandbox, root: Path, project: PlanningProject,
          request: ChangelogRequest | None = None) -> tuple[ChangelogPlan, FakeStarter]:
    """Write the project, read its inputs and plan them over a fresh fake starter."""
    starter = FakeStarter()
    plan = plan_generated(planning_inputs(sandbox, root, project), request or ChangelogRequest(),
                          planning_renderer(root, starter))
    return plan, starter


def _again(read: ChangelogInputs, root: Path, request: ChangelogRequest | None = None) -> ChangelogPlan:
    """Plan inputs read once more over a fresh fake starter."""
    return plan_generated(read, request or ChangelogRequest(), planning_renderer(root, FakeStarter()))


def _write(plan: ChangelogPlan, path: str) -> PlannedWrite:
    """Return the planned write of one path."""
    return next(write for write in plan.writes if write.path == path)


def _new(plan: ChangelogPlan, path: str) -> bytes:
    """Return the new bytes the plan writes at one path."""
    content = _write(plan, path).new
    assert content is not None
    return content


def _with_unowned(sections: list[str], version: str) -> dict[str, str]:
    """Return the header, a root holding the sections (none without them) and an unowned archive holding `version`."""
    files = _files(*sections) if sections else {HEADER_FILE: HEADER}
    return {**files, _UNOWNED.file: archive_text(_UNOWNED, [released(version)])}


def _column(plan: ChangelogPlan, index: int) -> list[str]:
    """Return one tab-separated column of the plan's listing, line by line."""
    return [line.split("\t")[index] for line in plan_listing(plan).splitlines()]


def _removed(differences: tuple[str, ...]) -> list[int]:
    """Return the numbers of the removed lines, from their `- line N: text` form."""
    return [int(line.split()[2].rstrip(":")) for line in differences if line.startswith("- ")]


def _apply(plan: ChangelogPlan, root: Path) -> None:
    """Write the plan's new bytes, as Step 11 will, so a later read sees them."""
    for write in plan.writes:
        assert write.new is not None
        (root / write.path).parent.mkdir(parents=True, exist_ok=True)
        (root / write.path).write_bytes(write.new)


def _failure(sandbox: GitSandbox, root: Path, project: PlanningProject, request: ChangelogRequest | None = None) -> str:
    """Plan a project that must fail with status 2, and return the message."""
    with pytest.raises(ChangelogError) as caught:
        _plan(sandbox, root, project, request)
    assert caught.value.exit_code == _INVALID
    return str(caught.value)


def _split_project() -> PlanningProject:
    """Split the declared `0.0.20-0.0.24` archive the engine wrote into `0.0.20-0.0.23` and `0.0.24-0.0.24`."""
    archive = archive_text(_OLD, _RELEASED)
    record = encode(ProvenanceRecord((ArchiveEntry(_OLD.file, normalized_sha256(archive.encode())),), ()))
    files = {HEADER_FILE: HEADER, ROOT: root_text([unreleased(_TARGET)], [_OLD]), _OLD.file: archive}
    return PlanningProject(files, _SPLIT, notes=_NOTES, raw={**_RULES, RECORD: record})


def _imports(module: ModuleType) -> list[str]:
    """Return every module name a source file imports, read with `ast` rather than from `sys.modules`."""
    tree = ast.parse(Path(module.__file__ or "").read_text(encoding="utf-8"))
    names = [node.module or "" for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)]
    names.extend(alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names)
    return names


def test_two_runs_give_the_same_plan_and_digest_with_the_notes_once(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """Two plans of unchanged files are equal: the target rendered once each, on the preflight's invocation."""
    context = planning_context(git_sandbox, tmp_path, _STANDARD)
    starter = FakeStarter()
    first = plan_generated(read_inputs(context, fresh_settings=False), ChangelogRequest(), planning_renderer(tmp_path, starter))
    second = plan_generated(read_inputs(context, fresh_settings=True), ChangelogRequest(), planning_renderer(tmp_path, starter))
    assert first == second
    assert plan_digest(first) == plan_digest(second)
    assert [write.path for write in first.writes] == [ROOT]
    assert _new(first, ROOT).count(b"Planning notes stay once.") == 1
    assert [rendered.version for rendered in first.renders] == [VersionToken.parse(_TARGET)]
    assert (len(starter.requests), starter.provisions) == (2, 0)
    assert (first.created, first.revised, first.moved, first.dropped, first.notices) == ((), (), (), (), ())
    assert not first.needs_confirmation
    assert first.preview == ("replace  CHANGELOG.md    unreleased section of v0.0.25-SNAPSHOT rebuilt",)


def test_a_hash_bearing_unreleased_heading_is_replaced(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """An earlier unreleased heading of the target that carries a hash gives way to the rebuilt one."""
    project = replace(_STANDARD, files=_files(unreleased(_TARGET, commit=HASH), *_RELEASED))
    plan, _starter = _plan(git_sandbox, tmp_path, project)
    root = _new(plan, ROOT)
    assert HASH.encode() not in root
    assert b"## [v0.0.25-SNAPSHOT unreleased] Next Steps\n" in root
    assert not plan.needs_confirmation


def test_an_identical_target_section_plans_nothing(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """Once the rebuilt root is written, the same refresh renders again and plans no write."""
    context = planning_context(git_sandbox, tmp_path, _STANDARD)
    _apply(_again(read_inputs(context, fresh_settings=False), tmp_path), tmp_path)
    plan = _again(read_inputs(context, fresh_settings=False), tmp_path)
    assert (plan.writes, plan.preview, len(plan.renders)) == ((), (), 1)


def test_another_versions_unreleased_section_is_dropped_and_named(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """The root's unreleased section of `0.0.25`, left by an earlier version.txt, is dropped and named."""
    project = replace(_STANDARD, version="0.0.26-SNAPSHOT", files=_files(unreleased(_TARGET), *_RELEASED))
    plan, _starter = _plan(git_sandbox, tmp_path, project)
    assert plan.dropped == (VersionToken.parse("0.0.25"),)
    assert plan.notices == ("CHANGELOG.md: the unreleased section of v0.0.25 is dropped: only the target v0.0.26 keeps one",)
    assert b"v0.0.25-SNAPSHOT unreleased" not in _new(plan, ROOT)
    assert plan.preview == ("replace  CHANGELOG.md    unreleased section of v0.0.26-SNAPSHOT rebuilt; drops the "
                            "unreleased section of v0.0.25",)


def test_a_first_render_writes_the_root_the_rules_and_the_record(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """Without a root, every release and the target are rendered, from their tags; nothing needs confirmation."""
    plan, starter = _plan(git_sandbox, tmp_path, PlanningProject({HEADER_FILE: HEADER}, notes=_NOTES))
    root = _new(plan, ROOT)
    assert b"## [v0.0.24] - 2026-11-12 - Groundhog Shares the Stopwatch\n" in root
    assert b"Lantern notes." in root
    assert plan.created == (_V24, VersionToken.parse("0.0.23"))
    assert [rendered.version for rendered in plan.renders] == [_V24, VersionToken.parse("0.0.23"), VersionToken.parse(_TARGET)]
    assert starter.provisions == len(plan.renders) - 1
    assert not plan.needs_confirmation
    record = read_record(_new(plan, RECORD))
    assert record.archives == ()
    assert [baseline.version for baseline in record.sections] == [VersionToken.parse("0.0.23"), _V24]


def test_the_listing_has_one_line_per_path_in_byte_order(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """The first render's listing: action, path, `absent` for each missing side, then the new bytes' SHA-256."""
    plan, _starter = _plan(git_sandbox, tmp_path, PlanningProject({HEADER_FILE: HEADER}, notes=_NOTES))
    assert _column(plan, 0) == ["create", "create", "create"]
    assert _column(plan, 1) == [RULES_FILE, ROOT, RECORD]
    assert _column(plan, 2) == ["absent", "absent", "absent"]
    assert _column(plan, 3) == [hashlib.sha256(_new(plan, path)).hexdigest() for path in (RULES_FILE, ROOT, RECORD)]
    assert plan_digest(plan) == hashlib.sha256(plan_listing(plan).encode()).hexdigest()


def test_a_first_render_beside_an_existing_archive_needs_no_confirmation(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """The root links an archive that exists already: a creation-only first render, the archive untouched."""
    archive = archive_range("0.0.20", "0.0.23")
    files = {HEADER_FILE: HEADER, archive.file: archive_text(archive, released_sections(["0.0.23"]))}
    plan, _starter = _plan(git_sandbox, tmp_path, PlanningProject(files, _PENDING, notes=_NOTES, raw=_RULES))
    assert [write.path for write in plan.writes] == [ROOT, RECORD]
    assert b"- [v0.0.20 to v0.0.23](docs/CHANGELOG.v0.0.20-v0.0.23.md)\n" in _new(plan, ROOT)
    assert plan.created == (_V24,)
    assert not plan.needs_confirmation
    assert plan.preview[0] == "create   CHANGELOG.md                      v0.0.24, 1 section"


@pytest.mark.parametrize(("raw", "content", "detail"), [
    ({}, STARTER.read_bytes(), "the commented starter, with no active rule"),
    ({LEGACY_FILE: b"# Name the version.\nv1\\.2 => version 1.2\n"},
     convert(b"# Name the version.\nv1\\.2 => version 1.2\n").toml, "converted from .changelog.fixes"),
], ids=["starter", "converted"])
def test_the_automatic_init_joins_the_write_set(git_sandbox: GitSandbox, tmp_path: Path, raw: dict[str, bytes],
                                                content: bytes, detail: str) -> None:
    """A missing rules file is created in memory, from `.changelog.fixes` or the starter, and written with the plan."""
    plan, _starter = _plan(git_sandbox, tmp_path, replace(_STANDARD, raw=raw))
    assert _write(plan, RULES_FILE) == PlannedWrite(RULES_FILE, WriteAction.CREATE, None, content)
    assert plan.preview == (f"create   {RULES_FILE}    {detail}",
                            "replace  CHANGELOG.md             unreleased section of v0.0.25-SNAPSHOT rebuilt")


@pytest.mark.parametrize("raw", [_RULES, {}], ids=["rules", "no-rules"])
def test_a_rerun_on_the_tagged_head_plans_nothing_but_a_missing_rules_file(git_sandbox: GitSandbox, tmp_path: Path,
                                                                            raw: dict[str, bytes]) -> None:
    """Case 1 renders nothing; with the rules file present it writes nothing, else only that file."""
    project = PlanningProject(_files(*released_sections(["0.0.25", "0.0.24", "0.0.23"])), version="0.0.25",
                              declared=_ON_HEAD, raw=raw)
    plan, starter = _plan(git_sandbox, tmp_path, project)
    assert [write.path for write in plan.writes] == ([] if raw else [RULES_FILE])
    assert (plan.renders, starter.requests, plan.needs_confirmation) == ((), [], False)


def test_a_stale_unreleased_section_beside_its_release_fails(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """On the tagged HEAD the target keeps one section: its old unreleased one beside the released one fails."""
    project = PlanningProject(_files(unreleased("0.0.25"), *released_sections(["0.0.25", "0.0.24", "0.0.23"])),
                              version="0.0.25", declared=_ON_HEAD, raw=_RULES)
    assert "the target keeps one section" in _failure(git_sandbox, tmp_path, project)


def test_real_request_gives_preview_bytes(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """A non-interactive split: the design's preview bytes, and a record of the plan's digest that decodes back."""
    request = ChangelogRequest(accept=False, interactive=False)
    plan, _starter = _plan(git_sandbox, tmp_path, _split_project(), request)
    assert preview_text(plan) == _SPLIT_PREVIEW
    assert plan.needs_confirmation
    assert [move.version for move in plan.moved] == [_V24, VersionToken.parse("0.0.23")]
    deleted = (tmp_path / _OLD.file).read_bytes()
    assert f"delete\t{_OLD.file}\t{hashlib.sha256(deleted).hexdigest()}\tabsent\n" in plan_listing(plan)
    record = PreviewRecord(plan_digest(plan), datetime(2026, 12, 10, 8, 0, tzinfo=timezone(timedelta(hours=1))))
    assert decode_record(encode_record(record)) == record
    assert [name for module in (planning, inputs) for name in _imports(module) if _FORBIDDEN.search(name)] == []


def test_a_token_naming_a_release_revises_its_commit_list_only(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """`changelog v0.0.24 --commit-list-lines 19:22` replaces lines 19 to 21 and keeps every other byte."""
    plan, starter = _plan(git_sandbox, tmp_path, _STANDARD, ChangelogRequest(_V24, _REGION))
    before = split_lines((tmp_path / ROOT).read_bytes())
    after = _new(plan, ROOT)
    assert after.startswith(b"".join(before[:18]))
    assert after.endswith(b"".join(before[21:]))
    assert (plan.revised, plan.needs_confirmation, len(starter.requests)) == ((_V24,), True, 1)
    assert read_record(_new(plan, RECORD)).baseline(_V24) is not None


def test_a_revision_previews_its_line_differences_without_digest(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """The rows name the revised file and the record, then the removed and added lines, numbered in the file."""
    plan, _starter = _plan(git_sandbox, tmp_path, _STANDARD, ChangelogRequest(_V24, _REGION))
    differences = line_differences((tmp_path / ROOT).read_bytes(), _new(plan, ROOT))
    assert plan.preview == ("replace  CHANGELOG.md                      commit list of v0.0.24 revised",
                            "create   docs/CHANGELOG.provenance.json    the provenance record of the archives and commit "
                            "lists the engine wrote", *differences)
    removed = _removed(differences)
    assert (min(removed) >= _REGION[0], max(removed) < _REGION[1]) == (True, True)
    text = preview_text(plan)
    assert (text.startswith("preview: confirmation needed\n"), text.endswith("end of preview\n")) == (True, True)
    assert plan_digest(plan) not in text


def test_the_same_revision_once_written_plans_nothing(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """The written baseline locates the list again without a region; the fresh list is the same, nothing to write."""
    context = planning_context(git_sandbox, tmp_path, _STANDARD)
    _apply(_again(read_inputs(context, fresh_settings=False), tmp_path, ChangelogRequest(_V24, _REGION)), tmp_path)
    plan = _again(read_inputs(context, fresh_settings=False), tmp_path, ChangelogRequest(_V24))
    assert (plan.writes, plan.revised, plan.needs_confirmation) == ((), (), False)


def test_the_version_txt_release_on_head_is_revised(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """Right after its tag, the version.txt version is released: naming it asks for its revision."""
    project = PlanningProject(_files(*released_sections(["0.0.25", "0.0.24", "0.0.23"])), version="0.0.25",
                              declared=_ON_HEAD, raw=_RULES)
    plan, _starter = _plan(git_sandbox, tmp_path, project, ChangelogRequest(VersionToken.parse("0.0.25"), (11, 14)))
    assert plan.revised == (VersionToken.parse("0.0.25"),)


def test_the_version_being_prepared_is_an_ordinary_refresh(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """`changelog v0.0.25` plans what `changelog` alone plans while 0.0.25 has no tag."""
    context = planning_context(git_sandbox, tmp_path, _STANDARD)
    named = _again(read_inputs(context, fresh_settings=False), tmp_path, ChangelogRequest(VersionToken.parse("0.0.25")))
    assert named == _again(read_inputs(context, fresh_settings=False), tmp_path)


def test_a_release_date_composes_the_released_heading_and_its_baseline(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """Item 5's request: the target's section gets the released heading with the captured date and a record baseline."""
    release = VersionToken.parse("0.0.25")
    plan, _starter = _plan(git_sandbox, tmp_path, _STANDARD, ChangelogRequest(release, release_date="2026-12-10"))
    root = _new(plan, ROOT)
    assert b"## [v0.0.25] - 2026-12-10 - Next Steps\n" in root
    assert b"unreleased" not in root
    assert release in [baseline.version for baseline in read_record(_new(plan, RECORD)).sections]
    assert not plan.needs_confirmation


@pytest.mark.parametrize(("root", "version", "region"), [
    (root_text([unreleased(_TARGET), released("0.0.24", body=_EDITED), released("0.0.23")]), "0.0.24", (19, 22)),
    (_UNTERMINATED, "0.0.23", (27, 30)),
], ids=["interior", "final-unterminated"])
def test_a_revision_keeps_every_byte_around_its_region(git_sandbox: GitSandbox, tmp_path: Path, root: str, version: str,
                                                       region: tuple[int, int]) -> None:
    """Editorial text after the list, a space-only line, extra blank lines and an unterminated last line stay."""
    project = replace(_STANDARD, files={HEADER_FILE: HEADER, ROOT: root})
    plan, _starter = _plan(git_sandbox, tmp_path, project, ChangelogRequest(VersionToken.parse(version), region))
    before = split_lines((tmp_path / ROOT).read_bytes())
    after = _new(plan, ROOT)
    assert after.startswith(b"".join(before[:region[0] - 1]))
    assert after.endswith(b"".join(before[region[1] - 1:]))
    assert plan.revised == (VersionToken.parse(version),)


@pytest.mark.parametrize("sections", [[unreleased(_TARGET), released("0.0.24")], []], ids=["root", "no-root"])
def test_a_release_only_an_unowned_file_holds_is_named_before_any_render(git_sandbox: GitSandbox, tmp_path: Path,
                                                                        sections: list[str]) -> None:
    """With or without a root, the unowned archive holding v0.0.23's only copy is named, with the move; nothing renders."""
    starter = FakeStarter()
    inputs = planning_inputs(git_sandbox, tmp_path, replace(_STANDARD, files=_with_unowned(sections, "0.0.23")))
    with pytest.raises(ChangelogError) as caught:
        plan_generated(inputs, ChangelogRequest(), planning_renderer(tmp_path, starter))
    assert str(caught.value).startswith(f"{_UNOWNED.file}:5: this file holds the only copy of release 0.0.23")
    assert str(caught.value).endswith("move the section by hand")
    assert starter.requests == []


def test_an_unowned_copy_of_a_held_release_asks_to_delete_one(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """A release both the root and an unowned archive hold fails naming both places: one copy goes, by hand."""
    message = _failure(git_sandbox, tmp_path, replace(_STANDARD, files=_with_unowned([unreleased(_TARGET), *_RELEASED], "0.0.23")))
    assert message == (f"{_UNOWNED.file}:5: section 0.0.23 is also in CHANGELOG.md; {RECORD} does not list this file as an "
                       "archive the engine wrote, so the engine keeps both copies: delete one by hand")


def test_an_unowned_file_holding_no_release_is_kept_with_a_notice(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """An unowned archive whose sections name no release HEAD reaches is left alone, with a notice; planning goes on."""
    plan, _starter = _plan(git_sandbox, tmp_path, replace(_STANDARD, files=_with_unowned([unreleased(_TARGET), *_RELEASED], "0.0.1")))
    assert (f"{_UNOWNED.file} is kept: {RECORD} does not list it as an archive the engine wrote, so the engine neither reads "
            "nor deletes it") in plan.notices


def test_a_merge_deletes_both_archives_and_keeps_other_record_entries(git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """Two archives the engine wrote merge into one: both deleted, the new one recorded, an unrelated entry kept."""
    low, high = archive_range("0.0.20", "0.0.23"), archive_range("0.0.24", "0.0.24")
    archives = {low.file: archive_text(low, [released("0.0.23")]), high.file: archive_text(high, [released("0.0.24")])}
    kept = ArchiveEntry("docs/CHANGELOG.v0.0.1-v0.0.9.md", "0" * 64)
    owned = (ArchiveEntry(path, normalized_sha256(text.encode())) for path, text in archives.items())
    raw = {**_RULES, RECORD: encode(ProvenanceRecord((kept, *owned), ()))}
    files = {HEADER_FILE: HEADER, ROOT: root_text([unreleased(_TARGET)], [high, low]), **archives}
    ini = "[changelog]\nrecent-from = 0.0.25\n" + archive_ini("0.0.20", "0.0.24")
    plan, _starter = _plan(git_sandbox, tmp_path, PlanningProject(files, ini, notes=_NOTES, raw=raw))
    assert [write.path for write in plan.writes if write.action is WriteAction.DELETE] == [low.file, high.file]
    assert [entry.file for entry in read_record(_new(plan, RECORD)).archives] == [kept.file, "docs/CHANGELOG.v0.0.20-v0.0.24.md"]
    assert plan.needs_confirmation


@pytest.mark.parametrize(("project", "request_", "expected"), [
    (replace(_STANDARD, release_ini="[changelog]\nmode = curated\n"), None, "mode = curated"),
    (replace(_STANDARD, version="0.0.24"), None, "already released"),
    (replace(_STANDARD, files={ROOT: root_text([unreleased(_TARGET), *_RELEASED])}), None,
     "changelog-header.md does not exist"),
    (_STANDARD, ChangelogRequest(VersionToken.parse("0.0.22")),
     "changelog v0.0.22: v0.0.22 is neither v0.0.25-SNAPSHOT, the version version.txt prepares, nor an eligible release"),
    (_STANDARD, ChangelogRequest(lines=_REGION), "--commit-list-lines names the commit list"),
    (_STANDARD, ChangelogRequest(VersionToken.parse("0.0.25"), _REGION), "--commit-list-lines names the commit list"),
    (replace(_STANDARD, files={HEADER_FILE: HEADER}), ChangelogRequest(_V24),
     "changelog v0.0.24: CHANGELOG.md does not exist, so no section can be revised"),
    (replace(_STANDARD, version="0.0.26-SNAPSHOT"), ChangelogRequest(_V24),
     "the revision of 0.0.24 waits: CHANGELOG.md:7 holds an unreleased section that is not the target v0.0.26-SNAPSHOT's"),
    (replace(_STANDARD, release_ini=_PENDING), ChangelogRequest(_V24, _REGION), "a repartition is pending"),
], ids=["curated", "refused-case", "no-header", "neither", "region-alone", "region-ordinary", "revision-no-root",
        "revision-other-unreleased", "revision-repartition"])
def test_refusals_have_status_2(git_sandbox: GitSandbox, tmp_path: Path, project: PlanningProject,
                                request_: ChangelogRequest | None, expected: str) -> None:
    """Each refusal stops the plan with status 2, naming its cause."""
    assert expected in _failure(git_sandbox, tmp_path, project, request_)


# eof
