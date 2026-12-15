# Complete the guarded build release lifecycle

- Type: feature-request
- Test group: whole suite
- Target version: v0.14.0
- Slug: build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md

## Draft basis and user need for the build release lifecycle

As a maintainer who releases a project with llm-shared checked out beside it,
I need `brel` to turn the prepared `X.Y.Z-SNAPSHOT` into a tagged `vX.Y.Z`
release around my project's own build gate, and to mark that tag `[valid]`
only when the gate passes. A failed or interrupted release must put back only
what the release itself changed, keeping my own edits, my merge and prepare
commits and every earlier valid release, and it must say so truthfully when it
cannot. Ordinary builds must keep working when the tooling is missing, the
next snapshot must stay a separate and explicit step, and nothing the release
leaves behind may be deleted without my explicit go-ahead.

The [focused draft](draft.v0.14.0.build-release-lifecycle.md) derives from item
5 of the [sibling release tooling umbrella](draft.v0.14.0.sibling_release_tooling.md)
and was approved on 2026-12-14. It gathers the umbrella contracts on the
`pre` and `post` commands, the consuming `build.bat` contract, main-only
release readiness, the dirty policy, the transaction evidence and environment
handoff, the release annotation and its tooling trailer, the consuming gate,
validity, recovery and the separate next-snapshot transition (umbrella
decisions 7, 8, 16, 17, 23 to 26, 32 to 34 and 37, and confirmed answers Q1 A,
Q2 A and Q4 A). It adds the interfaces that items 1 to 4 delivered, taken from
their approved designs. This requirement records those outcomes without
choosing their implementation. The two clarifications of the draft review are
summarized in the
[draft review clarifications](#draft-review-clarifications-for-the-build-release-lifecycle).

## Current behavior before the build release lifecycle

- llm-shared's `build.bat` calls its own `senv.bat`, then
  `tools\dev_workflow\t_build.bat` `:pre-processing` with all its arguments,
  then its gate, then `:post-processing` with the gate status. The gate forces
  one failure of `tests\test_dummy.py` to seed pytest's last-failed cache, then
  runs pytest on the last failed tests only, without coverage, and counts
  pytest's status 5 ("no previously failed tests") as success.
- `t_build.bat` `:pre-processing` parses `rel`, `snap`, `rel_title ...` and
  `prj_error` and calls `update-version.bat`. `:post-processing` appends
  `[valid]` to the tag message through `temp_tag_message.txt`, written inside
  `tools\dev_workflow`, or cancels a red release with `:reset_pre_release`
  (`reset @~1`, then `tag -d`).
- `update-version.bat` (580 lines) is the snapshot and release state machine:
  `git describe`, the Perl dirty filter `git/dirty-status-filter.pl` with
  `git/exempt-files.txt` and a project `.exempt-files`, the next-snapshot
  prompts (fix, minor or major), the title and description prompts, the
  release commit and the annotated tag. It writes `dirty_files.tmp`,
  `dirty_ignored_files.tmp` and `run_filter.cmd` into `tools\dev_workflow\git\`,
  inside the tooling that every consumer shares.
- The build and release aliases come from `tools\dev_workflow\init.bat`, which
  llm-shared's `senv.bat` reaches through `tools\init.bat`: `b` runs
  `build.bat`, `br` and `brel` run `build.bat rel`, `gv` reads the version
  through `get-version.bat`, `uver` and `uverr` call `update-version` directly
  (`uverr` with `rel`, outside any build gate), and `crel` resets to the parent
  of the newest tag by creation date and deletes that tag, whatever it is.
  `bin\changelog.doskey` already points `uc` and `uvf` at the engine's
  `changelog` command.
- Items 1 to 4 are completed and merged into `sibling_release_tooling`, item 4
  as `30a3a58e`. The engine ships the `version`, `versions`, `changelog` and
  `fixes` commands (`SHIPPED_HANDLERS` in `tools/release_workflow/cli.py`); no
  command creates a release commit, a release tag or a snapshot transition.
- The shipped building blocks this item consumes already exist: the operation
  lock's `verify_held`, `retain` and `transfer`; `set_versions` with lifecycle
  ownership, which keeps its evidence and returns a restore handle;
  `plan_release_changelog`, `apply_release_changelog`,
  `validate_curated_release` and `release_rules`; the tag classifier and range
  selector, which read the `Release tooling:` trailer and the standalone
  `[valid]` line; and the public statuses 0 to 3.
- Run on their own, `versions set`, `changelog` and `uc` delete their completed
  evidence after a successful write, and the next run removes completed
  leftovers of earlier runs with a notice. That standalone behavior stays as it
  is (see the draft review clarifications).

## Scope and ownership boundaries of the build release lifecycle

This item owns the release and snapshot state machine, recovery and the
generic build contract around the consuming project's gate. The consumer keeps
its real gate; setup later installs the integration. The boundary follows the
umbrella: the source and changelog contracts of items 2 to 4 come first, then
one owner of all release state. Parity is never inferred from `version.txt`
alone, and the legacy cancellation that blindly resets HEAD and deletes the
newest tag is never ported.

It depends on `release-project-root`, `version-sources`,
`git-cliff-provisioning` and `changelog-management`, all completed.

Left to other items:

- the setup skill and helper that install this integration in a consumer's
  `build.bat` and generate `.release.ini`: item 6;
- `/prepare-release` calling the engine, the merge-to-main confirmation, the
  automatic release continuation that invokes `build.bat rel`, and the
  release-notes template showing the trailer: item 7;
- llm-shared's own `build.bat` switch, the shared `senv.doskey` aliases, the
  parity rehearsals against the old scripts and the real `v0.14.0` release:
  item 8.

After this item, the release engine uses llm-shared's Python and Git, plus
git-cliff only for generated changelogs: no `bash`, `sed`, `awk`, `perl` or
`cygpath`. The Python rewrite replaces a straight port of the batch and bash
scripts, which would leave about 1,100 lines of untested batch outside
llm-shared's `ghog` coverage gate, defects included. In Python, the state
machine becomes testable against temporary Git repositories, and the defects
listed below are fixed rather than copied.

| `dev_workflow` piece | Role today | Fate in this item |
| --- | --- | --- |
| `update-version.bat` (580 lines) | Snapshot and release state machine | Engine core |
| `t_build.bat` | `:pre-processing` and `:post-processing` around the gate | Engine `pre` and `post` commands |
| `git/dirty-status-filter.pl`, `git/exempt-files.txt` | Dirty check that ignores release files plus a project `.exempt-files` | Rewritten in Python, Perl dropped |
| `git/update-tag-message.*`, `git/release_reader.awk` | Rewrites a tag message from a file | Its `source "../../src/echos/echos"` does not resolve: ported only if still used |

## Release lifecycle commands and their non-interactive forms

The engine's commands are written `<command> <root> ...`, where `<root>`
stands for the target project, not a word to type: the standalone launcher
takes it as `--project-root <path>` or `--project-root-env <variable>`, and the
alias launcher takes it from the current Git worktree. This item adds:

- `pre <root> [build args]` and `post <root> <build status>`, called by the
  consuming `build.bat` around its gate;
- `snapshot <root>`, the next-snapshot transition;
- `recover <root>`, the non-interactive recovery path.

Every command that can prompt (dirty tree, next snapshot, release title) also
takes a non-interactive form that fails with a message instead of asking, so
`/prepare-release` can drive it from its own menus. The non-interactive option
propagates through dispatch, build, `pre` and `post`; no batch `set /p` or
toolchain prompt is reintroduced downstream.

`pre` hands variables back to the calling `build.bat`: `project_version`,
`project_title`, `build_params`, `build_params_echos`, `build_must_fail` and
`PRJ_REL_TITLE`. A Python process cannot set its parent's environment, so the
engine writes escaped `set` lines to a unique, transaction-specific handoff
batch file in the project artifact home (default `.reviews`, configurable).
The launcher calls it; it is deleted only through the confirmed cleanup of the
[engine files](#release-engine-files-in-the-artifact-home-and-their-confirmed-cleanup).
Values and arguments survive spaces, quotes, `%`, `!`, `&` and other batch
metacharacters without executing notes or titles as commands, and a failure
produces no partially usable handoff.

## Alias semantics for build, release, snapshot and recovery

- `b` runs the ordinary consuming build; both `br` and `brel` run its `rel`
  lifecycle, as the inspected legacy aliases already agree.
- `gv` reads the current version; `uver` selects the separate next-snapshot
  transition.
- `uverr` routes release intent through the consuming build gate, rather than
  leaving a release permanently unvalidated.
- `crel` routes to the ownership-checked recovery of an active unvalidated
  transaction. The legacy alias that resets to the newest tag and deletes it,
  including an already valid release, is never ported.
- No alias is named `uv` or `uvr`: `uv` is the Python package manager.
- The aliases dispatch through a shared launcher, resolve the current
  directory's Git top level and pass that root explicitly; outside a Git
  worktree they fail.

## Consuming build.bat contract around the project gate

The integration surrounds the project's own gate; it never replaces pytest,
npm, Maven or other project build and test commands with an engine-defined
gate. `brel` never triggers the project's application test suite (user rule,
2026-11-08): those tests pass before release preparation starts. The release
gate builds the release and re-runs at most the tests that failed last, a set
expected to hold at most one test, as llm-shared's current dummy and
last-failed pytest gate does.

`%~dp0` identifies the consuming project, which calls its own `senv.bat` before
`pre`. A consumer defaults to `..\llm-shared`, with a validated `LLM_SHARED_DIR`
fallback; an explicitly selected upgrade checkout can select another checkout.
llm-shared's own build uses its own launcher. Compatibility is checked before
release mutation. The illustrative contract below shows the required ordering;
the implementation preserves parameters and status:

```bat
set "project_root=%~dp0."
call "%~dp0senv.bat"
if errorlevel 1 exit /b 2
rem Locate llm-shared (decision 7): an explicitly selected upgrade checkout
rem first (not shown), then the sibling ..\llm-shared, then a validated
rem LLM_SHARED_DIR fallback.
set "release_workflow="
for %%i in ("%~dp0..\llm-shared") do (
  if exist "%%~fi\bin\release_workflow.bat" set "release_workflow=%%~fi\bin\release_workflow.bat"
)
if not defined release_workflow if exist "%LLM_SHARED_DIR%\bin\release_workflow.bat" (
  set "release_workflow=%LLM_SHARED_DIR%\bin\release_workflow.bat"
)
if not defined release_workflow goto :without_tooling
call "%release_workflow%" pre --project-root "%project_root%" %*
if errorlevel 1 exit /b
rem ... the project's own build (pytest, npm, mvn); on the rel path, the
rem project's release build and at most its last failed tests ...
rem Capture its exit code immediately as build_status.
call "%release_workflow%" post --project-root "%project_root%" %build_status%
exit /b

:without_tooling
echo WARNING: no ..\llm-shared found: no version or changelog management.
rem Refuse any release or snapshot request found among all the arguments,
rem then run the ordinary build and exit with its own status.
```

The "missing-tooling branch" is the `:without_tooling` path above, not a Git
branch: no llm-shared launcher was found. That path recognizes release and
snapshot requests among all arguments, not just the first one. The snippet
leaves out the selection of an explicit upgrade checkout and the validation of
the fallback, which decision 7 requires.

- Missing tooling permits an ordinary build with one warning and a read-only
  version display, but blocks any requested release or snapshot transition.
- A `pre` failure prevents the gate, and `build.bat` returns `pre`'s status.
  Every gate outcome is passed to `post`, which returns the build's final
  status and `build.bat` returns it unchanged: for an ordinary build, the
  gate's own status unless `post` itself fails; for a release, the outcome
  status that Q03 settles. A successful gate followed by a failed
  postprocessing is still a failed release. The raw gate status stays in the
  diagnostics, including when recovery also fails.
- `pre` and `post` exchange a transaction identity through the launcher
  handoff; `post <root> <status>` consumes only that root's active
  transaction, and never infers ownership from a matching version or the
  latest commit subject.
- The project `build.bat` derives its root from its own directory, validated
  as the worktree root whatever the caller's directory, and calls its own
  `senv.bat` once before preprocessing to refresh identity. The release engine
  itself never calls a project or global `senv.bat`.

| Situation | `b` (build) | `brel` / `br` |
| --- | --- | --- |
| `..\llm-shared` present | Full flow | Full flow |
| `..\llm-shared` missing and no valid fallback | Builds, with one warning; the version shown is read from the first word of `version.txt` | Stops before any Git change, with a warning naming the missing folder, non-zero exit |
| `..\llm-shared` present but older than the project expects | Builds | Offers the concrete tooling update, resumes after a successful approved update and recheck, otherwise stops before release mutation |
| Pinned git-cliff absent from the internal cache | Builds | Generated `br`/`brel` downloads and verifies it automatically before project mutation; curated release builds need none |
| Internal git-cliff unavailable and download or verification fails | Builds | Generated release fails with the internal path, version and setup or network diagnostic; curated release builds work |

All release entries in this table still require `main` and the readiness
gates.

## Release transaction from preflight to validation

These rules replace the legacy unqualified `reset @~1` cancellation. Release
processing is a local transaction; it never pushes commits or tags.

1. **Preflight before project mutation.** Validate the root, configuration,
   tooling compatibility, Git availability, commit and tag identity, the
   `main` branch, the absence of an in-progress merge or rebase and of a
   competing release transaction, a valid `X.Y.Z-SNAPSHOT` token, a nonempty
   title after `--`, and nonempty notes in `version.txt`. Validate every
   detected source and its expected snapshot form, the fix rules and the
   changelog inputs. Check that neither `vX.Y.Z` nor legacy `X.Y.Z` exists,
   valid or unvalidated: both spellings identify the same release version.
   Never create a second release of that version or replace an existing tag
   during preparation. Require the target version to be higher than every
   eligible reachable stable release on `main`; lower maintenance releases
   require a later, separate policy. With no eligible stable release, keep the
   existing full-relevant-history behavior. Generated mode provisions and
   checks git-cliff and renders the candidate output before project writes;
   curated mode checks its existing release section. Check all writable paths
   and report the exact files and version transitions.
2. **Preserve the baseline.** Default release readiness requires a clean tree
   apart from configured non-release artifacts. `.exempt-files` stays an
   explicit policy, with no blanket exemption for edited release inputs. Dirty
   managed release files, or pre-existing staged changes to them, fail before
   mutation: prepare and commit them first. An explicit dirty-policy opt-in may
   allow unrelated user changes, staged ones included, only when they can be
   preserved. Non-interactive mode never prompts for or silently enables this
   opt-in. Capture the exact original branch and HEAD, the managed-file bytes
   and existence, the relevant index state and the tag absence in a durable
   transaction record before the first write. Unrelated changes are never
   staged into a release or discarded.
3. **Prepare the release.** Change only `version.txt`'s version token to
   `X.Y.Z`, synchronize the applicable sources and lock entries, and generate
   the dated release changelog or validate the curated section. Validate the
   resulting versions and output again. Commit only the enumerated release
   paths, affected changelog archives included, as
   `chore(release): set new 'vX.Y.Z'`. Create an annotated `vX.Y.Z` tag
   pointing to that exact commit, with the existing title and notes, the
   release date and the tooling trailer. It has no `[valid]` marker yet.
4. **Run the consuming gate.** The project's build and test gate runs against
   the release-form files. No next snapshot is created during this phase.
   Record its actual result; a failed gate cannot yield a valid tag. The gate
   never re-runs the application test suite: it builds the release and re-runs
   at most the tests that failed last (normally none or one), since the suite
   passed before release preparation (user rule, 2026-11-08).
5. **Finalize success.** Only `post` for this transaction, with a zero gate
   result, may append a standalone `[valid]` line to its annotated tag. Confirm
   that HEAD, the managed files and the tag still identify the prepared
   release; unexpected gate edits to release files prevent validation. Keep
   the target commit and the original annotation content. Finish the
   transaction only once validation is durable; a repeated `post` is
   idempotent. Updating this transaction's exact unvalidated annotation to add
   `[valid]` is the only tag replacement allowed. A changed, unrelated or
   already validated tag cannot be overwritten; observing the already
   completed owned finalization is an idempotent success, not another
   replacement.
6. **Recover failure.** For a version write, changelog write, commit, tag or
   gate failure, restore the transaction-owned files (every applicable lock
   entry included) and index entries to their captured baseline. Remove a tag
   only when this transaction created it and its exact object still matches
   the recorded unvalidated tag. Return the branch to the captured HEAD only
   when it still points to this transaction's release commit. The prepare
   commit remains, so the restored `version.txt` is its original snapshot with
   the exact original title and notes. Preserve unrelated staged, unstaged,
   untracked and ignored user files, earlier commits and every previously
   valid release. No unconditional reset, clean or stash pop.
7. **Handle interruption or conflict.** Keep the transaction record when
   `post` is skipped or recovery or finalization fails. `recover <root>`
   performs the same ownership checks without prompting. If a user, a
   concurrent process or the gate changed HEAD, the tag, index entries or
   managed bytes since the engine wrote them, stop the automatic recovery of
   the conflicting state, preserve those changes and the record, and report
   precise manual recovery instructions. Never claim cancellation or success
   when cleanup is incomplete. A successfully validated tag is never deleted
   by a later failed build or recovery. If the marker finalization fails after
   a green gate, report an unvalidated release only when this transaction's
   exact unvalidated tag remains, and keep the evidence for retry or recovery.
   When the tag is missing or replaced, or the run stopped after the owned
   valid tag was written but before the completion record, the proof is
   incomplete or conflicting: report the release as unresolved, keep the
   evidence and never roll back a valid tag.

### Durable gate result of a release transaction

The first gate result that `post` records for an owned transaction is durable
before finalization or any deferred recovery starts, and it never changes
afterwards:

- A repeated `post` with the same result continues or confirms the same
  outcome. A conflicting result, such as `post` with status 0 after a recorded
  red result, is rejected: it changes nothing and validates nothing.
- An ordinary build that runs while a release is pending, its handoff and its
  `post` never consume, validate or recover that release, even with inherited
  variables.
- After an interruption, a release whose green result is not durably recorded
  is never validated. A retry of a recorded green result may finish only that
  exact owned transaction, including after an interruption between the tag
  replacement and the completion record.
- Without a recorded green result, validation is refused. When the
  transaction ownership evidence is intact, for example after a skipped
  `post`, the checked recovery of step 7 stays available.
- Without the transaction ownership evidence, for example after the user
  confirmed its cleanup, a later `post` or `recover` neither validates nor
  recovers: it performs no mutation and claims no new success.
- A run that stops without reporting an outcome proves nothing: a caller such
  as item 7 infers neither success nor an unvalidated tag from it.

### Serialization of release mutations across worktrees

Release mutations are serialized within a worktree, and races for shared tag
names across linked worktrees are prevented through their common Git identity.
Different projects may release concurrently; temporary handoffs and records
are unique and project-local. No consumer transaction state is written into
the tooling checkout, whose managed git-cliff cache has its own provisioning
locks.

## Current version read and next snapshot transition

- The current-version read is read-only and returns the version, title and
  notes from `version.txt`; a missing or malformed file gives an actionable
  error rather than silently creating `0.1.0-SNAPSHOT`.
- The next snapshot is a separate transition after a valid release, choosing
  patch, minor or major, or an explicit higher `X.Y.Z-SNAPSHOT`. It raises
  every source to that snapshot in its own form, in the same commit as
  `version.txt`, keeps the title and notes unless they are explicitly
  replaced, and does not alter the valid tag.
- Both the direct `snapshot` command and `uver` take explicit non-interactive
  choices; an omitted required choice fails without mutation.
- Ordinary builds never bump a version.
- Read, snapshot, release and recovery all use the same version-source and
  project-root contracts. For a release, `pre` changes the anchor to `X.Y.Z`
  and maps each source to its release form: Python and default npm sources
  already hold that core, snapshot-form sources lose the suffix, and each
  changed file joins the release commit.

## Release title, notes and date reused from version.txt

The release step writes no release notes. By the time it runs, a
`/prepare-release` run has already written them: Step 9 sets the first word to
`X.Y.Z-SNAPSHOT`, Step 10 writes the summary and rewrites the first line to
`X.Y.Z-SNAPSHOT -- <title>` once a title is picked, Step 11 pauses for edits,
and Step 13 commits it in the prepare commit.

The release step then changes only the first word, `X.Y.Z-SNAPSHOT -- <title>`
becoming `X.Y.Z -- <title>`, and reuses the rest: the title goes into the
`## [vX.Y.Z] - <date> - <title>` changelog heading, the body goes under it,
and the whole file, with the date in place of the version, becomes the tag
message. No title prompt appears, since `version.txt` already carries one. The
next-snapshot prompts (fix, minor or major, new title, description) belong to
the next snapshot, after new commits, not to this step. The local release date
is captured once for the transaction and reused in the changelog and the
annotation.

As a guard, the release refuses to start when the first line of `version.txt`
has no `--` separator followed by a title, or when no summary follows it,
which is what a `brel` run without a `/prepare-release` first would otherwise
tag.

## Release tooling trailer in the annotated tag

A submodule pins the tooling commit; a sibling checkout does not, so the
release records which llm-shared built it. The engine adds one trailer line to
the annotated tag message, after the `version.txt` content and before the
`[valid]` marker that `post` appends:

```text
Release tooling: llm-shared v0.13.0-4-gabc1234
```

- The value is the executing llm-shared checkout's
  `git -C <llm-shared> describe --tags --long --dirty --always`, captured
  after any approved tooling upgrade and before the release transaction.
  Unlike a release-range query, it is a diagnostic string, not a parsed commit
  count or stable-release selector. The exact tooling commit is also kept in
  the transaction evidence.
- The executing tooling stays unchanged for the run; a change during the gate
  prevents validation.
- For llm-shared's own release, the captured preparation commit is
  distinguished from the transaction-owned release commit. That expected HEAD
  transition and its enumerated release-file changes are allowed; the engine
  source and all other tooling content stay unchanged. The trailer still
  identifies the tooling that executed the transaction, and the release
  evidence accounts for the owned commit transition. An unrelated HEAD
  movement or source edit is never covered by this exception. How the
  implementation proves that identity is a design decision.
- The trailer goes to the tag message only, never to `version.txt` or
  `CHANGELOG.md`, so the release notes stay about the project.
- The notes are written verbatim, so a `version.txt` line that reads as a
  whole `Release tooling:` line or a standalone `[valid]` line would change
  how item 2's classifier reads the tag. A prepared annotation always
  classifies as unvalidated, and only its owned finalized form as valid.
  Preflight refuses, before any write, notes that cannot be kept verbatim
  without that ambiguity. Tests exercise notes holding both reserved lines.

## Release mutation only on main

No tag is offered or created on a feature, umbrella or generic integration
branch. On every branch other than `main`, `br` and `brel` refuse release
mutation; snapshot and ordinary build operations remain available. A direct
user invocation of `brel` on `main` expresses release intent. No flow pushes
commits or tags.

After a confirmed merge to `main`, the workflow of item 7 invokes the
supported project `build.bat rel` in non-interactive form. The engine changes
`version.txt` from `X.Y.Z-SNAPSHOT` to `X.Y.Z`, synchronizes every secondary
source to its release form, renders the dated changelog and affected archives
or validates curated content, commits `chore(release): set new 'vX.Y.Z'`,
creates the annotated `vX.Y.Z`, runs the consuming gate and only then marks
the tag `[valid]`. Recovery keeps the confirmed merge and the prepare commit
and restores only the transaction-owned release changes. Conflicts keep the
evidence and report an incomplete recovery.

## Stable tags, snapshot markers and persistent validity

Stable tags are recognized only by the complete `vX.Y.Z` or legacy `X.Y.Z`
form. `vX.Y.Z-SNAPSHOT` and `X.Y.Z-SNAPSHOT` are recognized separately as
development markers, historical case variants of the suffix included. This
item supports existing snapshot tags; it does not create, move or delete them
on snapshot transitions.

New engine tags need `[valid]` to become release baselines. Historical stable
releases without that marker stay supported, while a tag recorded as an active
unvalidated transaction is excluded. The distinction between a historical
release and a new unvalidated release remains available in another clone and
when local transaction evidence is absent: missing evidence never promotes an
unfinished new release into a historical exception.

`git describe` output is never split on `-` to find a commit count, since the
snapshot suffix is part of the version: the chosen ref and its commit distance
are queried explicitly.

Example: after stable `v0.13.0`, commits A and B surround `v0.14.0-SNAPSHOT`.
Preparing `0.14.0` includes A and B from `v0.13.0..HEAD`, even when HEAD itself
has the snapshot tag. The release creates a distinct `v0.14.0` on `main`;
recovery and `crel` may remove only that transaction's unvalidated stable tag,
never the snapshot marker or a previously valid tag.

### Legacy snapshot-tag readers this item replaces

These come from the umbrella's "Snapshot-tag readers still to migrate" (audit
of 2026-11-12); item 8 removes the legacy scripts afterwards.

