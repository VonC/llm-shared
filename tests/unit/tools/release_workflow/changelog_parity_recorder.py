r"""Record the legacy changelog, the engine's git-cliff outputs and the membership check on frozen inputs, outside pytest.

Step 12 of v0.14.0 changelog-management (design "Parity with dev_workflow on
frozen inputs" and "Testing approach under the process-free policy";
requirement Q18; plan decisions Q03 and Q04). Started by hand and never
imported by a test, from the project root, with Git for Windows (its `bash`,
`perl`, `sed` and `gawk`), the `tools/dev_workflow` submodule checked out,
and network for a first provisioning of git-cliff 2.14.2:

    python -m tests.unit.tools.release_workflow.changelog_parity_recorder
        --output tests/unit/tools/release_workflow/test_changelog_parity/recorded

Everything runs in a temporary directory outside the repository, with the
evidence Git environment of item 3's harness (no global or system
configuration):

- Frozen inputs. llm-shared at `PARITY_COMMIT` (decision Q03): a repository
  holding that commit checked out and exactly the recorded tag refs: the
  committed recording's list whatever the output folder, every fetched ref
  checked against it (name, object ID, peeled commit) so a moved, missing or
  added tag cannot change the inputs; only the first recording, before any
  committed index, takes the tags the commit reaches. The snapshot histories of the
  requirement, built from item 3's fast-import fixture with ref edits: the
  marker below HEAD (the fixture as it is), the marker on HEAD, markers only,
  no tag, and the legacy spellings, each with a `version.txt` preparing
  `0.3.0-SNAPSHOT` and a header, recorded first without a root (`.first`),
  then from the engine's first root (`.latest`).
- Legacy: `update-changelog.sh latest`, unchanged, from the dev_workflow files
  of the submodule commit the frozen commit records, with `PRGS` naming a
  directory whose `git-cliffs/current/git-cliff.exe` is the provisioned
  2.14.2; the `CHANGELOG.md` it leaves is recorded.
- Engine: `plan_root`, Step 11's first pass, with the provisioned git-cliff
  behind a launcher that records each render's argument vector and output;
  the planned root, the Git observations planning reads (HEAD, the tag
  records and the commit graph) and the input files are recorded. Each case
  prints whether the two roots are equal.
- Membership: the fixture with an unvalidated engine release between its
  markers, and a project `cliff.toml` made from the shipped default, its
  commit groups and skips kept, its body writing one commit ID per entry and
  its four tag keys set; each range of the release history is rendered with
  the default ordering and with each accepted ordering key, beside the
  range's `git log` listing.

`index.json` holds the recording date, the pin, the tool versions, the frozen
commit with its tag refs and dev_workflow commits, the LF-normalized digests
of `PARITY_SOURCES`, the cases with their argument vectors (the private
configuration copy and the root written `<config>` and `<root>`), the
membership ranges and runs, and the SHA-256 of every recorded file. It holds
no absolute path, user name or host name.

The output folder is replaced by `replace_recording` (code review round 1):
the new recording is written and checked beside it first, so a failed write
keeps the previous one, and a folder without an index or with a file its
index does not list is refused rather than deleted.
"""

from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING

from tests.unit.tools.release_workflow.changelog_parity_support import (
    ENGINE_ROOT,
    INPUTS,
    LEGACY_ROOT,
    PARITY_COMMIT,
    PARITY_SOURCES,
    Case,
    FrozenRef,
    Index,
    Membership,
    MembershipRange,
    MembershipRun,
    Observations,
    RecordedTag,
    RecorderError,
    Render,
    committed_refs,
    placeholders,
    plan_root,
    replace_recording,
    stored,
)
from tests.unit.tools.release_workflow.changelog_support import source_digest
from tools.release_workflow import tags
from tools.release_workflow.changelog.cliff_config import (
    private_copy,
    select_and_validate,
)
from tools.release_workflow.changelog.first_render import render_requests
from tools.release_workflow.changelog.inputs import HEADER_FILE
from tools.release_workflow.changelog.placement import ROOT
from tools.release_workflow.changelog.render import (
    Renderer,
    RenderRequest,
    changelog_starter,
)
from tools.release_workflow.changelog.text import ChangelogError
from tools.release_workflow.git_cliff import fixture_history
from tools.release_workflow.git_cliff.budget import resolve_budget
from tools.release_workflow.git_cliff.harness import evidence_git
from tools.release_workflow.git_cliff.manifest import ADMITTED_PINS, admitted
from tools.release_workflow.git_cliff.messages import ProvisioningError
from tools.release_workflow.git_cliff.provisioning import production_seams
from tools.release_workflow.git_environment import GitPolicyError

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping, MutableMapping, Sequence

    from tools.release_workflow.changelog.render import GitCliffStarter
    from tools.release_workflow.git import GitExecutionContext, TagRecord
    from tools.release_workflow.tags import ReleaseHistoryResult
    from tools.release_workflow.windows_child import ChildOutcome, ChildRequest

