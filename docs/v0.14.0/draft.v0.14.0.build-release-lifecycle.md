# Complete the guarded build release lifecycle

- Type: feature-request
- Test group: whole suite
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Target version: v0.14.0
- Documentation layout: docs/v0.14.0/
- Slug: build-release-lifecycle

## Selected umbrella entry for the build release lifecycle

| Order | Type | Key title | Slug | Status | Requirement | Validation plan |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | Feature-request | Complete the guarded build release lifecycle | `build-release-lifecycle` | pending | - | - |

### Requirement detail inherited for the build release lifecycle

- Type: Feature-request
- Key title: Complete the guarded build release lifecycle
- Slug: `build-release-lifecycle`
- Regroups: pre/post and build contract, main-only release readiness, dirty
  policy, transaction evidence/environment handoff, release annotation/trailer,
  consuming gate, validity, recovery and separate next-snapshot transition.
- Boundary rationale: source/changelog contracts precede one owner of all
  release state; never infer parity from version.txt alone or port cancellation
  that blindly resets HEAD/deletes the newest tag.
- Depends on: `release-project-root`, `version-sources`,
  `git-cliff-provisioning`, `changelog-management`.
- Ownership: release/snapshot state machine, recovery and generic build contract;
  the consumer retains its real gate, setup later installs the integration.
- Acceptance criteria:
  - Preflight main branch, clean/readiness policy, prepared title/notes, sources,
    configuration and absence of both prefixed and legacy tags for the target
    version. Require a target higher than every eligible reachable stable
    release on main; lower maintenance releases require a later, separate
    policy. Preserve the existing no-stable-release behavior.
    Provision generated-mode git-cliff before project writes; other branches
    reject release mutation. Dirty managed files fail; unrelated dirty opt-in
    preserves user worktree/index state.
  - Synchronize release forms/locks and render or validate the complete
    changelog set before a narrowly scoped release commit and annotated
    `vX.Y.Z`. Reuse title/notes/date; record the executing tooling revision.
    Snapshot tags remain untouched and cannot stand in for release tags.
  - `brel` never triggers the application test suite; the gate builds the
    release and re-runs at most the last failed tests, normally none or one
    (user rule, 2026-11-08).
  - Pre failure skips the gate; every gate outcome reaches post with root and
    transaction identity. Only a successful owned gate adds `[valid]`; check
    source/tooling identity with the documented self-release exception, including
    the owned HEAD transition while engine content stays unchanged. Failed
    post fails the release even after a green gate; never push. Replace only
    this transaction's exact unvalidated annotation during finalization; preserve
    the target and existing content, and never overwrite a conflicting/valid tag.
  - Exercise failures before/between writes, rendering, commit, tag creation,
    gate and finalization. Restore only owned baseline state, preserving user
    edits/index, merge/prepare commits and valid releases. Include new/deleted
    archives and file absence; no blanket reset, clean or stash restoration.
  - Recover skipped post/interruption with conflict checks and durable evidence;
    repeat post/recover safely. Never let crel remove an unrelated snapshot tag
    or valid release; report incomplete recovery truthfully.
    Test a marker or valid release that is the newest tag by creation date
    (legacy `init.bat` `crel` deletes it). Count commits through the shared
    selector, never from `git describe` tokens (legacy `update-version.bat`
    reads `SNAPSHOT` as the count), as "Snapshot-tag readers still to migrate"
    records.
  - Serialize same-root/shared-tag mutations across worktrees, allow independent
    projects, escape/clean unique handoffs and keep consumer scratch state local.
  - Keep br equivalent to brel. Ordinary builds do not bump; next snapshot is
    a separate higher-version commit with consistent forms and unchanged tags.
    Preserve notes unless replaced; explicit automation choices never prompt.

## Context and scope of the build release lifecycle

