"""Turn the classes of the transaction record into JSON data and back, strictly.

Step 6 of v0.14.0 build-release-lifecycle. The annotations of the dataclasses
are the schema, so a field cannot be written and forgotten when it is read.
Reading accepts exactly the fields of each class, each with its own JSON type.
A message names the place and the expected type, never the value found: the
record holds the private capability of the operation lock.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import fields, is_dataclass
from enum import StrEnum
from functools import cache
from pathlib import Path
from types import MappingProxyType, NoneType, UnionType
from typing import cast, get_args, get_origin, get_type_hints

from tools.release_workflow.git_index import IndexEntry
from tools.release_workflow.lifecycle.tooling import ToolingFingerprint
from tools.release_workflow.windows_process import ProcessIdentity


class RecordError(ValueError):
    """A record that proves nothing: unreadable, incomplete or contradictory. Status 2."""

    exit_code = 2


# The names the annotations of the schema's classes import for typing only.
_TYPING_NAMES: dict[str, object] = {
    "IndexEntry": IndexEntry, "Mapping": Mapping, "Path": Path, "ProcessIdentity": ProcessIdentity, "ToolingFingerprint": ToolingFingerprint,
}


@cache
def _hints(kind: type) -> dict[str, object]:
    """Return the resolved type of each field of a class of the schema."""
    return get_type_hints(kind, localns=_TYPING_NAMES)


def to_plain(value: object) -> object:
    """Turn a value of the schema into JSON data."""
    if is_dataclass(value):
        return {item.name: to_plain(getattr(value, item.name)) for item in fields(value)}
    if isinstance(value, Mapping):
        return {key: to_plain(item) for key, item in cast("Mapping[str, object]", value).items()}
    if isinstance(value, tuple):
        return [to_plain(item) for item in cast("tuple[object, ...]", value)]
    return str(value) if isinstance(value, (StrEnum, Path)) else value


def _expect[T](kind: type[T], value: object, label: str) -> T:
    """Require exactly this JSON type; a boolean is no number."""
    if type(value) is not kind:
        msg = f"{label}: expected {kind.__name__}, found {type(value).__name__}"
        raise RecordError(msg)
    return cast("T", value)


def from_plain(hint: object, value: object, label: str) -> object:
    """Read JSON data as the type of a field."""
    origin, arguments = get_origin(hint), get_args(hint)
    if origin is UnionType:
        kind, = (argument for argument in arguments if argument is not NoneType)
        return None if value is None else from_plain(kind, value, label)
    if origin is tuple:
        items = cast("list[object]", _expect(list, value, label))
        return tuple(from_plain(arguments[0], item, f"{label}[{position}]") for position, item in enumerate(items))
    if origin is Mapping:
        found = cast("dict[str, object]", _expect(dict, value, label))
        return MappingProxyType({key: from_plain(arguments[1], item, f"{label} entry") for key, item in found.items()})
    return _single(cast("type[object]", hint), value, label)


def _single(kind: type[object], value: object, label: str) -> object:
    """Read a class of the schema, a word of an enumeration, a path or a plain value."""
    if is_dataclass(kind):
        return _instance(kind, cast("dict[str, object]", _expect(dict, value, label)), label)
    if issubclass(kind, StrEnum):
        word = _expect(str, value, label)
        if word not in list(kind):
            msg = f"{label}: unknown {kind.__name__}"
            raise RecordError(msg)
        return kind(word)
    if kind is Path:
        return Path(_expect(str, value, label))
    return _expect(kind, value, label)


def _instance(kind: type, document: dict[str, object], label: str) -> object:
    """Build one class of the schema from exactly its fields, which it then checks itself."""
    hints = _hints(kind)
    if document.keys() != hints.keys():
        missing, unknown = sorted(hints.keys() - document.keys()), len(document.keys() - hints.keys())
        msg = f"{label}: {len(missing)} missing fields ({', '.join(missing) or 'none'}) and {unknown} unknown ones"
        raise RecordError(msg)
    return kind(**{name: from_plain(hint, document[name], f"{label}.{name}") for name, hint in hints.items()})


# eof
