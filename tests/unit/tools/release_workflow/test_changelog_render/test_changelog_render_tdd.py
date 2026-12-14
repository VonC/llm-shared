"""One git-cliff run per selector range: exact arguments, one provisioning, the commit list, failures and reuse.

Step 6 of v0.14.0 changelog-management (design "git-cliff arguments and
release boundaries" and "Reading the commit list from git-cliff output";
decisions Q07, Q11 and Q26):

- The arguments are the design's, separate values, with the validated
  private copy at `-c`, `--` and the range as commit ids or the target
  alone; git-cliff reads the captured copy even when the project file
  changes before the child starts.
- The first render runs on the preflight's invocation and each further one
  provisions its own, as the `changelog` caller; an unused preflight is
  closed. A renderer rebound to another configuration and copy (Step 11's
  locked pass) renders with the new bytes, shares the cache and takes the
  unused preflight, which only it then closes.
- The release heading is discarded, the rest trimmed of blank lines; empty
  output is an empty list; another level-two heading outside fenced blocks,
  or a block left open, fails naming the configuration (status 2), while a
  `##` line inside a closed block stays as it is; a non-zero status, a
  timeout and output that is not UTF-8 fail with status 1, the range and
  git-cliff's error output.
- A render whose commits, configuration bytes and pin are unchanged is
  reused and provisions nothing; one changed configuration byte misses.
- One render runs through the real `GitCliffInvocation` over item 3's child
  fake: the outcome is read, the timeout given and the engine policy used.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, cast

import pytest

from tests.unit.tools.release_workflow.changelog_cliff_fake import (
    PIN,
    FakeStarter,
    Run,
    output,
)
from tests.unit.tools.release_workflow.git_cliff_children_fake import (
    Child,
    ProvisionWorld,
)
from tools.release_workflow.changelog import render
from tools.release_workflow.changelog.cliff_config import (
    ValidatedConfig,
    private_copy,
    select_and_validate,
)
from tools.release_workflow.changelog.render import (
    CALLER,
    RENDER_SECONDS,
    RenderedList,
    Renderer,
    RenderKey,
    RenderRequest,
    arguments,
    changelog_starter,
)
from tools.release_workflow.changelog.text import ChangelogError
from tools.release_workflow.git_cliff.budget import resolve_budget
from tools.release_workflow.git_cliff.invocation import engine_environment

if TYPE_CHECKING:
    from tools.release_workflow.git_cliff.provisioning import ProvisioningSeams

BASE = "1" * 40
TARGET = "2" * 40
REQUEST = RenderRequest("v0.13.0..HEAD", BASE, TARGET, 3)
CONFIG = ValidatedConfig("cliff.toml", b"[git]\n", ())
COPY = Path("C:/temp/llm-shared-cliff-x/cliff.toml")
ROOT = Path("C:/project")
NEVER = "^$"
FAILED, INVALID = 1, 2


def _renderer(tmp_path: Path, starter: FakeStarter, config: ValidatedConfig = CONFIG,
              cache: dict[RenderKey, RenderedList] | None = None) -> Renderer:
    """Build a renderer over the fake starter, its preflight and a private copy written in the test folder."""
    copy = tmp_path / "private" / "cliff.toml"
    copy.parent.mkdir(exist_ok=True)
    copy.write_bytes(config.content)
    return Renderer(starter, starter.preflight(), copy, {} if cache is None else cache, root=tmp_path, config=config)


def _failure(tmp_path: Path, run: Run) -> ChangelogError:
    """Render one scripted run that must fail, and return the failure."""
    renderer = _renderer(tmp_path, FakeStarter(runs=[run]))
    with pytest.raises(ChangelogError) as caught:
        renderer.render(REQUEST)
    return caught.value


def test_the_argument_vector_is_the_designs_with_the_range_as_commit_ids() -> None:
    """The vector is the design's, ending with `--` and `<baseline>..<target>`, or the target alone."""
    key = RenderKey(BASE, TARGET, "0" * 64, PIN)
    tags = ("--tag-pattern", NEVER, "--skip-tags", NEVER, "--ignore-tags", NEVER, "--count-tags", NEVER)
    assert arguments(COPY, ROOT, key) == ("-c", str(COPY), "-w", str(ROOT), "--strip", "all", *tags, "--", f"{BASE}..{TARGET}")
    assert arguments(COPY, ROOT, RenderKey(None, TARGET, "0" * 64, PIN))[-2:] == ("--", TARGET)