| Reader | Snapshot-tag defect |
| --- | --- |
| `tools/dev_workflow/update-version.bat:75`, `:76` and `:143` | Token two of `git describe --long` is taken as the commit count: `v2.3.1-SNAPSHOT-4-g1a2b3c4-dirty` gives `SNAPSHOT`, not `4` |
| `tools/dev_workflow/update-version.bat:501` | The existing-tag check looks for `vX.Y.Z` only, never legacy `X.Y.Z` |
| `tools/dev_workflow/init.bat:102` (`crel`) | Resets and deletes the newest tag by creation date, which can be a marker or a valid release |

### Snapshot histories the switched readers are tested on

my-project gives the concrete shape. It commits on `main`, merges `main` into
`develop` with `--no-ff`, sets `X.Y.Z-SNAPSHOT` in its Maven sources and
`version.txt` (plain `X.Y.Z` in Python metadata and the uv root), then creates
an annotated `vX.Y.Z-SNAPSHOT` tag on the final commit for its integration
build. Commits follow that marker, and an earlier production release and its
tag must stay unchanged. Every switched reader is tested on these histories:

- a stable release, then a snapshot marker, then more commits (the marker
  below HEAD, the my-project shape);
- a snapshot marker on HEAD;
- snapshot markers only, and no tag at all;
- legacy snapshot spellings: unprefixed `X.Y.Z-SNAPSHOT` and other suffix
  cases.

