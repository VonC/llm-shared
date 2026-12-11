r"""Replay of the parity recordings: the engine plans each recorded root, and legacy's differs from it only as listed.

Step 12 of v0.14.0 changelog-management (design "Parity with dev_workflow on
frozen inputs"; requirement Q18; plan decisions Q03 and Q04).
`changelog_parity_recorder.py` recorded by hand, for each frozen input, the
root `update-changelog.sh latest` left, the engine's planned root, its
git-cliff renders and the Git observations planning read; the index is read
once per module:

- Replay: each case's inputs are written to a folder, its Git observations
  declared in the repository simulation and its renders played by the fake
  starter. The engine requests exactly the recorded argument vectors and
  plans exactly the recorded root.
- Differences: legacy's root becomes the engine's, byte for byte, once the
  case's listed differences are applied in order, each of which must change
  it; the validation plan gives each one's reason:
  - `nearest tag`: legacy's later run rendered from the nearest tag of any
    kind. Its text before the first stable release must be exactly that
    range's: its first run's newest section when the tag is below HEAD,
    git-cliff's empty unreleased heading when it is on HEAD, a blank line
    with no tag at all. Only then is the text the range left out put back
    from its first run: the snapshot markers' sections, or with no tag the
    unreleased section.
  - `marker sections`: legacy opened a section at each snapshot marker; its
    groups join the newer section's, oldest first, in the shipped group order
    and with the newer section's label, and a marker on HEAD, where legacy
    wrote neither the unreleased heading nor the notes, takes the unreleased
    heading and `version.txt`'s notes.
  - `dated headings`: legacy's `sed` removed git-cliff's date from released
    headings; the engine writes the tagger's calendar day.
  - `hash-free heading`: legacy put HEAD's commit after the unreleased title.
  The two llm-shared rules, a converted `\N` and the removed `sed` fragments
  show no difference on these inputs, and the `### 🔨 Build` group of the
  llm-shared case has `sed`'s bytes, last in its section.
- Index: every recorded file is listed with its SHA-256 and nothing else is
  recorded; the source digests are current, a stale or missing one is
  refused, and a digest reads CRLF as LF; the frozen commit's tag refs are
  present, each with its object ID and peeled commit, as the llm-shared
  case's Git observations hold them; nothing recorded holds an absolute path.
- Recording folder: a new recording replaces the previous one only once it
  is written and matches its index, a failed write or swap keeps the
  previous one, and a folder without an index or with an unlisted file is
  refused.

Recorded copies of Markdown files are stored with a `.txt` suffix (code
review round 2): the repository's Markdown check lints every tracked `.md`
file, and recorded bytes cannot be edited to satisfy it.

Code review round 1: the `nearest tag` difference checked nothing of the
later run's own text, so a changed retained entry went unseen; it now checks
it exactly, with a negative case per shape. The absolute-path pattern is
written so that the plan's directory scan does not match this file.
"""

from __future__ import annotations

import hashlib
import json
import re
import tomllib
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import TYPE_CHECKING, cast

import pytest

from tests.unit.tools.release_workflow.changelog_cliff_fake import (
    FakeStarter,
    Run,
)
from tests.unit.tools.release_workflow.changelog_parity_support import (
    INDEX,
    PARITY_COMMIT,
    PARITY_SOURCES,
    RECORDED,
    Case,
    Index,
    Observations,
    RecorderError,
    committed_refs,
    listing_errors,
    load_index,
    placeholders,
    plan_root,
    recorded_files,
    replace_recording,
    stored,
)
from tests.unit.tools.release_workflow.changelog_support import source_digest
from tools.release_workflow.changelog.inputs import HEADER_FILE
from tools.release_workflow.git import TaggerDate, TagRecord

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tests.unit.tools.release_workflow.repository_simulation import (
        RepositoryObservations,
    )