_ROOT = Path(__file__).resolve().parents[4]
_PIN = "2.14.2"
_SUBMODULE = "tools/dev_workflow"
_SHIPPED = "tools/release_workflow/changelog/cliff.toml"
_LEGACY = ("update-changelog.sh", "changelog_duplicate_version_section_remover.awk", "changelog_section_labeler.awk",
           "update-changelog.fixes.tpl.pl", "cliff.toml")
_CLEARED = ("make_new_release", "CHANGELOG_DBG")
_VERSION = b"0.3.0-SNAPSHOT -- Snapshot Flow\n\nThe fixture prepares its third release.\n"
_HEADER = b"# Fixture changelog\n\nThe synthetic project of the parity recordings.\n"
_TAGGER = "Tia Tagger <tia@example.invalid>"
_TAGGED = 1_700_080_000
_UNVALIDATED = "Release v0.2.1\n\nRelease tooling: llm-shared v0.14.0\n"
_FAILURES = (ChangelogError, GitPolicyError, ProvisioningError, OSError)
_BODY = re.compile(r'^body = """\n.*?^"""\n', re.MULTILINE | re.DOTALL)
_COMMENT = re.compile(r"^[ \t]*#.*\n", re.MULTILINE)
_ID_BODY = '''body = """
{% for commit in commits -%}
- {{ commit.id }}
{% endfor %}
"""
'''
_LEAD = ("# The membership check's project configuration (v0.14.0 changelog-management Step 12): the shipped default's\n"
         "# groups and skips, one commit ID per entry, and the four tag keys set.\n")
_TAG_KEYS = (('# tag_pattern = "v[0-9].*"\n', 'tag_pattern = "v[0-9].*"\n'), ('# skip_tags = ""\n', 'skip_tags = "-SNAPSHOT$"\n'),
             ('# ignore_tags = ""\n', 'ignore_tags = "^v0\\\\.2\\\\.1$"\ncount_tags = "^v"\n'))
_ORDERINGS: tuple[tuple[str, tuple[tuple[str, str], ...]], ...] = (
    ("default", ()),
    ("topo_order", (("topo_order = false\n", "topo_order = true\n"),)),
    ("topo_order_commits", (("topo_order = false\n", "topo_order = false\ntopo_order_commits = true\n"),)),
    ("sort_commits", (('sort_commits = "oldest"\n', 'sort_commits = "newest"\n'),)),
)


@dataclass(frozen=True)
class History:
    """One snapshot history: item 3's fixture with HEAD moved to a tag's commit, and tags deleted, renamed or added."""

    name: str
    head: str | None = None
    deleted: tuple[str, ...] = ()
    renamed: tuple[tuple[str, str], ...] = ()
    added: tuple[tuple[str, str, str], ...] = ()


HISTORIES = (
    History("marker-below-head"),
    History("marker-on-head", head="v0.3.0-SNAPSHOT"),
    History("markers-only", deleted=("v0.1.0", "v0.2.0")),
    History("no-tag", deleted=fixture_history.TAGS),
    History("legacy-spellings", renamed=(("v0.2.0-SNAPSHOT", "v0.2.0-snapshot"), ("v0.3.0-SNAPSHOT", "0.3.0-SNAPSHOT"))),
)
MEMBERSHIP = History("membership", added=(("v0.2.1", "v0.3.0-SNAPSHOT~4", _UNVALIDATED),))