def test_a_render_runs_once_under_the_engine_policy_in_the_root(tmp_path: Path) -> None:
    """One run in the root, input closed, output captured, within the bound; the list keeps its key and count."""
    starter = FakeStarter()
    rendered = _renderer(tmp_path, starter).render(REQUEST)
    (request,) = starter.requests
    assert request.arguments == arguments(tmp_path / "private" / "cliff.toml", tmp_path, rendered.key)
    assert (request.cwd, request.stdin, request.output, request.deadline) == (tmp_path, "closed", "capture", RENDER_SECONDS)
    assert rendered == RenderedList(RenderKey(BASE, TARGET, CONFIG.sha256, PIN), "### Features\n- one\n", 3)


def test_first_child_reads_captured_copy(tmp_path: Path) -> None:
    """An edit of the project file after validation, before the child starts, never reaches git-cliff."""
    root = tmp_path / "project"
    root.mkdir()
    (root / "cliff.toml").write_bytes(b'[git]\nsort_commits = "oldest"\n')
    config = select_and_validate(root, pin=PIN)

    def edit() -> None:
        (root / "cliff.toml").write_bytes(b'[git]\nsort_commits = "newest"\nlimit_commits = 1\n')

    starter = FakeStarter(before_child=edit)
    with private_copy(config) as copy:
        Renderer(starter, starter.preflight(), copy, {}, root=root, config=config).render(REQUEST)
    assert starter.configs == [b'[git]\nsort_commits = "oldest"\n']
    assert (root / "cliff.toml").read_bytes() != starter.configs[0]


def test_the_first_render_runs_on_the_preflight_and_each_further_one_provisions_once(tmp_path: Path) -> None:
    """The preflight serves the first render; each further one provisions one invocation; every guard closes."""
    starter = FakeStarter()
    renderer = _renderer(tmp_path, starter)
    renderer.render(REQUEST)
    assert (starter.provisions, starter.ran_on) == (0, [starter.guards[0]])
    renderer.render(RenderRequest("v0.12.0..v0.13.0", None, BASE, 9))
    renderer.render(RenderRequest("v0.11.0..v0.12.0", None, "3" * 40, 4))
    assert (starter.provisions, starter.ran_on) == (2, starter.guards)
    assert all(guard.closed for guard in starter.guards)
    renderer.close()


def test_a_rebound_renderer_takes_the_new_configuration_and_the_unused_preflight(tmp_path: Path) -> None:
    """The locked pass's renderer: the new bytes and copy, the shared cache; the old one no longer closes the preflight."""
    starter = FakeStarter()
    cache: dict[RenderKey, RenderedList] = {}
    first = _renderer(tmp_path, starter, cache=cache)
    edited = ValidatedConfig("cliff.toml", b"[git]\n# edited\n", ())
    copy = tmp_path / "second" / "cliff.toml"
    copy.parent.mkdir()
    copy.write_bytes(edited.content)
    second = first.rebound(copy, edited)
    first.close()
    assert not starter.guards[0].closed
    rendered = second.render(REQUEST)
    assert rendered.key.config_sha256 == edited.sha256
    assert starter.configs == [edited.content]
    assert (starter.provisions, list(cache)) == (0, [rendered.key])
    second.close()
    assert starter.guards[0].closed


def test_an_unused_preflight_is_closed_once_and_a_used_one_stays_closed(tmp_path: Path) -> None:
    """Closing the renderer releases an unused preflight's guard, once, and provisions nothing."""
    starter = FakeStarter()
    renderer = _renderer(tmp_path, starter)
    assert not starter.guards[0].closed
    renderer.close()
    renderer.close()
    assert starter.guards[0].closed
    assert starter.provisions == 0