_ROOT = Path(__file__).resolve().parents[5]
_INDEX = load_index()
_CASES = {case["name"]: case for case in _INDEX["cases"]}
_RERECORD = "rerun changelog_parity_recorder.py and commit the new recordings"
# One-letter classes keep the plan's directory scan from matching this pattern itself.
_ABSOLUTE = re.compile(rb"[A-Za-z]:[\\/]|/[U]sers/|/[h]ome/")
_HASHED = re.compile(r"^(## \[[^\]\n]+ unreleased\] .*) - [0-9a-f]{40}$", re.MULTILINE)
_UNDATED = re.compile(r"^## \[(?P<name>[^\]\s]+)\] - (?!\d{4}-\d{2}-\d{2} - )", re.MULTILINE)
_STABLE_HEADING = re.compile(r"^## \[v?\d+\.\d+\.\d+\] ", re.MULTILINE)
_STABLE = re.compile(r"v?\d+\.\d+\.\d+")
_MARKER = re.compile(r"## \[[^\]\s]+-(?i:snapshot)\] - ")
_UNRELEASED = re.compile(r"## \[[^\]\n]+ unreleased\] ")
_EMPTY_RANGE = "## [unreleased] -\n\n"
_SECTION = re.compile(r"^## ", re.MULTILINE)
_GROUP = re.compile(r"### (?P<title>.+) \(v\d+\.\d+\.\d+\)")
_LABEL = re.compile(r"## \[v?(?P<core>\d+\.\d+\.\d+)")
_BUILD = re.compile(r"^### 🔨 Build \((?P<label>v[^)]+)\)\n\n(?:- .*\n)+", re.MULTILINE)
_SHIPPED = cast("dict[str, list[dict[str, str]]]", tomllib.loads((_ROOT / PARITY_SOURCES[3]).read_text(encoding="utf-8"))["git"])
_ORDER = [re.sub(r"<!--.*?-->", "", group).strip() for group in sorted({parser["group"] for parser in _SHIPPED["commit_parsers"] if "group" in parser})]


def _read(relative: str) -> bytes:
    """Read one recorded file."""
    return (RECORDED / relative).read_bytes()


def _text(relative: str) -> str:
    """Read one recorded file as UTF-8 text, its line endings kept."""
    return _read(relative).decode()


def _observations(case: Case) -> Observations:
    """Read what planning read from Git in one case."""
    return cast("Observations", json.loads(_read(case["git"])))


def _tagger(recorded: list[int]) -> TaggerDate:
    """Rebuild a tagger date from its epoch seconds and offset minutes."""
    epoch, minutes = recorded
    return TaggerDate(datetime.fromtimestamp(epoch, tz=UTC), timedelta(minutes=minutes))


def _declare(sandbox: GitSandbox, observed: Observations) -> RepositoryObservations:
    """Declare the recorded commit graph, oldest first, HEAD and `main` on the recorded HEAD, and the tag records."""
    git = sandbox.context()
    history = git.facts.history
    for line in reversed(observed["graph"]):
        commit, *parents = line.split()
        history.commit(commit, *parents)
    history.head = history.main = observed["head"]
    history.tags.extend(TagRecord(tag["name"], tag["type"], tag["commit"], tag["annotation"],
                                  None if tag["tagger"] is None else _tagger(tag["tagger"]), tag["object"]) for tag in observed["tags"])
    return git


def _replay(sandbox: GitSandbox, folder: Path, case: Case) -> tuple[bytes, FakeStarter]:
    """Write the case's inputs, declare its Git observations, play its renders and return the planned root."""
    root = folder / "project"
    root.mkdir()
    for path in case["inputs"]:
        (root / path).write_bytes(_read(f"{case['name']}/input/{stored(path)}"))
    git = _declare(sandbox, _observations(case))
    starter = FakeStarter([Run(_read(render["output"])) for render in case["renders"]])
    return plan_root(starter, starter.preflight(), git, root), starter


@dataclass(frozen=True)
class _Legacy:
    """What a listed difference reads besides legacy's root.

    The header, `version.txt`, the first run's root, the stable tags' days, and whether the history holds a tag and
    one on HEAD.
    """

    name: str
    header: str
    version: str
    first: str
    days: Mapping[str, str]
    tagged: bool
    head_tagged: bool


def _legacy(case: Case) -> _Legacy:
    """Gather the case's header, `version.txt`, legacy root of its first run, stable tags' calendar days and tag facts."""
    name = case["name"]
    first = _CASES.get(name.replace(".latest", ".first"), case)
    observed = _observations(case)
    days = {tag["name"]: _tagger(tag["tagger"]).calendar_date().isoformat()
            for tag in observed["tags"] if tag["tagger"] is not None and _STABLE.fullmatch(tag["name"])}
    return _Legacy(name, _text(f"{name}/input/{stored(HEADER_FILE)}"), _text(f"{name}/input/{stored('version.txt')}"), _text(first["legacy"]), days,
                   bool(observed["tags"]), any(tag["commit"] == observed["head"] for tag in observed["tags"]))