The umbrella absorbs dev_workflow's version and changelog features into
llm-shared, so that `b`, `br` and `brel` work in any repository simply because
`..\llm-shared` sits beside it, with a clear warning when it does not. Items 1
to 4 delivered the explicit project root, the version sources and their
transition, the pinned git-cliff and the changelog domain. No engine command
creates a release yet: `brel` still runs dev_workflow's `t_build.bat` and its
580-line `update-version.bat`.

This item delivers the release and snapshot state machine around the consuming
project's own build gate:

| dev_workflow piece | Role today | Fate in this item |
| --- | --- | --- |
| `update-version.bat` (580 lines) | Snapshot/release state machine: git describe, dirty filter, next-snapshot prompt (fix/minor/major), title and description prompts, release commit, annotated tag | Engine core |
| `t_build.bat` | `:pre-processing` parses `rel`, `snap`, `rel_title...`, `prj_error` and calls update-version; `:post-processing` marks the tag `[valid]` or cancels the release (`reset @~1`, `tag -d`) | Engine `pre` and `post` commands |
| `git/dirty-status-filter.pl`, `git/exempt-files.txt` | Dirty check that ignores release files plus a project `.exempt-files` | Rewritten in Python, Perl dropped |
| `git/update-tag-message.*`, `git/release_reader.awk` | Rewrites a tag message from a file | Its `source "../../src/echos/echos"` does not resolve: port only if still used |

After the rewrite, the engine uses llm-shared's Python and Git, plus git-cliff
only for generated changelogs: no `bash`, `sed`, `awk`, `perl` or `cygpath`.
The Python rewrite was chosen over a straight port of the batch and bash: a
port would leave about 1,100 lines of untested batch outside llm-shared's
`ghog` coverage gate, bugs included. In Python, the snapshot and release state
machine becomes testable against temporary git repositories, and the defects
listed below get fixed instead of copied.

Left to other items:

- the setup skill and helper that install this integration in a consumer's
  `build.bat` and generate `.release.ini`: item 6;
- `/prepare-release` calling the engine, the merge-to-main confirmation and
  the automatic release continuation that invokes `build.bat rel`, and the
  release-notes template showing the trailer: item 7;
- llm-shared's own `build.bat` switch, the shared `senv.doskey` aliases, the
  parity rehearsals against the old scripts and the real `v0.14.0` release:
  item 8.

## Engine commands and aliases of the release lifecycle

The engine's commands are written `<command> <root> ...`, where `<root>` stands
for the target project, not a word to type: the standalone launcher takes it as
`--project-root <path>` or `--project-root-env <variable>`, and the alias
launcher takes it from the current Git worktree. This item adds:

- `pre <root> [build args]` and `post <root> <build status>`, called by the
  consuming `build.bat` around its gate;
- `snapshot <root>`, the next-snapshot transition;
- `recover <root>`, the non-interactive recovery path.

Every command that can prompt (dirty tree, next snapshot, release title) also
takes a non-interactive form that fails with a message instead of asking, so
`/prepare-release` can drive it from its own menus. Propagate the
non-interactive option through dispatch, build, `pre` and `post`; do not
reintroduce a batch `set /p` or a toolchain prompt downstream.

`pre` must hand variables back to the calling `build.bat` (`project_version`,
`project_title`, `build_params`, `build_params_echos`, `build_must_fail`,
`PRJ_REL_TITLE`). A Python process cannot set its parent's environment, so the
engine writes escaped `set` lines to a unique transaction-specific handoff
batch file in the project artifact home (default `.reviews`, configurable).
The launcher calls it; it is deleted only through the confirmed cleanup of
"Temporary files of the release lifecycle".
Titles and the other values survive spaces, quotes, `%`, `!`, `&` and other batch
metacharacters without executing notes or titles as commands. Supported build
arguments keep their order, grouping and values; a list holding `&`, `|`, `<`,
`>`, `^`, `%` or `!`, inside quotes too, or an unpaired or literal quote, is
refused with status 2 before anything is forwarded. A title or an argument list
is refused before any write when the longer of its two encoded forms exceeds
7000 UTF-16 code units (plan decisions Q06 and Q10, 2026-12-22). A failure
produces no partially usable handoff.