def test_the_production_starter_provisions_as_the_changelog_caller(monkeypatch: pytest.MonkeyPatch) -> None:
    """The production starter calls item 3's provisioning with the caller name `changelog`."""
    calls: list[tuple[object, ...]] = []
    started = FakeStarter().preflight()

    def provision(*args: object, seams: object, caller: str) -> object:
        calls.append((*args, seams, caller))
        return started

    monkeypatch.setattr(render, "provision", provision)
    budget = resolve_budget({})
    seams = cast("ProvisioningSeams", object())
    starter = changelog_starter(ROOT, None, budget, seams=seams)
    assert starter() is started
    assert calls == [(ROOT, None, budget, seams, CALLER)]
    assert CALLER == "changelog"


@pytest.mark.parametrize(("stdout", "expected"), [
    (output("### Features", "- one", "", "### Fixes", "- two", "", ""), "### Features\n- one\n\n### Fixes\n- two\n"),
    (b"\n\n## [unreleased] - \r\n\r\n### Features\r\n- one\r\n\r\n", "### Features\n- one\n"),
    (b"### Features\n- one", "### Features\n- one\n"),
    (b"  \n### Features\n- lone \r stays\n \t\n", "### Features\n- lone \r stays\n"),
    (b"", ""),
    (b"\n \n", ""),
    (output(), ""),
    (b"## [v1.0.0] - 2026-12-01 - x", ""),
])
def test_the_release_heading_is_discarded_and_the_list_trimmed(tmp_path: Path, stdout: bytes, expected: str) -> None:
    """The first non-blank level-two line goes, CRLF reads as LF, blank lines are trimmed; no output is no list."""
    assert _renderer(tmp_path, FakeStarter(runs=[Run(stdout)])).render(REQUEST).content == expected


def test_another_level_two_heading_fails_naming_the_configuration(tmp_path: Path) -> None:
    """A second level-two heading fails with status 2 naming the configuration, the line and the range."""
    error = _failure(tmp_path, Run(output("### Features", "- one", "## [v0.9.0] - 2026-01-01 - older", "- two")))
    assert error.exit_code == INVALID
    assert str(error).startswith("cliff.toml: the template rendered another level-two heading at line 5 of the output for "
                                 "range v0.13.0..HEAD: '## [v0.9.0] - 2026-01-01 - older'")
    assert "one release per run" in str(error)


def test_a_fenced_level_two_line_is_kept_and_one_after_the_fence_still_fails(tmp_path: Path) -> None:
    """A `##` line inside a closed fenced block survives byte for byte; a real one after the block still fails."""
    fenced = ("### Features", "- one", "```text", "## [v0.9.0] - quoted", "```")
    rendered = _renderer(tmp_path, FakeStarter(runs=[Run(output(*fenced))])).render(REQUEST)
    assert rendered.content == "### Features\n- one\n```text\n## [v0.9.0] - quoted\n```\n"
    error = _failure(tmp_path, Run(output(*fenced, "## [v0.8.0] - real")))
    assert error.exit_code == INVALID
    assert "another level-two heading at line 8 of the output for range v0.13.0..HEAD: '## [v0.8.0] - real'" in str(error)


def test_a_fenced_block_left_open_fails_naming_the_configuration_and_the_line(tmp_path: Path) -> None:
    """A fenced block the output never closes fails with status 2 naming the configuration, the range and the line."""
    error = _failure(tmp_path, Run(output("- one", "```text", "## hidden")))
    assert error.exit_code == INVALID
    assert str(error).startswith("cliff.toml: the git-cliff output for range v0.13.0..HEAD leaves a fenced code block "
                                 "open; output:4: a fenced code block opens here and never closes")


def test_a_second_heading_with_no_first_one_fails_too(tmp_path: Path) -> None:
    """A level-two heading that is not the first non-blank line fails too."""
    assert "at line 2 of the output" in str(_failure(tmp_path, Run(b"- one\n## two\n")))