@dataclass
class _Section:
    """One section of a fixture root: its heading, its notes' blocks, and its groups' entries by title, label left out."""

    heading: str
    notes: list[str]
    groups: dict[str, list[str]]


def _sections(body: str) -> list[_Section]:
    """Read the sections of the text from the first section heading on, one block per run of lines between blank lines."""
    sections: list[_Section] = []
    entries: list[str] | None = None
    for block in body.removesuffix("\n").split("\n\n"):
        group = _GROUP.fullmatch(block)
        if block.startswith("## "):
            sections.append(_Section(block, [], {}))
            entries = None
        elif group is not None:
            entries = sections[-1].groups.setdefault(group["title"], [])
        elif entries is not None:
            entries.extend(block.split("\n"))
        else:
            sections[-1].notes.append(block)
    return sections


def _body(sections: list[_Section]) -> str:
    """Write sections as the template does: groups in the shipped order, each labeled with its section's version."""
    blocks: list[str] = []
    for section in sections:
        label = cast("re.Match[str]", _LABEL.match(section.heading))["core"]
        blocks += [section.heading, *section.notes]
        for title in sorted(section.groups, key=_ORDER.index):
            blocks += [f"### {title} (v{label})", "\n".join(section.groups[title])]
    return "\n\n".join(blocks) + "\n"


def _region(text: str, start: int) -> int:
    """Return where the first stable release's heading after `start` begins, or the text's end."""
    found = _STABLE_HEADING.search(text, start)
    return len(text) if found is None else found.start()


def _section_texts(text: str) -> list[str]:
    """Split text into its sections' texts, each from its `## ` heading to the next one."""
    starts = [found.start() for found in _SECTION.finditer(text)]
    return [text[start:end] for start, end in zip(starts, [*starts[1:], len(text)], strict=True)]


def _nearest_tag(text: str, legacy: _Legacy) -> str:
    """Check the later run's text for its range from the nearest tag, then put back the first run's text it left out.

    Before its first stable release, the later run must hold exactly what `<nearest tag>..HEAD` gives: the first run's
    newest section when that tag is below HEAD, git-cliff's empty unreleased heading when it is on HEAD, and a blank
    line where the script removed the empty section when no tag exists. The first run's sections the range left out,
    only snapshot markers' (or with no tag, the unreleased section), take its place.
    """
    start = len(legacy.header) + 1
    assert text[:start] == legacy.first[:start] == f"{legacy.header}\n"
    end = _region(text, start)
    first = legacy.first[start:_region(legacy.first, start)]
    sections = _section_texts(first)
    assert "".join(sections) == first, f"{legacy.name}: the first run's text before its first stable release is not sections"
    if not legacy.tagged:
        retained, omitted, kind = "\n", sections, _UNRELEASED
    elif legacy.head_tagged:
        retained, omitted, kind = _EMPTY_RANGE, sections, _MARKER
    else:
        retained, omitted, kind = sections[0], sections[1:], _MARKER
    assert text[start:end] == retained, f"{legacy.name}: the later run's retained text is not its range's"
    assert omitted, f"{legacy.name}: the range left out nothing"
    assert all(kind.match(section) for section in omitted), f"{legacy.name}: the range left out other sections"
    return text[:start] + first + text[end:]


def _marker_sections(text: str, legacy: _Legacy) -> str:
    """Fold each marker section into the newer section, oldest entries first; a marker on HEAD becomes the unreleased one."""
    start = cast("re.Match[str]", _SECTION.search(text)).start()
    sections = _sections(text[start:])
    assert _body(sections) == text[start:], f"{legacy.name}: legacy's layout is not the template's"
    first, _separator, notes = legacy.version.partition("\n")
    version, _arrow, title = first.partition(" -- ")
    folded: list[_Section] = []
    for section in sections:
        if not _MARKER.match(section.heading):
            folded.append(section)
        elif folded:
            for name, entries in section.groups.items():
                folded[-1].groups[name] = entries + folded[-1].groups.get(name, [])
        else:
            folded.append(_Section(f"## [v{version} unreleased] {title}", notes.strip("\n").split("\n\n"), section.groups))
    return text[:start] + _body(folded)


