# Design v0.14.0: guarded build release lifecycle

Reference feature request:
[feature-request.v0.14.0.build-release-lifecycle.md](feature-request.v0.14.0.build-release-lifecycle.md).

## Context for the build-release-lifecycle design

Items 1 to 4 of the sibling release tooling umbrella gave the release engine a
validated project root, a strict `.release.ini` reader, managed writes, an
operation lock that can be retained across a build, the version transition with
lifecycle ownership, the stable and snapshot tag classifier with its range
selector, a pinned git-cliff and the changelog planning and apply functions.
No engine command creates a release commit, a release tag or a snapshot
commit: releases still run through dev_workflow's `t_build.bat` and
`update-version.bat`, which reset the newest commit and delete the newest tag
when a release build fails.

Item 5 adds the release lifecycle. The requirement settles the behavior through
its 13 clarifications and leaves five things to design: the name of the
cleanup action, how `pre` tells `build.bat` that it ran the snapshot for
`build.bat snap`, the spelling of the snapshot level in the non-interactive
form, how the self-release identity is proven (umbrella decision 32), and the
mechanism of persistent tag eligibility (umbrella decision 34). This design
chooses them, together with the transaction record, the handoff file, the Git
writes of the release commit and tag, the checked restoration, the carrier of
the machine-readable outcome that item 7 reads, and the foundation changes the
lifecycle needs.

The words of the requirement keep their meaning. A reference to one of the
requirement's 13 decisions is written "requirement Q05"; a bare "Q05" is a
question of this design. A few more words recur here:

- A transaction is one release or one snapshot transition, from the record
  written before its first project write until it is finished. Its
  transaction id names it in every file it leaves.
- The transaction record is the durable JSON file that holds the baseline, the
  planned release state, the gate result, the state of the transaction and its
  outcome.
- The owned state is what a transaction wrote: the managed files (version
  sources, lock entries, the changelog set), their index entries, the branch
  position of the release or snapshot commit, and the release tag.
- The baseline is the captured value of each owned element before the first
  write: bytes or absence, index entry, branch commit, tag absence.
- The gate is the consuming project's own build and test commands between `pre`
  and `post`; the gate result is the status that `post` receives.
- Finalization appends the standalone `[valid]` line to the release tag.
- A pending transaction still needs finalization, recovery or conflict
  resolution; a finished one is validated, restored or, for a snapshot,
  committed.
- The handoff is the batch file of `set` lines that `pre` writes and its
  launcher calls in the scope of `build.bat`.
- The build owner is the command processor that runs `build.bat` and starts
  both `pre` and `post`; the gate token is a random value the handoff gives
  that build only, of which the record keeps a digest. Together they bind a
  gate result to the build that ran the gate.
- An intent is the exact value of a visible write (a commit, index entries, a
  tag object, a ref move), recorded durably before the write, then marked
  applied once the write succeeded.
- The engine files are the files the lifecycle leaves in the artifact home:
  handoffs, transaction records, tag messages and the evidence directories its
  transactions own.

## Scope and ownership of the v0.14.0 build-release-lifecycle design

The v0.14.0 outcomes of item 5 are:

1. `pre` and `post` around the consuming gate turn the prepared
   `X.Y.Z-SNAPSHOT` into an annotated `vX.Y.Z` on `main`, marked `[valid]`
   only after an owned green gate, and report a normalized status and a
   machine-readable outcome.
2. Every failure restores only the owned state, at once and with conflict
   checks; an interruption or a conflict keeps a durable record and a `recover`
   path, and no report claims what did not happen.
3. The next snapshot is a separate transition reached through `snapshot`,
   `uver` and `build.bat snap`.
4. Ordinary builds keep working with or without the tooling, never bump a
   version and never touch a pending release.
5. The engine files stay in the project's artifact home and are deleted only
   with the user's go-ahead.

Everything else is either supporting design context for those outcomes or
explicitly deferred.

### Delivered by item 5 in v0.14.0

- The `pre`, `post`, `snapshot`, `recover`, `cleanup` and `status` handlers,
  their operation tokens and options, their output and status contract, and
  the `build` route of the alias launcher.
- A `tools/release_workflow/lifecycle/` package: the transaction record and its
  states, the release preflight, the dirty and tooling policies, the release
  preparation, the Git writes, the gate result and finalization, the checked
  restoration, the snapshot transition, the handoff writer and the engine-file
  inventory.
- The handoff call after `pre` in `bin/release_workflow.bat`, the `build` route
  of `bin/release_alias.bat`, and the alias fragment `bin/release.doskey` for
  `b`, `br`, `brel`, `gv`, `uver`, `uverr` and `crel`.
- The consuming `build.bat` contract, documented in a new reference page
  `wiki/reference/build-release-lifecycle.md`, with the alias page updated, and
  verified on a representative consuming gate.
