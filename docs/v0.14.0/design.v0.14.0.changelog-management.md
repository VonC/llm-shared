# Design v0.14.0: generated and curated changelog management

Reference feature request:
[feature-request.v0.14.0.changelog-management.md](feature-request.v0.14.0.changelog-management.md).

## Context for the changelog-management design

Items 1 to 3 of the sibling release tooling umbrella gave the release engine a
validated project root, a configuration reader, managed writes, an operation
lock, the `version` and `versions` commands, the shared stable and snapshot tag
selector, and a pinned git-cliff that the engine can start. No engine command
touches a changelog yet: dev_workflow's `uc` still runs `bash`, `sed`, `awk`,
`perl` and an unpinned git-cliff 2.7.0, and its range readers treat a snapshot
marker as a release.

Item 4 adds the changelog domain. The requirement settles the behavior through
its 24 clarifications and leaves four things to design: the explicit revision
action, the representation and comparison of section content, the
regeneration mechanism, and the evidence that the engine managed an archive.
This design chooses them, together with the command surface, the configuration
syntax, the git-cliff arguments, the fix-rule format and the multi-file write
that item 5 reuses at release.

The words of the requirement's "Changelog sections, release notes and notices"
section keep their meaning here. A section starts at a level-two heading line
and runs to the next one; the preamble is every line before the first section;
a configuration section is a bracketed group of `.release.ini`; an archive is a
declared `docs/CHANGELOG.vA.B.C-vD.E.F.md` file; release notes are the text a
person writes; a notice is a console message after which the command still
succeeds, and a failure is a message with a non-zero status.

Two more words recur in this design. A repartition is the move of whole
released sections between the root and the archives after the ranges in
`.release.ini` change, for example when `[changelog-archive:0.1.0-0.13.9]` is
split into `0.1.0-0.9.9` and `0.10.0-0.13.9`; the design builds it as a planned
write set shown in a preview that the person accepts. A digest is the SHA-256
fingerprint of some bytes, written as 64 hexadecimal characters: the same
bytes always give the same digest, and any change, even of one byte, gives a
different one. The plan digest is the digest of the listing of a planned write
set; the engine keeps it internally so that `--accept` accepts exactly the plan
it previewed. The provenance record keeps the digests of the archives and
commit lists the engine wrote. Digests are internal evidence only: none
appears in an option, in command output or in a message (user decision Q01).
The tracked provenance record is the one place where a digest can be seen, in
a Git diff of that file; neither a person nor a caller ever reads, copies or
supplies one (Q17).

## Scope and ownership of the v0.14.0 changelog-management design

The v0.14.0 outcomes of item 4 are:

1. `changelog` renders a generated changelog set or validates a curated one,
   through item 1's dispatcher, with the `uc` and `uvf` aliases.
2. Generated text comes from git-cliff runs whose ranges are item 2's
   selector ranges, so snapshot markers and unvalidated engine releases never
   open a section or lose a commit.
3. Released sections are authoritative: ordinary runs keep them byte for byte,
   archive moves carry them whole and provably, and only an explicit revision
   changes one.
4. `fixes` replaces the Perl fix step with declarative rules matched exactly as
   Perl matched them, and converts the legacy `.changelog.fixes`.
5. Every write is one planned, locked and restorable changelog transition,
   reused by item 5 inside its release transaction.

### Delivered by item 4 in v0.14.0

- The `changelog` and `fixes` handlers, their operation tokens, the
  `--accept` option, their output and status contract, and the `uc` and `uvf`
  alias fragment.
- The `tools/release_workflow/changelog/` package: the document model, the
  version classification, the renderer, the placement and archive policy, the
  curated validator, the fix-rule runner and converter, and the changelog
  transition.
- llm-shared's default `cliff.toml` and the commented starter rules template in
  `templates/`.
- The tracked provenance record `docs/CHANGELOG.provenance.json`, holding the
  archive digests and the commit-list baselines, its schema and its upkeep in
  every changelog write.
- The changelog domain schema of `.release.ini` and its cross-section
  validation.
- The in-process entry points that item 5 calls at release: planning with a
  captured release date, applying under a held lock, curated release
  validation and the rules transition reader.
