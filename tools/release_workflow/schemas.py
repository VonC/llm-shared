"""Compose shipped domain schemas with linear, indexed ownership checks.

Domain owners supply value converters, defaults and cross-section validators.
The foundation imports no consumer code and discovers no schema files. A trie
rejects overlapping fixed/family ownership without pairwise prefix scans.

Step 3 of v0.14.0 version-sources ships the version domain here, after
tooling: the `source:` and `component:` families (plan decision Q02). Its
validator returns at once when no version section is declared, and otherwise
imports the source settings module when it runs, so configuration loading
without version sections never imports the adapter package, and no version
module needs to import this one at load time.

Step 1 of v0.14.0 git-cliff-provisioning ships the git-cliff domain last: one
fixed `[git-cliff]` section whose only key, `version`, parses exact pins and
admits only manifest versions. The rule needs its textual default when the
schema is built, because the reader applies a default through the same
converter as a supplied value, so this module imports the manifest at load
time; the manifest imports only `dataclasses` and `re`, and no other
`git_cliff` module is loaded with configuration.

Step 1 of v0.14.0 changelog-management ships the changelog domain last: the
fixed `[changelog]` section (`mode`, default `generated`, and `recent-from`)
and the `changelog-archive:` family (`from`, `to` and the managed `file`, all
required). As for the version domain, its validator imports
`changelog.settings` only when a changelog value or an archive is declared.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from functools import partial
from types import MappingProxyType
from typing import TYPE_CHECKING, Literal

from tools.release_workflow.git_cliff import manifest

if TYPE_CHECKING:
    from pathlib import Path


class SchemaError(ValueError):
    """Shipped schema composition is incomplete or ambiguous before dispatch."""

    exit_code = 2


@dataclass(frozen=True)
class ValueRule:
    """One key's conversion, optional textual default and managed-path role.

    Converters and validators are trusted shipped code, never project inputs.
    Managed paths retain their original text and resolve through the common
    physical boundary; a custom converter cannot replace that authorization.
    """

    key: str
    parse: Callable[[str], object] = str
    default: str | None = None
    required: bool = False
    path_role: Literal["managed"] | None = None


@dataclass(frozen=True)
class SectionSchema:
    """A fixed section or nonempty-instance family claimed by one domain."""

    name: str
    rules: tuple[ValueRule, ...]
    family: bool = False


@dataclass(frozen=True)
class ConfigValue:
    """Retain source and original text alongside a validated value or default."""

    source: Path
    section: str
    key: str
    raw: str
    value: object
    defaulted: bool


type ConfigSections = Mapping[str, Mapping[str, ConfigValue]]


@dataclass(frozen=True)
class DomainSchema:
    """Shipped owner of declarations and optional whole-configuration checks."""

    name: str
    sections: tuple[SectionSchema, ...]
    validate: Callable[[ConfigSections], None] | None = None


@dataclass(frozen=True)
class RegisteredSection:
    """Indexed rules and ownership retained once for every section definition."""

    domain: str
    definition: SectionSchema
    rules: Mapping[str, ValueRule]


@dataclass
class _OwnershipNode:
    """A prefix node counts claims below it to reject overlap in one traversal."""

    children: dict[str, _OwnershipNode] = field(default_factory=dict[str, "_OwnershipNode"])
    exact: RegisteredSection | None = None
    family: RegisteredSection | None = None
    claims: int = 0

    def insert(self, section: RegisteredSection) -> None:
        """Reject duplicate fixed names and all overlapping family claims."""
        node = self
        ancestors: list[_OwnershipNode] = [node]
        for character in section.definition.name:
            if node.family is not None:
                self._conflict(section)
            node = node.children.setdefault(character, _OwnershipNode())
            ancestors.append(node)
        if node.exact is not None or node.family is not None or (section.definition.family and node.claims):
            self._conflict(section)
        if section.definition.family:
            node.family = section
        else:
            node.exact = section
        for ancestor in ancestors:
            ancestor.claims += 1

    @staticmethod
    def _conflict(section: RegisteredSection) -> None:
        """Describe the conflicting source declaration without inspecting files."""
        msg = f"Conflicting section ownership: {section.domain} [{section.definition.name}]"
        raise SchemaError(msg)

    def find(self, name: str) -> RegisteredSection | None:
        """Look up a section in time proportional only to its own name length."""
        node = self
        for character in name:
            if node.family is not None:
                return node.family
            child = node.children.get(character)
            if child is None:
                return None
            node = child
        return node.exact


_VERSION_FAMILIES = ("source:", "component:")


def _validate_version(sections: ConfigSections) -> None:
    """Apply the per-instance version rules, importing them only when a version section exists."""
    if not any(name.startswith(_VERSION_FAMILIES) for name in sections):
        return
    # Deferred: only a declared version section loads the adapter package.
    from tools.release_workflow.sources import settings  # noqa: PLC0415

    settings.validate_settings(sections)


_ARCHIVE_FAMILY = "changelog-archive:"


def _validate_changelog(sections: ConfigSections) -> None:
    """Apply the cross-section changelog rules, importing them only when a changelog value or archive is declared."""
    declared = any(not value.defaulted for value in sections.get("changelog", {}).values())
    if not declared and not any(name.startswith(_ARCHIVE_FAMILY) for name in sections):
        return
    # Deferred: defaults alone never load the changelog package.
    from tools.release_workflow.changelog import settings  # noqa: PLC0415

    settings.validate_settings(sections)


def git_cliff_domain(pins: tuple[manifest.AdmittedPin, ...]) -> DomainSchema:
    """Own `[git-cliff]`, whose `version` admits only the table's pins and defaults to its default.

    Args:
        pins: The shipped manifest table, or a synthetic one in tests.

    Returns:
        The git-cliff domain with one fixed section and one key.
    """
    rule = ValueRule("version", parse=partial(manifest.parse_pin, pins=pins), default=manifest.default_version(pins))
    return DomainSchema("git-cliff", (SectionSchema("git-cliff", (rule,)),))


TOOLING_SCHEMA = DomainSchema("tooling", (SectionSchema("tooling", (ValueRule("minimum-version"),)),))
VERSION_SCHEMA = DomainSchema("version", (
    SectionSchema("source:", (ValueRule("form"), ValueRule("file", path_role="managed"), ValueRule("pattern")), family=True),
    SectionSchema("component:", (ValueRule("root", required=True, path_role="managed"),), family=True),
), validate=_validate_version)
GIT_CLIFF_SCHEMA = git_cliff_domain(manifest.ADMITTED_PINS)
CHANGELOG_SCHEMA = DomainSchema("changelog", (
    SectionSchema("changelog", (ValueRule("mode", default="generated"), ValueRule("recent-from"))),
    SectionSchema(_ARCHIVE_FAMILY, (ValueRule("from", required=True), ValueRule("to", required=True),
                                    ValueRule("file", required=True, path_role="managed")), family=True),
), validate=_validate_changelog)
SHIPPED_SCHEMAS = (TOOLING_SCHEMA, VERSION_SCHEMA, GIT_CLIFF_SCHEMA, CHANGELOG_SCHEMA)


def _validate_section(domain: str, section: SectionSchema) -> None:
    """Reject names that INI would normalize or treat as structural syntax."""
    if not section.name or section.name != section.name.strip() or section.name == "DEFAULT" or any(character in section.name for character in "[]\r\n"):
        msg = f"Invalid section declaration in domain {domain}: {section.name!r}"
        raise SchemaError(msg)


def _rules(domain: str, section: SectionSchema) -> RegisteredSection:
    """Reject malformed declarations and index keys without normalization loss."""
    _validate_section(domain, section)
    rules: dict[str, ValueRule] = {}
    for rule in section.rules:
        if not re.fullmatch(r"[a-z][a-z0-9-]*", rule.key) or rule.key in rules:
            msg = f"Invalid or duplicate key in [{section.name}]: {rule.key!r}"
            raise SchemaError(msg)
        if rule.path_role not in (None, "managed") or (rule.path_role is not None and rule.parse is not str):
            msg = f"Invalid path role/converter for [{section.name}] {rule.key}"
            raise SchemaError(msg)
        rules[rule.key] = rule
    return RegisteredSection(domain, section, MappingProxyType(rules))


def _complete(schemas: tuple[DomainSchema, ...], shipped: tuple[DomainSchema, ...]) -> None:
    """Require one owner per domain and every exact shipped source declaration."""
    names: set[str] = set()
    for schema in schemas:
        if not schema.name or schema.name in names:
            msg = f"Invalid or duplicate domain owner: {schema.name!r}"
            raise SchemaError(msg)
        names.add(schema.name)
    if len(shipped) != len(schemas) or {id(schema) for schema in shipped} != {id(schema) for schema in schemas}:
        msg = "Registry does not match the complete shipped schema declarations"
        raise SchemaError(msg)


class SchemaRegistry:
    """Validate explicit source composition before accepting project declarations.

    The shipped tuple is the completeness manifest. Production uses the module
    constants; in-process tests may supply a synthetic manifest. Neither tuple
    can be selected from project configuration or dynamic plugin imports.
    """

    def __init__(self, schemas: tuple[DomainSchema, ...] = SHIPPED_SCHEMAS, *, shipped: tuple[DomainSchema, ...] = SHIPPED_SCHEMAS) -> None:
        """Check domain identity, manifest completeness and indexed ownership."""
        _complete(schemas, shipped)
        self.schemas = schemas
        self._ownership = _OwnershipNode()
        fixed: dict[str, RegisteredSection] = {}
        for schema in schemas:
            for definition in schema.sections:
                section = _rules(schema.name, definition)
                self._ownership.insert(section)
                if not definition.family:
                    fixed[definition.name] = section
        self.fixed: Mapping[str, RegisteredSection] = MappingProxyType(fixed)

    def section(self, name: str) -> RegisteredSection | None:
        """Resolve fixed or instantiated family ownership without a schema scan."""
        return self._ownership.find(name)


# eof