Alias semantics are explicit: `b` runs the ordinary consuming build; both
`br` and `brel` run its `rel` lifecycle (the inspected legacy aliases already
agree on that). `gv` reads the current version; `uver` selects the separate
next-snapshot transition. `uverr` routes release intent through the consuming
build gate, rather than leaving a release permanently unvalidated. `crel`
routes to ownership-checked recovery of an active unvalidated transaction;
it must never port the legacy alias that resets/deletes the newest tag,
including an already valid release. No alias is named `uv` or `uvr`: `uv` is
the Python package manager. The aliases dispatch through a shared launcher,
resolve the current directory's Git top-level and pass that root explicitly;
outside a Git worktree they fail.

## Project build.bat contract

The integration surrounds the project's own gate; it never replaces pytest,
npm, Maven or other project build/test commands with an engine-defined gate.
`brel` never triggers the project's application test suite (user rule,
2026-11-08): those tests pass before release preparation starts. The release
gate builds the release and re-runs at most the tests that failed last, a set
expected to hold at most one test, as llm-shared's current dummy/last-failed
pytest gate does.
`%~dp0` identifies the consuming project, which calls its own `senv.bat` before
`pre`. A consumer defaults to `..\llm-shared`, with a validated `LLM_SHARED_DIR`
fallback; an explicitly selected upgrade checkout can select another checkout.
llm-shared's own build uses its own launcher. Compatibility is checked before
release mutation. The illustrative contract below shows the required ordering;
the implementation must preserve parameters and status:

```bat
set "project_root=%~dp0."
call "%~dp0senv.bat"
if errorlevel 1 exit /b 2
set "release_workflow="
for %%i in ("%~dp0..\llm-shared") do (
  if exist "%%~fi\bin\release_workflow.bat" set "LLM_SHARED_DIR=%%~fi"
)
if exist "%LLM_SHARED_DIR%\bin\release_workflow.bat" (
  set "release_workflow=%LLM_SHARED_DIR%\bin\release_workflow.bat"
)
if not defined release_workflow (
  echo WARNING: no ..\llm-shared found: no version or changelog management.
  if /i "%~1"=="rel" ( echo FATAL: brel needs ..\llm-shared & exit /b 2 )
)
if defined release_workflow (
  call "%release_workflow%" pre "%project_root%" %*
  if errorlevel 1 exit /b 2
)
rem ... the project's own build (pytest, npm, mvn); on the rel path, the
rem project's release build and at most its last failed tests ...
rem Capture its exit code immediately as build_status.
if defined release_workflow (
  call "%release_workflow%" post "%project_root%" %build_status%
  if errorlevel 1 exit /b 2
)
exit /b %build_status%
```

Here "missing-tooling branch" means the `if not defined release_workflow`
conditional above, not a Git branch: the llm-shared launcher was not found.
That conditional must recognize release/snapshot requests among all
arguments, not just `%~1`; the shown first-argument check is illustrative only.
Missing tooling permits an ordinary build with one warning and a read-only
version display, but blocks any requested release or snapshot transition.
`pre` failure prevents the gate. Every gate outcome is passed to `post`;
successful gate plus failed postprocessing is still a failed release. Preserve
the original build failure code in diagnostics when recovery also fails.
`pre` and `post` must exchange a transaction identity through the launcher
handoff; `post <root> <status>` consumes only that root's active transaction,
never infers ownership from a matching version or the latest commit subject.

The project `build.bat` derives its root from its own directory, validated as
the worktree root irrespective of the caller's directory, and calls its own
`senv.bat` once before preprocessing to refresh identity. The release engine
itself never calls project or global `senv.bat`.