@dataclass
class _Launches:
    """The provisioned launcher, keeping each render's argument vector and output; the version probes pass through."""

    launch: Callable[[ChildRequest], ChildOutcome]
    runs: list[tuple[tuple[str, ...], bytes]] = field(default_factory=list[tuple[tuple[str, ...], bytes]])

    def __call__(self, request: ChildRequest) -> ChildOutcome:
        """Start the child, then keep a render's arguments, paths written as placeholders, and its standard output."""
        outcome = self.launch(request)
        if request.arguments[:1] == ("-c",):
            self.runs.append((placeholders(request.arguments), outcome.stdout))
        return outcome


@dataclass(frozen=True)
class _Tools:
    """The native tools of one recording: the evidence Git, the starter and its launcher, bash and the legacy files."""

    git: GitExecutionContext
    starter: GitCliffStarter
    launches: _Launches
    pin: str
    bash: Path
    legacy: Path
    environment: Mapping[str, str]


def _run(git: GitExecutionContext, cwd: Path, *arguments: str, stream: bytes | None = None) -> str:
    """Run one Git command with the fixture's configuration and return its output."""
    return git.run([*fixture_history.CONFIG, *arguments], cwd=cwd, input=stream).stdout


def _commit(git: GitExecutionContext, cwd: Path, revision: str) -> str:
    """Resolve a revision to its commit ID."""
    return _run(git, cwd, "rev-parse", "--verify", f"{revision}^{{commit}}").strip()


def _tag_stream(tags_to_add: Sequence[tuple[str, str, str]]) -> bytes:
    """Write annotated tags of commit IDs as a fast-import stream, each tagged one minute after the previous one."""
    parts: list[bytes] = []
    for index, (name, commit, annotation) in enumerate(tags_to_add):
        payload = annotation.encode()
        header = f"tag {name}\nfrom {commit}\ntagger {_TAGGER} {_TAGGED + index * 60} +0100\n".encode()
        parts.append(header + b"data %d\n%s\n" % (len(payload), payload))
    return b"".join(parts) + b"done\n"


def build_history(git: GitExecutionContext, directory: Path, history: History) -> Path:
    """Build the fixture, apply the history's ref edits, check out its HEAD and write `version.txt` and the header."""
    fixture_history.build(git, directory)
    added = [(new, _commit(git, directory, old), f"Release {new}\n") for old, new in history.renamed]
    added.extend((name, _commit(git, directory, target), annotation) for name, target, annotation in history.added)
    for name in (*history.deleted, *(old for old, _new in history.renamed)):
        _run(git, directory, "update-ref", "-d", f"refs/tags/{name}")
    if added:
        _run(git, directory, "fast-import", "--quiet", "--done", stream=_tag_stream(added))
    if history.head is not None:
        _run(git, directory, "update-ref", "refs/heads/main", _commit(git, directory, history.head))
    _run(git, directory, "reset", "--quiet", "--hard", "main")
    (directory / "version.txt").write_bytes(_VERSION)
    (directory / HEADER_FILE).write_bytes(_HEADER)
    return directory


def tag_refs(git: GitExecutionContext, cwd: Path, *, merged: str | None = None) -> list[FrozenRef]:
    """List the tag refs with their object ID and peeled commit, those a commit reaches when `merged` is given."""
    selected = [] if merged is None else [f"--merged={merged}"]
    listing = _run(git, cwd, "for-each-ref", "--format=%(refname:strip=2)%00%(objectname)%00%(*objectname)", *selected, "refs/tags")
    refs: list[FrozenRef] = []
    for line in listing.splitlines():
        name, own, peeled = line.split("\0")
        refs.append({"name": name, "object": own, "commit": peeled or own})
    return refs


def _clone(git: GitExecutionContext, directory: Path) -> list[FrozenRef]:
    """Fetch the frozen commit and exactly the committed recording's tag refs into a new repository, and check it out.

    The fetched refs must have the committed names, object IDs and peeled commits, whatever the output folder;
    only the first recording, before any committed index, takes the tags the frozen commit reaches in the checkout.
    """
    expected = committed_refs()
    if expected is None:
        expected = tag_refs(git, _ROOT, merged=PARITY_COMMIT)
    directory.mkdir()
    _run(git, directory, "init", "--quiet", "--template=", "--object-format=sha1")
    names = (f"refs/tags/{ref['name']}:refs/tags/{ref['name']}" for ref in expected)
    _run(git, directory, "fetch", "--quiet", "--no-tags", str(_ROOT), "main", *names)
    _run(git, directory, "checkout", "--quiet", "--detach", PARITY_COMMIT)
    refs = tag_refs(git, directory)
    if refs != expected:
        msg = f"the fetched tag refs differ from the recorded ones: recorded {expected}, found {refs}"
        raise RecorderError(msg)
    return refs


