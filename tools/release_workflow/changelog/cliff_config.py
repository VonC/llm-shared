"""Choose, check and privately copy the git-cliff configuration of a changelog run.

Step 6 of v0.14.0 changelog-management (design "Configuration file
selection"; decisions Q12 and Q26):

- `select_and_validate` reads `cliff.toml` at the project root, or
  llm-shared's default `changelog/cliff.toml` beside this module when the
  root has none, once, as bytes. git-cliff's own discovery never applies,
  since the engine always passes the chosen file with `-c`, so a notice
  names each configuration git-cliff would otherwise find as not read:
  `.cliff.toml` and `.config/cliff.toml` when the file exists, the
  `[tool.git-cliff]` table of `pyproject.toml` and the
  `[package.metadata.git-cliff]` or `[workspace.metadata.git-cliff]` table
  of `Cargo.toml` only when that dotted path names a table. A manifest that
  is not UTF-8 TOML gives no notice, since git-cliff could not read it
  either.
- The chosen bytes are read with `tomllib` and checked against the closed
  key set of the pin (`git_cliff.config_keys`): an unknown table, key or
  entry key, a refused key, `replace_command` anywhere, an entry list that
  is not an array of tables, a table nested at any depth in the value of an
  accepted key or entry key, which the set never lists, and bytes that are
  not UTF-8 TOML fail with status 2 before any git-cliff run, naming the
  file, the table, the dotted key and why, in document order.
- `private_copy` writes exactly the validated bytes to a new file in a
  private temporary directory outside the project and removes it when the
  planning pass ends, also on failure, so a later edit of the project file
  never reaches git-cliff.

Each check is one pass over the parsed document: linear in its size.
"""

from __future__ import annotations

import hashlib
import tempfile
import tomllib
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, cast

from tools.release_workflow.changelog.text import ChangelogError
from tools.release_workflow.git_cliff.config_keys import (
    ACCEPTED_KEYS,
    REPLACE_COMMAND,
    REPLACE_COMMAND_REASON,
    KeySet,
)

if TYPE_CHECKING:
    from collections.abc import Generator

PROJECT_NAME = "cliff.toml"
DEFAULT_CONFIG = Path(__file__).with_name(PROJECT_NAME)
DEFAULT_NAME = "llm-shared's default tools/release_workflow/changelog/cliff.toml"
_DISCOVERED_FILES = (".cliff.toml", ".config/cliff.toml")
_DISCOVERED_TABLES = (
    ("pyproject.toml", ("tool", "git-cliff")),
    ("Cargo.toml", ("package", "metadata", "git-cliff")),
    ("Cargo.toml", ("workspace", "metadata", "git-cliff")),
)
_ONLY_TABLES = "only the [changelog] and [git] tables are accepted; remove it"

type _Table = dict[str, object]


@dataclass(frozen=True)
class ValidatedConfig:
    """The chosen configuration: its name in messages, its validated bytes and the notices of the selection."""

    source: str
    content: bytes
    notices: tuple[str, ...]

    @property
    def sha256(self) -> str:
        """Return the digest of the validated bytes, part of every render's cache key."""
        return hashlib.sha256(self.content).hexdigest()


def _refused(source: str, subject: str, why: str) -> ChangelogError:
    """Refuse one table, key or entry key of the configuration, naming the file and why."""
    return ChangelogError(f"{source}: {subject}: refused: {why}")


def _parse(source: str, content: bytes) -> _Table:
    """Read the bytes as UTF-8 TOML, failing with status 2 naming the file."""
    try:
        text = content.decode()
    except UnicodeDecodeError as error:
        msg = f"{source}: not UTF-8 at byte {error.start + 1}; save it as UTF-8"
        raise ChangelogError(msg) from error
    try:
        return tomllib.loads(text)
    except tomllib.TOMLDecodeError as error:
        msg = f"{source}: not valid TOML: {error}"
        raise ChangelogError(msg) from error


def _plain(source: str, subject: str, value: object, pin: str) -> None:
    """Refuse a table nested at any depth in an accepted value: the key set lists none of its keys."""
    if isinstance(value, list):
        for item in cast("list[object]", value):
            _plain(source, subject, item, pin)
    elif isinstance(value, dict):
        key = next(iter(cast("_Table", value)), None)
        if key is None:
            raise _refused(source, subject, "it must be a value, not a table; remove the table")
        why = REPLACE_COMMAND_REASON if key == REPLACE_COMMAND else f"not a key the engine accepts for git-cliff {pin}; remove it"
        raise _refused(source, f"{subject}.{key}", why)