| Situation | `b` (build) | `brel` / `br` |
| --- | --- | --- |
| `..\llm-shared` present | Full flow | Full flow |
| `..\llm-shared` missing and no valid fallback | Builds, with one warning; the version shown is read from the first word of `version.txt` | Stops before any git change, with a warning naming the missing folder, non-zero exit |
| `..\llm-shared` present but older than the project expects | Builds | Offers the concrete tooling update, resumes after a successful approved update/recheck, otherwise stops before release mutation |
| Pinned git-cliff absent from internal cache | Builds | Generated `br`/`brel` downloads and verifies it automatically before project mutation; curated release builds need none |
| Internal git-cliff unavailable and download/verification fails | Builds | Generated release fails with internal path/version and setup/network diagnostic; curated release builds work |

All release entries in this table still require `main` and the readiness gates.

## Release readiness, lifecycle and recovery

These rules replace the legacy unqualified `reset @~1` cancellation behavior.
Release processing is a local transaction; it never pushes commits or tags.

1. **Preflight before project mutation.** Validate root, configuration, tooling
   compatibility, Git availability, commit/tag identity, the `main` branch,
   absence of an in-progress merge/rebase and competing release transaction,
   a valid `X.Y.Z-SNAPSHOT` token, a nonempty title after `--`, and nonempty
   notes in `version.txt`. Validate every detected source and its expected
   snapshot form, fix rules and changelog inputs. Check that neither `vX.Y.Z`
   nor legacy `X.Y.Z` exists, including valid or unvalidated tags: these spellings
   identify the same release version. Never create a second release of that
   version or replace an existing tag during preparation. Require the target
   version to be higher than every eligible reachable stable release on main.
   Lower maintenance releases require a later, separate policy. With no eligible
   stable release, retain the existing full-relevant-history behavior.
   Generated mode provisions/checks git-cliff and renders candidate output before project writes;
   curated mode checks its existing release section. Check all writable paths
   and report the exact files and version transitions.
2. **Preserve the baseline.** Default release readiness requires a clean tree
   apart from configured non-release artifacts. Retain `.exempt-files` as an
   explicit policy, with no blanket exemption for edited release inputs.
   Dirty managed release files or pre-existing staged changes to them fail
   before mutation; prepare and commit them first. An explicit dirty-policy
   opt-in may allow unrelated user changes, including staged ones, only when
   they can be preserved. Non-interactive mode never prompts or silently
   enables this opt-in. Capture the exact original branch/HEAD, managed-file
   bytes and existence, relevant index state, and tag absence in a durable
   transaction record before the first write. Unrelated changes are never
   staged into a release or discarded.
3. **Prepare the release.** Change only `version.txt`'s version token to
   `X.Y.Z`, synchronize the applicable sources and lock entries, and generate
   the dated release changelog or validate the curated section. Validate the
   resulting versions and output again. Commit only the enumerated release
   paths, including affected changelog archives, as
   `chore(release): set new 'vX.Y.Z'`. Create an annotated `vX.Y.Z`
   tag pointing to that exact commit, using the existing title and notes with
   the release date and tooling trailer. It has no `[valid]` marker yet.
4. **Run the consuming gate.** The project's build/test gate runs against the
   release-form files. No next snapshot is created during this phase. Record
   its actual result; a failed gate cannot yield a valid tag. The gate never
   re-runs the application test suite: it builds the release and re-runs at
   most the tests that failed last (normally none or one), since the suite
   passed before release preparation (user rule, 2026-11-08).
5. **Finalize success.** Only `post` for this transaction and a zero gate
   result may append a standalone `[valid]` line to its annotated tag. Confirm
   HEAD, managed files and the tag still identify the prepared release;
   unexpected gate edits to release files prevent validation. Retain the
   target commit and original annotation content. Finish the transaction
   only once validation is durable; repeated `post` is idempotent.
   Updating this transaction's exact unvalidated annotation to add `[valid]`
   is the sole tag-replacement exception. A changed, unrelated or already
   validated tag cannot be overwritten; observing the already completed owned
   finalization is an idempotent success, not another replacement.
