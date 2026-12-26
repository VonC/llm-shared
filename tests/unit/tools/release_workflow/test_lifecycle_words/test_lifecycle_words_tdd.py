"""Check what each word of `pre` means, what is refused, and how the dispatcher passes the words on.

Step 5 of v0.14.0 build-release-lifecycle: one case for each row of the
design's word table, engine options in every position, build arguments kept in
order and spelling, unsafe characters named in the refusal, and the length
limit. `cli.main` reads the same tokens through the scanner for `pre` only.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tools.release_workflow import cli
from tools.release_workflow.lifecycle.handoff import SIZE_LIMIT, HandoffError
from tools.release_workflow.lifecycle.words import (
    FLAGS,
    VALUED,
    BuildKind,
    BuildWords,
    WordsError,
    pre_tokens,
    scan,
)
from tools.release_workflow.results import OperationResult
from tools.release_workflow.runtime_identity import RuntimeIdentity

if TYPE_CHECKING:
    from pathlib import Path

    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow.invocation import InvocationContext

_INVALID = 2
_ORDINARY, _RELEASE, _SNAPSHOT = BuildKind.ORDINARY, BuildKind.RELEASE, BuildKind.SNAPSHOT


@pytest.mark.parametrize(("tokens", "expected"), [
    ([], BuildWords(_ORDINARY)),
    (["-k", "x y"], BuildWords(_ORDINARY, arguments=("-k", "x y"))),
    (["minor"], BuildWords(_ORDINARY, arguments=("minor",))),
    (["REL", "--", "--accept", ""], BuildWords(_ORDINARY, arguments=("REL", "--", "--accept", ""))),
    (["rel"], BuildWords(_RELEASE)),
    (["-x", "rel", "-k", "a"], BuildWords(_RELEASE, arguments=("-x", "-k", "a"))),
    (["prj_error"], BuildWords(_ORDINARY, must_fail=True)),
    (["rel", "prj_error", "-x"], BuildWords(_RELEASE, must_fail=True, arguments=("-x",))),
    (["snap"], BuildWords(_SNAPSHOT)),
    (["snap", "minor"], BuildWords(_SNAPSHOT, "minor")),
    (["snap", "0.16.0-SNAPSHOT"], BuildWords(_SNAPSHOT, "0.16.0-SNAPSHOT")),
])
def test_each_form_has_one_meaning(tokens: list[str], expected: BuildWords) -> None:
    """The accepted rows of the design's word table."""
    assert scan(tokens) == expected


@pytest.mark.parametrize(("tokens", "message"), [
    (["snap", "rel"], "'snap' takes a level at most"),
    (["snap", "prj_error"], "'snap' takes a level at most"),
    (["snap", "-x"], "'snap' takes a level at most"),
    (["minor", "snap"], "'snap' takes a level at most"),
    (["snap", "minor", "minor"], "'snap' takes a level at most"),
    (["snap", "0.16.0"], "'snap' takes a level at most"),
    (["snap", "01.6.0-SNAPSHOT"], "'snap' takes a level at most"),
    (["rel", "-x", "rel"], "'rel' is given twice"),
    (["snap", "snap"], "'snap' is given twice"),
    (["prj_error", "prj_error"], "'prj_error' is given twice"),
    (["rel_title", "My title"], "version.txt only"),
    (["rel", "rel_title=A title"], "version.txt only"),
])
def test_contradictory_or_dropped_words_are_refused(tokens: list[str], message: str) -> None:
    """The refused rows, with the status of an input failure."""
    with pytest.raises(WordsError, match=message) as caught:
        scan(tokens)
    assert caught.value.exit_code == _INVALID


@pytest.mark.parametrize("position", range(4))
def test_engine_options_are_read_wherever_they_sit(position: int) -> None:
    """A value goes with its option, in both spellings, and the build arguments close up."""
    tokens = ["rel", "-k", "x y"]
    options = ["--non-interactive", "--invocation", "0123456789abcdef", "--admission-file=a.json"]
    tokens[position:position] = options
    assert scan(tokens) == BuildWords(_RELEASE, arguments=("-k", "x y"), options=tuple(options))


def test_a_level_follows_snap_across_an_option() -> None:
    """An option between both belongs to neither."""
    assert scan(["snap", "--input-stdin", "major"]) == BuildWords(_SNAPSHOT, "major", options=("--input-stdin",))