def _entries(source: str, subject: str, value: object, accepted: frozenset[str], pin: str) -> None:
    """Check one entry list: an array of tables whose keys are all accepted, with plain values, `replace_command` refused."""
    if not isinstance(value, list) or not all(isinstance(entry, dict) for entry in cast("list[object]", value)):
        raise _refused(source, subject, "it must be an array of tables, such as [{ pattern = '...', replace = '...' }]")
    for number, entry in enumerate(cast("list[_Table]", value), 1):
        for key, item in entry.items():
            if key == REPLACE_COMMAND:
                raise _refused(source, f"{subject} entry {number}: {key}", REPLACE_COMMAND_REASON)
            if key not in accepted:
                raise _refused(source, f"{subject} entry {number}: {key}", f"an entry may hold only {', '.join(sorted(accepted))}")
            _plain(source, f"{subject} entry {number}: {key}", item, pin)


def _table(source: str, name: str, table: _Table, keys: KeySet, pin: str) -> None:
    """Check the keys of one accepted table, and the entries of its entry lists."""
    for key, value in table.items():
        subject = f"[{name}] {key}"
        reason = REPLACE_COMMAND_REASON if key == REPLACE_COMMAND else keys.refused.get((name, key))
        if reason is not None:
            raise _refused(source, subject, reason)
        if key not in keys.tables[name]:
            raise _refused(source, subject, f"not a key the engine accepts for git-cliff {pin}; remove it")
        accepted = keys.entries.get(key)
        if accepted is None:
            _plain(source, subject, value, pin)
        else:
            _entries(source, subject, value, accepted, pin)


def _validate(source: str, document: _Table, pin: str) -> None:
    """Check every table and key against the closed key set of the pin."""
    keys = ACCEPTED_KEYS.get(pin)
    if keys is None:
        msg = (f"{source}: no accepted cliff.toml keys are recorded for git-cliff {pin}; "
               "record them in tools/release_workflow/git_cliff/config_keys.py with the pin")
        raise ChangelogError(msg)
    for name, value in document.items():
        if not isinstance(value, dict):
            raise _refused(source, f"top-level key {name}", _ONLY_TABLES)
        if name not in keys.tables:
            raise _refused(source, f"[{name}]", _ONLY_TABLES)
        _table(source, name, cast("_Table", value), keys, pin)


def _manifest(path: Path) -> _Table:
    """Read a project manifest for the notices; one that is missing or not UTF-8 TOML holds nothing."""
    if not path.is_file():
        return {}
    try:
        return tomllib.loads(path.read_bytes().decode())
    except (UnicodeDecodeError, tomllib.TOMLDecodeError):
        return {}


def _table_of(value: object) -> _Table | None:
    """Return the value as a TOML table, or `None` when it is not one."""
    return cast("_Table", value) if isinstance(value, dict) else None


def _holds(document: _Table, keys: tuple[str, ...]) -> bool:
    """Tell whether the dotted path names a table of the document, every key along it a table too."""
    table: _Table | None = document
    for key in keys:
        table = None if table is None else _table_of(table.get(key))
    return table is not None


def _notices(root: Path, source: str) -> tuple[str, ...]:
    """Name each configuration git-cliff would discover in the project, in its discovery order, as not read."""
    tail = (f" is not read: the engine passes {source} to git-cliff with -c, so git-cliff's own discovery never "
            "applies; move its settings into cliff.toml at the project root")
    found = [f"{name}{tail}" for name in _DISCOVERED_FILES if (root / name).is_file()]
    manifests = {name: _manifest(root / name) for name in dict.fromkeys(name for name, _ in _DISCOVERED_TABLES)}
    found.extend(f"[{'.'.join(keys)}] table of {name}{tail}" for name, keys in _DISCOVERED_TABLES if _holds(manifests[name], keys))
    return tuple(found)


def select_and_validate(root: Path, *, pin: str) -> ValidatedConfig:
    """Read the project's `cliff.toml`, or the default, once, and check it against the keys accepted for the pin.

    Args:
        root: The project root.
        pin: The git-cliff version the run provisions, such as `2.14.2`.

    Returns:
        The chosen file's name and validated bytes, with a notice per configuration left unread.

    Raises:
        ChangelogError: Status 2: no key set for the pin, bytes that are not UTF-8 TOML, or a refused table, key or entry.
    """
    project = root / PROJECT_NAME
    source, path = (PROJECT_NAME, project) if project.is_file() else (DEFAULT_NAME, DEFAULT_CONFIG)
    content = path.read_bytes()
    _validate(source, _parse(source, content), pin)
    return ValidatedConfig(source, content, _notices(root, source))


@contextmanager
def private_copy(config: ValidatedConfig) -> Generator[Path]:
    """Write the validated bytes to a private temporary directory for one planning pass, removed when it ends."""
    with tempfile.TemporaryDirectory(prefix="llm-shared-cliff-") as directory:
        copy = Path(directory) / PROJECT_NAME
        copy.write_bytes(config.content)
        yield copy


# eof