6. **Recover failure.** For a version write, changelog write, commit, tag or
   gate failure, restore transaction-owned files (including every applicable
   lock entry) and index entries to their captured baseline. Remove a tag only
   when this transaction created it and its exact object still matches the
   recorded unvalidated tag. Return the branch to the captured HEAD only
   when it still points to this transaction's release commit. The prepare
   commit remains, so the restored `version.txt` is its original snapshot
   with the exact original title and notes. Preserve unrelated staged,
   unstaged, untracked and ignored user files, earlier commits and every
   previously valid release. No unconditional reset, clean or stash pop.
7. **Handle interruption or conflict.** Keep the transaction record when
   `post` is skipped or recovery/finalization fails. Add a non-interactive
   `recover <root>` path that performs the same ownership checks. If a user,
   concurrent process or gate changed HEAD, the tag, index entries or managed
   bytes since the engine wrote them, stop automatic recovery of conflicting
   state, preserve those changes and the record, and report precise manual
   recovery instructions. Never claim cancellation or success when cleanup
   is incomplete. A successfully validated tag is never deleted by later
   failed builds or recovery. If marker finalization fails after a green
   gate, report an unvalidated release and retain evidence for retry/recovery.

Serialize release mutations within a worktree and prevent races for shared
tag names across linked worktrees using their common Git identity. Different
projects may release concurrently; temporary handoffs and records must be
unique and project-local. Do not write consumer transaction state into the
tooling checkout; its managed git-cliff cache has separate provisioning locks.

The **current-version read** is read-only and returns the version, title and
notes from `version.txt`; missing or malformed files give an actionable error
rather than silently creating `0.1.0-SNAPSHOT`. The **next snapshot** is a
separate transition after a valid release, choosing patch/minor/major or an
explicit higher `X.Y.Z-SNAPSHOT`. It synchronizes sources in the same snapshot
commit, preserves title and notes unless explicitly replaced, and does not
alter the valid tag. Both direct `snapshot` and `uver` support explicit
non-interactive choices; omitted required choices fail without mutation.
Ordinary builds do not unexpectedly bump a version. Read, snapshot, release
and recovery all use the same version-source and project-root contracts.

The version sources reused here, from item 2:

- `brel` (`pre`, release mode) changes the anchor to `X.Y.Z` and maps each
  source to its release form. Python/default npm already have that core;
  snapshot-form sources lose the suffix. Include each changed file in the commit.
- The next-snapshot step after a release raises every source to the chosen
  `X.Y.Z-SNAPSHOT` in its form, in the same commit as `version.txt`.

## Release content taken from version.txt

The release step writes no release notes. By the time it runs, a
`/prepare-release` run has already written them: Step 9 sets the first word to
`X.Y.Z-SNAPSHOT`, Step 10 writes the summary and rewrites the first line to
`X.Y.Z-SNAPSHOT -- <title>` once a title is picked, Step 11 pauses for edits,
and Step 13 commits it in the prepare commit.

The release step then changes only the first word, `X.Y.Z-SNAPSHOT -- <title>`
becoming `X.Y.Z -- <title>`, and reuses the rest: the title goes into the
`## [vX.Y.Z] - <date> - <title>` changelog heading, the body goes under it,
and the whole file, with the date in place of the version, becomes the tag
message. No title prompt appears, since `version.txt` already carries one.
The next-snapshot prompts (fix, minor or major, new title, description) belong
to the next snapshot, after new commits, not to this step. Capture the local
release date once for the transaction and reuse it in the changelog and the
annotation.

As a guard, the release refuses to start when the first line of `version.txt`
has no `--` separator followed by a title, or when no summary follows it,
which is what a `brel` run without `/prepare-release` first would otherwise
tag.

## Recording the tooling version in the tag

A submodule pins the tooling commit; a sibling does not, so the release
records which llm-shared built it. The engine adds one trailer line to the
annotated tag message, after the `version.txt` content and before the
`[valid]` marker that `post` appends:

```text
Release tooling: llm-shared v0.13.0-4-gabc1234
```

