"""What the parity recorder and its replay tests share: the frozen commit, the recorded layout and the planning call.

Step 12 of v0.14.0 changelog-management (design "Parity with dev_workflow on
frozen inputs"; plan decision Q03). The recorder writes these values, the
replay tests read them back:

- `PARITY_COMMIT` is llm-shared's frozen commit, the `prepare for v0.14.0
  release` commit whose `version.txt` holds `0.14.0-SNAPSHOT`.
- `PARITY_SOURCES` are the project-relative files whose behavior the
  recordings stand for; the index holds their SHA-256 with CRLF read as LF.
- `RECORDED` is the committed recording folder, `INDEX` its index file, and
  `INPUTS` the root files a case records as its inputs when they exist.
- `stored` names a recorded copy: a Markdown name gains `.txt`, as the two
  roots are `legacy.txt` and `engine.txt`, because the repository's
  Markdown check lints every tracked `.md` file and recorded bytes must stay
  as recorded (code review round 2).
- `placeholders` writes a git-cliff argument vector without its two
  machine-specific paths: the private configuration copy after `-c` becomes
  `<config>` and the root after `-w` becomes `<root>`.
- The typed dictionaries give the shape of `index.json` and of each case's
  `git.json`, the Git observations planning reads: HEAD, the tag records
  (the tagger date as epoch seconds and offset minutes) and the commit graph
  as `rev-list --parents` lines, children first. `load_index` reads the
  committed index.
- `plan_root` plans an ordinary run as Step 11's first pass does, with the
  real starter in the recorder and the fake one in the replay, and returns
  the root the plan writes, so both sides plan through one call.

Code review round 1 moved here what the recorder does to its output folder,
so the tests can check it without the native tools:

- `committed_refs` gives the committed recording's frozen tag refs, which
  every later recording fetches and must find unchanged, whatever folder it
  writes to; only the first recording, with no committed index, takes the
  tags the frozen commit reaches in the checkout.
- `listing_errors` reports what differs between an index's file list and a
  folder, and `replace_recording` writes a new recording beside the previous
  one, checks it against its index, then swaps the two folders, so a failed
  write leaves the previous recording as it was. It refuses an existing
  folder that holds no index or a file its index does not list, rather than
  delete that file.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING, TypedDict, cast

from tests.unit.tools.release_workflow.changelog_support import PlanningSources
from tests.unit.tools.release_workflow.version_support import project_identity
from tools.release_workflow.changelog.cliff_config import (
    private_copy,
    select_and_validate,
)
from tools.release_workflow.changelog.inputs import HEADER_FILE, read_inputs
from tools.release_workflow.changelog.legacy_rules import LEGACY_FILE
from tools.release_workflow.changelog.placement import ROOT
from tools.release_workflow.changelog.planning import (
    ChangelogRequest,
    plan_generated,
)
from tools.release_workflow.changelog.render import Renderer
from tools.release_workflow.configuration import load_configuration

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

    from tools.release_workflow.changelog.render import GitCliffStarter
    from tools.release_workflow.git import GitExecutionContext
    from tools.release_workflow.git_cliff.invocation import GitCliffInvocation

PARITY_COMMIT = "cb525363238b242ee1e5f189b1b762d4fb309f06"
PARITY_SOURCES = ("tools/release_workflow/changelog/render.py", "tools/release_workflow/changelog/compose.py",
                  "tools/release_workflow/changelog/rules.py", "tools/release_workflow/changelog/cliff.toml")
RECORDED = Path(__file__).resolve().parent / "test_changelog_parity" / "recorded"
INDEX = "index.json"
INPUTS = ("version.txt", HEADER_FILE, ROOT, LEGACY_FILE)
CONFIG_VALUE = "<config>"
ROOT_VALUE = "<root>"
_REPLACED = {"-c": CONFIG_VALUE, "-w": ROOT_VALUE}
LEGACY_ROOT = "legacy.txt"
ENGINE_ROOT = "engine.txt"


class RecorderError(RuntimeError):
    """A frozen input, a native run or the output folder is not what the recording needs."""


class Render(TypedDict):
    """One git-cliff run of a case: its argument vector with placeholders and its recorded output file."""

    arguments: list[str]
    output: str


class Case(TypedDict):
    """One frozen input: its recorded input files, Git observations, both roots and the engine's renders."""

    name: str
    inputs: list[str]
    git: str
    legacy: str
    engine: str
    renders: list[Render]


class FrozenRef(TypedDict):
    """One tag ref of a recorded repository: its name, its object ID and the commit it peels to."""

    name: str
    object: str
    commit: str


class Frozen(TypedDict):
    """llm-shared's frozen commit, the dev_workflow and color-helper commits it records, and the tag refs of its clone."""

    commit: str
    dev_workflow: str
    shcolors: str
    refs: list[FrozenRef]


class MembershipRange(TypedDict):
    """One range of the membership fixture's release history, as planning requests it, with its `git log` listing."""

    name: str
    range: str
    baseline: str | None
    target: str
    count: int
    commits: list[list[str]]


class MembershipRun(TypedDict):
    """One render of a membership range with one ordering: its configuration, argument vector and output files."""

    range: str
    ordering: str
    configuration: str
    arguments: list[str]
    output: str


class Membership(TypedDict):
    """The membership fixture's tag refs, the tags the selector left out, its ranges and its renders."""

    tags: list[FrozenRef]
    excluded: list[str]
    ranges: list[MembershipRange]
    runs: list[MembershipRun]