Each gives a commit count equal to `git rev-list --count` of the range since
the last eligible stable release (or the full history), and no "already
released" result for a marker. Cancellation and recovery keep markers and
valid releases.

## Release engine files in the artifact home and their confirmed cleanup

With one shared copy of the tooling, consumer scratch files are never written
inside it: two projects releasing at once would share them. The engine keeps
most of the legacy scratch steps in memory; the files that remain (the tag
message, the `pre` handoff, the transaction record and its evidence copies) go
to the project artifact home, following `rules/artifact_files.md`.

Nothing is deleted without the user's explicit go-ahead:

- At the end of a successful release, the engine lists the files it left in
  the artifact home (the `pre` handoff, the tag message, the transaction record
  and its evidence copies) with their total size, and deletes exactly those
  only after the user confirms; declining keeps them.
- A non-interactive run deletes none of them: it lists them for a later
  confirmed cleanup.
- A failed or interrupted release keeps its record and evidence for `post` or
  `recover`, and removing them after a completed recovery needs the same
  go-ahead.
- The rule covers every file the engine leaves, the `pre` handoff of an
  ordinary build included.
- The engine never deletes the effort's `a.<slug>.step<x>.tmp.*` and
  `a.<slug>.tmp.*` files, nor any step journal or handoff: a release
  transaction does not own them, and the confirmed cleanup of the temporary
  ones stays with `/prepare-release` Step 4.

For this item, the rule replaces the umbrella's automatic deletion of the `pre`
handoff ("The launcher calls then deletes it") and of completed evidence. The
umbrella text and the shipped standalone behavior of items 2 and 4 are not
changed by it.

## Legacy defects the engine fixes instead of porting

- `update-version.bat` lines 353 and 361, in `:restore-version`, use
  `%update_version_dir%` while the script defines `update-version_dir`: the
  POM and `package.json` restore calls resolve to `\t_build_maven.bat` and
  `\t_build_npm.bat` and never run.
- Lines 435 and 437 compare `"%git_tag%"==v"%version%"`: the quotes differ on
  each side, so the "already released" guards can never match, and both
  branches test the same condition.
- Every sub-script calls `"%PRJ_DIR%\senv.bat"` again (`t_build`,
  `update-version`, `update-changelog`, both adapters). The engine never calls
  the project `senv.bat`: the project `build.bat` already did.

## Interfaces from completed items that the lifecycle consumes

These come from the approved designs of the completed items, not from the
umbrella; this item uses them rather than redefining them.

- Item 1 (`design.v0.14.0.release-project-root.md`): the operation lock
  survives validated build handoffs between `pre` and `post`; an abandoned or
  unverifiable retained handoff requires explicit human recovery through an
  action this item provides, and this item validates handoff and transfer.
  Non-interactive mode is selected when requested or when stdin is not a
  console (Q14 B), and that policy survives `pre` and `post` through this
  item's handoff. This item owns live child output handling and keeps the
  original build failure when postprocessing fails.
- Item 2 (`design.v0.14.0.version-sources.md`): the version transition takes
  this item's held lock and transaction identity, keeps its evidence on
  success and returns a restore handle; this item owns deleting that evidence
  when its transaction ends (Q07), through the confirmed cleanup above. Public
  status 3 is new, and every build adapter treats it. The tag classifier reads
  an engine tag by its whole-line `Release tooling:` trailer and the
  standalone `[valid]` line after it (Q01); this item writes both.
- Item 3 (`design.v0.14.0.git-cliff-provisioning.md`): a generated release
  `pre` provisions git-cliff before its first project write.
- Item 4 (`design.v0.14.0.changelog-management.md`): planning takes the release
  version and the release date this item captured once and returns the exact
  write and delete set; apply takes the held lock and transaction identity and
  returns a restore handle; curated release validation and the rules
  transition reader are read-only. A pending repartition at release fails the
  release preflight with its preview (Q18). Tag annotations are created with
  Git's `--cleanup=verbatim`, so that a later first render finds the notes
  headings that the default cleanup removes today (Q14).

## Umbrella decisions binding the build release lifecycle

| # | Topic | Decision |
| --- | --- | --- |
| 7 | llm-shared discovery | `%~dp0..\llm-shared` first, a valid `LLM_SHARED_DIR` as fallback; llm-shared itself uses its own launcher. An explicitly selected upgrade checkout must actually execute, without silently reverting to the default sibling |
| 8 | Tooling provenance and updates | Capture the executing revision after any approved upgrade in `Release tooling:`; an alias and preparation stage check and propose the latest compatible stable tooling |
| 16 | Project identity | Project senv sets identity before its guard; child calls cannot refresh parents. The engine validates an explicit root, aliases use the current worktree, the build uses its own root; a stale environment is diagnostic |
| 17 | Environment ownership | The caller or build initializes the project senv once if needed; the engine never reactivates it; release tooling and git-cliff provisioning need no global senv |
| 23 | Release gate and validity | Only `main` may release; `pre` creates the release files, commit and unvalidated annotated tag; the consuming gate owns success; `post` adds `[valid]` after identity checks; no push. `brel` never triggers the application test suite: the gate re-runs at most the last failed tests, normally none or one (user rule, 2026-11-08) |
| 24 | Failure recovery | Restore only the transaction-owned files, archive set, index, commit and tag with conflict checks; preserve merge and prepare commits, user changes and valid releases |
| 25 | Next snapshot and automation | Separate higher snapshot transition with consistent source forms and no tag change; explicit non-interactive choices, no hidden prompts |
| 26 | Snapshot tags | Development markers, never stable release baselines, release menu choices or recovery targets; one classification shared by the engine, changelog, notes and release-plan readers |
| 32 | Self-release identity and finalization | Allow only the owned preparation-to-release commit transition and the enumerated release-file changes; keep the engine content unchanged and the provenance truthful. Finalization may replace only the exact owned unvalidated annotation to add `[valid]` |
| 33 | Release-version uniqueness and order | Existing `X.Y.Z` and `vX.Y.Z` both reserve the same release version. The target must be higher than every eligible reachable stable release on `main`; lower maintenance releases require a later, separate policy (Q2 A) |
| 34 | Persistent tag eligibility | New unvalidated releases stay ineligible without a local journal, in another clone too; historical exceptions need distinguishable evidence. Mechanism deferred to design |
| 37 | Platform and runtime scope | Windows x64 only initially for v0.14.0 (Q1 A). Setup and upgrade reuse llm-shared's setup process to prepare or repair its own Python environment and required dependencies; an accepted setup or upgrade produces runnable tooling (Q4 A). No consumer Python fallback or mid-release repair |