The value is the executing llm-shared checkout's
`git -C <llm-shared> describe --tags --long --dirty --always`, captured after
any approved tooling upgrade and before the release transaction. Unlike a
release-range query, this is a diagnostic string, not a parsed commit count
or stable-release selector. Also retain the exact tooling commit in transaction
evidence. Keep the executing tooling unchanged for the run; a change during
the gate prevents validation. For llm-shared's own release, distinguish the
captured preparation commit from the transaction-owned release commit.
That expected HEAD transition and its enumerated release-file changes are
allowed; the engine source and all other tooling content must stay unchanged.
The trailer still identifies the tooling that executed the transaction, and
the release evidence must account for the owned commit transition. An
unrelated HEAD movement or source edit is never covered by this exception.
How the implementation proves that identity remains a design decision.
It goes to the tag message only, never to `version.txt` or `CHANGELOG.md`, so
the release notes stay about the project.

## Main-only release tagging

No tag is offered or created on a feature, umbrella or generic integration
branch. On every other branch than `main`, `br`/`brel` refuse release
mutation; snapshot and ordinary build operations remain available. A direct
user invocation of `brel` on `main` expresses release intent. No flow pushes
commits or tags.

After a confirmed merge to `main`, the workflow of item 7 invokes the
supported project `build.bat rel` in non-interactive form. The engine changes
`version.txt` from `X.Y.Z-SNAPSHOT` to `X.Y.Z`, synchronizes every secondary
source to its release form (Python/default npm already contain `X.Y.Z`),
renders the dated changelog and affected archives or validates curated content,
commits `chore(release): set new 'vX.Y.Z'`, creates annotated `vX.Y.Z`, runs
the consuming gate and only then marks the tag `[valid]`. Recovery retains the
confirmed merge and prepare commit and restores only transaction-owned release
changes. Conflicts retain evidence and report incomplete recovery.

## Snapshot tags and release validity

Recognize stable tags only by the complete `vX.Y.Z` or legacy `X.Y.Z` form.
Recognize `vX.Y.Z-SNAPSHOT` and `X.Y.Z-SNAPSHOT` separately as development
markers, including historical case variants of the suffix. This effort supports
existing snapshot tags; it does not automatically create, move or delete them
on snapshot transitions. New engine tags require `[valid]` to become release
baselines; retain support for historical stable releases without that marker,
while excluding a tag recorded as an active unvalidated transaction. The
distinction between a historical release and a new unvalidated release must
remain available in another clone and when local transaction evidence is
absent. Missing evidence never promotes an unfinished new release into a
historical exception.

Do not split `git describe` output on `-` to find a commit count: the snapshot
suffix is part of the version. Query the chosen ref and its commit distance
explicitly.

Example: after stable `v0.13.0`, commits A and B surround
`v0.14.0-SNAPSHOT`. Preparing `0.14.0` includes A and B from `v0.13.0..HEAD`,
even when HEAD itself has the snapshot tag. Release creates a distinct
`v0.14.0` on `main`; recovery/`crel` may remove only that transaction's
unvalidated stable tag, never the snapshot marker or a previously valid tag.

The readers this item replaces, from the umbrella's "Snapshot-tag readers still
to migrate" (audit of 2026-11-12; item 8 removes the legacy ones afterwards):

| Reader | Snapshot-tag defect |
| --- | --- |
| `tools/dev_workflow/update-version.bat:75`, `:76` and `:143` | Token two of `git describe --long` is taken as the commit count: `v2.3.1-SNAPSHOT-4-g1a2b3c4-dirty` gives `SNAPSHOT`, not `4` |
| `tools/dev_workflow/update-version.bat:501` | The existing-tag check looks for `vX.Y.Z` only, never legacy `X.Y.Z` |
| `tools/dev_workflow/init.bat:102` (`crel`) | Resets and deletes the newest tag by creation date, which can be a marker or a valid release |