def _export_legacy(git: GitExecutionContext, directory: Path) -> dict[str, str]:
    """Write the legacy files of the submodule commit the frozen commit records, with the color helper they source."""
    submodule = _ROOT / _SUBMODULE
    gitlink = _run(git, _ROOT, "rev-parse", "--verify", f"{PARITY_COMMIT}:{_SUBMODULE}").strip()
    shcolors = _run(git, submodule, "rev-parse", "--verify", f"{gitlink}:shcolors").strip()
    (directory / "shcolors").mkdir(parents=True)
    for name in _LEGACY:
        (directory / name).write_bytes(_run(git, submodule, "cat-file", "blob", f"{gitlink}:{name}").encode())
    (directory / "shcolors" / "echos").write_bytes(_run(git, submodule / "shcolors", "cat-file", "blob", f"{shcolors}:echos").encode())
    return {"dev_workflow": gitlink, "shcolors": shcolors}


def _bash(git: GitExecutionContext) -> Path:
    """Find Git for Windows' `bash.exe` beside `git.exe`, in its `bin` folder."""
    for candidate in (git.executable.parent / "bash.exe", git.executable.parent.parent / "bin" / "bash.exe"):
        if candidate.is_file():
            return candidate
    msg = f"Git for Windows' bash.exe was not found beside {git.executable}"
    raise RecorderError(msg)


def _unix(path: Path) -> str:
    """Write a drive path as Git for Windows' bash does: `/c/Users/...`."""
    posix = path.as_posix()
    return f"/{posix[0].lower()}{posix[2:]}"


def _tools(git: GitExecutionContext, temporary: Path) -> _Tools:
    """Provision 2.14.2, copy it where `PRGS` points, export the legacy files and bind the native tools."""
    production = production_seams(Path(sys.executable))
    launches = _Launches(production.launch)
    starter = changelog_starter(_ROOT, admitted(_PIN, ADMITTED_PINS), resolve_budget(dict(os.environ)),
                                seams=dataclasses.replace(production, launch=launches))
    with starter() as invocation:
        prgs = temporary / "prgs"
        (prgs / "git-cliffs" / "current").mkdir(parents=True)
        shutil.copy2(invocation.executable, prgs / "git-cliffs" / "current" / "git-cliff.exe")
        pin = invocation.version
    empty = temporary / "empty.gitconfig"
    empty.write_bytes(b"")
    source = {name: value for name, value in os.environ.items() if name not in _CLEARED}
    environment = {**fixture_history.environment(source, empty), "PRGS": prgs.as_posix()}
    return _Tools(git, starter, launches, pin, _bash(git), temporary / "dev_workflow", environment)


def _versions(tools: _Tools) -> dict[str, str]:
    """Record the versions of Git, bash, Perl and git-cliff the recording ran."""
    def shell(command: str) -> str:
        completed = subprocess.run([str(tools.bash), "-c", command], capture_output=True, check=True, env=dict(tools.environment))  # noqa: S603 - Git for Windows' bash, a fixed command
        return completed.stdout.decode().strip()

    return {"git": ".".join(map(str, tools.git.version)), "bash": shell("echo $BASH_VERSION"), "perl": shell("perl -e 'print $^V'"),
            "git-cliff": tools.pin}


