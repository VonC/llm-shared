"""Prove strict, read-only parsing, domain defaults and managed path validation.

Step 1 of v0.14.0 git-cliff-provisioning: `[git-cliff]` is a known section
whose only key is `version`; a synthetic table gives an omitted key a default
with the usual source information, and loading configuration imports the
manifest and no other `git_cliff` module.

Step 7 admits 2.14.2 into the shipped pin table, which gave no default and
tested no pin until then: an omitted key now yields the defaulted 2.14.2 with
that source information, and `version = 2.15.0` reports `tested: 2.14.2`.

Step 1 of v0.14.0 changelog-management: `read_domain(identity, schema)` reads
`.release.ini` again for one domain, with no cache. It returns that domain's
sections as the file holds them now, defaults included, ignores the sections
of other domains, runs only that domain's validator and fails as the loader
does, while the configuration loaded first keeps its values. Since code
review round 1, the bare header of one of its families, such as
`[changelog-archive:]`, fails the fresh read as it fails the loader, so an
archive whose header lost its range cannot vanish from the locked replan.

Step 4 of v0.14.0 build-release-lifecycle: `read_declarations` checks that one
key alone, so an unknown newer declaration cannot hide it. The loader no longer
refuses a declared minimum, whose comparison belongs to its caller, reports it,
and validates the very reading its caller compared. A fresh domain read refuses a minimum above the compared one.
"""

from __future__ import annotations

import importlib
import sys
from pathlib import Path
from typing import TYPE_CHECKING, cast

import pytest

from tools.release_workflow.configuration import (
    ConfigurationError,
    UntrustedConfigurationError,
    load_configuration,
    read_declarations,
    read_domain,
)
from tools.release_workflow.git_cliff.manifest import PLATFORM_TRIPLE, AdmittedPin
from tools.release_workflow.paths import ProjectIdentity
from tools.release_workflow.schemas import (
    CHANGELOG_SCHEMA,
    TOOLING_SCHEMA,
    DomainSchema,
    SchemaRegistry,
    SectionSchema,
    ValueRule,
    git_cliff_domain,
)
from tools.release_workflow.sources.model import VersionToken

if TYPE_CHECKING:
    from tools.release_workflow.schemas import ConfigSections, ConfigValue

INVALID_INPUT = 2
_GIT_CLIFF = "tools.release_workflow.git_cliff"
_SYNTHETIC_PINS = (AdmittedPin(
    version="2.14.2", default=True, triple=PLATFORM_TRIPLE, asset=f"git-cliff-2.14.2-{PLATFORM_TRIPLE}.zip",
    size=1, sha256="b" * 64, member="git-cliff-2.14.2/git-cliff.exe", evidence="bundle",
),)


def project(root: Path) -> ProjectIdentity:
    """Supply the previously validated identity without reproving Git discovery."""
    return ProjectIdentity(root, root / ".git", root / ".git", str(root))


def registry(*schemas: DomainSchema) -> SchemaRegistry:
    """Compose test-only shipped owners explicitly, including foundation tooling."""
    shipped = (TOOLING_SCHEMA, *schemas)
    return SchemaRegistry(shipped, shipped=shipped)


def write(root: Path, text: str) -> Path:
    """Write exactly one project declaration using real UTF-8 bytes."""
    path = root / ".release.ini"
    path.write_text(text, encoding="utf-8")
    return path


def test_missing_file_and_partial_override_use_owned_defaults(tmp_path: Path) -> None:
    """Defaults apply both without a file and to omitted keys in a declaration."""
    schema = DomainSchema("sample", (SectionSchema("sample", (ValueRule("mode", default="safe"), ValueRule("count", parse=int, default="2"))),))
    configured = registry(schema)
    absent = load_configuration(project(tmp_path), configured)
    assert absent.sections["sample"]["mode"].value == "safe"
    default_count = 2
    assert absent.sections["sample"]["count"].value == default_count
    assert absent.sections["sample"]["count"].defaulted
    assert list(tmp_path.iterdir()) == []
    write(tmp_path, "[sample]\ncount=3\n")
    present = load_configuration(project(tmp_path), configured)
    assert present.sections["sample"]["mode"].value == "safe"
    value = present.sections["sample"]["count"]
    declared_count = 3
    assert value.value == declared_count
    assert value.raw == "3"
    assert value.source == tmp_path / ".release.ini"
    assert (value.section, value.key, value.defaulted) == ("sample", "count", False)