my-project gives the concrete shape. It commits on `main`, merges `main` into
`develop` with `--no-ff`, sets `X.Y.Z-SNAPSHOT` in its Maven sources and
`version.txt` (plain `X.Y.Z` in Python metadata and the uv root), then creates
an annotated `vX.Y.Z-SNAPSHOT` tag on the final commit for its integration
build. Commits follow that marker, and an earlier production release and its
tag must stay unchanged. Every switched reader is tested on these histories:

- a stable release, then a snapshot marker, then more commits (the marker below
  HEAD, the my-project shape);
- a snapshot marker on HEAD;
- snapshot markers only, and no tag at all;
- legacy snapshot spellings: unprefixed `X.Y.Z-SNAPSHOT` and other suffix cases.

Each must give a commit count equal to `git rev-list --count` of the range since
the last eligible stable release (or the full history), and no "already
released" result for a marker. Cancellation and recovery keep markers and valid
releases.

## Temporary files of the release lifecycle

With one shared copy of the tooling, consumer scratch files must not be written
inside it: two projects releasing at once would share those files. Today
`update-version.bat` writes `dirty_files.tmp`, `dirty_ignored_files.tmp` and
`run_filter.cmd` into `tools/dev_workflow/git/`, and `t_build.bat` writes
`temp_tag_message.txt` into `tools/dev_workflow/`. The Python engine keeps most
of those steps in memory; the files that remain (the tag message, the `pre`
handoff, the transaction record) go to the project artifact home, following
`rules/artifact_files.md`.

Nothing is deleted without the user's explicit go-ahead. At the end of a
successful release, the engine lists the files it left in the artifact home
(the `pre` handoff, the tag message, the transaction record and its evidence
copies) with their total size, and deletes exactly those only after the user
confirms; declining keeps them. A non-interactive run deletes none of them: it
lists them for a later confirmed cleanup. A failed or interrupted release keeps
its record and evidence for `post` or `recover`, and removing them after a
completed recovery needs the same go-ahead. The engine never deletes the
effort's `a.<slug>.step<x>.tmp.*` and `a.<slug>.tmp.*` files, nor any step
journal or handoff: those are not owned by a release transaction, and the
confirmed cleanup of the temporary ones stays with `/prepare-release` Step 4.
Added at the child-draft review (2026-12-14); for this item it replaces the
umbrella's automatic deletion of the `pre` handoff ("The launcher calls then
deletes it") and of completed evidence.

## Defects to fix rather than port

- `update-version.bat` lines 353 and 361, in `:restore-version`, use
  `%update_version_dir%` while the script defines `update-version_dir`: the
  POM and `package.json` restore calls resolve to `\t_build_maven.bat` and
  `\t_build_npm.bat` and never run.
- Lines 435 and 437 compare `"%git_tag%"==v"%version%"`: the quotes differ on
  each side, so the "already released" guards can never match, and both
  branches test the same condition.
- Every sub-script calls `"%PRJ_DIR%\senv.bat"` again (`t_build`,
  `update-version`, `update-changelog`, both adapters). The engine should never
  call the project `senv.bat`: the project `build.bat` already did.

## Interfaces delivered by items 1 to 4

These come from the approved designs of the completed items, not from the
umbrella; the requirement of this item uses them rather than redefining them.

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
  when its transaction ends (Q07), through the confirmed cleanup above. Public status 3 is new and every build adapter
  must treat it. The tag classifier reads an engine tag by its whole-line
  `Release tooling:` trailer and the standalone `[valid]` line after it (Q01);
  this item writes both.
- Item 3 (`design.v0.14.0.git-cliff-provisioning.md`): generated release `pre`
  provisions git-cliff before its first project write.
- Item 4 (`design.v0.14.0.changelog-management.md`): planning takes the release
  version and the release date this item captured once and returns the exact
  write and delete set; apply takes the held lock and transaction identity and
  returns a restore handle; curated release validation and the rules
  transition reader are read-only. A pending repartition at release fails the
  release preflight with its preview (Q18). Tag annotations are created with
  Git's `--cleanup=verbatim`, so that a later first render finds the notes
  headings that the default cleanup removes today (Q14).

