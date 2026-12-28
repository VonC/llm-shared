"""Read optional project INI once, strictly and without artifact preparation.

Parsing and the stable tooling minimum precede domain validation. All shipped
owners validate the resulting immutable mappings, even outside an operation's
immediate scope. Invalid declarations never fall back to domain defaults.

Step 1 of v0.14.0 changelog-management adds `read_domain(identity, schema)`:
under its lock, the changelog transition reads `.release.ini` again for its
own domain, with the same parsing, minimum gate, rules and validator, and no
cache. Sections no rule of that domain owns were the first load's concern
and are skipped; the configuration loaded first keeps its values.

Step 4 of v0.14.0 build-release-lifecycle: `read_declarations` reads the file
once and checks the tooling minimum alone. A caller compares it with the tooling,
then loads the domains from that same reading, so a file changed in between is
not used. The loader reports the minimum and no longer refuses it. `read_domain`
takes the minimum already compared and refuses a higher one, which nobody
compared.
"""

from __future__ import annotations

import configparser
import re
from dataclasses import dataclass
from types import MappingProxyType
from typing import TYPE_CHECKING

from tools.release_workflow.paths import (
    ProjectIdentity,
    ProjectPathError,
    authorize_path,
)
from tools.release_workflow.schemas import ConfigValue, SchemaRegistry
from tools.release_workflow.sources.model import VersionToken

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from tools.release_workflow.schemas import (
        ConfigSections,
        DomainSchema,
        RegisteredSection,
        ValueRule,
    )


class ConfigurationError(ValueError):
    """Invalid project configuration is an input/preflight failure, status 2."""

    exit_code = 2


class UntrustedConfigurationError(ConfigurationError):
    """The declarations need a newer tooling, or one of known version, so none of them is used."""


@dataclass(frozen=True)
class Declarations:
    """One reading of `.release.ini`: its sections as written, only the tooling minimum checked."""

    source: Path
    sections: Mapping[str, Mapping[str, str]]
    minimum: VersionToken | None


@dataclass(frozen=True)
class Configuration:
    """Validated values retain immutable section mappings, source provenance and the declared tooling minimum."""

    source: Path
    sections: ConfigSections
    minimum: VersionToken | None = None


def _read(source: Path) -> str:
    """Only a truly absent directory entry permits defaults, never a broken link."""
    try:
        return source.read_text(encoding="utf-8-sig")
    except FileNotFoundError as exc:
        try:
            source.lstat()
        except FileNotFoundError:
            return ""
        msg = f"Cannot read configuration {source}: {exc}"
        raise ConfigurationError(msg) from exc


def _parse(source: Path) -> dict[str, dict[str, str]]:
    """Disable interpolation, inline comments and implicit DEFAULT inheritance."""
    parser = configparser.ConfigParser(interpolation=None, strict=True, default_section="", empty_lines_in_values=False)
    try:
        parser.read_string(_read(source), source=str(source))
    except (OSError, UnicodeError, configparser.Error) as exc:
        msg = f"Cannot read configuration {source}: {exc}"
        raise ConfigurationError(msg) from exc
    return {name: dict(parser.items(name, raw=True)) for name in parser.sections()}


def _minimum(source: Path, sections: Mapping[str, Mapping[str, str]]) -> VersionToken | None:
    """Return the declared tooling minimum, a release version, or `None`; comparing it is the caller's part."""
    value = sections.get("tooling", {}).get("minimum-version")
    if value is None:
        return None
    if re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", value) is None:
        msg = f"{source} [tooling] minimum-version={value!r}: expected release MAJOR.MINOR.PATCH without a v prefix"
        raise ConfigurationError(msg)
    return VersionToken.parse(value)


def _value(identity: ProjectIdentity, source: Path, section: str, rule: ValueRule, supplied: str | None) -> ConfigValue | None:
    """Validate supplied text or its owned default, keeping diagnostic context."""
    raw = rule.default if supplied is None else supplied
    location = f"{source} [{section}] {rule.key}"
    if raw is None:
        if rule.required:
            msg = f"{location}: required value is missing and has no default"
            raise ConfigurationError(msg)
        return None
    if rule.path_role == "managed" and not raw:
        msg = f"{location}={raw!r}: managed path must not be empty"
        raise ConfigurationError(msg)
    try:
        if rule.path_role == "managed":
            value = authorize_path(identity, raw)
        else:
            value = rule.parse(raw)
    except (ValueError, OSError, RuntimeError) as exc:
        msg = f"{location}={raw!r}: {exc}"
        raise ConfigurationError(msg) from exc
    return ConfigValue(source, section, rule.key, raw, value, supplied is None)