def _tag(record: TagRecord) -> RecordedTag:
    """Write a tag record as planning reads it, its tagger date as epoch seconds and offset minutes."""
    date = record.tagger_date
    tagger = None if date is None else [int(date.instant.timestamp()), int(date.offset.total_seconds()) // 60]
    return {"name": record.name, "type": record.object_type, "commit": record.commit, "object": record.tag_object,
            "annotation": record.annotation, "tagger": tagger}


def _observations(git: GitExecutionContext, root: Path) -> bytes:
    """Record what planning reads from Git: HEAD, every tag record and the commit graph HEAD reaches, in Git's order."""
    head = git.head_commit(cwd=root)
    graph = git.commit_graph(head, cwd=root)
    observed: Observations = {"head": head, "tags": [_tag(record) for record in git.tag_records(cwd=root)],
                              "graph": [" ".join((commit, *parents)) for commit, parents in graph.parents.items()]}
    return (json.dumps(observed, indent=1, ensure_ascii=False) + "\n").encode()


def _legacy(tools: _Tools, root: Path, name: str) -> bytes:
    """Run `update-changelog.sh latest` unchanged in the root and return the `CHANGELOG.md` it leaves."""
    environment = {**tools.environment, "PRJ_DIR": root.as_posix(), "PRJ_DIR_unix": _unix(root), "DEV_WORKFLOW_DIR": tools.legacy.as_posix(),
                   "HEADER_CHANGELOG_FILE": (root / HEADER_FILE).as_posix()}
    script = (tools.legacy / "update-changelog.sh").as_posix()
    completed = subprocess.run([str(tools.bash), script, "latest"], cwd=root, env=environment, capture_output=True, check=False)  # noqa: S603 - Git for Windows' bash and the frozen script
    if completed.returncode != 0:
        msg = f"update-changelog.sh latest failed with status {completed.returncode} in {name}: {completed.stderr.decode(errors='replace')[-2000:]}"
        raise RecorderError(msg)
    return (root / ROOT).read_bytes()


def _record_case(tools: _Tools, name: str, root: Path, recorded: MutableMapping[str, bytes]) -> tuple[Case, bytes]:
    """Record one case: its inputs, the engine's root and renders, the Git observations, then the legacy root."""
    inputs = {path: (root / path).read_bytes() for path in INPUTS if (root / path).is_file()}
    tools.launches.runs.clear()
    engine = plan_root(tools.starter, tools.starter(), tools.git, root)
    runs = list(tools.launches.runs)
    recorded[f"{name}/git.json"] = _observations(tools.git, root)
    legacy = _legacy(tools, root, name)
    for path, content in inputs.items():
        recorded[f"{name}/input/{stored(path)}"] = content
        (root / path).write_bytes(content)
    if ROOT not in inputs:
        (root / ROOT).unlink()
    recorded[f"{name}/{LEGACY_ROOT}"] = legacy
    recorded[f"{name}/{ENGINE_ROOT}"] = engine
    renders: list[Render] = []
    for number, (arguments, stdout) in enumerate(runs, start=1):
        recorded[f"{name}/cliff.{number}.txt"] = stdout
        renders.append({"arguments": list(arguments), "output": f"{name}/cliff.{number}.txt"})
    sys.stdout.write(f"{name}: {len(runs)} renders, legacy and engine roots {'equal' if legacy == engine else 'differ'}\n")
    case: Case = {"name": name, "inputs": sorted(inputs), "git": f"{name}/git.json", "legacy": f"{name}/{LEGACY_ROOT}",
                  "engine": f"{name}/{ENGINE_ROOT}", "renders": renders}
    return case, engine


def _requests(history: ReleaseHistoryResult, head: str) -> list[tuple[str, RenderRequest]]:
    """Name each range of the release history with the request planning makes for it: HEAD's, then each release's."""
    commits = {entry.boundary.name: entry.boundary.commit for entry in history.entries}
    selection = history.head
    target = RenderRequest(selection.range, None if selection.baseline is None else commits[selection.baseline], head, selection.commits)
    releases = zip((entry.boundary.name for entry in history.entries), render_requests(history, history.entries), strict=True)
    return [("head", target), *releases]


def _edited(text: str, edits: Sequence[tuple[str, str]]) -> str:
    """Apply each replacement to text holding its old form exactly once."""
    for old, new in edits:
        if text.count(old) != 1:
            msg = f"the shipped cliff.toml holds {old!r} {text.count(old)} times, not once"
            raise RecorderError(msg)
        text = text.replace(old, new)
    return text


def membership_configuration() -> str:
    """Return the shipped default with its four tag keys set, its body writing one commit ID per entry, and no comment line.

    The comments go, so the recorded configuration holds none of the shipped file's links.
    """
    shipped = _edited((_ROOT / _SHIPPED).read_bytes().replace(b"\r\n", b"\n").decode(), _TAG_KEYS)
    body, found = _BODY.subn(_ID_BODY, shipped, count=1)
    if found != 1:
        msg = "the shipped cliff.toml has no body to replace"
        raise RecorderError(msg)
    return _LEAD + _COMMENT.sub("", body)


def _membership(tools: _Tools, temporary: Path, recorded: MutableMapping[str, bytes]) -> Membership:
    """Render each range of the membership fixture with each ordering, beside the range's `git log` listing."""
    root = build_history(tools.git, temporary / MEMBERSHIP.name, MEMBERSHIP)
    history = tags.release_history(tools.git, cwd=root)
    requests = _requests(history, tools.git.head_commit(cwd=root))
    ranges: list[MembershipRange] = []
    for name, request in requests:
        span = request.target if request.baseline is None else f"{request.baseline}..{request.target}"
        listing = _run(tools.git, root, "log", "--format=%H%x1f%s", span)
        ranges.append({"name": name, "range": request.range, "baseline": request.baseline, "target": request.target,
                       "count": request.commits, "commits": [line.split("\x1f") for line in listing.splitlines()]})
    runs: list[MembershipRun] = []
    base = membership_configuration()
    for ordering, edits in _ORDERINGS:
        configuration = f"membership/cliff.{ordering}.toml"
        recorded[configuration] = _edited(base, edits).encode()
        (root / "cliff.toml").write_bytes(recorded[configuration])
        config = select_and_validate(root, pin=tools.pin)
        with private_copy(config) as copy:
            for name, request in requests:
                tools.launches.runs.clear()
                Renderer(tools.starter, tools.starter(), copy, {}, root=root, config=config).render(request)
                ((arguments, stdout),) = tools.launches.runs
                recorded[f"membership/{name}.{ordering}.txt"] = stdout
                runs.append({"range": name, "ordering": ordering, "configuration": configuration, "arguments": list(arguments),
                             "output": f"membership/{name}.{ordering}.txt"})
    excluded = [boundary.name for boundary in history.excluded]
    sys.stdout.write(f"membership: {len(ranges)} ranges, {len(runs)} renders, excluded {excluded}\n")
    return {"tags": tag_refs(tools.git, root), "excluded": excluded, "ranges": ranges, "runs": runs}


def record() -> tuple[Index, dict[str, bytes]]:
    """Build every frozen input, run both pipelines and the membership check, and return the index and the files."""
    recorded: dict[str, bytes] = {}
    with tempfile.TemporaryDirectory(prefix="llm-shared-parity-") as name:
        temporary = Path(name).resolve()
        git = evidence_git(dict(os.environ), checkout=_ROOT, temporary=temporary)
        tools = _tools(git, temporary)
        submodules = _export_legacy(git, tools.legacy)
        refs = _clone(git, temporary / "llm-shared")
        cases = [_record_case(tools, "llm-shared", temporary / "llm-shared", recorded)[0]]
        for history in HISTORIES:
            root = build_history(git, temporary / history.name, history)
            case, first = _record_case(tools, f"{history.name}.first", root, recorded)
            cases.append(case)
            (root / ROOT).write_bytes(first)
            cases.append(_record_case(tools, f"{history.name}.latest", root, recorded)[0])
        membership = _membership(tools, temporary, recorded)
        versions = _versions(tools)
    index: Index = {
        "format": 1, "recorded": datetime.now(UTC).astimezone().isoformat(timespec="seconds"), "pin": _PIN, "tools": versions,
        "frozen": {"commit": PARITY_COMMIT, "dev_workflow": submodules["dev_workflow"], "shcolors": submodules["shcolors"], "refs": refs},
        "sources": {source: source_digest((_ROOT / source).read_bytes()) for source in PARITY_SOURCES},
        "cases": cases, "membership": membership,
        "files": {path: hashlib.sha256(content).hexdigest() for path, content in sorted(recorded.items())},
    }
    return index, recorded


def main(argv: Sequence[str] | None = None) -> int:
    """Record the parity and membership files into `--output`; return 0, or 2 after one diagnostic on standard error."""
    parser = argparse.ArgumentParser(description="Record the legacy changelog and the engine's git-cliff outputs on frozen inputs.")
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args(argv)
    output = Path(arguments.output).resolve()
    try:
        index, recorded = record()
        replace_recording(output, index, recorded)
    except (RecorderError, *_FAILURES) as error:
        sys.stderr.write(f"parity recorder: {error}\n")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


# eof