def test_an_option_value_is_never_a_word_or_a_checked_argument() -> None:
    """A root named like a word, or holding an operator, is still a path."""
    assert scan(["--project-root", "rel", "--input-file", "a&b"]).kind is _ORDINARY


@pytest.mark.parametrize("character", '&|<>^%!"')
def test_an_unsafe_character_is_refused_by_name(character: str) -> None:
    """The message holds the token."""
    token = f"a{character}b"
    with pytest.raises(WordsError) as caught:
        scan(["-k", token])
    assert repr(token) in str(caught.value)


def test_the_arguments_are_quoted_for_the_gate() -> None:
    """Each one between quotes; its last backslashes cannot escape the closing quote."""
    assert scan(["-k", "x y", "", "C:\\d\\", "a\\b"]).build_params == '"-k" "x y" "" "C:\\d\\\\" "a\\b"'


def test_the_length_limit_covers_the_quotes() -> None:
    """An argument between quotes takes two characters for each quote."""
    longest = "a" * (SIZE_LIMIT - 4)
    assert scan([longest]).arguments == (longest,)
    with pytest.raises(HandoffError, match="build_params is too long"):
        scan([longest + "a"])


@pytest.mark.parametrize(("argv", "expected"), [
    (["pre", "-k", "a"], ("-k", "a")),
    (["--project-root", "pre", "--non-interactive", "pre", "rel"], ("--project-root", "pre", "--non-interactive", "rel")),
    (["pre"], ()), (["versions", "pre"], None), ([], None), (["--project-root", "pre"], None), (["-k", "pre"], None),
])
def test_only_the_command_pre_is_scanned(argv: list[str], expected: tuple[str, ...] | None) -> None:
    """The command is the first token that is neither an option nor its value."""
    assert pre_tokens(argv) == expected


def test_the_engine_options_agree_with_the_dispatcher() -> None:
    """The scanner knows every option the dispatcher's table gives to `pre`, and no option of another command."""
    table = {f"--{name}" for name, commands in cli._OPTIONS.items() if "pre" in commands.split(", ")}
    others = {f"--{name}" for name in cli._OPTIONS} - table
    assert table <= FLAGS | VALUED
    assert not others & (FLAGS | VALUED)
    assert {f"--{name}" for name in cli._FLAGS} & (FLAGS | VALUED) <= FLAGS


@pytest.mark.usefixtures("read_only_git")
def test_the_dispatcher_passes_words_and_options_on(git_sandbox: GitSandbox, monkeypatch: pytest.MonkeyPatch) -> None:
    """Arguments `argparse` would refuse reach the handler, which scans the same words from them."""
    monkeypatch.setattr(cli, "stdin_is_console", lambda: False)
    received: list[InvocationContext] = []

    def handler(context: InvocationContext) -> OperationResult:
        received.append(context)
        return OperationResult()

    argv = ["pre", "--project-root", str(git_sandbox.home / "B"), "-k", "x y", "--allow-unrelated-dirty", "rel", "--accept", "--", "-x"]
    registry = {"pre": cli.Handler(handler, validate_arguments=lambda _tokens: None, options=frozenset({"allow-unrelated-dirty"}))}
    assert cli.main(argv, entry_kind="explicit-batch", original_cwd=git_sandbox.home,
                    runtime=RuntimeIdentity(git_sandbox.home, "venvs/prepared"), environment=git_sandbox.environment, handlers=registry) == 0
    request = received[0].request
    assert (request.allow_unrelated_dirty, request.accept) == (True, False)
    assert scan(received[0].operation) == BuildWords(_RELEASE, arguments=("-k", "x y", "--accept", "--", "-x"))


@pytest.mark.parametrize(("tokens", "message"), [
    (["rel", "rel"], "'rel' is given twice"),
    (["rel"], "An explicit project root is required"),
    (["rel", "--invocation", "ABC"], "Invalid --invocation 'ABC'"),
    (["--invocation"], "expected one argument"),
    (["--non-interactive=yes"], "ignored explicit argument"),
    (["--invocation", "a", "--invocation", "a"], "Conflicting repeated --invocation"),
])
def test_the_dispatcher_refuses_before_any_read(tokens: list[str], message: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Status 2 with the shipped registry, whichever check comes first."""
    assert cli.main(["pre", *tokens], entry_kind="explicit-batch", original_cwd=tmp_path) == _INVALID
    assert message in capsys.readouterr().err


# eof