def _section(identity: ProjectIdentity, source: Path, name: str, owner: RegisteredSection, declared: Mapping[str, str]) -> Mapping[str, ConfigValue]:
    """Check every declaration then apply each rule once, including defaults."""
    instance = name[len(owner.definition.name):]
    if owner.definition.family and instance != instance.strip():
        msg = f"Invalid configuration section: {source} [{name}]: family instance must not have leading or trailing whitespace"
        raise ConfigurationError(msg)
    for key, raw in declared.items():
        if key not in owner.rules:
            msg = f"Unknown configuration key: {source} [{name}] {key}={raw!r}"
            raise ConfigurationError(msg)
    values: dict[str, ConfigValue] = {}
    for key, rule in owner.rules.items():
        value = _value(identity, source, name, rule, declared.get(key))
        if value is not None:
            values[key] = value
    return MappingProxyType(values)


def read_declarations(identity: ProjectIdentity) -> Declarations:
    """Authorize and parse the root's `.release.ini` and check its minimum alone; an absent file declares nothing.

    Raises:
        ConfigurationError: The file cannot be read or parsed, or the minimum is no release version, status 2.
    """
    source = identity.root / ".release.ini"
    try:
        authorize_path(identity, source)
    except ProjectPathError as exc:
        msg = f"Cannot read configuration {source}: {exc}"
        raise ConfigurationError(msg) from exc
    declarations = _parse(source)
    return Declarations(source, declarations, _minimum(source, declarations))


def _owners(source: Path, declarations: Mapping[str, Mapping[str, str]], registry: SchemaRegistry, *,
            every: bool) -> dict[str, RegisteredSection]:
    """Map each owned section to its owner.

    An unowned section fails when every section must be owned, and always when it is the bare header of one of
    the registry's families, such as `[changelog-archive:]`, which names no instance.
    """
    families = {definition.name for schema in registry.schemas for definition in schema.sections if definition.family}
    owners = dict(registry.fixed)
    for name in declarations:
        owner = registry.section(name)
        if owner is not None:
            owners[name] = owner
        elif every or name in families:
            msg = f"Unknown configuration section: {source} [{name}]"
            raise ConfigurationError(msg)
    return owners


def _validated(identity: ProjectIdentity, source: Path, declarations: Mapping[str, Mapping[str, str]], registry: SchemaRegistry, *,
               every: bool) -> ConfigSections:
    """Apply the registry's rules and validators to the sections `_owners` accepts."""
    owners = _owners(source, declarations, registry, every=every)
    values = {name: _section(identity, source, name, owner, declarations.get(name, {})) for name, owner in owners.items()}
    sections: ConfigSections = MappingProxyType(values)
    for schema in registry.schemas:
        if schema.validate is not None:
            try:
                schema.validate(sections)
            except ValueError as exc:
                msg = f"{source}: domain {schema.name}: {exc}"
                raise ConfigurationError(msg) from exc
    return sections


def load_configuration(identity: ProjectIdentity, registry: SchemaRegistry | None = None, *,
                       declarations: Declarations | None = None) -> Configuration:
    """Load only the selected root's declaration and validate every shipped owner.

    No operation selector is accepted: unrelated declarations must also pass.
    `declarations` is the reading whose minimum the caller compared; without it, the file is read here.
    This function creates no file or directory and performs no migration.
    """
    read = read_declarations(identity) if declarations is None else declarations
    registry = SchemaRegistry() if registry is None else registry
    return Configuration(read.source, _validated(identity, read.source, read.sections, registry, every=True), read.minimum)


def read_domain(identity: ProjectIdentity, schema: DomainSchema, *, checked: VersionToken | None = None) -> ConfigSections:
    """Read `.release.ini` again for one domain: its sections as the file holds them now, defaults included.

    Args:
        identity: The project.
        schema: The domain to read.
        checked: The minimum this run compared with its tooling, `None` when the first read declared none.

    Raises:
        UntrustedConfigurationError: The file now declares a higher minimum, or a first one, status 2.
        ConfigurationError: The file, a section of the domain or its validator fails, status 2.
    """
    read = read_declarations(identity)
    minimum = read.minimum
    if minimum is not None and (checked is None or minimum.key > checked.key):
        msg = f"{read.source} now requires tooling {minimum}, which this run has not compared with its own version; run the command again"
        raise UntrustedConfigurationError(msg)
    return _validated(identity, read.source, read.sections, SchemaRegistry((schema,), shipped=(schema,)), every=False)


# eof
