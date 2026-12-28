"""A new title and new notes in the same write of `version.txt` as its new version.

Step 12 of v0.14.0 build-release-lifecycle. The text is part of the plan, so a
caller that recorded the plan applies that text or nothing.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.version_support import (
    BOM,
    TARGET,
    Faults,
    version_project,
)
from tools.release_workflow.artifacts import prepare_artifacts
from tools.release_workflow.operation_lock import OperationLock
from tools.release_workflow.sources.anchor import parse_document
from tools.release_workflow.sources.model import VersionToken
from tools.release_workflow.version_transition import (
    LifecycleOwnership,
    ReplacedText,
    TransitionError,
    TransitionOutcome,
    apply_version_plan,
    plan_transition,
    set_versions,
)

if TYPE_CHECKING:
    from tests.unit.tools.release_workflow.acceptance_support import LockFacts
    from tests.unit.tools.release_workflow.git_test_support import GitSandbox
    from tools.release_workflow.sources.model import VersionInputs

_BEFORE = b"0.13.0 -- Old\n\nOld notes\n"
_BOTH = ReplacedText("New", ("", "- one", "", "- two"))
_INVALID = 2


@pytest.fixture
def inputs(git_sandbox: GitSandbox) -> VersionInputs:
    """A project with a title and notes in `version.txt` and one more source."""
    return version_project(git_sandbox, {"version.txt": _BEFORE, "package.json": b'{\n  "name": "a",\n  "version": "0.13.0"\n}\n'})


@pytest.mark.parametrize(("text", "before", "after"), [
    (ReplacedText(), _BEFORE, _BEFORE),
    (ReplacedText("New"), _BEFORE, b"0.13.0 -- New\n\nOld notes\n"),
    (ReplacedText(" New\t1 "), _BEFORE, b"0.13.0 --  New\t1 \n\nOld notes\n"),
    (ReplacedText(notes=("new",)), _BEFORE, b"0.13.0 -- Old\nnew\n"),
    (_BOTH, _BEFORE, b"0.13.0 -- New\n\n- one\n\n- two\n"),
    (_BOTH, b"0.13.0 -- Old\r\nnotes\n", b"0.13.0 -- New\r\n\r\n- one\r\n\r\n- two\r\n"),
    (ReplacedText("New"), b"0.13.0", b"0.13.0 -- New"),
    (ReplacedText("New"), b"0.13.0 -- Old\r\nmixed\nnotes\r\n", b"0.13.0 -- New\r\nmixed\nnotes\r\n"),
    (ReplacedText(notes=("one",)), b"0.13.0", b"0.13.0\none\n"),
    (_BOTH, BOM + _BEFORE, BOM + b"0.13.0 -- New\n\n- one\n\n- two\n"),
    (ReplacedText("Été"), _BEFORE, "0.13.0 -- Été\n\nOld notes\n".encode()),
])
def test_the_text_changes_and_everything_else_stays(text: ReplacedText, before: bytes, after: bytes) -> None:
    """The token, the byte-order mark and the line ending are those of the file; the note lines get that ending."""
    assert text.apply(before) == after


def test_the_version_and_the_text_are_one_write(inputs: VersionInputs, lock_facts: LockFacts) -> None:
    """The file is replaced once, last, with the token, the title and the notes."""
    faults = Faults(inputs.artifacts.home)
    result = set_versions(inputs, TARGET, ports=faults.ports(lock_facts.probe), text=_BOTH)
    path = inputs.project.root / "version.txt"
    assert result.outcome is TransitionOutcome.APPLIED
    assert path.read_bytes() == b"0.14.0 -- New\n\n- one\n\n- two\n"
    document = parse_document(path.read_bytes())
    assert (document.token, document.title) == (TARGET, "New")
    assert plan_transition(inputs, TARGET).edits == ()


def test_a_plan_without_a_text_is_the_same_as_before(inputs: VersionInputs) -> None:
    """Only the token changes."""
    plan = plan_transition(inputs, TARGET)
    assert plan == plan_transition(inputs, TARGET, text=None)
    assert plan.edits[0].new + plan.edits[1].new == b"".join(edit.capture.original.replace(b"0.13.0", b"0.14.0") for edit in plan.edits
                                                             if edit.capture.original is not None)


def test_a_text_without_a_new_version_is_refused(inputs: VersionInputs) -> None:
    """There is no write of `version.txt` to carry it."""
    with pytest.raises(TransitionError, match=r"version\.txt already holds 0\.13\.0") as caught:
        plan_transition(inputs, VersionToken.parse("0.13.0"), text=_BOTH)
    assert caught.value.exit_code == _INVALID


@pytest.mark.parametrize("applied", [None, ReplacedText("Another")])
def test_a_recorded_plan_is_applied_with_its_own_text(inputs: VersionInputs, lock_facts: LockFacts, applied: ReplacedText | None) -> None:
    """Another text, or none, is another plan: nothing is written; the recorded one is."""
    plan = plan_transition(inputs, TARGET, text=_BOTH)
    lock = OperationLock(prepare_artifacts(inputs.artifacts, inputs.git), probe=lock_facts.probe).acquire()
    ports = Faults(inputs.artifacts.home).ports(lock_facts.probe)
    ownership = LifecycleOwnership(lock, "release-0.14.0")
    with pytest.raises(TransitionError, match=r"the plan holds another text for version\.txt"):
        apply_version_plan(inputs, plan, lifecycle=ownership, ports=ports, text=applied)
    assert (inputs.project.root / "version.txt").read_bytes() == _BEFORE
    assert apply_version_plan(inputs, plan, lifecycle=ownership, ports=ports, text=_BOTH).outcome is TransitionOutcome.APPLIED
    assert (inputs.project.root / "version.txt").read_bytes().startswith(b"0.14.0 -- New\n")


# eof