def _dated(text: str, legacy: _Legacy) -> str:
    """Write the tagger's calendar day into each released heading of a stable tag that has none."""
    def dated(match: re.Match[str]) -> str:
        day = legacy.days.get(match["name"])
        return match[0] if day is None else f"{match[0]}{day} - "

    return _UNDATED.sub(dated, text)


def _hash_free(text: str, _legacy: _Legacy) -> str:
    """Drop HEAD's commit after the unreleased title."""
    return _HASHED.sub(r"\1", text)


_NEAREST, _MARKERS, _DATED, _HASH = "nearest tag", "marker sections", "dated headings", "hash-free heading"
_APPLY: dict[str, Callable[[str, _Legacy], str]] = {_NEAREST: _nearest_tag, _MARKERS: _marker_sections, _DATED: _dated, _HASH: _hash_free}
_DIFFERENCES = {
    "llm-shared": (_HASH,),
    "marker-below-head.first": (_MARKERS, _DATED, _HASH),
    "marker-below-head.latest": (_NEAREST, _MARKERS, _HASH),
    "marker-on-head.first": (_MARKERS, _DATED),
    "marker-on-head.latest": (_NEAREST, _MARKERS),
    "markers-only.first": (_MARKERS, _HASH),
    "markers-only.latest": (_NEAREST, _MARKERS, _HASH),
    "no-tag.first": (_HASH,),
    "no-tag.latest": (_NEAREST, _HASH),
    "legacy-spellings.first": (_MARKERS, _DATED, _HASH),
    "legacy-spellings.latest": (_NEAREST, _MARKERS, _HASH),
}


@pytest.mark.parametrize("name", list(_CASES))
def test_each_case_requests_the_recorded_renders_and_plans_the_recorded_root(name: str, git_sandbox: GitSandbox, tmp_path: Path) -> None:
    """The engine asks git-cliff for exactly the recorded argument vectors and plans the recorded root byte for byte."""
    case = _CASES[name]
    planned, starter = _replay(git_sandbox, tmp_path, case)
    assert [placeholders(request.arguments) for request in starter.requests] == [tuple(render["arguments"]) for render in case["renders"]]
    assert planned == _read(case["engine"])


@pytest.mark.parametrize("name", list(_CASES))
def test_legacy_root_becomes_the_engine_root_through_its_listed_differences_alone(name: str) -> None:
    """Each listed difference changes legacy's root, and together, in order, they give the engine's bytes."""
    case = _CASES[name]
    legacy = _legacy(case)
    text = _text(case["legacy"])
    for difference in _DIFFERENCES[name]:
        changed = _APPLY[difference](text, legacy)
        assert changed != text, f"{name}: {difference} changes nothing"
        text = changed
    assert text == _text(case["engine"])


@pytest.mark.parametrize(("name", "retained", "changed"), [
    ("marker-below-head.latest", "- *(api)* Expose the reader", "- *(api)* Expose the writer"),
    ("marker-on-head.latest", "## [unreleased] -", "## [unreleased] - Stray"),
    ("no-tag.latest", "recordings.\n\n", "recordings.\n\n- Stray entry\n"),
])
def test_a_changed_retained_entry_fails_the_nearest_tag_difference(name: str, retained: str, changed: str) -> None:
    """A later run's own text before its first stable release is compared, not replaced: a change to it fails."""
    case = _CASES[name]
    text = _text(case["legacy"])
    assert text.count(retained) == 1
    with pytest.raises(AssertionError, match="retained text is not its range's"):
        _nearest_tag(text.replace(retained, changed), _legacy(case))


def test_every_case_lists_its_differences() -> None:
    """No recorded case escapes the comparison, and no listed case is left unrecorded."""
    assert set(_DIFFERENCES) == set(_CASES)


def test_the_build_group_has_seds_bytes_last_in_its_section() -> None:
    """The llm-shared case's `### 🔨 Build (v0.14.0)` group equals legacy's and is followed by the next section."""
    case = _CASES["llm-shared"]
    engine = _text(case["engine"])
    found = cast("re.Match[str]", _BUILD.search(engine))
    assert found["label"] == "v0.14.0"
    assert cast("re.Match[str]", _BUILD.search(_text(case["legacy"])))[0] == found[0]
    assert engine[found.end():].startswith("\n## [v0.13.0] ")


