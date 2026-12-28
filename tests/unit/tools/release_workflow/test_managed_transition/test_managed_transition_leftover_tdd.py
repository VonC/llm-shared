"""Prove which lifecycle evidence lets a writer go on: finished transactions only.

Step 2 of v0.14.0 build-release-lifecycle. A finished release keeps its evidence
until its own cleanup, so a writer that knows it is finished goes past it and
leaves it in place. A pending or unknown transaction still stops the writer, and
the standalone rules of version-sources and changelog-management are unchanged.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from tests.unit.tools.release_workflow.managed_transition_support import (
    CHANGELOG_EVIDENCE,
    ManagedProject,
    Recorder,
    changelog_manifest,
    managed_project,
)
from tests.unit.tools.release_workflow.version_support import (
    EVIDENCE_NAME,
    declare_evidence,
)
from tools.release_workflow.managed_evidence import STANDALONE, EvidenceState
from tools.release_workflow.managed_transition import TransitionError, check_leftover

if TYPE_CHECKING:
    from pathlib import Path

_FINISHED = "20261216T101502-8f3c2a91d04e7b65"
_PENDING = "20261217T090000-00112233445566ff"
_KNOWN = frozenset({_FINISHED})


@pytest.fixture
def project(tmp_path: Path) -> ManagedProject:
    """Give a project with an empty prepared home."""
    return managed_project(tmp_path, {})


def _check(project: ManagedProject, owner: str = STANDALONE, finished: frozenset[str] = _KNOWN) -> tuple[str, ...]:
    """Run the check of one writer that knows the finished transactions."""
    return check_leftover(project.declaration, owner, Recorder(project.home).ports(), finished=finished)


@pytest.mark.parametrize("state", list(EvidenceState))
def test_evidence_of_a_finished_transaction_stays_and_stops_nobody(project: ManagedProject, state: EvidenceState) -> None:
    """In either domain and whatever its last state: the record decides, not the manifest."""
    kept = [declare_evidence(project.home, name, changelog_manifest(_FINISHED, state)) for name in (CHANGELOG_EVIDENCE, EVIDENCE_NAME)]
    before = [(path / "manifest.json").read_bytes() for path in kept]
    assert _check(project) == ()
    assert _check(project, owner=_PENDING) == ()
    assert [(path / "manifest.json").read_bytes() for path in kept] == before


@pytest.mark.parametrize("finished", [_KNOWN, frozenset[str]()])
def test_a_pending_or_unknown_transaction_stops_a_writer(project: ManagedProject, finished: frozenset[str]) -> None:
    """Status 2 names the transaction, also beside a finished one."""
    evidence = declare_evidence(project.home, CHANGELOG_EVIDENCE, changelog_manifest(_PENDING, EvidenceState.COMPLETE))
    if finished:
        declare_evidence(project.home, EVIDENCE_NAME, changelog_manifest(_FINISHED))
    with pytest.raises(TransitionError, match=f"owner {_PENDING}, state complete") as caught:
        _check(project, finished=finished)
    assert (caught.value.exit_code, evidence.is_dir()) == (2, True)


def test_without_finished_transactions_every_foreign_one_stops(project: ManagedProject) -> None:
    """The default keeps the rule the standalone writers have today."""
    declare_evidence(project.home, CHANGELOG_EVIDENCE, changelog_manifest(_FINISHED, EvidenceState.COMPLETE))
    with pytest.raises(TransitionError, match=f"owner {_FINISHED}"):
        check_leftover(project.declaration, STANDALONE, Recorder(project.home).ports())


def test_standalone_evidence_keeps_its_rules_beside_a_finished_transaction(project: ManagedProject) -> None:
    """Completed residue goes with a notice; the finished transaction's evidence does not."""
    kept = declare_evidence(project.home, CHANGELOG_EVIDENCE, changelog_manifest(_FINISHED))
    residue = declare_evidence(project.home, EVIDENCE_NAME, None)
    assert _check(project) == (f"removed completed standalone residue {residue}",)
    assert (kept.is_dir(), residue.exists()) == (True, False)


@pytest.mark.parametrize("manifest", [changelog_manifest(), b"{not json"])
def test_naming_standalone_as_finished_frees_nothing(project: ManagedProject, manifest: bytes) -> None:
    """Interrupted and unreadable evidence belongs to no transaction, so no name can pass it."""
    declare_evidence(project.home, CHANGELOG_EVIDENCE, manifest)
    with pytest.raises(TransitionError, match="stops this transition"):
        _check(project, finished=frozenset({STANDALONE}))


# eof