class Index(TypedDict):
    """The recording's index: its date, pin, tools, frozen inputs, source digests, cases, membership and file digests."""

    format: int
    recorded: str
    pin: str
    tools: dict[str, str]
    frozen: Frozen
    sources: dict[str, str]
    cases: list[Case]
    membership: Membership
    files: dict[str, str]


class RecordedTag(TypedDict):
    """One tag record as planning read it; the tagger date is `[epoch seconds, offset minutes]` or `None`."""

    name: str
    type: str
    commit: str
    object: str | None
    annotation: str | None
    tagger: list[int] | None


class Observations(TypedDict):
    """What planning read from Git: HEAD, every tag record, and the commit graph as `rev-list --parents` lines."""

    head: str
    tags: list[RecordedTag]
    graph: list[str]


def placeholders(arguments: Sequence[str]) -> tuple[str, ...]:
    """Return the argument vector with the values of `-c` and `-w` written as their placeholders."""
    return tuple(_REPLACED.get(arguments[index - 1], argument) if index else argument for index, argument in enumerate(arguments))


def stored(name: str) -> str:
    """Return the recorded name of a copy of a project file: a Markdown name gains `.txt`."""
    return f"{name}.txt" if name.endswith(".md") else name


def load_index(folder: Path = RECORDED) -> Index:
    """Read the index of a recording folder, the committed one by default."""
    return cast("Index", json.loads((folder / INDEX).read_text(encoding="utf-8")))


def committed_refs(folder: Path = RECORDED) -> list[FrozenRef] | None:
    """Return the frozen tag refs of the committed recording, or of another folder, or `None` before its first recording."""
    return load_index(folder)["frozen"]["refs"] if (folder / INDEX).is_file() else None


def recorded_files(folder: Path) -> set[str]:
    """Return the files of a recording folder as POSIX paths relative to it, its index left out."""
    return {path.relative_to(folder).as_posix() for path in folder.rglob("*") if path.is_file()} - {INDEX}


def listing_errors(files: Mapping[str, str], folder: Path) -> list[str]:
    """Report each file of the folder the list leaves out, each listed file missing, and each file with another SHA-256."""
    present = recorded_files(folder)
    errors = [f"{path} is not listed" for path in sorted(present - set(files))]
    errors += [f"{path} is missing" for path in sorted(set(files) - present)]
    return errors + [f"{path} has another SHA-256" for path in sorted(present & set(files))
                     if hashlib.sha256((folder / path).read_bytes()).hexdigest() != files[path]]


def _check_replaceable(output: Path) -> bool:
    """Return whether a previous recording exists, refusing a folder without an index or with a file it does not list.

    Raises:
        RecorderError: The folder holds no index, or a file its index does not list.
    """
    if not output.exists():
        return False
    if not (output / INDEX).is_file():
        msg = f"{output} exists and holds no {INDEX}: refusing to replace it"
        raise RecorderError(msg)
    unlisted = sorted(recorded_files(output) - set(load_index(output)["files"]))
    if unlisted:
        msg = f"{output} holds files its {INDEX} does not list, which a new recording would delete: {unlisted}"
        raise RecorderError(msg)
    return True


def replace_recording(output: Path, index: Index, recorded: Mapping[str, bytes]) -> None:
    """Write the recording beside `output`, check it against its index, then put it in place of any previous one.

    The previous recording stays as it was until the new one is complete and checked, and is put back if the
    swap fails; the new folder is removed on any failure.

    Raises:
        RecorderError: The output cannot be replaced, or the written files differ from the index.
    """
    previous = _check_replaceable(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    staged = Path(tempfile.mkdtemp(prefix=f".{output.name}.new-", dir=output.parent))
    try:
        for relative, content in recorded.items():
            path = staged / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        (staged / INDEX).write_text(json.dumps(index, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        errors = listing_errors(index["files"], staged)
        if errors:
            msg = f"the written recording differs from its {INDEX}: {errors}"
            raise RecorderError(msg)
        if not previous:
            staged.replace(output)
            return
        kept = staged.with_name(staged.name.replace(".new-", ".old-", 1))
        output.replace(kept)
        try:
            staged.replace(output)
        except OSError:
            kept.replace(output)
            raise
        shutil.rmtree(kept)
    finally:
        if staged.exists():
            shutil.rmtree(staged)


def plan_root(starter: GitCliffStarter, preflight: GitCliffInvocation, git: GitExecutionContext, root: Path) -> bytes:
    """Plan an ordinary run of the project at `root` as Step 11's first pass does and return the root it writes or keeps.

    Raises:
        AssertionError: The plan neither writes nor keeps a root.
    """
    identity = project_identity(root)
    inputs = read_inputs(PlanningSources(identity, load_configuration(identity), git), fresh_settings=False)
    config = select_and_validate(root, pin=preflight.version)
    with private_copy(config) as copy:
        renderer = Renderer(starter, preflight, copy, {}, root=root, config=config)
        try:
            plan = plan_generated(inputs, ChangelogRequest(), renderer)
        finally:
            renderer.close()
    written = next((write.new for write in plan.writes if write.path == ROOT), inputs.files.get(ROOT))
    if written is None:
        msg = f"the plan of {root.name} leaves no {ROOT}"
        raise AssertionError(msg)
    return written


# eof