@pytest.mark.parametrize("bom", ["", "\ufeff"])
def test_literal_values_and_bom_are_preserved(tmp_path: Path, bom: str) -> None:
    """Regex, percent, dollar, quotes and inline comments are data, not code."""
    raw = '^APP_SERVICE_VERSION=(.+)$ %PATH% ${root} "text" # ;'
    write(tmp_path, bom + "[sample]\npattern=" + raw + "\n")
    configured = registry(DomainSchema("sample", (SectionSchema("sample", (ValueRule("pattern"),)),)))
    assert load_configuration(project(tmp_path), configured).sections["sample"]["pattern"].value == raw


@pytest.mark.parametrize("text", ["bad", "[x\nkey=value", "[tooling]\n[tooling]\n", "[tooling]\nx=1\nx=2\n", "[tooling]\nX=1\nx=2\n", "\ufeff\ufeff[tooling]\n"])
def test_malformed_or_duplicate_input_never_defaults(tmp_path: Path, text: str) -> None:
    """Ambiguous INI and multiple BOMs fail with file context and status 2."""
    write(tmp_path, text)
    with pytest.raises(ConfigurationError) as caught:
        load_configuration(project(tmp_path))
    assert ".release.ini" in str(caught.value)
    assert caught.value.exit_code == INVALID_INPUT
    assert {path.name for path in tmp_path.iterdir()} == {".release.ini"}


@pytest.mark.parametrize("text", ["[future]\nx=1\n", "[tooling]\nunknown=1\n", "[DEFAULT]\nx=1\n", "[DEFAULT]\n", "[Tooling]\n", "[tooling]\ngit-cliff=some.exe\n"])
def test_unknown_declarations_are_rejected(tmp_path: Path, text: str) -> None:
    """Future domains and ConfigParser inheritance cannot silently become valid."""
    write(tmp_path, text)
    with pytest.raises(ConfigurationError, match="Unknown"):
        load_configuration(project(tmp_path))


@pytest.mark.parametrize("minimum", ["0.0.0", "0.14.0", "99.1.2"])
def test_the_minimum_is_read_before_any_domain(tmp_path: Path, minimum: str) -> None:
    """A declaration only newer tooling knows does not hide the minimum, though the loader still refuses it."""
    write(tmp_path, f"[future]\nx=1\n[tooling]\nminimum-version={minimum}\nunknown=1\n")
    assert read_declarations(project(tmp_path)).minimum == VersionToken.parse(minimum)
    with pytest.raises(ConfigurationError, match="Unknown"):
        load_configuration(project(tmp_path))


@pytest.mark.parametrize("text", [None, "", "[tooling]\n", "[future]\nx=1\n"])
def test_no_declared_minimum_is_none(tmp_path: Path, text: str | None) -> None:
    """An absent file, section or key declares no minimum."""
    if text is not None:
        write(tmp_path, text)
    assert read_declarations(project(tmp_path)).minimum is None


def test_the_loader_uses_the_reading_it_is_given(tmp_path: Path) -> None:
    """A file changed since is not read, whatever it declares now."""
    write(tmp_path, "[changelog]\nmode = curated\n")
    declarations = read_declarations(project(tmp_path))
    write(tmp_path, "[tooling]\nminimum-version = 9.0.0\n[future]\nx = 1\n")
    configuration = load_configuration(project(tmp_path), declarations=declarations)
    assert (configuration.minimum, configuration.sections["changelog"]["mode"].raw) == (None, "curated")


def test_the_loader_accepts_and_reports_a_declared_minimum(tmp_path: Path) -> None:
    """The caller compared it before; the other declarations are validated as usual."""
    write(tmp_path, "[tooling]\nminimum-version = 1.2.3\n[changelog]\nmode = curated\n")
    configuration = load_configuration(project(tmp_path))
    assert configuration.minimum == VersionToken(1, 2, 3)
    assert configuration.sections["changelog"]["mode"].raw == "curated"


