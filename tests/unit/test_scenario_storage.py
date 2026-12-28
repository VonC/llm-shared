"""Protect isolation and real SQLite behavior at the simulation boundary."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from tests.scenario_storage import ScenarioStorage


def _probed(paths: list[Path]) -> list[tuple[bool, ...]]:
    """Ask each path every probe the simulation answers directly, and compare each pair of existing paths."""
    single = [(path.exists(), path.is_file(), path.is_dir(), path.is_symlink()) for path in paths]
    existing = [path for path in paths if path.exists()]
    return [*single, *(tuple(path.samefile(other) for other in existing) for path in existing)]


def test_direct_probes_agree_with_the_stat_route(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Files, folders, links, a dangling link, a link cycle and a missing name: the shortcut answers as pathlib does."""
    (tmp_path / "folder").mkdir()
    (tmp_path / "folder/file").write_bytes(b"content")
    for name, target in (("to_file", "folder/file"), ("to_folder", "folder"), ("dangling", "gone"), ("one", "two"), ("two", "one")):
        (tmp_path / name).symlink_to(tmp_path / target)
    names = ("folder", "folder/file", "to_file", "to_folder", "to_folder/file", "dangling", "one", "two", "missing", "folder/file/below")
    paths = [tmp_path / name for name in names]
    direct = _probed(paths)
    native = Path.stat
    calls: list[Path] = []

    def recorded(path: Path, *, follow_symlinks: bool = True) -> object:
        calls.append(path)
        return native(path, follow_symlinks=follow_symlinks)

    monkeypatch.setattr(Path, "stat", recorded)
    assert _probed(paths) == direct
    assert set(calls) == set(paths)
    assert direct[:2] == [(True, False, True, False), (True, True, False, False)]


def test_a_replaced_stat_still_decides_the_probes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A case that makes `stat` fail sees that failure through the probes, not the stored entry."""
    def refused(_path: Path, **_options: object) -> object:
        raise PermissionError(13, "refused")

    monkeypatch.setattr(Path, "stat", refused)
    with pytest.raises(PermissionError, match="refused"):
        tmp_path.exists()


def test_discard_keeps_shared_seed_and_link_target(tmp_path: Path) -> None:
    """Fixture retirement removes only its own tree, including stale link cache."""
    storage = ScenarioStorage(str(tmp_path))
    seed, scratch = tmp_path / "seed", tmp_path / "scratch"
    storage.create_dir(seed)
    storage.create_dir(scratch / "nested")
    storage.symlink(seed, scratch / "link", target_is_directory=True)
    assert storage.realpath(scratch / "link") == str(seed)

    storage.discard_tree(scratch)

    assert storage.isdir(seed)
    assert not storage.exists(scratch)
    assert not storage.exists(scratch / "nested")
    assert not storage.exists(scratch / "link")
    assert storage.listdir(tmp_path) == ["seed"]


def test_sqlite_close_retains_commit_and_discards_pending_write(tmp_path: Path) -> None:
    """Reconnecting reads real SQL pages and cannot resurrect a rolled-back row."""
    path = tmp_path / "evidence.db"
    connection = sqlite3.connect(str(path))
    connection.execute("create table evidence (value text)")
    connection.execute("insert into evidence values ('committed')")
    connection.commit()
    connection.execute("insert into evidence values ('pending')")
    connection.close()
    with pytest.raises(sqlite3.ProgrammingError, match="closed"):
        connection.execute("select 1")

    restored = sqlite3.connect(str(path))
    try:
        assert restored.execute("select value from evidence").fetchall() == [("committed",)]
    finally:
        restored.close()

    assert path.read_bytes().startswith(b"SQLite format 3\x00")


# eof