def test_a_failed_run_gives_status_1_with_the_range_and_error_output(tmp_path: Path) -> None:
    """A non-zero status fails with status 1, the range, the configuration and git-cliff's error output."""
    error = _failure(tmp_path, Run(b"partial", status=3, stderr=b"ERROR git-cliff: bad template\r\n"))
    assert error.exit_code == FAILED
    assert str(error) == ("git-cliff 2.14.2 failed with status 3 rendering range v0.13.0..HEAD with cliff.toml: "
                          "ERROR git-cliff: bad template; rerun once the cause is fixed")


def test_a_failed_run_without_error_output_says_so(tmp_path: Path) -> None:
    """A failed run with an empty error output says so."""
    assert "with cliff.toml: no error output; rerun" in str(_failure(tmp_path, Run(status=1)))


def test_a_timeout_gives_status_1_with_the_range(tmp_path: Path) -> None:
    """A timeout fails with status 1, the bound and the range, undecodable error bytes escaped."""
    error = _failure(tmp_path, Run(status=1, stderr=b"\xff late", timed_out=True))
    assert error.exit_code == FAILED
    assert str(error) == ("git-cliff 2.14.2 did not end within 120 s rendering range v0.13.0..HEAD with cliff.toml: "
                          "\\xff late; rerun once the cause is fixed")


def test_output_that_is_not_utf8_gives_status_1(tmp_path: Path) -> None:
    """Output that is not UTF-8 fails with status 1 naming its first bad byte."""
    error = _failure(tmp_path, Run(b"### F\n- caf\xe9\n", stderr=b"warn"))
    assert error.exit_code == FAILED
    assert str(error).startswith("git-cliff 2.14.2 wrote output that is not UTF-8 at byte 12 rendering range v0.13.0..HEAD with cliff.toml: warn")


def test_a_reused_render_provisions_nothing_and_a_changed_configuration_byte_misses(tmp_path: Path) -> None:
    """Equal commits, configuration bytes and pin reuse a render across renderers; one more byte runs again."""
    cache: dict[RenderKey, RenderedList] = {}
    starter = FakeStarter()
    first = _renderer(tmp_path, starter, cache=cache)
    rendered = first.render(REQUEST)
    assert first.render(RenderRequest("v0.13.0..v0.14.0", BASE, TARGET, 3)) is rendered
    second = _renderer(tmp_path, starter, cache=cache)
    assert second.render(REQUEST) is rendered
    assert (starter.provisions, len(starter.requests)) == (0, 1)
    second.close()
    changed = ValidatedConfig("cliff.toml", b"[git]\n\n", ())
    third = _renderer(tmp_path, starter, config=changed, cache=cache)
    assert third.render(REQUEST).key.config_sha256 == changed.sha256
    assert (len(starter.requests), len(cache)) == (2, 2)


def test_render_through_real_invocation(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Through item 3's invocation and child fake: outcome read, bound given, engine policy applied, timeout failing."""
    world = ProvisionWorld.build(tmp_path, monkeypatch)
    world.install()
    world.run_output = lambda _request: (0, output("### Features", "- real"))
    starter = changelog_starter(world.layout.tooling_root, world.pin, resolve_budget({}), seams=world.seams())
    root = tmp_path / "project"
    copy = tmp_path / "copy.toml"
    copy.write_bytes(CONFIG.content)
    renderer = Renderer(starter, starter(), copy, {}, root=root, config=CONFIG)
    assert renderer.render(REQUEST).content == "### Features\n- real\n"
    world.children.script("run", Child(hang=True))
    with pytest.raises(ChangelogError, match="did not end within 120 s") as caught:
        renderer.render(RenderRequest("v0.12.0..v0.13.0", None, BASE, 2))
    assert caught.value.exit_code == FAILED
    first, second = (launched.request for launched in world.children.of("run"))
    assert first.arguments == arguments(copy, root, RenderKey(BASE, TARGET, CONFIG.sha256, world.pin.version))
    assert (first.cwd, first.deadline, first.stdin) == (root, RENDER_SECONDS, "closed")
    assert first.environment == engine_environment()
    assert second.arguments[-1] == BASE


# eof