- The parity recorder and its recorded expected files.
- The foundation extensions listed in
  [Foundation changes required by changelog management](#foundation-changes-required-by-changelog-management).

### Left to later items or later versions

- Release commits, tags, the tag annotation format, the transaction record and
  its recovery, and calling the changelog entry points from release `pre`:
  item 5, which must also create its tag annotations with Git's
  `--cleanup=verbatim`, so that a later first render finds the notes headings
  that the default cleanup removes today (Q14).
- Proposing archive ranges and writing `.release.ini` during setup, and
  bringing `uc` and `uvf` to consumers that do not load llm-shared's alias
  file: item 6.
- `/prepare-release` Steps 10, 11 and 13, its menus around the preview, the
  staging of the rules file, `.release.ini`, the archive set and its
  provenance record, and `prepare_release_notes`: item 7, which opens its
  approval menu only for a status 1 result whose stdout is a complete preview,
  runs a fresh preview after any other status 1 result, and promises
  checkout-wide acceptance (Q30).
- llm-shared's own archive ranges and rule conversion, the `senv.doskey`
  aliases, removing `filter.changelog` from existing clones, removing
  `update-changelog.sh`, and the complete-pipeline parity rehearsals: item 8.
- Creating a missing historical section in an existing root, a general
  broken-link audit, and fix rules applied to curated files.

## Confirmed codebase and tool facts for changelog management

| Existing code or data | Observed behavior | Design implication |
| --- | --- | --- |
| `tools/release_workflow/cli.py:41-58` | `Handler(execute, requires_input, validate_arguments)`; `SHIPPED_HANDLERS` holds `version` and `versions`; the validator sees the trailing tokens before any read | `changelog` and `fixes` join the table, each with a token validator |
| `tools/release_workflow/cli.py:101-106`, `invocation.py:182-189` | The root comes from `--project-root`, `--project-root-env`, or, for the `alias-batch` entry, discovery from the current directory's worktree; no positional root exists | The requirement's `changelog <root>` maps to item 1's root surface, as `versions range` already does |
| `tools/release_workflow/cli.py:104`, `inputs.py:36-62` | `--non-interactive` exists and is forced when stdin is not a console; the only prompt reads a payload; no acceptance or confirmation option exists | A confirmation prompt and an `--accept` option are new |
| `tools/release_workflow/results.py:45-47` | Public statuses are 0, 1, 2 and 3; any other becomes 1 | The changelog commands use the same four statuses |
| `tools/release_workflow/schemas.py:44-90, 176-180` | `ValueRule`, `SectionSchema(family=True)` for a literal prefix such as `source:`, `DomainSchema.validate` over all sections; `SHIPPED_SCHEMAS` holds tooling, version and git-cliff; the registry requires the complete tuple | The changelog domain adds a fixed `[changelog]` and a `changelog-archive:` family; its validator checks the instance names and the ranges |
| `tools/release_workflow/configuration.py:126-156` | Reads `.release.ini` once per invocation, interpolation off, rejects unknown sections and keys, validates every shipped domain before the handler runs | Invalid changelog settings fail every engine command before any write, even `version` |
| `tools/release_workflow/tags.py:86-143, 211-311` | `parse_name`, per-tag `eligibility`, `Boundary` with the most restrictive alias class, `select_range` returning `target`, `baseline`, `range`, `commits` and `warnings`; exclusions exist only as warning strings | The classification and history checks need two new public functions built on the same ancestry rule |
| `tools/release_workflow/tags.py:325-339` | `check_release_version` exists; no production caller | Q02 classification needs more than a yes or no: the state of every tag naming the version |
| `tools/release_workflow/git.py:70, 122-133` | `TagRecord(name, object_type, commit, annotation)`; no tagger date is read; Git 2.44 or later is required | A first render needs the tagger date and its offset, a new typed field |
| `tools/release_workflow/sources/anchor.py:39-81` | `parse_document` gives the token, the stripped title and the notes, everything after the first line feed, unchanged | The renderer reads the release notes and title through the anchor reader |
| `tools/release_workflow/managed_files.py:71-134` | `authorize_write`, `temporary_bytes` and `replace_bytes` replace one file atomically after a containment recheck; no multi-file transaction and no delete | A changelog write touches several files, creates and deletes some |
| `tools/release_workflow/version_evidence.py`, `version_transition.py:221-387` | The version transition captures originals in `a.version-transition.<timestamp>-<pid>`, writes in order, verifies, restores in reverse and reports status 3; `remove_managed` deletes one file | The same mechanism, generalized to creation and deletion, serves the changelog set |
| `tools/release_workflow/operation_lock.py:111-229` | `OperationLock` with `acquire`, `release`, `retain`, `transfer` and `verify_held`; only `versions set` takes it | Changelog writes take the same lock; item 5 passes its held lock |
| `tools/release_workflow/artifacts.py:78-125` | `resolve_artifacts` is read-only; `prepare_artifacts` creates the home, `.reviews` by default | Curated validation, lookups and dry runs never create the home |
| `tools/release_workflow/git_cliff/provisioning.py:305-326`, `invocation.py:83-155` | `provision(...)` returns a `GitCliffInvocation` allowing one run; `Policy.ENGINE` removes every `GIT_CLIFF_*` variable and closes stdin; captured output returns `ChildOutcome(status, stdout, stderr, timed_out)`; failures raise `ProvisioningError` (status 2); no engine caller yet | Each git-cliff run of the renderer provisions one invocation and reads its stdout in memory: no intermediate file |
| git-cliff 2.14.2 `--help` and three read-only runs on this checkout | `--tag-pattern`, `--skip-tags`, `--ignore-tags` and `--count-tags` override the `[git]` settings; with `--tag-pattern '^$' --skip-tags '^$'` the range `v0.13.0..v0.14.0` renders as one `## [unreleased] -` block; a full commit id is accepted as a range for the history through it, a tag name alone fails with `SetCommitRangeError` | The engine owns release boundaries by passing ranges of commit ids and patterns matching no tag; one heading proves no membership, so recorded evidence must show the rendered commits equal the range (see the testing approach) |
| `tools/dev_workflow/cliff.toml` (93 lines) | Body template renders `## [{{ version }}] - <date> - {{ message }}` or `## [unreleased] -`, then `### <group>` lists; footer stripped by `-s footer`; parsers map `feat`, `fix`, `doc`, `perf`, `refactor`, `style`, `test`, `chore`/`ci`, body `security` and `revert`, skip release chores and `wip`; `build` commits fall back to a `Build` group; tag settings commented out | The default `cliff.toml` keeps this policy and gains a `build` parser so `sed` is no longer needed for its label |
| `tools/dev_workflow/update-changelog.sh` | Range readers at lines 22, 25 and 49; `sed` at 41 to 46 adds the Build and Wip emoji, strips trailing blank lines, carriage returns and tag-message fragments; notes injected from `version.txt` line 2 onward under the unreleased heading; heading `## [vX.Y.Z-SNAPSHOT unreleased] <title> - <hash>` or, at release, `## [vX.Y.Z] - <today> - <title>`; cuts at 76 and 89; duplicate remover, header prepend, labeler and Perl afterwards | The engine composes headings itself and keeps only the commit list from git-cliff |
| `tools/dev_workflow/changelog_section_labeler.awk` | Appends a `(vX.Y.Z)` label, after one space, to every level-three heading line (`###`) of a section that has no such label; a snapshot section gets the version without `-SNAPSHOT` | Labels apply to generated content only, notes headings included |
| `tools/dev_workflow/update-changelog.fixes.tpl.pl`, `update-changelog.sh:160-206` | Three built-in rules; project rules appended; each applied to the whole file with `s///gee`; a `# PERL_CODE` line anywhere switches to pasted Perl, otherwise `regex => replacement` lines split at the first `=>` and trimmed; the starter template writes `'"<\1>"'`, which Perl evaluates as character 1, not a group | The converter reads both forms; a `\N` replacement is a deliberate behavior change worth a notice |
| llm-shared `CHANGELOG.md`, `changelog-header.md`, `.changelog.fixes`, tags | 2034 LF lines; 13 sections, 11 dated and 2 date-less (`v0.2.0`, `v0.1.0`); 93 level-three heading lines, all labeled, including `### Key changes`; no fence; a 7-line header; 2 `push` rules; no `.release.ini`; 14 annotated `vX.Y.Z` tags, subjects `YYYY-MM-DD -- <title>` from `v0.3.0`; tag bodies repeat the `version.txt` body; `v0.15.0` is not reachable from this branch, whose `version.txt` holds `0.14.0` with 131 commits after `v0.14.0` | Real cases for the classification, the first-render title and the parity inputs |
| `tools/dev_workflow/update-version.bat:506` | The release tag message is `version.txt` with its first line rewritten to `YYYY-MM-DD -- <title>` | The first render reads that subject form |
| workspace-halo `CHANGELOG.md`, tags | `## Unreleased`, then 24 bare `## X.Y.Z` sections down to `0.0.1`; five annotated tags from `v0.0.20`, mixing `0.0.21` and `v0.0.23` spellings and three subject forms; HEAD is `v0.0.24` | Curated validation, its naming-no-version section and its known untagged history |
| `tools/release_workflow/git_cliff/fixture_history.py`, `bundles/2.14.2/bundle.json` | A fast-import fixture with annotated stable and `-SNAPSHOT` tags covering the parser matrix; the bundle compares 2.7.0 and 2.14.2 per range and classifies the full-history differences as the 2.14.1 reachability fix | The parity fixtures reuse that history; per-range outputs already agree between the two versions |
| `tests/` | No test or fixture covers the legacy changelog pipeline | Parity evidence must be recorded once, outside the test suite |

These facts describe current code and data, not changes already made for this
topic.

## Target flow of the changelog commands

A generated run plans without side effects, asks when it must, then plans
again under the lock before writing:

```text
release_alias.bat changelog            (uc, uvf)
  cli          parse tokens and --accept (bad token: 2)
  foundation   root, Git, .release.ini with the changelog domain, artifacts declared
  changelog    mode = generated
  changelog    read version.txt; classify its version (refusal: 2)
  changelog    read changelog-header.md, the root, declared and candidate archives
  changelog    parse sections; check headings, preambles, history (failure: 2)
  git-cliff    provision and check the pinned binary, even with no render (2)
  fixes        automatic init in memory; read and check every rule (failure: 2)
  git-cliff    render each needed range, the first on that invocation (1)
  changelog    compose and reparse sections; place them; build preambles
  changelog    check completeness, order and history on the assembled set
  changelog    plan the write set and its digest
  changelog    preview and confirm a repartition or a revision (declined: 1)
  changelog    prepare artifacts, take the lock, check leftover evidence (Q31)
  changelog    read every input again; plan again, reusing unchanged renders
  transition   digest must match; evidence, ordered writes, verify, clean, unlock
```

A curated run stops after the checks and reads nothing it does not check:

```text
release_alias.bat changelog            (curated)
  changelog    read version.txt; classify its version
  changelog    read the root and every declared archive; parse sections
  changelog    headings, history, placement, order, duplicates, links
  changelog    report notices; exit 0, or fail with 2
```

Three boundaries matter, as in item 2. A run that ends before its transition
writes no project file and leaves no lock record, no evidence and no new rules
file. Before it returns a check failure, a refusal or a preview, and before it
prompts, it reconciles with leftover evidence under a brief lock (see
"Planning, locking and the confirmed plan"), so an interrupted write is always
reported first. The one exception to "no write" is ignored bookkeeping, never a
managed project file: a preview remembers its plan in a private record, and may
create the ignored artifact home for it (see `--accept` below). A failure
under the lock before the first write leaves every file as it was. A failure after the first write restores the whole changelog set,
including a rules file the run's automatic `init` created.

## Command surface of changelog management

### Commands, operation tokens and options

| Command | Operation tokens | Effect |
| --- | --- | --- |
| `changelog` | none or `latest` | Generated: ordinary refresh of the target section and any pending repartition. Curated: validation |
| `changelog` | `vX.Y.Z` or `X.Y.Z` | Generated: the version being prepared renders as usual; a released version is the explicit revision. Curated: read-only lookup of that version's section |
| `fixes` | `init` | Create `.changelog-fixes.toml` when missing, by conversion or from the starter |
| `fixes` | `convert` | Convert `.changelog.fixes`; fails when the TOML exists |
| `fixes` | `dry-run` | Report what each rule would change, writing nothing |

The root comes from item 1's explicit or alias surface, unchanged. A snapshot
token, a malformed version, an extra token or an unknown operation fails with
status 2 before any read.

`--accept` is the explicit acceptance option of the non-interactive form,
and it takes no value (user decision Q01). A non-interactive run that needs
confirmation prints its preview, writes no project file and fails with status
1; it also remembers the previewed plan in a private record of the artifact
home, `a.changelog-preview.local.json`, holding the plan digest and its time.
A later run with `--accept` plans again and writes only when the new plan
equals the remembered one; otherwise it writes nothing, fails with status 1,
prints the new preview and remembers that one instead, as Q01 decided, so an
immediate `--accept` of the unchanged files writes it. `--accept` with no
remembered preview fails, saying to run once without it to see what would
change. An interactive run prompts instead, defaulting to no, and needs no
record. `--accept` on a run that needs no confirmation is ignored with a
notice. No digest is ever printed or passed by a person or a caller.

The record is ignored bookkeeping, never a managed project file. Every read
that decides an acceptance and every change to the record happen under the
operation lock, each change after reading the record again, so an older
invocation can never erase a newer preview:

- A non-interactive preview, and an `--accept` run whose plan changed, whether
  the change shows in its first plan or only in its locked replan, write the
  record under the lock before printing the preview. A complete preview on
  stdout therefore always has its record, and it stays eligible for
  `--accept` while it remains the checkout's current record. When another
  operation holds the lock, the run prints no
  preview, writes no record and fails with status 1 for contention. In a fresh
  checkout, the first preview creates the ignored artifact home.
- The write that applies the remembered plan removes the record after the
  completion boundary, when it still holds that plan.
- A run whose locked plan needs no confirmation removes the record, which can
  no longer match a plan of the current files.
- A failure leaves it as it is: a later `--accept` writes only a plan whose
  digest, which covers the captured bytes of every file, equals the remembered
  one, so files repaired back to the previewed state accept that preview, and
  any other state fails as a changed plan.

Item 7 tells the cases apart from the result alone: a status 1 result whose
stdout is a complete preview can be shown and accepted while it remains the
checkout's current record; any other status 1 result, lock contention or a
git-cliff failure, needs a fresh preview run; status 2 needs the files fixed
first; status 3 is an incomplete restoration, whose diagnostic names each
unrestored file and its retained original.

The guarantee is checkout-wide: `--accept` writes the last preview of this
checkout, whichever run printed it, and only while the files still give its
plan. When two approval flows overlap in one checkout, an `--accept` from
either writes the last preview shown, which may be the other flow's: one
shared record cannot tie an acceptance to the flow that displayed it. Item 7
therefore promises checkout-wide acceptance, and no warning or per-flow record
is added (Q30).

`--accept`, like the prompt, accepts only a change the engine proposes in a
preview. It never validates a hand-made modification and never overrides a
failure: a failure writes nothing and remembers no preview, so an `--accept`
run after it fails as above. The way out of a failure is to fix the files by
hand, as its message says, and to run again; that run checks everything from
the start. For example, after the archive-preamble failure of requirement Q21,
typing the two expected lines makes the next `uc` pass with no option, while a
different wording of the link back fails again, since the preamble is
engine-owned. An obsolete archive edited by hand likewise stays refused
(requirement Q12), committed or not, until the edit is reverted, or until its
sections are moved by hand and the file is deleted.

`--commit-list-lines <start>:<end>` applies only to a revision: it names the
generated region by line numbers of the file holding the section, `start`
included and `end` excluded, when the section has no baseline or has changed
since the engine wrote it (Q15); `40:40` designates an empty region before
line 40. Any other use fails with status 2 before any read.

### Output contract of the changelog commands

Command data goes to stdout in UTF-8 with LF. Notices, the selector's
warnings, prompts and failures go to stderr, as item 1's renderer separates
them.

- A writing `changelog` run prints one record per affected file, `created`,
  `replaced` or `deleted` with its root-relative path, then one record per
  rendered range, `rendered <version> range=<range> commits=<n>`, the range and
  count being the selector's. A run that changes nothing prints `unchanged`.
- A preview starts with the line `preview: confirmation needed`, prints one
  line per file action and per moved, created or revised section, then, for a
  revision, the line differences of the revised section, in plain words, with
  no digest, and ends with the line `end of preview`. Only a non-interactive
  status 1 result whose stdout is such a complete preview, first line to last,
  waits for acceptance; lock contention, a git-cliff failure and every other
  failure print nothing on stdout, so item 7 opens its approval menu for a
  complete preview only.
- Curated validation prints `valid` and the number of version sections
  checked.
- A lookup prints the exact text of the section, its line endings normalized
  to LF.
- `fixes init` and `fixes convert` print `created .changelog-fixes.toml` or
  `unchanged`; `fixes dry-run` prints its report.

Every failure message follows one shape, the quality requirement Q21 asks for
the archive preamble: what stopped, where (file and line), why, and what to
type or change, with the expected text ready to copy when the engine knows it.
The line number is given whenever the failure concerns a line. A failure with
no line names its subject instead and the way out: a git-cliff failure or
timeout names the range and the configuration file and says to rerun once the
cause is fixed, and lock contention names the owner the lock record shows and
says to wait for it or to recover a dead owner as item 1 describes.

### Public statuses of the changelog commands

| Status | Meaning for changelog commands |
| --- | --- |
| 0 | Success: written, `unchanged`, curated validation passed, lookup, dry run, or a no-op with a notice |
| 1 | Execution failure: git-cliff failed or timed out, a declined or unaccepted preview, a confirmed plan that changed before the lock (after an interactive yes or with `--accept`), lock contention, for an empty plan or a would-be preview too, a failed write whose restoration completed, or a cleanup failure after the completion boundary |
| 2 | Invalid input or failed check before any write: tokens, configuration, rules, missing header, a classification refusal, any changelog check (headings, preambles, history, placement, gaps, duplicates, links, order, completeness), provisioning, or interrupted transition evidence |
| 3 | Restoration incomplete: at least one changelog file could not be restored and its original is retained |

### The uc and uvf aliases

Item 4 ships one alias fragment beside the launchers, in the form of
`bin/gcliff.doskey`:

```text
uc="%LLM_SHARED_DIR%\bin\release_alias.bat" changelog $*
uvf="%LLM_SHARED_DIR%\bin\release_alias.bat" changelog $*
```

Both use item 1's `alias-batch` entry, which resolves the project from the
current directory's Git worktree, never from `PRJ_DIR`. `uvf` runs the same
command as `uc` and never prompts for a next snapshot (requirement Q03). This
effort defines no `uv` or `uvr` alias. Item 8 copies the lines into
`senv.doskey`; item 6 brings them to other consumers.

## The changelog domain of .release.ini

### Configuration sections and keys of the changelog domain

```ini
[changelog]
mode = generated
recent-from = 0.14.0

[changelog-archive:0.1.0-0.13.9]
from = 0.1.0
to = 0.13.9
file = docs/CHANGELOG.v0.1.0-v0.13.9.md
```

| Configuration section | Key | Rule |
| --- | --- | --- |
| `[changelog]` | `mode` | `generated` (default) or `curated` |
| `[changelog]` | `recent-from` | `X.Y.Z` without `v` or suffix; optional |
| `[changelog-archive:<from>-<to>]` | `from`, `to` | Required, `X.Y.Z` without `v` or suffix |
| `[changelog-archive:<from>-<to>]` | `file` | Required managed path, exactly `docs/CHANGELOG.v<from>-v<to>.md` with forward slashes |

The configuration-section instance, the two bounds and the file name repeat
the same range on purpose: the name keeps each declaration unique for the
common reader, and the explicit `file` keeps the path visible to anyone
searching the configuration. The validator requires the three to agree, so no
spelling can drift.

### Cross-section validation of archive ranges

The domain validator runs with every engine command, before any write, and
fails with status 2 when:

- `from` is higher than `to`, comparing versions numerically;
- two declared ranges overlap;
- an archive is declared and `recent-from` is missing, or `recent-from` is not
  higher than every `to` (requirement Q10);
- an instance name, a bound or a file name disagrees with another.

Gaps cannot be checked here, since they depend on existing releases: the
placement check handles them. The validator never infers a bound.

## The changelog document model

### Lines, line endings and fenced blocks

A changelog file is read as UTF-8 bytes and split into lines that keep their
terminators. Every file of a generated set uses the root's line ending, LF or
CRLF: a file that mixes both, or an archive whose ending differs from the
root's, fails naming its first differing line. Generated text, the copied
header and the injected notes take that ending; a new root uses LF and a new
archive the root's. Moving a section therefore never changes a byte. Curated
files are never written, so their endings matter only to parsing.

Fenced code blocks follow CommonMark: a line of three or more backticks or
tildes, indented by at most three spaces, opens a block that a fence of the
same character and at least the same length closes. Lines inside are never
headings, links, labeled group headings or revision boundaries. A fence still
open at the end of a file fails in both modes, naming its opening line,
because it would hide every heading after it.

### Headings recognized in generated files

A level-two heading is a line starting with `##` followed by a space, a tab or
the end of the line, outside fenced blocks. In a generated file, every such
heading must have one of these forms (requirement Q04):

| Kind | Forms |
| --- | --- |
| Released, kept byte for byte | `## [vX.Y.Z] - YYYY-MM-DD - <title>`, `## [vX.Y.Z] - <title>`, and both with `X.Y.Z` |
| Unreleased, rebuilt by the engine | `## [vX.Y.Z-SNAPSHOT unreleased] <title>`, `## [vX.Y.Z unreleased] <title>`, and both ending with ` - ` and a 40-character hexadecimal hash |

Any other level-two heading, an indented one included, stops the run before
any write, naming its line. The title is everything after the fixed part and
may be empty. The heading's version key is the numeric `X.Y.Z` triple.

### Headings recognized in curated files

A curated release heading is `## X.Y.Z`, `## vX.Y.Z`, `## [X.Y.Z]` or
`## [vX.Y.Z]`, where the version token is complete, a bracket closes right
after it when one opens, and the end of the line or whitespace precedes any
free text (requirement Q09). A heading looks versioned when its text holds a
digit sequence of the shape `N.N.N` anywhere: such a heading that fits no form
fails, naming its line and the four forms. A heading that does not look
versioned, such as `## Unreleased`, names no version: it is a section boundary,
kept byte for byte and left out of every version check.

### Preambles of generated files

The generated root's preamble is the content of `changelog-header.md`, its
line endings normalized to the root's and its trailing blank lines removed,
then one blank line, then, when at least one archive is linked, the engine's
link block, newest range first, then one blank line before the first section:

```text
# LLM-Shared workflow tools

Shared instructions, skills, scripts, and Python tools ...

Older releases:

- [v0.1.0 to v0.13.9](docs/CHANGELOG.v0.1.0-v0.13.9.md)

## [v0.15.0-SNAPSHOT unreleased] <title>
```

A generated archive's preamble is its range title, one blank line and its link
back, then one blank line before its first section:

```text
# Changelog v0.1.0 to v0.13.9

Newer releases: [CHANGELOG.md](../CHANGELOG.md)
```

In bytes, with `E` the set's line ending, the root preamble is each header
line followed by `E`, then one `E`; when at least one archive is linked, the
line `Older releases:` and `E`, one `E`, then one line
`- [vA.B.C to vD.E.F](docs/CHANGELOG.vA.B.C-vD.E.F.md)` and `E` per linked
archive, newest range first, then one `E`. The archive preamble is
`# Changelog vA.B.C to vD.E.F` and `E`, one `E`,
`Newer releases: [CHANGELOG.md](../CHANGELOG.md)` and `E`, then one `E`. The
first section's heading line follows directly in both files.

The engine reads an existing root preamble as the header, one blank line and
an optional link block of that grammar; any other line, a stale header included,
stops the run, naming the line, showing the expected header lines and
explaining that the engine owns those bytes (requirement Q04). An existing
archive's preamble must equal the expected two lines exactly; otherwise every
generated run stops before any write, first render included, keeps the file,
shows both lines ready to type, names each line to insert, replace or remove,
and says that the engine cannot prove the file is its archive (requirement
Q21).

### Sections as byte spans

Parsing yields, per file, the preamble span and an ordered list of sections.
Each section records its file, its heading line number, its kind (released,
unreleased, naming no version), its version key and its span: the exact bytes
from the first byte of its heading to the byte before the next heading or the
end of the file, as the requirement defines a section, trailing blank and
space-only lines included. Two released sections are identical when their
spans are equal; that is the comparison every completeness, duplicate and
identity rule uses, on the actual working bytes.

An existing span is always copied verbatim, wherever it lands: inserting a new
section above it, moving it to the end of another file, or moving a former
last section ahead of another one never changes a byte of it. A heading may
follow an existing span directly: a span ending with a line ending can be
followed by a heading without an extra empty line. Only newly generated
material takes the canonical layout: a generated section followed by another
section ends with one empty line, and a generated section at the end of a file
ends with its last line ending. When an arrangement would have to change an
existing span, as when a span that ends without a line ending, because it was
the last of its file, must be followed by another section, the run refuses
before any write, naming the file and the missing line ending (Q05). Curated
files are never written, so their spans are only parsed.

A present section is identical to one the run would create when its span,
without its trailing blank lines, equals the generated content; the present
span is then kept unchanged, separator included.

## Version classification and release agreement

### Release history from the shared selector

Two new public functions extend item 2's selector, applying its ancestry rule
unchanged:

- The release history lists every eligible boundary reachable from HEAD,
  newest first, each with its tag records, tagger date and predecessor, so its
  range is exactly what `versions range <tag>` prints. It fails as
  `select_range` does on conflicting, ambiguous or independent tips, and it
  returns the excluded ineligible boundaries as data, with the same warnings.
- The version reservation lists every stable tag naming a given `X.Y.Z`, in
  either spelling, whatever its reachability, with its boundary class, whether
  HEAD reaches it and whether it is on HEAD.

Both cost a fixed number of Git calls: the tag listing with tagger dates, the
reachable-tag listing, one independence check and the HEAD commit.

### Classifying the version.txt version

An ordinary refresh classifies the core `X.Y.Z` of the `version.txt` token,
the snapshot suffix removed, in the order of requirement Q02:

| Case | Situation | Generated refresh | Curated validation |
| --- | --- | --- | --- |
| 1 | An eligible release of this history, tag on HEAD | Nothing to render; checks pass and a pending repartition still runs; a missing root gets a first render | Its section is required |
| 2 | An eligible release, tag below HEAD, commits after it | Refusal, status 2, naming the tag and pointing to `uver` | Its section is required; a notice points to `uver` |
| 3 | Reserved only by an unvalidated engine release or a tag HEAD does not reach | Refusal, status 2, naming the tag and its state; points to item 5's recovery or to `uver` | Failure, naming the tag and its state |
| 4 | No stable tag reserves it | The target: heading `## [vX.Y.Z unreleased] <title>` or `## [vX.Y.Z-SNAPSHOT unreleased] <title>`, the token as written | Its missing section is a notice |

An ambiguous tag naming the version fails in every case, naming it. A refusal
covers the whole refresh, a pending repartition included, and never applies to
an explicit revision. Two llm-shared examples: on this branch, `version.txt`
holds `0.14.0` and HEAD is 131 commits after `v0.14.0`, so `uc` refuses under
case 2; with `0.15.0-SNAPSHOT`, the `v0.15.0` tag on `main`, which this branch
does not reach, would refuse under case 3. The range baseline stays item 2's
eligible release, whatever the reserving tag.

### Releases and sections must agree

Before planning, when the root exists, the released sections of all source
files are checked against the release history (requirement Q05). A release
without a section, a released section whose version no eligible reachable tag
names, and a section named only by an unvalidated or unreachable tag each stop
the run before any write, listing every mismatch at once. The section of the
version being prepared or released is the exception for the missing-tag
direction: at release, the assembled check accepts the created release section
although its tag does not exist yet, and curated validation accepts the
forthcoming target's section, such as `## 0.0.25` written before its release.
A separate safeguard follows that exception in an ordinary generated refresh: a
released-form heading for the target version, which no tag names yet, stops
the run, since it is either an interrupted release or a hand edit (Q08). Item 4
ships before item 5's recovery, so the message gives the way out that exists
then: restore `version.txt` and `CHANGELOG.md` from the last commit, or change
the heading back to its unreleased form. An explicit revision of another
version stops on the same check, since it plans from the same set. A first
render skips this check beforehand and runs it on the assembled result.

Two released sections of one version, anywhere in the source files, stop the
run, naming both places and keeping both texts, even when their bytes are
equal. A section the run would create that is identical to a present one is
kept as it is; a different one stops the run.

## Rendering a generated section with git-cliff

### Configuration file selection

The project's `cliff.toml` at the root overrides llm-shared's default, which
ships as `tools/release_workflow/changelog/cliff.toml`. The engine always
passes the chosen file explicitly, so git-cliff's own discovery never applies
(Q26). Run without `-c` on 2026-12-01, git-cliff 2.14.2 read `cliff.toml`,
then `.cliff.toml`, then `.config/cliff.toml`, and also a `[tool.git-cliff]`
table in `pyproject.toml` and a `[package.metadata.git-cliff]` or
`[workspace.metadata.git-cliff]` table in `Cargo.toml`, while 2.7.0 ignored the
two dotted names. A notice names each of these found in the project and says
it is not read: `.cliff.toml` and `.config/cliff.toml` when the file exists,
`pyproject.toml` and `Cargo.toml` only when that git-cliff table exists, so an
ordinary Python or Rust manifest gets no notice.

The engine reads the chosen file with `tomllib` before any git-cliff run and
accepts only a closed set of tables and keys for the pinned 2.14.2, recorded
beside item 3's manifest and changed only with a new pin (Q12). The 2.14.2
binary declares 23 `[git]` keys, each accepted or refused:

| `[git]` key | Treatment |
| --- | --- |
| `conventional_commits`, `require_conventional`, `filter_unconventional`, `split_commits`, `protect_breaking_commits`, `filter_commits`, `fail_on_unmatched_commit` | Accepted: commit-group policy decided from each commit's message |
| `commit_parsers` | Accepted; each entry may hold only `message`, `body`, `footer`, `group`, `scope`, `default_scope`, `skip`, `field`, `pattern` and `sha` |
| `commit_preprocessors` | Accepted; each entry may hold only `pattern` and `replace` |
| `link_parsers` | Accepted; each entry may hold only `pattern`, `href` and `text` |
| `sort_commits`, `topo_order`, `topo_order_commits` | Accepted: they order commits, never select them |
| `tag_pattern`, `skip_tags`, `ignore_tags`, `count_tags` | Accepted and overridden by the engine's arguments |
| `limit_commits`, `limit_tags`, `use_branch_tags`, `include_paths`, `exclude_paths`, `recurse_submodules` | Refused: they change which commits or releases a range holds |

Outside `[git]`, only `[changelog]` is accepted, with `header`, `body`,
`footer`, `trim`, `render_always` and `postprocessors`, whose entries may hold
only `pattern` and `replace`. Any other table or key is refused, among them:

- `replace_command`, wherever it appears: on 2026-12-01 a preprocessor
  `{ pattern = '.*', replace_command = 'echo command-ran' }` made git-cliff
  2.14.2 run the command and use its output as the commit message, so a
  configuration would run code, which the declarative fix rules exist to
  avoid; dev_workflow's own file carries such an entry, commented out
  (`typos --write-changes -`);
- `[changelog] output`: on the same day, git-cliff 2.14.2 then wrote that file
  relative to its current directory, outside the transition, and printed
  nothing on stdout.

A refused table, key or entry fails before any git-cliff run with status 2,
naming the file, the table, the key and why: `limit_commits` truncates the
range by count, and `include_paths` or `exclude_paths` drop a commit by the
files it touches before any parser sees it, so a `feat:` commit touching only
`src/` disappears from a project whose filter includes only `docs/**`. A
project needing such a policy expresses it as commit parsers. The ordering
keys were measured on llm-shared's `v0.13.0..v0.14.0` with the engine's
arguments on 2026-12-01: dev_workflow's `topo_order = false` (its line 88),
`topo_order = true` and `topo_order_commits = true` rendered the same 237
bullets in the same order, and `sort_commits = "newest"` the same bullets in
another order.

git-cliff never reads the project file itself. In each planning pass the
engine reads the chosen file's bytes once, validates them, and writes exactly
those bytes to a new file in a private temporary directory outside the project,
created for that pass and removed after it; `-c` names that copy. A change to
the project file after validation therefore never reaches git-cliff, and a
reused render is always attributable to the bytes it was rendered with, which
are part of its cache key.

The default keeps dev_workflow's commit groups and skip rules unchanged and
adds one parser, `build` commits into the group `<!-- 99 -->🔨 Build`. Its
`<!-- 99 -->` prefix sorts after every other group, where the unparsed `Build`
group sorts today, and the template's `striptags` renders `### 🔨 Build`,
the bytes `sed` produced. The `Wip` relabel disappears with no effect, since
the `^wip` parser skips those commits. The parity comparison proves both,
comparing the order of the groups as well as their label bytes.

### git-cliff arguments and release boundaries

A run renders only the ranges of the sections it creates or rebuilds, never
every release. Released sections are kept byte for byte (requirement Q04), so
none is ever rendered again: an ordinary refresh renders one range, the
target's, from the last eligible release to HEAD; a rerun on the release whose
tag is on HEAD renders none; a release renders one, its new released section;
an explicit revision renders one, the named version's; a repartition renders
none, since it moves existing bytes. Only a first render, when the root is
missing, renders one range per release that no source file holds, once. On
llm-shared, a warm 2.14.2 run over `v0.13.0..v0.14.0` (239 commits) took
about 0.4 s on 2026-11-29, so an ordinary `uc` costs one such run, while a
first render of its 13 releases plus the target costs 14. Planning twice does
not double these counts: the locked pass reuses every render whose inputs did
not change (see "Planning, locking and the confirmed plan"). Rendering is
counted apart from the git-cliff preflight: every generated run provisions and
checks the pinned binary before the automatic `init`, even when it renders
nothing, as the requirement's "Operations that need git-cliff for changelog
work" asks. That provisioning's invocation serves the first render, each
further render provisions its own (Q11), and each provisioning runs item 3's
version check once.

Each render is one git-cliff run started through a freshly provisioned
`GitCliffInvocation` under `Policy.ENGINE`, with the project root as working
directory and its stdout captured in memory:

```text
-c <validated copy of cliff.toml> -w <root> --strip all
  --tag-pattern ^$ --skip-tags ^$ --ignore-tags ^$ --count-tags ^$
  -- <baseline commit>..<target commit>      (or <target commit> alone)
```

The range uses the peeled commit ids of the selector's baseline and target,
or the target commit alone for the full history through it. The four tag
patterns match no tag name, so whatever a project `cliff.toml` sets, git-cliff
opens no release inside the range and drops no commit for a tag. The release
boundaries are therefore exactly item 2's: a snapshot marker or an unvalidated
engine release inside the range leaves its commits where the selector put them,
on both sides of it. `--strip all` removes git-cliff's header and footer, since
the engine owns the preamble. Arguments are separate values, never a joined
command line, which also covers 2.14.1's multi-value parsing change.

A non-zero status, a timeout or output that is not UTF-8 fails the run with
status 1, the range and git-cliff's stderr, before any write.

### Reading the commit list from git-cliff output

The output of one run must contain at most one level-two heading, the
template's release heading, as the first non-blank line; the engine discards
it. Everything after it, without leading and trailing blank lines, is the
commit list. Empty output, from a range with no commit or only skipped ones, is
an empty commit list. Output with another level-two heading fails, naming the
configuration file, because the template must render one release per run with
its groups below level two.

### Composing a generated section

A generated section is built from scratch on every run, so the release notes
appear exactly once:

1. The heading: the classification's unreleased form, or at release
   `## [vX.Y.Z] - YYYY-MM-DD - <title>` with the date item 5 captured and the
   `version.txt` title.
2. The release notes: the `version.txt` body below its first line, as written
   apart from the set's line ending, trailing blank lines removed.
3. The commit list, after one blank line.
4. Labels: every level-three heading line (`###`) outside fenced blocks
   without a `(vX.Y.Z)` label gets one, after a space, with the core version,
   notes headings included, as the labeler does today.
5. The built-in cleanups, then the project rules, on the section's bytes.

The section must then still parse as one section with the same heading; a rule
that changes the heading or adds a level-two heading fails, naming the rule. A
fenced block left open by the notes or by a rule fails the same way before any
write, naming where the opening fence came from: the `version.txt` notes or
the rule (Q06).
Its separator from a following section is the canonical one of "Sections as
byte spans". When the section is released, at release or in a first render,
its commit list after labels and rules is recorded as that version's baseline
in the provenance record, for a later revision. Rerunning on unchanged inputs
gives the same bytes.

The target section is the only unreleased section of a generated set. An
earlier unreleased section of the target version is replaced, in either
heading form, hash-bearing ones included (requirement Q06). An unreleased
section of another version is dropped and named in the report, since unreleased
text is engine-owned and never authoritative. An unreleased section found in an
archive stops the run, naming it, because snapshot sections always stay in the
root.

### First render of missing history

When the root is missing, the run creates a section for each eligible release
of the history that no source file holds (requirement Q07):

- One git-cliff run per created section, over that release's selector range.
- Heading `## [vX.Y.Z] - YYYY-MM-DD - <title>`, always with `v`. The date is the
  calendar date of the tagger date in the tag's recorded offset, and the title
  is the whole first line of the tag message, as requirement Q07 decides.
  llm-shared's `v0.14.0` subject `2026-11-12 -- Groundhog Shares the Stopwatch`
  therefore gives
  `## [v0.14.0] - 2026-11-12 - 2026-11-12 -- Groundhog Shares the Stopwatch`.
  A title without the repeated date would need a new requirement decision on
  Q07; this design does not make it.
- The release notes are the tag message below its first line (Q14). Only
  recognized terminal metadata is removed: a `Release tooling:` trailer that
  is the last nonempty line, or the last but one before a final `[valid]`
  line, and that final `[valid]` line, the positions the umbrella fixes. The
  same text anywhere else stays, as prose. llm-shared's tag bodies repeat the
  `version.txt` body its release injected. The notes are the annotation as Git
  stored it: Git's default cleanup removed every line starting with `#` when
  llm-shared's tags were made, so no notes heading such as `### Key changes`
  comes back; item 5 tags verbatim from now on.
- A boundary with several aliases, such as historical `0.13.0` and `v0.13.0`
  on one commit, first passes item 2's eligibility, which takes the most
  restrictive class of its aliases, and gets item 2's name, its `vX.Y.Z` alias
  when it has one (item 2's design decision Q19). It then takes its title and
  notes from that naming alias, and its date from the annotated alias with the
  oldest tagger instant, compared as instants and written as the calendar date
  in that alias's recorded offset, so a `v` alias added later never gives the
  release its own date (Q27). Equal instants pick the naming alias. When the
  aliases' messages or tagger dates differ, a notice names both aliases, the
  alias that gave the date and the one that gave the title and notes.
- Git object types decide what an alias is. `git tag v0.13.0 0.13.0` over an
  annotated `0.13.0` makes a second ref to the same tag object: both aliases
  have object type `tag` and one annotation, so they give the same date, title
  and notes, with no notice. A lightweight alias is a ref to the commit
  itself, made by `git tag v0.13.0 <commit>` or
  `git tag v0.13.0 0.13.0^{commit}`. A boundary mixing such a ref with an
  annotated alias takes its date from the annotated alias, and its title and
  notes from the naming alias when it is annotated, otherwise from the
  annotated alias, an exception to Q27's naming-alias rule that the user
  confirmed (Q32); the notice names both.
- Labels, built-ins and project rules as for any generated section.

An eligible release whose aliases are all lightweight has no tagger date or
message and stops the run, naming them (requirement Q07); a mixed release
follows Q32. Created sections are placed by the archive policy,
inserted newest first into an existing archive whose preamble passes, keeping
every existing byte in order; the history check then runs on the assembled
result before any write. A first render whose plan only creates (the root, new
archives, sections inserted into existing archives) asks no confirmation. When
the same plan would also move an existing section or delete a file, for
example because an existing archive's sections now belong to another range,
it holds a repartition and needs its confirmation like any other
(requirement Q11).

### Explicit revision of a released section

`changelog vX.Y.Z` naming a released version in generated mode renders that
release's selector range again (requirement Q01) and proposes to replace only
the section's generated commit list, which it must first locate from evidence
(Q15). The fresh list is labeled with that version and passed through the
built-ins and project rules. The heading and every line outside the located
region stay in place byte for byte, blank lines included, so editorial text
keeps its position and grouping.

The evidence is the commit-list baseline of the provenance record. Whenever
the engine writes a released section, at release, in a first render or in a
revision, it records for that version the SHA-256 of the whole section span,
the offset of its commit list in lines from the heading, the list's line count
and the SHA-256 of the list, every digest on LF-normalized bytes. A revision
then decides from the section as it is now:

- the section digest still matches: the section is exactly as the engine
  wrote it, wherever a byte-preserving move put it since, so the list sits at
  the recorded offset; the engine checks the list digest there and replaces
  those lines with the fresh list;
- the section has changed: the engine cannot tell an edit inside the list from
  an edit elsewhere, even when a copy of the old list now sits in the notes, so
  it writes nothing and fails with status 2. It shows the candidates it can
  see, the lines at the recorded offset and every run matching the recorded
  list digest, each as a suggested range the author can correct, since an
  insertion above the real list shifts it away from the recorded offset, with
  their line numbers and the change each replacement would make; the author
  selects the actual range with `--commit-list-lines` or declines;
- the section has no baseline, as every section dev_workflow wrote: the same
  failure, with one candidate running from the first level-three heading
  outside fenced blocks that matches a fresh group heading to the end of the
  section's content.

`--commit-list-lines <start>:<end>` names the region by line numbers of the
file holding the section, `start` included and `end` excluded, so `40:40`
designates an empty region and inserts the fresh list before line 40. The
author can narrow a proposed candidate or name another range; the preview shows
the replacement, and the write, after acceptance, records the new baseline. A
recorded empty list keeps its offset with zero lines, which gives its insertion
point. Nothing ever requires deleting the provenance record to recover.

The revision previews the change, naming the file that holds the section and
showing the line differences, and writes only after the prompt or an
`--accept` run whose plan still matches that preview. An identical result is
`unchanged` with no prompt. A revision
requires a placement that already agrees with the configuration: with a
pending repartition, it fails and asks for an ordinary run first, so each
preview shows one kind of change.

### Recheck against git-cliff 2.14.2

The upstream changes the requirement lists are handled by construction or
measured:

| Upstream change | Handling |
| --- | --- |
| 2.10.0 empty default header and footer | `--strip all`; the engine writes the preamble from `changelog-header.md` |
| 2.10.0 skip-tag evaluation, include and exclude paths | No tag is skipped; path filters are refused as range-changing settings |
| 2.14.1 configuration discovery | `-c` is always explicit; measured on 2026-12-01, 2.7.0 ignored `.cliff.toml` and `.config/cliff.toml`, which 2.14.2 reads (Q26) |
| 2.14.1 reachability assignment, nested annotated tags | One release per run over selector ranges of commit ids |
| 2.14.2 parser matching | The parity recordings compare grouping, skips and the body `security` parser on the dev_workflow parser list |

## Placement across the root and archives

### Destinations and gaps

Each released section has exactly one destination, by numeric version: the
archive whose inclusive range contains it, otherwise the root when the
version is at least `recent-from`, or when no archive is declared. A version
in no range and below `recent-from` lies in a gap; the first such existing
release stops the run before any write, naming the release, the gap and the
configuration sections around it. A gap holding no release is allowed. The
unreleased target section always goes to the root, first; a curated section
naming no version takes no part.

A declared range that holds no existing release gets no file and no link,
with a notice (requirement Q13). A file already at that path is kept
unchanged with a notice, never linked or rewritten, and never deleted; a
released section inside it is checked like any other, which, with no eligible
release in that range, fails as a section without a tag (requirement Q22).

### Ownership evidence for obsolete archives

The source files of a generated run are the root, the declared archives that
exist, and the obsolete archives the engine can prove it wrote. Undeclared
files matching `docs/CHANGELOG.v*-v*.md` are candidates, found by one listing
of `docs/`. The proof is a tracked provenance record,
`docs/CHANGELOG.provenance.json`, that binds each engine write to a path and
its content (requirement Q12, design Q17) and also carries the commit-list
baselines a revision needs (Q15):

```json
{
  "schema": 1,
  "archives": [
    {"file": "docs/CHANGELOG.v0.1.0-v0.13.9.md", "sha256": "<64 hex>"}
  ],
  "sections": [
    {"version": "0.14.0", "section_sha256": "<64 hex>", "commit_list_offset": 14, "commit_list_lines": 120, "commit_list_sha256": "<64 hex>"}
  ]
}
```

The engine owns this record. Every changelog transition that writes an
archive or a released section rewrites it in the same write set: one archive
entry per archive the engine last wrote, sorted by path, and one section entry
per released section whose commit list it last wrote, sorted by version. Every
digest is the SHA-256 of the LF-normalized bytes, CRLF read as LF, so a clean
LF checkout and a clean CRLF checkout of the same commit agree. The record is
written, restored, staged and committed together with the archives, so every
clone and worktree holds the same evidence. A missing record proves nothing;
a record that does not parse, has an unknown schema or lists a path outside
the archive naming rule fails the run, naming it.

Before an obsolete archive can be deleted, the engine also reads its Git
state, with one status call for all candidates:

| Candidate | Classification | Effect |
| --- | --- | --- |
| Listed, normalized bytes match, tracked, no staged and no unstaged change | Engine-written obsolete archive | A source: its sections move to their declared destinations, and the file is deleted once each of them appears there exactly once, byte for byte |
| Listed, untracked, or with a staged or unstaged change | Known archive with local changes | The run stops before any write, naming the file and whether it is untracked, staged, unstaged or both |
| Listed, tracked and clean, normalized bytes differ from the record | Known archive changed by a commit | The run stops before any write, naming it and saying that a commit changed it after the engine wrote it |
| Not listed | Unowned file | Kept and reported: a notice when it holds no released section, a failure when its sections also exist in a declared destination |

A working file whose raw bytes differ from the engine's only by checkout line
endings matches after normalization; every mismatch diagnostic says whether
the difference is a staged change, an unstaged change or more than line
endings, so a checkout conversion is never reported as an edit. Completeness
comparisons keep using the actual working bytes.

An unowned file that holds the only copy of an eligible release leaves that
release missing from its destination, so the history check fails, naming the
file and explaining that the engine cannot prove it wrote it. A file recreated
by hand with the engine's preamble is therefore never deleted unless its
normalized bytes are exactly those the record holds and Git shows it clean.
Curated mode never writes the record and never deletes or moves anything. The
evidence costs one read of the record and the listing of `docs/` per
generated run, plus one status call when a candidate exists.

### Pending repartition, preview and acceptance

A repartition is pending when the planned set differs from the current files
by more than the rebuilt target section: an existing released section changes
file, a file is created or deleted to hold moved sections, or a link block
changes. A pending repartition needs confirmation (requirement Q11); the
target section's own rebuild and a creation-only first render need none, and a
revision has its own preview. The preview names every file written, created or deleted, and
every moving section with its old and new file:

```text
preview: confirmation needed
replace  CHANGELOG.md                         link block: 1 link, now 2
create   docs/CHANGELOG.v0.1.0-v0.9.9.md      v0.9.0 to v0.1.0, 9 sections
create   docs/CHANGELOG.v0.10.0-v0.13.9.md    v0.13.0 to v0.10.0, 3 sections
delete   docs/CHANGELOG.v0.1.0-v0.13.9.md     every section moved
end of preview
```

A "no" at the prompt, or a non-interactive run without `--accept` after that
preview, writes
nothing and fails with status 1, since the files still disagree with
`.release.ini`; the next run asks again. A run with nothing pending asks
nothing. A rerun on the release whose tag is on HEAD (case 1) renders nothing,
after the git-cliff preflight, but still runs a pending repartition with its
preview; with none pending, it writes nothing but a missing rules file (Q29)
and exits 0.

### Completeness and order checks on the assembled set

Before any write, the planned set is parsed again as the files it would write
and checked:

- Completeness: every released section present in the source files before the
  run appears exactly once after it, identical, in its declared destination.
  The only other released sections are those the run creates (the release's
  target section, a first render's sections) and the only changed one is a
  revision's target; the plan lists created, revised and moved sections
  apart. Any other difference stops the run with status 2 and writes nothing.
- Order: released sections are sorted newest first by numeric version in the
  root and in every archive, the unreleased target first in the root.
- History: the check of "Releases and sections must agree" on the result.
- Preambles: the root and every written archive have the expected preamble.

## Curated validation

### Curated checks and their order

Curated mode reads `version.txt`, the root and every existing declared
archive, and nothing else: no git-cliff, no `changelog-header.md`, no rules
file. It never writes, so it never prepares the artifact home or takes the
lock. Outside a release it runs, in this order, collecting every failure:

1. Headings, fenced blocks and duplicate versions across all files.
2. The history check against the release history (requirement Q05), with the
   curated exception of the classified target.
3. Placement: each version section in its destination by the same range
   policy, misplaced or duplicated sections reported with their expected file.
4. Order: version sections newest first in each file.
5. Links, as below.
6. The classification of the `version.txt` version (requirement Q08).

workspace-halo is the expected first failure: its root holds `## 0.0.19` down
to `## 0.0.1`, which no tag names, so validation fails, naming them, until its
own effort settles that history.

At release, item 5 calls curated validation with the release version, which
requires that version's section before any write, even when the release started
from a snapshot `version.txt`.

### Curated archive links

The root needs at least one working relative Markdown link to each declared
archive that holds a release, and each such archive at least one working link
back to the root (requirement Q23). A working link sits outside fenced blocks
and inline code spans and is either an inline link `[text](destination)` or a
reference link, `[text][label]`, `[label][]` or `[label]`, whose definition
`[label]: destination` exists; a definition that no reference uses renders no
link and does not count. The destination must be relative: not an absolute
URL, not starting with `/` or `\`, and not a drive path such as `C:`. Without
its `#` fragment and after percent-decoding, it must resolve from the linking
file's directory to the expected file. Repeats are accepted; a stale extra
mention is ignored. A file kept at the path of an empty declared range is
checked in both directions too (requirement Q22).

### Read-only lookup in a curated changelog

`changelog vX.Y.Z` in curated mode finds the section of that version in the
root or its destination archive and prints its content with LF line endings,
as the output contract requires, every other byte unchanged: a CRLF file prints
the same text with LF. A missing section fails with status 2, naming the files
searched. The lookup runs no other check.

## Fix rules without Perl

A fix rule is a pattern and a replacement applied as a find-and-replace to
the bytes of changelog text the engine generates. In a generated run, the
runner applies the three built-ins, then each rule of `.changelog-fixes.toml`
in file order, to every created or revised section and to nothing else: kept
released sections and the copied header are never rewritten. llm-shared's
first rule, `' _main '` replaced by ``' `_main` '``, turns the `v0.4.0` note
`resolves in the _main worktree` into ``resolves in the `_main` worktree``.
Legacy applied it to the whole file, so commit `e1e59f6f`, which added the
rule, rewrote that line of the already released `v0.4.0` section. Curated
mode generates no text, so a curated run never loads the runner and never
reads a rules file (requirement Q14 and Q24): "curated mode applies no fix
rule" means that no built-in or project rule ever changes a curated file.

### The .changelog-fixes.toml format and matching on bytes

```toml
[[rule]]
pattern = ' _main '
replace = ' `_main` '

[[rule]]
pattern = '(?<!`)draft\.vX\.Y\.Z\.<slug>\.md'
replace = '`draft.vX.Y.Z.<slug>.md`'
```

The file holds only `[[rule]]` tables with exactly the keys `pattern` and
`replace`; anything else fails, naming it. Rules run in file order after the
built-ins.

Patterns are Python `re` patterns compiled as bytes patterns and matched on
the UTF-8 bytes of the content, as Perl matched the legacy rules on the
changelog's bytes. On bytes, `.` matches one byte, `\s`, `\w`, `\d` and `\b`
are ASCII, and case folding is ASCII, exactly Perl's behavior on a string read
without a `use utf8` layer. That is what makes requirement Q16's equivalence,
non-ASCII text included, a property of the format rather than a translation
to prove. A non-ASCII literal in a pattern matches its UTF-8 bytes. A rule
whose result is not valid UTF-8 fails, naming the rule.

Two byte-level constructs mean something other than they show, so the runner
refuses them in every rule, converted or new, naming the rule and the
construct: a quantifier directly after a non-ASCII character, which binds only
its last byte (`é+` repeats the second byte of `é`), and a non-ASCII character
inside a character class, which stands for its separate bytes. `(?:é)+` or an
alternation states the intent. Byte width alone does not prove the accepted
grammar equivalent to Perl: the differential corpus of the parity section must
show it, and a construct with a demonstrated divergence is refused before any
conversion writes (Q19).

A replacement is literal text with these escapes only: `\1` to `\99` and
`\g<N>` for groups, `\n`, `\t` and `\\`. The runner parses it with its own
grammar when the file is read, and checks every group against the compiled
pattern, so an invalid escape or a missing group fails with the rule number and
the reason before any file is written, even when the rule would match nothing.

### The built-in cleanups

The three rules of the Perl template run first, as Python rules of the same
format: bare URLs wrapped in angle brackets
(`(?<!<)(https?:\S+)(?<!>)\b`, multiline), one trailing space or tab after a
non-space character removed, and a leading `*` list marker turned into a `-` marker.
They apply, like project rules, only to content being generated: a created or
revised section, never a kept released section or the copied header.

### Conversion from .changelog.fixes

`fixes convert`, `fixes init` and the transition reader share one parser of the
legacy file:

- When a line is exactly `# PERL_CODE`, the file is Perl. Lines before it may
  only be blank or comments, as legacy ignored them; lines after it may be
  blank, comments, `push @patterns, qr/<pattern>/<flags>;` or
  `push @replacements, '"<replacement>"';`, either one optionally followed by
  spaces and a `#` comment, which Perl ignored and the converter drops.
  Patterns and replacements pair by index, as Perl paired them, and their
  counts must be equal.
- Otherwise each non-blank, non-comment line must contain `=>`; it splits at
  the first `=>` and both sides are trimmed, as `update-changelog.sh` did.
  The left side is the author's regex, without the quotes and backslash
  doubling the script added; the right side is literal text with its group
  references (requirement Q15).

A pattern converts only within a closed subset that reads the same in Perl
and in Python on bytes: literals, escaped punctuation, `.`, `^`, `$`, `\A`,
`\d`, `\D`, `\w`, `\W`, `\s`, `\S`, `\b`, `\B`, `\n`, `\r`, `\t`, `\f`, `\xHH`,
character classes of those with ranges and negation, groups `( )`, `(?: )`,
lookarounds `(?= )`, `(?! )`, `(?<= )`, `(?<! )`, back-references `\1` to `\9`,
alternation and the quantifiers `*`, `+`, `?`, `{n}`, `{n,}`, `{n,m}` with
their lazy forms. The flags `i`, `m`, `s` and `x` become an inline `(?imsx)`
prefix. Everything else fails, naming the line and the construct: `\Z`, `\z`,
`\v`, `\h`, `\K`, `\G`, `\Q`, case modifiers such as `\u$1`, POSIX classes,
named or atomic groups, a `$` or `@` that Perl would interpolate, another
delimiter or any other statement (requirement Q16). The converted pattern must
then compile in Python; a fixed-width lookbehind Perl accepted but Python
rejects fails the same way.

A Perl replacement is one double-quoted string of literal text, `$N`, `${N}`
or `\N` and the escapes `\n`, `\t`, `\\`, `\"`, `\$` and `\@`; it becomes a
replacement of the TOML format with `\g<N>` group references. Perl evaluated
`\N` inside that string as an octal character, not a group, so each converted
`\N` gets a notice naming its line as a behavior change, like each converted
`=>` line.

The legacy runner, `update-changelog.fixes.tpl.pl`, applies each rule as
`s/$pattern/$replacement/gee`: the first evaluation yields the quoted string,
and the second evaluates that string as Perl code, where `\1` is the octal
escape for U+0001. Only a plain `s///` without `e` reads `\1` as group 1, with
Perl's warning `\1 better written as $1`. Run on 2026-11-29 with the runner's
statement and Perl, a project rule replacing `(foo_bar)` by `'"<\1>"'` gave
`<`, U+0001 and `>`, while `'"<$1>"'` gave `<foo_bar>`; through the whole
runner with appended project rules, the `\1` form wrote U+0001 the same way.
The converter maps both forms to `\g<1>`, so only the `\1` form changes
output. The starter template's two `\1` rules show no change in practice: the
built-ins run first with `$1`, so a URL is already wrapped and a trailing space
already removed when those rules run, and they match nothing.

The converter writes TOML text itself, since the standard library has no TOML
writer: one `[[rule]]` table per rule, each value a literal string when it has
no `'` or control character, otherwise a basic string with TOML escapes. It
reads its own output back with `tomllib` and requires the same rules before
writing. The comment lines directly above a rule's `push @patterns` line, or
above a `=>` line, become TOML comments above that rule, so
`# Wrap the _main worktree suffix in backticks.` stays with its rule; other
comment lines are dropped, and so is the structural `# PERL_CODE` marker, even
when it directly precedes the first rule (Q21). Carrying stops at a blank line
and at the marker, so comments above `# PERL_CODE` never reach the first rule.
Carried comments are copied literally: a `# cSpell: disable-next-line` carried
above a rule then applies to the `[[rule]]` line, and the converter neither
moves nor rewrites it. The starter template's comments after the `;` of its
lines 15 and 21 are accepted and dropped.

### The transition reader for brel

When `.changelog-fixes.toml` is missing, release preprocessing reads the
legacy file in memory with the same parser and subset, writes no file, and
prints a notice that the next `/prepare-release` converts it. Once the TOML
exists, it is the only rules file read, and a `.changelog.fixes` beside it
gets a one-line notice that it is ignored and can be deleted.

### fixes init, convert and dry-run

- `fixes init` creates `.changelog-fixes.toml` when it is missing, by
  conversion when `.changelog.fixes` exists, otherwise from
  `templates/changelog-fixes.template.toml`, a commented starter with no active
  rule. Over an existing file it changes nothing and exits 0.
- `fixes convert` fails before any write when the TOML exists, naming it
  (requirement Q20).
- A standalone `init` or `convert` writes at once through the changelog
  transition, under the lock.
- In a generated `changelog` run, the automatic `init` runs after the
  git-cliff preflight, so a missing tool never leaves a rules file behind,
  and before any render, in memory: the new rules file joins the run's write set and appears only if
  every phase succeeds (requirement Q19). It runs in every generated run that
  passes the classification refusals, a revision included, and also in a run
  that renders nothing, a rerun on the release whose tag is on HEAD or a pure
  repartition. When the rules file is missing, such a run converts
  `.changelog.fixes`, or creates the commented starter when no legacy file
  exists, and reports `created .changelog-fixes.toml`; only when the rules
  file already exists does a run with nothing else to write report
  `unchanged` (Q29).
- `fixes dry-run` applies, in memory, the built-ins then each project rule in
  run order to the complete root and every existing declared archive,
  preambles included, and reports per rule and per file the match count and
  each changed line, before and after, with its line number. It writes nothing,
  needs no git-cliff, and states that released sections change only through an
  explicit revision and that a zero count does not prove a rule unused
  (requirement Q17). An invalid rule fails it before any report.
- In curated mode, `fixes init`, `fixes dry-run` and `fixes convert` read no
  rules or changelog file, write nothing and exit 0 (requirement Q24 for the
  dry run, the same reason for the other two), except that `fixes convert`
  first applies requirement Q20: an existing `.changelog-fixes.toml` fails it
  with status 2, naming the file (Q22). `init` and `convert` print `unchanged`
  on stdout. On stderr each prints a notice that says in plain words why
  nothing happened and what to change, never the bare shorthand "curated mode
  applies no fix rule" (the user's Q22 qualification). Requirement Q24 gives
  the meaning of the dry-run notice, not its literal wording; these texts
  carry that meaning. In workspace-halo:

  ```text
  fixes init: nothing to do, this changelog is written by hand.
    .release.ini sets [changelog] mode = curated: you write CHANGELOG.md
    yourself and the engine never changes a line of it. So it never applies
    fix rules, the find-and-replace corrections that .changelog-fixes.toml
    holds for generated changelogs.
    No changelog or rules file was read; nothing was created or changed.
    To use fix rules, set mode = generated in .release.ini, then run
    fixes init again.
  ```

  ```text
  fixes convert: nothing to do, this changelog is written by hand.
    .release.ini sets [changelog] mode = curated: you write CHANGELOG.md
    yourself and the engine never changes a line of it. So it never applies
    fix rules, the find-and-replace corrections that .changelog-fixes.toml
    holds for generated changelogs.
    No changelog or rules file was read; nothing was converted or created.
    To convert .changelog.fixes, set mode = generated in .release.ini, then
    run fixes convert again.
  ```

  ```text
  fixes dry-run: nothing to preview, this changelog is written by hand.
    .release.ini sets [changelog] mode = curated: you write CHANGELOG.md
    yourself and the engine never changes a line of it. So no fix rule, a
    find-and-replace correction of .changelog-fixes.toml, ever applies here.
    No changelog or rules file was read; nothing was changed.
  ```

## The changelog transition and its write set

### Planning, locking and the confirmed plan

A plan is the complete write set: for each affected path, its action
(create, replace, delete), its captured bytes or absence, and its new bytes,
plus the lists of created, revised, moved and dropped sections and the
notices. Its digest is the SHA-256 of a canonical UTF-8 listing with one line
per affected path, sorted by root-relative path with `/` separators in byte
order. Each line holds four tab-separated fields and ends with a line feed: the
action (`create`, `replace` or `delete`), the path, the lowercase SHA-256 of
the captured bytes or the word `absent`, and the lowercase SHA-256 of the new
bytes or `absent`. The same plan therefore gives the same digest in every
process. The digest stays internal: it is compared, remembered for `--accept`
and recorded in the transition evidence, never shown. Planning has no side
effect.

An outcome found before the locked replan is reconciled with leftover evidence
before the run returns it. A check failure, a classification refusal or a
preview found in the first pass, and an interactive prompt about to be shown,
first take the operation lock briefly when the artifact home exists, and look
for evidence of either domain (Q31). Unfinished or unreadable evidence replaces
that outcome with the evidence diagnostic, status 2, since the interrupted
write may be its cause: nothing is printed on stdout, no record is written and
no prompt is shown. A lock held by another operation replaces it with lock
contention, status 1, with nothing on stdout. Otherwise the outcome stands: a
non-interactive preview writes its record during that brief lock and then
prints, and the lock is released before any prompt, so no person keeps it
while reading. When the artifact home does not exist, no evidence can exist
and no lock is taken, except by a non-interactive preview, which creates the
home to write its record.

Every generated run, even one whose plan is empty, then prepares the artifact
home and acquires item 1's operation lock, so a clean result is never reported
while another transition writes, as item 2's design decision Q05 chose (Q24).
Under the lock it looks for leftover evidence (Q31), then plans again from a
fresh read of every input the plan depends on: the changelog domain of
`.release.ini`, read and validated again rather than taken from the
invocation's first read, `version.txt`, `changelog-header.md`, the root, every
declared and candidate archive, the provenance record, the rules file or
`.changelog.fixes`, the chosen `cliff.toml`, and the Git state (HEAD, the tag
records with their tagger dates, and the status of candidate archives). A
change of archive destinations between the preview and the lock changes the
planned paths, so the old placement is never applied. Only this second plan is
written:

- After a confirmation, an interactive yes or an `--accept`, the run writes
  only when the second plan's digest equals the confirmed one; otherwise it
  writes nothing, fails with status 1, says that the files changed since the
  preview and prints the new preview. An `--accept` run also remembers it,
  under the lock it holds, so an immediate `--accept` can accept it (Q01); an
  interactive run asks for a new run.
- When the first plan needed no confirmation, the second plan is written as it
  is, unless it now needs one, for example because the ranges of `.release.ini`
  changed meanwhile: then it writes nothing and fails with status 1, printing
  its preview and, when it runs non-interactively, remembering it.

The prompt therefore happens before the lock: no person keeps the lock while
reading a preview (Q25).

The second pass costs no second git-cliff run in the ordinary case. Each
rendered commit list is kept with its render inputs: the peeled commit ids of
its range, the validated `cliff.toml` bytes given to git-cliff as a private
copy, and the pinned git-cliff version. Under the lock, a list whose inputs
are unchanged is reused, since the engine runs git-cliff with nothing else
that varies; a changed input, such as a commit added to HEAD since the first
pass, renders that range again. Any change to the validated configuration
bytes prevents reuse, while only a change of the planned file bytes or actions
invalidates a confirmation. An
ordinary `uc` therefore runs git-cliff once, and a first render of llm-shared's
13 releases plus its target 14 times, as Q10 counts, unless an input changes
between the two passes. Each render runs on its own provisioned invocation
(Q11), the first on the one the preflight provisioned, and a reused render
provisions nothing. A run that renders nothing, a rerun on the release whose
tag is on HEAD or a pure repartition, still provisions and checks git-cliff
once in its preflight, as the requirement asks, and fails with status 2 before
any write when the binary is unavailable.

### Recovery evidence, ordered writes and restoration

A transition is one write of a set of files that either completes or can be
put back. The shared managed-file transition is one piece of code doing the
part both domains need: it writes the evidence (a copy or the absence of each
path, and a manifest with each path's action, internal digest and state),
compares each file with its captured bytes just before touching it, creates,
replaces or deletes it through item 1's managed-write boundary, reads every
path back, marks the evidence `complete`, and restores in reverse order on
failure, with the statuses 0, 1 and 3. Each domain keeps what is its own: what
to write and in which order (version sources in path order with `version.txt`
last; the changelog order listed below), its evidence prefix
(`a.version-transition.` or `a.changelog-transition.`) and its messages.
Shared means one code path, not one combined write: a `versions set` and a
`changelog` run each keep their own evidence directory, and item 5's release
holds one restore handle per domain, both owned by its transaction identity.

The version transition's evidence mechanism becomes a shared managed-file
transition used by both domains, extended from replacement to creation and
deletion. A changelog transition:

1. Writes `a.changelog-transition.<timestamp>-<pid>` in the artifact home: a
   copy of every existing file of the write set, the absence of each file to
   create, and a manifest with the owner, each path, action and SHA-256, and
   state `writing`, flushed before the first write.
2. Writes in a fixed order of classes, each class in byte order of its
   root-relative paths: created archives, replaced archives, the root, the
   rules file when the run creates it, the provenance record, and deleted
   archives last. A created archive is a new archive file; a new rules file or
   a new provenance record keeps its own later place. Each write goes through
   item 1's managed-write boundary after comparing the current bytes with the
   captured ones.
3. Reads every path back in a fresh view and requires the planned bytes or
   absence, then records `complete`: the completion boundary.
4. Deletes the evidence, then releases the lock.

The order does not make every intermediate state consistent. A range change
never leaves a section missing: archive names follow their ranges, so the new
destinations are created before the old source is deleted. A section moving
between two files that both keep their names can be missing, as when a release
above `recent-from` sits by mistake in the retained archive
`docs/CHANGELOG.v0.1.0-v0.13.9.md`: the archive losing it is replaced before
the root gaining it, so a run stopped between those two writes leaves working
files where that section is missing, although the evidence holds its bytes. The
guarantee is recoverability (Q28): every original is in the evidence before the
first write, the evidence is never removed before the completion boundary, and
an interrupted state is never taken for a result.

Before the boundary, any failure restores every written path in reverse order,
recreating deleted files and removing created ones, and fails with status 1;
a path that cannot be restored keeps its retained original, the manifest
records `restoration-incomplete`, and the status is 3. After the boundary, a
cleanup failure returns status 1, stating that the changelog is written and
naming the residue.

Leftover evidence follows item 2's rules, extended to both domains (Q31).
Under the lock, a standalone writer, `versions set` or a changelog run, an
unchanged one included, looks for evidence with either prefix, also after
recovering the lock of a dead owner. Completed standalone residue of either
domain is removed with a notice; complete evidence owned by a lifecycle
transaction is not residue, and no standalone writer removes it. `writing`,
`restoration-incomplete` or unreadable evidence of either domain, and evidence
owned by another lifecycle transaction, complete or not, stop the writer and
item 5's release preflight with status 2, naming the evidence directory, its
owner and state, each path of its write set read from its manifest and, for
`restoration-incomplete`, each path still unrestored with its retained
original. An unreadable manifest is reported as such: the diagnostic says that
the write set cannot be listed and names the files the directory holds.
Read-only commands print a notice. A person restores the listed files
from the evidence and removes it: this version adds no recovery command, as
item 2's design decision Q06 chose for versions. Evidence owned by item 5's
transaction belongs to item 5, which checks it through its own handles and
restores through the handle below; the standalone check leaves it alone when
item 5 supplies that transaction.

### Reuse by item 5's release lifecycle

Item 5 calls the same planning and apply functions in process:

- Planning takes the release version and the release date item 5 captured
  once, and returns the plan with its exact write and delete set, the rules
  file and the provenance record included, which item 5 records in its
  transaction before the first write.
- Apply takes item 5's held lock, checked with `verify_held`, and its
  transaction identity; the evidence is owned by that identity, kept on
  success, and returned as a restore handle that item 5 uses during recovery.
  The apply function neither acquires nor releases a supplied lock and never
  removes lifecycle-owned evidence.
- Curated release validation and the rules transition reader are read-only
  functions.
- The renderer takes a git-cliff starter that provisions one invocation per
  run, so item 5 provisions before its first project write.

A release-time plan never prompts: a pending repartition at release fails the
release's preflight with the preview, since repartitions belong to
preparation.

## Parity with dev_workflow on frozen inputs

### Recorded legacy and git-cliff outputs

A recorder run by hand, outside the test suite, like item 3's harness,
produces the expected files once (requirement Q18):

- Frozen inputs: the synthetic histories of
  [the snapshot histories](feature-request.v0.14.0.changelog-management.md#snapshot-histories-each-switched-reader-is-tested-on),
  built with item 3's fast-import fixture, and llm-shared's inputs at a fixed
  commit whose `version.txt` holds a snapshot, chosen by the plan.
- The legacy output: `update-changelog.sh latest` run unchanged on each input,
  with `PRGS` pointing at a directory whose `git-cliffs/current/git-cliff.exe` is
  the pinned 2.14.2, so every difference comes from the pipeline; item 3's
  bundle already classifies the differences between git-cliff versions.
- The engine's git-cliff output for each of its exact argument lists on the same
  inputs, with each file's SHA-256 and the recording date.

Tests replay the recorded git-cliff outputs through a fake invocation and
compare the engine's root-only output with the legacy output byte for byte,
apart from the differences listed in the validation plan. Archives and curated
validation are tested against the engine's own expected results, since
dev_workflow has neither. my-project's 32 rules are covered by conversion tests
on synthetic rules using the same constructs, plus one private run.

### Intentional differences to list

- The hash-free unreleased heading, and the untagged stable form.
- Snapshot-marker and unvalidated-release ranges, where legacy truncated or
  repeated commits or opened a marker section.
- The effect of llm-shared's two rules, applied only to generated content
  rather than to the whole file on every run.
- The `\N` group reference of a converted replacement: where a matching
  project rule used `\1`, legacy wrote U+0001 and the converted rule writes the
  captured text; the starter template's two `\1` rules, which match nothing
  after the built-ins, show no difference (Q20).
- The removed `sed` passes on commit lines (` - vN... - ` fragments), if the
  frozen inputs hold one.
- Any other difference the comparison finds is removed, or listed with its
  reason before the validation plan is accepted.

The Perl equivalence of the accepted subset is recorded the same way, as a
differential corpus: the recorder runs Perl's `s///gee` and the Python runner
on patterns covering every accepted construct, with non-ASCII literals next to
quantifiers and inside classes, zero-width matches, captures and each flag,
over byte inputs holding non-ASCII text, and records Perl's results. Tests
compare the runner with them; a construct where they differ is refused by the
converter and the runner, or the subset is narrowed, before conversion is
allowed to write.

## Testing approach under the process-free policy

Unit tests start no process. Git observations come from item 2's repository
simulation, extended with tagger dates and path status; git-cliff comes from a fake invocation
that returns recorded or synthetic output and asserts the exact argument list;
files live in temporary directories. Each test call stays under one second,
with fixtures shared at module level where needed.

Native behavior is covered by the recordings above and by a recorded
membership check of the full argument vector: the pinned binary runs on a
fixture with snapshot markers on both sides of the baseline, an unvalidated
engine release, a merged branch and a project `cliff.toml` that sets all four
tag settings, and the commits it renders must equal, entry for entry after the
commit-group policy, `git rev-list` of the selector's range. One rendered
heading is not proof of membership. The same check runs with the shipped
default and with a project override of each accepted ordering key,
`topo_order`, `topo_order_commits` and `sort_commits`, which may change the
order of the commits but never which ones appear.

## Foundation changes required by changelog management

| Change | Earlier contract affected | Test impact |
| --- | --- | --- |
| `cli.py` adds the `changelog` and `fixes` handlers with token validators, and the `--accept` and `--commit-list-lines <start>:<end>` options | The handler table grows; other handlers reject both options | Parser and registry tests gain the two commands and the options |
| `inputs.py` adds a yes or no confirmation, interactive only | None: the payload prompt is unchanged | Prompt tests for interactive, non-interactive and non-console stdin |
| `schemas.py` adds the changelog schema to `SHIPPED_SCHEMAS` | None | Registry composition includes the changelog domain |
| `git.py` adds the tagger date with offset to tag records, and a status observation (tracked, staged, unstaged) for given paths | None: existing observations are unchanged | The repository simulation gains tagger dates and path status |
| `tags.py` adds the release history and the version reservation | None: `select_range` and `check_release_version` are unchanged | History ranges equal `select_range` per tag on every selector fixture |
| The version transition's evidence and restoration move to a shared managed-file transition with creation and deletion | None for the version domain: its evidence name, states, statuses and lifecycle reuse are unchanged | Version transition tests pass unchanged; new tests cover creation and deletion |
| Provisioning accepts the `changelog` caller name | None | Caller name in diagnostics |
| `configuration.py` offers a fresh read and validation of one domain, used under the lock | None: the invocation's first read is unchanged | The locked replan sees a `.release.ini` changed since the first read |
| The shared transition's evidence check looks for both prefixes (Q31) | Item 2's standalone `versions set` also stops on unfinished or unreadable changelog evidence | Evidence tests in both directions, after a lock recovery and on an unchanged run |

## Acceptance cases for the changelog-management design

AC1 to AC7 are the requirement's acceptance criteria in their order:
generated mode, headings and ranges, archives, curated mode, fix rules,
git-cliff preflight, writes and parity.

| Scenario | Expected outcome | Requirement |
| --- | --- | --- |
| `uc` twice on unchanged inputs, snapshot `0.15.0-SNAPSHOT` | Second run prints `unchanged`; the notes appear once | AC1 |
| Root holds `## [v0.15.0-SNAPSHOT unreleased] T - <hash>` | Replaced by `## [v0.15.0-SNAPSHOT unreleased] T`; no `filter.changelog` set | AC1, AC2 |
| `version.txt` `0.15.0`, no tag | Heading `## [v0.15.0 unreleased] T` | AC2 |
| `version.txt` `0.14.0`, `v0.14.0` below HEAD with commits after | Status 2 naming `v0.14.0` and pointing to `uver`; nothing written | AC1 |
| `version.txt` `0.15.0-SNAPSHOT`, `v0.15.0` on a branch HEAD does not reach | Status 2 naming the tag and its state | AC1 |
| Tag on HEAD is the `version.txt` release, files agree, `.changelog-fixes.toml` present | Status 0, `unchanged`, nothing rendered or written | AC1 |
| `v0.13.0`, commit A, `v0.14.0-SNAPSHOT`, commit B, HEAD | Range `v0.13.0..HEAD` with A and B; no marker section | AC2 |
| Marker on HEAD | Same range; heading unreleased, notes injected | AC2 |
| Unvalidated engine `v0.14.0` between eligible `v0.13.0` and HEAD | Range from `v0.13.0`; no `v0.14.0` section; selector warning shown | AC2 |
| Project `cliff.toml` with `tag_pattern`, `skip_tags`, `ignore_tags` and `count_tags` set, markers on both sides of the baseline and a merged branch | Rendered commits equal `git rev-list` of the selector's range after the commit groups; no marker section | AC2 |
| Project `cliff.toml` with `limit_commits` | Status 2 naming the file and key | AC2 |
| Project `cliff.toml` with `include_paths = ["docs/**"]`, a `feat:` commit touching only `src/` | Status 2 naming the file, the key and why; nothing rendered | AC2 |
| `## [v0.13.0]` in the root and in an archive | Status 2 naming both places; both kept | AC1 |
| Root heading `## [v0.13.0] notes` | Status 2 naming the line and the accepted forms | AC2 |
| Root line between the header and the first section that is not a link-block line | Status 2 naming it, with the expected preamble | AC3 |
| First render inserting a release above an archive's final section that ends with a space-only line and two empty lines | The archive keeps those bytes in order; the new section ends with one empty line | AC3 |
| A former last section, ending with its line ending and no blank line, moved ahead of another section | Its span copied verbatim; the next heading follows it directly | AC3 |
| A section moved to the end of another file | Its span copied verbatim, trailing blank lines included | AC3 |
| A span ending without a line ending that must be followed by another section | Status 2 naming the file and the missing line ending; nothing written | AC3 |
| `changelog v0.13.0` with a recorded baseline, after a parser change | Preview replacing only the recorded region; written after a yes or an `--accept` run whose plan still matches; new baseline recorded | AC1 |
| Same, groups `Old` and `Features` recorded, `Old` renamed `New` with a changed bullet | The region holding both groups is replaced: `Old` and its bullet disappear, `New` appears; nothing else moves | AC1 |
| Same, after a byte-preserving move of the section to an archive | The section digest still matches; the list at the recorded offset is replaced | AC1 |
| Same, an editorial bullet added inside the recorded list | Status 2: the section changed; candidates shown; original bytes kept | AC1 |
| Same, the old two-line list quoted in the notes after release, then the real list's bullet edited | Status 2: both passages survive; the recorded-offset and digest-match candidates are shown as suggested ranges, and the author selects the actual range with `--commit-list-lines` | AC1 |
| Same, an editorial `### 🚀 Features` heading with bullets added above the recorded list | Status 2; the recorded-offset candidate now points at the editorial lines and the digest-match candidate at the shifted real list; with `--commit-list-lines` naming the shifted real list, the revision proceeds and the editorial lines stay in place | AC1 |
| Same, unchanged section with blank lines between the groups and in the notes | No false refusal: the section matches its baseline | AC1 |
| Same, unchanged section holding one bullet text both in the notes and in the list | Only the list at the recorded offset is replaced | AC1 |
| Same, an empty fresh rendering | Preview removing the recorded list | AC1 |
| Revision of a legacy section with no baseline | Status 2 proposing a candidate line range; nothing written | AC1 |
| Same with `--commit-list-lines` naming the region | Preview replacing exactly those lines; baseline recorded on write | AC1 |
| Revision with `--commit-list-lines 40:40` on a section whose list is empty | Preview inserting the fresh list before line 40 | AC1 |
| Split `0.1.0-0.13.9` into two ranges, interactive, yes | Two archives created, the old one deleted, root link block of two links, provenance record updated | AC3 |
| Same split, non-interactive without `--accept` | Complete preview on stdout, from `preview: confirmation needed` to `end of preview`, status 1; no project file written; the private preview record kept | AC3 |
| Same split, `--accept` after its preview, root edited since | Status 1: the plan changed; nothing written; the new preview shown and remembered; an immediate second `--accept` writes it (Q01) | AC3 |
| Same, the root edited between the first plan and the lock of the `--accept` run | Status 1; nothing written; the new preview printed and remembered under the lock; an immediate `--accept` writes it | AC3 |
| Non-interactive preview while another operation holds the lock | Status 1 for contention; nothing on stdout; no record | AC3 |
| Fresh checkout with no artifact home, non-interactive split preview | Status 1 with the complete preview; the ignored artifact home holds only its `.gitignore` and the preview record; no project file written | AC3 |
| Two approval flows in one checkout: flow A shown P, the root edited, flow B shown Q, then A's `--accept` | Q is written, the last preview of the checkout, although A showed P (Q30) | AC3 |
| A preview, then a check failure, then `--accept` | Status 2 for the failure, the record kept; once the files are repaired to the previewed state, `--accept` writes the previewed plan; repaired otherwise, status 1 with the new preview | AC3 |
| Interactive yes, then the root or `.release.ini` changed before the lock | Status 1: nothing written; the new preview shown | AC3 |
| Ordinary refresh, archive ranges changed in `.release.ini` between the first pass and the lock | Status 1 with the preview of the now pending repartition; nothing written | AC3 |
| `--accept` with no earlier preview in this checkout | Status 1 saying to run once without `--accept` to see what would change | AC3 |
| Any preview or failure message | No digest appears | AC3 |
| Retained archive `docs/CHANGELOG.v0.1.0-v0.13.9.md` holding by mistake the `v0.14.0` section that belongs to the root (`recent-from = 0.14.0`), run killed after replacing the archive and before the root | The section is in neither working file and in the evidence; the next run reports the evidence with status 2, naming every path of its write set, not the history failure the missing section causes; restoring the files from the evidence gives the original bytes | AC7 |
| Undeclared archive not in the provenance record, holding sections also in a destination | Kept; status 2 naming it | AC3 |
| Obsolete archive in the record with a staged edit, its working file restored to the recorded bytes | Status 2 naming it and the staged change; nothing written | AC3 |
| Obsolete archive in the record, clean CRLF checkout of bytes recorded from LF | The normalized digest matches; the file is deleted after its sections move | AC3 |
| Obsolete archive in the record, changed by a later commit | Status 2 naming it and saying a commit changed it after the engine wrote it; nothing written | AC3 |
| File recreated by hand at an obsolete archive's path, engine preamble, not in the record | Kept and reported; its bytes survive | AC3 |
| No root, and an existing archive whose sections now belong to another range | Preview and confirmation of the repartition, not a silent first render | AC3 |
| `to = 0.13.9`, `recent-from = 0.14.0`, release `0.13.10` exists | Status 2 naming `0.13.10` and the gap | AC3 |
| Archive declared, `recent-from` missing | Configuration failure for every engine command | AC3 |
| Existing archive whose link back is missing | Status 2 showing both expected lines; file unchanged | AC3 |
| No root, archive `1.0.0-1.2.0` holding `1.0.0`, eligible annotated `v1.1.0` | `1.1.0` inserted above `1.0.0` with every archive byte kept; root created | AC3 |
| No root, eligible release whose only tag is lightweight | Status 2 naming it | AC1 |
| First render of llm-shared's `v0.14.0` | `## [v0.14.0] - 2026-11-12 - 2026-11-12 -- Groundhog Shares the Stopwatch`, the whole subject as title | AC1 |
| First render of a tag with a dated subject and a body ending with a `Release tooling:` trailer and `[valid]`, a `[valid]` line also inside its prose | Notes are the body without the two terminal lines; the prose line stays | AC1 |
| First render of `0.13.0` tagged 2025-10-06 and `v0.13.0` added on its commit on 2026-12-01 with a different message | Heading `## [v0.13.0] - 2025-10-06 - <first line of the v0.13.0 message>`, notes from `v0.13.0`; a notice names both aliases, the one that gave the date and the one that gave the title and notes | AC1 |
| Tag on HEAD, files valid, `.changelog.fixes` present and no TOML | Prints `created .changelog-fixes.toml`, status 0 | AC6 |
| Declared range with no release and no file | No file, no link, notice | AC3 |
| Curated root with a fenced `## 0.0.25` and the real `## 0.0.25` | Only the real heading counts | AC4 |
| Curated `## [0.0.25 notes` | Status 2 naming the line | AC4 |
| Curated `## Unreleased`, empty | Kept; no version check applies | AC4 |
| Curated `version.txt` `0.0.25-SNAPSHOT`, no `## 0.0.25` | Status 0 with a notice | AC4 |
| workspace-halo as it is, curated | Status 2 naming `0.0.19` to `0.0.1`; every file intact | AC4 |
| Curated archive linked only inside inline code | Status 2: no working link | AC4 |
| Curated root holding only an unused reference definition to the archive | Status 2: no working link | AC4 |
| Curated root linking the archive with `[archive][old]` and `[old]: docs/CHANGELOG.v0.0.1-v0.0.19.md` | The link counts | AC4 |
| Curated lookup in a CRLF file | The section's text printed with LF | AC4 |
| llm-shared's draft-name rule on non-ASCII text | Same matches as recorded Perl | AC5 |
| Rule pattern `é+` | Status 2 naming the rule and the quantifier on a non-ASCII character | AC5 |
| `.changelog.fixes` with `push @patterns, qr/\Z/;` | `convert` fails naming the line and `\Z`; nothing written | AC5 |
| Legacy line `v1\.2 => version 1.2` | Converted rule matches a literal dot; notice of the behavior change | AC5 |
| Push replacement `'"<\1>"'` | Converted to a group reference, with a notice | AC5 |
| TOML and `.changelog.fixes` both present | TOML read; one-line notice for the legacy file | AC5 |
| Rule with replacement `\3` and two groups, matching nothing | Status 2 naming the rule, before any write | AC5 |
| `fixes convert` with an existing TOML | Status 2 naming it | AC5 |
| Curated `fixes dry-run` | The plain-language notice, status 0, no rules or changelog file read | AC5 |
| Curated `fixes init` | The plain-language notice, `unchanged`, status 0; no rules or changelog file read, nothing created | AC5 |
| Curated `fixes convert`, `.changelog.fixes` present and no TOML | The plain-language notice, `unchanged`, status 0; `.changelog.fixes` not read, no TOML created | AC5 |
| Curated `fixes convert` with an existing `.changelog-fixes.toml` | Status 2 naming it (requirement Q20) | AC5 |
| Generated `uc`, git-cliff download fails | Status 2 with the provisioning diagnostic; no rules file created | AC6 |
| Curated validation with no git-cliff cache and no network | Succeeds | AC6 |
| Release preprocessing with only `.changelog.fixes` | Rules read in memory, notice, no new file | AC6 |
| Injected failure on the third of four writes | Earlier writes restored, created files removed; status 1 | AC7 |
| Injected failure while restoring | Status 3 naming the unrestored file and its retained copy | AC7 |
| Leftover `writing` changelog evidence | Next `uc` stops with status 2 naming it | AC7 |
| `uc` creating `.changelog-fixes.toml`, then a render failure | No rules file left; changelog unchanged | AC7 |
| Ordinary refresh with unchanged inputs between the two passes | One provisioning with its version check, and one render; the fake invocation records one call | AC1 |
| Project `cliff.toml` edited after validation and before git-cliff starts, renaming a group label | git-cliff reads the validated private copy; the locked replan sees new bytes, reuses no render and renders again; the new label changes the planned bytes, so a confirmed plan stops with status 1 and the new preview; an edit that changes no planned byte, such as a comment, renders again and keeps the confirmation | AC2 |
| Early check failure while unfinished changelog evidence exists | Status 2 with the evidence diagnostic, not the check failure | AC7 |
| Would-be preview while unfinished version evidence exists | Status 2 with the evidence diagnostic; no preview, no record (Q31) | AC7 |
| Evidence whose manifest cannot be read | Status 2 saying the write set cannot be listed and naming the files the directory holds | AC7 |
| Complete evidence owned by another lifecycle transaction | Status 2 naming it; never removed | AC7 |
| Empty plan while another operation holds the lock | Status 1 naming the lock owner; `unchanged` never printed (Q24) | AC7 |
| Root mixing LF and CRLF lines | Status 2 naming its first differing line | AC3 |
| Archive whose line ending differs from the root's | Status 2 naming its first differing line | AC3 |
| Fenced block left open at the end of an existing file, generated or curated | Status 2 naming its opening line | AC1, AC4 |
| `version.txt` notes opening a fence they never close | Status 2 naming the notes as its source; nothing written | AC1 |
| A project rule whose replacement leaves a fence open | Status 2 naming the rule; nothing written | AC5 |
| Root header differing from `changelog-header.md` | Status 2 naming the first differing line, showing the expected header and both ways out | AC1 |
| Released-form heading for the untagged `0.15.0` target in an ordinary refresh | Status 2 naming the line, both causes and the way out: restore `version.txt` and `CHANGELOG.md` from the last commit, or the unreleased heading form | AC1 |
| Same, during `changelog v0.13.0` | Status 2 on the same check | AC1 |
| Root holding `## [v0.14.0-SNAPSHOT unreleased]` while the target is `0.15.0-SNAPSHOT` | That section dropped and named in the report; the target's section written | AC1 |
| Archive holding an unreleased section | Status 2 naming it | AC3 |
| `changelog v0.13.0` while a repartition is pending | Status 2 asking for an ordinary run first | AC1 |
| Shipped default `cliff.toml` | Passes the key check and renders | AC2 |
| Project `cliff.toml` with `topo_order = false`, then `true`, then `sort_commits = "newest"` | Accepted; the same commits as with the default; only `sort_commits` changes their order | AC2 |
| Project `cliff.toml` with a preprocessor or postprocessor holding `replace_command` | Status 2 naming the file, table, key and why, before any git-cliff run | AC2 |
| Project `cliff.toml` with `[changelog] output`, `limit_tags`, `use_branch_tags`, `recurse_submodules` or another key outside the closed set | Status 2 naming it, before any git-cliff run | AC2 |
| `.cliff.toml` and `.config/cliff.toml` present beside the chosen file | A notice naming both as not read | AC2 |
| `pyproject.toml` with `[tool.git-cliff]`, `Cargo.toml` with `[package.metadata.git-cliff]` | A notice naming each as not read | AC2 |
| `pyproject.toml` with no git-cliff table | No notice | AC2 |
| First render, `git tag v0.13.0 0.13.0` over an annotated `0.13.0`: two refs, one tag object | Both aliases annotated with one annotation; the heading from it; no notice | AC1 |
| First render, annotated `0.13.0` and `v0.13.0` a ref to the commit itself | Date, title and notes from `0.13.0`; a notice names both (Q32) | AC1 |
| First render, `0.13.0` a ref to the commit itself and annotated `v0.13.0` | Date, title and notes from `v0.13.0`; a notice names both (Q32) | AC1 |
| First render, two annotated aliases with equal tagger instants in different offsets | The date from the naming alias, in its offset | AC1 |
| First render of a tag whose stored annotation lost its `#` lines to Git's cleanup | Notes are the stored body; no heading restored | AC1 |
| Rerun on the release whose tag is on HEAD, no `.changelog.fixes` and no TOML, git-cliff unavailable | Status 2 with the provisioning diagnostic; no file created | AC6 |
| Same, git-cliff available | One provisioning with its version check and no render; the commented starter created; prints `created .changelog-fixes.toml`, status 0 | AC6 |
| Pure repartition with `.changelog.fixes` and no TOML, git-cliff unavailable | Status 2 with the provisioning diagnostic; nothing written | AC6 |
| Same, git-cliff available | No render; the rules file converted in the repartition's write set | AC6 |
| Interrupted `versions set` leaving `writing` evidence, then `uc`, unchanged or not | Status 2 naming the version evidence (Q31) | AC7 |
| Interrupted changelog write leaving `writing` evidence, then `versions set` | Status 2 naming the changelog evidence (Q31) | AC7 |
| Completed standalone residue of either domain | Removed with a notice by the next writer of either domain | AC7 |
| The same three cases after recovering the lock of a dead owner | The same outcomes | AC7 |
| llm-shared frozen inputs, root only | Engine output equals the recorded legacy output apart from the listed differences | AC7 |

## Open questions for the v0.14.0 changelog-management design

### Q01: How the non-interactive form accepts a preview

Question description: requirement Q01 and Q11 say that a revision or a
repartition writes only after a confirmation, or, in the non-interactive form,
with "an explicit acceptance option". `/prepare-release` runs the engine
non-interactively: it gets the preview from a failed first run, shows it in its
own menu, then runs again with the acceptance option. Between the two runs,
something can change, for example the author edits `CHANGELOG.md` or a commit
lands. The design binds the option to the plan: every preview prints
`plan=<64 hex>`, the SHA-256 of the planned write set, and
`--accept <that digest>` writes only if the second run plans exactly the same
thing.

#### BBQ for Q01

A courier shows you the parcel list and asks you to sign. Signing "I accept any
delivery" lets a different parcel arrive under your name; signing the list's
reference number accepts only that list. A parcel swapped in between is
refused at the door.

In this picture: the parcel list is the preview, the reference number is the
plan digest, signing is the `--accept` option, the swapped parcel is a file
changed between the two runs, and refusing at the door is the status 1 failure
that writes nothing.

#### Options for Q01

- Option A: `--accept <plan digest>`, the digest the preview printed.
  - pro: accepts exactly what the person saw; a change between preview and
    write is caught and nothing is written.
  - pro: one option for both revision and repartition, since the digest already
    names which plan it accepts.
  - con: item 7 must carry a 64-character value from one run to the next.
- Option B: a plain `--accept` flag.
  - pro: simplest for scripts and for item 7.
  - con: accepts whatever the second run plans, even when it differs from the
    preview the person approved.
- Option C: two flags, `--accept-repartition` and `--accept-revision`.
  - pro: a script cannot accept a revision when it meant a repartition.
  - con: still accepts a plan different from the preview; two names to
    document for one idea.

#### Recommended option for Q01 (with arguments for this choice)

Option A: the requirement asks for an explicit acceptance of a preview, and
only a digest ties the acceptance to that preview. The kind of change is
already part of the plan, so separate flags add nothing that the digest does
not give. The cost for item 7 is to pass back one value it has just read.

#### Answer to Q01: option A (with reason why it must be accepted as the answer)

Option A: it is the only form where "accepted" means "accepted what was
shown", which is what a confirmation is for, and it closes the window between
the two non-interactive runs at no cost for interactive users, who simply
answer the prompt.

User decision: confirmed — option A2, an amendment the user chose on
2026-11-27: a plain `--accept`, taking no value, accepts only the last preview
shown in this checkout. The engine binds it internally to that plan with a
fingerprint remembered in the artifact home, and when the new plan differs it
writes nothing, shows the new preview and remembers that one instead. Reason
and comment: the user does not want a fingerprint to reach anything a person
or a caller handles ("you might need one and use it internally, but it cannot
leak into an API the user might need to manipulate"), so no digest appears in
an option, in command output or in a message; the check against the previewed
plan stays. The historical recommendation, option A with
`--accept <plan digest>`, is kept above for reference. Before choosing, the
user asked what an archive split and a digest are; both notions are now
introduced in the effort's documents.

### Q02: Shape of every changelog failure message

Question description: the user's qualification of requirement Q21 asked that
the archive-preamble failure tell the user "what to type, what to fix and
why", and said a design may propose the same quality for other diagnostics.
The design proposes one shape for every changelog failure: what stopped, where
(file and line), why, and what to type or change, with the expected text ready
to copy when the engine knows it. For example, a root heading
`## [v0.13.0] notes` fails with its line number, the accepted heading forms,
and the reason that the engine cannot tell who owns that line.

#### BBQ for Q02

A good mechanic does not only say "it failed": they point at the part, say why
it broke, and hand you the exact replacement part number. A mechanic who does
that only for the brakes leaves you guessing for everything else.

In this picture: the mechanic is the engine, the part is the file and line,
the reason is the "why", the replacement part number is the expected text
ready to copy, and the brakes are the archive preamble of requirement Q21.

#### Options for Q02

- Option A: every changelog failure follows the shape, with ready-to-copy text
  whenever the engine knows it.
  - pro: one quality bar the tests can check for every failure.
  - pro: failures are what stop `/prepare-release`; a clear one saves a
    round of guessing.
  - con: more wording to write and test per failure.
- Option B: only the archive-preamble failure follows it, as decided; other
  failures name the problem and its place.
  - pro: less to write.
  - con: two diagnostic styles in one command, and the user's stated goal stays
    limited to one case.

#### Recommended option for Q02 (with arguments for this choice)

Option A: the user's qualification states the goal in general terms, and most
failures already know the expected text (heading forms, preamble lines, the
configuration section to fix, the `uver` command). A uniform shape is also
easier to test than case-by-case wording.

#### Answer to Q02: option A (with reason why it must be accepted as the answer)

Option A: it applies the quality the user asked for to every failure that can
stop a release, and it costs only wording that the engine can produce from data
it already holds.

User decision: confirmed — option A, chosen by the user on 2026-11-28: every
changelog failure states what stopped, where (file and line whenever a line is
involved), why, and what to type or change, with ready-to-copy text when the
engine knows it; a failure with no line names its subject and the way out.
Comment: before choosing, the user asked whether the `--accept` of Q01 can
validate a hand-made modification of an archive whose failure was just shown;
it cannot, since acceptance confirms only a change the engine proposes in a
preview, and the requirement and the design now say so, with the Q21 preamble
and Q12 obsolete-archive examples.

### Q03: Status of a failed changelog check

Question description: item 1 fixes four public statuses: 0 success, 1
execution failure, 2 invalid input or failed preflight, 3 incomplete
restoration. Item 2 used 1 for `versions check` drift and 2 for problems in
the inputs. The design gives status 2 to every changelog check that fails
before any write (headings, preambles, history, placement, gaps, duplicates,
links, order, completeness) and keeps 1 for a run that started and failed, such
as a git-cliff error, a declined preview or a restored write.

#### BBQ for Q03

At an airport, "your passport is invalid" and "the plane broke down" are both
"you are not flying today", but the first sends you to fix your papers and the
second to wait for another plane. One sign for both makes everyone queue at
the wrong desk.

In this picture: the passport problem is a changelog check failing on the
project's files, the broken plane is a git-cliff or write failure, the two
desks are statuses 2 and 1, and a caller such as item 5 or item 7 is the
traveler reading the sign.

#### Options for Q03

- Option A: status 2 for every check before any write; 1 for failures of the
  run itself.
  - pro: 2 always means "change your files or configuration, then rerun";
    1 means "the operation failed or was declined".
  - pro: matches item 2's use of 2 for unsupported arrangements found while
    planning.
  - con: curated validation, a pure check, never returns 1 for a failed check,
    unlike `versions check`.
- Option B: status 1 for content checks, as `versions check` drift; 2 only for
  tokens and configuration.
  - pro: closer to `versions check`.
  - con: a bad heading and a git-cliff crash share one status, so callers must
    parse messages.
- Option C: a new public status for content checks.
  - pro: three distinct outcomes.
  - con: changes item 1's public status contract and every launcher, for a
    distinction 1 and 2 already carry.

#### Recommended option for Q03 (with arguments for this choice)

Option A: the useful distinction for a caller is whether the person must
change the inputs or retry the operation, and that is exactly the 2 or 1 split.
Drift in `versions check` is a report of a known state; a changelog check
failure is a refusal to proceed on inputs that must change.

#### Answer to Q03: option A (with reason why it must be accepted as the answer)

Option A: it keeps item 1's contract, follows item 2's use of 2 for input
problems found during planning, and lets `/prepare-release` route the user
without parsing text.

User decision: confirmed — option A, chosen by the user on 2026-11-28: every
changelog check that fails before any write (headings, preambles, history,
placement, gaps, duplicates, links, order, completeness) returns status 2,
meaning "change the files or the configuration, then rerun"; status 1 stays
for a run that started and failed (git-cliff failure or timeout, lock
contention, a declined or unaccepted preview, an `--accept` whose plan changed,
a restored write). No comment beyond the choice. Point left for the follow-up
review, not a change: status 1 groups a git-cliff failure with a preview
waiting for a yes, which a caller tells apart by the preview on stdout.

### Q04: Wording of the engine-owned root link block and archive preamble

Question description: requirement Q13 makes two preambles engine-owned: in the
root, after the header, a link block with one relative link per archive, newest
range first; in an archive, a one-line range title and a link back. Requirement
Q21 then refuses an archive whose preamble differs from the expected lines, so
the exact text becomes permanent in every consumer. The design proposes:

```text
Older releases:

- [v0.1.0 to v0.13.9](docs/CHANGELOG.v0.1.0-v0.13.9.md)
```

and, at the top of the archive:

```text
# Changelog v0.1.0 to v0.13.9

Newer releases: [CHANGELOG.md](../CHANGELOG.md)
```

#### BBQ for Q04

The signs in a library's archive room are screwed to the wall: once up, every
visitor sees them for years, and a sign in another wording means someone moved
things by hand. Choosing the words once, plainly, matters more than the font.

In this picture: the screwed signs are the engine-owned preamble lines, the
visitors are the readers of `CHANGELOG.md` and its archives on GitHub or in a
package, and a sign in another wording is the preamble mismatch that requirement
Q21 refuses.

#### Options for Q04

- Option A: the wording above: an `Older releases:` line and a bullet per
  archive in the root; `# Changelog vA to vB` and
  `Newer releases: [CHANGELOG.md](../CHANGELOG.md)` in the archive.
  - pro: plain words, readable rendered or raw; link texts name the range a
    reader looks for.
  - con: English only, fixed for every project.
- Option B: bullets only in the root, no introduction line; the archive title
  uses the file's spelling, `# CHANGELOG v0.1.0-v0.13.9`, and the link reads
  `[Back to CHANGELOG.md](../CHANGELOG.md)`.
  - pro: one line shorter in the root.
  - con: a bare list after the header does not say what it lists.
- Option C: titles naming the project, taken from the header's first line, such
  as `# LLM-Shared workflow tools: v0.1.0 to v0.13.9`.
  - pro: an archive opened alone says which project it belongs to.
  - con: a header change invalidates every archive preamble, which requirement
    Q21 then refuses until each is edited by hand.

#### Recommended option for Q04 (with arguments for this choice)

Option A: it reads well rendered and raw, the link texts carry the ranges, and
it depends on nothing that changes, so a valid preamble stays valid. The file
path in each link already identifies the project's repository.

#### Answer to Q04: option A (with reason why it must be accepted as the answer)

Option A: the wording is permanent, and option A is the clearest text that
stays stable when the header changes, which option C cannot.

User decision: confirmed — option A, chosen by the user on 2026-11-28: the
generated root's link block is the line `Older releases:`, one blank line and
one bullet `- [vA.B.C to vD.E.F](docs/CHANGELOG.vA.B.C-vD.E.F.md)` per linked
archive, newest range first; a generated archive's preamble is
`# Changelog vA.B.C to vD.E.F`, one blank line and
`Newer releases: [CHANGELOG.md](../CHANGELOG.md)`. The wording depends on
nothing that changes, so a header change never invalidates an archive. No
comment beyond the choice.

### Q05: Line endings across a generated changelog set

Question description: llm-shared's files are LF, but a Windows checkout with
`core.autocrlf=true`, or a consumer's own choice, can give a CRLF
`CHANGELOG.md`. Released sections must be kept byte for byte and moved byte for
byte between the root and archives. The design requires every file of a
generated set to use the root's ending: new text, the copied header and the
injected notes take it, a new archive inherits it, and a mixed file, or an
archive with a different ending, fails naming its first differing line.
Amended after review rounds 1 and 2: separators are settled in the design
body ("Sections as byte spans"). A section's span runs, as the requirement
defines it, to the next heading or the end of the file, trailing blank and
space-only lines included; an existing span is copied verbatim wherever it
lands, only newly generated material takes the canonical layout, and an
arrangement that would have to change an existing span, such as a span without
a final line ending that must be followed by another section, fails before any
write. This question covers only the line ending.

#### BBQ for Q05

Moving books between two shelves keeps them intact only if both shelves have
the same depth; otherwise each move means trimming or padding the book.
Requiring one shelf depth for the whole room lets every move be a plain move.

In this picture: the shelves are the root and the archive files, the shelf
depth is the line ending, trimming a book is converting a released section's
line endings during a move, and the plain move is the byte-for-byte guarantee
of the completeness check.

#### Options for Q05

- Option A: one ending for the whole set, the root's; mixed or differing files
  fail with their first differing line.
  - pro: every move and every comparison is truly byte for byte.
  - pro: CRLF projects keep working as they are.
  - con: a project that mixes endings must normalize once by hand.
- Option B: always LF; an existing CRLF file is converted on its first run.
  - pro: one rule, like legacy's carriage-return stripping.
  - con: every released section of a CRLF file changes once, which the
    completeness check must then exempt.
- Option C: each file keeps its own ending; moved sections are converted, and
  sections compare after normalization.
  - pro: tolerates any mix.
  - con: "byte for byte" becomes "equal after normalization", a weaker proof.

#### Recommended option for Q05 (with arguments for this choice)

Option A: it keeps the requirement's byte-for-byte promise literal, needs no
exemption, and only refuses an inconsistency that a person should settle
anyway.

#### Answer to Q05: option A (with reason why it must be accepted as the answer)

Option A: the archive rules are about proving nothing changed, and only a
single ending makes that proof a plain byte comparison.

User decision: confirmed — option A, chosen by the user on 2026-11-29: every
file of a generated set uses the root's line ending, LF or CRLF; a file that
mixes both, or an archive whose ending differs from the root's, fails with
status 2 before any write, naming its first differing line; generated text,
the copied header and the injected notes take that ending; a new root uses LF
and a new archive the root's. No comment beyond the choice. Point left for the
follow-up review, not a change: the acceptance table has no row yet for a
mixed file or for an archive whose ending differs from the root's.

### Q06: A fenced code block still open at the end of a file

Question description: requirement Q04 and Q09 say that a `##` line inside a
fenced code block is never a heading. Under CommonMark, a fence that is never
closed runs to the end of the file, so every heading after it becomes code.
In a changelog, that silently merges all later sections into one. The design
fails such a file in both modes, naming the line where the fence opens. The
same fence awareness applies when the engine labels group headings and when a
revision looks for the start of a commit list.

#### BBQ for Q06

A pair of quotation marks opened and never closed turns the rest of a
contract into a quotation: every later clause stops being binding. A careful
clerk rejects the document and points at the opening mark instead of quietly
reading it that way.

In this picture: the opening quotation mark is the unclosed fence, the later
clauses are the headings after it, the careful clerk is the engine, and
rejecting the document is the failure naming the fence's opening line.

#### Options for Q06

- Option A: fail in both modes, naming the opening line.
  - pro: the cause is named directly.
  - pro: no section is merged into another by accident.
  - con: a stricter reading than CommonMark renderers.
- Option B: follow CommonMark; the history and placement checks catch the
  hidden headings as missing sections.
  - pro: same reading as GitHub's renderer.
  - con: the failure names missing releases, far from the real cause, and a
    file with no later release section passes with merged content.

#### Recommended option for Q06 (with arguments for this choice)

Option A: an unclosed fence in a changelog is always a mistake, and naming it
directly is the Q02-style diagnostic; option B lets the same mistake surface
as a misleading "release without section".

#### Answer to Q06: option A (with reason why it must be accepted as the answer)

Option A: it turns a silent structural error into one precise message, before
any check depends on the wrong structure.

User decision: confirmed — option A, chosen by the user on 2026-11-29: a
fenced code block still open at the end of a file fails in both modes with
status 2, naming the line where the fence opens, before any check,
placement or repartition relies on the section list. No comment beyond the
choice. Points left for the follow-up review, not changes: the acceptance
table has no row yet for an unclosed fence in either mode, and the design
does not say whether `version.txt` notes holding an unclosed fence are refused
before the write or only on the next read.

### Q07: A root whose header no longer matches changelog-header.md

Question description: in generated mode the root's preamble is the content of
`changelog-header.md`, then the link block. When an author edits
`changelog-header.md`, the existing root still holds the old header. Legacy
`uc` simply prepended the new header each run. Requirement Q04 says any
preamble line other than the header and the link block stops the run, because
every byte needs a known owner. The design applies that strictly: a stale
header stops the run, shows the expected header lines and explains that the
engine owns them.

#### BBQ for Q07

A shop's window sign is printed from the master file. When the master changes,
the old sign in the window no longer matches it. Either the clerk stops and
asks, or the clerk replaces it, but then also replaces any note a colleague
taped next to it, because the clerk cannot tell the tape from the sign.

In this picture: the master file is `changelog-header.md`, the window sign is
the root's header lines, the taped note is a line an author added above the
first section, and replacing both is the silent rewrite that requirement Q04
forbids.

#### Options for Q07

- Option A: stop, show the expected header and explain, as designed.
  - pro: no line above the first section is ever lost silently.
  - con: a header edit needs one manual edit of the root too.
- Option B: treat everything above the link block or first section as the
  header region and rewrite it from `changelog-header.md`, with a preview and
  confirmation like a repartition.
  - pro: a header change propagates with one confirmation.
  - con: an added note is replaced as soon as someone confirms, and the
    preview must explain the difference.
- Option C: rewrite it silently, as legacy did.
  - pro: no friction.
  - con: re-opens requirement Q04: a note above the first section disappears.

#### Recommended option for Q07 (with arguments for this choice)

Option A: header edits are rare, the failure shows the exact lines to paste,
and it keeps requirement Q04's guarantee without a second confirmation path.

#### Answer to Q07: option A (with reason why it must be accepted as the answer)

Option A: it keeps every byte with a known owner at the cost of one copy and
paste on a rare edit, which the failure message makes mechanical.

User decision: confirmed — option A, chosen by the user on 2026-11-29: an
existing generated root whose header lines differ from `changelog-header.md`
(after its line endings are normalized to the root's and its trailing blank
lines removed) stops the run with status 2 before any write, names the first
differing line, shows the expected header lines ready to copy and explains
that the engine owns those bytes; nothing is rewritten, silently or through
`--accept`, which keeps its two kinds of proposal. No comment beyond the
choice. Points left for the follow-up review, not changes: the acceptance
table has no row yet for a header that differs from `changelog-header.md`,
and since the engine cannot tell which of the two files was edited, the fix
could name both ways out (paste the expected lines into the root, or copy the
root's lines into `changelog-header.md`).

### Q08: A released-form heading for the untagged target in an ordinary refresh

Question description: `version.txt` holds `0.15.0-SNAPSHOT`, no tag names
`0.15.0`, yet the root holds `## [v0.15.0] - 2026-11-30 - Title`. That happens
when a release was interrupted after its changelog write and before its tag,
or when someone typed it. Requirement Q05 exempts the target's section from
the "section without tag" check, but says nothing about a released-form
heading for it. The design stops the run, naming the section, and points to
item 5's recovery.

#### BBQ for Q08

A ticket stamped "used" for a train that has not left yet means either the
conductor stamped it early or someone forged the stamp. Throwing it away or
keeping it beside a fresh ticket both hide which one happened.

In this picture: the stamped ticket is the released-form heading, the train not
yet left is the untagged target version, the early stamp is an interrupted
release, the forgery is a hand edit, and the fresh ticket is the rebuilt
unreleased section.

#### Options for Q08

- Option A: stop, naming the section and pointing to item 5's recovery.
  - pro: an interrupted release is never silently undone or duplicated.
  - con: a person must look before the next `uc`.
- Option B: treat it as the target's unreleased section and rebuild it.
  - pro: no manual step.
  - con: discards the dated text of an interrupted release that item 5 may
    still need to recover.
- Option C: keep it and add the unreleased section above it.
  - pro: nothing is lost.
  - con: two sections for one version, which every later check must handle.

#### Recommended option for Q08 (with arguments for this choice)

Option A: the situation is abnormal and its two causes need different
remedies; only a stop with both named lets the person or item 5 choose.

#### Answer to Q08: option A (with reason why it must be accepted as the answer)

Option A: it keeps item 5's recovery evidence intact and never produces two
sections for one version.

User decision: confirmed — option A, chosen by the user on 2026-11-29: in an
ordinary generated refresh, a released-form heading for the target version,
which no tag names yet, stops the run with status 2 before any write, naming
its line and both causes: a release interrupted after its changelog write,
to recover, or a hand edit, to change back to the unreleased form. Nothing is
rebuilt or duplicated, and a pending repartition waits behind the stop. No
comment beyond the choice. Points left for the follow-up review, not changes:
item 4 ships before item 5, so until item 5's recovery exists the fix must
name a way out that does (such as restoring `version.txt` and `CHANGELOG.md`);
the design does not say what a revision run does while such a heading is
present; and the acceptance table has no row yet for this stop.

### Q09: An unreleased section of another version

Question description: the target is `0.15.0-SNAPSHOT`, but the root also holds
`## [v0.14.0-SNAPSHOT unreleased] Title`, for example after `version.txt` was
bumped by hand without a release. Requirement Q06 makes unreleased sections
engine-owned and rebuilt; legacy `uc` cut everything above the first released
heading, dropping such a section. The design drops it and names it in the
run report.

#### BBQ for Q09

A whiteboard in a meeting room holds today's agenda, rewritten every morning.
Yesterday's agenda still in a corner is not a record anyone relies on; the
person rewriting the board wipes it and mentions it.

In this picture: the whiteboard is the root's unreleased area, today's agenda
is the target's unreleased section, yesterday's agenda is the unreleased
section of another version, and mentioning it is the report line naming the
dropped section.

#### Options for Q09

- Option A: drop it and name it in the report.
  - pro: matches requirement Q06's ownership and legacy behavior.
  - con: a hand edit there is lost, as for any unreleased text.
- Option B: stop the run, naming it.
  - pro: a person decides.
  - con: blocks every refresh for text that is, by Q06, engine-owned and never
    authoritative.
- Option C: keep it in place.
  - pro: nothing removed.
  - con: the root then holds two unreleased sections, one of them stale
    forever.

#### Recommended option for Q09 (with arguments for this choice)

Option A: unreleased text is rebuilt on every run by decision Q06, so a stale
one carries no authority; reporting it keeps the drop visible.

#### Answer to Q09: option A (with reason why it must be accepted as the answer)

Option A: it applies Q06 consistently and keeps the root's single-unreleased
rule without blocking refreshes.

User decision: confirmed — option A, chosen by the user on 2026-11-29: an
unreleased section of a version other than the target, in the root, is
dropped and named in the run report (a notice, the run goes on and writes the
target's section); an unreleased section in an archive still stops the run.
No comment beyond the choice. Point left for the follow-up review, not a
change: the acceptance table has no row yet for the dropped section and its
report line.

### Q10: How git-cliff's release boundaries become item 2's

Question description: the requirement says git-cliff's release boundaries must
be the eligible releases of item 2's selector, whatever a project `cliff.toml`
sets, without `skip_tags`. A run of the pinned 2.14.2 on this checkout showed
two facts: with `--tag-pattern '^$'` a range renders as one unreleased block,
and a full commit id is a valid range for the history through it. The design
runs git-cliff once per section, over the selector's range given as commit ids,
with every tag setting overridden by a pattern that matches no tag, and keeps
only the commit list.

#### BBQ for Q10

To cut a ribbon into labeled pieces, you can either cut each piece yourself at
the marks you measured, or hand the whole ribbon to a machine and trust it to
cut at the same marks, then check its pieces. Cutting yourself costs one cut
per piece; the machine is faster but follows its own idea of where marks are.

In this picture: the ribbon is the commit history, the measured marks are item
2's eligible releases, cutting yourself is one git-cliff run per selector
range, the machine is one full-history git-cliff run with its tag settings, and
its own idea of marks is git-cliff's tag matching and reachability rules.

#### Options for Q10

- Option A: one run per section over selector ranges of commit ids, with tag
  patterns matching nothing.
  - pro: each section's commits are exactly the selector's range, by
    construction, whatever a project `cliff.toml` says.
  - pro: the template must render one heading per run, a simple contract.
  - con: a first render of llm-shared's 13 releases runs git-cliff 14 times.
- Option B: one full-history run with `--tag-pattern` an exact alternation of
  the eligible tag names, its output split at the release headings.
  - pro: one process.
  - con: boundaries follow git-cliff's reachability rules, which changed in
    2.14.1, and splitting depends on the project template's heading text.
- Option C: `--context` JSON, with the engine rendering the groups itself.
  - pro: full control.
  - con: replaces the project's template with the engine's, which defeats a
    project `cliff.toml`.

#### Recommended option for Q10 (with arguments for this choice)

Option A: the requirement's point is that boundaries come from the selector,
and option A makes that true by construction rather than by agreement between
two rule sets. Ordinary runs render one range; only a first render, which is
rare, runs more.

#### Answer to Q10: option A (with reason why it must be accepted as the answer)

Option A: it is the only option where a snapshot marker or an unvalidated
release cannot open a section even in principle, and it keeps the project's
template in charge of how groups look.

User decision: confirmed — option A, chosen by the user on 2026-11-29: one
git-cliff run per section the run creates or rebuilds, over the selector's
range given as commit ids, with the four tag settings overridden by `^$`,
keeping only the commit list. User comment: the user first asked whether
option A runs git-cliff for every range on every run, which would take too
much time; no: a run renders only the ranges it needs (one for an ordinary
refresh, a release or a revision, none for a repartition or a rerun on a
tagged HEAD, one per missing release only in a first render), now explained
in "git-cliff arguments and release boundaries".

### Q11: One provisioning per git-cliff run

Question description: item 3's `GitCliffInvocation` allows exactly one run,
then closes its use guard. With Q10 A, a first render needs one run per
created section, so the renderer provisions a fresh invocation for each run;
provisioning reuses the verified cache, checking it each time. The alternative
is to change item 3 so one invocation can run several times under one guard.

#### BBQ for Q11

A tool library lends a drill for one job and checks it at every return. For
ten jobs, you borrow ten times and it is checked ten times; a long-term loan
saves the trips but means the library changes its rules for you.

In this picture: the tool library is item 3's provisioning, the drill is the
git-cliff binary, one job is one render run, the check at return is the cache
verification, and the long-term loan is an invocation allowing several runs.

#### Options for Q11

- Option A: one provisioning per run; item 3 unchanged.
  - pro: no change to a completed item's tested contract.
  - pro: each run is checked, as item 3 designed.
  - con: a first render repeats the cache check once per release.
- Option B: extend `GitCliffInvocation` to allow several runs under one guard.
  - pro: one check for a multi-run render.
  - con: changes item 3's one-run contract and its tests, for a gain that
    matters only in a rare first render.

#### Recommended option for Q11 (with arguments for this choice)

Option A: ordinary runs render once, and a first render happens once per
project; the extra checks cost little and leave item 3 untouched.

#### Answer to Q11: option A (with reason why it must be accepted as the answer)

Option A: it avoids re-opening a completed item for a rare path, and keeps the
per-run guarantee item 3 was designed around.

User decision: confirmed — option A, chosen by the user on 2026-11-29: one
fresh provisioning per git-cliff run, item 3's one-run `GitCliffInvocation`
contract unchanged. No comment beyond the choice. Point left for the
follow-up review, not a change: the argument "the extra checks cost little"
could state the measured cost, since each reuse check starts git-cliff once
for its `--version` probe (about 0.37 s per check on the maintainer's
machine on 2026-11-29, about 5 s more for llm-shared's 14-run first render).

### Q12: Project cliff.toml settings that drop commits outside the commit groups

Question description: the requirement says only the commit-group policy may
remove entries from the selected range. Q10 overrides the tag settings, but a
project `cliff.toml` can drop commits in other ways: `[git] limit_commits`
keeps only the first N, and `include_paths` or `exclude_paths` drop a commit
by the files it touches before any commit parser sees it, so a `feat:` commit
touching only `src/` vanishes from a project whose filter includes only
`docs/**`. Amended after review round 1: the reviewer showed that refusing
`limit_commits` alone still lets path filters break the requirement. The
design now accepts in `[git]` only the commit-group policy, the settings that
decide from each commit's message whether and in which group it appears (such
as `commit_parsers` with their `skip`, `filter_unconventional` or
`filter_commits`), recorded as a list for the pinned 2.14.2, plus the tag
settings it overrides, and refuses every other key with its reason.

#### BBQ for Q12

A newspaper lets each section editor decide which stories run, but not a rule
like "print only the first ten stories that arrived" or "print only the stories
filed from the sports desk", which cut the news by arrival order or by desk
rather than by editorial choice.

In this picture: the section editors' choices are the commit parsers and their
skip rules, "the first ten stories" is `limit_commits`, "the sports desk" is
a path filter, the news of the day is the selector's range, and refusing those
rules is the configuration failure.

#### Options for Q12

- Option A: accept only a recorded list of commit-group keys for the pinned
  version; refuse every other `[git]` key, naming it and why.
  - pro: no setting outside the commit groups can drop a commit, including a
    key a later git-cliff version adds.
  - pro: each refusal explains itself and points to commit parsers.
  - con: the list must be reviewed with each new pin.
- Option B: refuse a named list of range-changing keys (`limit_commits`,
  `include_paths`, `exclude_paths`) and accept the rest.
  - pro: a shorter list.
  - con: a new range-changing key in a later version passes silently.
- Option C: refuse only `limit_commits`, the design's first proposal.
  - pro: the fewest refusals.
  - con: path filters silently drop commits, which contradicts the
    requirement.

#### Recommended option for Q12 (with arguments for this choice)

Option A: the requirement allows exactly one way to remove entries, and a
closed list is the only form that keeps it true as git-cliff evolves; the list
is reviewed with each pin, which item 3's admission already requires.

#### Answer to Q12: option A (with reason why it must be accepted as the answer)

Option A: it enforces the requirement for every setting the pinned binary
reads, explains each refusal, and still leaves projects free to choose their
commit groups.

User decision: confirmed — option A, chosen by the user on 2026-11-29: the
`[git]` table of the chosen `cliff.toml` may hold only the recorded
commit-group keys for the pinned 2.14.2 plus the four tag settings the engine
overrides; every other key fails with status 2 before any git-cliff run,
naming the file, the key and why, and pointing to commit parsers; the list is
reviewed with each new pin. No comment beyond the choice. Point left for the
follow-up review, not a change: dev_workflow's `cliff.toml` sets
`topo_order = false`, which the design's examples of the commit-group policy
do not cover, so the recorded list must decide it before the default, or a
project file copied from dev_workflow, is refused.

### Q13: The Build group label in the default cliff.toml

Question description: legacy `sed` turned `### Build` into `### 🔨 Build`
(and `### Wip` into `### 🚧 Wip`, which never appears since `wip` commits are
skipped). llm-shared's released sections hold nine `### 🔨 Build` headings. The
requirement drops `sed`. The design adds a `build` parser to the default
`cliff.toml`, with group `<!-- 99 -->🔨 Build`: the prefix keeps the group last,
where it sorts today, and the template renders the same bytes. The parity
recording proves it.

#### BBQ for Q13

A printer used to hand-stamp a logo on one chapter title after printing.
Moving the logo into the typesetting file gives the same page without the
extra stamping step.

In this picture: the hand stamp is the `sed` relabel, the chapter title is the
`### Build` group heading, the typesetting file is the default `cliff.toml`,
and the same page is the byte-identical `### 🔨 Build` that parity checks.

#### Options for Q13

- Option A: a `build` parser with group `<!-- 99 -->🔨 Build` in the default.
  - pro: no post-processing step; the label is where every other label lives.
  - con: relies on the group sort order, which parity must confirm.
- Option B: an engine built-in step that relabels `### Build`, as `sed` did.
  - pro: identical to legacy by construction.
  - con: a hidden rewrite of git-cliff output that a project `cliff.toml`
    cannot see or change.
- Option C: drop the emoji and list it as an intentional difference.
  - pro: simplest.
  - con: new sections differ from nine existing ones for no user benefit.

#### Recommended option for Q13 (with arguments for this choice)

Option A: it keeps the output and moves the rule into the configuration that
owns group names, where a project can override it like any other group.

#### Answer to Q13: option A (with reason why it must be accepted as the answer)

Option A: same bytes as today, one fewer engine rewrite, and a label that
projects control through their own `cliff.toml`.

User decision: confirmed — option A, chosen by the user on 2026-11-29: the
default `cliff.toml` gains a `build` parser with group
`<!-- 99 -->🔨 Build`, so new sections keep `### 🔨 Build` as the last group
with no post-processing step, and a project `cliff.toml` controls the label
like any other group; parity confirms the group order and label bytes. No
comment beyond the choice.

### Q14: Release notes of a first-render section

Question description: requirement Q07 decides the created heading: dated with
the tagger date, and "the first line of the tag message as title". Amended
after review round 1: the first version of this design stripped the leading
date and its `--` separator from llm-shared's subjects; the reviewer pointed out that
this changes a settled requirement rule, so the design now takes the whole
first line, which gives
`## [v0.14.0] - 2026-11-12 - 2026-11-12 -- Groundhog Shares the Stopwatch`
for llm-shared. A title without the repeated date needs an explicit
requirement decision reopening Q07, outside this question. What remains to
choose is the section body. The tag message below its first line holds the
release notes the release injected (llm-shared's tag bodies repeat the
`version.txt` body), followed, for an engine tag, by its `Release tooling:`
trailer and `[valid]` line. The design uses that body as the release notes and
removes only those two lines at the terminal positions the umbrella fixes,
keeping identical-looking text anywhere else.

#### BBQ for Q14

Rebuilding a lost photo album from the negatives, you can print each photo
with the note written on its sleeve, or without it. The lab's stamps at the
bottom of the sleeve are not part of the family's note and are left out, but a
sentence in the note that happens to look like a stamp stays.

In this picture: the lost album is a missing `CHANGELOG.md`, the negatives are
the release tags, the note on the sleeve is the tag body holding the release
notes, and the lab's stamps are the `Release tooling:` trailer and `[valid]`
line at the end of an engine tag.

#### Options for Q14

- Option A: notes from the tag body, removing only the trailer and `[valid]`
  at their terminal positions.
  - pro: recreates the section the release wrote, notes included.
  - pro: prose that merely looks like metadata is kept.
  - con: a tag whose body was never release notes adds unexpected text.
- Option B: no notes; heading and commit list only.
  - pro: no interpretation of tag bodies.
  - con: sections lack the release notes their tags still hold.
- Option C: notes from the tag body, removing every `Release tooling:` and
  `[valid]` line wherever it is.
  - pro: a simpler rule.
  - con: removes prose lines that only resemble metadata.

#### Recommended option for Q14 (with arguments for this choice)

Option A: the purpose of a first render is to restore history, the tag holds
exactly the notes the release wrote, and removing metadata only where the
umbrella places it cannot touch an author's text.

#### Answer to Q14: option A (with reason why it must be accepted as the answer)

Option A: it gives each created section the notes its release actually had,
with no risk of deleting a line of prose.

User decision: confirmed — option A, chosen by the user on 2026-11-29: a
first-render section takes as release notes the tag message below its first
line, removing only a `Release tooling:` trailer and a final `[valid]` line at
the terminal positions the umbrella fixes; the same text anywhere else stays
as prose. The heading keeps requirement Q07's whole first line as title. No
comment beyond the choice. Points left for the follow-up review, not changes:
Git's default `strip` cleanup of `git tag -a -F -` removed every line starting
with `#` from llm-shared's tags (the 12 `### Key changes` notes headings of
`CHANGELOG.md` appear in none of the 13 tags), so a first render cannot
restore notes headings; item 5 could create the engine's tags with
`--cleanup=verbatim` so later tag bodies keep them.

### Q15: How a revision locates the commit list it may replace

Question description: `changelog v0.13.0` re-renders that release's commit
list (requirement Q01) and must keep editorial notes, with their position and
grouping. Amended after review rounds 1 to 3: neither the first fresh group
heading, nor a line-by-line comparison with the fresh rendering, nor a search
for the old list's digest can locate the old generated region. A renamed group
with a reworded bullet defeats the first two; the third rewrites the wrong text
when an author quotes the old list in the notes and then edits the real one,
since the quote is the only match left. The design now binds the baseline to
the original region: whenever the engine writes a released section, it records
in the provenance record the SHA-256 of the whole section, the list's offset
from the heading, its line count and its own SHA-256, on LF-normalized bytes.
A revision replaces the list at the recorded offset only while the section
digest still matches, which survives byte-preserving moves. Once the section
has changed, or when it has no baseline, as for every section dev_workflow
wrote, the revision fails with status 2, shows its candidates and their
effect, and the author names the region with `--commit-list-lines <start>:<end>`
(`40:40` for an empty region) or declines.

#### BBQ for Q15

When a printer reprints the index of a book, it keeps a fingerprint of the
whole book and the page number where its index started. If the book is
unchanged, the index is exactly there and can be replaced. If someone has
annotated the book since, perhaps copying an old index page into a chapter,
the printer cannot be sure which pages are its own, so it shows the author the
pages that look like the index and lets the author mark them with bookmarks. A
book from another printer has no fingerprint at all and gets the same treatment.

In this picture: the book is the released section, the index is its commit
list, the fingerprint is the section digest, the page number is the recorded
offset, the old index page copied into a chapter is a quoted list in the
notes, the shown pages are the candidates of the status 2 failure, the
bookmarks are the `--commit-list-lines` range, and the other printer is
dev_workflow.

#### Options for Q15

- Option A: a section digest and the list's offset, used only while the
  section is unchanged; otherwise the author names the region.
  - pro: decidable from evidence: an unchanged section locates its list
    exactly, and any change anywhere in it hands the choice to the author.
  - pro: editorial text keeps its position and grouping, quotes, blank lines
    and repeated bullets included.
  - con: any edit of a released section, even far from the list, makes its
    next revision need an explicit range.
- Option B: a search for the recorded list digest anywhere in the section,
  the round 2 proposal.
  - pro: survives edits outside the list without an author range.
  - con: shown wrong: an old list quoted in the notes is found and rewritten
    while the edited real list stays stale.
- Option C: always an author-supplied range, with no baseline.
  - pro: no section entries in the record.
  - con: every revision needs the author to read line numbers, and nothing
    confirms the range they name.

#### Recommended option for Q15 (with arguments for this choice)

Option A: a revision rewrites released history, so it must act only where the
evidence proves the bytes are the engine's own and in place; any doubt goes to
the author, who sees the candidates and their effect before choosing.

#### Answer to Q15: option A (with reason why it must be accepted as the answer)

Option A: it is the only option that never rewrites authored text on its own,
needs no deletion of the record to recover, and still automates the common
case of an untouched section.

User decision: confirmed — option A, chosen by the user on 2026-11-29: a
revision replaces the commit list at the recorded offset only while the
section digest of the provenance record still matches; a changed section, or
one with no baseline such as every section dev_workflow wrote, fails with
status 2, showing its candidates as line ranges with their effect, and the
author names the region with `--commit-list-lines <start>:<end>` or declines;
the replacement is previewed and written only on a yes or `--accept`. No
comment beyond the choice.

### Q16: A revision while a repartition is pending

Question description: after a bounds change in `.release.ini`, the next run
has a pending repartition (requirement Q11). If the person then runs
`changelog v0.13.0`, the revision's plan would have to move sections too, or
the result would disagree with the configuration and fail the placement check.
The design refuses the revision while a repartition is pending and asks for an
ordinary run first, so each preview shows one kind of change.

#### BBQ for Q16

A removal company that is asked to repaint one room while the house is half
moved either finishes the move first or mixes both jobs in one quote; a single
quote for both makes it hard to see what the paint costs.

In this picture: the half-finished move is the pending repartition, repainting
one room is the revision of one section, the quote is the preview, and finishing
the move first is the ordinary `uc` run that applies the repartition.

#### Options for Q16

- Option A: refuse the revision, asking for an ordinary run first.
  - pro: each preview is about one thing, easy to read and accept.
  - con: two steps when both are wanted.
- Option B: one preview with both the moves and the revision, one acceptance.
  - pro: one step.
  - con: a larger preview mixing a reorganization with a content change, and
    a revision preview that depends on placement state.

#### Recommended option for Q16 (with arguments for this choice)

Option A: both actions are rare, a revision changes released text, and its
preview should show only that change.

#### Answer to Q16: option A (with reason why it must be accepted as the answer)

Option A: it keeps the most sensitive preview, a change to released history,
free of unrelated moves.

User decision: confirmed — option A, chosen by the user on 2026-11-29: while a
repartition is pending, a revision fails with status 2 before any write and
asks for an ordinary run first; that run previews and applies the moves, and
the revision then previews only its change, against the file that now holds
the section. No comment beyond the choice. Point left for the follow-up
review, not a change: the acceptance table has no row yet for a revision
refused while a repartition is pending.

### Q17: Evidence that the engine wrote an obsolete archive

Question description: requirement Q12 lets a repartition delete an archive no
longer declared only with positive evidence that the engine managed it, and
makes a managed archive with local changes stop the run. Amended after review
rounds 1 and 2: the first proposal, a tracked clean file, an earlier committed
declaration and the engine's preamble, can all hold for a file a person
recreated by hand, so it proves no engine write; and comparing only the
working file with a recorded digest misses a staged edit whose working file was
restored. The design now keeps a tracked provenance record,
`docs/CHANGELOG.provenance.json`, listing each archive the engine wrote with
the SHA-256 of its LF-normalized bytes, so LF and CRLF checkouts agree,
written, restored and committed with the archives. Before deleting, the engine
also checks Git: a listed archive is deletable only when its normalized bytes
match and it is tracked with no staged or unstaged change. A listed archive
with local changes, or changed by a later commit, stops the run with a
diagnostic that tells a staged change, an unstaged change and a mere checkout
conversion apart. An unlisted file is kept and reported.

#### BBQ for Q17

A storage company may clear a locker only if its own logbook, kept at head
office and copied to every branch, records having filled that locker with
exactly these boxes, and if the locker's door shows no sign of being opened
since. A key that fits, or a locker that looks like theirs, is not proof; a
box added, or a door found open, makes them stop and ask.

In this picture: the locker is the obsolete archive file, the logbook is the
provenance record, the copy at every branch is the record tracked in Git for
every clone and worktree, "exactly these boxes" is the normalized SHA-256, and
the door opened since is a staged or unstaged change that Git reports.

#### Options for Q17

- Option A: a tracked provenance record with normalized digests, plus a Git
  cleanliness check before deletion.
  - pro: proves an engine write by content, in every clone and worktree,
    whatever their line endings.
  - pro: separates a known archive edited locally, staged or not, from an
    unowned file.
  - con: one more tracked engine-owned file in projects with archives, staged
    by item 7 with the archives.
- Option B: a local record in the artifact home of the files the engine
  wrote, with their digests, plus the same Git check.
  - pro: no new tracked file.
  - con: absent in a fresh clone or another worktree, so an archive written
    elsewhere is never deletable, and when it holds the only copies of its
    sections they must be moved by hand.
- Option C: Git evidence alone: tracked and clean, declared by a committed
  generated-mode `.release.ini`, engine preamble at HEAD.
  - pro: no record at all.
  - con: every condition can hold for a file recreated by hand, so it proves
    no engine write.

#### Recommended option for Q17 (with arguments for this choice)

Option A: each umbrella item runs in its own worktree, where a local record
would rarely exist; option A gives the same content-bound answer everywhere,
and the Git check enforces requirement Q12's stop on local changes.

#### Answer to Q17: option A (with reason why it must be accepted as the answer)

Option A: it is the only evidence that proves the engine's own write wherever
the repartition runs, and it refuses to delete anything Git shows as changed.

User decision: confirmed — option A, chosen by the user on 2026-11-29: the
tracked `docs/CHANGELOG.provenance.json` lists each archive the engine wrote
with the SHA-256 of its LF-normalized bytes, written and committed with the
archives; a listed archive is deleted only when its normalized bytes match and
Git shows it tracked with no staged or unstaged change, otherwise the run
stops with status 2 naming the kind of change; an unlisted file is kept and
reported. No comment beyond the choice. Point left for the follow-up review,
not a change: the record is tracked, so its digests appear in the diff of
every commit that changes an archive or a released section; the design treats
it as engine-owned internal evidence, not an option, output or message, which
the review should confirm against the user's Q01 rule.

### Q18: A pending repartition at release time

Question description: item 5's release `pre` renders the release section in
process. If `.release.ini` was changed after preparation, the release-time plan
would include moves. The release commit is meant to hold the reviewed
preparation plus the release changes. The design makes a release-time plan
never prompt: a pending repartition fails the release preflight with the
preview, since repartitions belong to preparation.

#### BBQ for Q18

At a wedding, the seating plan is settled during preparation. If someone
reshuffles the tables on the day, the ceremony stops until the planner
approves, rather than the usher improvising the new plan.

In this picture: the seating plan is the archive placement, preparation is
`/prepare-release`, the wedding day is `brel`, the reshuffle is a bounds change
after preparation, and stopping the ceremony is the release preflight failure.

#### Options for Q18

- Option A: the release preflight fails with the preview.
  - pro: the release commit holds only what preparation reviewed, plus the
    release section.
  - con: a forgotten `uc` after a bounds change stops the release.
- Option B: item 5 accepts the repartition with a digest from preparation and
  includes it in the release commit.
  - pro: no stop.
  - con: a reorganization lands in a release commit, outside the prepare
    commit where it is reviewed.
- Option C: the release writes only the target section and ignores the
  placement difference.
  - pro: never stops.
  - con: breaks the completeness and destination checks on the written set.

#### Recommended option for Q18 (with arguments for this choice)

Option A: the release must not change more than the release section; a stop
with the preview tells the person to run preparation again, which is the
reviewed path.

#### Answer to Q18: option A (with reason why it must be accepted as the answer)

Option A: it keeps the release commit narrow, as the umbrella's lifecycle
requires, and costs one extra preparation run in a rare case.

User decision: confirmed — option A, chosen by the user on 2026-11-29: a
release-time plan never prompts; when it holds a pending repartition, the
release preflight fails with status 2 before any write or tag, showing the
preview and pointing to preparation, so the release commit holds only the
reviewed preparation plus the release section and its record entry. No
comment beyond the choice.

### Q19: Matching fix rules on bytes

Question description: requirement Q16 requires a converted rule to match what
Perl matched "on the same bytes, non-ASCII text included". Perl ran the legacy
rules on the changelog's bytes: `.` matched one byte and `\s`, `\w` were ASCII.
Python on text matches characters instead, so `a.b` matches `aéb` in Python
but not in Perl. The design compiles every rule, converted or new, as a Python
bytes pattern on the UTF-8 bytes, which reproduces Perl's semantics by
construction.

#### BBQ for Q19

Translating a recipe written in grams into cups changes results unless the
translator checks every ingredient; keeping the kitchen scale in grams makes
the old recipes work unchanged, and new recipes are simply written in grams.

In this picture: the old recipes are the legacy Perl rules, grams are bytes,
cups are Python text characters, checking every ingredient is proving each
rule equivalent, and the kitchen scale is the bytes-pattern matcher.

#### Options for Q19

- Option A: bytes patterns for every rule.
  - pro: Q16's equivalence holds by construction, non-ASCII text included.
  - pro: one semantics for converted and new rules.
  - con: a non-ASCII letter inside a character class stands for separate
    bytes, which new authors must learn from the documentation.
- Option B: text patterns with the ASCII flag for new rules, bytes for
  converted ones.
  - pro: friendlier `.` for new authors.
  - con: two semantics in one file, marked per rule, and a rule copied from one
    kind to the other changes behavior.
- Option C: text patterns everywhere; the converter refuses constructs that
  read differently on non-ASCII text.
  - pro: modern Python semantics.
  - con: refuses common Perl patterns such as `\S+`, `.` or `[^x]`, which
    differ on multi-byte characters, so most real rules would not convert.

#### Recommended option for Q19 (with arguments for this choice)

Option A: the requirement's equivalence is the hard constraint, and only bytes
patterns meet it without refusing ordinary rules; the class caveat is narrow
and documented.

#### Answer to Q19: option A (with reason why it must be accepted as the answer)

Option A: it converts my-project's and llm-shared's rules with identical
matches and gives new rules the same simple semantics.

User decision: confirmed — option A, chosen by the user on 2026-11-29: every
fix rule, converted or new, is a Python bytes pattern matched on the UTF-8
bytes of the generated content, as Perl matched the legacy rules; a
quantifier right after a non-ASCII character and a non-ASCII character inside
a character class are refused, naming the rule and the construct. No comment
beyond the choice.

### Q20: A notice when a Perl replacement uses \N

Question description: requirement Q16 accepts `\N` in a Perl replacement as a
group reference. But Perl evaluated the replacement string with `/ee`, where
`"\1"` is an octal escape for the character 1, not a group: dev_workflow's
starter template writes `'"<\1>"'`, which Perl turned into `<` + character 1 +
`>`. The converted rule therefore does something different from what Perl
did. The design adds a notice naming each such line as a behavior change, as
requirement Q15 does for `=>` lines.

#### BBQ for Q20

A translator who corrects an obvious typo in the original should say so in a
footnote; otherwise a reader comparing the two texts thinks the translation is
wrong.

In this picture: the original is the Perl rule, the typo is `\1` meaning
character 1 in Perl, the correction is the group reference in the converted
rule, and the footnote is the notice naming the line.

#### Options for Q20

- Option A: convert `\N` to a group reference with a notice per line.
  - pro: the change of effect is visible, as for `=>` lines.
  - con: one more notice in the conversion report.
- Option B: convert silently, as Q16 states the mapping.
  - pro: shorter report.
  - con: the dry run or the first render shows text different from legacy with
    no explanation.

#### Recommended option for Q20 (with arguments for this choice)

Option A: requirement Q15 already set the precedent that a conversion changing
an effect is announced; `\N` is the same kind of change.

#### Answer to Q20: option A (with reason why it must be accepted as the answer)

Option A: it applies the same transparency rule to every behavior change the
conversion makes.

User decision: confirmed — option A, chosen by the user on 2026-11-29: each
converted `\N` of a Perl replacement becomes `\g<N>` with a notice naming its
line as a behavior change, as for converted `=>` lines. User comment: the user
first asked why the explanation mentioned the character U+0001, since `\1`
"has always meant group 1"; answered with Perl runs on the maintainer's
machine: a plain `s/(a)/<\1>/` reads `\1` as group 1, with Perl's warning, but
dev_workflow's runner applies `s/$pattern/$replacement/gee`, where `\1` inside
the evaluated string is the octal escape for U+0001; this was introduced in
the umbrella, the topic draft, the requirement and "Conversion from
.changelog.fixes". The explanation also corrected an earlier claim: the
starter template's two `\1` rules match nothing in the whole runner, since the
built-ins run first with `$1`. Points left for the follow-up review, not
changes: this question's description cites the starter's `'"<\1>"'` as the
behavior change, although in practice only project rules the built-ins do not
preempt show it; and "Intentional differences to list" does not name the
`\N` change.

### Q21: Comments of .changelog.fixes in the converted TOML

Question description: legacy rules carry explanations: llm-shared's
`.changelog.fixes` writes `# Wrap the _main worktree suffix in backticks.`
above its first rule, and my-project's 32 rules likely do the same. The
standard library cannot edit TOML, so the converter writes the TOML text
itself. The design carries the comment lines directly above a rule's
`push @patterns` line, or above a `=>` line, as TOML comments above that rule,
and drops other comment lines. The structural `# PERL_CODE` marker is never
carried, even when it directly precedes the first rule.

#### BBQ for Q21

Moving house, the labels on the boxes tell you what is inside. Unpacking into
new shelves while throwing the labels away leaves you guessing later why a
strange tool is there.

In this picture: the boxes are the rules, the labels are the comments above
them, the new shelves are `.changelog-fixes.toml`, and the strange tool is a
rule whose purpose nobody remembers.

#### Options for Q21

- Option A: carry the comments directly above each rule, except the
  `# PERL_CODE` marker; drop the others.
  - pro: each rule keeps its explanation.
  - con: a comment separated from its rule by a blank line is dropped.
- Option B: drop every comment.
  - pro: simplest converter.
  - con: the explanations of 34 rules are lost at item 8's cutover.
- Option C: carry every comment line, in order, between the rules.
  - pro: nothing lost.
  - con: file-level comments such as `#!/bin/perl` or `# PERL_CODE` end up in
    the TOML as noise.

#### Recommended option for Q21 (with arguments for this choice)

Option A: it keeps what matters, the reason for each rule, without copying the
Perl scaffolding comments that make no sense in TOML.

#### Answer to Q21: option A (with reason why it must be accepted as the answer)

Option A: a converted rules file should stay as understandable as the one it
replaces, and the comment right above a rule is where its reason lives.

User decision: confirmed — option A, chosen by the user on 2026-11-30: the
comment lines directly above a rule's `push @patterns` line, or above a `=>`
line, become TOML comments above its `[[rule]]`; the `# PERL_CODE` marker and
every other comment line are dropped. No comment beyond the choice. Points
left for the follow-up review, not changes: the legacy grammar does not say
whether a comment after the `;` of a `push` line (dev_workflow's starter
template, lines 15 and 21) is accepted and dropped or refused; a carried tool
directive such as the starter's `# cSpell: disable-next-line` then applies to
`[[rule]]` rather than to the pattern line; a carried comment may describe
Perl only, such as the starter's note on quoting the replacement; and a
comment block that runs into `# PERL_CODE` with no blank line should stop at
the marker.

### Q22: fixes init, convert and dry-run in a curated project

Question description: requirement Q24 makes `fixes dry-run` a successful no-op
in curated mode, because curated mode applies no fix rule; requirement Q14
says curated mode never runs the automatic `init`. Neither says what a person
typing `fixes init` or `fixes convert` in a curated project gets. Amended after
review round 1: requirement Q20 makes `fixes convert` fail when
`.changelog-fixes.toml` exists, so the design applies that check before the
curated no-op. In curated mode, `init` and `dry-run` are successful no-ops
with a notice, reading and writing nothing; `convert` fails over an existing
TOML, naming it, and is otherwise the same no-op.

#### BBQ for Q22

A shop that sells only handmade goods has no use for a machine's settings
file. Asked to install one, it says "we make everything by hand" rather than
installing a file nobody will read; asked to overwrite a settings file it
already keeps, it refuses as any shop would.

In this picture: the handmade shop is a curated project, the machine settings
file is `.changelog-fixes.toml`, installing it is `fixes init` or `convert`,
the polite answer is the notice with status 0, and the refusal to overwrite is
requirement Q20's failure over an existing TOML.

#### Options for Q22

- Option A: no-ops with a notice for `init` and `dry-run`; `convert` fails
  over an existing TOML (requirement Q20), otherwise a no-op.
  - pro: one curated behavior, with Q20's refusal kept exact.
  - con: a project about to switch to generated mode must switch first.
- Option B: allow `init` and `convert` normally in curated mode.
  - pro: a project can prepare its rules before switching modes.
  - con: creates a file that no curated run reads, which looks active.
- Option C: fail `init` and `convert`, naming the mode.
  - pro: explicit.
  - con: a non-zero status for a request with no harm, unlike Q24's dry run.

#### Recommended option for Q22 (with arguments for this choice)

Option A: it follows Q24's reasoning for the same mode, keeps requirement
Q20's refusal where it applies, and avoids a rules file that suggests rules
are applied when they are not.

#### Answer to Q22: option A (with reason why it must be accepted as the answer)

Option A: one consistent curated behavior for the whole `fixes` command that
never contradicts a requirement decision.

User decision: confirmed — option A with explicit notices, chosen by the user
on 2026-11-30: in curated mode, `init` and `dry-run` are successful no-ops and
`convert` fails over an existing TOML (requirement Q20), otherwise the same
no-op; each no-op prints on stderr a notice that says in plain words that the
changelog is written by hand, that the engine never changes a line of it and
so never applies the find-and-replace corrections of `.changelog-fixes.toml`,
that nothing was read or changed, and how to switch to generated mode; the
texts are in "fixes init, convert and dry-run". User comment: answering the
first choice, the user wrote "I have no idea what "curated mode applies no fix
rule", so if choice A prints anything, it better be much more clear and
explicit than that"; the notion "fix rule" was then introduced in the
umbrella, the topic draft, the requirement and the design, and the notices
rewritten. Applied with the choice: the notice texts and two acceptance rows
(curated `fixes init`, curated `fixes convert` without a TOML), the gap the
explanation had found.

### Q23: A shared multi-file transition for versions and changelogs

Question description: a changelog run writes several files: it creates
archives, replaces others and the root, may create the rules file and deletes
obsolete archives. Item 2's version transition already captures originals,
writes in order, verifies, restores and reports status 3, but only replaces
files. The design extracts that mechanism into a shared managed-file transition,
adds creation and deletion, and keeps the version domain's evidence name,
states, statuses and lifecycle reuse unchanged.

#### BBQ for Q23

Two departments that both move furniture can each hire their own movers with
their own insurance, or share one moving company with one insurance policy that
covers carrying in, carrying out and disposal.

In this picture: the departments are the version and changelog domains, the
movers are the write-and-restore code, the insurance is the recovery evidence
and status 3, and carrying in and disposal are file creation and deletion.

#### Options for Q23

- Option A: one shared transition, extended with creation and deletion.
  - pro: one recovery behavior for item 5 to rely on, tested once.
  - con: touches item 2's code, with its tests as the safety net.
- Option B: a separate changelog transition copying the mechanism.
  - pro: item 2's code untouched.
  - con: two implementations of the same guarantees, which drift apart.
- Option C: per-file atomic writes with originals kept in memory, no evidence.
  - pro: simplest.
  - con: a killed run leaves a partial set with nothing to restore it from.

#### Recommended option for Q23 (with arguments for this choice)

Option A: item 5 must recover both domains in one release transaction, and a
single mechanism makes that recovery uniform; item 2's tests guard the
refactoring.

#### Answer to Q23: option A (with reason why it must be accepted as the answer)

Option A: the recovery guarantees are the most delicate part of both domains,
and they should exist once.

User decision: confirmed — option A, chosen by the user on 2026-11-30: item
2's write-and-restore mechanism becomes one shared managed-file transition,
extended with creation and deletion; each domain keeps what it writes, its
order, its evidence prefix and its messages, and the version domain's
evidence name, states, statuses and lifecycle reuse stay unchanged. User
comment: the user, leaning to A, first asked for the notion of "shared
transition"; it was introduced in the umbrella, the topic draft, the
requirement and the design (one code path, not one combined write; one
restore handle per domain in item 5's release). Point left for the follow-up
review, not a change: item 2's `find_evidence` looks only for the
`a.version-transition.` prefix, and the design does not say whether
`versions set` stops on leftover changelog evidence, or a changelog run on
leftover version evidence.

### Q24: The lock for a generated run that changes nothing

Question description: item 2's design decision Q05 takes the operation lock
even when the first plan is empty, so a clean result is never reported while
another transition writes. Applied to `uc`, every generated run prepares the
artifact home and takes the lock, even when it ends with `unchanged`. Curated
validation, lookups and dry runs never lock. Whether a run that renders
nothing still creates the rules file is Q29.

#### BBQ for Q24

Before declaring a stockroom "fully counted", a clerk locks the door so no one
is carrying boxes in or out at that moment; counting with the door open can
report a total that was never true.

In this picture: the stockroom is the changelog set, the door lock is the
operation lock, carrying boxes is another engine transition writing, and the
"fully counted" report is the `unchanged` result.

#### Options for Q24

- Option A: always lock after planning, as item 2 does.
  - pro: `unchanged` is never reported during another write.
  - pro: leftover transition evidence is always checked.
  - con: every `uc` creates the artifact home if it is missing.
- Option B: lock only when the plan writes.
  - pro: an unchanged run creates nothing.
  - con: can report `unchanged` while a release writes the changelog.

#### Recommended option for Q24 (with arguments for this choice)

Option A: consistency with item 2's decision, and the artifact home is ignored
by Git, so creating it costs nothing visible.

#### Answer to Q24: option A (with reason why it must be accepted as the answer)

Option A: a truthful result matters more than avoiding an ignored folder.

User decision: confirmed — option A, chosen by the user on 2026-12-01: every
generated run, even one whose first plan is empty, prepares the artifact home
and takes item 1's operation lock, looks for leftover changelog-transition
evidence, reads every file and plans again under the lock, and only then
reports `unchanged`; a lock held by another operation gives status 1. No user
comment beyond the choice. Points left for the follow-up review, not changes:
the acceptance table has no row for an unchanged `uc` while another operation
holds the lock (status 1 naming the lock, no `unchanged` printed); as for Q23,
the design does not say whether an unchanged `uc` stops on leftover
version-transition evidence.

### Q25: Prompting before the lock and checking the plan again under it

Question description: an interactive revision or repartition asks the person
before writing. If the engine took the lock first and then prompted, it would
hold the release lock while a person reads the preview, blocking any other
release operation of that project. The design prompts before the lock, then,
under the lock, reads every file again, plans again and writes only if the new
plan's digest equals the confirmed one.

#### BBQ for Q25

A notary reads the contract to the clients in the waiting room, then, in the
office with the door closed, checks that the pages on the desk are the ones
read before stamping them. Closing the door during the reading would block
every other client for as long as the reading takes.

In this picture: reading in the waiting room is the preview and prompt, the
closed office is the operation lock, checking the pages is the digest
comparison, stamping is the write, and the other clients are other engine
operations on the project.

#### Options for Q25

- Option A: prompt before the lock; recheck the digest under it.
  - pro: the lock is never held while a person reads.
  - pro: the same digest check serves the interactive and the `--accept` path.
  - con: a change between prompt and lock makes the person run again.
- Option B: lock first, plan, prompt while holding the lock, write.
  - pro: no recheck needed.
  - con: a person reading slowly blocks every other operation of the project.

#### Recommended option for Q25 (with arguments for this choice)

Option A: a lock should cover machine work, not human reading time, and the
digest check already exists for Q01.

#### Answer to Q25: option A (with reason why it must be accepted as the answer)

Option A: it keeps the lock short and gives both paths the same guarantee that
what is written is what was accepted.

User decision: confirmed — option A, chosen by the user on 2026-12-01: an
interactive repartition or revision shows its preview and asks before the
lock; after a yes the run takes the lock, reads every file again, plans again
and writes only when the new plan's internal digest equals the confirmed one,
otherwise it writes nothing, fails with status 1 and shows the new preview;
the same check serves `--accept`. No user comment beyond the choice. Points
left for the follow-up review, not changes: the acceptance table covers an
`--accept` run with the root edited since its preview, but has no row for an
interactive yes followed by a change before the lock (status 1, nothing
written, the new preview shown); the status 1 list names an `--accept` whose
plan no longer matches the last preview, but not an interactive yes whose plan
changed before the lock.

### Q26: Other git-cliff configuration files in the project

Question description: the design passes the project's root `cliff.toml`, or
llm-shared's default, explicitly with `-c`, so git-cliff's own discovery never
applies. git-cliff 2.14.2 would otherwise also discover `.cliff.toml` and
`.config/cliff.toml`. A project keeping its configuration under one of those
names would see it ignored. The design reads only `cliff.toml` and prints a
notice naming any other such file it finds.

#### BBQ for Q26

A school accepts the enrolment form only at the front desk. A form slipped
under another door is not processed, and the polite school tells the parent
where to hand it in, rather than silently ignoring it or searching every
corridor.

In this picture: the front desk is the root `cliff.toml`, the other doors are
`.cliff.toml` and `.config/cliff.toml`, processing the form is using that file
as the project configuration, and telling the parent is the notice.

#### Options for Q26

- Option A: read only `cliff.toml`; a notice names any other git-cliff
  configuration file found.
  - pro: one documented place, as the requirement names it.
  - con: a project using another name must rename its file.
- Option B: honor git-cliff's discovery order, still passing the found file
  explicitly.
  - pro: works with any name git-cliff accepts.
  - con: the engine's behavior follows git-cliff's discovery rules, which
    changed in 2.14.1 and can change again.
- Option C: fail when another such file exists.
  - pro: impossible to miss.
  - con: stops every run for a file that may be unrelated or stale.

#### Recommended option for Q26 (with arguments for this choice)

Option A: the requirement names a project `cliff.toml`, one fixed place keeps
the engine independent of git-cliff's discovery changes, and the notice makes
a forgotten file visible.

#### Answer to Q26: option A (with reason why it must be accepted as the answer)

Option A: a single documented location with a visible notice gives predictable
behavior across git-cliff versions without blocking anyone.

User decision: confirmed — option A, chosen by the user on 2026-12-01: the
engine reads only the project's root `cliff.toml`, otherwise llm-shared's
default, always passed with `-c`, and prints a notice naming any other
git-cliff configuration found in the project; it never fails a run for it. No
user comment beyond the choice. Points left for the follow-up review, not
changes: a discovery test without `-c` showed that git-cliff 2.14.2 reads
`cliff.toml`, then `.cliff.toml`, then `.config/cliff.toml`, and also a
`[tool.git-cliff]` table in `pyproject.toml` and a
`[package.metadata.git-cliff]` or `[workspace.metadata.git-cliff]` table in
`Cargo.toml`, while 2.7.0 ignored `.cliff.toml` and `.config/cliff.toml` but
read `pyproject.toml`; "Configuration file selection" and this question's
description name only `.cliff.toml` and `.config/cliff.toml`; no acceptance
row covers the notice; "Recheck against git-cliff 2.14.2" could cite the
measured discovery difference.

### Q27: Aliases of one release with different messages or dates

Question description: a release can carry two tags on one commit, such as the
legacy `0.13.0` and `v0.13.0`; item 2 groups them into one boundary and names
it by its `vX.Y.Z` alias (its design decision Q19). A first render takes the
heading date, title and notes from a tag (requirement Q07, design Q14), but
the two aliases may hold different messages or tagger dates. The design takes
every field from the naming alias and prints a notice naming both aliases and
the one used.

#### BBQ for Q27

A registry holding two copies of one birth certificate, one with a different
date, copies the official one, the one its index names, and notes that the
other differs, rather than refusing to register the birth or mixing fields
from both copies.

In this picture: the certificate copies are the tag aliases, the official copy
is the naming `vX.Y.Z` alias, the index is item 2's boundary name, refusing to
register is failing the first render, and mixing fields is taking the date
from one alias and the title from the other.

#### Options for Q27

- Option A: every field from the naming alias, with a notice when another
  alias differs.
  - pro: deterministic, and consistent with item 2's naming rule.
  - pro: no run stops for legacy duplicate tags.
  - con: the notice can be missed, and the other alias's text is not used.
- Option B: fail when the aliases differ in message or date, naming both.
  - pro: a person chooses.
  - con: the only fix is deleting or retagging a release tag, which is worse
    than a deterministic choice.
- Option C: the date from the oldest alias, the title and notes from the
  naming alias.
  - pro: keeps the earliest release date.
  - con: mixes two records into one heading.

#### Recommended option for Q27 (with arguments for this choice)

Option A: item 2 already chose which alias names a release, and reusing that
choice for every field keeps one source per heading without forcing anyone to
rewrite tags.

#### Answer to Q27: option A (with reason why it must be accepted as the answer)

Option A: the result is the same in every clone, follows the existing naming
rule, and the notice keeps the difference visible.

User decision: confirmed — option C, chosen by the user on 2026-12-01 instead
of the recommended option A: in a first render, a boundary with several
aliases takes its heading date from the alias with the oldest tagger date and
its title and notes from the naming `vX.Y.Z` alias, with a notice naming both
aliases, the one that gave the date and the one that gave the title and notes.
No user comment beyond the choice. Rationale given with the explanation, which
recommended C after running the case: alias pairs arise when a `v` tag is
added to an old release later (workspace-halo mixes `v0.0.20`, `0.0.21`,
`0.0.22` and `v0.0.23`, each on its own commit; no repository examined has a
pair yet); on a throwaway repository with `0.13.0` tagged 2025-10-06 and
`v0.13.0` added on its commit on 2026-12-01, item 2's `versions range` names
the boundary `v0.13.0`, so option A would date the release 2026-12-01, and
with a copied message its heading would show two different dates; a later
correction by hand would no longer match the recorded revision baseline (Q15)
and could block deleting an engine-written archive (Q17). Design body changed
with the choice: the aliases bullet of "First render of missing history" and
its acceptance row. Points left for the follow-up review, not changes: a
lightweight alias has no tagger date, so the oldest date can only come from an
annotated alias, and a lightweight naming alias still stops the run even when
the other alias is annotated; the notice could show both dates and both first
lines.

### Q28: What a write guarantees while it is interrupted

Question description: a repartition can move a section between two existing
archives. Each file is replaced atomically, but the set is not: if the run
stops after replacing the archive that loses the section and before replacing
the one that gains it, the working files miss that section, although the
recovery evidence holds its bytes. Amended after review round 1: the first
version of this design claimed that its write order prevented any loss, which
is false in this case. The design now states the guarantee as recoverability:
every original is in the evidence before the first write, the evidence stays
until the completion boundary, the next changelog write and item 5's preflight
stop on it, naming every path, and a person restores the files from it. The
alternative writes in two passes so that no section is ever absent.

#### BBQ for Q28

Moving books between two shelves, you can write down every book and its shelf
before starting, accepting that if the fire alarm rings mid-move a book may be
in your hands rather than on a shelf, recoverable from your list. Or you can
first put a copy on the new shelf and only then take the original off the old
one, so the shelves always hold every book, sometimes twice.

In this picture: the books are the sections, the shelves are the archive
files, the written list is the recovery evidence, the alarm is an interrupted
run, and placing a copy first is a two-pass write with temporary duplicates.

#### Options for Q28

- Option A: recoverability: evidence before the first write, a stop that names
  every path on leftover evidence, and restoration by a person.
  - pro: one write per file, the same mechanism as item 2's version
    transition.
  - pro: an honest guarantee that the files can actually deliver.
  - con: an interrupted move can leave a section only in the evidence until a
    person restores it.
- Option B: two passes: first every file that gains sections is written with
  them added, then every file reaches its final bytes, so each section stays in
  some working file.
  - pro: no section is ever absent from the working files.
  - con: files that both gain and lose are written twice, the intermediate
    state holds duplicates that the next run must still refuse, and there are
    more states to test.

#### Recommended option for Q28 (with arguments for this choice)

Option A: interruptions are rare, the evidence already holds every byte, and
the next run refuses to continue until a person has restored the files, so
option B's extra writes buy little real safety.

#### Answer to Q28: option A (with reason why it must be accepted as the answer)

Option A: it states exactly what the files guarantee, reuses item 2's
recovery behavior, and never lets an interrupted state pass for a result.

User decision: confirmed — option A, chosen by the user on 2026-12-01: the
guarantee is recoverability, with one write per file in the fixed order, every
original in the evidence before the first write, the evidence kept until the
completion boundary, the next changelog write and item 5's preflight stopping
on it with status 2 and naming every path, and a person restoring the files.
No user comment beyond the choice. Points left for the follow-up review, not
changes: since an archive's file name is fixed by its range, every range change
creates new files first and deletes old ones last, so a section can be absent
from the working files only when it moves between two files that both keep
their names (a section found in the wrong file), which this question's
description and the paragraph on intermediate states present as a general
repartition risk; the design does not state the order among replaced archives,
or between an archive losing a section and the root gaining it, and writing a
file that gains sections before one that loses them would close that window
except when two sections are exchanged between the same two files.

### Q29: The automatic rules conversion when nothing renders

Question description: requirement Q14 makes generated `uc`, `uvf` and
preparation run `fixes init` automatically before rendering, so
`.changelog-fixes.toml` appears and lands in the prepare commit. Requirement
Q02 case 1, a rerun on the release whose tag is on HEAD with valid files,
renders nothing and exits 0. When such a run finds `.changelog.fixes` and no
TOML, it can either still create the TOML or report `unchanged`. The design
creates it: the automatic `init` runs in every generated run that passes the
classification refusals, revisions included, and the run reports
`created .changelog-fixes.toml`.

#### BBQ for Q29

A library relabels its old card catalogue the first time a librarian opens it
after the switch, even on a day when nothing is lent, so the new labels do not
wait for the next loan.

In this picture: the old card catalogue is the legacy `.changelog.fixes`, the
new labels are `.changelog-fixes.toml`, opening the catalogue is a generated
changelog run, and a loan is a run that renders a section.

#### Options for Q29

- Option A: create the TOML in every generated run past the refusals, case 1
  included; the run reports `created`.
  - pro: one rule: a generated run always converts, so the next prepare
    commit carries the TOML.
  - con: a run that renders nothing still writes a file.
- Option B: run the automatic `init` only when the run renders a section.
  - pro: a run with nothing to render writes nothing.
  - con: the conversion waits for the next render, and the same command
    behaves differently depending on the version state.

#### Recommended option for Q29 (with arguments for this choice)

Option A: requirement Q14 wants the conversion to happen automatically and
land in the prepare commit; tying it to every generated run is the simplest
rule that achieves it.

#### Answer to Q29: option A (with reason why it must be accepted as the answer)

Option A: one predictable behavior for every generated run, consistent with
requirement Q14's intent.

User decision: confirmed — option A, chosen by the user on 2026-12-01: the
automatic `init` runs in every generated run that passes the classification
refusals, so a rerun on the release whose tag is on HEAD, which renders
nothing, still creates `.changelog-fixes.toml` through the changelog
transition and reports `created .changelog-fixes.toml`. No user comment beyond
the choice. Points left for the follow-up review, not changes: requirement Q14
also makes the automatic `init` create the commented starter when no
`.changelog.fixes` exists, so a new generated project gains a starter rules
file at its first generated run, case 1 included, which the design could state
where it describes case 1; the design does not say that a pure repartition
run, which renders no range, converts too, as this rule implies.

### Q30: Two different previews before an `--accept` in one checkout

Question description: user decision Q01 binds plain `--accept` to the last
preview of this checkout, through one private record: an `--accept` whose plan
changed writes nothing, shows the new preview and remembers it, so an
immediate `--accept` writes it. Review round 5 showed that two approval flows
can overlap in one checkout: flow A shows preview P, the root is edited, flow
B shows preview Q, and A's `--accept` then writes Q, which A never showed,
while the lock and the plan comparison both succeed. One shared record cannot
tie an acceptance to the flow that displayed it. The choice is between keeping
that checkout-wide rule, adding a one-time warning, and isolating each flow.
No option adds a value to `--accept` or shows a digest.

#### BBQ for Q30

A print shop has one counter and one proof tray. A customer looks at a proof
and goes to fetch their wallet; meanwhile another customer asks for a
different proof, which replaces the first one in the tray. When someone comes
back saying "print it", the shop can print whatever lies in the tray, print it
after one warning that the tray changed, or keep one tray per customer.

In this picture: the tray is the private preview record, a proof is a preview,
"print it" is `--accept`, the two customers are two approval flows in one
checkout, the warning is a one-time status 1, and one tray per customer is a
per-flow record.

#### Options for Q30

- Option A: one-time overlap warning. A preview that replaces a remembered
  preview of a different plan, never accepted, marks the record. The next
  `--accept` writes nothing, fails with status 1, warns that two different
  previews were shown since the last acceptance, prints the current preview
  and remembers it unmarked; an immediate `--accept` then writes it, as Q01
  says for any changed plan. A preview of the same plan does not mark.
  - pro: catches the first acceptance after an overlap, with no new value.
  - con: only that first attempt: if flow B's `--accept` gets the warning and
    B pauses, a delayed `--accept` from flow A then accepts the unmarked
    preview Q, which A never showed; had B already applied Q, the record would
    be consumed and A's `--accept` would fail. Item 7 can still promise only
    checkout-wide acceptance.
- Option B: checkout-wide, as Q01 decided. `--accept` writes the last preview
  of the checkout while the files still give its plan, whichever flow showed
  it. With overlapping flows, either flow's `--accept` writes the last preview
  shown, which may be the other's; item 7 promises checkout-wide acceptance,
  and a person avoids running two approval flows in one checkout.
  - pro: exactly Q01's rule, one record, nothing more to explain.
  - con: an overlap can write a plan one flow never showed, without warning.
- Option C: per-flow isolation. Item 7 sets a private flow value in the
  environment of its preview and `--accept` runs, never shown or typed, and
  the engine keeps one record per flow value; an `--accept` with a flow value
  accepts only its flow's record, with Q01's changed-plan rule inside that
  flow. Runs without a flow value, such as a person's, share the checkout-wide
  record. Other writers, `versions set` or another `uc`, still change the
  files under the lock, and a flow then sees a changed plan.
  - pro: item 7 writes exactly what it displayed, even when flows overlap.
  - con: a hidden environment contract between the engine and its callers,
    and a person typing commands keeps only the checkout-wide rule.

#### Recommended option for Q30 (with arguments for this choice)

Option B: it is the rule the user chose in Q01, its guarantee is exactly what
one shared record can give, and overlapping approval flows in one checkout are
rare; option C remains the way to give item 7 an exact guarantee if needed.

#### Answer to Q30: option B (with reason why it must be accepted as the answer)

Option B: it keeps Q01 unchanged and states honestly what `--accept`
guarantees, without hidden values or a partial safeguard.

User decision: confirmed — option B, chosen by the user on 2026-12-01: one
checkout-wide record, exactly as Q01 decided; `--accept` writes the last
preview of the checkout while the files still give its plan, whichever flow
showed it, and item 7 promises checkout-wide acceptance. When two approval
flows overlap in one checkout, an `--accept` from either can write the other
flow's preview, without warning. No user comment beyond the choice. The
reviewer of round 7 also recommended B.

### Q31: Leftover evidence of the other domain

Question description: user decision Q23 made one shared transition with one
evidence directory per domain, `a.version-transition.` and
`a.changelog-transition.`, and Q24 makes every changelog run look for leftover
evidence under the lock. Item 2's `versions set` checks only version evidence
today, and the design did not say whether a changelog run checks version
evidence. A changelog depends on `version.txt`: after an interrupted
`versions set`, `version.txt` and the other version sources can disagree, and a
changelog run would plan from that state. Review round 5 recommends that both
standalone writers refuse unfinished evidence of either domain. That extends
item 2's completed standalone contract, so it needs a decision.

#### BBQ for Q31

A carpenter and a painter share one room. Each hangs a "work in progress" sign
on what they leave half done. If each looks only for their own sign, the
painter can paint over the carpenter's half-fixed shelf; if both look for
either sign, neither works over the other's unfinished job.

In this picture: the room is the project, the carpenter and the painter are
`versions set` and the changelog writer, the signs are their evidence
directories, and painting over the shelf is a write planned from a
half-written state of the other domain.

#### Options for Q31

- Option A: both standalone writers, `versions set` and every changelog write,
  an unchanged run included, refuse `writing`, `restoration-incomplete` or
  unreadable evidence of either domain with status 2, naming it. Completed
  standalone residue of either domain is removed with a notice; evidence owned
  by another lifecycle transaction, complete or not, stops them, as item 2
  does today, and is never removed; read-only commands print a notice; item 5
  checks the evidence its own transaction owns through its handles. The check
  also runs before an early failure or a preview is returned.
  - pro: no write ever plans from a half-written state of the other domain.
  - pro: one rule for both domains, as the shared transition suggests.
  - con: changes item 2's completed `versions set` contract: it also stops on
    unfinished changelog evidence.
- Option B: each writer checks only its own domain, as item 2 does; item 5's
  release preflight is the only check that sees both.
  - pro: no change to item 2.
  - con: a `uc` after an interrupted `versions set` plans from inconsistent
    version sources, and the reverse.
- Option C: changelog runs check both domains; `versions set` keeps item 2's
  contract.
  - pro: protects the changelog, which depends on `version.txt`, without
    changing item 2.
  - con: one-way: `versions set` can still run over an interrupted changelog
    write.

#### Recommended option for Q31 (with arguments for this choice)

Option A: an interrupted write leaves the project inconsistent across files of
both domains, and only a check of both prefixes by both writers keeps every
standalone write from building on it.

#### Answer to Q31: option A (with reason why it must be accepted as the answer)

Option A: the cost is one more directory pattern in a check that already runs
under the lock, and it closes the gap in both directions.

User decision: confirmed — option A, chosen by the user on 2026-12-01: both
standalone writers, `versions set` and every changelog write, an unchanged run
included, refuse `writing`, `restoration-incomplete` or unreadable evidence of
either domain with status 2; completed standalone residue of either domain is
removed with a notice; lifecycle-owned evidence stays its owner's. This
extends item 2's standalone `versions set` contract. No user comment beyond the
choice. Shown with the explanation: on a throwaway repository, item 2's
`versions set` wrote both version sources beside an unfinished stand-in
`a.changelog-transition.` directory and stopped with status 2 on the same
stand-in under the version prefix. The reviewer of round 7 also recommended
A.

### Q32: A lightweight alias beside an annotated one in a first render

Question description: requirement Q07 stops a first render on "an eligible
release whose tag is lightweight", since a lightweight tag has no tagger date
and no message. User decision Q27 takes the date from the oldest annotated
alias and the title and notes from the naming `vX.Y.Z` alias. Git object types
decide what an alias is: `git tag v0.13.0 0.13.0` over an annotated `0.13.0`
makes a second ref to the same tag object, so both aliases are annotated with
one annotation and render the same way, with no question to settle. A truly
lightweight alias is a ref to the commit itself, made by
`git tag v0.13.0 <commit>` or `git tag v0.13.0 0.13.0^{commit}`. For a release
mixing such a ref with an annotated alias, neither requirement Q07 nor Q27
says what happens. Review round 6 would choose option B under Q27; option A is
an amendment to it.

#### BBQ for Q32

A registry holds a full birth certificate under one name and, under a newer
spelling of that name, only a bare index card pointing at the same person.
Asked for the details under the newer spelling, the registry can read the
certificate filed under the other name, or refuse because the newer spelling
has no certificate of its own.

In this picture: the certificate is the annotated alias, the bare card the ref
to the commit, the newer spelling the naming `vX.Y.Z` alias, reading the
certificate is taking the date, title and notes from the annotated alias, and
refusing is stopping the first render.

#### Options for Q32

- Option A: a release with at least one annotated alias renders. The
  lightweight ref gives nothing; the date comes from the oldest annotated
  alias, the title and notes from the naming alias when it is annotated,
  otherwise from the annotated alias, with a notice naming both. Only a
  release whose aliases are all lightweight stops.
  - pro: no first render stops for an extra ref, and no published tag needs
    to be moved.
  - con: an exception to Q27's rule that the title and notes come from the
    naming alias, and a reading of requirement Q07 per release rather than
    per tag; the heading's name and its text can come from different tags.
- Option B: the naming alias must be annotated. An annotated naming alias is
  used, and a lightweight non-naming ref gives nothing; a lightweight naming
  ref stops the run, even when another alias is annotated, because it has no
  title or notes of its own.
  - pro: keeps Q27's naming-alias rule exactly.
  - con: a lightweight `v0.13.0` beside an annotated `0.13.0` stops the first
    render until that ref is moved to the annotated tag, for example with
    `git tag -f v0.13.0 0.13.0` and a forced push of a release tag.
- Option C: any lightweight alias stops the run, the strictest reading of
  requirement Q07.
  - pro: literal and simple.
  - con: also stops a release whose naming alias is annotated, for a ref that
    adds nothing.

#### Recommended option for Q32 (with arguments for this choice)

Option A: the release still has a full annotation, so nothing the heading
needs is missing, and it spares moving a published tag, as the user preferred
in Q27; it is an exception to Q27's text rule and an interpretation of
requirement Q07, both for the user to confirm.

#### Answer to Q32: option A (with reason why it must be accepted as the answer)

Option A: an eligible release with at least one annotated alias can supply
first-render metadata, and only a release with no annotation at all stops.
This per-release reading of requirement Q07, with
the exception to Q27's text rule, is the interpretation option A asks the user
to confirm.

User decision: confirmed — option A, chosen by the user on 2026-12-01 against
the round 7 reviewer's preferred option B: a release with at least one
annotated alias renders; a lightweight alias, a ref to the commit itself,
gives nothing; the date comes from the oldest annotated alias, the title and
notes from the naming alias when it is annotated, otherwise from the
annotated alias, with a notice naming both; only a release whose aliases are
all lightweight stops. By this choice the user confirms both the exception to
Q27's rule that the title and notes come from the naming alias, and the
per-release reading of requirement Q07. No user comment beyond the choice.
Shown with the explanation: on a throwaway repository, `git tag v0.13.0 0.13.0`
gave a second ref to the same annotated tag object, while
`git tag v0.13.0 0.13.0^{commit}` gave a ref of object type `commit`, and
item 2's `versions range` named that mixed release `v0.13.0`, the lightweight
ref.