def test_every_recorded_file_is_listed_with_its_sha256() -> None:
    """The index lists exactly the recorded files, each with the SHA-256 of its bytes."""
    assert listing_errors(_INDEX["files"], RECORDED) == []


def test_no_recorded_file_has_a_markdown_name() -> None:
    """Recorded copies of Markdown files end in `.txt`, so the Markdown check never lints bytes that must stay as recorded."""
    assert [path for path in sorted(recorded_files(RECORDED)) if path.endswith(".md")] == []
    assert (stored(HEADER_FILE), stored("version.txt")) == (f"{HEADER_FILE}.txt", "version.txt")


def test_an_unlisted_missing_or_changed_file_is_reported(tmp_path: Path) -> None:
    """A file the index does not list, a listed file that is gone and a file with other bytes each fail the listing."""
    for name in ("kept.txt", "changed.txt", "extra.txt"):
        (tmp_path / name).write_bytes(name.encode())
    files = {"kept.txt": hashlib.sha256(b"kept.txt").hexdigest(), "changed.txt": "0" * 64, "gone.txt": "0" * 64}
    assert listing_errors(files, tmp_path) == ["extra.txt is not listed", "gone.txt is missing", "changed.txt has another SHA-256"]


def _recording(files: Mapping[str, bytes]) -> tuple[Index, dict[str, bytes]]:
    """Return an index listing the files with their SHA-256, and the files."""
    return cast("Index", {"files": {path: hashlib.sha256(content).hexdigest() for path, content in files.items()}}), dict(files)


def _contents(folder: Path) -> dict[str, bytes]:
    """Read every file of a folder by its POSIX path relative to it."""
    return {path.relative_to(folder).as_posix(): path.read_bytes() for path in folder.rglob("*") if path.is_file()}


def test_a_new_recording_replaces_the_previous_one_and_leaves_nothing_beside_it(tmp_path: Path) -> None:
    """A first recording creates the folder, a later one replaces every recorded file, and no staging folder remains."""
    output = tmp_path / "recorded"
    replace_recording(output, *_recording({"old/a.txt": b"old"}))
    index, files = _recording({"new/b.txt": b"new"})
    replace_recording(output, index, files)
    assert _contents(output) == {"new/b.txt": b"new", INDEX: (json.dumps(index, indent=2) + "\n").encode()}
    assert [path.name for path in tmp_path.iterdir()] == ["recorded"]


def test_a_failed_write_keeps_the_previous_recording(tmp_path: Path) -> None:
    """A file that cannot be written, or written files that differ from the index, leave the previous recording as it was."""
    output = tmp_path / "recorded"
    replace_recording(output, *_recording({"kept.txt": b"kept"}))
    before = _contents(output)
    with pytest.raises(FileExistsError):
        replace_recording(output, *_recording({"a": b"file", "a/b": b"below a file"}))
    index, _files = _recording({"listed.txt": b"listed"})
    with pytest.raises(RecorderError, match=r"differs from its index\.json"):
        replace_recording(output, index, {"other.txt": b"other"})
    assert _contents(output) == before
    assert [path.name for path in tmp_path.iterdir()] == ["recorded"]