Confirmed answers on the 2026-10-15 contracts that apply here: Q1 A (Windows
x64 only initially, with a clear diagnostic before project mutation
elsewhere), Q2 A (a target higher than every eligible reachable stable release
on `main`; an existing `X.Y.Z` or `vX.Y.Z` always prevents another release of
that version) and Q4 A (release operations stop before project mutation when
the authoritative environment cannot be identified or is unusable; no fallback
or runtime repair mid-release; this item enforces that readiness).

## Consumer inputs shaping the build release lifecycle

- llm-shared: both the engine and a consumer. Its release commit touches only
  `version.txt`, `CHANGELOG.md`, affected archives and version sources, so a
  transaction recovery never rolls the engine back. It keeps its existing
  consuming build gate, which is the dummy and last-failed pytest gate, not
  the full `ghog` suite. Its own switch is item 8.
- my-project: today only `version.txt` and `pom.xml` follow a `brel`, and
  `check.bat` catches the drift afterwards; the snapshot-marker history above
  is its shape. Its migration stays in its own effort.
- workspace-halo: never had `dev_workflow`; its release commits say "this
  repository has no brel step" (`7ed242e chore(release): set version 0.0.24`),
  so the `-SNAPSHOT` drop was done by hand. Its `build.bat` gains the `pre` and
  `post` calls around its existing test gate and VSIX packaging, in its own
  effort; it uses the curated changelog mode and the `release-only` npm form.

## Draft review clarifications for the build release lifecycle

The user's review of the focused draft, on 2026-12-14, settled two points:

