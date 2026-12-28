"""Each acceptance row of the design is proved by a test of this package or by a named native check.

Step 14 of v0.14.0 build-release-lifecycle. The rows come from the design
document and the citations from the sources of the tests, so a row added later
fails here until something proves it.
"""

from __future__ import annotations

import ast
import json
from bisect import bisect_left
from pathlib import Path

import pytest

from tests.unit.tools.release_workflow.test_lifecycle_acceptance.acceptance_rows import (
    NATIVE,
)

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[4]
_DESIGN = _ROOT / "docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md"
_CATALOG = _HERE.parent / "test_lifecycle_native_evidence/lifecycle_checks.v1.json"
_TABLE = "| Scenario | Expected outcome | Requirement |\n| --- | --- | --- |\n"
_FILES = ("preflight", "release", "recovery", "snapshot", "cleanup", "concurrency")
_CRITERIA = 16


@pytest.fixture(scope="module")
def table() -> list[str]:
    """Read the rows of the design's acceptance table, sorted, each from its scenario on."""
    _, _, after = _DESIGN.read_text(encoding="utf-8").partition(_TABLE)
    return sorted(line.removeprefix("| ") for line in after.partition("\n\n")[0].splitlines())


def _cited(name: str) -> list[str]:
    """Return the scenarios one test file cites."""
    found: list[str] = []
    for path in sorted(_HERE.glob(f"test_lifecycle_{name}_*acceptance*_tdd.py")):
        for node in ast.walk(ast.parse(path.read_bytes())):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in {"rows", "case"}:
                given = node.args if node.func.id == "rows" else node.args[:1]
                found.extend(argument.value for argument in given if isinstance(argument, ast.Constant) and isinstance(argument.value, str))
    return found


def _row(table: list[str], scenario: str) -> str | None:
    """Return the only row that begins with a scenario."""
    position = bisect_left(table, scenario)
    found = [row for row in table[position:position + 2] if row.startswith(scenario)]
    return found[0] if len(found) == 1 else None


def test_the_table_covers_every_requirement(table: list[str]) -> None:
    """The design still holds the table this package follows."""
    assert {row.rsplit(" | ", 1)[1].removesuffix(" |") for row in table} == {f"AC{number}" for number in range(1, _CRITERIA + 1)}


@pytest.mark.parametrize("name", _FILES)
def test_each_citation_names_one_row(table: list[str], name: str) -> None:
    """A scenario that changed in the design, or that fits two rows, is refused."""
    cited = _cited(name)
    assert cited
    assert [scenario for scenario in cited if _row(table, scenario) is None] == []


def test_each_native_row_names_a_recorded_check(table: list[str]) -> None:
    """The check exists in the native record, whose own test proves that it passed on the current sources."""
    recorded = {check["id"] for check in json.loads(_CATALOG.read_bytes())["checks"]}
    assert [scenario for scenario in NATIVE if _row(table, scenario) is None] == []
    assert set(NATIVE.values()) <= recorded


def test_no_row_is_left_without_a_proof(table: list[str]) -> None:
    """Neither a test nor a native check: the row is named here."""
    proved = {_row(table, scenario) for scenario in (*NATIVE, *(scenario for name in _FILES for scenario in _cited(name)))}
    assert [row for row in table if row not in proved] == []


# eof
