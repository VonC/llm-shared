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
The thirteen questions of the specification review, decided by the user on
2026-12-14 and 2026-12-15, are integrated in the sections below; the
[requirement clarifications](#requirement-clarifications-for-the-build-release-lifecycle)
table lists each choice.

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
- `snapshot <root>`, the next-snapshot transition, also reached through the
  `uver` alias and through `build.bat snap` (Q13);
- `recover <root>`, the non-interactive recovery path;
- a separate cleanup action for the engine files in the artifact home, never
  part of a build (Q02); its command name is a design decision.

Every command that can prompt (modified tooling confirmation, next snapshot
level, title and description, cleanup confirmation) also takes a
non-interactive form that fails with a
message instead of asking, so `/prepare-release` can drive it from its own
menus. The non-interactive option propagates through dispatch, build, `pre`
and `post`; no batch `set /p` or toolchain prompt is reintroduced downstream.
The cleanup action's non-interactive form deletes only with an explicit
confirmation option bound to a listing that the caller displayed to the user,
as item 7's menu does.

`pre` hands variables back to the calling `build.bat`: `project_version`,
`project_title`, `build_params`, `build_params_echos`, `build_must_fail` and
`PRJ_REL_TITLE`. A Python process cannot set its parent's environment, so the
engine writes escaped `set` lines to a unique, transaction-specific handoff
batch file in the project artifact home (default `.reviews`, configurable).
The launcher calls it; it is deleted only through the confirmed cleanup of the
[engine files](#release-engine-files-in-the-artifact-home-and-their-confirmed-cleanup).
Titles and the other values survive spaces, quotes, `%`, `!`, `&` and other batch
metacharacters without executing notes or titles as commands. Supported build
arguments keep their order, grouping and values; a list holding `&`, `|`, `<`,
`>`, `^`, `%` or `!`, inside quotes too, or an unpaired or literal quote, is
refused with status 2 before anything is forwarded. A title or an argument list
is refused before any write when the longer of its two encoded forms exceeds
7000 UTF-16 code units (plan decisions Q06 and Q10, 2026-12-22). A failure
produces no partially usable handoff. For `build.bat snap`, the handoff also
tells `build.bat` that `pre` ran the snapshot transition. That indication is
valid for the current invocation only, so a stale one can never let a later
build skip its gate (Q13).

## Alias semantics for build, release, snapshot and recovery

- `b` runs the ordinary consuming build; both `br` and `brel` run its `rel`
  lifecycle, as the inspected legacy aliases already agree.
- `gv` reads the current version; `uver` selects the separate next-snapshot
  transition.
- `b snap` (`build.bat snap`) is a third entry to the same snapshot
  transition, kept for the legacy habit: it runs the transition and ends with
  its status, without the gate or `post` (Q13). Unlike the legacy
  `t_build.bat`, it no longer runs an ordinary build afterwards.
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
last-failed pytest gate does. That rule is a documented contract of the
consuming `build.bat` (Q09): the engine does not inspect the gate command or
its duration. Item 5 verifies the invocation with a representative consuming
gate in its tests; item 6's setup template and item 8's cutover of
llm-shared's own build meet the contract.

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
rem build.bat snap: when pre reports, for this invocation only, that it ran
rem the snapshot transition, exit /b 0 here; the gate and post never run
rem (Q13). How pre reports it is a design decision.
rem ... the project's own build (pytest, npm, mvn); on the rel path, the
rem project's release build and at most its last failed tests ...
rem Capture its exit code immediately as build_status.
call "%release_workflow%" post --project-root "%project_root%" %build_status%
exit /b

:without_tooling
echo WARNING: no ..\llm-shared found: no version or changelog management.
rem Refuse any release or snapshot request (rel, snap, rel_title) found
rem among all the arguments,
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
  gate's own status unless `post` itself fails; for a release, the normalized
  status of the [release status and outcome](#release-status-and-outcome)
  section. A successful gate followed by a failed postprocessing is still a
  failed release. The raw gate status stays in the diagnostics, including
  when recovery also fails.
- A `build.bat snap` request ends right after `pre` with the snapshot
  transition's own status, skipping the gate and `post` (Q13). A failed or
  refused snapshot is a `pre` failure; a successful one exits 0. Ordinary and
  release paths are unchanged, the deliberate gate failure of `prj_error`
  included.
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
| `..\llm-shared` present but older than the project expects | Builds | Stops before release mutation, naming the installed and required versions and the exact update to apply (Q10); offering that update, then resuming after an approved update and recheck, is item 6 behavior |
| Pinned git-cliff absent from the internal cache | Builds | Generated `br`/`brel` downloads and verifies it automatically before project mutation; curated release builds need none |
| Internal git-cliff unavailable and download or verification fails | Builds | Generated release fails with the internal path, version and setup or network diagnostic; curated release builds work |

All release entries in this table still require `main` and the readiness
gates.

### Legacy build arguments once the tooling is present

The legacy `t_build.bat` accepted `rel`, `snap`, `rel_title "..."` and
`prj_error`. With the tooling present, `pre` gives each one a defined meaning
or a refusal that names its replacement (Q13):

- `rel` runs the release lifecycle.
- `snap` runs the snapshot transition, as `snapshot` and `uver` do, and ends
  the build with its status without the gate or `post`. It takes the same
  level choice: prompted in a console, required in the non-interactive form,
  its spelling left to the design. The Q04, Q08 and Q12 rules apply to it.
- `snap` together with `rel`, `prj_error` or the project's own build
  arguments is refused as contradictory before any mutation, since no build
  would run.
- `rel_title` is refused, naming `version.txt` as the only source of the
  release title, which `PRJ_REL_TITLE` then carries.
- `prj_error` stays a deliberate gate failure (`build_must_fail`), useful to
  rehearse the recovery of a red release.

The missing-tooling branch detects release and snapshot intent (`rel`, `snap`,
`rel_title`) anywhere among the arguments and refuses it. The variant where
`snap` runs the snapshot and then an ordinary build, as the legacy
`t_build.bat` does, is not kept: one exit status would carry two meanings.
Item 6 installs this branch in consumers' `build.bat`, and item 8 rehearses the
intentional difference from the legacy behavior; item 7 reads release outcomes
only.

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
   mutation: prepare and commit them first. One explicit unrelated-dirty
   option, the same in the interactive and non-interactive forms, may allow
   unrelated user changes, staged ones included, only when they can be
   preserved (Q06). Without it, the release refuses before mutation, listing
   the unrelated changes and naming the option; no prompt asks for it and
   nothing enables it silently. The option never covers managed release
   files, keeps each unrelated path's index entry and worktree file in their
   own states, and never waives the tooling checks (Q05) or the main-only
   rule. Capture the exact original branch and HEAD, the managed-file bytes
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
   result, may append a standalone `[valid]` line to its annotated tag.
   Validation requires that the release identity still holds (Q11): the
   original branch with HEAD on the release commit, the exact tag object, the
   managed bytes and their index entries, and the executing tooling identity.
   Any difference there prevents validation, including a switch to another
   branch at the same commit, a staged-only edit of a managed file, or an
   engine edit during llm-shared's own release beyond the owned transition of
   decision 32. Other tracked differences since the gate's entry, new edits to
   an already dirty path included, are reported as a warning and preserved;
   unrelated changes kept under the Q06 option are not attributed to the gate;
   other untracked files are ignored, while untracked executable inputs of the
   tooling still count under the tooling identity (Q05). A refused validation
   after a green gate is a failed finalization, handled as step 7 says. Keep
   the target commit and the original annotation content. Finish the
   transaction only once validation is durable; a repeated `post` is
   idempotent. Updating this transaction's exact unvalidated annotation to add
   `[valid]` is the only tag replacement allowed. A changed, unrelated or
   already validated tag cannot be overwritten; observing the already
   completed owned finalization is an idempotent success, not another
   replacement.
6. **Recover failure.** For a version write, changelog write, commit, tag or
   gate failure, restore at once, interactive or not and without a prompt
   (Q01), the transaction-owned files (every applicable lock entry included)
   and index entries to their captured baseline. Remove a tag
   only when this transaction created it and its exact object still matches
   the recorded unvalidated tag. Return the branch to the captured HEAD only
   when it still points to this transaction's release commit. The prepare
   commit remains, so the restored `version.txt` is its original snapshot with
   the exact original title and notes. Preserve unrelated staged, unstaged,
   untracked and ignored user files, earlier commits and every previously
   valid release. No unconditional reset, clean or stash pop. The evidence
   files stay in the artifact home until the user's confirmed cleanup.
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
   evidence and never roll back a valid tag. Each of these unfinished releases
   stays pending, as
   [builds and snapshots while a release is pending](#builds-and-snapshots-while-a-release-is-pending)
   describes.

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

### Release status and outcome

A release build reports a normalized status, independent of the raw gate
status, and a machine-readable outcome that item 7 reads to know which
follow-up is needed, without parsing messages (Q03). The raw gate status stays
in the diagnostics, and ordinary builds keep the gate's own status. Status 3
is reserved for an incomplete restoration and 2 for invalid input, reusing the
public statuses 0 to 3 the engine already ships. With the immediate
restoration of step 6 (Q01), no failed release is held for later.

| Release outcome | State afterwards | Status | Outcome |
| --- | --- | --- | --- |
| `pre` fails before its first write | Unchanged | 1, or 2 for invalid input | not started |
| `pre` fails after a write, restoration complete | Baseline | 1 | restored |
| Red gate, restoration complete | Baseline | 1 | restored |
| `pre` or gate failure, restoration incomplete | Partly restored, evidence kept | 3 | incomplete |
| Green gate, finalization failed or validation refused, exact owned unvalidated tag remains | Release commit and unvalidated tag kept | 1 | unvalidated |
| Green gate, proof incomplete or conflicting (tag missing or replaced, or a stop after the owned valid tag was written but before the completion record) | Evidence kept, no tag rolled back | 1 | unresolved |
| Green gate, finalization complete, or an idempotent finish of the exact owned valid result with recorded green proof | Valid tag | 0 | validated |

A run that stops without reporting an outcome has none: item 7 infers neither
success nor an unvalidated tag from silence. For example, a green gate
followed by a staged-only change to a managed file, with the owned tag
unchanged, refuses `[valid]` (Q11) and reports status 1, `unvalidated`; the
same gate followed by a replaced tag reports status 1, `unresolved`. Both keep
the conflicting state and the evidence, and give the applicable retry or
manual recovery instructions of step 7.

### Builds and snapshots while a release is pending

A release stays pending while it needs finalization, recovery or conflict
resolution: after an interruption or a skipped `post`, after an incomplete
restoration, and after a reported finalization failure that follows a green
gate, such as the `unvalidated` and `unresolved` examples above (Q04, with the
reconciliation the user confirmed after review round 4). Until it is
resolved:

- an ordinary build runs on the current files with one warning naming the
  pending release and the command that finishes it; its handoff and its
  `post` never consume, validate or recover that release, even with inherited
  variables;
- a further release and every snapshot entry (`snapshot`, `uver` and
  `build.bat snap`) are refused before any mutation;
- the confirmed cleanup never lists its record or evidence.

A completed transaction whose files are kept only for the confirmed cleanup
blocks nothing.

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
  replaced, and does not alter the valid tag. Its commit subject is
  `chore(release): prepare for new 'X.Y.Z-SNAPSHOT'`, the short form matching
  the release subject (Q07).
- It starts from two states only (Q08). From a release-form `X.Y.Z`, a
  matching eligible tag (`vX.Y.Z` or `X.Y.Z`, valid or historical) must be
  reachable from the current branch; a missing, unvalidated or ambiguous tag
  refuses the transition. From an existing `X.Y.Z-SNAPSHOT`, it raises that
  snapshot to a higher one, which needs no such tag. The target must be higher
  than the current version and than every eligible stable release reachable
  from HEAD, on `main` or not, and is refused when its `X.Y.Z` is already
  reserved by a tag of either stable spelling. Every start is refused while a
  release is pending (Q04).
- Dirty managed paths (`version.txt`, the version sources and their lock
  entries) refuse the transition before mutation (Q12). Unrelated staged and
  unstaged work needs no option, since no tag is created: it stays as it was
  and outside the snapshot commit, and the Q06 option stays release-only. If a
  write or the commit fails, the owned source, lock and index changes are
  restored to their baseline; an incomplete restoration keeps the evidence
  and is reported with status 3. An interruption or a conflict keeps the
  evidence and names the recovery path, as for a release.
- The `snapshot` command, the `uver` alias and `build.bat snap` run the same
  transition with the same rules (Q13). Each takes the same level choice:
  prompted in a console; in the non-interactive form, an omitted required
  choice fails without mutation.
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
- A consumer release from a modified tooling checkout is refused by default
  (Q05). A modified checkout means any tracked or staged difference from its
  commit, or any untracked file among the tooling's executable inputs, which
  `--dirty` misses. Tracked or staged modifications are accepted only with an
  explicit opt-in (an interactive confirmation, or an explicit option in the
  non-interactive form); the trailer then shows the `-dirty` value and the
  release report says so. Untracked executable inputs are refused even with
  the opt-in, since the trailer cannot represent them. llm-shared's own
  release follows decision 32 instead, and its preflight already requires a
  clean tree.
- The opt-in covers the state at the start only: the executing tooling stays
  unchanged for the run, and any change during it prevents validation.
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

Nothing is deleted without the user's explicit go-ahead, and a consent always
covers exactly the files shown to the user (Q02):

- At the end of a successful interactive release, the engine lists the files
  it left in the artifact home (the `pre` handoff, the tag message, the
  transaction record and its evidence copies) with their total size, and
  deletes exactly those only after the user confirms; declining keeps them.
- A non-interactive release deletes none of them: it lists every file it
  left, by path, with their total size.
- An ordinary build never asks: it prints one line counting the engine files
  waiting for cleanup.
- A separate cleanup action, never part of a build, lists the files of
  finished transactions and ordinary builds with their total size and deletes
  exactly the displayed files on confirmation. A file changed or newly arrived
  since the listing is skipped, and the record and evidence of a pending
  release are never listed. A caller that showed that listing to the user and
  obtained the go-ahead itself, as item 7's menu does, can pass an explicit
  confirmation option bound to that listing.
- The counting line and the listing of a non-interactive release are a
  diagnostic inventory, not a cleanup offer: consent is asked only by an
  interactive release or the separate cleanup action.
- A failed release restores the owned state at once (Q01) and keeps its
  record and evidence; an interrupted or otherwise unfinished release keeps
  them for `post` or `recover`. Removing them once the release is resolved
  needs the same go-ahead.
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

1. Add the `pre`, `post`, `snapshot` and `recover` commands and the separate
   cleanup action to the engine, each with a non-interactive form that fails
   instead of prompting, and propagate that choice through dispatch, the
   build, `pre` and `post`.
2. Write the escaped, transaction-specific `pre` handoff batch file in the
   project artifact home, safe against batch metacharacters and never partially
   usable, carrying the build variables, the transaction identity and, for
   `build.bat snap`, the snapshot indication valid for that invocation only.
3. Define and document the consuming `build.bat` contract: root from `%~dp0`,
   one project `senv.bat` call, sibling discovery with the validated fallback,
   the missing-tooling branch over all arguments, the `build.bat snap` return
   after `pre` that skips the gate and `post`, the legacy argument rules,
   every gate status passed to `post`, the original failure kept in
   diagnostics, and the last-failed gate rule verified on a representative
   consuming gate.
4. Implement the main-only preflight: branch, merge or rebase state, competing
   transactions, `version.txt` token, title and notes, sources, fix rules,
   changelog inputs, both tag spellings, version order above every eligible
   reachable stable release, git-cliff provisioning in generated mode, curated
   validation, writable paths, the dirty policy with `.exempt-files` and the
   single explicit unrelated-dirty option, the modified-tooling policy with
   its opt-in for tracked or staged edits, and the stop that names the exact
   tooling update when the checkout is older than the project expects.
5. Record the durable transaction baseline, then prepare the release: version
   token and sources, release changelog or curated check, the narrowly scoped
   `chore(release): set new 'vX.Y.Z'` commit and the unvalidated annotated
   `vX.Y.Z` tag with the reused title, notes, date and `Release tooling:`
   trailer, created with Git's `--cleanup=verbatim`.
6. Finalize only this transaction's successful gate by appending `[valid]` to
   its exact unvalidated annotation after the release identity checks (branch,
   HEAD, tag object, managed bytes and index entries, executing tooling), the
   self-release exception included, idempotently, with a warning for any other
   tracked change the gate made.
7. Recover only transaction-owned state at once after any failure point, keep
   the record on interruption or conflict, provide `recover <root>` with the
   same ownership checks, and report incomplete recovery truthfully.
8. Serialize same-root and shared-tag mutations across linked worktrees while
   independent projects release concurrently, with no consumer state in the
   tooling checkout.
9. Implement the read-only current-version read and the separate next-snapshot
   transition, reached through `snapshot`, `uver` and `build.bat snap`, with
   explicit non-interactive choices, its two starting states, the short commit
   subject, the dirty-path refusal and the restoration of owned changes on
   failure.
10. Classify stable tags, snapshot markers, historical releases and new
    unvalidated releases persistently, count commits through the shared
    selector and test every switched reader on the snapshot histories.
11. Route the `b`, `b snap`, `br`, `brel`, `gv`, `uver`, `uverr` and `crel`
    alias semantics through the shared alias launcher, outside a Git worktree
    failing.
12. List the engine's own leftover files with their total size and delete
    exactly those only after the user's confirmation, at the end of an
    interactive release or through the separate cleanup action, whose
    confirmation option is bound to the displayed listing; print the counting
    line on ordinary builds; a non-interactive run and a failed release delete
    none of them, the evidence of a pending release is never listed, and
    effort files, journals and handoffs are never touched.
13. Fix the legacy defects instead of porting them, and never call a project
    or global `senv.bat` from the engine.
14. Record the first owned gate result durably before finalization or any
    deferred recovery, reject a conflicting repeat, and finish only a
    recorded green result of the exact owned transaction.
15. Refuse, before any write, release notes whose verbatim content would make
    the prepared annotation read as anything but unvalidated.
16. Report the normalized release status and the machine-readable outcome of
    every release, keeping the raw gate status in the diagnostics.
17. Keep every unfinished release pending: warn on ordinary builds, refuse
    further releases and every snapshot entry, and keep its evidence out of
    the cleanup listing.

## Acceptance criteria for the build release lifecycle

- Preflight the `main` branch, the clean and readiness policy, the prepared
  title and notes, the sources, the configuration and the absence of both
  prefixed and legacy tags for the target version. Require a target higher
  than every eligible reachable stable release on `main`; lower maintenance
  releases require a later, separate policy. Preserve the existing
  no-stable-release behavior. Provision generated-mode git-cliff before
  project writes; other branches reject release mutation. Dirty managed files
  fail. Without the single explicit unrelated-dirty option, unrelated changes
  refuse the release with their listing and the option's name; with it, the
  user's worktree and index states are preserved separately, in both modes.
  A modified tooling checkout is refused unless opted in for tracked or staged
  edits, which records `-dirty`; untracked executable tooling inputs are
  always refused. A tooling checkout older than the project expects stops
  before mutation, naming the exact update.
- Synchronize the release forms and locks, and render or validate the
  complete changelog set before a narrowly scoped release commit and an
  annotated `vX.Y.Z`. Reuse the title, notes and date; record the executing
  tooling revision. Snapshot tags remain untouched and cannot stand in for
  release tags.
- `brel` never triggers the application test suite; the gate builds the
  release and re-runs at most the last failed tests, normally none or one
  (user rule, 2026-11-08). The rule is verified as a documented `build.bat`
  contract on a representative consuming gate.
- A `pre` failure skips the gate; every gate outcome reaches `post` with the
  root and transaction identity. Only a successful owned gate adds `[valid]`;
  check the source and tooling identity with the documented self-release
  exception, including the owned HEAD transition while the engine content
  stays unchanged. A failed `post` fails the release even after a green gate;
  never push. Replace only this transaction's exact unvalidated annotation
  during finalization; preserve the target and existing content, and never
  overwrite a conflicting or valid tag. Validation is refused after a branch
  switch at the same commit, a staged-only managed edit, a changed tag object
  or a tooling change during the run; another tracked change by the gate is
  reported as a warning and preserved, an unrelated change kept under the
  dirty option is not attributed to the gate, and an untracked build output
  is ignored.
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
  unchanged tags, under the subject
  `chore(release): prepare for new 'X.Y.Z-SNAPSHOT'`. Preserve the notes
  unless replaced; explicit automation choices never prompt.
- Start a snapshot from a release form with a matching eligible reachable tag
  or from a lower snapshot; refuse a missing, unvalidated or ambiguous tag, a
  target that is not higher than every eligible reachable release, and a
  target reserved by either stable spelling. Refuse dirty managed paths
  before mutation; keep unrelated staged and unstaged work out of the commit
  without an option; restore owned changes when a write or the commit fails,
  reporting an incomplete restoration with status 3; keep the evidence after
  an interruption or a conflict. `snapshot`, `uver` and `build.bat snap`
  behave the same.
- `build.bat snap` ends after `pre` with the snapshot's status and runs
  neither the gate nor `post`; a stale snapshot indication never lets a later
  build skip its gate. `snap` with `rel`, `prj_error` or build arguments and
  any `rel_title` are refused before mutation; `prj_error` still fails the
  gate deliberately; without tooling, `rel`, `snap` and `rel_title` are
  detected anywhere among the arguments and refused.
- Report every release outcome with its normalized status and
  machine-readable outcome (not started, restored, incomplete, unvalidated,
  unresolved, validated), the raw gate status in the diagnostics. Exercise
  two normal returns of `post` after a green gate: an unchanged owned tag
  with a managed index mismatch (status 1, `unvalidated`) and a replaced tag
  (status 1, `unresolved`).
- While a release is pending, including after both of those returns, an
  ordinary build warns and leaves it untouched, a further release and every
  snapshot entry are refused, and the cleanup never lists its evidence; a
  completed transaction kept only for cleanup blocks nothing.
- Delete no engine file without the user's explicit go-ahead: after a
  successful release, list the engine's leftover files with their total size
  and delete exactly those on confirmation only; a non-interactive run lists
  them and deletes nothing; a failed or interrupted release keeps its record
  and evidence for `post` or `recover`. An ordinary build prints the counting
  line and never asks. The separate cleanup action deletes exactly the
  displayed files, skips a file changed or added since the listing, and
  accepts a caller's confirmation only for a listing that caller displayed.
  Never delete the effort's temporary files, step journals or handoffs.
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

## Requirement clarifications for the build release lifecycle

The user decided Q01 to Q10 on 2026-12-14 and Q11 to Q13 on 2026-12-15, after
explanations that followed the round 3 convergence. Review round 4 checked
those decisions and found one gap in the Q04 record, which the user resolved
with a reconciliation; round 5 checked it and converged. Twelve choices are
the recommended option; Q13 is Option A amended to keep `b snap`. The question
blocks, with their full options, arguments and dated decision records, are
kept in the commit `docs(feature): record pre-consolidation questions`.

| Question | Decision and reason | Integrated in | Rejected alternatives |
| --- | --- | --- | --- |
| Q01 | Every failure, a `pre` failure after its first write or a red gate, restores the owned state at once, interactive or not (the inherited umbrella step 6); the evidence files still wait for the confirmed cleanup. No failed release reserves a version or blocks the next one once restored | Release transaction step 6; Release status and outcome; Release engine files | Asking before rolling back a red gate (B: the kept tag reserves the version and blocks the next release); never recovering inside `pre` or `post` (C: partial writes left on `main`) |
| Q02 | An ordinary build prints a counting line and never asks; a non-interactive release lists its files by path; an interactive release or a separate cleanup action deletes exactly the displayed files on confirmation, skipping changed or new files and never listing a pending release's evidence; item 7 passes a confirmation bound to a listing it showed | Release lifecycle commands; Release engine files and their confirmed cleanup | Asking after every build (noisy); dropping ordinary-build handoffs without a go-ahead (against the confirmed rule) |
| Q03 | A release reports a normalized status (0 validated, 1 failure without incomplete restoration, 2 invalid input, 3 incomplete restoration) and a machine-readable outcome; the raw gate status stays in the diagnostics and ordinary builds keep it. Item 7 acts on the outcome without parsing messages | Release status and outcome; Consuming build.bat contract | One status 2 for every `pre` or `post` failure (outcomes indistinguishable); the raw gate status (a green gate with a failed finalization would exit 0) |
| Q04 | Ordinary builds run with a warning while a release is pending and never touch it; further releases and every snapshot entry are refused. Reconciled after round 4: every unfinished release is pending, including after a finalization failure that follows a green gate, and its evidence stays out of the cleanup | Builds and snapshots while a release is pending; Release transaction step 7 | Refusing every build (blocks investigation); allowing everything with a warning (a snapshot commit defeats the recovery's ownership checks); reading the Q01 A note as an exemption for green-gate finalization failures (rejected in the reconciliation) |
| Q05 | A modified tooling checkout is refused unless explicitly opted in for tracked or staged edits, which records `-dirty`; untracked executable inputs are always refused; the opt-in covers the starting state only | Release tooling trailer | Refusing every modification (blocks a maintainer testing a tooling fix); accepting with a warning (unverifiable provenance, untracked inputs invisible) |
| Q06 | One explicit unrelated-dirty option, the same in both modes; without it the release refuses, listing the changes and naming the option; it never covers managed files and never waives the tooling or main-only checks | Release transaction step 2 | An interactive prompt plus an option (two ways to consent, a prompt inside `pre`) |
| Q07 | Short subjects: `chore(release): set new 'vX.Y.Z'` and `chore(release): prepare for new 'X.Y.Z-SNAPSHOT'`, following umbrella step 3 with no computed suffix | Current version read and next snapshot transition; Release mutation only on main | The legacy subjects with a previous-release suffix; the short subject with the previous release in the body |
| Q08 | A snapshot starts from a release form with a matching eligible reachable tag, or raises a lower snapshot; the target is above every eligible reachable release and not reserved by either stable spelling; every start is refused while a release is pending | Current version read and next snapshot transition | Only from a valid release (no way to widen a snapshot's scope); from any state (hides an unvalidated release) |
| Q09 | The last-failed gate rule is a documented `build.bat` contract: item 5 verifies it on a representative consuming gate, item 6's template and item 8's cutover meet it; the engine does not inspect the gate | Consuming build.bat contract; acceptance criteria | Engine heuristics on the gate command or its duration (unreliable) |
| Q10 | When the tooling checkout is older than the project expects, item 5 stops before mutation, naming the installed and required versions and the exact update; offer and resume are item 6 behavior | Consuming build.bat contract table; gap item 4 | Applying the update in item 5 (a second upgrade path against decision 37) |
| Q11 | Validation requires the original branch with HEAD on the release commit, the exact tag object, the managed bytes and index entries, and the executing tooling; other tracked gate changes warn and stay; Q06 changes are not attributed to the gate; untracked files are ignored except the tooling's executable inputs | Release transaction step 5; Release status and outcome | Any tracked change fails validation (a regenerated tracked file fails every release); checking only HEAD, the tag and working files (branch switches and staged-only edits pass silently) |
| Q12 | A snapshot refuses dirty managed paths, keeps unrelated work without an option and outside its commit, restores what it wrote when a write or the commit fails, reports an incomplete restoration with its evidence, and keeps the evidence after an interruption or a conflict | Current version read and next snapshot transition | Leaving a failed snapshot half applied for `recover` (mixed versions); requiring the Q06 option (blocks routine snapshots on a working branch) |
| Q13 | Option A amended by the user to keep `b snap`: `build.bat snap` runs the same snapshot transition as `snapshot` and `uver` and ends with its status, without the gate or `post`; `snap` with `rel`, `prj_error` or build arguments and any `rel_title` are refused; `prj_error` stays a deliberate gate failure | Legacy build arguments once the tooling is present; Consuming build.bat contract; Alias semantics; Release lifecycle commands | Option A as written (`snap` refused, naming `snapshot` and `uver`); Option B (`snap` running the snapshot then an ordinary build, as the legacy `t_build.bat` does, so one status carries two meanings; `rel_title` overriding the prepared title); Option C (refusing `prj_error`, which rehearses recovery) |