def test_a_failed_swap_puts_the_previous_recording_back(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """When the new folder cannot take the previous one's place, the previous one is moved back."""
    output = tmp_path / "recorded"
    replace_recording(output, *_recording({"kept.txt": b"kept"}))
    before = _contents(output)
    replace = Path.replace

    def refuse_new(self: Path, target: str | Path) -> Path:
        if self.name.startswith(".recorded.new-"):
            msg = "swap refused"
            raise OSError(msg)
        return replace(self, target)

    monkeypatch.setattr(Path, "replace", refuse_new)
    with pytest.raises(OSError, match="swap refused"):
        replace_recording(output, *_recording({"new.txt": b"new"}))
    assert _contents(output) == before
    assert [path.name for path in tmp_path.iterdir()] == ["recorded"]


def test_a_folder_without_an_index_or_with_an_unlisted_file_is_refused(tmp_path: Path) -> None:
    """A folder that is not a recording, or holds a file its index does not list, is refused and left untouched."""
    output = tmp_path / "recorded"
    output.mkdir()
    (output / "notes.txt").write_bytes(b"notes")
    with pytest.raises(RecorderError, match=r"holds no index\.json"):
        replace_recording(output, *_recording({"new.txt": b"new"}))
    assert _contents(output) == {"notes.txt": b"notes"}
    (output / "notes.txt").unlink()
    output.rmdir()
    replace_recording(output, *_recording({"kept.txt": b"kept"}))
    (output / "notes.txt").write_bytes(b"notes")
    before = _contents(output)
    with pytest.raises(RecorderError, match=r"does not list, which a new recording would delete: \['notes.txt'\]"):
        replace_recording(output, *_recording({"new.txt": b"new"}))
    assert _contents(output) == before
    assert [path.name for path in tmp_path.iterdir()] == ["recorded"]


def _stale(sources: Mapping[str, str]) -> list[str]:
    """Return the sources whose recorded digest differs from the current file, or that the index lacks."""
    return [source for source in PARITY_SOURCES if sources.get(source) != source_digest((_ROOT / source).read_bytes())]


def test_the_recorded_source_digests_are_current() -> None:
    """The recordings stand for the current renderer, composer, rules runner and default configuration."""
    assert _stale(_INDEX["sources"]) == [], _RERECORD


def test_a_stale_or_missing_source_digest_is_refused() -> None:
    """A changed source, or one the index does not name, asks for a new recording."""
    sources = dict(_INDEX["sources"])
    sources[PARITY_SOURCES[0]] = "0" * 64
    del sources[PARITY_SOURCES[1]]
    assert _stale(sources) == list(PARITY_SOURCES[:2])


def test_a_source_digest_reads_crlf_as_lf() -> None:
    """An LF checkout and a CRLF checkout of one source give the recorded digest."""
    source = (_ROOT / PARITY_SOURCES[2]).read_bytes().replace(b"\r\n", b"\n")
    assert source_digest(source.replace(b"\n", b"\r\n")) == source_digest(source) == _INDEX["sources"][PARITY_SOURCES[2]]


def _frozen_errors(frozen: Mapping[str, object]) -> list[str]:
    """Refuse an index whose frozen commit is another, or whose tag refs are missing or lack an object ID or peeled commit."""
    errors = [] if frozen.get("commit") == PARITY_COMMIT else [f"the frozen commit is not {PARITY_COMMIT}"]
    refs = cast("list[Mapping[str, str]] | None", frozen.get("refs"))
    if not refs:
        return [*errors, f"the frozen clone's tag refs are missing: {_RERECORD}"]
    return errors + [f"tag ref {dict(ref)} lacks its name, object ID or peeled commit" for ref in refs if set(ref) != {"name", "object", "commit"}]


def test_the_frozen_commit_and_its_tag_refs_are_recorded(tmp_path: Path) -> None:
    """The index names the frozen commit and each tag ref of its clone, which the llm-shared case observed as recorded.

    A later recording fetches the committed refs whatever its output folder; a folder with no recording has none.
    """
    frozen = _INDEX["frozen"]
    assert _frozen_errors(frozen) == []
    assert committed_refs() == frozen["refs"]
    assert committed_refs(tmp_path) is None
    observed = _observations(_CASES["llm-shared"])
    assert observed["head"] == PARITY_COMMIT
    assert [(tag["name"], tag["object"] or tag["commit"], tag["commit"]) for tag in observed["tags"]] == [
        (ref["name"], ref["object"], ref["commit"]) for ref in frozen["refs"]]


def test_an_index_without_tag_refs_or_with_an_incomplete_one_is_refused() -> None:
    """A missing ref list, a ref without its peeled commit and another frozen commit each refuse the index."""
    frozen = {key: value for key, value in _INDEX["frozen"].items() if key != "refs"}
    assert _frozen_errors(frozen) == [f"the frozen clone's tag refs are missing: {_RERECORD}"]
    assert _frozen_errors({"commit": "0" * 40, "refs": [{"name": "v0.1.0", "object": "1" * 40}]}) == [
        f"the frozen commit is not {PARITY_COMMIT}", "tag ref {'name': 'v0.1.0', 'object': '" + "1" * 40 + "'} lacks its name, object ID or peeled commit"]


def test_the_index_is_dated_and_nothing_recorded_holds_an_absolute_path() -> None:
    """The recording date carries its offset, and no recorded file names a drive or home path."""
    assert datetime.fromisoformat(_INDEX["recorded"]).utcoffset() is not None
    assert [path.name for path in RECORDED.rglob("*") if path.is_file() and _ABSOLUTE.search(path.read_bytes())] == []


# eof