- The comparison behind `[tooling] minimum-version`, which today fails closed.
- The foundation extensions listed in
  [Foundation changes required by the build release lifecycle](#foundation-changes-required-by-the-build-release-lifecycle).

### Left to later items or later versions

- Installing this integration in a consumer's `build.bat`, generating
  `.release.ini`, offering and applying a tooling update, and bringing the
  aliases to consumers that do not load llm-shared's alias files: item 6.
- `/prepare-release` calling the engine, the merge-to-main confirmation, the
  automatic `build.bat rel` continuation, the menus that show the cleanup
  listing and pass `--accept`, and the release-notes template showing the
  trailer: item 7.
- llm-shared's own `build.bat` switch, adding `bin/release.doskey` to
  `senv.doskey`, removing the dev_workflow scripts and the parity rehearsals
  against them, and the real `v0.14.0` release: item 8.
- Signed release tags, lower maintenance releases below the newest stable
  release on `main`, and platforms other than Windows x64.

## Confirmed codebase and tool facts for the build release lifecycle

| Existing code or data | Observed behavior | Design implication |
| --- | --- | --- |
| `tools/release_workflow/cli.py:67-73` | `SHIPPED_HANDLERS` holds `version`, `versions`, `changelog` and `fixes`; a `Handler` declares a token validator and the options it takes; only `changelog` takes `--accept` | The lifecycle handlers join the table; `cleanup` also takes `--accept` |
| `tools/release_workflow/cli.py:118-125` | `parse_intermixed_args` parses every token; an unknown `--option` is a parser error, status 2 | `pre` needs its own reading of the project's build arguments, passed through unchanged |
| `tools/release_workflow/invocation.py:125-132` | The `-batch` entry kinds refuse `%`, `^`, `!` and `"` in every argument | Build arguments through the launcher never carry those characters; titles and notes come from `version.txt` or a UTF-8 payload, never from batch arguments |
| `tools/release_workflow/invocation.py:193` | Non-interactive mode is the explicit option or a stdin that is not a console | The handoff carries the selected mode to `post` |
| `tools/release_workflow/results.py:40-55`, `bin/release_workflow.bat` | Public statuses are 0 to 3; any other value becomes 1 with the raw value in a diagnostic | The release statuses reuse 0 to 3; an ordinary build's gate status above 3 reaches the caller as 1 once it passes through `post` |
| `tools/release_workflow/inputs.py:138-154` | `confirm(question)` asks on stderr and defaults to no | The modified-tooling opt-in, the cleanup offer and the abandoned-lock removal use it |
| `tools/release_workflow/operation_lock.py:111-241` | One lock record per artifact home, a kernel mutex named from the root's file identity; `retain(handoff)` returns a `RetainedOwnership` holding a secret; `acquire` refuses a retained owner; `transfer` binds a new process | `pre` retains the lock for its transaction, the record keeps the capability, `post` and `recover` transfer it; while it is retained, `versions set` and `changelog` stop |
| `tools/release_workflow/managed_transition.py:257-324` | A lifecycle apply keeps its evidence `complete` and returns an in-process `RestoreHandle` holding the call, the evidence and the written list; `restore` writes the originals back without comparing the current bytes with the written ones | `post` runs in another process and cannot use the handle; the lifecycle needs a restoration rebuilt from persisted evidence, with a conflict check before each write |
| `tools/release_workflow/managed_transition.py:450-460` | `check_leftover` stops every standalone writer on lifecycle evidence of another owner, complete or not | The kept evidence of a finished transaction would block every later writer and release; the check needs to know which transactions are finished |
| `tools/release_workflow/managed_evidence.py:58-78` | A manifest records the owner, target, state, creation time and, per file, its path, original SHA-256, existence, copy name and action; no digest of the new bytes | The transaction record keeps the planned release digest of every owned path |
| `tools/release_workflow/version_transition.py:156-166` | `set_versions` with `LifecycleOwnership` verifies the held lock and labels its evidence with the transaction id | The release and snapshot transactions call it as designed by item 2 |
| `tools/release_workflow/changelog/transition.py:469-523` | `plan_release_changelog(version, release_date)`, `apply_release_changelog(plan, lifecycle)`, `validate_curated_release` and `release_rules` exist; a release plan never prompts | The release calls them as designed by item 4 |
| `tools/release_workflow/tags.py:140-163` | No `Release tooling:` line: historical; a trailer as last nonblank line: unvalidated; followed only by `[valid]`: validated; anything else: ambiguous | Persistent eligibility is carried by the annotation itself; a prepared annotation is unvalidated in every clone |
| `tools/release_workflow/tags.py:361-376` | `check_release_version` refuses a version that any stable tag names in either spelling, and one not above every eligible release reachable from `main` | The release preflight calls it |
| `tools/release_workflow/git.py:82` | Tag records read `%(contents)`, the whole message, a signature block included | A signed release tag would end with its signature after `[valid]` and classify as ambiguous; release tags are written unsigned |
| `tools/release_workflow/git.py:345-556` | Observations only: tag records, tips, counts, status of given paths, commit graph, metadata with the common Git directory; no commit, tag, ref or index write | The Git writes of this item are new adapter operations |
| `tools/release_workflow/git_environment.py` | The user's Git configuration is kept; `GIT_EDITOR=false`, `LC_ALL=C` and routing variables are fixed | `commit.gpgsign` and the identity of the user apply to the release commit; no editor can open |
| `tools/release_workflow/configuration.py:79-89` | `[tooling] minimum-version` parses, then fails every command: the comparison is unavailable | Item 5 supplies the comparison the requirement's Q10 needs |
| `bin/release_workflow.bat` | Ends with `endlocal & exit /b`; nothing it sets reaches its caller | The handoff is called by the launcher after its own `endlocal` |
| `bin/changelog.doskey` | `uc` and `uvf` call `release_alias.bat changelog` | The release aliases follow the same fragment shape |
| `.gitattributes`, `git config` | `uv.lock` has the `uv-lock-public` clean filter; `commit.gpgsign` is true in the user scope with `gpg.format ssh`; no `tag.gpgsign`; the 14 release tags are unsigned annotations | Release blobs are hashed through Git with their path attributes; the release commit follows the user's signing configuration |
| `tools/dev_workflow/update-version.bat:476-510` | `git reset`, `git add` of four fixed files, `git commit -m "chore(release): set new 'vX.Y.Z' from previous release '<tag>'"`, then `git tag -a -F -` with the first line rewritten to `YYYY-MM-DD -- <title>` | The release keeps that tag message shape; the subject drops its suffix (requirement Q07); the unrelated index is no longer reset |
| `tools/dev_workflow/t_build.bat:117-246` | `[valid]` is appended after an empty line with `git tag -a -f`; a red build runs `git reset @~1` and `git tag -d` when the version tag points at HEAD | Finalization and recovery are rewritten with ownership checks |
| `tools/dev_workflow/git/dirty-status-filter.pl`, `exempt-files.txt` | `CHANGELOG.md`, `pom.xml`, `version.txt` and `package.json` are always exempt; each `.exempt-files` line is a regular expression matched at the end of a status line; a dirty tree prompts | The standard exemptions go; `.exempt-files` keeps its reading without covering managed paths; the prompt becomes the requirement Q06 option |
| llm-shared `build.bat` | Seeds pytest's last-failed cache with one forced failure of `tests/test_dummy.py`, runs `pytest --last-failed --lfnf=none --no-cov`, maps status 5 to 0, and has no `setlocal` | The representative consuming gate; the contract adds `setlocal` so no handoff variable outlives a build |
| Git worktrees | Git normally refuses to check out a branch already checked out in another linked worktree, and a forced checkout bypasses that (this repository has two worktrees holding `main`); tags and branches are shared by all linked worktrees; `update-ref <ref> <new> <old>` moves a ref only when it still holds `<old>`, and an empty `<old>` requires the ref to be absent | Releases never rely on `main` being checked out once: the repository mutex of the common Git directory and compare-and-swap ref writes give the serialization guarantees |
| `tools/release_workflow/windows_process.py` | `transition_mutex(name)` and `current_identity()` exist | A repository-scoped mutex reuses them |
| `wiki/reference/changelog-management.md`, `wiki/reference/aliases-and-launchers.md` | Item 4 documented its commands and aliases there | Item 5 adds its page and its aliases the same way |

These facts describe current code and data, not changes already made for this
topic.

## Current release flow before the build release lifecycle

```text
build.bat rel                          (brel, br)
  senv.bat                             project identity
  t_build.bat :pre-processing rel      calls senv.bat again
    update-version.bat rel             describe split, Perl dirty filter, prompts
      sed version.txt, adapters        pom.xml, package.json
      update-changelog.sh              bash, sed, awk, perl, git-cliff 2.7.0
      git reset; git add; git commit   whole index reset
      git tag -a vX.Y.Z                no trailer, scratch files in the tooling
  pytest gate
  t_build.bat :post-processing <status>
    green: git tag -a -f vX.Y.Z        [valid] appended
    red:   git reset @~1; git tag -d   whatever HEAD and the tag hold
```

## Target flow of the release lifecycle commands

A release keeps the two-phase shape around the consuming gate, with a durable
transaction record between them:

```text
build.bat rel                          (brel, br, uverr; item 7 adds --non-interactive --invocation <id>)
  build.bat  setlocal; root from %~dp0; project senv.bat once
  launcher   call .\release_workflow.bat pre --project-root <root> rel ...
  pre        read words, options and build arguments          (bad token: 2)
  pre        release preflight on main, read-only             (refusal: 2, not started)
  pre        provision git-cliff in generated mode; plan versions and changelog
  pre        prepare artifacts; take the operation lock; read and plan again
  pre        write the transaction record: baseline, plan, invocation   state preparing
  pre        version writes, changelog writes                 lifecycle evidence
  pre        intent, then release commit; branch moved by compare-and-swap
  pre        intent, then owned index entries under Git's index lock
  pre        intent, then annotated vX.Y.Z, unvalidated; ref created by compare-and-swap
  pre        gate entry, build owner, token digest, lock capability   state awaiting-gate
  pre        retain the lock; write the handoff; print its path
  launcher   call the handoff in the scope of build.bat; check it completed
  build.bat  the project's gate; build_status captured at once
  launcher   call .\release_workflow.bat post --project-root <root> <build_status>
  post       same build owner and gate token, or refused
  post       transfer the lock; record the first gate result durably
  post       green: identity checks; intent; [valid] by compare-and-swap   validated, 0
  post       red: checked restoration                     restored, 1 or incomplete, 3
  post       outcome line; cleanup offer when interactive; release or retain the lock
  build.bat  exit /b with post's status
```

A `pre` failure after its first write restores at once and returns 1, or 3
when the restoration is incomplete; the gate and `post` never run.

An ordinary build reads only, writes its handoff and leaves every pending
release alone:

```text
build.bat [args]                       (b)
  pre    words and build arguments; version read; pending warning; counting line
  pre    handoff: project_version, build_params, ..., release_transaction empty
  gate   the project's build and tests
  post   no transaction: the gate's own status
```

A snapshot is one transaction without a gate:

```text
snapshot [level] | uver [level] | build.bat snap [level]
  preflight   no pending release, starting state, target, dirty managed paths
  lock, record, version writes, optional title and notes, snapshot commit
  finished: committed, 0; a failure restores at once, 1 or 3
  build.bat snap: the handoff sets release_snapshot_done=1; build.bat exits 0
```

## Command surface of the release lifecycle

### Commands, operation tokens and options of the lifecycle

| Command | Tokens | Options | Asks in a console | Alias |
| --- | --- | --- | --- | --- |
| `pre` | the legacy words `rel`, `snap` (with an optional level), `rel_title...` and `prj_error`, then the project's build arguments | `--non-interactive`, `--allow-unrelated-dirty`, `--allow-modified-tooling`, `--invocation <id>`, `--admission-file <path>`, the payload options | modified-tooling confirmation; snapshot level, title and notes for `snap`; cleanup offer is never asked by `pre` | through `build.bat` |
| `post` | `<build status>`, an integer | `--non-interactive`, `--transaction <id>` | cleanup offer after a validated release | through `build.bat` |
| `snapshot` | `[patch\|minor\|major\|X.Y.Z-SNAPSHOT]` | `--non-interactive`, `--invocation <id>`, `--admission-file <path>`, the payload options | level; title and notes | `uver` |
| `recover` | none | `--non-interactive` | only the removal of an abandoned lock | `crel` |
| `cleanup` | none | `--non-interactive`, `--listing <handle>`, `--accept`, `--discard` | the deletion of the listed files | none |
| `status` | none | `--invocation <id>` | nothing | none |

The payload options are item 1's `--input-file`, `--input-file-env` and
`--input-stdin`. `--allow-unrelated-dirty` is the single unrelated-dirty option
of requirement Q06, the same in both modes. `--allow-modified-tooling` is the
non-interactive opt-in of requirement Q05; in a console, `pre` asks instead and the option
answers the question in advance. `--invocation <id>` is a caller's own
identifier, 8 to 64 lowercase letters, digits or hyphens, recorded in the
transaction it starts. `--listing <handle>` names a caller's cleanup listing in
the same spelling. An uppercase letter in either is refused with status 2. Every other handler refuses the new options before any read, as the
dispatcher already refuses `--accept` outside `changelog`.

Every prompt has a non-interactive form that fails with a message instead of
asking: a missing level fails, a missing opt-in fails, and nothing is deleted.
The selected mode reaches `post` through the handoff, so no batch `set /p` and
no hidden prompt exists downstream.

### How pre reads its words and the build arguments

`pre` reads its tokens in order. `rel`, `snap`, a token starting with
`rel_title` and `prj_error` are the legacy words; a level token directly after
`snap` belongs to it; an engine option is read as such wherever it sits; every
other token is a build argument, kept in its position and spelling and
returned in `build_params`. A build argument that looks like an option is
therefore a build argument, never a parser error; the dispatcher gains this
pass-through for `pre` only. The batch-character rule of the `-batch` entry
kinds still applies to every token.

| Tokens | Meaning in pre |
| --- | --- |
| none, or only build arguments | Ordinary build |
| `rel` | Release lifecycle |
| `rel` and build arguments | Release lifecycle; the arguments reach the gate |
| `prj_error` | `build_must_fail=fail`: the gate fails deliberately, in an ordinary or a release build |
| `snap`, `snap minor`, `snap 0.16.0-SNAPSHOT` | Snapshot transition; the gate and `post` are skipped |
| `snap` with `rel`, `prj_error` or a build argument | Refused before any mutation as contradictory, status 2 |
| `rel_title...` | Refused, status 2, naming `version.txt` as the only source of the release title |
| `rel` twice, `snap` twice | Refused, status 2 |

### Output and statuses of the lifecycle commands

The engine's stdout carries data only and stderr every message, as item 1
defined. `pre` prints the handoff path as its only stdout line, which its
launcher consumes. `post`, `recover` and `snapshot` end with one outcome
message on stderr, such as
`release outcome: validated v0.15.0 (status 0, gate status 0)`, followed by the
retry or recovery command when one applies. `status` prints its JSON report on
stdout and `cleanup` its listing.

A release reports the normalized status of the requirement's table, never the
raw gate status, which stays in the diagnostics:

| Release outcome | Status | Outcome |
| --- | --- | --- |
| `pre` refuses before its first write | 2 for invalid input or a failed preflight, 1 for lock contention or an execution failure | not started |
| `pre` fails after a write, restoration complete | 1 | restored |
| Red gate, restoration complete | 1 | restored |
| `pre` or gate failure, restoration incomplete or stopped by a conflict | 3 | incomplete |
| Green gate, finalization failed or validation refused, exact owned unvalidated tag remains | 1 | unvalidated |
| Green gate, proof incomplete or conflicting | 1 | unresolved |
| Green gate, finalization complete, or idempotent finish of the owned valid result | 0 | validated |

A snapshot reports 0 when committed, 1 when restored, 3 when incomplete and 2
when refused. The status of an ordinary build depends on what the caller
observes:

| Ordinary build | Status `build.bat` returns |
| --- | --- |
| Tooling present, gate status 0 to 3, `post` succeeds | The gate's status |
| Tooling present, gate status above 3 or negative, such as the value of an interrupted child | 1, the raw value in the diagnostics |
| Tooling present, gate status 0, `post` fails | 1 |
| Tooling present, gate failed and `post` fails | The gate's status mapped as above, both causes reported |
| Tooling present, gate failed and the launcher cannot run `post` at all | The gate's status mapped as above, from the launcher, with the launcher failure reported |
| Tooling missing | The gate's own status, unmapped, since no launcher runs |

The design never promises an unchanged gate status where the launcher maps it.
For an ordinary build, the saved gate status takes precedence over a failure of
`post` or of its launcher: a gate that returned 2, followed by a `post` that
fails with 1, still ends the build with 2, both causes reported. `post` applies
this rule to its own failures; when the engine cannot start or stops before it
reports, `bin/release_workflow.bat`, which received `build_status` as its
argument and sees an empty `release_transaction`, exits with that status mapped
the same way, or 1 when the gate status was 0. The mapping is the same as
Q19's, so no raw status passes through and `build.bat` keeps its plain
`exit /b` after `post`. A release `post` keeps the normalized release status of
the table above.

### The status command and the outcome item 7 reads

The machine-readable outcome lives in the transaction record, and the
read-only `status` command reports it for one invocation. Item 7 generates a
fresh invocation identifier for every attempt, at least 16 random lowercase
hexadecimal digits, and first runs `status --invocation <id>`. Only a definite
collision, a `found` answer, makes it discard the identifier and draw another.
An `uncertain` answer stops the attempt: item 7 reports the uncertainty and
the root's pending state instead of drawing again, since every fresh
identifier would get the same answer while the unreadable state remains.

Item 7 then passes the identifier through
`build.bat rel --non-interactive --invocation <id> --admission-file <path>`.
The admission file is a caller-owned `a.*` path in the artifact home that does
not exist yet, chosen with the caller's own randomness; `pre` reads both as
engine options, never as build arguments. `pre` refuses with status 2 an
identifier any record of the root already holds, checks that again under the
operation lock just before it writes the record, and records it only when a
transaction starts. Right after the record is written, `pre` creates the
admission file exclusively and writes the transaction id into it: that file is
the caller's proof of admission. A refusal before the first write, a lock
contention or a collision lost under the lock leaves no admission file. The
engine never lists, reads back or deletes an admission file; its caller removes
it. Two transactions therefore never share an identifier, and a refused
attempt never reuses one that an earlier success recorded. Identifiers and
cleanup handles are lowercase letters, digits and hyphens only, so no two
spellings differ by case alone on Windows.

Afterwards item 7 attributes an outcome only when its admission file holds a
transaction id and `status --invocation <id>` answers `found` for that same
transaction. When two callers both saw `none` for one identifier and raced,
the loser has no admission file: it discards the identifier and never treats
the winner's transaction, which `status` may report as `found`, as its own.
`status --invocation <id>` answers exactly one of:

- `found`, when exactly one readable record holds that identifier, with the
  transaction's state and outcome: a finished state gives the outcome
  directly; a pending one is pending, whatever the build's status said, and
  the report names the command that finishes or recovers it; other pending
  work, an unreadable record or orphan evidence elsewhere in the root never
  turns a unique readable match into `uncertain`: they show in
  `pending_in_root`;
- `uncertain`, when no readable record holds the identifier but the root holds
  any of the pending work without a readable record that
  [Pending, finished and what blocks](#pending-finished-and-what-blocks)
  lists, such as an unreadable record, orphan evidence, a transaction handoff
  without its record or a retained lock without a readable record: the
  identifier may be in what cannot be read, so nothing is ruled
  out and nothing is a success (Q09); two readable records holding it, which
  the engine never writes, give `uncertain` too;
- `none`, when no record holds the identifier and nothing unreadable remains:
  no proof matches it, which happens when `pre` refused before its first
  write or a confirmed cleanup later removed the finished record. `none` never
  reports success and never claims, by itself, that nothing is pending.

Every answer also carries `pending_in_root`, the root's own pending check, so
a caller never infers the absence of pending work from a missing match. Item 7
stops on `uncertain` and on a `pending_in_root` it cannot attribute, reads the
outcome before it offers the cleanup, never consumes an outcome of an
identifier it did not generate for this attempt or of a transaction its
admission file does not name, and treats `none` after a build status of 0 as
missing proof, not as a validation. Another invocation's
transaction can never answer for this one, so two concurrent invocations each
read their own outcome, and a run that stopped without writing its outcome
leaves a pending state: silence proves nothing. Without `--invocation`,
`status` reports the root's latest transaction for a person. The report is one
JSON object:

```text
{"answer": "found", "invocation": "7f3a9c2e5b1d4e60", "transaction":
 "20261216T101502-8f3c2a91d04e7b65", "kind": "release", "version": "0.15.0",
 "tag": "v0.15.0", "state": "validated", "outcome": "validated", "status": 0,
 "gate_status": 0, "pending": false, "pending_in_root": false, "next": null,
 "recorded": "2026-12-16T10:17:44+01:00"}
```

It never shows the lock capability, the gate token or any digest. No outcome
file is written outside the transaction, so a refused preflight still creates
nothing, as item 1 requires.

### Aliases and the build route of the alias launcher

`bin/release.doskey` defines the aliases on the shared alias launcher, which
resolves the current directory's Git top level and fails outside a worktree:

```text
b="%LLM_SHARED_DIR%\bin\release_alias.bat" build $*
br="%LLM_SHARED_DIR%\bin\release_alias.bat" build rel $*
brel="%LLM_SHARED_DIR%\bin\release_alias.bat" build rel $*
uverr="%LLM_SHARED_DIR%\bin\release_alias.bat" build rel $*
gv="%LLM_SHARED_DIR%\bin\release_alias.bat" version
uver="%LLM_SHARED_DIR%\bin\release_alias.bat" snapshot $*
crel="%LLM_SHARED_DIR%\bin\release_alias.bat" recover
```

`b snap` is `build snap`, so it reaches the snapshot through `build.bat` as the
requirement asks. No alias is named `uv` or `uvr`.

The `build` route keeps item 1's split: the Python dispatcher validates, a
shell adapter runs the build. The engine's `build` handler discovers and
validates the worktree root, checks that `<root>\build.bat` exists and returns
the root as data; the alias launcher then calls `<root>\build.bat` with the
remaining words in the caller's console. The gate's output stays live and
`build.bat`'s status reaches the caller as `build.bat` returned it. The build
owner is the dedicated command processor that `build.bat` itself starts, as
the contract below requires, for an aliased build and a direct call alike.
`uverr` thus routes release intent through the consuming gate, and `crel`
reaches the ownership-checked recovery instead of the legacy reset of the
newest tag.

The aliases need a working launcher. The missing-tooling branch lives in the
consuming `build.bat` and is reached by calling `build.bat` directly; an alias
whose launcher is absent fails, and the tests exercise the fallback through
the representative consuming build file, not through an alias.

## Consuming build.bat contract around the project gate

### Ordering, root and environment of the consuming build

The contract, documented in `wiki/reference/build-release-lifecycle.md`,
keeps the requirement's illustrative order and adds two rules:

1. The build runs in its own dedicated command processor, the build-scoped
   owner: `build.bat` starts a synchronous, non-interactive child `cmd` on
   itself with its arguments transported unchanged, and returns that child's
   exit status at once. The parent sets a one-use entry marker naming the
   project root, and the child clears it on entry, so a nested `build.bat`
   started by the gate, for this project or another one, never inherits the
   exemption and starts its own owner. A direct call typed at a prompt and an
   aliased build behave alike: the owner ends with the build, whether it
   finishes, fails at `pre` or at its handoff, or is interrupted, and the
   interactive prompt that started it stays usable. The exact batch idiom is
   the plan's; the native acceptance checks verify the actual Windows
   interruption behavior.
2. `setlocal` first in the owner, so the handoff variables never outlive the
   build, an interrupted build included; no stale transaction id, token or
   snapshot indication can reach a later `post` or build, and the prompt never
   holds them.
3. `project_root` from `%~dp0`, then the project `senv.bat`, called once.
4. llm-shared located as umbrella decision 7 says: an explicitly selected
   upgrade checkout (its selection is item 6's), then `..\llm-shared`, then a
   validated `LLM_SHARED_DIR`. llm-shared's own `build.bat` is the exception
   that decision names: it uses its own `bin\release_workflow.bat`, never a
   sibling or `LLM_SHARED_DIR`. The same selected launcher runs both `pre` and
   `post`.
5. `pre` through item 1's relative-call form (`pushd` to the launcher's
   directory, `call .\release_workflow.bat`, `popd`, the status kept), with
   `--project-root "%project_root%"` and all of `%*`.
6. A non-zero `pre` status ends the build with that status; the gate never
   runs. A handoff that the launcher cannot call completely is a non-zero
   status too, even after a successful `pre`, so the gate never starts with
   missing or stale variables.
7. `release_snapshot_done` equal to `1` ends the build with status 0; the gate
   and `post` never run.
8. The project's gate, honoring `build_must_fail` by making its status non-zero
   after it runs; its status is captured at once into `build_status`.
9. `post` with `build_status`, then `exit /b` with `post`'s status. For an
   ordinary build, that status already gives the saved gate status precedence
   over a failure of `post` or of its launcher, as the ordinary-build status
   table states; `build.bat` adds no branch of its own.

The engine never calls a project or global `senv.bat`, and it never inspects
the gate. The last-failed rule is a documented contract of the consuming
`build.bat` (requirement Q09): the release gate builds the release and re-runs at most the
tests that failed last, normally none or one, never the application test
suite.

### The handoff batch file written by pre

Every `pre` that succeeds writes one handoff,
`<home>\a.release-handoff.<id>.bat`, where `<home>` is the project's artifact
home and `<id>` the transaction id, or a fresh invocation id for an ordinary
build. It assigns every variable it owns, empty when it does not apply, so no
inherited value survives a `pre`:

| Variable | Ordinary build | Release | `build.bat snap` |
| --- | --- | --- | --- |
| `project_version` | current token | `X.Y.Z` | the new snapshot |
| `project_title` | current title | release title | current or replaced title |
| `build_params` | build arguments, each quoted | same | empty |
| `build_params_echos` | same, `"` shown as `‟` | same | empty |
| `build_must_fail` | `fail` for `prj_error`, else empty | same | empty |
| `PRJ_REL_TITLE` | empty | release title | empty |
| `release_transaction` | empty | transaction id | empty |
| `release_gate_token` | empty | random token of this build | empty |
| `release_snapshot_done` | empty | empty | `1` |
| `release_non_interactive` | `1` or empty | same | same |
| `release_handoff_id` | the handoff's id, assigned last | same | same |

The file is written under a temporary name in the artifact home and renamed
only when complete, so a failure never leaves a usable handoff, and `pre`
prints its path only after the rename. Each value is encoded so that neither
the caller's delayed expansion nor `%`, `!`, `^`, `&`, quotes or line breaks can
change it or execute part of it; `build_params` keeps each argument's quoting.
The exact encoding is the implementation plan's, proven by the transport
checks that item 1's design left to this item.

`bin/release_workflow.bat` calls the handoff for a successful `pre` only, in
its caller's scope after its own `endlocal`, then checks that
`release_handoff_id` holds the id it expected; otherwise it returns 1, so the
build stops before its gate. A handoff that fails after a committed snapshot
is reported as a handoff failure with the snapshot named as committed, never as
rolled back. How the launcher reads the path from the engine's stdout while
stderr stays live is an implementation choice under four constraints: the
engine's status survives, human output is never buffered, no value is parsed
twice by `cmd`, and the command processor that runs `build.bat` stays the
recorded build owner.

`post` reads `release_transaction`, `release_gate_token` and
`release_non_interactive` from its environment, which the handoff assigned for
this build. An empty `release_transaction` makes `post` an ordinary build's
`post`, which never consumes, validates or recovers a release. The record keeps
only the token's SHA-256, never the token. The token keeps a surviving console
from submitting a result after an interrupted build, since `setlocal` ends it;
the build owner keeps another window from submitting one, as
[Binding the gate result to its build](#binding-the-gate-result-to-its-build)
describes. Neither protects against a person who reads the handoff file on
purpose: the lock coordinates cooperating commands, not hostile local users.

### The missing-tooling branch and the legacy arguments

When no launcher is found, `build.bat` prints one warning naming the missing
folder, refuses with a non-zero status every `rel`, `snap` or `rel_title...`
token found anywhere among its arguments before any Git change, shows the
version as the first word of `version.txt`, then runs the ordinary build and
exits with its status. Item 6 installs this branch; item 5 documents it and
proves it on the representative consuming build.

With the tooling present, `pre` applies the legacy word rules of
[How pre reads its words and the build arguments](#how-pre-reads-its-words-and-the-build-arguments).
The legacy variant where `snap` ran the snapshot and then an ordinary build is
not kept: one exit status would carry two meanings.

### The representative consuming gate of the tests

The tests and the native acceptance checks use a consuming `build.bat` built
on llm-shared's current gate: one forced failure of a dummy test seeds the
last-failed cache, then `pytest --last-failed --lfnf=none --no-cov` runs with
status 5 counted as success. It follows the ordering above. Item 6's template
and item 8's cutover of llm-shared's own `build.bat` meet the same contract.

## Release transactions and their durable record

### Transaction identity, files and states

A transaction id is the local start time and 16 random hexadecimal digits,
such as `20261216T101502-8f3c2a91d04e7b65`: unique per project and not
derived from a version or a commit. A transaction owns these engine files in
the artifact home:

| File | Written by | Purpose |
| --- | --- | --- |
| `a.release-transaction.<id>/record.json` | `pre` or `snapshot`, before the first project write | Baseline, plan, states, gate result, outcome, lock capability |
| `a.release-transaction.<id>/tag-message.txt` | release `pre`, before the tag | The exact annotation, for audit and manual recovery |
| `a.release-handoff.<id>.bat` | `pre` | The variables of this build |
| `a.version-transition.<timestamp>-<pid>` | item 2's transition | Version evidence whose manifest names `<id>` as owner |
| `a.changelog-transition.<timestamp>-<pid>` | item 4's transition | Changelog evidence whose manifest names `<id>` as owner |

An evidence directory's name never carries the transaction id: it holds the
creation time and process id, and only its `manifest.json` names the owning
transaction. Every join of evidence to a transaction reads that manifest owner
and the project root.

The record moves through these states, each written durably before the step it
announces:

| State | Meaning | Pending |
| --- | --- | --- |
| `preparing` | Baseline captured; owned writes may have started | Yes |
| `awaiting-gate` | Release commit and unvalidated tag in place; lock retained | Yes |
| `restoring` | A restoration has started | Yes |
| `restoration-incomplete` | Some owned element is not back, or a conflict stopped the restoration | Yes |
| `finalizing` | Green result recorded; the finalized tag object is written and named | Yes |
| `unvalidated` | Green result recorded; validation refused or failed; the exact unvalidated tag remains | Yes |
| `unresolved` | Green result recorded; the tag is missing or replaced | Yes |
| `restored` | Every owned element is back at its baseline | No |
| `validated` | The owned `[valid]` tag is in place; the completion record | No |
| `committed` | A snapshot commit is in place | No |

The gate result, once recorded, never changes. Each state change appends an
entry with its local time and offset to the record's history.

### What the record captures before the first write

- The record's schema version and the tooling describe string that wrote it.
- The transaction id, kind (release or snapshot), project root, artifact home,
  local start time and the caller's invocation identifier, when one was given.
- The original branch name and the captured HEAD commit, and the absence of the
  release tag in both spellings.
- For every owned path, from the locked plans of both domains: its baseline
  (existence, SHA-256 of the working bytes, index entry as mode and blob or
  absence) and its planned release state (existence, SHA-256 of the planned
  bytes, index entry once the commit is built).
- The release version, tag name, release date and the digest of the release
  title and notes read from `version.txt`.
- The tooling fingerprint described in
  [Tooling identity, modified tooling and the minimum version](#tooling-identity-modified-tooling-and-the-minimum-version).
- For `--allow-unrelated-dirty`, every unrelated path kept, with its status,
  index entry and working digest.

Later states add the evidence directories by domain, the intents and their
applied marks, the gate-entry snapshot of tracked differences, the build owner
and the gate token's digest, the lock capability, the gate result with its raw
status and time, and the outcome with its normalized status.

The record is written through item 1's managed-write boundary, by atomic
replacement after a flushed temporary file, so a reader sees either the
previous complete record or the new one. A record that cannot be decoded
strictly is unverifiable, never absent. A record whose schema version this
tooling does not know, written by a newer tooling, is never interpreted:
`post` and `recover` refuse it with status 2 and no mutation, naming the
schema and the tooling that wrote it.

### Intents before every visible write

Every write that another process could observe is recorded as an intent
before it happens, and its result is recorded durably after it:

| Visible write | Intent recorded first |
| --- | --- |
| Start of a domain's transition, version then changelog | The domain marked started in the record before items 2 and 4 create its evidence |
| Version and changelog files | The domain's evidence, written by items 2 and 4 before their first file, owned by the transaction id |
| Branch move to the release or snapshot commit | The commit object id, already written to the object store, and the expected previous commit |
| Owned index entries | Every path's intended entry and its expected baseline entry |
| Release tag creation | The tag object id, already written to the object store |
| Finalization | The finalized tag object id and the expected unvalidated one |
| Each restoration step | The element and the value it restores |

Each intent is in one of four durable states, recorded in this order: a
planned write is unattempted; immediately before the write is issued, its
intent becomes possibly applied, durably, so a stop after the write is
published can never leave it unattempted; after the write, its result makes it
applied or proved failed. The table is authoritative for the restoration,
which reads each element's current value against its intent state:

| Intent state | How it is recorded | Element holds the intended value | Element holds its baseline | Element holds a third value |
| --- | --- | --- | --- | --- |
| Unattempted | Planned in the record; never marked possibly applied | Someone else wrote the engine's value: conflict before any restoration, status 3 | Nothing to restore | Never written by the engine: left alone and reported |
| Possibly applied | Durably marked before the write was issued; no result recorded | Restored, except a tag creation, which stays as a conflict (see below) | Nothing to restore | Conflict before any restoration: status 3, evidence kept |
| Proved failed | The refusal by Git or the file system recorded after the write | Someone else wrote the engine's value: conflict before any restoration, status 3 | Nothing to restore | Never written by the engine: left alone and reported |
| Applied | Success recorded after the write | Restored | Already restored | Conflict before any restoration: status 3, evidence kept |

The restoration never writes an element whose intent is unattempted or proved
failed. When such an element holds the engine's own intended value, which
nobody but the engine should have produced, the restoration stops before any
change with status 3, since it cannot tell who wrote it.

A third value after a possibly applied write is never read as "not written":
the write may have succeeded and someone may have built on it, for example a
branch move to the release commit that succeeded just before a stop, followed
by the user's new commit on top. Rolling files and index back under that newer
HEAD and reporting a restoration would be false, so the restoration stops
first. A failure becomes proved only once its record is durable; a stop
between Git's refusal and that record leaves the intent possibly applied, and
the conservative rule applies. The rule covers the files and index entries
too: a file whose domain evidence was `writing` when the run stopped is
possibly applied, and a third value there is a conflict.

The tag gets one more rule. Requirement step 6 removes a tag only when this
transaction created it and its exact object still matches. A possibly applied
tag creation whose ref now holds the transaction's exact tag object does not
prove that this transaction created the ref: a competing writer could have
published the same object, followed by a stop before the engine's own refusal
became durable. That ambiguous tag stays intact and is reported as a conflict,
status 3, with the manual step to delete it once the person knows it is the
engine's; the next `recover` then finds it absent. The branch has no such
ambiguity, since requirement step 6 returns it whenever it still points at the
transaction's release commit. The definitely rejected case stays harmless and
distinct: a tag creation whose refusal was recorded, because someone else had
created a different tag of the same name, is proved failed, and that tag is
left alone without blocking the restoration of the rest.

### Lock ownership across the pre, post and recover processes

The lock passes between processes through these transitions, each covered by
the record:

1. `pre` acquires the lock as a process owner.
2. Before retaining, `pre` writes the capability it is about to publish into
   the record, then retains the lock with that capability; item 1's `retain`
   gains the option of a capability its caller supplies. A stop between the
   two leaves a record naming a capability the lock does not hold, while the
   lock still names the dead `pre` process with no retained handoff, which
   item 1's acquisition already recovers. A stop after both leaves a matching
   retained lock.
3. `post`, a retry or `recover` transfers the retained lock with the record's
   capability, or acquires it when its owner process is dead and nothing
   retains it, and reads the record again under the lock.
4. When the run ends in a finished state, it releases the lock. When it ends
   pending (`unvalidated`, `unresolved` or `restoration-incomplete`), it saves
   a fresh capability in the record and retains the lock again before exiting.
5. A run that stops while it holds the lock as a process leaves a dead owner
   with no retained handoff; the next `post`, retry or `recover` acquires it as
   step 3 says. Standalone writers could acquire it too, which is why every
   writer also checks for pending records on admission.

### Pending, finished and what blocks

A transaction is pending while its record is in a pending state. An
unverifiable record, lifecycle evidence whose owner has no record, a retained
lock whose handoff names no readable record, a transaction handoff without a
readable record of its id, a handoff whose assignments cannot be decoded, and
a transaction directory holding files without its record are treated as
pending too, with a diagnostic naming each file, because nothing proves them
finished.
Since the confirmed cleanup removes a record last, a finished owner always
keeps its record while any of its other files remains, so evidence without a
record never comes from an interrupted cleanup: only from a hand-removed or
lost record.

While a release or snapshot of the root is pending:

- an ordinary build runs on the current files with one warning naming the
  pending transaction and the command that finishes or recovers it;
- a further release and every snapshot entry are refused before any mutation,
  status 2;
- the four standalone writers, `versions set`, `changelog`, `fixes init` and
  `fixes convert`, stop on admission, after acquiring the lock, when a pending
  record exists, and also on the retained lock or on the pending transaction's
  evidence, as items 2 and 4 already stop; the retained-lock stop is item 1's
  existing check, while the admission check is new code in each of the four;
- `cleanup` never lists its files.

A finished transaction blocks nothing. Its kept evidence is not residue for
the standalone writers: `check_leftover` asks the lifecycle which owners are
finished and leaves their evidence in place without a stop, since only the
confirmed cleanup may delete it.

## Release preflight on main

### Checks of the release preflight and their order

The preflight writes nothing in the project. Outside it, two writes are
possible. The conditional tooling tag fetch of
[Tooling identity, modified tooling and the minimum version](#tooling-identity-modified-tooling-and-the-minimum-version),
the engine's only Git remote operation, adds refs to the tooling repository as
that section allows. Item 3's git-cliff provisioning in check 9 may download
and verify the pinned binary into the internal cache, under item 3's own locks;
it is no Git operation. Each refusal names what stopped, where and the way
out, with status 2, and leaves every project file as it was:

1. Tokens and options, then the root, `.release.ini` and the tooling minimum,
   compared against the tags already present, without a fetch.
2. Git: `main` is the current branch, HEAD is attached, and no merge, rebase,
   cherry-pick, revert or bisect is in progress.
3. No pending transaction of this root, no unverifiable record and no foreign
   lifecycle evidence.
4. `version.txt`: an `X.Y.Z-SNAPSHOT` token, a nonempty title after the `--` separator and
   nonempty notes; the notes pass the verbatim check below, built at this
   point with a representative trailer of the same form, since the actual
   trailer is captured only with the tooling fingerprint at check 6, after any
   fetch attempt. Once it is captured, the check runs again on the actual
   annotations.
5. The target `X.Y.Z`: reserved by no tag in either spelling, valid or not, and
   higher than every eligible stable release reachable from `main`, through
   item 2's `check_release_version`; with no eligible stable release, the
   full-history behavior stays.
6. The tooling identity and the modified-tooling policy (requirement Q05).
7. The dirty policy (requirement Q06).
8. The version plan: every detected source and lock entry, each in its
   expected snapshot form, through item 2's planning.
9. The changelog: in generated mode, the fix rules through `release_rules`,
   git-cliff provisioned and checked (item 3), and the release plan rendered
   with the captured date (item 4); a pending repartition fails with its
   preview (item 4's Q18). In curated mode, `validate_curated_release`.
10. The author, committer and tagger identities resolve from the user's
    configuration, signing or not. When the configuration signs commits, a
    read-only check finds the signing program and the configured key: for SSH
    signing the key is held by the agent, for OpenPGP the secret key is listed
    and its agent runs. Nothing is signed and no object is written. The check
    is an early refusal of the common cases, not a proof: an OpenPGP key whose
    passphrase is not cached can still need a passphrase entry when signing,
    which the commit write handles as described below. When no scope of the
    effective configuration (system, global, repository or worktree) sets
    commit signing, no signing check runs and no agent is needed: the release
    proceeds with an unsigned commit, as `git commit` would, and only the
    identity resolution applies. When the configuration asks for signed tags (`tag.gpgSign` or `tag.forceSignAnnotated`), the
    release is refused, since v0.14.0 writes release tags unsigned; the refusal
    names the setting. This refusal concerns the release only, the one
    transition that writes a tag; a snapshot shares the identity and
    commit-signing checks and ignores the tag settings.
11. Every planned path authorized for writing, and the artifact home ready to be prepared.

When check 1 finds the tooling version unknown or below the minimum, it does
not stop at once. First come the refusals that read no tag, no tooling
fingerprint, no domain declaration and nothing remote: checks 2, 3 and 4 and
the whole of check 10, the identities, the commit-signing readiness and the
tag-signing refusal. A refusal there stops the release without any fetch. Only
when they pass does the single fetch attempt run, then check 1's comparison
runs again. Checks 5 to 9 and 11 always come after it: they read tags, the
tooling fingerprint or domain declarations that the engine does not trust below
the minimum, and check 9 may download git-cliff. A version still unknown or
below then stops the release. The tag-signing refusal applies whether commit
signing is on or off.

On success, `pre` lists on stderr the files it will write and each version
transition. Under the lock it reads every input again and plans again, as item
4's locked replan does; only that plan is written. The locked replan never
fetches: one invocation makes at most one fetch attempt, in the preflight. For
a tooling with its own Git directory, the replan compares the minimum again
against the tooling's tags then present, the fetched ones included; for a
tooling sharing the project's common Git directory, what the replan compares
against is part of Q25.

### Dirty policy, .exempt-files and the unrelated-dirty option

One status listing of the whole worktree, untracked files included and ignored
files excluded, sorts every difference into three classes:

- A managed path is any path of the locked plans: version sources, lock files,
  the changelog set, the provenance record and the rules file. Any staged,
  unstaged or untracked difference there refuses the release: prepare and
  commit it first. No pattern exempts it.
- An exempt path matches a line of the project's `.exempt-files`: each
  nonblank line that is not a comment is a regular expression searched at the
  end of the root-relative path, as the legacy filter read it. Exempt paths are
  listed and do not count. A line that does not compile fails with status 2.
- Every other difference is unrelated.

Without `--allow-unrelated-dirty`, any unrelated difference refuses the release
before mutation, listing the paths and naming the option; nothing asks and
nothing turns it on silently. With the option, the release proceeds only when
every unrelated path can be kept as it is: not unmerged, and not a rename or
copy whose other side is managed. Its index entry and working file each stay in
their own state, and the release commit never includes them. The option never
covers managed paths, the tooling checks or the main-only rule.

### Tooling identity, modified tooling and the minimum version

The executing tooling is the checkout that holds the running engine, item 1's
runtime root. Its fingerprint, captured before the transaction starts, holds:

- its HEAD commit, and the trailer value
  `git -C <tooling> describe --tags --long --dirty --always`, captured once
  for the trailer and never recomputed or compared afterwards: a tag added to
  the tooling later, by another project's fetch for example, changes the
  describe string without changing the code;
- every tracked path that differs from HEAD in the index or the working tree,
  with its index entry and working digest;
- the untracked files among its executable inputs, ignored or not: the files
  Python loads for the engine (the `tools/release_workflow` package and the
  `tools` package file above it) and the two launchers, bytecode caches
  excluded. The implementation plan proves this set covers every module the
  engine imports, its data files and its helpers, ignored inputs included.
  External executables are accounted for by their own checks: Git by the
  version item 1 pins, git-cliff by item 3's verified cache entry, Python by
  item 1's runtime record.

The engine bootstrap resolves only the `tools` package from the tooling root.
It never puts the whole root at the front of Python's import path, as
`tools/release_workflow/bootstrap.py:235` does today, so a file at the tooling
root named like a standard module, such as an ignored `argparse.py`, never
loads and needs no refusal; other root files are neither refused nor
fingerprinted. Isolation alone does not close the set: the artifact-home reader
in `tools/release_workflow/artifacts.py` lazily imports
`tools.review_artifact_configuration` and `tools.review_exchange_models`, two
modules outside the package whose own imports are the standard library and
each other. Both join the executable inputs, bound as described below (Q29).
The set is complete only once the plan's coverage proof
passes, lazy and transitive local imports included, and every file in it is
covered by the preflight refusal and by the revalidation at `post`, also when
it appears during the gate.

A tracked edit to those two modules is already seen today, by the comparison of
every tracked path at `post` and, for a consumer, as a modified tooling. What
their absence from the executable inputs misses is the classification: for
llm-shared's own release, a difference in them counts as unrelated dirty work
instead of refusing the release under decision 32, and an untracked or ignored
alternative that Python would load in their place goes unseen. Both files
therefore join the executable inputs and are bound exactly (Q29):

- The bootstrap binds them before any of their code runs, before the first
  lazy artifact-home lookup: it checks that both source files,
  `tools/review_exchange_models.py` and `tools/review_artifact_configuration.py`,
  exist, then loads each from that exact path, dependency first, and registers
  it under its module name, so a later `import` of either name reuses the bound
  module and never searches for another. A missing source refuses with status
  2 before either module runs, with no fallback to a sourceless bytecode file
  or any other resolution.
- After loading, the engine still checks that each module's origin is the
  expected file, and the gate checks stay as for every executable input.
- The fingerprint records, for each of the two names, the absence of every
  alternative a Python import could resolve to first: a package directory of
  the same name, such as an ignored `tools/review_exchange_models/__init__.py`,
  which takes precedence over the module file, or an extension module of the
  same name, which Python also tries before the `.py` source. An alternative
  present refuses the
  release, even with the modified-tooling opt-in; one that appears during the
  gate fails validation.

For a consumer release (the tooling is another checkout), a clean tooling
proceeds. Tracked or staged differences proceed only with the opt-in: in a
console a confirmation listing them, in the non-interactive form
`--allow-modified-tooling`. The trailer then shows the `-dirty` value and the
release report says so. Untracked executable inputs refuse the release even
with the opt-in, since the trailer cannot represent them.

For llm-shared's own release, the tooling is the project itself and decision
32 applies instead of the opt-in: any difference among the executable inputs
refuses the release, and `--allow-unrelated-dirty` never covers them. The
trailer is the describe string captured before the transaction; the release
commit and tag change describe by construction, so it is never recomputed for
comparison. The proof at validation is described in
[Identity checks before the valid marker](#identity-checks-before-the-valid-marker).

The tooling minimum compares the project's `[tooling] minimum-version` with
the tooling version, numerically by major, minor and patch: the highest
eligible stable release reachable from the tooling's HEAD, through item 2's
selector on the tooling repository. When no eligible release is reachable
there, the version is unknown and the comparison fails closed.

Checking that its own tags are fetched is the tooling's responsibility (Q13).
When a command that stops below the minimum, in the table below, would stop
because the version is unknown or below, it makes one fetch attempt and
compares again; only a version still unknown or below, or a failed attempt,
stops it, and the message then names the fetch result too. A command that only
warns never fetches; its warning says the tooling's tags may not be fetched. A
fetched tag counts only when it is eligible and reachable from the tooling's
HEAD, so a tooling branch that lacks the required release still stops. Before
the attempt, each stopping route runs its refusals that read no tag, no
tooling fingerprint, no domain declaration and nothing remote; everything else
comes after it:

| Stopping route | Refusals before the fetch attempt | After the attempt |
| --- | --- | --- |
| `pre` for a release | Checks 2, 3 and 4 and the whole of check 10 of the release preflight | Checks 5 to 9 and 11 |
| `pre` for `snap`, `snapshot` | HEAD attached and no operation in progress, no pending transaction, unverifiable record or foreign evidence, the identity and commit-signing checks, then the level token's form, given or asked in a console, and the title and notes replacements, collected and validated from a given payload or from the console questions (Q18 and Q26) | The starting state's tag, the base, the level's result, the target's reservation, the dirty managed paths and the plans; no question is asked after the attempt |
| `versions set`, `changelog`, `fixes init`, `fixes convert` | Their arguments and options, then, under the operation lock, the admission checks: no pending record, retained lock or pending evidence | Every read of a domain declaration, a tag or a range, and the plan |

The attempt is constrained so that it can only add tags:

- One attempt per invocation, never repeated by a locked replan.
- The remote is the one `branch.main.remote` names in the tooling. When `main`
  has no configured remote, or that setting names a missing remote or the
  local repository, no fetch runs and the command stops, naming the missing
  upstream; the engine never guesses a remote.
- It fetches tags only, through an explicit refspec without forced update,
  with automatic tag following off and an empty fetch map, such as
  `git -C <tooling> fetch --no-tags --no-prune --no-recurse-submodules --no-write-fetch-head --refmap= <remote> "refs/tags/*:<destination>"`:
  nothing is pruned, whatever `fetch.prune` or `fetch.pruneTags` say; no tag
  is added beyond the explicit mapping; an existing ref is never replaced, and
  a refused update fails the attempt; no remote-tracking ref, local branch,
  `FETCH_HEAD`, HEAD, index or file changes. For a tooling with its own Git
  directory, the destination is the tooling's own `refs/tags/*`; for a tooling
  sharing the project's common Git directory, it is a namespace private to the
  invocation (Q25, below). The exact flags are the plan's.
- In the non-interactive form, credential prompts are suppressed
  (`GIT_TERMINAL_PROMPT=0` and the credential helper's non-interactive
  setting), so missing credentials fail at once; in a console, Git may ask as
  `git fetch` would.
- It runs under the repository mutex of the tooling's common Git directory, the
  one the serialization section names. The release and snapshot preflights
  take it while no other lock is held and release it before requesting the
  operation lock; a writer that fetches on admission takes it after the
  operation lock, in the one lock order. No process keeps a repository mutex
  across that transition or takes it twice: when the tooling shares the
  project's common Git directory, that mutex is the project's own repository
  mutex. Two projects fetching into one tooling are serialized with each other
  and with the tooling's own tag decisions.
- For a tooling with its own Git directory, only the added tags and the objects
  they reference remain after a refusal: ordinary release tags of the tooling's
  remote, which a later `git fetch` would add anyway.
- `post` for a release, its retry and `recover` never fetch and never depend on
  a fetch: they run from the record and evidence, as the table below lists.

The tooling fingerprint, and so the trailer, is captured after the attempt.
The trailer holds whatever
`git -C <tooling> describe --tags --long --dirty --always` prints then: the
nearest tag by history, which need not be the highest eligible version the
minimum selected, with the `-dirty` suffix when the tooling differs, and a bare
commit id when no tag is reachable.

When the tooling shares the project's common Git directory, as in llm-shared's
own release, a fetch into `refs/tags/*` would land in the project's tag
namespace, which the project's tag checks read and the requirement's snapshot
keeps unchanged. The attempt therefore uses a view private to the invocation,
and the shared case works as follows (Q25):

- The destination is a namespace private to the invocation,
  `refs/release-workflow/tooling-tags/<owner>/*`, where `<owner>` names the
  invoking process and its start time, as item 1's lock records identify a
  process. The namespace is fresh, so the mapping needs no forced update.
- The invocation keeps in memory the names and object ids it fetched, from the
  attempt through its last minimum check, the locked replan's for a release or
  a snapshot. The minimum is computed over the local `refs/tags` together with
  those private refs, through item 2's selector, eligible and reachable from
  the tooling's HEAD. The locked replan, without another fetch, checks that
  each kept private ref still names its recorded object and computes
  eligibility and reachability again at the current HEAD.
- After its last minimum check, on success and on refusal alike, the
  invocation deletes its own private refs by compare-and-swap on the recorded
  object ids, under the repository mutex; it never reads another owner's
  namespace for the minimum and never deletes one. A namespace left by a crash
  is never read again for version selection; it is crash residue, diagnostic
  only: every fetch attempt into that common directory, and `status`, name on
  stderr each other owner's namespace, saying whether its owner is live,
  proved dead or indeterminate. The engine never deletes it, and the counting
  line and `cleanup`, which cover files of one artifact home, never list it.
  The reference page documents its manual removal, by owner namespace, once the
  person has confirmed that owner gone.
- The project's checks stay on `refs/tags` alone: the target's reservation,
  the eligible releases, the changelog range, the snapshot's starting state,
  base and target, and the trailer, since
  `git -C <tooling> describe --tags --long --dirty --always` reads only
  `refs/tags`, never the private namespace. Project tags stay unchanged on every path.
- The private view proves only the tooling's minimum. It does not show that a
  target free locally is free upstream, since the attempt runs only when the
  minimum would stop.

Project ranges use local project tags. If a reachable release tag is missing
locally, the changelog can start at an older release and include commits
already released, or use the full relevant history if no eligible tag is
present. The tooling fetch, into the tooling's own tags or a private view, does
not refresh that baseline.

The minimum is
one input to compatibility, not all of it: umbrella decision 36 also needs
support for the actual configuration and operations, which the strict
`.release.ini` validation of every domain keeps checking, and the usable
upgrade path, which is item 6's. Below the minimum, the engine trusts no domain
declaration of the project for a new write:

| Command or route | Below the minimum |
| --- | --- |
| `pre` for a release, `pre` for `snap`, `snapshot` | Stops before mutation, status 2, naming the tooling path, its version, the required minimum and the update to apply (pulling the tooling's `main` and running its setup), as requirement Q10 decided; offering and applying the update is item 6's |
| `versions set`, `changelog`, `fixes init`, `fixes convert` | Stop the same way |
| `pre` for an ordinary build, `post` for an ordinary build | Run with one warning, reading `version.txt` only |
| `post` for a release, its retry, `recover` | Run from the record and evidence alone, which need no domain declaration; a record schema this tooling cannot decode is refused safely with status 2 |
| `version`, `versions list`, `versions check`, `versions range`, `fixes dry-run`, `status`, `cleanup` | Run with one warning; a read that needs domain declarations reports that it cannot trust them |
| The alias `build` route | Runs with one warning: it only validates the root and starts `build.bat` |

### Release notes that must stay verbatim

The notes are written into the annotation unchanged, so a line of the notes
could change how item 2's classifier reads the tag. The preflight builds both
annotations the transaction would write, the prepared one and its finalized
form, and classifies them with `eligibility`: the prepared one must classify as
unvalidated and the finalized one as validated. Otherwise the release is
refused before any write, naming the offending line: for example a whole
`Release tooling: ...` line or a standalone `[valid]` line in the notes. Check 4
builds them with a representative trailer, before any fetch; after check 6
captures the actual trailer, both annotations are built and classified again
with it. The same check runs once more on the bytes the tag object receives.

## Preparing the release commit and the annotated tag

### Version and changelog writes under the held lock

After the locked replan, `pre` writes the record in state `preparing`, then:

1. calls `set_versions` with the target `X.Y.Z` and its
   `LifecycleOwnership`: `version.txt` changes only its first word, every
   source takes its release form, lock entries follow, and the evidence is
   owned by the transaction id;
2. in generated mode, calls `apply_release_changelog` with the locked plan,
   which writes the dated `## [vX.Y.Z] - <date> - <title>` section, affected
   archives and the provenance record under the same ownership; curated mode
   writes nothing.

The release date is captured once, as the local calendar date, at the start of
`pre`; the preflight render, the locked plan and the tag message use it. The
record names each evidence directory once its apply returns; a run stopped
between an apply and that update still leaves evidence whose owner is the
transaction id, which `recover` finds by owner.

### The release commit built from the enumerated paths

The release commit is built with Git's plumbing rather than `git commit`:

1. The working files of every owned path are read and must hold exactly the
   planned bytes or absence, and the resulting versions are verified against
   the locked plan; any difference, such as a concurrent edit after the
   version or changelog write, stops the release before the commit, and the
   checked restoration runs.
2. A private temporary index starts from the captured HEAD's tree. Each owned
   path takes the blob Git hashes from the planned bytes, not from whatever the
   disk holds, with the path's attributes, so clean filters such as
   `uv-lock-public` apply as `git add` would; a deleted archive leaves the
   tree.
3. The tree and a commit object with the captured HEAD as only parent and the
   subject `chore(release): set new 'vX.Y.Z'` are written. The author and
   committer come from the user's configuration, and the commit is signed when
   that configuration asks for signing. The object is recorded as an intent.
4. The branch ref moves from the captured HEAD to the new commit by one
   compare-and-swap. `git commit` also checks the previous tip, but against
   whatever HEAD holds at that moment, not against the baseline the preflight
   captured; the compare-and-swap binds the move to that baseline.
5. Under Git's index lock, the user's index entries of the owned paths are read
   again and must equal their recorded baseline entries; they then take the
   release blobs, recorded as an intent first. Every other index entry stays as
   it was. A differing entry stops the release as a conflict.

This shape commits exactly the planned bytes of the enumerated paths whatever
else is staged, keeps the user's unrelated index entries and working files,
and moves the branch only if nobody moved it since the preflight. No commit
hook runs: `pre-commit`, `prepare-commit-msg`, `commit-msg` and `post-commit`
are bypassed, so a consumer hook can neither add or rewrite files nor enforce
its additional policy on the release commit. Git's `reference-transaction`
hook still runs on every ref write, and a refusal there is a failed write.

In the non-interactive form, the signing itself runs with every prompt
suppressed: no console input and the signing program's non-interactive mode,
so credentials that are not available, such as an OpenPGP key whose passphrase
is not cached, fail at once instead of waiting for an answer nobody gives. In
a console, the signing program may ask for its passphrase, as `git commit`
would. A signing failure at the commit is a commit failure, followed at once by
the checked restoration. The snapshot commit follows the same rules.

### The annotated tag, its message and its trailer

The annotation is `version.txt` with its line endings normalized to LF and its
first line `X.Y.Z -- <title>` rewritten as `<date> -- <title>`, every other
byte kept, then an empty line and the trailer line:

```text
2026-12-16 -- Groundhog Signs the Ledger

<notes, verbatim>

Release tooling: llm-shared v0.14.0-4-gabc1234
```

The tag object points at the release commit, carries the user's identity and
the transaction's instant as tagger, and is written verbatim, with no message
cleanup, which is what Git's `--cleanup=verbatim` gives, so the notes keep
their `#` headings. It is written unsigned: the classifier reads the whole
message, where a signature block after `[valid]` would make the tag ambiguous,
and the preflight has refused a configuration that asks for signed tags. The
tag object is recorded as an intent, then the ref `refs/tags/vX.Y.Z` is
created by a compare-and-swap that requires it absent, under the repository
mutex, after the reservation of both spellings is checked again in the same
critical section. The same message is saved as `tag-message.txt`. The trailer
never reaches `version.txt` or `CHANGELOG.md`.

### Lock retention across the gate

Once the tag exists, `pre` records the gate entry: every tracked path that then
differs from HEAD, with its status and digests. It records the build owner,
the digest of a fresh gate token and the capability it will publish, sets the
state `awaiting-gate`, retains the operation lock with that capability and the
transaction id as handoff, writes the handoff with the token and prints its
path. While the build runs no engine process exists, and the retained lock
keeps every cooperating writer out of the project.

## Gate result, finalization and validation

### Binding the gate result to its build

The transaction id is public: file names and `status` show it. A first gate
result is therefore accepted only from the build that ran the gate:

- `pre` records the build owner, the build-scoped command processor that
  `build.bat` starts for this build and that starts `pre`, by process id and
  creation time, found through the process ancestry; the exact lookup is the
  implementation plan's. `pre` refuses with status 2 when its parent is not a
  build-scoped owner of this root, so a release never runs with a prompt as
  its owner.
- `post` in its handoff form must present the gate token whose digest the
  record holds, and its own build owner must be the recorded one. Both are
  required for the first result. A second window has another command
  processor and no token; a prompt that survived an interrupted build never
  held the token, which lived only in the ended owner.
- While the record is in state `awaiting-gate` without a gate result,
  `recover` and the retry form refuse with status 2 unless item 1's process
  probe proves the recorded build owner dead; a live owner, or a probe that
  cannot tell, means the gate may still be running, and an `awaiting-gate`
  record that names no build owner is unsafe and refused the same way. There
  is no exception for a caller inside the owner: a gate that calls `recover`
  or `crel` through another batch file runs in that same live owner and is
  refused. After acquiring or transferring the lock, `recover` reads the record
  again and proves the owner dead again before any write.
- The build-owner proof applies to that state only. Every other pending state
  relies on the operation lock alone: in `preparing`, `restoring` or a
  snapshot's states, the process that writes holds the lock as a process
  owner, so a live writer makes `recover` fail with lock contention and a dead
  one lets item 1's acquisition recover the lock. A direct `snapshot` or `uver`
  never has a build owner, and a release stopped in `preparing` may not have
  recorded one yet; both are recovered through the lock. States after a
  recorded gate result no longer need a live gate check, since the result can
  no longer change.
- An interrupted build never gets a first result: its owner is dead, so no
  later `post` can present a token from it, and the release can only be
  recovered.

Since every build has its own owner that ends with it, the usual recovery
after an interrupted build runs from the same prompt at once; the refusal for
a live or unverifiable owner names the owner process.

### Recording the first gate result

`post` in its handoff form takes the transaction id from
`release_transaction` and requires the record of that id in this root. When
the record awaits its gate, the build owner and the token match, and the
retained lock names the transaction, `post` transfers the lock with the
record's capability, then writes the gate result and its raw status into the
record before anything else. That first result never changes:

- a repeated `post` with the same result continues or confirms the outcome;
- a `post` with a different result, such as 0 after a recorded red result,
  changes nothing, validates nothing and fails with status 2;
- a record already finished with another result is reported, never changed.

The retry form `post --transaction <id> <status>` continues a recorded result
only: it never records a first result, so an interrupted build whose result
was never written can only be recovered, never validated. Without the record,
for example after a person removed it by hand, `post` and `recover` perform no
mutation and claim no success.

### Identity checks before the valid marker

A green result is validated only when the release identity still holds (requirement Q11):

1. HEAD is attached to the original branch and that branch points at the
   release commit; a switch to another branch at the same commit fails.
2. `refs/tags/vX.Y.Z` holds the recorded unvalidated tag object.
3. Every owned path holds its planned release bytes or absence, and its index
   entry equals the recorded release entry; a staged-only edit fails.
4. The tooling fingerprint equals the captured one. For llm-shared's own
   release, the expected transition is checked separately from everything
   else: the tooling's HEAD is the release commit, whose only parent is the
   captured HEAD and whose tree differs from the parent's only at the
   enumerated release paths, none of them an executable input. Everything else
   in the tooling, which is the whole project here, is compared with its state
   at the start as Git sees it, index and working tree, line endings and
   filters normalized: no tracked difference may appear or change outside the
   owned paths, and no untracked executable input may appear. The trailer
   keeps its original value. Any other HEAD movement, engine edit or other
   tracked edit fails. The describe string is never part of the comparison:
   when another project fetches tags into the shared tooling during this
   gate, `git describe` changes while HEAD, the tracked differences and the
   executable inputs stay equal, and the release validates with the trailer
   captured at `pre`.

Other tracked differences of a consumer project, compared with the gate entry,
are reported as a warning and kept (requirement Q11): a new difference or a
changed digest of a path that was already different, the paths kept under
`--allow-unrelated-dirty` included only when they changed during the gate.
During llm-shared's own release the same edit is a tooling change and fails
validation, as the umbrella's tooling provenance rule requires. Untracked files
are ignored, except the tooling's executable inputs.

### Writing the valid marker by compare-and-swap

After the checks pass, `post` writes a new tag object with the same target,
type, name and tagger line, and the same message followed by one `[valid]`
line. It records the state `finalizing` with that object's id, moves
`refs/tags/vX.Y.Z` from the recorded unvalidated object to the new one by
compare-and-swap under the repository mutex, writes the state `validated`, the
completion record, and releases the lock. This replacement of the exact owned
unvalidated annotation is the only tag replacement the engine ever performs.

### Finalization failures and idempotent retries

| Situation at `post` | Result |
| --- | --- |
| Identity check fails, the exact unvalidated tag remains | `unvalidated`, status 1, lock kept, the retry and recovery commands named |
| Compare-and-swap fails, the ref still holds the unvalidated object | `unvalidated`, status 1 |
| The tag is missing or holds another object | `unresolved`, status 1, nothing rolled back |
| State `finalizing`, the ref holds the recorded finalized object | Idempotent finish: `validated`, status 0; the completed owned result is only acknowledged |
| State `finalizing`, the ref holds the unvalidated object | Every identity check runs again (branch, owned paths, index entries, tooling); only then is the compare-and-swap retried, so a managed edit made after an interruption prevents validation |
| State `validated`, same result | Idempotent success, status 0 |

`unvalidated` and `unresolved` are pending: a retry with the recorded green
result runs the identity checks again, and `recover` rolls back what is still
owned. A retry or `recover` follows the lock transitions of
[Lock ownership across the pre, post and recover processes](#lock-ownership-across-the-pre-post-and-recover-processes)
and reads the record again under the lock before it acts. A valid tag is never
deleted by a later failed build, `post` or `recover`.

## Checked restoration of the owned state

### Restoration rebuilt from persisted evidence

`pre` restores in process when it fails after its first write; `post` after a
red gate and `recover` after an interruption restore from what the disk holds.
Both use one restoration built from the record and the evidence directories
the transaction owns, found by owner and cross-checked with the record: each
evidence copy or recorded absence gives an element's baseline, and the record
gives the value the engine wrote. Evidence is due only for a domain the plan
holds and the record marks started, by the intent written before the domain's
evidence:

- A domain the plan does not hold, such as the changelog of a curated release,
  or one the record never marked started, such as the changelog after a stop
  between the version write and the changelog's start, owes no evidence. Its
  file intents are unattempted, and the restoration treats its paths by that
  row of the intent table, against the baselines the record captured before the
  first write.
- A domain marked started whose manifest naming the transaction is missing
  owes evidence it may never have created, since the mark precedes the
  evidence. When every owned path of that domain still holds its recorded
  baseline, nothing of it needs restoring and the restoration goes on. When any
  of them differs, the required evidence is missing: a conflict of the first
  pass.
- A manifest present with a copy or recorded absence missing, or failing the
  cross-check, leaves its element without a known baseline: a conflict of the
  first pass.
- When the record cannot tell whether a domain was marked started, as with an
  unreadable record, nothing is restored, which is Q09's pending rule.

The shared managed transition gains this rebuilt restoration; its in-process
handle stays for item 2's and item 4's own callers.

### Conflict checks per owned element

Each element is classified before anything is touched, by its intent state
from [Intents before every visible write](#intents-before-every-visible-write)
and its current value, as that section's table rules: an unattempted or
proved failed write is never written by the restoration, and stops it only when
the element holds the engine's own intended value. For the elements the
transaction wrote:

| Element | Engine-written value | Baseline |
| --- | --- | --- |
| Release tag | The recorded unvalidated object | Absent |
| Branch | The release or snapshot commit | The captured HEAD |
| Index entry of an owned path | The recorded release entry | The captured entry or absence |
| Working file of an owned path | The planned digest or absence | The evidence copy or absence |

Restore an applied or possibly applied value that still matches, except that a
possibly applied tag creation remains a conflict until ownership is resolved.
An element already at its baseline needs nothing, which makes a repeated
restoration safe; any other value is a conflict, and so is a HEAD detached or
attached to another branch.
A conflict detected in this first pass stops the whole automatic restoration
before any change: the record goes to `restoration-incomplete`, the status is
3, and the report names each conflicting element with its expected and found
values and the exact manual step, such as the evidence copy to put back or the
ref update to run. The user's later changes, unrelated staged, unstaged,
untracked and ignored files, earlier commits, snapshot markers and every valid
release stay as they are. No reset, clean or stash is ever run.

Without a conflict the restoration runs in this order, each step recorded as
an intent first: the tag is deleted by a compare-and-swap expecting the
recorded object, under the repository mutex; the branch moves back from the
release commit to the captured HEAD by compare-and-swap; the working files are
restored domain by domain in the reverse of their write order, each file
compared with its engine-written bytes immediately before it is put back; the
index entries return to their baseline under Git's index lock, each compared
with its engine-written entry first. A late conflict, such as a file edited
between the first pass and its own step, or an I/O error, stops every further
write at once: the elements already restored stay restored, the record lists
which are back and which are not, and the status is 3. A fresh view then checks
every element: all back gives `restored`, status 1, and the lock is released;
otherwise `restoration-incomplete`, status 3, with each unrestored element and
its retained copy named, and the lock retained again. The prepare commit and
any confirmed merge stay, so `version.txt` is again its prepared snapshot with
the exact title and notes.

The rollback inside items 2's and 4's own transitions, before their completion
boundary, follows the same rule: a path is put back only while it still holds
the bytes that transition wrote; otherwise it is reported unrestored with its
retained copy, status 3.

### The recover command, crel and the abandoned lock

`recover` takes no choice and never prompts about the release. It finds the
root's pending transaction and, in state `awaiting-gate` without a gate
result, refuses unless its build owner is proved dead (see
[Binding the gate result to its build](#binding-the-gate-result-to-its-build)).
It transfers the retained lock with the record's capability, or acquires it
when its owner process is dead and nothing retains it, which is how an
ownerless state such as a direct snapshot or a release stopped in `preparing`
is recovered. Under the lock it reads the record again and, in `awaiting-gate`,
proves the build owner dead again, then acts on the recorded state:

- an owned valid tag already in place with a recorded green result: it writes
  the completion record, `validated`, and never rolls back;
- every other pending release or snapshot: the checked restoration above.

`crel` reaches this command. It can only remove the transaction's own
unvalidated `vX.Y.Z`, never a snapshot marker or a previously valid tag, even
when one of them is the newest tag by creation date.

When the lock is retained by a handoff whose record is missing or unreadable,
`recover` changes no project file. It names the lock record and the handoff,
and in a console offers to remove that abandoned lock record after a
confirmation; non-interactive, it only reports. The question warns that the
lock alone cannot prove the gate ended: the person confirms only after
checking independently that no build of this project still runs. Before
removing it, under item 1's transition mutex, it reads the lock record again
and the record it names: it removes the lock only if it is still exactly the
retained record it showed and that transaction record is still missing or
unreadable. A record that became readable meanwhile, restored by the person
for example, is kept, the lock stays, and `recover` defers to the normal
recovery of that record. Every evidence directory stays, and the report never
claims a restored or recovered release. This is the deliberate human recovery
item 1's lock design left to item 5.

Removing the lock does not end the block. A retained lock proves neither which
evidence exists nor that it is complete: a curated release writes no changelog
evidence, a snapshot writes version evidence only, a stop can come between two
evidence writes, and an interrupted restoration may have consumed part of it.
Whatever the transaction left stays pending under Q09: its transaction
directory with an unreadable record, or without one, and any
`tag-message.txt`; every evidence directory whose manifest names its id; and
its handoff, `a.release-handoff.<id>.bat` with the same id. Every release and
snapshot stays refused, `cleanup` never lists
them, and `status` answers `uncertain` for an invocation no readable record
matches. The engine never releases unknown evidence by itself.

The evidence manifests prove the bytes and digests of the files they copied,
and their owner. They do not prove what the branch, a tag, a commit or the
index were before the transaction. The reference page gives the manual path,
which `recover` names in its report:

1. Copy the transaction's whole set aside, unchanged: its transaction
   directory, every evidence directory whose manifest names its id and its
   handoff, so the originals survive any later step.
2. Reconcile the owned files against the evidence copies or recorded
   absences, with the restoration's own expected and found values as the
   guide. Check the original index entries, the branch, the release tag and
   the commits against independently verified evidence, never against the
   manifests alone: the release commit's parent tree for the index entries it
   replaced, the reflog of `main`, the tag's annotation and trailer, a backup,
   or the person's own record.
3. Restore a verified record when one is available, such as a backup of the
   readable record, then run `recover`, which follows the normal recovery.
4. Run `status` again: `pending_in_root` false shows that nothing pending
   remains in the root. When other pending work remains, `pending_in_root`
   stays true and cannot show which set is gone; the refusal diagnostics and
   `recover`'s report, which name each pending file, then show that the
   reconciled id is no longer among them.

While ownership or any part of the reconciliation stays uncertain, everything
stays in place and the block stays. When no verified record can be recovered,
only the person may retire the transaction's set after a complete
reconciliation, by moving it into an archive the engine excludes; the engine
never moves or deletes that set (Q27). The reference page states these
conditions:

- Quiescence: no build or engine command of the project runs, checked by the
  person, and no lock is retained.
- The whole identified set moves: the transaction directory with any
  `tag-message.txt`, every evidence directory whose manifest names that id, and
  its handoff. Moving only an unreadable record would leave a nonempty
  directory without a record, still pending under Q09.
- Evidence whose manifest names another transaction, and the standalone
  evidence of items 2 and 4, stay where they are.
- The set moves, unchanged, into a fresh subdirectory of the excluded archive
  location, `a.release-archive/<timestamp>-<id>/` in the artifact home, never
  merged into or overwriting an existing one.
- An inventory of the artifact home's top level, each entry with its files,
  sizes and SHA-256, is taken before and after the move. The comparison shows
  exactly the identified set gone from the top level and present, unchanged,
  under the new archive subdirectory, and every other entry unchanged.
- `status` is then used for its defined role only: `pending_in_root` false
  when no other pending work remains; otherwise the refusal diagnostics and
  `recover`'s report no longer name that id.

## Serialization of release mutations within and across worktrees

- Within a worktree, item 1's operation lock covers every transaction from
  before its first write to its finish, retained across the gate and
  transferred to `post` or `recover`. Read-only commands take no lock.
- Across linked worktrees, a repository mutex named from the common Git
  directory's file identity, built like the per-root mutex, makes each tag
  decision and its write one critical section: for a release, the recheck of
  both spellings and the tag creation; for a snapshot, the recheck of both
  spellings of the target and of the eligible baseline, through the
  compare-and-swap that publishes the snapshot commit; and every finalization
  and tag removal. Locks are always taken in one order, the operation lock
  first, then the repository mutex.
- Every ref write is also a compare-and-swap, so the guarantees never depend on
  Git's default refusal to check out `main` in a second worktree, which a
  forced checkout bypasses.
- Different projects have different roots, homes and common directories and
  release concurrently. No consumer transaction state is written into the
  tooling checkout, whose git-cliff cache keeps item 3's own locks.

## Current version read and the next snapshot transition

### Starting states, levels and targets of a snapshot

The current version read stays item 2's `version` command (`gv`): read-only,
printing the token, title and notes, with an actionable error for a missing or
malformed `version.txt`, never creating `0.1.0-SNAPSHOT`.

A snapshot starts from two states only (requirement Q08). From a release form `X.Y.Z`, an
eligible stable tag naming `X.Y.Z`, validated or historical, in either
spelling, must be reachable from HEAD; a missing, unvalidated or ambiguous one
refuses. From `X.Y.Z-SNAPSHOT`, no tag is needed. The level names the kind of
the next release, counted from a base: the highest eligible stable release
reachable from HEAD, or `0.0.0` when none is reachable. `patch` raises the base's
patch number, `minor` its minor with patch 0, `major` its major with minor and
patch 0; an explicit `X.Y.Z-SNAPSHOT` is taken as given. For example, after
`v0.14.0`, `minor` from `0.14.1-SNAPSHOT` gives `0.15.0-SNAPSHOT`, while
`minor` from `0.15.0-SNAPSHOT` is refused, since that snapshot already prepares
a minor release. When the highest reachable release is higher than a release
form's own token, for example `version.txt` at `0.14.0` with `v0.15.0` also
reachable, the base is `v0.15.0` and the target must exceed it. With no
reachable release the base `0.0.0` gives `0.0.1`, `0.1.0` or `1.0.0`. The
target must be higher than the current version and than every eligible stable
release reachable from HEAD, on `main` or not, and its core must not be
reserved by a tag of either stable spelling. Every start is refused while a
transaction is pending, on a detached HEAD, and while a merge, rebase,
cherry-pick, revert or bisect is in progress.

In a console, an omitted level is asked; in the non-interactive form it is
required, and its absence fails with status 2 before any write. The same token
follows `snapshot`, `uver` and `build.bat snap`. Given or asked, only its form
is checked before a conditional tooling fetch attempt; its result, the base and
the target, reads tags and comes after it.

### Replacing the title and notes of the next snapshot

The title and notes stay unless replaced. A UTF-8 payload, through the payload
options in both modes, replaces them: its first line is the new title, the rest
the new notes. A payload of one line replaces the title and keeps the notes; an
empty or blank first line is refused with status 2; the notes cannot be
cleared, since a release needs them. In a console without a payload, the
snapshot asks for a new title, an empty answer keeping it, then for new note
lines until an empty line, an empty first line keeping the notes; an answer is
taken as typed, spaces included. Batch arguments never carry them.

The inputs are told apart as follows:

- Whitespace means spaces and tabs. A line ending, LF or CRLF, separates lines
  and is never part of a value.
- A zero-length console answer keeps the title; an empty first note line keeps
  the notes. In a payload, the notes are absent when nothing follows the first
  line's ending, or when the payload is that one line without an ending; absent
  notes are kept.
- A supplied value is any other answer or payload part: a title answer of one
  or more characters, a payload's first line, or note lines entered or given
  after the first line. Spaces and tabs around a title, or anywhere in it, are
  kept as typed; note lines are kept verbatim, blank lines between them
  included.
- A payload whose first line is empty or whitespace only is refused with status
  2 before any write, and no route clears the notes.

A whitespace-only supplied value is a title made only of spaces and tabs, or
supplied notes whose every line is empty or whitespace only, such as a payload
whose title line is followed by blank lines. It is refused with status 2
before any write, in the console and in a payload alike, naming the field;
nothing is trimmed (Q26).

The replacements are collected and validated among the snapshot's refusals
that read no tag, before a conditional tooling fetch attempt (the stopping-route
table of the tooling minimum): a given payload's form, or, in a console, the
questions, asked once after that route's other pre-fetch refusals, the omitted
level first, then the title, then the notes. The answers stay in memory
through the plan and the locked revalidation; no question is asked again after
the attempt or by the locked replan. An invalid replacement therefore stops on
its own, with status 2, before any write in either repository layout: no fetch
attempt, so no tag, private ref or fetched object, and no project file. A valid
or kept replacement leaves the one attempt to the minimum, when its comparison
would otherwise stop.

### Snapshot writes, commit and restoration

Dirty managed paths, `version.txt`, the version sources and their lock
entries, refuse the transition before mutation (requirement Q12). Unrelated staged and
unstaged work needs no option: it stays as it was and outside the commit. The
preflight runs the same identity and signing checks as a release. The
snapshot takes the lock, writes its record in `preparing`, runs
`set_versions` with lifecycle ownership, writes a replaced title and notes
into `version.txt` in the same owned write, and builds its commit with the
plumbing of the release commit, from the planned bytes and with the same
intents, subject `chore(release): prepare for new 'X.Y.Z-SNAPSHOT'`. The
target's reservation and eligible baseline are checked again under the
repository mutex, which it keeps through the compare-and-swap that publishes
the commit. No tag is created, moved or deleted. On success the record becomes
`committed` and the lock is released. A failed write or commit runs the
checked restoration at once: status 1 when restored, 3 when incomplete with
the evidence kept; an interruption or a conflict keeps the record and names
`recover`.

### build.bat snap and its handoff indication

`pre` runs the snapshot transition in process for `snap`, then writes a
handoff with `release_snapshot_done=1` and the new version. `build.bat` exits
with 0 right after the handoff call, skipping the gate and `post`. A refused or
failed snapshot is a `pre` failure with its status and no handoff. A handoff
that cannot be called after a committed snapshot is a launcher failure, status
1, reported with the snapshot named as committed. Because every handoff assigns
`release_snapshot_done`, and `setlocal` ends every variable with the build, a
stale indication can never let a later build skip its gate. The snapshot's
record names its build owner, so the cleanup cannot list the committed record
or the handoff until that owner has ended, after the launcher consumed the
handoff or the build was abandoned.

## Persistent tag eligibility and snapshot markers

Umbrella decision 34 needs a new unvalidated release to stay ineligible in
another clone and without local evidence. The mechanism is the annotation that
item 2's classifier already reads: every engine tag ends with its whole-line
`Release tooling:` trailer, and only a standalone `[valid]` directly after it
makes the tag eligible. A prepared annotation is therefore unvalidated
wherever it is fetched; an ambiguous form is never eligible; a historical
stable tag, which has no trailer, keeps its exception. Classification never
reads local files, so missing evidence can never promote an unfinished release.

The engine never creates, moves or deletes a snapshot marker. Recovery touches
only the recorded `vX.Y.Z` of its transaction. Commit counts and release ranges
come from item 2's selector, never from `git describe` tokens. The legacy
readers this item replaces are `update-version.bat` lines 75, 76 and 143 (the
describe split), line 501 (the `vX.Y.Z`-only existence check) and `init.bat`
line 102 (`crel`). The release and snapshot readers are tested on the
requirement's snapshot histories: a stable release, a marker and more commits;
a marker on HEAD; markers only and no tag; and legacy marker spellings.

## Engine files in the artifact home and their confirmed cleanup

### Inventory, listing and the counting line

The engine files are recognized by name and owner only: handoffs, transaction
directories and evidence directories whose owner is a transaction id, joined
by that verified owner and the project root. A transaction's files are
listable only when the transaction is finished and its recorded build owner,
if it has one, is proved dead: a release or a `build.bat snap` stays protected
until its build ended, so neither its record nor its handoff can disappear
before the launcher consumed the handoff. A handoff is classified by its own
assignments, never by its name alone: one assigning a nonempty
`release_transaction`, or `release_snapshot_done=1`, is a transaction handoff
of the id in its name, listable only with that transaction's readable finished
record; when no readable record of that id exists, it belongs to that id's
orphan set, pending under Q09, and is never taken for an ordinary build's
handoff. Only a handoff assigning both empty is an ordinary build's handoff,
listable once the build owner named in its first line, a `rem` comment with
its process id and creation time, is proved dead. A handoff whose assignments
cannot be decoded is reported, never listed, and counts as pending, since it
may belong to a transaction. An owner the probe cannot judge keeps the files
unlisted. Files of a pending transaction are never
listed; an unreadable record or an evidence directory without a known owner is
reported and never listed. The one exception is `post`'s own offer at the end
of a validated interactive release: `post` runs after the gate, so it proves
that the launcher consumed the handoff. The engine never lists or deletes the
cleanup's own coordination state (live listing records and the registry of
consumed handles), a caller's admission files, the effort's
`a.<slug>.step<x>.tmp.*` and `a.<slug>.tmp.*` files, step journals, step
handoffs or any other file.

- An ordinary build's `pre` prints one line counting the listable engine files
  and their total size, naming `cleanup`; it never asks.
- At the end of a validated interactive release, `post` lists the files of
  this transaction with their total size and deletes exactly those after a
  yes; a no keeps them.
- A non-interactive release lists every file it left, by path, with the total
  size, and deletes nothing.
- A restored release keeps its record and evidence; removing them later needs
  the same go-ahead, through `cleanup`.

The counting line and a non-interactive listing are an inventory, not an
offer: consent is asked only by an interactive release or by `cleanup`.

### The cleanup command and its listing binding

`cleanup` lists every listable engine file with its size and the total. In a
console it asks, then deletes exactly the displayed files. Non-interactive, it
deletes only for a caller that names its own listing:
`cleanup --listing <handle>` prints the listing and remembers it in a private
listing record bound to that handle; `cleanup --listing <handle> --accept`
deletes at most the files of that handle's listing; `cleanup --listing <handle>
--discard` retires a listing nobody will accept, deleting nothing. Handles are
single-use per checkout: a handle binds one listing, ever. Under the operation
lock, a listing with a handle already bound, live or consumed, is refused with
status 1 and remembers nothing. An acceptance claims and consumes its listing
atomically under the operation lock before it deletes the first file, so a
second acceptance, a replay or an acceptance after a crash, a failed deletion
or a skip fails closed; the files that remain are offered again by a fresh
listing with a fresh handle. A discard consumes the handle the same way. So
when A lists X with its handle and B lists X and Y with its own, A's acceptance
deletes at most X; and if B supplies A's handle by mistake, B's listing is
refused rather than replacing what A was shown. A caller such as item 7 uses a
fresh random handle for every listing, its invocation identifier for example,
and draws another when a listing is refused as a collision. `--accept` without
a handle, or with a handle that has no live listing, fails closed with status 1
and deletes nothing. The handle is the caller's own word, never a digest or a
token the engine prints.

The live listing records and the registry of consumed handles are
project-local coordination state in the artifact home, not release leftovers:
no cleanup ever lists or deletes them, and the inventory rules exclude them by
name. A live listing is retained until it is accepted or discarded; the
registry keeps one short entry per consumed handle, with its time, and grows by
one entry per listing, which is what makes a reused handle refusable forever.
The engine never prunes it; a person may remove it when no caller can still
replay an old handle, which the reference page explains.

In both modes, the acceptance checks every file again immediately before
deleting it, by its size and SHA-256, and checks that its transaction is still
listable: not pending again, and its build owner, if it has one, proved dead.
`post`'s own offer at the end of a
validated interactive release carries its exception through this recheck: for
the files of its own transaction, the live build owner is `post`'s own parent,
which proves the handoff was consumed, so it does not veto the deletion the
person just approved. The files of one transaction are deleted in
a fixed order: its handoff, its tag message, its evidence directories, and its
`record.json` last, then the empty transaction directory. Inside an evidence
directory, the copies go first and its `manifest.json`, which names the owner,
goes last, then the empty directory; while any copy remains, the manifest still
ties the directory to its finished owner, whose record is still present, so the
shared leftover check leaves it alone. A stop after the manifest and before the
empty directory leaves an empty evidence directory, which the shared leftover
check already treats as residue holding nothing and removes with a notice.
Immediately before it deletes an ownership file, the acceptance lists the
directory again and requires that the ownership file is its only entry left:
before a `manifest.json`, the evidence directory holds nothing else; before the
`record.json`, the transaction directory holds nothing else, and no evidence
directory whose manifest names that id remains at the artifact home's top
level. Checking for unlisted names alone would not do: a copy the acceptance
already deleted and an outside writer recreated under the same name would pass
it. When anything else is there, that ownership file is kept, so the
directory never loses its ownership proof while it holds a file.

The first discrepancy stops that transaction's deletion. Before `record.json`
is deleted, a changed or extra file, a transaction no longer listable or a
failed deletion ends that transaction's deletion at that point, with its
remaining files and its record kept, so the transaction stays provably finished
and blocks nothing; the other transactions of the same listing continue. A
fresh listing offers what remains, and its acceptance resumes the deletion.

The operation lock excludes every engine writer of the project, not an outside
writer such as a person or another tool. One race remains: a file created in a
directory after its last listing and before its ownership file is deleted, or
before the empty directory is removed. Every directory removal is
nonrecursive, so it fails when such a file is there and never deletes it. A
directory left that way holds files without its ownership file, which is the
safe classification of Q09: pending, named, never listed or deleted, with the
manual path of `recover`'s report as the way out.

After `record.json` is deleted, only the empty transaction directory remains:
a stop or a failed removal there cannot keep a record that is already gone and
leaves an empty `a.release-transaction.<id>/`. A stop between creating that
directory and writing a transaction's first record can leave the same shape. A
genuinely empty transaction directory proves neither a pending transaction nor
a success; the engine classifies it as listed residue, which blocks nothing
(Q28). That rule applies only to a
directory with no associated pending evidence and no transaction handoff of
the same id; it never extends to an unreadable directory, a directory holding
evidence or other files without a record, an empty directory beside evidence
or a transaction handoff of its id, or a retained lock, which stay pending
under Q09. Such an empty transaction directory is counted and listed with its name,
its file-system identity and the fact that it was empty, since it has no file
digest and no owner record. Its acceptance holds the operation lock, the only
lock under which a transaction directory is created, so no creator can be
active and no lock is retained; it checks again that the directory has the
same identity and is still empty, that no evidence directory names its id and
that no transaction handoff of its id exists, then removes that one directory
nonrecursively. A
replaced or repopulated directory is skipped and named; a repopulated one
holds files without a record and so stays pending under Q09.

The handle was already consumed before the first deletion. Standalone
evidence of items 2 and 4 keeps its own cleanup, unchanged.

## Legacy defects fixed and intentional differences from dev_workflow

The defects at `update-version.bat` lines 353 and 361 (the restore calls that
never run), lines 435 and 437 (guards that can never match) and the repeated
`senv.bat` calls of every sub-script are not ported: the engine has no such
code path, and it never calls a project or global `senv.bat`.

| Legacy behavior | Engine behavior | Reason |
| --- | --- | --- |
| A red release runs `git reset @~1` and `git tag -d` | Checked restoration of the owned elements | Requirement step 6 and decision 24 |
| `git reset` empties the whole index before the commit | Only owned index entries change | Requirement Q06 keeps unrelated staged work |
| `git commit` with hooks | Plumbing commit of the enumerated paths, no hook | The commit holds exactly the planned paths |
| Subject with `from previous release '<tag>'` | `chore(release): set new 'vX.Y.Z'` | Requirement Q07 |
| Tag message without provenance | Trailer `Release tooling: ...` | Decision 8 |
| `[valid]` by `git tag -a -f` | `[valid]` by compare-and-swap on the exact owned object | Decision 32 |
| Tags follow `tag.gpgSign` | Release refused when tag signing is required; release tags unsigned otherwise | The classifier reads the whole message; a signing policy is never overridden silently |
| Release files always exempt from the dirty check | Managed paths must be clean | Requirement step 2 |
| Dirty tree prompts | `--allow-unrelated-dirty`, refused otherwise | Requirement Q06 |
| `snap` bumps, then builds | `snap` ends after the snapshot | Requirement Q13 |
| `rel_title` sets the title | Refused; `version.txt` holds it | Requirement Q13 |
| Scratch files inside the shared tooling | Engine files in the project's artifact home | Two projects can release at once |
| Scratch files deleted silently | Deleted only after a go-ahead | Requirement Q02 and the draft review |

## Testing approach under the process-free policy

Unit tests start no process, and each test call stays under one second:

- Git comes from item 2's repository simulation, extended with blob, tree,
  commit and tag objects, index entries, compare-and-swap ref updates,
  in-progress operation markers and a full status listing; files live in
  temporary directories; clock, process id and random ids are injected.
- Every write boundary of a release and a snapshot gets an injected failure:
  each version write, each changelog write, the commit, the branch move, the
  index update, the tag, the record writes, the finalization and each
  restoration step, with created and deleted archives and absent files.
- An interruption is simulated by abandoning the in-process run at each
  boundary, on both sides of every lock transfer and retention, every ref
  write, every intent and every completion record, then running `post`, the
  retry form or `recover` in a fresh context against the same disk, the lock
  and the build owner modeled through the process-state probe.
- The gate binding is checked with an inherited transaction id, a `post` from
  a second command processor, a `post` without the token, a live gate against
  `recover`, a nested `recover` inside the live owner, an inconclusive process
  probe, a surviving prompt after an interrupted direct build, and an
  interrupted build with no recorded result.
- Ownerless and early states are recovered through the lock: a direct snapshot
  and a release stopped in `preparing`, each after a file write.
- Every intent is stopped in each of its four states, with each of the three
  possible element values, branch, tag, index and files alike.
- Concurrent edits are simulated between the first scan and each later write:
  a working file, an index entry, the branch and the tag, in the release, the
  snapshot and every restoration, items 2's and 4's own rollback included.
- Concurrency is simulated with two contexts on one simulated repository: a
  release and a snapshot in two linked worktrees racing on one tag
  reservation, in both orders; two invocations reading their own outcomes, and
  two racing with one identifier; overlapping, colliding and replayed cleanup
  listings; a cleanup during both windows of a `build.bat snap`; and a
  standalone writer meeting a retained lock or a pending record.
- The handoff writer is checked against a model of `cmd`'s expansion for both
  delayed-expansion modes, with values holding `%`, `!`, `^`, `&`, quotes and
  non-ASCII text; the launcher's handoff call and the alias build route follow
  the existing launcher acceptance style.
- The tag readers run on the snapshot histories, and every annotation the
  engine writes is classified by item 2's classifier.
- The conditional tooling fetch runs against simulated remote tags and
  failures: a tooling below the minimum that is sufficient after the fetch,
  still below, unknown, fetched tags unreachable from the tooling's HEAD or
  ineligible, a fetch failure, a refused tag update, no usable upstream (unset,
  missing or local), already sufficient, no declared minimum, and every command
  class that never fetches (warning-only commands, release `post`, its retry
  and `recover`). Each case asserts the number of fetch calls, their order
  against the other checks and the locks, the status and the diagnostics, that
  each route's pre-fetch refusals fetched nothing, that no repository mutex is
  held when the operation lock is requested, and that the trailer equals the
  describe output captured after the attempt. Snapshot cases include a console
  title or notes answer that Q26 refuses, below a minimum a fetch would
  satisfy, with no fetch call in either layout, and a valid or kept answer in
  the same setup, with one call and each question asked once. The
  simulation also covers the private namespace of a shared common directory: a successful locked replan, a
  changed tooling HEAD, a crashed invocation's namespace after an upstream
  deletion, named and never deleted, two concurrent invocations, the deletion
  on refusal and on a failed attempt, and unchanged project tags in a shared
  common directory.
- The import isolation is checked with an ignored root-level file named like a
  standard module, which never loads, and with a lazily imported helper, the
  modified-tooling opt-in given; an executable input that appears during the
  gate fails validation. It also covers both shared review modules (Q29), a shadowing package directory with the consumer opt-in, an
  alternative whose initialization marker must never appear, a missing source
  beside sourceless bytecode, llm-shared's own release admission, and an
  alternative appearing during the gate.
- The ordinary-build status table is checked row by row: gate statuses 0 to 3,
  4 and a negative one, a green gate with a failed `post`, both failing, and a
  launcher that cannot run `post` after a failed gate. The alias build route is
  checked from a subfolder with a stale `PRJ_DIR`, outside a worktree and at a
  root without `build.bat`, with arguments and `build.bat`'s status unchanged
  through the adapter.
- The abandoned-lock removal is checked with yes, no, the non-interactive form,
  a lock changed between the display and the confirmation, a record restored
  before the confirmation, and orphan evidence remaining after the removal.
- The cleanup is checked with a stop after `record.json` and before the empty
  transaction directory, a stop between creating a transaction directory and
  its first record, and a file arriving in an evidence or transaction
  directory before its manifest or record is deleted.

Developer-run acceptance checks, outside pytest, exercise what the simulation
cannot, on a temporary repository with the representative consuming
`build.bat`: a green `brel`, a red one through `prj_error`, a build killed
between `pre` and `post` then `crel`, `b snap`, the missing-tooling branch, a
title full of batch metacharacters, a signed release commit, the build-owner
lookup through the launcher's handoff channel, a release and a snapshot in
two linked worktrees racing on one tag reservation, the tooling fetch against
a temporary local remote (a below-minimum tooling made sufficient, a missing
upstream and a refused tag update), an ordinary build whose launcher cannot run
`post` after a failed gate, and the missing-tooling branch returning a raw gate
status of 4.

## Foundation changes required by the build release lifecycle

| Change | Earlier contract affected | Test impact |
| --- | --- | --- |
| `cli.py` adds `pre`, `post`, `snapshot`, `recover`, `cleanup`, `status` and the alias `build` handler; `pre` passes unknown tokens through as build arguments; new options `--allow-unrelated-dirty`, `--allow-modified-tooling`, `--transaction`, `--invocation`, `--admission-file` and `--listing`; `cleanup` takes `--accept` and `--discard` | The handler table grows; every other handler refuses the new options | Parser and registry tests gain the commands and options |
| `invocation.py` carries the new options to the context | None | Context tests |
| `configuration.py` compares `minimum-version` numerically with the tooling version instead of failing closed, fails closed on an unknown tooling version, and reports the tooling as too old | A project declaring a satisfied minimum now passes; an unsatisfied one stops writers and warns readers, as the command table lists | Minimum tests for equal, higher, lower and unknown tooling versions, per command class |
| `git.py` adds blob hashing of given bytes with path attributes, private-index tree writing, commit and tag object writing, compare-and-swap ref creation, move and deletion, compared index entry updates under Git's index lock, raw tag object reads, a full status listing, symbolic HEAD, in-progress operation markers, the read-only identity and signing-readiness queries, and a tag-only fetch with an explicit refspec to a given destination, automatic tag following off, no pruning, no forced update and an empty fetch map, plus compare-and-swap deletion of given refs | None: observations are unchanged; the fetch is the engine's only Git remote operation | The repository simulation gains the same operations, simulated remote tags, upstream tag deletion and fetch failures included |
| `managed_transition.py` adds a restoration rebuilt from a persisted evidence directory and the expected written digests, with a conflict check before any write and before each step | None for the in-process handle | Rebuilt restoration tests, early and late conflicts included |
| `managed_transition.py`'s rollback before the completion boundary puts a path back only while it holds the bytes the transition wrote | Items 2's and 4's rollback now reports a path someone else changed as unrestored, status 3, instead of overwriting it | Rollback tests with a concurrent edit |
| `check_leftover` takes the set of finished lifecycle owners and leaves their evidence in place; the four writers, `versions set`, `changelog`, `fixes init` and `fixes convert`, also stop on a pending lifecycle record on admission, new code in each | Item 2's and item 4's writers no longer stop on a finished release's kept evidence; pending or unknown owners and pending records stop them | Evidence and admission tests for finished, pending and unknown owners |
| `operation_lock.py` lets `retain` take a capability its caller supplies, and adds a read-only inspection of a retained owner and a confirmed removal of an exact abandoned retained record under the transition mutex | None: acquisition, retention without a supplied capability and transfer are unchanged | Retention, crash-between and abandoned-lock tests |
| `windows_process.py`'s mutex serves a repository-scoped name, and a process ancestry lookup finds the build owner | None | Mutex naming and ancestry tests through the process seam |
| `bin/release_workflow.bat` calls the handoff after a successful `pre`, and when the engine cannot report an ordinary build's `post`, exits with the saved gate status mapped to the public statuses; `bin/release_alias.bat` gains the `build` route | Other commands keep their behavior | Launcher acceptance tests |
| `tools/release_workflow/bootstrap.py` resolves only the `tools` package from the tooling root instead of putting the root at the front of the import path, and binds the two shared review modules from their exact source paths before any of their code runs (Q29) | None for the commands; a root-level module shadowing a standard one no longer loads | Isolation tests with a root-level shadow module, and the binding tests of the two shared review modules |
| `bin/release.doskey` and the reference pages | None | Alias fragment test |

## Acceptance cases for the build-release-lifecycle design

AC1 to AC16 are the requirement's acceptance criteria in their order:
preflight, preparation, gate rule, finalization, failure points, recovery,
serialization, aliases and snapshots, snapshot states, `build.bat snap`,
outcomes, pending releases, cleanup, missing tooling, durable gate result and
annotation classification.

| Scenario | Expected outcome | Requirement |
| --- | --- | --- |
| `brel` on `develop` | Status 2 naming `main`; nothing written; `status` shows no new transaction | AC1 |
| `brel` during a merge in progress | Status 2 naming the merge | AC1 |
| `version.txt` `0.15.0-SNAPSHOT` without the `--` separator and title | Status 2 asking for `/prepare-release` first | AC1 |
| Title present, no notes | Status 2 | AC1 |
| Legacy tag `0.15.0` exists | Status 2 naming it as reserving the version | AC1 |
| Target `0.13.5` with eligible `v0.14.0` on `main` | Status 2: not higher than `v0.14.0` | AC1 |
| No eligible stable release | The full-history range; release proceeds | AC1 |
| Generated mode, git-cliff download fails | Status 2 with the provisioning diagnostic; no project write | AC1 |
| `commit.gpgsign` true, SSH signing key not held by the agent | Status 2 naming the signing readiness; no object and no project write | AC1 |
| `commit.gpgsign` true, OpenPGP key listed with its agent running, passphrase not cached, non-interactive | Preflight passes; the commit's signing fails without prompting; checked restoration, status 1 | AC1 |
| `tag.gpgSign` true, `uver minor` | Snapshot committed: the tag settings concern releases only | AC9 |
| No `user.email` resolvable, signing off | Status 2 naming the missing identity | AC1 |
| `commit.gpgsign` unset in every scope | No signing check and no agent needed; unsigned release commit | AC1 |
| `commit.gpgsign` true globally, false in the repository | No signing check; unsigned commit for `brel` and for `uver minor` alike | AC1 |
| `tag.gpgSign` true | Status 2 naming the setting; nothing written | AC1 |
| Dirty `pom.xml` | Status 2: prepare and commit it first | AC1 |
| Unrelated staged `src/a.py`, no option | Status 2 listing it and naming `--allow-unrelated-dirty` | AC1 |
| Same with the option, interactive and non-interactive | Release proceeds; `src/a.py` stays staged with its bytes; not in the release commit | AC1 |
| `.exempt-files` line matching `version.txt`, `version.txt` dirty | Status 2: managed paths are never exempt | AC1 |
| Consumer tooling with a tracked edit, non-interactive, no opt-in | Status 2 naming the edit and `--allow-modified-tooling` | AC1 |
| Same with the opt-in | Trailer ends with `-dirty`; report says so | AC1 |
| Untracked `.py` file in the engine package, opt-in given | Status 2 naming it | AC1 |
| Ignored `argparse.py` at the tooling root | Never loaded; the release is not refused for it | AC1 |
| llm-shared's own `brel` with an uncommitted edit to `tools/review_exchange_models.py` | Status 2 under decision 32, even with `--allow-unrelated-dirty` | AC1 |
| A consumer release with a tracked edit to `tools/review_artifact_configuration.py` and the modified-tooling opt-in | Proceeds; trailer `-dirty`; the report names the file | AC1 |
| An ignored `tools/review_exchange_models/__init__.py`, consumer release with the opt-in | Status 2 naming the alternative | AC1 |
| An ignored `tools/review_artifact_configuration/__init__.py` that writes a harmless marker file when it runs | Status 2 naming the alternative; the marker file never appears, also through the artifact-home lookup | AC1 |
| `tools/review_exchange_models.py` missing, a sourceless `tools/review_exchange_models.pyc` beside it | Status 2 naming the missing source before either module runs; the bytecode never executed | AC1 |
| An ignored `tools/review_artifact_configuration/__init__.py` appearing during the gate | Status 1, `unvalidated` | AC4 |
| Tooling below `minimum-version`, still below after the fetch attempt | `brel` status 2 naming both versions, the tooling path, the fetch result and the update; `b`, its `post` and the alias `build` route run with one warning and no fetch; `crel` on a pending release still recovers | AC1 |
| Tooling below the minimum locally, a satisfying release reachable after the fetch | One fetch, then the release proceeds; the trailer equals the `git -C <tooling> describe --tags --long --dirty --always` output captured after the fetch, whichever tag it names | AC1 |
| Same, the locked replan of a tooling with its own Git directory | No second fetch; the minimum holds against the tags then present | AC1 |
| Tooling below the minimum locally and satisfied after the fetch, a dirty managed path | One fetch, then check 7's refusal, since check 7 reads domain declarations | AC1 |
| llm-shared's own `brel`, local tags below the minimum, a satisfying tag only upstream | One fetch into the invocation's private namespace; the preflight and the locked replan both pass from the kept private refs; the private refs deleted after the replan; project `refs/tags` unchanged | AC1 |
| Same, the tooling HEAD moved between the preflight and the locked replan | Reachability computed again at the new HEAD without a fetch; refused when the private tag is no longer reachable; the private refs deleted | AC1 |
| A private namespace left by a crashed invocation, its tag since deleted upstream | Never used by a later invocation for version selection, whose minimum reflects the upstream deletion; named by that invocation's diagnostic with its owner proved dead; never deleted or listed by the engine | AC1 |
| `status` in a linked checkout while another checkout's invocation holds a live namespace | The namespace named with its owner live; nothing deleted | AC1 |
| Two invocations fetching into one shared common directory | Serialized by the repository mutex; each reads and deletes only its own namespace | AC1 |
| A refused run or a failed attempt after private refs were written | The invocation's private refs deleted; project tags unchanged | AC1 |
| `uver patch` in llm-shared, below the minimum locally | Project tags unchanged after the snapshot, its base and target read from `refs/tags` only | AC9 |
| Tooling below the minimum, a generated release whose git-cliff is not cached | Check 9's download only after the fetch and the passing comparison; refused without a download when the comparison still fails | AC1 |
| Fetched tags unreachable from the tooling's HEAD, or ineligible | Status 2 naming the fetch result; the added tags stay | AC1 |
| Tooling `main` without a configured remote, version unknown | No fetch; status 2 naming the missing upstream | AC1 |
| A fetch whose tag update would replace an existing tooling tag | The fetch fails; status 2; the existing tag unchanged | AC1 |
| Tooling already satisfying the minimum, or no `minimum-version` declared | No fetch | AC1 |
| Tooling below the minimum and a pending release, `tag.gpgSign` true, an unresolvable identity or an unready signing key, then `brel` | Status 2 for that refusal; no fetch | AC1 |
| Tooling below the minimum, then `uver patch` with a pending transaction | Status 2 for the pending transaction; no fetch | AC1 |
| Tooling below the minimum, then `versions set` with a retained lock | Status 2 on admission; no fetch | AC1 |
| A fetch whose remote configures `tagOpt = --tags` or a fetch mapping to remote-tracking refs | Only the explicit tag mapping is fetched; no remote-tracking ref or `FETCH_HEAD` written | AC1 |
| Non-interactive `brel` whose fetch needs credentials | No prompt; the fetch fails; status 2 | AC1 |
| Release `post`, its retry and `recover` with the tooling's remote unreachable | Run from the record and evidence; no fetch | AC6 |
| Tooling clone without any reachable release tag, `minimum-version` declared | `brel` fetches the tooling's tags once, then compares: it proceeds when a satisfying release becomes reachable, and stops with status 2 naming the fetch result when the version is still unknown or the fetch fails; `b` and `gv` warn without fetching | AC1 |
| Pending record written by a newer record schema, then `recover` | Status 2 naming the schema and its tooling; nothing changed | AC6 |
| Successful release, generated mode | One commit `chore(release): set new 'v0.15.0'` with only the owned paths; annotated `v0.15.0` with the dated first line, notes and trailer, unvalidated | AC2 |
| Curated mode | Section validated; no changelog write; commit and tag as above | AC2 |
| `uv.lock` with the clean filter among the owned paths | The committed blob equals what `git add` stores of the planned bytes | AC2 |
| `CHANGELOG.md` edited by another process after the changelog write, before the commit | Release stopped before the commit; checked restoration names the edited file as a conflict; nothing committed | AC2 |
| An owned index entry staged by another process before the index update | Conflict; no index entry changed | AC2 |
| Snapshot marker `v0.15.0-SNAPSHOT` on HEAD | Marker untouched; range from the last stable release | AC2 |
| Representative consuming gate | One dummy failure seeds the cache; the release gate runs the last-failed test only | AC3 |
| `b` with a gate status of 0, 1, 2 or 3 | `build.bat` returns that status | AC3 |
| `b` with a gate status of 4, or a negative one | 1; the raw value in the diagnostics | AC3 |
| `b`, green gate, `post` fails | 1 | AC3 |
| `b`, gate returns 2, `post` fails with 1 | 2; both causes reported | AC3 |
| `b`, gate returns 2, the launcher cannot run `post` | 2 from the launcher; the launcher failure reported | AC3 |
| `pre` fails in preflight | Gate and `post` never run; `build.bat` returns `pre`'s status | AC4 |
| Green gate, identity intact | `[valid]` appended by compare-and-swap; status 0, `validated` | AC4 |
| Green gate, branch switched to another branch at the same commit | Status 1, `unvalidated`; tag unchanged | AC4 |
| Green gate, staged-only edit of a managed file | Status 1, `unvalidated` | AC4 |
| Green gate, tag replaced by another object | Status 1, `unresolved`; nothing rolled back | AC4 |
| Green gate, engine file edited during llm-shared's own release | Status 1, `unvalidated` | AC4 |
| Green gate, tracked file outside the engine edited during llm-shared's own release | Status 1, `unvalidated`: a tooling change | AC4 |
| llm-shared's own release, release commit on HEAD, engine unchanged | Validated through the self-release exception; trailer unchanged | AC4 |
| Consumer gate writes a tracked file outside the owned paths | Warning naming it; validation proceeds; file kept | AC4 |
| Another project fetches tags into the shared tooling during the gate, tooling code unchanged | Validated; the trailer as captured at `pre` | AC4 |
| Untracked `.py` file appearing in the engine package during the gate | Status 1, `unvalidated` | AC4 |
| `post 0` with the inherited transaction id from a second window while the gate runs | Status 2: another build owner, no token; nothing recorded | AC4 |
| `crel` from another window while the gate runs | Status 2 naming the live build owner | AC6 |
| The gate calls a batch file that runs `crel` inside the same build owner | Status 2: the owner is live; nothing restored | AC6 |
| Process probe cannot tell whether the build owner lives, the gate still running, then `crel` | Status 2 naming the owner; nothing changed | AC6 |
| Direct `uver minor` killed after `version.txt` was written, then `crel` | No build owner: the lock of the dead snapshot process is recovered; checked restoration; status 1 | AC6 |
| Release killed in `preparing` after a version write, before any build owner was recorded, then `crel` | The lock of the dead `pre` is recovered; checked restoration; status 1 | AC6 |
| Record in `awaiting-gate` naming no build owner, then `crel` | Status 2: unsafe; nothing changed | AC6 |
| Direct `build.bat rel` interrupted at its prompt, then `crel` from that prompt | The build-scoped owner is dead; checked restoration; the prompt stays usable | AC6 |
| Build interrupted, `post --transaction <id> 0` | Status 2: no recorded result; `crel` recovers | AC15 |
| `pre` started by a command processor that is not a build-scoped owner | Status 2 before any write | AC4 |
| Gate leaves an untracked build output | Ignored | AC4 |
| Unrelated path kept under the option, unchanged during the gate | Not reported | AC4 |
| No push on any path | No push; the only Git remote operation of the release engine is the conditional Q13 tooling fetch; item 3's git-cliff download is its only other network access | AC4 |
| Injected failure on each version write, changelog write, commit, branch move, tag and index update | Owned elements restored; status 1, `restored`; unrelated work, prepare commit and valid releases intact | AC5 |
| Failure after creating a new archive and deleting an obsolete one | The new archive removed, the deleted one recreated | AC5 |
| Injected failure while restoring | Status 3, `incomplete`, naming each element and its copy | AC5 |
| A working file edited between the restoration's first pass and its own step | Restoration stops at that step; earlier elements stay restored; the record lists both; status 3 | AC5 |
| Tag creation refused because another process created a different `v0.15.0` first, the refusal recorded | Proved failed: the unrelated tag left alone and named; owned files, index and branch restored; status 1 | AC5 |
| Tag creation possibly applied, the ref holding the transaction's exact tag object | Ambiguous: the tag stays intact; conflict before any restoration, status 3, with the manual step | AC5 |
| Branch intent unattempted, the branch nevertheless at the release commit | Conflict before any restoration, status 3 | AC5 |
| A stop right after a write was published, before its result was recorded | The intent reads possibly applied, never unattempted | AC5 |
| Branch compare-and-swap refused and recorded as failed, then the user commits on top | Proved failed: branch left alone; files and index restored; status 1 | AC5 |
| Branch compare-and-swap succeeded, stop before the applied mark, then the user commits on top, then `crel` | Possibly applied with a third value: conflict before any restoration; status 3; evidence kept; nothing rolled back under the newer HEAD | AC5 |
| Branch compare-and-swap refused, stop before the refusal became durable, then the user commits on top | Possibly applied with a third value: conflict, status 3 | AC5 |
| Changelog evidence still `writing` after a stop, `CHANGELOG.md` holding neither the planned nor the original bytes | Conflict before any restoration; status 3 | AC5 |
| Stop between saving the capability and retaining the lock, then `crel` | Lock recovered from the dead `pre`; checked restoration | AC6 |
| Stop after `post` transferred the lock and before it retained it again, then retry | Lock recovered from the dead `post`; the record read again; the retry proceeds | AC6 |
| State `finalizing`, ref still unvalidated, a managed file edited after the stop, then retry | Identity checks fail again; `unvalidated`; no `[valid]` | AC15 |
| Build killed between `pre` and `post`, then `crel` | Checked restoration; status 1, `restored` | AC6 |
| Same, then the user edits `CHANGELOG.md`, then `crel` | Status 3; conflict named with the evidence copy; nothing changed | AC6 |
| `recover` run twice | The second run finds nothing pending; no change | AC6 |
| A stop right after the initial record was written, then `recover` | No domain marked started, no evidence due; every path at its baseline; `restored` | AC6 |
| A stop after the version files were written and before the changelog was marked started, then `recover` | The version files restored from their evidence; no changelog evidence due; `restored` | AC6 |
| A stop after the changelog was marked started and before its evidence was created, then `recover` | Every changelog path at its baseline, so nothing of it to restore; the version files restored; `restored` | AC6 |
| The changelog marked started, its manifest lost, `CHANGELOG.md` holding the planned bytes | A conflict of the first pass: no change, status 3, the missing evidence named | AC6 |
| Lock retained by a handoff whose record is unreadable, `crel` in a console, answer yes | The exact lock removed; evidence kept; no restoration claimed; releases and snapshots still refused; `status` answers `uncertain` for an invocation no readable record matches | AC6 |
| Same, answer no | Nothing changed | AC6 |
| Same, non-interactive | Reported with the manual path; nothing changed | AC6 |
| Same, the lock record changed between the display and the confirmation | Not removed; reported | AC6 |
| Same, the record restored readable before the confirmation | Lock kept; the normal recovery of that record runs | AC6 |
| Record missing, the lock removed, only version evidence naming the id left by a curated release | Pending, named; releases and snapshots refused; `status` answers `uncertain` | AC6 |
| Record unreadable, `tag-message.txt` and both evidence directories naming the id, the lock removed | All named as pending; nothing deleted or moved by the engine | AC6 |
| Same, a verified backup of the record restored, then `recover` | The normal recovery runs; nothing pending afterwards | AC6 |
| Same, the restored record's evidence incomplete, one copy missing | A conflict of the first pass: no change, `restoration-incomplete`, status 3, the missing copy named with the manual steps | AC6 |
| An orphan set beside a readable finished transaction and standalone evidence of item 2 | Only the orphan set is pending; the finished transaction stays listable and the standalone evidence keeps its own cleanup | AC6 |
| The orphan set archived by hand, then `status` | `pending_in_root` false; the archive location excluded from engine inventory and cleanup; the person's before-and-after inventory shows every other entry unchanged | AC6 |
| Two orphan sets, one archived by hand | `pending_in_root` still true; the refusal diagnostics and `recover`'s report name only the other set; the inventory comparison shows the archived set moved unchanged | AC6 |
| Record and transaction directory lost, a lone `a.release-handoff.<id>.bat` assigning `release_transaction` | A transaction handoff without a readable record: pending under Q09, named, never listed as an ordinary build's handoff | AC6 |
| An `a.release-handoff.<id>.bat` whose assignments cannot be decoded | Reported, never listed, counted as pending | AC6 |
| Snapshot marker or valid release is the newest tag by creation date, `crel` | Neither touched | AC6 |
| `v2.3.1-SNAPSHOT` reachable with commits after it | Commit count from the selector, never `SNAPSHOT` | AC6 |
| `uver 0.15.0-SNAPSHOT` in a linked worktree while `brel` on `main` creates `v0.15.0`, both orders | The repository mutex orders the decisions: a tag created first refuses the snapshot as reserved under the mutex; a snapshot published first leaves the release free to proceed | AC7 |
| A standalone `uc` after a crash left a pending record and a dead process owner | `uc` acquires the dead lock, finds the pending record on admission and stops with status 2 | AC7 |
| A second compare-and-swap creating an existing `refs/tags/v0.15.0` | Refused by Git; the transaction restores what it wrote | AC7 |
| Two projects release at once | Both proceed; each handoff and record in its own artifact home | AC7 |
| Handoff with a title holding `%PATH%`, `!x!`, `&`, quotes | Values reach `build.bat` unchanged in both expansion modes; nothing executes | AC7 |
| `br` and `brel` | Same command | AC8 |
| `b` from a project subfolder, `PRJ_DIR` naming another project | The root is discovered from the current directory; that root's `build.bat` runs | AC8 |
| `b` outside any worktree | Refused before any build, naming the directory | AC8 |
| `b` at a worktree root without `build.bat` | Refused, naming the missing file | AC8 |
| `b -k "x y"` through the alias | Arguments reach `build.bat` unchanged; output live; `build.bat`'s status returned unchanged | AC8 |
| `b` on a snapshot | No version change | AC8 |
| `uver minor` after valid `v0.15.0` | `0.16.0-SNAPSHOT` in every source form; subject `chore(release): prepare for new '0.16.0-SNAPSHOT'`; tags unchanged; notes kept | AC8 |
| `snapshot --non-interactive` without a level | Status 2; nothing written | AC8 |
| Snapshot from `0.15.0` with only unvalidated `v0.15.0` | Status 2 naming it | AC9 |
| From `0.15.0-SNAPSHOT` with no tag, run `uver 0.15.1-SNAPSHOT` | Committed | AC9 |
| `uver minor` from `0.14.1-SNAPSHOT`, then again from `0.15.0-SNAPSHOT`, `v0.14.0` the last release | `0.15.0-SNAPSHOT`, then status 2: not higher than the current version | AC9 |
| Target core reserved by tag `0.16.0` | Status 2 | AC9 |
| `uver patch` with no reachable release, from `0.0.1-SNAPSHOT`, and `uver minor` from `0.0.1-SNAPSHOT` | Status 2 for the first, not higher; `0.1.0-SNAPSHOT` for the second | AC9 |
| `version.txt` `0.14.0` with `v0.14.0` and `v0.15.0` reachable, `uver patch` | Base `v0.15.0`; `0.15.1-SNAPSHOT` | AC9 |
| Snapshot on a detached HEAD or during a rebase | Status 2 before any write | AC9 |
| Snapshot payload of one line | Title replaced, notes kept | AC9 |
| Console snapshot, empty title answer and empty first note line | Title and notes kept | AC9 |
| Snapshot payload whose first line is blank | Status 2 before any write | AC9 |
| Console title answer with a leading and a trailing space | Written as typed, both spaces kept | AC9 |
| Payload of one title line with a CRLF ending, and the same without an ending | Title replaced without the line ending; notes absent, so kept | AC9 |
| Payload with a nonblank title containing a tab, then note lines with a blank line between them | Title written with its tab; notes written verbatim, the blank line kept | AC9 |
| Payload whose first line holds only a tab | Status 2 before any write | AC9 |
| A supplied space-only or tab-only first note line in the console, then an empty line | Status 2 before any write, naming the notes; the notes are never cleared | AC9 |
| An empty first note line in the console | The notes kept | AC9 |
| Console title answer of three spaces, or of one tab | Status 2 before any write, naming the title | AC9 |
| Payload of a title line followed by two empty lines | Status 2 before any write, naming the notes | AC9 |
| A console snapshot with the tooling below the minimum locally and a satisfying tag only upstream, a title answer of three spaces; then the same with supplied whitespace-only notes, from the console or a payload; with a tooling of its own Git directory and with one sharing the project's | Status 2 naming the field; no fetch attempt, so no tag, private ref or fetched object; no project file written, in either layout | AC9 |
| The same minimum and upstream tag, both repository layouts, valid or kept notes, and either a valid console title or an empty console answer keeping it | One fetch attempt; each applicable prompt asked once, none again after the attempt or by the locked replan; with a shared common directory, the locked comparison uses the retained private view, deleted afterwards | AC9 |
| Dirty `version.txt` before `uver` | Status 2; nothing written | AC9 |
| Unrelated unstaged work during `uver` | Kept, outside the commit | AC9 |
| Snapshot commit fails | Owned changes restored; status 1 | AC9 |
| `build.bat snap patch` | Snapshot committed; gate and `post` skipped; status 0 | AC10 |
| `build.bat snap rel` or `snap prj_error` or `snap -k x` | Status 2 before any mutation | AC10 |
| `build.bat rel_title "X"` | Status 2 naming `version.txt` | AC10 |
| `build.bat prj_error` | Gate fails deliberately; a release is restored | AC10 |
| A later `b` in the same console after `b snap` | Gate runs | AC10 |
| `b snap` whose handoff cannot be called after the snapshot commit | Status 1 naming the handoff failure and the snapshot as committed; no gate | AC10 |
| Missing tooling, `build.bat -k x rel` | Refused before any Git change; `rel` found in second position | AC10 |
| Each outcome of the status table, its record present and readable | `status --invocation <id>` reports `found` with the matching outcome and normalized status; raw gate status in `gate_status` | AC11 |
| Invocation A refused while invocation B validates a release | `status --invocation A` answers `none`; B's success is never reported for A | AC11 |
| Invocation refused in preflight | `none`; no file created | AC11 |
| A refused attempt reusing the identifier of an earlier validated release | `pre` refuses the identifier with status 2; item 7 had already discarded it after `status` answered `found` | AC11 |
| Two attempts racing with one identifier, both having seen `none` | The second is refused under the lock before it writes a record and gets no admission file; it discards the identifier and never attributes the winner's `found` to itself | AC11 |
| Admitted attempt | Its admission file holds the transaction id; `status --invocation <id>` answers `found` for that same transaction; only then is the outcome attributed | AC11 |
| Lock contention or a refusal, both with status 1 or 2 | No admission file; nothing attributed | AC11 |
| `status --invocation <id>` answers `uncertain` before the build | Item 7 stops and reports the uncertainty and the root's pending state; it draws no new identifier | AC11 |
| Identifier with an uppercase letter | Status 2 | AC11 |
| No readable record holds the identifier, but an unreadable record or a retained lock without a record remains | `uncertain`; `pending_in_root` true | AC11 |
| Build status 0, then `status --invocation <id>` answers `none` after a cleanup elsewhere | Reported as missing proof, never as validated | AC11 |
| Pending `unvalidated` release, then `b` | Build runs with one warning naming the release and `post --transaction` or `crel` | AC12 |
| Pending release, then `brel` or `uver` or `b snap` | Status 2 before any mutation | AC12 |
| Pending release, then `cleanup` | Its files are not listed | AC12 |
| Restored release kept only for cleanup, then `brel` | Not blocked | AC12 |
| Validated interactive release, user answers yes | Exactly this transaction's files deleted | AC13 |
| Non-interactive validated release | Files listed by path with total size; nothing deleted | AC13 |
| `cleanup --listing list-a7c19e02`, a listed file changed, then `cleanup --listing list-a7c19e02 --accept` | That transaction's deletion stops at the changed file, named; its remaining files and record kept; the other transactions of the listing deleted; a fresh listing offers the rest | AC13 |
| A stop after `record.json` is deleted, before the empty transaction directory is removed | An empty `a.release-transaction.<id>/` remains, never pending by itself; counted and listed as residue | AC13 |
| A stop between creating a transaction directory and writing its first record | The same empty directory, counted and listed as residue | AC13 |
| A file arrives in an evidence directory before its `manifest.json` is deleted | That transaction's deletion stops; the manifest and the record kept | AC13 |
| A deleted evidence copy recreated under the same name before the `manifest.json` is deleted | Found by the relisting; that transaction's deletion stops; the manifest and the record kept | AC13 |
| An evidence directory naming the id recreated before `record.json` is deleted | The record kept; that transaction's deletion stops | AC13 |
| A file created after the manifest's deletion, before the evidence directory's removal | The nonrecursive removal fails; the file kept; the directory pending under Q09 and named | AC13 |
| An empty transaction directory listed, then accepted | Removed nonrecursively after the identity, emptiness, lock and evidence checks | AC13 |
| The listed empty directory replaced by a new one of the same name before acceptance | Skipped and named: its identity changed | AC13 |
| A file added to the listed empty directory before acceptance | Skipped and named; the directory pending under Q09 | AC13 |
| An empty `a.release-transaction.<id>/` beside a transaction handoff of the same id | Not residue: pending under Q09 with the handoff, never listed | AC13 |
| A lists X with `list-a7c19e02`, B lists X and Y with `list-5d30b4f8`, A accepts `list-a7c19e02` | At most X deleted; Y kept | AC13 |
| B lists with A's live handle `list-a7c19e02` | Status 1; nothing remembered; A's listing unchanged | AC13 |
| A accepts `list-a7c19e02` twice | The second acceptance fails closed; nothing deleted | AC13 |
| Two acceptances of `list-a7c19e02` racing | One claims the listing under the lock; the other fails closed before deleting anything | AC13 |
| A stop after the first deletion of an accepted listing, then a second acceptance with the same handle | Fails closed: the listing was consumed before the first deletion; a fresh listing with a fresh handle offers what remains | AC13 |
| `cleanup --listing list-0b6d2c91 --discard` | Listing retired, handle consumed, nothing deleted | AC13 |
| Any listing | Never lists the live listing records, the registry of consumed handles or an admission file | AC13 |
| Interactive validated release, the person answers yes | `post`'s own offer deletes its transaction's files although its build owner is still alive | AC13 |
| A listing with a consumed handle | Status 1: handles are single-use | AC13 |
| `cleanup` during a `build.bat snap`, between the snapshot commit and the handoff write, and between the handoff write and its call | The snapshot's record and handoff are not listed: its build owner lives | AC13 |
| A stop inside an evidence directory deletion after some copies, then after the manifest but before the empty directory | First: the manifest still ties it to its finished owner; next cleanup resumes. Second: the empty directory is residue, removed with a notice | AC13 |
| Acceptance of a listed file whose transaction became pending since the listing | Skipped and named | AC13 |
| `cleanup --accept` without a handle, or with a handle that has no listing | Status 1; nothing deleted | AC13 |
| Evidence deletion fails midway | Record kept; transaction still finished and not blocking; next cleanup resumes | AC13 |
| Ordinary build handoff while its build still runs | Not listed | AC13 |
| Effort `a.build-release-lifecycle.tmp.x.md` present | Never listed, never deleted | AC13 |
| Missing tooling, direct `build.bat` | One warning; version from `version.txt`'s first word; build runs | AC14 |
| Missing tooling, direct `build.bat`, gate status 4 | 4, unmapped: no launcher runs | AC14 |
| Missing tooling, direct `build.bat rel` | Non-zero before any Git change, naming the missing folder | AC14 |
| Red result, then `post --transaction <id> 0` | Status 2; nothing validated | AC15 |
| Build killed before `post`, `post --transaction <id> 0` | Status 2: no recorded result; only `recover` applies | AC15 |
| Intact record without a gate result | Validation refused; checked recovery allowed | AC15 |
| Record removed by hand | `post` and `recover` change nothing and claim no success | AC15 |
| Interruption between the tag replacement and the completion record, then retry | `validated`, status 0, no second replacement | AC15 |
| Notes holding a whole `Release tooling: x` line | Status 2 before any write | AC16 |
| Notes holding a standalone `[valid]` line | Status 2 before any write | AC16 |
| Every prepared and finalized annotation the engine writes | Unvalidated, then validated, by item 2's classifier | AC16 |

## File-based IO cost of the release lifecycle

A release reads the inputs of items 2 and 4 twice, once in preflight and once
under the lock, with one status listing of the project and one of the tooling;
git-cliff output stays in memory as item 4 designed. Its writes are the
evidence copies of both domains, one atomic write per owned file, a handful of
Git objects, three compare-and-swap ref updates at most, and a few atomic
replacements of a small record. `post` reads the record, the owned files and
two status listings. No path walks a directory tree beyond the artifact home's
top level, which the inventory lists once. The conditional tooling fetch, at
most once per invocation, is the engine's only Git remote operation; item 3's
git-cliff download in check 9, when the pinned binary is not cached, is the
only other network access.

## Design decisions for the build release lifecycle

The user decided Q01 to Q03 on 2026-12-16, Q04 to Q09 on 2026-12-17, Q10 to
Q12 on 2026-12-18, Q13 to Q15 on 2026-12-19, Q16 to Q24 on 2026-12-20 and Q25
to Q29 on 2026-12-21, each after an explanation that followed a review
convergence (rounds 4 and 8). Review rounds 5 to 8 checked Q01 to Q24, and
rounds 9 and 10 checked all 29; both converged. Every choice is the
recommended option; Q02 and Q13 carry the user's qualifications. The question
blocks, with their full options, arguments and dated decision records, are
kept in the commit `docs(design): record pre-consolidation questions`.

| Question | Decision and reason | Integrated in | Rejected alternatives |
| --- | --- | --- | --- |
| Q01 | The release commit is a plumbing commit of exactly the planned bytes of the owned paths; the branch moves by compare-and-swap from the captured baseline and the owned index entries are compared and updated under Git's index lock; no commit hook runs, while `reference-transaction` can still refuse a ref write. The commit then holds only what the transaction owns | The release commit built from the enumerated paths; Snapshot writes, commit and restoration | `git commit --only` with hooks (B: a hook can rewrite, stage or fail after the writes, so the commit can differ from the plan); hooks run as checks (C: reimplements Git's hook invocation) |
| Q02 | A read-only readiness check in the preflight: the identities resolve and, when commits are signed, the signing program and key are found. User qualification: when no scope of the effective Git configuration mandates commit signing, `pre` runs no signing check, needs no agent and makes an unsigned commit | Checks of the release preflight and their order (check 10) | Signing a throwaway object (A: an extra signing operation per run, which may prompt); no check (B: every missing agent costs a full preparation and restoration); never signing (C: overrides the user's policy on `main`) |
| Q03 | Release tags are unsigned in v0.14.0; a configuration that requires signed tags (`tag.gpgSign`, `tag.forceSignAnnotated`) refuses the release before any write; snapshots are not affected. Signed tags wait until item 2's reader can skip a signature | Checks of the release preflight and their order; The annotated tag, its message and its trailer | Unsigned with a report (A: the override is reported only after the tag exists); signing when configured (B: changes item 2's reader and needs the agent at `pre` and `post`) |
| Q04 | Item 7 reads the outcome through the read-only `status --invocation <id>` over the transaction record, with a fresh single-use identifier per attempt, a caller-owned admission file and the conservative `uncertain` and `none` answers beside `pending_in_root`. The record is already the authority on the outcome | The status command and the outcome item 7 reads; Commands, operation tokens and options of the lifecycle | A fixed outcome file (B: written against item 1's rule on a refusal, or stale after a silent run); a reserved stdout line (C: mixed with the gate's output; a crash and a refusal look alike) |
| Q05 | The handoff assigns `release_transaction` and a random gate token; the record keeps the token's SHA-256 and the build owner; `build.bat` runs under `setlocal` in its own build-scoped command processor; a first gate result needs the token from the same build owner, and `post --transaction <id>` only continues a recorded result | Binding the gate result to its build; The handoff batch file written by pre; Recording the first gate result | The id passed explicitly (B: the handoff form becomes the retry form, which must never record a first result); id and `setlocal` only (C: a second window can record a first result during the gate) |
| Q06 | `post --transaction <id> <status>` retries finalization with the recorded green result after rerunning every identity check; `recover` (`crel`) takes no choice and rolls back what is still owned, validating only when the owned valid tag is already in place. Finishing and cancelling stay two explicit acts | Finalization failures and idempotent retries; The recover command, crel and the abandoned lock | `recover finish` and `recover cancel` (B: a choice in a prompt-free recovery); `recover` retrying first (C: `crel` could validate a release meant to be cancelled) |
| Q07 | A conflict known before the first change, a possibly applied write holding a third value included, stops every change: `restoration-incomplete`, status 3, expected and found values, manual steps, the person's edit kept; a late conflict or I/O error stops further writes and records which elements are back; no reset, clean, stash or prompt | Conflict checks per owned element; Restoration rebuilt from persisted evidence | Restoring every non-conflicting element (B: the branch can move back while a file keeps release bytes); asking in a console (C: the requirement makes recovery prompt-free) |
| Q08 | The operation lock stays retained until the transaction is finished, a run ending pending saving a fresh capability; the writers of items 2 and 4 check for a pending lifecycle record on admission, which covers a crash while a process held the lock; every visible write is recorded as an intent first | Lock ownership across the pre, post and recover processes; Intents before every visible write; Pending, finished and what blocks | Releasing the lock after every run (B: `uc` could rewrite a pending release's `CHANGELOG.md`); releasing it with writer checks only (C: two mechanisms for one rule) |
| Q09 | An unverifiable record, lifecycle evidence without a readable owner record, a transaction handoff without its record and a retained lock naming no readable record are pending: releases and snapshots refused before any write, each file named, never listed for cleanup, `status` answering `uncertain` | Pending, finished and what blocks; The status command and the outcome item 7 reads | Ignoring them with a warning (B: a new release could overwrite files whose originals only that evidence holds); blocking only a matching version (C: an unreadable record names nothing) |
| Q10 | `record.json` and `tag-message.txt` sit in `a.release-transaction.<id>/`; the handoff and the version and changelog evidence of items 2 and 4 stay at the top of the artifact home, owned by the transaction id; the listing joins them by verified owner and project root | Transaction identity, files and states; Inventory, listing and the counting line | Everything in the transaction directory (B: changes items 2 and 4's evidence allocation and scan); flat top-level files (C: no grouping) |
| Q11 | Every ordinary build's `pre` writes its own `a.release-handoff.<id>.bat` under a fresh invocation id, kept until a confirmed cleanup; its first line names its build owner, listable once that owner is proved dead; each build prints the counting line and never asks | The handoff batch file written by pre; Inventory, listing and the counting line | One fixed handoff per worktree (B: concurrent builds call each other's parameters); one per console (C: process identities in file names) |
| Q12 | `cleanup --listing <handle>` lists and remembers under a handle the caller chooses; `--accept` claims and consumes that listing under the operation lock before deleting at most its files; `--discard` retires it; a handle binds once, a colliding listing is refused, a replay or an `--accept` without a live listing fails closed; consumed handles stay as coordination state | The cleanup command and its listing binding; Commands, operation tokens and options of the lifecycle | Accepting the checkout's last listing (A: overlapping flows can delete a file never shown); the caller passing paths (B: long command lines, paths never shown); a printed token (C: rejected by item 4) |
| Q13 | The tooling version is the highest eligible stable release reachable from the tooling's HEAD, through item 2's selector, compared numerically with `[tooling] minimum-version`; an unreleased snapshot or unvalidated tag never counts. User qualification: checking its own tags is llm-shared's responsibility, so a stopping command that would stop on an unknown or lower version makes one tag fetch attempt from the remote `main` tracks, then compares again | Tooling identity, modified tooling and the minimum version | The `version.txt` token (B: a snapshot claims a release that does not exist); the minimum's tag as an ancestor (C: fails when that exact tag is not fetched) |
| Q14 | Below the minimum or with an unknown version, the writers (`pre` for a release and for `snap`, `snapshot`, `versions set`, `changelog`, `fixes init`, `fixes convert`) stop with status 2 before mutation; ordinary builds, reads, `status`, `cleanup` and the alias build route warn and trust no domain declaration; release `post`, its retry and `recover` run from record and evidence | Tooling identity, modified tooling and the minimum version | Every command stopping (B: a pending release cannot be recovered and `gv` fails); only the release stopping (C: a snapshot or `uc` could write with declarations the old tooling does not understand) |
| Q15 | The executable inputs are the `tools/release_workflow` package, the `tools` package file and the two launchers, ignored or not, bytecode caches excluded; the bootstrap resolves only `tools` from the tooling root, and the plan proves the set covers every module the engine loads | Tooling identity, modified tooling and the minimum version; Foundation changes required by the build release lifecycle | Every untracked file (B: a scratch file refuses every consumer release); the engine package only (C: an untracked launcher or package parent escapes) |
| Q16 | For llm-shared's own release, identity check 4 accepts the tooling's HEAD on the release commit only when its only parent is the captured HEAD and its tree differs only at the enumerated release paths, none an executable input; every other tracked path is compared with the start as Git sees it, no untracked executable input may appear, and the trailer keeps the describe value captured before the transaction | Identity checks before the valid marker; Tooling identity, modified tooling and the minimum version | A content digest of the executable inputs (B: does not prove the HEAD move is the owned one and misses the rest of the tracked content); a separate tooling clone (C: contradicts the requirement's own-launcher rule) |
| Q17 | `patch`, `minor` and `major` count from the highest eligible stable release reachable from HEAD, also above a release form's own token, and from `0.0.0` when none is reachable; a level whose result is not above the current version is refused; an explicit `X.Y.Z-SNAPSHOT` chooses any other higher target | Starting states, levels and targets of a snapshot | Incrementing the current core (B: skips a release that never existed); only explicit targets from a snapshot (C: widening always means typing a version) |
| Q18 | In a console without a payload, the snapshot asks for a title, then note lines until an empty line, an empty answer keeping each, answers taken as typed; a UTF-8 payload replaces them in both modes, a one-line payload keeping the notes and a blank first line refused; the notes are never cleared and no text passes through a batch argument | Replacing the title and notes of the next snapshot | Payload only (B: drops prompts the requirement lists); prompts only (C: automation cannot replace them) |
| Q19 | An ordinary build's gate status reaches the caller through `post` and the launcher's public statuses; a value above 3 or negative becomes 1 with the raw value in the diagnostics, with no exception in `build.bat` or the launcher | Output and statuses of the lifecycle commands | Raw status from `build.bat` (B: extra branching in every consumer `build.bat`); a launcher exemption (C: breaks item 1's public 0 to 3 contract) |
| Q20 | A repository mutex named from the common Git directory's identity makes each tag decision and its write one critical section, a snapshot's through the compare-and-swap that publishes its commit; locks are taken operation lock first; every ref write is a compare-and-swap | Serialization of release mutations within and across worktrees | Compare-and-swap only (B: the check of both spellings and the creation are not one step); a lock file in the common Git directory (C: engine state in `.git` and another abandoned-lock path) |
| Q21 | The engine's `build` handler discovers and validates the worktree root through item 1, checks `build.bat` and returns the root; the alias launcher's batch adapter calls `build.bat` in the caller's console, output live and status unchanged | Aliases and the build route of the alias launcher | The engine running `build.bat` as a child (B: a Python parent around every build); a batch-only macro (C: no root validation, against the shared-launcher rule) |
| Q22 | When the lock is retained by a handoff whose record is missing or unreadable, `recover` changes no project file and, in a console, removes that exact lock record after a confirmation and a reread under item 1's transition mutex; evidence stays, no restored release is claimed; the non-interactive form only reports | The recover command, crel and the abandoned lock | A removal option in both modes (B: automation can drop a lock no person looked at); manual removal only (C: hand edits with no checks) |
| Q23 | Every build, direct or aliased, runs in a dedicated build-scoped command processor that `build.bat` starts itself; while a result is awaited, `recover` and the retry refuse unless item 1's probe proves that owner dead, an unknown answer refusing too, with no inside exception, and the owner is proved dead again under the lock | Binding the gate result to its build; Ordering, root and environment of the consuming build; The recover command, crel and the abandoned lock | A live owner with an inside exception (A: a gate calling `recover` through another batch file rolls its own release back); no liveness rule (B: a live gate can be rolled back); a time lease (C: elapsed time proves nothing) |
| Q24 | An accepted cleanup deletes one transaction's files in a fixed order: handoff, tag message, evidence directories (copies, then `manifest.json`, then the directory), `record.json` last, then the empty transaction directory; the first discrepancy or failed deletion stops that transaction with its record kept; a fresh listing resumes | The cleanup command and its listing binding | Deleting `record.json` first (B: a leftover becomes orphan evidence that blocks every release); a trash directory (C: needs its own proof and recovery) |
| Q25 | When the tooling shares the project's common Git directory, the single fetch attempt writes into a namespace private to the invocation, used only for the minimum through the last minimum check and deleted afterwards on success and refusal; project tags, selections and the trailer never read it; crash residue is diagnostic only, removed by hand. Project tags then stay unchanged on every path | Tooling identity, modified tooling and the minimum version | A shared fetch into `refs/tags` (A: a refused run or a snapshot changes the project's tags); no fetch when shared (C: llm-shared's own release still stops when a tag was not fetched, against the Q13 qualification) |
| Q26 | A supplied whitespace-only title or supplied whitespace-only notes are refused with status 2 before any write, in the console and in a payload, naming the field, before any conditional tooling fetch; a zero-length answer and absent notes keep the value; nothing is trimmed | Replacing the title and notes of the next snapshot; Tooling identity, modified tooling and the minimum version (stopping-route table) | Keeping the value with a notice (B: reinterprets what was typed); writing a title of spaces (C: an unusable stored title) |
| Q27 | When no verified record can be recovered, only the person retires the residual set: after a complete reconciliation with independent evidence, with no build running and no lock retained, the whole set moves unchanged into a fresh `a.release-archive/<timestamp>-<id>/` that the engine's inventory and cleanup exclude, checked by a before-and-after inventory | The recover command, crel and the abandoned lock; Inventory, listing and the counting line | An engine `recover --retire-evidence` (B: engine code acting on evidence it cannot verify); deletion by hand (C: originals lost, a mistake cannot be undone) |
| Q28 | A verified empty transaction directory, with no evidence or transaction handoff of its id, blocks nothing and is counted and listed with its name, file-system identity and emptiness; an accepted listing removes it nonrecursively after the locked recheck of identity, emptiness, evidence and handoff; a replaced or repopulated one is skipped and named | The cleanup command and its listing binding; Inventory, listing and the counting line | Leaving it in place (B: empty directories accumulate unseen); automatic removal (C: a deletion without the go-ahead the requirement asks for) |
| Q29 | `tools/review_artifact_configuration.py` and `tools/review_exchange_models.py` join the executable inputs, bound from their exact paths before any of their code runs, with no fallback for a missing source and every alternative Python would resolve first fingerprinted as absent; the coverage proof fails when the import closure grows | Tooling identity, modified tooling and the minimum version; Foundation changes required by the build release lifecycle | An engine-owned reader of `.review-artifacts.ini` (B: two readers of one file to keep in agreement); moving the reader into the engine (C: the review tooling would depend on the release engine, outside item 5) |