- **Confirmed cleanup of the engine files.** Nothing the release engine leaves
  in the artifact home is deleted without the user's explicit go-ahead, as the
  [engine files](#release-engine-files-in-the-artifact-home-and-their-confirmed-cleanup)
  section states. The rule applies to this item only: the umbrella text and
  the shipped standalone behavior of `versions set`, `changelog` and `uc`
  (items 2 and 4) stay as they are.
- **Untagged merge-back into an unfinished umbrella.** `/prepare-release` Step
  3 stops a feature-to-umbrella merge-back when the effort documents' version
  is not newer than the last tag, although a run into an umbrella with
  unfinished items never uses that version. That merge path belongs to
  `/prepare-release`, not to this engine: the user chose to add the matching
  acceptance criterion to umbrella item 7, in a separate umbrella commit. This
  requirement does not cover it.

## Gap to close in the implementation for the build release lifecycle

1. Add the `pre`, `post`, `snapshot` and `recover` commands to the engine, each
   with a non-interactive form that fails instead of prompting, and propagate
   that choice through dispatch, the build, `pre` and `post`.
2. Write the escaped, transaction-specific `pre` handoff batch file in the
   project artifact home, safe against batch metacharacters and never partially
   usable, carrying the build variables and the transaction identity.
3. Define and document the consuming `build.bat` contract: root from `%~dp0`,
   one project `senv.bat` call, sibling discovery with the validated fallback,
   the missing-tooling branch over all arguments, every gate status passed to
   `post` and the original failure kept in diagnostics.
4. Implement the main-only preflight: branch, merge or rebase state, competing
   transactions, `version.txt` token, title and notes, sources, fix rules,
   changelog inputs, both tag spellings, version order above every eligible
   reachable stable release, git-cliff provisioning in generated mode, curated
   validation, writable paths and the dirty policy with `.exempt-files` and
   the explicit preservable opt-in.
5. Record the durable transaction baseline, then prepare the release: version
   token and sources, release changelog or curated check, the narrowly scoped
   `chore(release): set new 'vX.Y.Z'` commit and the unvalidated annotated
   `vX.Y.Z` tag with the reused title, notes, date and `Release tooling:`
   trailer, created with Git's `--cleanup=verbatim`.
6. Finalize only this transaction's successful gate by appending `[valid]` to
   its exact unvalidated annotation after the identity checks, the self-release
   exception included, idempotently.
7. Recover only transaction-owned state after any failure point, keep the
   record on interruption or conflict, provide `recover <root>` with the same
   ownership checks, and report incomplete recovery truthfully.
8. Serialize same-root and shared-tag mutations across linked worktrees while
   independent projects release concurrently, with no consumer state in the
   tooling checkout.
9. Implement the read-only current-version read and the separate next-snapshot
   transition with explicit non-interactive choices.
10. Classify stable tags, snapshot markers, historical releases and new
    unvalidated releases persistently, count commits through the shared
    selector and test every switched reader on the snapshot histories.
11. Route the `b`, `br`, `brel`, `gv`, `uver`, `uverr` and `crel` alias
    semantics through the shared alias launcher, outside a Git worktree
    failing.
12. List the engine's own leftover files with their total size and delete
    exactly those only after the user's confirmation; a non-interactive run
    and a failed release delete none of them, and effort files, journals and
    handoffs are never touched.
13. Fix the legacy defects instead of porting them, and never call a project
    or global `senv.bat` from the engine.
14. Record the first owned gate result durably before finalization or any
    deferred recovery, reject a conflicting repeat, and finish only a
    recorded green result of the exact owned transaction.
15. Refuse, before any write, release notes whose verbatim content would make
    the prepared annotation read as anything but unvalidated.

## Acceptance criteria for the build release lifecycle

- Preflight the `main` branch, the clean and readiness policy, the prepared
  title and notes, the sources, the configuration and the absence of both
  prefixed and legacy tags for the target version. Require a target higher
  than every eligible reachable stable release on `main`; lower maintenance
  releases require a later, separate policy. Preserve the existing
  no-stable-release behavior. Provision generated-mode git-cliff before
  project writes; other branches reject release mutation. Dirty managed files
  fail; an unrelated dirty opt-in preserves the user's worktree and index
  state.
- Synchronize the release forms and locks, and render or validate the
  complete changelog set before a narrowly scoped release commit and an
  annotated `vX.Y.Z`. Reuse the title, notes and date; record the executing
  tooling revision. Snapshot tags remain untouched and cannot stand in for
  release tags.
- `brel` never triggers the application test suite; the gate builds the
  release and re-runs at most the last failed tests, normally none or one
  (user rule, 2026-11-08).
- A `pre` failure skips the gate; every gate outcome reaches `post` with the
  root and transaction identity. Only a successful owned gate adds `[valid]`;
  check the source and tooling identity with the documented self-release
  exception, including the owned HEAD transition while the engine content
  stays unchanged. A failed `post` fails the release even after a green gate;
  never push. Replace only this transaction's exact unvalidated annotation
  during finalization; preserve the target and existing content, and never
  overwrite a conflicting or valid tag.
- Exercise failures before and between writes, rendering, commit, tag
  creation, gate and finalization. Restore only the owned baseline state,
  preserving user edits and index, merge and prepare commits and valid
  releases. Include new and deleted archives and file absence; no blanket
  reset, clean or stash restoration.
- Recover a skipped `post` or an interruption with conflict checks and durable
  evidence; repeat `post` and `recover` safely. Never let `crel` remove an
  unrelated snapshot tag or a valid release; report incomplete recovery
  truthfully. Test a marker or valid release that is the newest tag by
  creation date (the legacy `init.bat` `crel` deletes it). Count commits
  through the shared selector, never from `git describe` tokens (the legacy
  `update-version.bat` reads `SNAPSHOT` as the count).
- Serialize same-root and shared-tag mutations across worktrees, allow
  independent projects, escape and keep unique handoffs, and keep consumer
  scratch state local to the project.
- Keep `br` equivalent to `brel`. Ordinary builds do not bump; the next
  snapshot is a separate higher-version commit with consistent forms and
  unchanged tags. Preserve the notes unless replaced; explicit automation
  choices never prompt.
- Delete no engine file without the user's explicit go-ahead: after a
  successful release, list the engine's leftover files with their total size
  and delete exactly those on confirmation only; a non-interactive run lists
  them and deletes nothing; a failed or interrupted release keeps its record
  and evidence for `post` or `recover`. Never delete the effort's temporary
  files, step journals or handoffs.
- Missing tooling permits an ordinary build with one warning and a read-only
  version display, and blocks every requested release or snapshot transition
  before any Git change.
- The first owned gate result is durable before finalization or deferred
  recovery. A red result followed by `post` with status 0, an ordinary build
  during a pending release, or a missing green result after an interruption
  never validates the release. Exercise separately an intact ownership record
  without a green result (validation refused, checked recovery allowed) and a
  missing ownership record (no mutation, no new success claimed), and an
  interruption between the tag replacement and the completion record. A
  failed finalization reports an unvalidated release only for the exact
  remaining unvalidated tag, and an unresolved one otherwise.
- A prepared annotation always classifies as unvalidated and only its owned
  finalized form as valid, including for notes that hold a whole
  `Release tooling:` line and a standalone `[valid]` line; notes that cannot
  be kept verbatim safely are refused before any write.

## Code references for the build release lifecycle

- `build.bat`: llm-shared's build, calling `tools\dev_workflow\t_build.bat`
  `:pre-processing`, its dummy and last-failed pytest gate, then
  `:post-processing`; item 8 switches it to the engine.
- `tools/dev_workflow/t_build.bat`: `:pre-processing` and `:post-processing`,
  the `[valid]` append through `temp_tag_message.txt` and the
  `:reset_pre_release` cancellation that this item replaces.
- `tools/dev_workflow/update-version.bat`: the legacy state machine, with the
  snapshot-tag readers at lines 75, 76, 143 and 501 and the defects at lines
  353, 361, 435 and 437.
- `tools/dev_workflow/init.bat`: the legacy `b`, `brel` and `br` aliases
  (lines 93 to 95), `crel` (line 102), `gv`, `uc`, `uver` and `uverr`.
- `tools/dev_workflow/git/dirty-status-filter.pl` and
  `tools/dev_workflow/git/exempt-files.txt`: the Perl dirty check rewritten in
  Python.
- `tools/release_workflow/cli.py`: `SHIPPED_HANDLERS`, today `version`,
  `versions`, `changelog` and `fixes`; this item adds `pre`, `post`, `snapshot`
  and `recover`.
- `tools/release_workflow/operation_lock.py`: `verify_held`, `retain` and
  `transfer`, the lock handoff between `pre` and `post`.
- `tools/release_workflow/version_transition.py`: `set_versions` with
  lifecycle ownership, its `RestoreHandle` and status 3.
- `tools/release_workflow/changelog/transition.py`: `plan_release_changelog`,
  `apply_release_changelog`, `validate_curated_release` and `release_rules`.
- `tools/release_workflow/tags.py`: `classify`, reading the `Release tooling:`
  trailer and the `[valid]` line, and `select_range`, the shared range
  selector.
- `tools/release_workflow/managed_transition.py`: transition evidence and
  restore handles; its standalone cleanup stays unchanged.
- `tools/release_workflow/results.py`: the public statuses 0 to 3.
- `bin/release_workflow.bat` and `bin/release_alias.bat`: the self-locating
  standalone and alias launchers.
- `bin/changelog.doskey`: the `uc` and `uvf` aliases already on the engine.
- `rules/artifact_files.md`: the project artifact home and its file names.
- `instructions/prepare-release.md`: Steps 9 to 13, which write and commit the
  `version.txt` this item reads, and Step 4, which keeps the confirmed cleanup
  of the effort's temporary files.

## Open questions for the v0.14.0 build-release-lifecycle feature request

### Q01: Whether recovery after a failed release runs by itself or waits for a go-ahead

Question description: step 6 of the release transaction restores the
transaction-owned state after a version write, changelog write, commit, tag or
gate failure: it removes the unvalidated tag this transaction created and
returns the branch to the captured HEAD. The legacy `:post-processing` did
that by itself (`reset @~1`, then `tag -d`). The draft review of 2026-12-14
added that nothing the engine leaves in the artifact home is deleted without
the user's explicit go-ahead, and the user scoped that rule to those files for
this item: it does not settle whether the Git rollback waits for a go-ahead
too. Two failure kinds differ: a `pre` failure happens before the gate and
before any tag is validated, while a red gate follows a complete release
commit and tag. The question is whether either rollback runs at once, asks
first, or keeps the transaction for an explicit `recover` (or `crel`), and how
an explicit recovery runs when nobody can answer a prompt.

#### BBQ for Q01

A print shop sets up a plate and runs a proof sheet. When the proof is bad,
someone must take the plate off the press and file the sheet away. The shop
can do it the moment the proof fails, ask the customer standing at the
counter, or leave the plate on the press with a note until the customer comes
back. A plate that breaks while being mounted is a different case from a bad
proof. In this picture: the plate is the release commit, the proof sheet is
the unvalidated `vX.Y.Z` tag, the bad proof is a red gate, the plate breaking
while being mounted is a `pre` failure, taking the plate off is the recovery of
step 6, the customer at the counter is an interactive `post`, and the note left
on the press is the kept transaction record that `recover` reads later.

#### Options for Q01

- Option A (the inherited umbrella step 6): every failure, a `pre` failure
  after its first write or a red gate, restores the owned state at once,
  interactive or not. The evidence files stay in the artifact home for the
  confirmed cleanup of Q02, and conflicting state is preserved and reported
  as step 7 describes.
  - pro: the baseline comes back at once, the version is not left reserved by
    an unvalidated tag, and the next release is not blocked.
  - pro: ownership checks limit the rollback to what this transaction
    created, and the user's go-ahead rule still covers every file left.
  - con: a tag removal and a branch move happen without a prompt.
- Option B (departs from step 6 for a red gate): a `pre` failure restores at
  once, as in A. After a red gate, an interactive `post` lists exactly what
  recovery would restore and remove, and acts only on the user's
  confirmation; declining, or a non-interactive run, keeps the transaction.
  `recover` then performs it after an interactive confirmation, or without
  prompting when a caller that asked the user itself, such as item 7's menu,
  passes an explicit confirmation option.
  - pro: the user can inspect a failed release before it disappears.
  - con: the kept unvalidated tag reserves the version (decision 33), and the
    pending transaction blocks the next release until the recovery runs.
- Option C (departs from step 6 for every failure): `post` and `pre` never
  recover; every failure keeps the transaction, and only `recover` or `crel`
  restores it, with the same confirmation paths as in B.
  - pro: one recovery path for every failure.
  - con: a `pre` failure leaves partial release writes on `main`, and an
    interactive user who is present must run a second command.

#### Recommended option for Q01 (with arguments for this choice)

Option A (revised after the round 1 review; the first proposal was B): the
user's 2026-12-14 rule names the files left in the artifact home and was
scoped to them, while the Git rollback is umbrella step 6's inherited rule.
Option A keeps that rule, leaves no version reserved by a failed release when
the restoration succeeds, preserves conflicting state otherwise, and still
keeps every evidence file until the user confirms its cleanup.
Option B remains a valid policy change if the user wants red releases kept
for inspection; it then needs the explicit confirmation path it describes.

#### Answer to Q01: option A (with reason why it must be accepted as the answer)

Option A: it applies the inherited, ownership-checked rollback of step 6,
keeps every evidence file under the user's go-ahead rule, and, when the
restoration succeeds, leaves no unvalidated tag reserving a version or
blocking the next release.

User decision: confirmed: Option A, every failure restores the owned state at
once, as recommended. Recorded on 2026-12-14 during the explanation of the
undecided questions after the round 3 convergence: the user kept umbrella step
6's inherited rollback; the evidence files left in the artifact home still
wait for the user's confirmed cleanup.

### Q02: When the confirmed cleanup of engine files is offered outside an interactive release

Question description: the requirement lists the engine's leftover files and
asks for confirmation at the end of a successful interactive release, keeps
them after a failure or a non-interactive run, and extends the rule to the
`pre` handoff of an ordinary build. It does not say when those other files are
offered for cleanup. An ordinary `b` writes a handoff on every run, so they
accumulate; a non-interactive release, as item 7 runs it, "lists them for a
later confirmed cleanup" that nothing yet provides; and a finished recovery
needs "the same go-ahead" without naming where it is asked. Whatever the
option, the consent must cover exactly the files shown to the user.

#### BBQ for Q02

Every visitor to a workshop gets a paper pass at the door, and the rule says
no pass is thrown away without the owner's say-so. The owner is asked at the
end of a big job, but not after each short visit, and not when a robot did the
job overnight. The passes pile up in the tray unless someone decides when the
owner is asked about them, and the owner's yes must cover only the passes they
were shown. In this picture: the passes are the engine's files in the artifact
home, a short visit is an ordinary build and its handoff, the big job is an
interactive successful release, the robot is a non-interactive run, the tray
is `.reviews`, and the passes shown are the displayed listing.

#### Options for Q02

- Option A: ask at the end of every run that leaves engine files, ordinary
  builds included; non-interactive runs keep them and list them.
  - pro: no file waits long, and the rule is applied the same way everywhere.
  - con: a prompt after every ordinary build.
- Option B: an ordinary build never asks and prints one line counting the
  engine files waiting for cleanup. A non-interactive release lists every file
  it left, by path, with their total size, and deletes nothing. An interactive
  successful release lists its files and asks. A separate, explicit cleanup
  action, not part of any build, lists the files of finished transactions and
  ordinary builds with their total size and deletes exactly the displayed
  files on confirmation: a file changed or newly arrived since the listing is
  skipped, and the evidence of an active or unresolved transaction is never
  listed. A caller that showed that listing to the user and obtained the
  go-ahead itself (item 7) can pass an explicit confirmation option bound to
  that listing. The counting line and the listing of a non-interactive
  release are a diagnostic inventory of the retained files, not a cleanup
  offer: consent is asked only by an interactive release or the separate
  action.
  - pro: ordinary builds stay quiet, yet the user always knows files wait.
  - pro: item 7's non-interactive release gets a defined, confirmed cleanup,
    and no consent ever covers a file the user did not see.
  - con: adds one more user-facing action to document and test.
- Option C: an ordinary build leaves no engine file behind: its handoff is
  never kept in the artifact home once the build has read it, and only
  release transactions leave files for the confirmed cleanup.
  - pro: nothing accumulates from everyday builds.
  - con: carves an exception out of the user's "nothing deleted without a
    go-ahead" rule, against its confirmed scope.

#### Recommended option for Q02 (with arguments for this choice)

Option B: it applies the go-ahead rule to every file without a prompt after
each build, gives the non-interactive release the listing and the "later
confirmed cleanup" the requirement promises, binds every consent to the files
displayed, and keeps unresolved evidence out of reach. Option A is faithful
but noisy; Option C reintroduces a deletion the user did not approve.

#### Answer to Q02: option B (with reason why it must be accepted as the answer)

Option B: it turns the requirement's "later confirmed cleanup" into a named
action with one listing rule, keeps ordinary builds quiet, and lets item 7 pass
a go-ahead only for a listing it displayed, so no file is ever deleted without
one.

User decision: confirmed: Option B, a counting line on every build and a
separate cleanup action, as recommended. Recorded on 2026-12-14 during the
explanation of the undecided questions after the round 3 convergence: an
interactive release, the separate cleanup action or item 7's menu deletes
exactly the files shown, skipping any file changed or added since the listing,
and the evidence of a pending transaction is never offered.

### Q03: Which exit status and outcome a release build reports

Question description: the requirement now says that `pre`'s status ends the
build when `pre` fails, and that `post` returns the build's final status,
which `build.bat` returns unchanged: for an ordinary build, the gate's own
status. For a release, a successful gate followed by a failed postprocessing
is still a failed release, and item 2's public status 3 means an incomplete
restoration. The requirement does not fix the final status of each release
outcome. Passing the raw gate status through confuses outcomes: a gate that
itself returns 3 after a complete recovery would look like an incomplete
restoration, and a restored red release would look like a held one (Q01 B or
C). The outcomes to distinguish, with the values option B proposes (a
confirmed rollback under Q01 B ends in the same restored or incomplete
outcomes as under A):

| Release outcome | State afterwards | Status (option B) | Outcome (option B) |
| --- | --- | --- | --- |
| `pre` fails before its first write | Unchanged | 1, or 2 for invalid input | not started |
| `pre` fails after a write, restoration complete | Baseline | 1 | restored |
| `pre` fails after a write, transaction kept (Q01 C) | Partial release files kept, possibly no commit or tag | 1 | held |
| `pre` or gate failure, restoration incomplete | Partly restored, evidence kept | 3 | incomplete |
| Red gate, restoration complete (Q01 A) | Baseline | 1 | restored |
| Red gate, transaction kept (Q01 B or C) | Release commit and unvalidated tag kept | 1 | held |
| Green gate, finalization failed, exact owned unvalidated tag remains | Release commit and unvalidated tag kept | 1 | unvalidated |
| Green gate, proof incomplete or conflicting (tag missing or replaced, or a stop after the owned valid tag was written but before the completion record) | Evidence kept, no tag rolled back | 1 | unresolved |
| Green gate, finalization complete, or an idempotent finish of the exact owned valid result with recorded green proof | Valid tag | 0 | validated |

A run that stops without reporting an outcome has none: item 7 infers neither
success nor an unvalidated tag from silence.

#### BBQ for Q03

A delivery driver reports back with a single number. "0" means delivered, any
other number means a problem. If the van broke down and the parcel came back
safely, that is one story; if the parcel was lost on the way back, it is
another; if the parcel is still in the van waiting for instructions, it is a
third. Reporting the van's dashboard code instead of the delivery result makes
the dispatcher call to find out. In this picture: the driver's number is the
release build's exit status, the dashboard code is the raw gate status, the
parcel brought back is a restored release, the lost parcel is an incomplete
restoration, the parcel still in the van is a held release, and the dispatcher
is item 7 or the person reading the result.

#### Options for Q03

- Option A: keep the first illustrative contract: any `pre` or `post` failure
  makes `build.bat` exit 2, and a red gate with a complete recovery returns
  the raw gate status.
  - pro: simplest consuming script.
  - con: an incomplete restoration, a failed finalization and a restored red
    release cannot be told apart.
- Option B: for a release, the final status is a normalized release outcome,
  independent of the raw gate status, as the table shows: 0 validated; 1 for
  a release failure without a reported incomplete restoration, which may
  still need follow-up (held, unvalidated or unresolved); 3 only for an
  incomplete restoration, whether after `pre` or after the gate; 2 for
  invalid input. A distinct machine-readable outcome (not started, restored,
  held, unvalidated, unresolved, incomplete, validated) is what item 7 reads
  to know which follow-up is needed, without parsing messages. The raw gate
  status stays in the diagnostics. Ordinary builds keep the gate's own
  status.
  - pro: status 3 always signals an incomplete restoration, and the outcome
    tells exactly what happened and what follow-up remains.
  - pro: reuses the public statuses 0 to 3 the engine already ships.
  - con: a release build no longer returns the raw gate status, which a
    consumer script might have expected.
- Option C: `build.bat` always exits with the raw gate status, and `post`'s
  problems appear only in the diagnostics.
  - pro: the build status keeps its usual meaning.
  - con: a green gate with a failed finalization would exit 0, which the
    requirement forbids.

#### Recommended option for Q03 (with arguments for this choice)

Option B (revised after the round 1 and round 2 reviews): the release result
is what callers act on, so it must not depend on how a project's gate numbers
its failures. Status 3 then always means an incomplete restoration, the
outcome separates restored, held, unvalidated and unresolved releases for
item 7, an unvalidated release is reported only for the exact remaining owned
tag, and the raw gate status remains available in the diagnostics. Option A
loses the distinctions, and Option C breaks a stated acceptance criterion.

#### Answer to Q03: option B (with reason why it must be accepted as the answer)

Option B: it gives every release outcome a status and an outcome that do not
collide, keeps status 3 for every incomplete restoration, never claims more
than the remaining state proves, and leaves ordinary builds unchanged.

User decision: confirmed: Option B, a normalized release status with a
machine-readable outcome, as recommended. Recorded on 2026-12-14 during the
explanation of the undecided questions after the round 3 convergence: with Q01
A, the held rows of the table do not arise; the raw gate status stays in the
diagnostics and ordinary builds keep it.

### Q04: What ordinary builds and snapshots do while a release transaction is pending

Question description: an interrupted release, or a red release kept under Q01
B or C, keeps its transaction record until `post`, `recover` or `crel`
finishes it. The requirement forbids a competing release transaction, but
does not say whether an ordinary `b`, which also runs `pre`, or a `snapshot`
may run meanwhile, and what they report.

#### BBQ for Q04

A kitchen has a dish half plated on the pass, waiting for the chef's
decision. A cook asks whether they may use the stove for staff lunch, or start
the next course. Lunch does not touch the plate, but the next course would
push it aside. In this picture: the half-plated dish is the pending release
transaction, staff lunch is an ordinary build, the next course is a snapshot
transition, and the chef's decision is `post`, `recover` or `crel`.

#### Options for Q04

- Option A: refuse every build and snapshot until the transaction is
  finished.
  - pro: nothing can disturb the pending state.
  - con: blocks everyday builds, for example while the user investigates a
    failure.
- Option B: allow an ordinary build on the current files, with one warning
  naming the pending transaction and the command that finishes it. Its
  handoff and its `post` never consume, validate or recover the pending
  release, even with inherited variables. Refuse a release or snapshot
  transition until the transaction is finished.
  - pro: the user can keep building and testing while deciding.
  - pro: no version or tag mutation can race the pending recovery.
  - con: when a red release is kept (Q01 B or C), the files are in release
    form, so the ordinary build shows that unfinished release's version.
- Option C: allow everything, with a warning.
  - pro: no blocking at all.
  - con: a snapshot commit on top of the release commit defeats the ownership
    checks of the later recovery.

#### Recommended option for Q04 (with arguments for this choice)

Option B: ordinary builds stay useful while the pending state is protected
from any mutation and from any accidental validation. Option A is safer than
needed, and Option C lets a snapshot commit turn a clean recovery into a
manual one.

#### Answer to Q04: option B (with reason why it must be accepted as the answer)

Option B: it matches the requirement's durable gate result and
ownership-checked recovery, keeps the user productive, and shows the pending
transaction on every build until it is finished.

User decision: confirmed: Option B, ordinary builds run with a warning while
release and snapshot transitions are refused, as recommended. Recorded on
2026-12-14 during the explanation of the undecided questions after the round 3
convergence: with Q01 A, a pending transaction arises only after an
interruption or an incomplete restoration.

Reconciliation confirmed by the user on 2026-12-15 after the round 4 review:
the last sentence above describes where Q01 A leaves pending transactions; it
is not an exemption. A release stays pending while it needs finalization,
recovery or conflict resolution, including after a reported finalization
failure that follows a green gate: an unchanged owned tag with a managed
index mismatch (Q03 status 1, outcome `unvalidated`) or a replaced tag
(status 1, outcome `unresolved`). Both keep the conflicting state and give the
applicable retry or manual recovery instructions of step 7. Until the release
is resolved, ordinary builds warn and stay isolated, a further release and
every snapshot entry (`snapshot`, `uver` and `b snap`) are refused, and the
confirmed cleanup excludes its evidence. A completed transaction whose files
are kept only for the confirmed cleanup blocks nothing.

### Q05: Whether a release may run from a modified tooling checkout

Question description: the trailer records
`git -C <llm-shared> describe --tags --long --dirty --always`, so a consumer
release made with local edits in the llm-shared checkout records a `-dirty`
value, and the exact tooling content cannot be found again. `--dirty` also
misses untracked files, so a new, uncommitted tooling file that the engine
executes leaves no trace in the trailer at all. The requirement keeps the
tooling unchanged during the run and checks compatibility, but does not say
whether a tooling checkout that is modified when a consumer release starts is
accepted. llm-shared's own release follows decision 32 in every option: its
project is its tooling, and its preflight already requires a clean tree.

#### BBQ for Q05

A notary stamps each contract with the serial number of the stamp used. If the
stamp was hand-modified that morning, the serial number no longer says what
was printed; if an extra, unregistered stamp was slipped into the drawer, the
serial number does not even hint at it. The office can refuse modified stamps,
accept them and write "modified" next to the number, or accept them only when
the client signs that they know. In this picture: the stamp is the llm-shared
checkout, the serial number is the `Release tooling:` trailer, the hand
modification is an uncommitted tooling edit, the unregistered stamp is an
untracked file the engine executes, "modified" is the `-dirty` suffix, and the
client's signature is an explicit opt-in.

#### Options for Q05

- Option A: refuse a consumer release when the tooling checkout is modified.
  - pro: every release names tooling that exists as a commit.
  - con: blocks a maintainer who tests a tooling fix on a consumer release.
- Option B: accept it with a warning; the trailer shows what `describe`
  reports.
  - pro: no friction.
  - con: the provenance becomes unverifiable without anyone deciding so, and
    untracked executable inputs stay invisible.
- Option C: a modified checkout means any tracked or staged difference from
  its commit, or any untracked file among the tooling's executable inputs.
  Refuse it by default. Accept tracked or staged modifications only with an
  explicit opt-in (an interactive confirmation or an explicit option in the
  non-interactive form); the trailer then shows `-dirty`, and the release
  report says so. Refuse untracked executable inputs even with the opt-in,
  since the trailer cannot represent them. The opt-in covers the state at the
  start only: any change during the run still prevents validation.
  - pro: truthful provenance by default, with a deliberate escape hatch that
    never covers what the trailer cannot show.
  - con: one more option to document.

#### Recommended option for Q05 (with arguments for this choice)

Option C: decision 8 wants truthful, checkable provenance, which a silent
`-dirty` release undermines, while a maintainer sometimes needs to release
with a tooling fix in progress. The opt-in keeps both, refuses the inputs no
trailer can represent, and never excuses drift during the run.

#### Answer to Q05: option C (with reason why it must be accepted as the answer)

Option C: provenance stays checkable unless someone explicitly accepts a
recorded `-dirty` state, and nothing the trailer cannot show is ever released.

User decision: confirmed: Option C, a modified tooling checkout is refused
unless explicitly opted in, as recommended. Recorded on 2026-12-14 during the
explanation of the undecided questions after the round 3 convergence: tracked
or staged edits need the explicit opt-in and record `-dirty`, untracked
executable inputs are always refused, and the opt-in covers the starting state
only.

### Q06: How the unrelated-dirty opt-in is expressed

Question description: release readiness requires a clean tree apart from
configured non-release artifacts; "an explicit dirty-policy opt-in may allow
unrelated user changes" when they can be preserved, and non-interactive mode
never prompts for or silently enables it. The requirement does not say
whether an interactive release asks about unrelated changes or requires the
same explicit option as the non-interactive form.

#### BBQ for Q06

A moving crew finds boxes in the hallway that are not part of the move. The
crew can ask the owner on the spot whether to work around them, or require a
note on the work order saying "boxes in the hallway are fine". The note never
covers the furniture being moved. In this picture: the boxes are unrelated
dirty files, the move is the release, the furniture is the managed release
files, asking on the spot is an interactive prompt, and the note on the work
order is an explicit dirty-policy option.

#### Options for Q06

- Option A: an interactive release lists the unrelated changes and asks
  whether to continue while preserving them; the non-interactive form needs
  the explicit option.
  - pro: no rerun for a person at the console.
  - con: two ways to give the same consent, and a prompt inside `pre`.
- Option B: the explicit option only, in both forms: without it, the release
  refuses before mutation, listing the unrelated changes and naming the
  option. The option never covers managed release files; it preserves
  unrelated staged and unstaged content separately (the index entry and the
  worktree file each keep their own state); and it never waives the tooling
  checks of Q05 or the main-only rule.
  - pro: one behavior in both modes, and no prompt inside `pre`.
  - pro: after `/prepare-release`, whose final gate requires a clean tree,
    the option is rarely needed.
  - con: an interactive user reruns the command with the option.

#### Recommended option for Q06 (with arguments for this choice)

Option B: the consent is the same in both modes, the build-time `pre` keeps
fewer prompts, its limits are explicit, and the usual path through
`/prepare-release` reaches the release with a clean tree anyway.

#### Answer to Q06: option B (with reason why it must be accepted as the answer)

Option B: an explicit, uniform and bounded opt-in is easier to test and to
audit, and its refusal message tells the user exactly how to give it.

User decision: confirmed: Option B, one explicit option in both modes, as
recommended. Recorded on 2026-12-14 during the explanation of the undecided
questions after the round 3 convergence: without it, the release refuses and
lists the unrelated changes; it never covers managed files and never waives
the tooling or main-only checks.

### Q07: The subjects of the release and snapshot commits

Question description: umbrella step 3 writes the release commit as
`chore(release): set new 'vX.Y.Z'`. The legacy subjects are longer:
`chore(release): set new 'vX.Y.Z' from previous release 'vA.B.C'` for a
release, and
`chore(release): prepare for new 'X.Y.Z-SNAPSHOT' from previous release 'A.B.C'`
for the next snapshot. For example, llm-shared's `v0.14.0` commit, made by the
legacy tooling, reads
`chore(release): set new 'v0.14.0' from previous release 'v0.13.0'`; item 8 is
llm-shared's own cutover. The requirement gives no subject for the snapshot
commit. Options A and B concern the subject line only; option C keeps A's
subject and adds the previous release to the commit body. Otherwise, whatever
body a commit carries is unaffected.

#### BBQ for Q07

A logbook has one line per voyage. The old captain wrote "arrived at Lisbon
from Porto"; the new standing orders say to write only "arrived at Lisbon".
Readers of the old lines search for "from", and a first voyage has no port of
departure. In this picture: the logbook is the Git history, a voyage line is a
release or snapshot commit subject, "from Porto" is the previous release
suffix, the standing orders are umbrella step 3, the readers are people and
scripts that search the history, and the first voyage is a project with no
eligible stable release.

#### Options for Q07

- Option A (umbrella step 3): `chore(release): set new 'vX.Y.Z'` for a
  release, and the matching short subject
  `chore(release): prepare for new 'X.Y.Z-SNAPSHOT'` for a snapshot.
  - pro: follows the umbrella's explicit subject, with no previous release to
    compute.
  - con: history changes shape at the cutover.
- Option B (departs from umbrella step 3): keep the legacy subjects, where the
  previous release is the last eligible stable release chosen by the shared
  selector (never a snapshot marker), and omit the suffix when there is none.
  - pro: history keeps one shape, and the suffix becomes correct for snapshot
    markers.
  - con: changes the umbrella's explicit subject, and the subject depends on
    the selector.
- Option C (departs from umbrella step 3): the short subject, with the
  previous release named in the commit body.
  - pro: short subjects, and the information is kept.
  - con: moves the suffix into a body the umbrella does not mention, a third
    shape in history.

#### Recommended option for Q07 (with arguments for this choice)

Option A (revised after the round 1 review; the first proposal was B): the
umbrella fixes the release subject explicitly, and the snapshot subject
follows the same short shape. Continuity with the legacy history is the only
argument for B, and the user can still choose it as a documented departure.

#### Answer to Q07: option A (with reason why it must be accepted as the answer)

Option A: it applies umbrella step 3 as written, needs no computed suffix, and
gives the snapshot commit a matching subject.

User decision: confirmed: Option A, the short release and snapshot subjects,
as recommended. Recorded on 2026-12-14 during the explanation of the undecided
questions after the round 3 convergence: `chore(release): set new 'vX.Y.Z'`
and `chore(release): prepare for new 'X.Y.Z-SNAPSHOT'`.

### Q08: From which states the next-snapshot transition may start

Question description: the next snapshot is "a separate transition after a
valid release", choosing patch, minor or major, or an explicit higher
`X.Y.Z-SNAPSHOT`, and snapshot operations stay available on every branch. The
requirement does not say whether `snapshot` may also raise an existing
snapshot to a higher one, what it requires of the release tag when it starts
from a release-form version, which releases the target is compared with on a
branch other than `main`, and what happens when the target's version is
already reserved by a stable tag.

#### BBQ for Q08

A library renumbers its next edition only after the current edition is printed
and approved. Can a librarian bump a draft edition from "draft 2" to
"draft 3"? What if the current edition was printed but never approved, or never
printed at all, or if the new number was already used by another edition? In
this picture: an edition is a version, printed and approved is a valid release
tag, a draft edition is an `X.Y.Z-SNAPSHOT`, a used number is a version
reserved by an existing stable tag, and bumping the number is the `snapshot`
transition.

#### Options for Q08

- Option A: only from a release-form `X.Y.Z` with a matching eligible tag.
  - pro: the strictest reading of "after a valid release".
  - con: no way to raise a snapshot whose planned scope grew, for example from
    a patch to a minor version.
- Option B: two starting states. From a release-form `X.Y.Z`, a matching
  eligible tag (`vX.Y.Z` or `X.Y.Z`, valid or historical) must be reachable
  from the current branch, and the transition is refused when that tag is
  missing, unvalidated or ambiguous; this tag requirement applies to the
  release-form starting state only. From an existing `X.Y.Z-SNAPSHOT`, the
  transition raises it to a higher snapshot. Every start is refused while a
  transaction is pending. The target must be higher
  than the current version and than every eligible stable release reachable
  from the current HEAD, on `main` or not, and it is refused when its
  `X.Y.Z` is already reserved by an existing tag of either stable spelling.
  - pro: covers the growing-scope case and my-project's snapshot workflow,
    keeps unfinished releases protected, and reuses decision 33's uniqueness
    rule.
  - con: a slightly larger set of states to test.
- Option C: from any state, as long as the target is higher than the current
  version.
  - pro: no checks to explain.
  - con: allows a snapshot on top of an unvalidated release, hiding it.

#### Recommended option for Q08 (with arguments for this choice)

Option B, if raising an existing snapshot is approved: it keeps the rule that
a release must be valid before moving on, allows the real case of a snapshot
whose scope grows, defines the comparison set on every branch and refuses a
target whose version a stable tag already reserves.

#### Answer to Q08: option B (with reason why it must be accepted as the answer)

Option B: every allowed starting state is either a finished release or a
snapshot, every refused state is one whose recovery or validation is still
open, and no target can collide with a reserved version.

User decision: confirmed: Option B, from a release form with a matching
eligible tag or from a lower snapshot, as recommended. Recorded on 2026-12-14
during the explanation of the undecided questions after the round 3
convergence: raising an existing snapshot is approved; the target must be
higher than every eligible release reachable from HEAD and not reserved under
either stable spelling.

### Q09: Who enforces "the gate re-runs at most the last failed tests"

Question description: the user rule of 2026-11-08 says `brel` never triggers
the application test suite: the gate builds the release and re-runs at most
the last failed tests. The gate, though, is the consuming project's own
command (pytest, npm, Maven), which the engine never replaces. The requirement
lists the rule as an acceptance criterion without saying whether the engine
enforces it or the consuming `build.bat` contract carries it.

#### BBQ for Q09

A race organizer says runners must not take a shortcut, but the course belongs
to each town. The organizer can publish the rule, test it on a sample course
and give towns a course map, or try to watch every runner in every town. In
this picture: the shortcut rule is "at most the last failed tests", the course
of each town is a consuming project's gate, the sample course is a
representative gate in item 5's tests, and the course map is item 6's setup
template.

#### Options for Q09

- Option A: a documented contract of the consuming `build.bat`. Item 5
  verifies the invocation with a representative consuming gate in its tests;
  the setup template (item 6) and llm-shared's own cutover (item 8) meet it
  later. The engine does not inspect the gate command.
  - pro: honest about what the engine can know, with no false assurance.
  - con: a consumer can still write a full-suite gate.
- Option B: the engine checks the gate command or its duration and refuses or
  warns on a full suite.
  - pro: catches some violations.
  - con: command or duration heuristics cannot prove which tests a pytest,
    npm or Maven gate selects, so the check would be unreliable.

#### Recommended option for Q09 (with arguments for this choice)

Option A: gate selection belongs to the consumer, so the rule belongs to the
contract the consumer follows, verified by item 5 on a representative gate and
installed by the items that own the template and the cutover.

#### Answer to Q09: option A (with reason why it must be accepted as the answer)

Option A: it keeps the acceptance criterion testable within item 5 without
promising a detection the engine cannot make.

User decision: confirmed: Option A, a documented consuming `build.bat`
contract, as recommended. Recorded on 2026-12-14 during the explanation of the
undecided questions after the round 3 convergence: item 5 verifies it with a
representative consumer gate; item 6's template and item 8's cutover meet it.

### Q10: Whether this item applies the offered tooling update or only stops

Question description: when `..\llm-shared` is older than the project's
`[tooling] minimum-version`, the inherited table says `brel` "offers the
concrete tooling update, resumes after a successful approved update and
recheck". Decision 37 says setup and upgrade reuse llm-shared's setup process,
and that process is item 6, which comes after this item. The requirement does
not say whether item 5 applies the update or only stops with the command.

#### BBQ for Q10

A delivery van checks its software version before leaving. If it is too old,
the driver can update it at the depot, but the depot's update station is built
next month. Until then, the van can only refuse to leave and print which
update to install. In this picture: the van is a release run, the software
version is the llm-shared checkout's version, "too old" is below
`[tooling] minimum-version`, the update station is item 6's setup and upgrade
process, and printing the update is the stop with the exact command.

#### Options for Q10

- Option A: item 5 stops before any mutation, naming the installed and
  required versions and the exact update to apply. The table's "offers the
  concrete tooling update, resumes after a successful approved update and
  recheck" is labeled as the eventual item 6 behavior.
  - pro: no dependency on an item that is not built yet, and no second
    installer.
  - pro: the release still never mutates with incompatible tooling.
  - con: until item 6, the user applies the update by hand and reruns.
- Option B: item 5 applies the approved update itself, then rechecks and
  resumes.
  - pro: the full table behavior from the first delivery.
  - con: builds a second upgrade path beside item 6's, against decision 37.

#### Recommended option for Q10 (with arguments for this choice)

Option A: the umbrella order puts the upgrade process in item 6, and decision
37 wants one setup and upgrade path; stopping with the exact update keeps the
safety property now and leaves the convenience to its owner.

#### Answer to Q10: option A (with reason why it must be accepted as the answer)

Option A: it respects the item order and decision 37, and no release ever runs
on tooling older than the project declares.

User decision: confirmed: Option A, item 5 stops with the exact update, as
recommended. Recorded on 2026-12-14 during the explanation of the undecided
questions after the round 3 convergence: the table's offer-and-resume is
labeled as item 6 behavior.

### Q11: Which changes during the gate prevent validation

Question description: finalization confirms that HEAD, the managed files and
the tag still identify the prepared release, and "unexpected gate edits to
release files prevent validation". The requirement does not list every
identity element that must hold, nor say what happens with other tracked
changes, untracked files, or unrelated changes already present before the
release under the Q06 opt-in.

#### BBQ for Q11

An inspector seals a shipping container after checking its contents. Before
signing the certificate, they check the seal, the container's number and its
contents. If the dock workers moved crates around elsewhere on the dock
meanwhile, the certificate need not be refused, but the inspector notes it;
crates that were already there before the inspection are not the workers'
doing. In this picture: the container is the release commit on its branch, the
seal is the exact tag, its contents are the managed release files and their
index entries, the certificate is the `[valid]` marker, crates moved elsewhere
are gate changes to other tracked files, and the crates already there are the
unrelated changes kept under the Q06 opt-in.

#### Options for Q11

- Option A: validation requires the original branch with HEAD on the release
  commit, the exact tag object, the managed bytes and their index entries,
  and the executing tooling identity. Any difference there prevents
  validation, including a switch to another branch at the same commit, a
  staged-only edit of a managed file, or an engine edit during llm-shared's
  own release. Other tracked differences relative to the gate's entry are
  reported as a warning and preserved; unrelated changes already present
  under the Q06 opt-in are not attributed to the gate; other untracked files
  are ignored, while untracked executable inputs of the tooling still count
  under the tooling identity (Q05).
  - pro: the release identity is fully checked, while harmless build outputs
    do not fail a release.
  - pro: the user sees every tracked change the gate made.
  - con: a longer list of checks to test.
- Option B: any tracked change during the gate prevents validation.
  - pro: the strictest proof that the gate tested exactly the release commit.
  - con: fails releases whose build regenerates a tracked file.
- Option C: check only HEAD, the tag and the managed working files, and ignore
  everything else silently.
  - pro: no noise.
  - con: a branch switch or a staged-only managed edit could pass, and the
    user is never told that the build changed their tree.

#### Recommended option for Q11 (with arguments for this choice)

Option A (amended after the round 1 review): the release identity covers the
branch, the commit, the tag, the managed bytes and index entries and the
executing tooling, so all of them decide validity, while a warning keeps every
other tracked change by the gate visible. Option B makes benign build behavior
fatal, and Option C lets identity changes through.

#### Answer to Q11: option A (with reason why it must be accepted as the answer)

Option A: it validates exactly the prepared release and its tooling, and adds
the visibility the user needs to notice a gate that edits the tree.

User decision: confirmed: Option A, the release identity decides validity and
other tracked gate changes only warn, as recommended. Recorded on 2026-12-15
during the explanation of the undecided questions after the round 3
convergence: the original branch with HEAD on the release commit, the exact
tag object, the managed bytes and their index entries, and the executing
tooling identity must hold; other tracked changes since the gate's entry are
reported as a warning and preserved; unrelated changes kept under the Q06
option are not attributed to the gate; other untracked files are ignored,
while untracked executable inputs of the tooling still count (Q05).

### Q12: How a snapshot transition handles dirty files and failures

Question description: the next snapshot raises `version.txt` and every source
to the new `X.Y.Z-SNAPSHOT` in one commit, on any branch. The requirement
states its dirty policy and its failure handling for releases only. It does
not say whether a snapshot refuses dirty managed files, whether unrelated
work needs an opt-in, what happens when a source write or the snapshot commit
fails, and what an interruption leaves behind.

#### BBQ for Q12

A sign painter repaints the opening hours on every door of a shop at once. If
the paint runs out halfway, some doors show the new hours and some the old.
The painter can scrape the new paint off the doors already done, or leave the
job half done with a note. Posters taped on the doors by the staff must stay
where they are either way. In this picture: the doors are the version sources
and lock entries, the new hours are the `X.Y.Z-SNAPSHOT` value, the paint
running out is a failed write or commit, scraping off is restoring the owned
changes, the note is the kept evidence that `recover` reads, and the staff's
posters are unrelated user changes.

#### Options for Q12

- Option A: refuse dirty managed paths before mutation; preserve unrelated
  work and staging without an opt-in, since a snapshot creates no tag. If a
  write or the snapshot commit fails, restore the owned source, lock and
  index changes to their baseline. On an interruption or a conflict, keep the
  evidence and name the recovery path, as for a release. A successful snapshot
  commits only the intended changes.
  - pro: sources never stay half raised once the restoration succeeds (an
    incomplete restoration keeps the evidence and reports it), and work in
    progress on a branch is not blocked.
  - con: the snapshot policy differs from the release policy on unrelated
    changes.
- Option B: refuse dirty managed paths, but leave a failed transition partly
  applied for an explicit `recover`.
  - pro: the user can inspect the failed state.
  - con: sources and lock entries stay inconsistent until the recovery runs.
- Option C: as A, but unrelated changes need the same explicit option as a
  release (Q06).
  - pro: one dirty policy for every transition.
  - con: stricter than needed for a commit that creates no tag, and it blocks
    routine snapshots on a working branch.

#### Recommended option for Q12 (with arguments for this choice)

Option A: it applies the release transaction's ownership and restoration rules
to the snapshot, so no source stays half raised once the restoration
succeeds, while unrelated work stays untouched without an opt-in because no
release or tag is at stake.

#### Answer to Q12: option A (with reason why it must be accepted as the answer)

Option A: the snapshot either commits exactly the intended change or puts back
what it wrote, reports an incomplete restoration with its evidence, keeps
evidence on conflict, and never touches unrelated work.

User decision: confirmed: Option A, a snapshot refuses dirty managed paths,
keeps unrelated work without an opt-in and restores what it wrote on failure,
as recommended. Recorded on 2026-12-15 during the explanation of the
undecided questions after the round 3 convergence: unrelated staged and
unstaged work stays as it was and outside the snapshot commit; a failed write
or commit restores the owned source, lock and index changes to their
baseline, and an incomplete restoration keeps the evidence and reports it; an
interruption or a conflict keeps the evidence and names the recovery path;
the Q06 option stays release-only.

### Q13: What the legacy build arguments mean once the tooling is present

Question description: the legacy `t_build.bat` accepts `rel`, `snap`,
`rel_title "..."` and `prj_error`, and `pre` still hands back `PRJ_REL_TITLE`
and `build_must_fail`. The requirement defines `rel` only. It does not say what
`build.bat snap` does when the tooling is present, what a mix such as `rel snap`
means, whether `rel_title` can still set or change a release title now that
the prepared `version.txt` carries it, or what `prj_error` does. The
missing-tooling branch already refuses release and snapshot requests found
among all arguments.

#### BBQ for Q13

A restaurant replaces its paper order slips with tablets. Old slips had boxes
for "take away", "add to tomorrow's menu" and "rename the dish", and a box
the staff used to test the alarm. The new system must decide which boxes still
mean something, which are refused with a pointer to the right screen, and what
to do with a slip that ticks two boxes that contradict each other. In this
picture: the slip is the `build.bat` argument list, "take away" is `rel`, "add
to tomorrow's menu" is `snap`, "rename the dish" is `rel_title`, the alarm test
is `prj_error`, and the right screen is the separate `snapshot` or `uver`
command.

#### Options for Q13

- Option A: `snap` is refused before any mutation, naming the separate
  `snapshot` command and the `uver` alias; `rel` together with `snap` is
  refused as contradictory before any mutation; `rel_title` is refused,
  naming `version.txt` as the only source of the release title, which
  `PRJ_REL_TITLE` then carries; `prj_error` stays a deliberate gate failure
  (`build_must_fail`), useful to rehearse recovery. The missing-tooling branch
  applies the same intent checks.
  - pro: one way to run each transition, and the prepared notes stay
    authoritative.
  - pro: keeps the one legacy word that serves testing.
  - con: users of `build.bat snap` learn a new command.
- Option B: `snap` runs the separate snapshot transition, then the ordinary
  build; `rel_title` overrides the prepared title.
  - pro: legacy commands keep working.
  - con: a snapshot through the build gate mixes two transitions, and a title
    override departs from the prepared notes being authoritative.
- Option C: refuse every legacy word except `rel`, `prj_error` included.
  - pro: the smallest argument surface.
  - con: loses the deliberate failure that rehearses recovery.

#### Recommended option for Q13 (with arguments for this choice)

Option A: the requirement keeps the snapshot a separate transition and the
title in `version.txt`, so `snap` and `rel_title` are refused with the right
pointer, contradictions stop before any mutation, and `prj_error` keeps its
testing role.

#### Answer to Q13: option A (with reason why it must be accepted as the answer)

Option A: every legacy word gets a defined meaning or a refusal that names its
replacement, with no path that bypasses the separate snapshot or the prepared
notes.

User decision: confirmed: Option A amended to keep `b snap`, chosen by the
user after asking whether `b snap` could stay. Recorded on 2026-12-15 during
the explanation of the undecided questions after the round 3 convergence:
`build.bat snap` runs the same snapshot transition as `snapshot` and `uver`
(the Q04, Q08 and Q12 rules included) and ends with the snapshot's own status
without running the gate; the `build.bat` contract gains the documented
element through which `pre` makes it skip the gate; `snap` takes the same
level choice (prompted in a console, required in the non-interactive form,
its spelling left to the design); `snap` together with `rel`, `prj_error` or
project build arguments is refused as contradictory before any mutation;
`rel_title` is refused, naming `version.txt` as the only title source;
`prj_error` stays a deliberate gate failure (`build_must_fail`); the
missing-tooling branch still refuses `snap`. The variant where `b snap` runs
the snapshot and then an ordinary build, as the legacy `t_build.bat` does, was
declined: one exit status would carry two meanings.
