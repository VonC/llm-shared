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

A command of the engine is the first word after its launcher, naming the job
to run. `bin/release_workflow.bat`, which needs `--project-root`, and
`bin/release_alias.bat`, which takes the root from the current Git worktree,
both start `tools/release_workflow/bootstrap.py`, which hands the words to
`cli.main`. `cli.main` splits them into the command, such as `versions`, its
operation tokens, such as `set 0.15.0-SNAPSHOT`, and the options starting with
`--`, then runs the handler registered under the command (see "Delivered by
item 4 in v0.14.0"). A command with no handler fails with status 2 before any
read: today `release_workflow.bat changelog` prints `Release preflight failed:
Release operation 'changelog' is unavailable in this tooling checkout`.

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
  alias fragment. A handler is a `Handler` record of `cli.py`, registered
  under a command name in `SHIPPED_HANDLERS`: the function that runs the
  operation, whether it needs a payload, and the validator of its trailing
  tokens. `cli.main` parses the options, picks the handler named by the
  command, rejects bad tokens through its validator before any read, then
  runs it; a command without an entry in that table cannot be reached.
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
| Unreleased, rebuilt by the engine | `## [vX.Y.Z-SNAPSHOT unreleased] <title>`, `## [vX.Y.Z unreleased] <title>`, and both ending with a hyphen between two spaces, then a 40-character hexadecimal hash |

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
explaining that the engine owns those bytes (requirement Q04); such a header
is never rewritten, silently or through `--accept` (Q07). An existing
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

Both cost a fixed number of Git calls. The release history reads the tag
listing with tagger dates, one commit-graph listing and the HEAD commit, then
calls `select_range` over an in-memory view of those three answers, first for
HEAD and then for each eligible boundary, so the ancestry rule keeps one
implementation. The version reservation still takes the matching tags,
unreachable ones included, from the full tag listing. This call list comes
from the implementation plan's decision Q13.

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
  alias that gave the date and the one that gave the title and notes. When
  that notice shows a tag date, it writes it as a readable local time with its
  offset, such as `2026-10-06 09:38:57 +02:00`, in the time zone of the
  computer running the command, and labels the alias that supplied each
  value, since that local time can fall on another day than the heading; the
  raw tagger date read from Git is never shown (implementation plan decision
  Q11).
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
   state `writing`, flushed before the first write. A path's action is
   `create`, `replace` or `delete`: it tells the read-back to require the
   planned bytes or the path's absence, and tells a restoration to remove a
   created file or to write back the copy of a replaced or deleted one.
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

A fake is a stand-in a test passes in place of a real component: seen from
the caller, it answers like that component, without doing its work. The
renderer gets each git-cliff run from a starter, the function that makes the
pinned git-cliff ready and hands back one invocation. In tests a fake takes
the starter's place: it starts no process, checks the exact argument list it
receives, and returns the output the test chose, recorded from a real run or
written for the case. Tests need it because they start no process (each test
call stays under one second, with no binary, network or real repository), and
because it can play on demand what a real run rarely gives, such as a failure
or a timeout at a chosen run. The real git-cliff still runs, in the recorder
above, whose outputs the fake returns.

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
- The removed `sed` passes on commit lines (`- vN... -` fragments between spaces), if the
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
| `git.py` adds the tagger date with offset to tag records, a status observation (tracked, staged, unstaged) for given paths, and one commit-graph listing for the release history (implementation plan decision Q13) | None: existing observations are unchanged | The repository simulation gains tagger dates, path status and the commit-graph listing |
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

## File-based IO cost clarification for changelog management

A curated run reads `version.txt`, the root and each existing declared archive
once, with the fixed Git calls of the release history, and writes nothing.
Each generated planning pass reads every input of
[Planning, locking and the confirmed plan](#planning-locking-and-the-confirmed-plan)
once, lists `docs/` once for candidate archives, asks Git for their status in
one call when a candidate exists, and keeps git-cliff output in memory; its
only temporary file is the validated `cliff.toml` copy outside the project. The
locked pass repeats those reads and reuses every render whose inputs did not
change. A write costs the evidence copies and manifest, one atomic write or
delete per file and one read-back. No path walks a directory tree, and no
document index or wall-clock target is added.

## Design decisions for the changelog-management design

The user decided Q01 to Q29 after explanations from 2026-11-27 to 2026-12-01,
and independent review rounds 5 to 7 checked those decisions. Round 5 raised
Q30 to Q32, which the user decided on 2026-12-01 and round 8 checked. Q01 is
an amendment of the user's (A2), Q22 adds plain-language notices to option A,
Q27 C was chosen instead of the recommended A, and Q32 A against the round 7
reviewer's preferred B; every other choice is the recommended option. The
question blocks, with their full options, analogies and dated decision
records, are kept in the commit
`docs(design): record pre-consolidation questions`.

| Question | Decision and reason | Integrated in | Rejected alternatives |
| --- | --- | --- | --- |
| Q01 | A2: plain `--accept`, taking no value, accepts only the last preview of this checkout, bound internally by a hidden plan digest; when the plan changed it writes nothing, shows the new preview and remembers it. No digest ever reaches an option, output or message (the user's rule) | Context; Commands, operation tokens and options; Output contract; Planning, locking and the confirmed plan | `--accept <plan digest>` (a digest the caller handles); a plain flag with no binding; two acceptance flags |
| Q02 | Every changelog failure states what stopped, where (file and line), why and what to type or change, with ready-to-copy text when known | Output contract of the changelog commands | Only the archive-preamble failure in that shape |
| Q03 | Status 2 for every check failing before any write; status 1 for a run that started and failed | Public statuses of the changelog commands | Status 1 for content checks; a new public status |
| Q04 | Root link block `Older releases:` with one bullet per archive, newest first; archive preamble `# Changelog vA.B.C to vD.E.F` and `Newer releases:` back link | Preambles of generated files | Bullets only, file-spelled titles; titles from the header's first line |
| Q05 | One line ending for the whole generated set, the root's; a mixed file or a differing archive fails, naming its first differing line | Lines, line endings and fenced blocks | Always LF with conversion; per-file endings with normalized comparison |
| Q06 | A fenced block still open at the end of a file fails in both modes, naming its opening line; a block left open by notes or a rule fails before any write | Lines, line endings and fenced blocks; Composing a generated section | Plain CommonMark, leaving the hidden headings to other checks |
| Q07 | A root header differing from `changelog-header.md` stops the run, shows the expected lines and explains that the engine owns them; never rewritten | Preambles of generated files | Rewriting the header region with a preview; rewriting it silently |
| Q08 | A released-form heading for the untagged target stops an ordinary refresh, naming both causes and item 4's way out; a revision stops on it too | Releases and sections must agree | Rebuilding it as the target's section; keeping it under a new section |
| Q09 | Another version's unreleased section in the root is dropped and named in the report; one in an archive stops the run | Composing a generated section | Stopping on it; keeping it |
| Q10 | One git-cliff run per section created or rebuilt, over item 2's range as commit ids, the four tag settings overridden by `^$`; released sections are never rendered again (the user's cost question) | git-cliff arguments and release boundaries | One full-history run with an alternation of tag names; `--context` JSON rendered by the engine |
| Q11 | One fresh provisioning per git-cliff run, item 3's contract unchanged; every generated run's preflight provisions once, its invocation serving the first render | git-cliff arguments and release boundaries; Planning, locking and the confirmed plan | One invocation allowing several runs |
| Q12 | A closed set of `cliff.toml` tables and keys for the pinned 2.14.2; every other key, `replace_command` and `[changelog] output` fail before any run, naming the file, the key and why | Configuration file selection | Refusing a named list of range-changing keys; refusing only `limit_commits` |
| Q13 | The default `cliff.toml` gains a `build` parser with group `<!-- 99 -->🔨 Build` | Configuration file selection | An engine relabel step; dropping the emoji |
| Q14 | First-render notes are the stored tag body below its first line, removing only a terminal `Release tooling:` trailer and final `[valid]` | First render of missing history | No notes; removing those lines anywhere |
| Q15 | A revision replaces the list at the recorded offset only while the section digest matches; otherwise the author names the region with `--commit-list-lines` | Explicit revision of a released section | A digest search anywhere in the section; always an author range |
| Q16 | A revision is refused while a repartition is pending, asking for an ordinary run first | Explicit revision of a released section | One preview for both changes |
| Q17 | A tracked provenance record with normalized digests, plus a Git cleanliness check, before deleting an obsolete archive | Ownership evidence for obsolete archives | A local record in the artifact home; Git evidence alone |
| Q18 | A pending repartition fails the release preflight with its preview; repartitions belong to preparation | Reuse by item 5's release lifecycle | Accepting it in the release commit; ignoring the placement difference |
| Q19 | Every fix rule is a bytes pattern on UTF-8 bytes, as Perl matched; two misleading non-ASCII constructs are refused | The .changelog-fixes.toml format and matching on bytes | Text patterns with ASCII for new rules; text patterns everywhere |
| Q20 | Each converted `\N` becomes `\g<N>` with a notice naming its line as a behavior change (the user's U+0001 question answered with Perl runs) | Conversion from .changelog.fixes; Intentional differences to list | Converting silently |
| Q21 | Comment lines directly above a rule are carried above its `[[rule]]`; `# PERL_CODE` and other comments are dropped | Conversion from .changelog.fixes | Dropping every comment; carrying every comment |
| Q22 | A with explicit notices: curated `init` and `dry-run` are no-ops and `convert` fails over an existing TOML, each with a plain-language notice (the user's wording request) | fixes init, convert and dry-run | Allowing `init` and `convert` in curated mode; failing them |
| Q23 | One shared managed-file transition for versions and changelogs, extended with creation and deletion; each domain keeps its files, order, evidence prefix and messages | Recovery evidence, ordered writes and restoration | A separate changelog copy; per-file writes without evidence |
| Q24 | Every generated run locks, even with an empty plan, checks leftover evidence and plans again before reporting `unchanged` | Planning, locking and the confirmed plan | Locking only when the plan writes |
| Q25 | The prompt comes before the lock; under the lock the run plans again and writes only the confirmed plan | Planning, locking and the confirmed plan | Holding the lock while a person reads |
| Q26 | Only the root `cliff.toml` (else the default) is read, passed with `-c` as a validated copy; a notice names other git-cliff configurations found | Configuration file selection | Following git-cliff's discovery; failing on other files |
| Q27 | C: a first render dates a multi-alias release from the oldest annotated alias and takes the title and notes from the naming alias | First render of missing history | Every field from the naming alias (the recommended A); failing on differing aliases |
| Q28 | The guarantee is recoverability: evidence before the first write, one write per file, the next run stops naming every path, a person restores | Recovery evidence, ordered writes and restoration | Two-pass writes that never leave a section missing |
| Q29 | The automatic `init` runs in every generated run past the refusals, a render-free run included, so a missing rules file is created | fixes init, convert and dry-run; Pending repartition, preview and acceptance | Running it only when a section renders |
| Q30 | B: one checkout-wide preview record, as Q01; overlapping approval flows in one checkout can write the other flow's preview, and item 7 promises checkout-wide acceptance | Commands, operation tokens and options | A one-time overlap warning; per-flow records through a hidden environment value |
| Q31 | Both standalone writers refuse unfinished or unreadable evidence of either domain, extending item 2's `versions set` | Recovery evidence, ordered writes and restoration; Foundation changes required by changelog management | Each writer checking only its own domain; only changelog runs checking both |
| Q32 | An eligible release with at least one annotated alias supplies first-render metadata, from the annotated alias when the naming alias is a lightweight ref; only an all-lightweight release stops. The user confirms this exception to Q27 and the per-release reading of requirement Q07 | First render of missing history | Stopping on a lightweight naming alias (round 7's preference); stopping on any lightweight alias |