## Decisions inherited for the build release lifecycle

| # | Topic | Decision |
| --- | --- | --- |
| 7 | llm-shared discovery | `%~dp0..\llm-shared` first, a valid `LLM_SHARED_DIR` as fallback; llm-shared itself uses its own launcher. An explicitly selected upgrade checkout must actually execute, without silently reverting to the default sibling |
| 8 | Tooling provenance and updates | Capture the executing revision after any approved upgrade in `Release tooling:`; an alias and preparation stage check/propose latest compatible stable tooling |
| 16 | Project identity | Project senv sets identity before its guard; child calls cannot refresh parents. Engine validates an explicit root, aliases use the current worktree, build uses its own root; stale environment is diagnostic |
| 17 | Environment ownership | Caller/build initializes project senv once if needed; engine never reactivates it; release tooling and git-cliff provisioning need no global senv |
| 23 | Release gate and validity | Only main may release; pre creates release files/commit/unvalidated annotated tag; consuming gate owns success; post adds `[valid]` after identity checks; no push. `brel` never triggers the application test suite: the gate re-runs at most the last failed tests, normally none or one (user rule, 2026-11-08) |
| 24 | Failure recovery | Restore only transaction-owned files, archive set, index, commit and tag with conflict checks; preserve merge/prepare commits, user changes and valid releases |
| 25 | Next snapshot and automation | Separate higher snapshot transition with consistent source forms and no tag change; explicit non-interactive choices, no hidden prompts |
| 26 | Snapshot tags | Development markers, never stable release baselines, release menu choices or recovery targets; share classification across engine, changelog, notes and release-plan readers |
| 32 | Self-release identity and finalization | Allow only the owned preparation-to-release commit transition and enumerated release-file changes; keep engine content unchanged and provenance truthful. Finalization may replace only the exact owned unvalidated annotation to add `[valid]` |
| 33 | Release-version uniqueness and order | Existing `X.Y.Z` and `vX.Y.Z` both reserve the same release version. Target must be higher than every eligible reachable stable release on main; lower maintenance releases require a later, separate policy (Q2 A) |
| 34 | Persistent tag eligibility | New unvalidated releases stay ineligible without a local journal, including in another clone; historical exceptions need distinguishable evidence. Mechanism deferred to design |
| 37 | Platform and runtime scope | Windows x64 only initially for v0.14.0 (Q1 A). Setup/upgrade reuses llm-shared's setup process to prepare or repair its own Python environment and required dependencies; accepted setup/upgrade produces runnable tooling (Q4 A). No consumer Python fallback or mid-release repair |

Confirmed answers on the 2026-10-15 contracts that apply here: Q1 A (Windows
x64 only initially, with a clear diagnostic before project mutation elsewhere),
Q2 A (a target higher than every eligible reachable stable release on main; an
existing `X.Y.Z` or `vX.Y.Z` always prevents another release of that version)
and Q4 A (release operations stop before project mutation when the
authoritative environment cannot be identified or is unusable; no fallback or
runtime repair mid-release; this item enforces that readiness).

## Consumer inputs for the build release lifecycle

- llm-shared: both the engine and a consumer. Its release commit touches only
  `version.txt`, `CHANGELOG.md`, affected archives and version sources, so
  transaction recovery never rolls the engine back. Keep its existing consuming
  build gate; do not misdescribe its current dummy/last-failed pytest gate as
  the full ghog suite. Its own switch is item 8.
- my-project: today only `version.txt` and `pom.xml` follow a `brel`, and
  `check.bat` catches the drift afterwards; the snapshot-marker history above
  is its shape. Its migration stays in its own effort.
- workspace-halo: never had dev_workflow; its release commits say "this
  repository has no brel step" (`7ed242e chore(release): set version 0.0.24`),
  so the `-SNAPSHOT` drop was done by hand. Its `build.bat` gains the `pre` /
  `post` calls around its existing test gate and VSIX packaging, in its own
  effort; it uses the curated changelog mode and the `release-only` npm form.
