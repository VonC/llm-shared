# Changelog management

<img src="../assets/logo-llm-shared-trail-transparent.png" alt="" width="200" align="right">

<!-- markdownlint-disable MD013 -->

The release engine's `changelog` and `fixes` commands keep a project's
`CHANGELOG.md` and its archives. In generated mode they render each section
from Git history with the pinned git-cliff; in curated mode they check a
changelog written by hand and never change it. They run through the release
launchers of
[Aliases and launchers](aliases-and-launchers.md#-release-foundation-launchers);
the statuses, streams and selector rules every release operation shares are in
[Automation and direct invocation](automation-and-direct-invocation.md#release-foundation-invocation).

## Invocation model

A person types `uc` (or `uvf`) in a checkout, or a script calls
`release_workflow.bat changelog --project-root C:\work\app`, naming the
project, or `--project-root-env RELEASE_PROJECT` to read its path from a
variable. A run that only refreshes the section of the version being
prepared writes at once. A run that moves sections between files, or
revises a released section, first shows a preview: on a console it asks,
defaulting to no; without a console it prints the preview, writes nothing, and
waits for a second run with `--accept`. Review the written files before
committing them.

Where to change what a reader sees:

| To change | Edit | Not |
| --- | --- | --- |
| the release notes of the version being prepared | the notes after the title line of `version.txt` | `CHANGELOG.md`: the next run rebuilds that section |
| the wording of generated commit lines | a rule in `.changelog-fixes.toml` (see [Fix rules](#fix-rules)) | the generated lines by hand |
| the commit list of a released section | `changelog <version>`, the explicit revision | anything else: released sections are kept byte for byte |

## Commands

| Command | Operation tokens | Generated mode | Curated mode |
| --- | --- | --- | --- |
| `changelog` | none or `latest` | refreshes the section of the version `version.txt` prepares, and applies any pending move between files | validates the changelog |
| `changelog` | `vX.Y.Z` or `X.Y.Z` | the version being prepared: the same refresh; a released version: the explicit revision of its commit list | prints that version's section |
| `fixes` | `init` | creates `.changelog-fixes.toml` when missing | prints a notice, changes nothing |
| `fixes` | `convert` | converts `.changelog.fixes`; fails when the TOML exists | prints a notice, changes nothing; fails when the TOML exists |
| `fixes` | `dry-run` | reports what each rule would change, writing nothing | prints a notice, reads nothing |

A snapshot token, a malformed version, an extra token or an unknown `fixes`
operation fails with status 2 before any file or Git read:

```text
release_workflow.bat changelog v0.13.0 --project-root C:\work\app
```

| Option | Applies to | Effect |
| --- | --- | --- |
| `--accept` | `changelog` | writes the plan the last preview of this checkout showed, when the files still give it; ignored with a notice when the run needs no confirmation |
| `--commit-list-lines <start>:<end>` | `changelog <released version>` | names the commit list to revise by line numbers of the file holding the section, `start` included and `end` excluded; `40:40` inserts before line 40 |

Any other command refuses both options with status 2, and
`--commit-list-lines` without a released version is refused the same way.

## The uc and uvf aliases

`bin\changelog.doskey` holds the two macros:

```text
uc="%LLM_SHARED_DIR%\bin\release_alias.bat" changelog $*
uvf="%LLM_SHARED_DIR%\bin\release_alias.bat" changelog $*
```

Both resolve the project from the current directory's Git worktree. `uvf` runs
the same command as `uc` and never prompts for a next snapshot. `senv.bat` does
not load the fragment yet.

## Output on standard output

Data is UTF-8 with LF line endings. Notices, the release selector's warnings,
the prompt and failures go to standard error.

| Run | Output |
| --- | --- |
| a writing `changelog` | one record per file, `created`, `replaced` or `deleted` and its root-relative path, in write order; then one `rendered <version> range=<range> commits=<n>` per rendered range |
| a `changelog` with nothing to write | `unchanged` |
| a preview | `preview: confirmation needed`, one line per file action and per moved, created or revised section, the line differences of a revision, then `end of preview` |
| curated validation | `valid sections=<n>`, the number of version sections checked |
| curated lookup | the section's exact text, its line endings turned to LF |
| `fixes init`, `fixes convert` | `created .changelog-fixes.toml` or `unchanged` |
| `fixes dry-run` | per rule and per file, the match count and each changed line before and after, with its line number; then a reminder that a zero count does not prove a rule unused |

A failure says what stopped, where (file and line), why, and what to type or
change, with the expected text when the engine knows it.

## Statuses

| Status | Meaning |
| --- | --- |
| `0` | written, `unchanged`, curated validation passed, a lookup, a dry run, or a no-op with a notice |
| `1` | git-cliff failed, a preview declined or not yet accepted, the files changed between the preview and the write, another operation holds the project, or a failed write whose files were all restored |
| `2` | invalid tokens, options, configuration or rules; a failed check before any write (headings, preambles, history, placement, links, order); git-cliff could not be provisioned; a [release or snapshot is pending](build-release-lifecycle.md#pending-release); the tooling is below the [project's minimum](automation-and-direct-invocation.md#minimum-tooling-version-of-a-project); or a stopped transition left evidence to inspect |
| `3` | a failed write left at least one file unrestored: the message names each one and its retained original |

A status 1 run whose standard output is a complete preview waits for
`--accept`; every other status 1 needs a fresh run. Status 2 needs the files
fixed first: `--accept` never overrides a failure.

## Configuration in .release.ini

```ini
[changelog]
mode = generated
recent-from = 0.14.0

[changelog-archive:0.1.0-0.13.9]
from = 0.1.0
to = 0.13.9
file = docs/CHANGELOG.v0.1.0-v0.13.9.md
```

| Section | Key | Rule |
| --- | --- | --- |
| `[changelog]` | `mode` | `generated` (default) or `curated` |
| `[changelog]` | `recent-from` | `X.Y.Z`; the first version the root keeps; required, and above every archive's `to`, once an archive is declared |
| `[changelog-archive:<from>-<to>]` | `from`, `to` | `X.Y.Z`, the inclusive range the archive holds; ranges never overlap |
| `[changelog-archive:<from>-<to>]` | `file` | exactly `docs/CHANGELOG.v<from>-v<to>.md` |

A release between two ranges, or between the last range and `recent-from`,
stops every generated run until a range holds it.

## Generated mode

The root starts with the header copied from `changelog-header.md`, then the
links to the archives, then the sections, newest first. Each archive starts
with its range title and a link back to the root. The engine writes:

- The section of the version being prepared, `## [vX.Y.Z-SNAPSHOT unreleased] <title>`,
  with the notes of `version.txt` and the commits since the last release tag
  HEAD reaches. A snapshot tag, or an engine release tag not yet validated,
  never starts that range.
- On the first run with no root, a section per release tag, dated by its
  annotated tag, titled and noted from the tag message.
- On a change of `.release.ini` ranges, the moves of released sections to the
  file their version now belongs to, copied byte for byte, after a preview.
- On `changelog <released version>`, the replacement of that section's commit
  list only, after a preview.

Released sections are otherwise never rewritten. `docs/CHANGELOG.provenance.json`
lists the archives the engine wrote and the place of each commit list it
wrote; only an archive it lists, unchanged since, is deleted when its sections
move away. git-cliff reads the project's `cliff.toml`, or the shipped default;
keys that would change which commits a range holds are refused. Pin, cache and
proxy rules are in [git-cliff provisioning](git-cliff-provisioning.md).

## Curated mode

With `mode = curated`, the engine never writes the changelog, never applies a
rule and never starts git-cliff. `changelog` checks the headings, that every
release HEAD reaches has a section and every versioned section a release,
the order, the files the ranges name, and the links between the root and each
archive; a version being prepared without its section yet is a notice.
`changelog <version>` prints one section.

## Fix rules

`.changelog-fixes.toml` holds the project's wording corrections, applied to
the text the engine generates: a created or revised section, never a kept
released section or the header.

```toml
[[rule]]
pattern = ' _main '
replace = ' `_main` '
```

Each `[[rule]]` has exactly `pattern`, a Python regular expression matched on
the UTF-8 bytes, and `replace`, literal text with `\1` to `\99` or `\g<N>` for
a group and `\n`, `\t` or `\\`. A quantifier right after a non-ASCII character
(`é+`) and a non-ASCII character in a class are refused: write `(?:é)+`. Three
built-in cleanups run first: bare URLs are wrapped in angle brackets, one
trailing space or tab is dropped, and a leading `*` list marker becomes `-`. A rule
may not change a section heading, leave a fenced block open, or name a group
its pattern lacks.

- `fixes init` creates the file from `.changelog.fixes` when that legacy file
  exists, otherwise from the commented starter
  ([templates](templates.md#-changelog-fixestemplatetoml)).
- `fixes convert` converts `.changelog.fixes`, with a notice for each line
  whose meaning changes, such as an `a => b` line, which now does what it
  says, or a `\1` replacement, which now writes the captured text.
- `fixes dry-run` shows what each rule would change in the root and every
  existing declared archive.
- A generated `changelog` run with no rules file creates it the same way, as
  part of its own write set.
- At release, with only `.changelog.fixes`, the rules are read in memory and
  nothing is written; once the TOML exists, a `.changelog.fixes` beside it is
  reported as ignored.

## Recovery

Each run that writes takes the project operation lock and keeps recovery
evidence in the artifact home (`.reviews` by default) until its writes are
complete. A failed write restores every file; when one cannot be restored,
status 3 names it and its retained original. Evidence left by an interrupted
run stops the next run with status 2, naming each file of its write set:
inspect it, restore what is needed and remove it, as
[Version sources](version-sources.md#recovery-evidence) describes for the
version transition. Evidence that belongs to a release or a snapshot is not
yours to remove: `crel` recovers a pending one, and a finished one stops
nothing.

Related: [Build release lifecycle](build-release-lifecycle.md),
[Version sources](version-sources.md),
[git-cliff provisioning](git-cliff-provisioning.md),
[Aliases and launchers](aliases-and-launchers.md).