@pytest.mark.parametrize("minimum", ["", "v0.14.0", "1.2", "01.2.3", "1.2.3-SNAPSHOT", "1.2.3+build", "1.2.3.4", "\u0661.2.3", "-1.2.3"])
def test_invalid_minimum_syntax(tmp_path: Path, minimum: str) -> None:
    """Only an ASCII release MAJOR.MINOR.PATCH is accepted, by every reader."""
    write(tmp_path, f"[tooling]\nminimum-version={minimum}\n")
    for read in (load_configuration, read_declarations):
        with pytest.raises(ConfigurationError, match=r"MAJOR\.MINOR\.PATCH"):
            read(project(tmp_path))


def test_read_errors_and_encoding_never_become_defaults(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """An existing unreadable file and invalid bytes retain useful diagnostics."""
    path = tmp_path / ".release.ini"
    path.write_bytes(b"\xff")
    with pytest.raises(ConfigurationError, match="read"):
        load_configuration(project(tmp_path))
    def denied(_path: Path, **_kwargs: object) -> str:
        msg = "denied"
        raise PermissionError(msg)
    monkeypatch.setattr(Path, "read_text", denied)
    with pytest.raises(ConfigurationError, match="denied"):
        load_configuration(project(tmp_path))


@pytest.mark.parametrize("text", ["", "[sample]\ncount=bad\n", "[sample]\ncount=\n"])
def test_required_values_and_invalid_types(tmp_path: Path, text: str) -> None:
    """A missing required value and invalid overrides cannot fall back."""
    write(tmp_path, text)
    configured = registry(DomainSchema("sample", (SectionSchema("sample", (ValueRule("count", parse=int, required=True),)),)))
    with pytest.raises(ConfigurationError, match="count"):
        load_configuration(project(tmp_path), configured)


def test_families_and_every_domain_cross_section_validation(tmp_path: Path) -> None:
    """Validate every shipped owner once, including owners with no declarations."""
    calls: list[ConfigSections] = []
    schema = DomainSchema("sources", (SectionSchema("source:", (ValueRule("name", required=True),), family=True),), validate=calls.append)
    other = DomainSchema("other", (), validate=calls.append)
    write(tmp_path, "[source:a]\nname=alpha\n[source:b]\nname=beta\n")
    result = load_configuration(project(tmp_path), registry(schema, other))
    expected_calls = 2
    assert len(calls) == expected_calls
    assert calls[0] is calls[1]
    assert calls[0]["source:a"]["name"].value == "alpha"
    assert result.sections["source:b"]["name"].value == "beta"
    with pytest.raises(TypeError):
        cast("dict[str, ConfigValue]", result.sections["source:a"])["name"] = result.sections["source:b"]["name"]


@pytest.mark.parametrize("instance", ["", " ", "\t", " npm", "npm ", "\tnpm", "npm\t"])
@pytest.mark.parametrize("existing", ["", "[source:npm]\nname=first\n"])
def test_blank_or_padded_family_instances_fail_without_writes(tmp_path: Path, instance: str, existing: str) -> None:
    """Ambiguous instance names cannot stand alone or bypass duplicate checks."""
    section = "source:" + instance
    declaration = existing + f"[{section}]\nname=second\n"
    source = write(tmp_path, declaration)
    configured = registry(DomainSchema("sources", (SectionSchema("source:", (ValueRule("name"),), family=True),)))
    with pytest.raises(ConfigurationError) as caught:
        load_configuration(project(tmp_path), configured)
    assert caught.value.exit_code == INVALID_INPUT
    assert str(source) in str(caught.value)
    assert f"[{section}]" in str(caught.value)
    assert list(tmp_path.iterdir()) == [source]
    assert source.read_text(encoding="utf-8") == declaration


@pytest.mark.parametrize("family", [False, True])
def test_internal_whitespace_and_exact_fixed_names_are_preserved(tmp_path: Path, *, family: bool) -> None:
    """Family instances retain internal spaces; fixed names use exact ownership."""
    section = "source:npm public" if family else "source: npm"
    definition = "source:" if family else section
    configured = registry(DomainSchema("sources", (SectionSchema(definition, (ValueRule("name"),), family=family),)))
    write(tmp_path, f"[{section}]\nname=literal\n")
    result = load_configuration(project(tmp_path), configured)
    assert result.sections[section]["name"].value == "literal"
    assert {path.name for path in tmp_path.iterdir()} == {".release.ini"}


def test_domain_conflict_reports_owner_and_file(tmp_path: Path) -> None:
    """A cross-section domain failure blocks the whole load without writes."""
    def conflict(_sections: ConfigSections) -> None:
        msg = "overlapping ranges in [archive:a] and [archive:b]"
        raise ValueError(msg)
    configured = registry(DomainSchema("archives", (), validate=conflict))
    with pytest.raises(ConfigurationError, match=r"archives.*overlapping") as caught:
        load_configuration(project(tmp_path), configured)
    assert ".release.ini" in str(caught.value)
    assert list(tmp_path.iterdir()) == []


def test_managed_paths_resolve_without_creation(tmp_path: Path) -> None:
    """Managed schema values use the physical project boundary, retaining input."""
    configured = registry(DomainSchema("sample", (SectionSchema("sample", (ValueRule("file", default="future/version.txt", path_role="managed"),)),)))
    value = load_configuration(project(tmp_path), configured).sections["sample"]["file"]
    assert value.value == tmp_path / "future" / "version.txt"
    assert value.raw == "future/version.txt"
    assert list(tmp_path.iterdir()) == []
    write(tmp_path, "[sample]\nfile=../outside.txt\n")
    with pytest.raises(ConfigurationError, match=r"file.*outside\.txt"):
        load_configuration(project(tmp_path), configured)


def test_one_file_read_for_many_settings(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Parsing cost is one read followed by indexed per-setting lookups."""
    read = Path.read_text
    calls: list[Path] = []
    conversions: list[str] = []
    def convert(raw: str) -> int:
        conversions.append(raw)
        return int(raw)
    def counted(path: Path, *, encoding: str) -> str:
        calls.append(path)
        return read(path, encoding=encoding)
    count = 64
    rules = tuple(ValueRule(f"key{index}", parse=convert, default=str(index)) for index in range(count))
    configured = registry(DomainSchema("sample", (SectionSchema("sample", rules),)))
    write(tmp_path, "[sample]\n" + "".join(f"key{index}={index}\n" for index in range(count // 2)))
    monkeypatch.setattr(Path, "read_text", counted)
    result = load_configuration(project(tmp_path), configured)
    assert calls == [tmp_path / ".release.ini"]
    assert conversions == [str(index) for index in range(count)]
    assert len(result.sections["sample"]) == count


def test_disappearing_target_with_existing_entry_is_invalid(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A dangling link or raced target is not mistaken for an absent declaration."""
    write(tmp_path, "[tooling]\n")
    def missing(_path: Path, **_kwargs: object) -> str:
        msg = "target disappeared"
        raise FileNotFoundError(msg)
    monkeypatch.setattr(Path, "read_text", missing)
    with pytest.raises(ConfigurationError, match="target disappeared"):
        load_configuration(project(tmp_path))


def test_directory_and_foreign_configuration_are_rejected(tmp_path: Path) -> None:
    """Configuration cannot be a directory or cross a repository boundary."""
    declaration = tmp_path / ".release.ini"
    declaration.mkdir()
    with pytest.raises(ConfigurationError, match="read"):
        load_configuration(project(tmp_path))
    (declaration / ".git").mkdir()
    with pytest.raises(ConfigurationError, match="nested repository"):
        load_configuration(project(tmp_path))


def test_empty_managed_path_is_not_the_project_root(tmp_path: Path) -> None:
    """Empty explicit paths are invalid even when an owned default exists."""
    configured = registry(DomainSchema("sample", (SectionSchema("sample", (ValueRule("file", default="version.txt", path_role="managed"),)),)))
    write(tmp_path, "[sample]\nfile=\n")
    with pytest.raises(ConfigurationError, match="must not be empty"):
        load_configuration(project(tmp_path), configured)


@pytest.mark.parametrize("text", ["[git-cliff]\nexecutable=x.exe\n", "[git-cliff]\nversion=2.14.2\npath=bin\n"])
def test_git_cliff_is_a_known_section_without_an_executable_key(tmp_path: Path, text: str) -> None:
    """The section exists; any key other than `version` is unknown, like an executable."""
    write(tmp_path, text)
    with pytest.raises(ConfigurationError, match=r"^Unknown configuration key: .*\[git-cliff\]") as caught:
        load_configuration(project(tmp_path))
    assert caught.value.exit_code == INVALID_INPUT


@pytest.mark.parametrize("text", ["", "[git-cliff]\n"])
def test_shipped_table_defaults_an_omitted_version_to_the_admitted_pin(tmp_path: Path, text: str) -> None:
    """Since Step 7, an omitted key yields the defaulted 2.14.2, and an untested version lists it."""
    if text:
        write(tmp_path, text)
    value = load_configuration(project(tmp_path)).sections["git-cliff"]["version"]
    source = tmp_path / ".release.ini"
    assert (value.source, value.section, value.key, value.raw, value.value, value.defaulted) == (source, "git-cliff", "version", "2.14.2", "2.14.2", True)
    write(tmp_path, "[git-cliff]\nversion = 2.15.0\n")
    with pytest.raises(ConfigurationError) as caught:
        load_configuration(project(tmp_path))
    assert str(caught.value) == f"{source} [git-cliff] version='2.15.0': not a tested git-cliff pin; tested: 2.14.2"
    assert caught.value.exit_code == INVALID_INPUT


def test_shipped_table_admits_a_declared_2_14_2(tmp_path: Path) -> None:
    """A project that declares the admitted pin gets it as written, not defaulted."""
    write(tmp_path, "[git-cliff]\nversion = 2.14.2\n")
    value = load_configuration(project(tmp_path)).sections["git-cliff"]["version"]
    assert (value.raw, value.value, value.defaulted) == ("2.14.2", "2.14.2", False)


def test_synthetic_pin_default_and_untested_pin(tmp_path: Path) -> None:
    """An omitted key gets the manifest default with the source information of any default."""
    configured = registry(git_cliff_domain(_SYNTHETIC_PINS))
    value = load_configuration(project(tmp_path), configured).sections["git-cliff"]["version"]
    source = tmp_path / ".release.ini"
    assert (value.source, value.section, value.key, value.raw, value.value, value.defaulted) == (source, "git-cliff", "version", "2.14.2", "2.14.2", True)
    write(tmp_path, "[git-cliff]\nversion = 2.15.0\n")
    with pytest.raises(ConfigurationError) as caught:
        load_configuration(project(tmp_path), configured)
    assert str(caught.value) == f"{source} [git-cliff] version='2.15.0': not a tested git-cliff pin; tested: 2.14.2"
    assert caught.value.exit_code == INVALID_INPUT


_ARCHIVE = "[changelog-archive:0.1.0-0.13.9]\nfrom = 0.1.0\nto = 0.13.9\nfile = docs/CHANGELOG.v0.1.0-v0.13.9.md\n"


def test_read_domain_sees_a_file_changed_after_the_first_load(tmp_path: Path) -> None:
    """The locked replan reads the changelog domain again; the invocation's configuration keeps its first values."""
    write(tmp_path, "[changelog]\nmode = generated\n[git-cliff]\nversion = 2.14.2\n")
    first = load_configuration(project(tmp_path))
    write(tmp_path, "[changelog]\nmode = curated\nrecent-from = 0.14.0\n" + _ARCHIVE + "[git-cliff]\nversion = 2.14.2\n")
    fresh = read_domain(project(tmp_path), CHANGELOG_SCHEMA)
    assert sorted(fresh) == ["changelog", "changelog-archive:0.1.0-0.13.9"]
    assert (fresh["changelog"]["mode"].raw, fresh["changelog"]["recent-from"].raw) == ("curated", "0.14.0")
    assert fresh["changelog-archive:0.1.0-0.13.9"]["file"].value == tmp_path / "docs" / "CHANGELOG.v0.1.0-v0.13.9.md"
    assert first.sections["changelog"]["mode"].raw == "generated"
    assert "changelog-archive:0.1.0-0.13.9" not in first.sections


@pytest.mark.parametrize("text", ["", "[future]\nx=1\n"])
def test_read_domain_defaults_and_ignores_other_sections(tmp_path: Path, text: str) -> None:
    """No file gives the domain's defaults; a section no domain owns was the first load's concern."""
    if text:
        write(tmp_path, text)
    fresh = read_domain(project(tmp_path), CHANGELOG_SCHEMA)
    assert (list(fresh), fresh["changelog"]["mode"].defaulted) == (["changelog"], True)


@pytest.mark.parametrize(("text", "named"), [
    ("[changelog]\nrecent-from = 0.13.0\n" + _ARCHIVE, r"domain changelog: \[changelog\] recent-from='0\.13\.0'"),
    ("[changelog]\nmode\n", r"Cannot read configuration"),
    ("[changelog]\nunknown = 1\n", r"Unknown configuration key: .*\[changelog\] unknown"),
    ("[tooling]\nminimum-version = 1.0.0\n", r"requires tooling 1\.0\.0"),
])
def test_read_domain_fails_as_the_first_load_does(tmp_path: Path, text: str, named: str) -> None:
    """An invalid domain, a malformed file, an unknown key or a minimum gate fails with status 2."""
    write(tmp_path, text)
    with pytest.raises(ConfigurationError, match=named) as caught:
        read_domain(project(tmp_path), CHANGELOG_SCHEMA)
    assert caught.value.exit_code == INVALID_INPUT


@pytest.mark.parametrize(("declared", "trusted"), [("1.2.0", True), ("1.1.9", True), ("1.2.1", False), ("1.10.0", False)])
def test_read_domain_accepts_only_the_compared_minimum(tmp_path: Path, declared: str, *, trusted: bool) -> None:
    """A minimum raised after the first load was never compared with the tooling, so the fresh read stops."""
    write(tmp_path, f"[tooling]\nminimum-version = {declared}\n[changelog]\nmode = curated\n")
    checked = VersionToken(1, 2, 0)
    if trusted:
        assert read_domain(project(tmp_path), CHANGELOG_SCHEMA, checked=checked)["changelog"]["mode"].raw == "curated"
        return
    with pytest.raises(UntrustedConfigurationError, match="run the command again") as caught:
        read_domain(project(tmp_path), CHANGELOG_SCHEMA, checked=checked)
    assert caught.value.exit_code == INVALID_INPUT


def test_read_domain_refuses_an_archive_renamed_to_the_bare_family(tmp_path: Path) -> None:
    """A valid archive whose header loses its range after the first load fails the fresh read as the loader fails it."""
    write(tmp_path, "[changelog]\nrecent-from = 0.14.0\n" + _ARCHIVE)
    load_configuration(project(tmp_path))
    write(tmp_path, "[changelog]\nrecent-from = 0.14.0\n" + _ARCHIVE.replace("0.1.0-0.13.9]", "]"))
    for read in (lambda: read_domain(project(tmp_path), CHANGELOG_SCHEMA), lambda: load_configuration(project(tmp_path))):
        with pytest.raises(ConfigurationError, match=r"Unknown configuration section: .*\[changelog-archive:\]") as caught:
            read()
        assert caught.value.exit_code == INVALID_INPUT


def test_read_domain_runs_only_its_own_validator(tmp_path: Path) -> None:
    """Another domain's validator is not run on a fresh read of this one."""
    calls: list[str] = []
    sample = DomainSchema("sample", (SectionSchema("sample", (ValueRule("mode", default="safe"),)),), validate=lambda _sections: calls.append("sample"))
    write(tmp_path, "[sample]\nmode = strict\n")
    fresh = read_domain(project(tmp_path), sample)
    assert (fresh["sample"]["mode"].value, calls) == ("strict", ["sample"])


def _git_cliff_modules() -> set[str]:
    """Name the loaded modules of the git-cliff package."""
    return {name for name in sys.modules if name == _GIT_CLIFF or name.startswith(_GIT_CLIFF + ".")}


def test_loading_configuration_imports_only_the_manifest(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A fresh import and load of configuration pull the manifest and no other git-cliff module.

    The fresh modules are removed again on teardown, and the package attributes
    that the fresh import rebinds are restored, so later tests keep the classes
    they imported.
    """
    package = importlib.import_module("tools.release_workflow")
    for attribute in ("configuration", "schemas", "git_cliff"):
        monkeypatch.setattr(package, attribute, getattr(package, attribute))
    for name in ("tools.release_workflow.configuration", "tools.release_workflow.schemas", *_git_cliff_modules()):
        monkeypatch.delitem(sys.modules, name)
    fresh = importlib.import_module("tools.release_workflow.configuration")
    fresh.load_configuration(project(tmp_path))
    assert _git_cliff_modules() == {_GIT_CLIFF, _GIT_CLIFF + ".manifest"}


# eof
