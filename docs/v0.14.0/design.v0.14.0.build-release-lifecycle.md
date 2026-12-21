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
each other. Whether they join the executable inputs or leave the engine's
runtime path is Q29. The set is complete only once the plan's coverage proof
passes, lazy and transitive local imports included, and every file in it is
covered by the preflight refusal and by the revalidation at `post`, also when
it appears during the gate.

A tracked edit to those two modules is already seen today, by the comparison of
every tracked path at `post` and, for a consumer, as a modified tooling. What
their absence from the executable inputs misses is the classification: for
llm-shared's own release, a difference in them counts as unrelated dirty work
instead of refusing the release under decision 32, and an untracked or ignored
alternative that Python would load in their place goes unseen. Should Q29 A be
chosen, as proposed, both files join the executable inputs and are bound
exactly:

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
  sharing the project's common Git directory, it is Q25's. The exact flags are
  the plan's.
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
keeps unchanged. Whether the attempt may add tags there, must use an isolated
view, or is skipped, is Q25. Should Q25 B be chosen, as proposed, the shared
case works as follows:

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
  target free locally is free upstream: no option of Q25 establishes that,
  since the attempt runs only when the minimum would stop.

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
who may retire the transaction's set after a complete reconciliation is Q27.
Should Q27 A be chosen, as proposed, the reference page adds these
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

The inputs are told apart as follows, whatever Q26 decides:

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
  2 before any write, under every option of Q26, and no route clears the notes.

A whitespace-only supplied value is a title made only of spaces and tabs, or
supplied notes whose every line is empty or whitespace only, such as a payload
whose title line is followed by blank lines. What it does is Q26. Should Q26 A
be chosen, as proposed, it is refused with status 2 before any write, in the
console and in a payload alike, naming the field.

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
a success; how the engine classifies it is Q28. That rule applies only to a
directory with no associated pending evidence and no transaction handoff of
the same id; it never extends to an unreadable directory, a directory holding
evidence or other files without a record, an empty directory beside evidence
or a transaction handoff of its id, or a retained lock, which stay pending
under Q09. Should Q28 A be
chosen, as proposed, an empty transaction directory is listed with its name,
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
  the same setup, with one call and each question asked once.
  Should Q25 B be chosen, the
  simulation also covers the private namespace: a successful locked replan, a
  changed tooling HEAD, a crashed invocation's namespace after an upstream
  deletion, named and never deleted, two concurrent invocations, the deletion
  on refusal and on a failed attempt, and unchanged project tags in a shared
  common directory.
- The import isolation is checked with an ignored root-level file named like a
  standard module, which never loads, and with a lazily imported helper, the
  modified-tooling opt-in given; an executable input that appears during the
  gate fails validation. Should Q29 A be chosen, it also covers both shared
  modules, a shadowing package directory with the consumer opt-in, an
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
| `tools/release_workflow/bootstrap.py` resolves only the `tools` package from the tooling root instead of putting the root at the front of the import path; should Q29 A be chosen, it also binds the two shared review modules from their exact source paths before any of their code runs | None for the commands; a root-level module shadowing a standard one no longer loads | Isolation tests with a root-level shadow module, and the Q29 A binding tests if chosen |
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
| Under Q29 A, if chosen: llm-shared's own `brel` with an uncommitted edit to `tools/review_exchange_models.py` | Status 2 under decision 32, even with `--allow-unrelated-dirty` | AC1 |
| Under Q29 A, if chosen: a consumer release with a tracked edit to `tools/review_artifact_configuration.py` and the modified-tooling opt-in | Proceeds; trailer `-dirty`; the report names the file | AC1 |
| Under Q29 A, if chosen: an ignored `tools/review_exchange_models/__init__.py`, consumer release with the opt-in | Status 2 naming the alternative | AC1 |
| Under Q29 A, if chosen: an ignored `tools/review_artifact_configuration/__init__.py` that writes a harmless marker file when it runs | Status 2 naming the alternative; the marker file never appears, also through the artifact-home lookup | AC1 |
| Under Q29 A, if chosen: `tools/review_exchange_models.py` missing, a sourceless `tools/review_exchange_models.pyc` beside it | Status 2 naming the missing source before either module runs; the bytecode never executed | AC1 |
| Under Q29 A, if chosen: an ignored `tools/review_artifact_configuration/__init__.py` appearing during the gate | Status 1, `unvalidated` | AC4 |
| Tooling below `minimum-version`, still below after the fetch attempt | `brel` status 2 naming both versions, the tooling path, the fetch result and the update; `b`, its `post` and the alias `build` route run with one warning and no fetch; `crel` on a pending release still recovers | AC1 |
| Tooling below the minimum locally, a satisfying release reachable after the fetch | One fetch, then the release proceeds; the trailer equals the `git -C <tooling> describe --tags --long --dirty --always` output captured after the fetch, whichever tag it names | AC1 |
| Same, the locked replan of a tooling with its own Git directory | No second fetch; the minimum holds against the tags then present | AC1 |
| Tooling below the minimum locally and satisfied after the fetch, a dirty managed path | One fetch, then check 7's refusal, since check 7 reads domain declarations | AC1 |
| Under Q25 B, if chosen: llm-shared's own `brel`, local tags below the minimum, a satisfying tag only upstream | One fetch into the invocation's private namespace; the preflight and the locked replan both pass from the kept private refs; the private refs deleted after the replan; project `refs/tags` unchanged | AC1 |
| Under Q25 B, if chosen: same, the tooling HEAD moved between the preflight and the locked replan | Reachability computed again at the new HEAD without a fetch; refused when the private tag is no longer reachable; the private refs deleted | AC1 |
| Under Q25 B, if chosen: a private namespace left by a crashed invocation, its tag since deleted upstream | Never used by a later invocation for version selection, whose minimum reflects the upstream deletion; named by that invocation's diagnostic with its owner proved dead; never deleted or listed by the engine | AC1 |
| Under Q25 B, if chosen: `status` in a linked checkout while another checkout's invocation holds a live namespace | The namespace named with its owner live; nothing deleted | AC1 |
| Under Q25 B, if chosen: two invocations fetching into one shared common directory | Serialized by the repository mutex; each reads and deletes only its own namespace | AC1 |
| Under Q25 B, if chosen: a refused run or a failed attempt after private refs were written | The invocation's private refs deleted; project tags unchanged | AC1 |
| Under Q25 B, if chosen: `uver patch` in llm-shared, below the minimum locally | Project tags unchanged after the snapshot, its base and target read from `refs/tags` only | AC9 |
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
| Under Q27 A, if chosen: the orphan set archived by hand, then `status` | `pending_in_root` false; the archive location excluded from engine inventory and cleanup; the person's before-and-after inventory shows every other entry unchanged | AC6 |
| Under Q27 A, if chosen: two orphan sets, one archived by hand | `pending_in_root` still true; the refusal diagnostics and `recover`'s report name only the other set; the inventory comparison shows the archived set moved unchanged | AC6 |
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
| Payload whose first line holds only a tab | Status 2 before any write, under every option of Q26 | AC9 |
| A supplied space-only or tab-only first note line in the console, then an empty line | The notes are never cleared; under Q26 A, if chosen: status 2 before any write, naming the notes | AC9 |
| An empty first note line in the console | The notes kept, under every option | AC9 |
| Console title answer of three spaces, or of one tab | Under Q26 A, if chosen: status 2 before any write, naming the title | AC9 |
| Payload of a title line followed by two empty lines | Under Q26 A, if chosen: status 2 before any write, naming the notes | AC9 |
| Under Q26 A and, for a shared common directory, Q25 B: a console snapshot with the tooling below the minimum locally and a satisfying tag only upstream, a title answer of three spaces; then the same with supplied whitespace-only notes, from the console or a payload; with a tooling of its own Git directory and with one sharing the project's | Status 2 naming the field; no fetch attempt, so no tag, private ref or fetched object; no project file written, in either layout | AC9 |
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
| A stop after `record.json` is deleted, before the empty transaction directory is removed | An empty `a.release-transaction.<id>/` remains, never pending by itself; its classification is Q28's | AC13 |
| A stop between creating a transaction directory and writing its first record | The same empty directory, classified as Q28 decides | AC13 |
| A file arrives in an evidence directory before its `manifest.json` is deleted | That transaction's deletion stops; the manifest and the record kept | AC13 |
| A deleted evidence copy recreated under the same name before the `manifest.json` is deleted | Found by the relisting; that transaction's deletion stops; the manifest and the record kept | AC13 |
| An evidence directory naming the id recreated before `record.json` is deleted | The record kept; that transaction's deletion stops | AC13 |
| A file created after the manifest's deletion, before the evidence directory's removal | The nonrecursive removal fails; the file kept; the directory pending under Q09 and named | AC13 |
| Under Q28 A, if chosen: an empty transaction directory listed, then accepted | Removed nonrecursively after the identity, emptiness, lock and evidence checks | AC13 |
| Under Q28 A, if chosen: the listed empty directory replaced by a new one of the same name before acceptance | Skipped and named: its identity changed | AC13 |
| Under Q28 A, if chosen: a file added to the listed empty directory before acceptance | Skipped and named; the directory pending under Q09 | AC13 |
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

## Open questions for the v0.14.0 build-release-lifecycle design

### Q01: How the release commit is written

Question description: the design builds the release commit with Git's
plumbing: a private index starts from the captured HEAD's tree, the owned paths
take their release blobs, a commit object is written, the branch moves by one
compare-and-swap, and only the owned index entries of the user's index change.
No commit hook runs. The legacy `update-version.bat` reset the whole index,
staged four fixed files and ran `git commit`, hooks included. The choice decides
what the release commit can contain, what happens to the user's unrelated
staged work, whether a consumer's hooks see the release commit, and whether the
branch move is ownership-checked.

Amended after design review round 1: the blobs are hashed from the planned
bytes, after the working files are checked against them, so a concurrent edit
is never committed; the owned index entries are compared with their baseline
under Git's index lock; the bypassed hooks are named (`pre-commit`,
`prepare-commit-msg`, `commit-msg`, `post-commit`), while
`reference-transaction` still runs. `git commit` also checks the previous tip,
but against whatever HEAD holds, not against the captured baseline.

#### BBQ for Q01

A notary seals a folder of exactly the pages listed on the deed. One way is to
copy the listed pages into a fresh folder and seal it at the counter, checking
that nobody swapped the register entry meanwhile. The other way is to hand the
office's shared tray to the clerk, whose assistants may add a page or refuse
the seal at the last minute. In this picture: the listed pages are the owned
paths, the fresh folder is the private index, the seal is the commit object,
the register entry is the branch ref moved by compare-and-swap, the shared tray
is the user's index, and the clerk's assistants are the consumer's commit hooks.

#### Options for Q01

- Option A: plumbing commit of the enumerated paths, compare-and-swap branch
  move, owned index entries updated, no hook (the design).
  - pro: the commit holds exactly the planned paths, whatever else is staged.
  - pro: the branch moves only if nobody moved it, which the recovery's
    ownership checks rely on.
  - pro: no commit hook can add or rewrite files after the version writes; the
    `reference-transaction` hook can still refuse a ref write, handled as a
    failed write.
  - con: a consumer's `pre-commit` or `commit-msg` hook never sees the release
    commit.
  - con: more Git operations to implement and simulate.
- Option B: `git commit --only -- <owned paths>`, hooks included.
  - pro: standard porcelain; hooks run as for any commit.
  - con: a hook can rewrite or stage files, or fail, after the version and
    changelog writes, so the commit can differ from the plan.
  - con: the tip check compares with HEAD at commit time, not with the
    baseline the preflight captured.
- Option C: plumbing commit as in A, and the consumer's hooks run as checks
  only, a failure restoring the release.
  - pro: honors hook policies as validations.
  - con: reimplements Git's hook invocation; a hook written to fix files sees
    changes that are never committed.

#### Recommended option for Q01 (with arguments for this choice)

Option A: the requirement asks to commit only the enumerated release paths, to
keep unrelated staged changes out of the release and in their own state, and to
return the branch only when it still points at the release commit. Only a
plumbing commit with a compare-and-swap gives all three without depending on
what a consumer's hooks do. The version files and the changelog are generated
and checked by the engine itself, so a hook adds no check the release lacks.

#### Answer to Q01: option A (with reason why it must be accepted as the answer)

Option A: it is the only option where the release commit provably equals the
planned write set, the user's index survives untouched outside the owned paths,
and the branch move carries the ownership proof the recovery needs.

User decision: confirmed — A: plumbing commit of exactly the planned bytes of
the owned paths, branch moved by compare-and-swap from the captured baseline,
owned index entries compared and updated under Git's index lock; no commit
hook runs, while `reference-transaction` can still refuse a ref write.
Recorded 2026-12-16 at the round 4 convergence gate, after the explanation;
the user chose the recommended option without amendment.

### Q02: How commit signing readiness is checked before the first write

Question description: the engine keeps the user's Git configuration, so
`commit.gpgsign` applies to the release and snapshot commits. On llm-shared's
maintainer machine signing uses SSH through an agent that is not always
loaded, and a commit then fails. The first version of the design signed a
throwaway, unreferenced commit object in the preflight. The alternatives are
to let the real commit fail and restore, never to sign, or to check readiness
without signing anything.

Amended after design review round 1: the reviewer recommended option B with a
read-only identity and signing configuration check, since a throwaway
signature writes an object and may prompt twice. That check is option D below,
now recommended and integrated in the design's preflight.

#### BBQ for Q02

Before cooking a banquet, a chef can strike a match to check the stove lights,
look that the gas valve is open and the pilot flame burns, start cooking and
discover at the last step that the stove is dead, then throw the half-cooked
dishes away and clean up, or decide never to use the stove. In this picture:
the match is the throwaway signed commit object, looking at the valve and the
pilot flame is the read-only readiness check, the dead stove is a missing
signing key or agent, the half-cooked dishes are the version and changelog
writes that a restoration puts back, and never using the stove is writing
unsigned commits.

#### Options for Q02

- Option A: sign a throwaway commit object in the preflight when the
  configuration signs commits (the first version of the design).
  - pro: the common failure stops before any project write, with nothing to
    restore and no evidence left for cleanup.
  - con: one unreferenced object in the object store until Git prunes it, and
    one extra signing operation per release or snapshot, which may prompt.
- Option B: no check; a signing failure at the commit is restored at once.
  - pro: no extra object and no extra signing.
  - con: every missing agent costs a full preparation, a restoration and
    leftover evidence.
- Option C: never sign release and snapshot commits.
  - pro: no signing dependency in automation.
  - con: overrides the user's policy on `main`, where every other commit is
    signed.
- Option D: a read-only readiness check in the preflight: the author,
  committer and tagger identities resolve, and when commits are signed the
  signing program and the configured key are found (the SSH key held by the
  agent, the OpenPGP secret key listed with its agent running); the real
  commit is signed, with every prompt suppressed in the non-interactive form,
  and a failure restores (added after design review round 1, now the design;
  amended after round 2: a listed OpenPGP key with a running agent can still
  need a passphrase entry, so the check is an early refusal of the common
  cases, and the unattended signing itself fails without prompting).
  - pro: catches the common missing-agent case before any write, with no
    object written and no prompt.
  - pro: also catches a missing identity when signing is off.
  - con: a readiness check can pass while the real signature still fails, for
    example on an expired key or an uncached passphrase, which the restoration
    then handles.

#### Recommended option for Q02 (with arguments for this choice)

Option D: it keeps the user's signing policy and turns the most likely late
failure into an early refusal, like A, without writing an object or risking a
hidden prompt. The rare failure it cannot foresee is still restored at once.

#### Answer to Q02: option D (with reason why it must be accepted as the answer)

Option D: the release keeps signed commits where the user signs, a missing
agent or identity is reported before the engine touches anything, no check
ever prompts, and an unattended signing never waits for an answer.

User decision: confirmed — D, with the user's qualification: when no scope of
the effective Git configuration (system, global, repository or worktree)
mandates commit signing, `pre` runs no signing check, needs no agent and
proceeds unimpeded with an unsigned commit; only the identity resolution,
which every commit needs, applies. Recorded 2026-12-16; the design's preflight
step 10 now states this explicitly.

### Q03: Whether release tags are signed

Question description: item 2's tag reader classifies the whole `%(contents)` of
a tag. A signed annotated tag stores its signature block after the message, so
a signed engine tag would end with the signature after `[valid]` and classify
as ambiguous. The first version of the design wrote release tags unsigned even
when `tag.gpgSign` was set, with the release report saying so. Today no tag of
llm-shared is signed and `tag.gpgSign` is not set, but a consumer might set it.

Amended after design review round 1: the reviewer recommended option C when
tag signing is required and unsigned tags otherwise, since overriding a
signing policy is a choice that must be explicit before mutation and the
observation about this checkout does not establish every consumer's policy.
The design now refuses the release before any write when `tag.gpgSign` or
`tag.forceSignAnnotated` asks for signed tags, and writes unsigned tags
otherwise.

Amended after design review round 2: the refusal is scoped to the operation
that writes a tag, the release; a snapshot shares the identity and
commit-signing checks and ignores the tag settings.

#### BBQ for Q03

A library stamps "approved" as the last line of a card, and its sorting machine
reads the last line to file the card. If a signature is stapled below the
stamp, the machine no longer sees "approved" last and files the card as
doubtful. One can leave signatures off, teach the machine to skip the
signature, or refuse to issue cards when someone asks for signatures. In this
picture: the card is the tag annotation, the stamp is `[valid]` after the
trailer, the stapled signature is the tag signature block, the sorting machine
is item 2's classifier, and asking for signatures is `tag.gpgSign`.

#### Options for Q03

- Option A: release tags always unsigned in v0.14.0; the release report names
  the override when `tag.gpgSign` is set; signed tags deferred (the first
  version of the design).
  - pro: item 2's classifier stays as shipped; finalization needs no second
    signature and no agent at `post`.
  - con: a consumer that signs tags gets unsigned release tags, the override
    reported only after the tag exists.
- Option B: sign when configured; item 2's reader drops the signature block
  before classifying; finalization signs the new tag object again.
  - pro: honors the signing policy and gives signed provenance.
  - con: changes item 2's shipped reader; needs the agent at both `pre` and
    `post`, so a green gate can end `unvalidated` for a missing agent.
- Option C: refuse the release before any write when `tag.gpgSign` or
  `tag.forceSignAnnotated` asks for signed tags; write unsigned tags otherwise;
  snapshots, which write no tag, are not affected (now the design).
  - pro: never overrides a signing policy; the shipped classifier and a
    finalization that needs no signing stay as they are.
  - con: blocks consumers that sign tags until a later version adds signed
    release tags.

#### Recommended option for Q03 (with arguments for this choice)

Option C: the classifier contract of item 2 is settled and a second signing at
`post` would add a failure mode right after a green gate, so release tags stay
unsigned; but a consumer that asked for signed tags is told before anything is
written instead of discovering an override afterwards. Signed tags can come
later with a signature-aware reader.

#### Answer to Q03: option C (with reason why it must be accepted as the answer)

Option C: every engine tag stays classifiable by the shipped reader, and no
signing policy is ever overridden: a consumer that requires signed tags gets a
clear refusal before mutation.

User decision: confirmed — C: release tags are unsigned in v0.14.0; a release
whose configuration requires signed tags (`tag.gpgSign` or
`tag.forceSignAnnotated`) is refused before any write; snapshots are not
affected; signed tags are deferred until item 2's reader can skip a signature.
Recorded 2026-12-16 after the user asked why the tag is not signed and was
shown the signature block after `[valid]` and the second signature `post`
would need; the user's configuration sets no tag signing, so C refuses nothing
there.

### Q04: How item 7 reads the machine-readable release outcome

Question description: Q03 of the requirement asks for a machine-readable
outcome that item 7 reads without parsing messages, and silence must prove
nothing. The design keeps the outcome in the transaction record and adds a
read-only `status` command. Alternatives are a fixed outcome file or a
reserved stdout line.

Amended after design review round 1: comparing the latest transaction id
before and after a build cannot establish ownership, since another invocation
can complete a release in between. Option A now keys `status` to one
invocation: item 7 chooses its own identifier, passes it with
`--invocation <id>` through `build.bat rel` to `pre`, which records it only if
a transaction starts, and reads `status --invocation <id>`, which answers
`found` with the outcome, `unverifiable`, or `none` (refused before the first
write, or a finished record removed by a confirmed cleanup; nothing pending,
never a success).

Amended after design review round 2: a refused attempt that reused the
identifier of an earlier success would read that success, and a missing match
alone cannot prove that nothing is pending. Identifiers are now fresh per
attempt (item 7 draws at least 16 random lowercase hexadecimal digits and
discards one that `status` already answers for), lowercase only so no Windows
case alias exists, and refused by `pre` when any record already holds them,
checked again under the lock before the record is written. `status` answers
`found` only for exactly one readable record, `uncertain` when unreadable
records, orphan evidence or a retained lock without a record remain, and
`none` only for an absence of matching proof, never claiming that nothing is
pending; every answer carries the root's own `pending_in_root`.

Amended after design review round 3: redrawing on any answer but `none` would
loop forever while an unreadable record remains, and the loser of a race on
one identifier could read the winner's `found`. Item 7 now redraws only on a
definite collision (`found`) and stops on `uncertain`; it passes a
caller-owned `--admission-file <path>`, which `pre` creates exclusively with
the transaction id right after writing the record, and attributes an outcome
only when that file names the same transaction `status` reports. A refusal, a
lock contention or a lost race leaves no admission file.

#### BBQ for Q04

After sending a parcel, a sender can look the parcel up in the carrier's
tracking system by the reference the sender wrote on it, read a note the
courier pins on the door, or listen for the courier shouting the result in a
noisy street. A missing entry for that reference means the parcel never left;
an old note on the door may belong to a neighbour's parcel; a shout can be
drowned or mimicked. In this picture: the tracking system is the `status`
command over the transaction records, the sender's reference is the caller's
invocation identifier, the pinned note is a fixed outcome file, and the shout
in the street is a stdout line mixed with the gate's output.

#### Options for Q04

- Option A: a read-only `status --invocation <id>` reporting the outcome of the
  transaction that recorded the caller's fresh, single-use identifier, with
  conservative `uncertain` and `none` answers, and a caller-owned admission
  file proving which caller was admitted (the design, amended after design
  review rounds 1 to 3).
  - pro: a refused preflight still creates nothing, as item 1 requires.
  - pro: a run that stopped silently leaves a pending state, never a success,
    and neither another invocation's release nor an earlier attempt with a
    reused identifier ever answers for this one.
  - con: item 7 must generate, check and pass an identifier, and `none` cannot
    tell a refusal from a record a person cleaned up; neither is a success,
    and the root's pending state is reported beside it.
- Option B: a fixed `a.release-outcome.json` replaced by every release run.
  - pro: one file read.
  - con: either written when the preflight refuses, against item 1's rule, or
    stale after a refused or silent run unless written first as in progress.
  - con: one more engine file for the cleanup rules.
- Option C: a reserved outcome line on `post`'s stdout.
  - pro: no extra call.
  - con: mixed with the gate's own stdout, which could print the same line;
    a crash and a refusal look alike.

#### Recommended option for Q04 (with arguments for this choice)

Option A: the record is already the authority on the transaction, so reading it
through `status` adds no second source of truth, keeps refused runs free of side
effects, and turns silence into a visible pending state. Keying it to the
caller's own identifier makes the answer belong to exactly one invocation.
Attribute the outcome only when the caller's admission file and the status
result name the same transaction.

#### Answer to Q04: option A (with reason why it must be accepted as the answer)

Option A: it is the only carrier that never reports a stale, borrowed or
mimicked outcome and never writes a file for a release that did not start.

User decision: confirmed — A: item 7 reads the outcome through the read-only
`status --invocation <id>` command over the transaction record, with a fresh
single-use identifier per attempt (drawn again only after `found`, stopping on
`uncertain`), a caller-owned admission file proving which caller was admitted,
and the conservative `uncertain` and `none` answers beside `pending_in_root`;
no fixed outcome file and no reserved stdout line. Recorded 2026-12-17, with
no amendment, after the explanation followed one unattended release through
each option: a status 1 that can mean restored, unvalidated or unresolved, a
silent stop during the gate, a refused preflight and another invocation's
release.

### Q05: How post receives and trusts the transaction id

Question description: `pre` and `post` exchange a transaction identity through
the launcher handoff, and an ordinary build must never consume a release even
with inherited variables. The design has the handoff assign
`release_transaction` (empty for an ordinary build) and `post` read it, and it
adds `setlocal` to the consuming `build.bat` contract so the variable ends with
the build. The retry form `post --transaction <id>` never records a first gate
result.

Amended after design review round 1: environment assignment and `setlocal`
control a value's lifetime but do not prove which process supplied a result;
a second window could pass the public transaction id and call `post 0` while
the real gate runs. Option A is now strengthened with a live build binding:
the handoff also carries a random gate token whose digest the record keeps,
and `pre` records the build owner, the command processor that runs
`build.bat`; a first result needs both the token and the same build owner.
How recovery waits for a live build is Q23.

Amended after design review round 2: with Q23 option D, the build owner is a
dedicated build-scoped command processor for every build, direct calls
included; a first result still needs both that owner and the token, and the
retry stays limited to a recorded result.

#### BBQ for Q05

A cloakroom gives each guest a ticket for this evening only, and the ticket is
torn when the guest leaves the building. A guest could instead write the coat
number on the coat-check form each time, or the cloakroom could also check that
the same person hands back the ticket. In this picture: the ticket is the gate
token assigned by the handoff, the coat number is the public
`release_transaction`, leaving the building is the end of `build.bat` under
`setlocal`, writing the number on the form is an explicit `--transaction`
argument in the build file, and checking the person is the binding to the
build owner, the command processor that ran `pre`.

#### Options for Q05

- Option A: the handoff assigns `release_transaction` and a gate token, `post`
  reads both, the record holds the token's digest and the build owner, and
  `build.bat` runs under `setlocal`; a first result needs the token from the
  same build owner (the design, strengthened after design review round 1).
  - pro: keeps the requirement's `post` call unchanged; every `pre` reassigns
    the variables, and `setlocal` ends them with the build.
  - pro: a second window has another build owner and no token; a surviving
    console lost the token with `setlocal`.
  - con: relies on the documented `setlocal` rule in every consumer, and on a
    process ancestry lookup.
- Option B: `build.bat` passes the id explicitly to `post`.
  - pro: visible in the build file; `post` reads no environment.
  - con: changes the documented call, and the handoff form becomes the same
    command as the retry form, which must never record a first result.
- Option C: the transaction id and `setlocal` only, without a token or a build
  owner (the first version of the design's option A).
  - pro: the smallest mechanism.
  - con: the public id lets a second window record a first result while the
    real gate still runs.

#### Recommended option for Q05 (with arguments for this choice)

Option A: every `pre` assigns the variables, so no inherited value survives a
build, and `setlocal` ends them with the build, interruptions included. The
token proves the result comes from inside that build's scope, and the build
owner proves it comes from the same command processor, so neither another
window nor a console that survived an interruption can record a first result.

#### Answer to Q05: option A (with reason why it must be accepted as the answer)

Option A: it meets the inherited-variable and interruption rules and binds the
first result to the build that ran the gate, with one `setlocal` line that item
6's template installs.

User decision: confirmed — A: the handoff assigns `release_transaction` and a
random gate token, `post` reads both, the record keeps the token's SHA-256 and
the build owner, and `build.bat` runs under `setlocal` in its own build-scoped
command processor; a first gate result needs the token from the same build
owner, and the retry form `post --transaction <id>` only continues a recorded
result. Recorded 2026-12-17, with no amendment, after the explanation followed
a second window calling `post 0` during the gate, inherited variables in an
ordinary build and a console left after an interrupted build through each
option. The dedicated build owner for every build follows Q23's proposed
option D, still undecided: a different Q23 choice needs this answer reconciled.

Covered correction after design review round 5: Q23 was decided D on
2026-12-20, so the dependency noted above is closed and this answer needs no
reconciliation. A dead build owner permits recovery only, never the submission
of a missing first result by a retry. Any earlier wording that allowed a caller
inside the build owner to recover is superseded by Q23 D, which has no such
exception.

### Q06: How a green-gated release is finished or cancelled after a finalization failure

Question description: after a green gate, finalization can fail (an identity
check refused, a failed tag update) and leave the release `unvalidated` or
`unresolved`. The design gives two commands: `post --transaction <id> <status>`
retries finalization with the recorded green result, and `recover` (`crel`)
rolls back what is still owned. `recover` never validates except when the owned
valid tag is already in place.

Amended after design review round 1: the design now specifies the lock
transitions of a retry (transfer, or acquisition after a dead owner, then the
record read again under the lock, and a fresh retention when the run ends
pending), reruns every identity check before retrying a finalization whose
ref still holds the unvalidated object, and only acknowledges an already
finalized owned result.

#### BBQ for Q06

A building inspection passed, but the certificate could not be printed because
the office's printer jammed. The owner either asks for the certificate to be
printed again, which needs the passed inspection on file, or withdraws the
application and returns the site to its earlier state. A single desk could also
guess which one the owner wants. In this picture: the passed inspection is the
recorded green gate result, the jammed printer is the finalization failure,
printing again is the `post --transaction` retry, withdrawing is `recover` or
`crel`, and the guessing desk is a `recover` that decides by itself.

#### Options for Q06

- Option A: `post --transaction <id> <status>` retries; `recover` rolls back
  (the design).
  - pro: each command has one meaning; `crel` always cancels.
  - con: two commands; the retry needs the id, which the engine prints and
    `status` reports.
- Option B: `recover finish` and `recover cancel`.
  - pro: one command.
  - con: `crel` needs a token, and `recover` gains a choice the requirement
    describes as prompt-free.
- Option C: `recover` retries finalization first and rolls back when the
  identity checks fail again.
  - pro: no choice to make.
  - con: `crel` could validate a release the user wanted to cancel, or discard
    a green gate without being asked.

#### Recommended option for Q06 (with arguments for this choice)

Option A: cancelling and finishing are opposite intents, so they belong to two
commands, and the retry form already exists as the repeated `post` that the
requirement's durable gate rule describes. `crel` then keeps the legacy
meaning, cancel the release, without its unsafe reset.

#### Answer to Q06: option A (with reason why it must be accepted as the answer)

Option A: no command ever guesses between validating and cancelling a release,
and each follow-up item 7 offers maps to one command.

User decision: confirmed — A: `post --transaction <id> <status>` retries the
finalization with the recorded green result, rerunning every identity check
first; `recover` (`crel`) takes no choice and rolls back what is still owned,
validating only when the owned valid tag is already in place. Recorded
2026-12-17, with no amendment, after the explanation followed a managed file
staged during the gate (identity check refused, `unvalidated`) and a replaced
tag (`unresolved`) through each option, including C's `crel` validating a
release meant to be cancelled.

### Q07: How the restoration handles a conflict

Question description: before restoring, the design classifies every owned
element (tag, branch, index entries, working files) as engine-written, already
at baseline, or changed by someone else. Any conflict stops the whole automatic
restoration before any change, with status 3 and the manual steps. The
alternative restores the non-conflicting elements and leaves only the
conflicting ones.

Amended after design review round 1: option A covers conflicts detected
before the first change. A later race or an I/O error can still leave partial
progress; the design now rechecks each element immediately before its own
step, stops every further write on a late conflict, keeps what is already
restored, and records which elements are back. An element the transaction
never wrote, such as a tag another process created first, is left alone and is
not a conflict.

Amended after design review round 2: the uncertain writes are included. An
element whose write was possibly applied, started but with no recorded result,
and which now holds a third value is a conflict before any restoration, status
3, evidence kept; only an unattempted or proved failed write leaves a third
value alone. A known conflict still blocks the whole initial restoration, and a
late one stops further writes while keeping the partial progress.

Amended after design review round 3: the intent table is authoritative.
Possibly applied is made durable before a write is issued, so a stop after
publication never reads unattempted. An unattempted or proved failed write is
never written by the restoration, and the element holding the engine's own
intended value is a conflict before any restoration, status 3. A possibly
applied tag creation whose ref holds the transaction's exact object lacks
proof that this transaction created the ref, so that ambiguous tag stays
intact as a conflict, distinct from the definitely rejected different tag.

#### BBQ for Q07

A removal crew is asked to put a rented flat back as it was. They find that the
tenant repainted one wall after the crew's own work. They can stop, leave
everything as it is and write down each step left, or put back every other
room and leave the repainted wall, or ask the tenant room by room. In this
picture: the flat is the owned state, the repainted wall is a conflicting
element, stopping and writing down is the all-or-nothing restoration with
manual steps, putting back the rest is a per-element restoration, and asking
room by room is a prompt.

#### Options for Q07

- Option A: a conflict known before the first change, uncertain writes with a
  third value included, stops every change; a late conflict stops further
  writes and keeps the partial progress, recorded (the design, amended after
  design review rounds 1 and 2).
  - pro: a known conflict never produces a mix of restored and unrestored
    elements; a repeated restoration after the fix is safe.
  - con: one conflicting file keeps the release commit and tag in place until
    the person resolves it; a late race or an I/O error can still leave a
    partial state, which the record lists element by element.
- Option B: restore every non-conflicting element, keep the conflicting ones.
  - pro: more of the project returns to its baseline at once.
  - con: the branch can move back while a changelog file keeps release bytes
    and its index entry, a state Git reports as staged reversions.
- Option C: ask in a console which elements to restore.
  - pro: the person decides.
  - con: the requirement makes recovery prompt-free, and automation cannot
    answer.

#### Recommended option for Q07 (with arguments for this choice)

Option A: the requirement asks to stop the automatic recovery of the
conflicting state and preserve those changes. A partial restoration produces a
state that is neither the release nor the baseline and that the person must
understand before fixing; a complete stop keeps the record and the manual steps
coherent.

#### Answer to Q07: option A (with reason why it must be accepted as the answer)

Option A: a known conflict leaves the project in one of the transaction's
known states, a late one leaves a recorded partial state, and the next
`recover`, once the conflict is resolved, finishes the job.

User decision: confirmed — A: a conflict known before the first change,
including a possibly applied write whose element now holds a third value,
stops every change with `restoration-incomplete`, status 3, the expected and
found values and the manual steps, keeping the person's edit; a late conflict
or an I/O error stops every further write, keeps what is already restored and
records which elements are back; no reset, clean, stash or prompt. Recorded
2026-12-17, with no amendment, after the explanation followed a typo fixed in
`CHANGELOG.md` during a red gate through each option.

### Q08: Whether the operation lock stays retained while a transaction is pending

Question description: `pre` retains item 1's operation lock across the gate.
The design keeps it retained whenever the transaction stays pending, after an
`unvalidated`, `unresolved` or incomplete outcome too, so `versions set` and
`changelog` stop until the transaction is finished. The alternative releases
the lock at the end of every run and relies on the records alone.

Amended after design review round 1: retention protects the gate, but a crash
while a run holds the lock as a process leaves a pending record without a
retained lock, and a standalone writer could then acquire the dead lock.
Option A now adds a pending-record check on every writer's admission, and the
proof before every visible write: each commit, index update, tag object and
ref move is recorded as an intent before it happens and marked applied after,
and the capability is saved in the record before `retain` publishes it, so
every interrupted state is reconstructible from the record.

Amended after design review round 2: an intent has four durable states,
unattempted, possibly applied, proved failed and applied, and a failure counts
as proved only once its record is durable. The new code is named explicitly:
item 1's `retain` accepts a capability its caller supplies, the standalone
writers of items 2 and 4 (`versions set`, `changelog`, `fixes init` and `fixes
convert`) check for a pending lifecycle record after acquiring the lock, and
items 2's and 4's rollback puts a path back only while it holds what their
transition wrote.

Amended after design review round 3: ownerless recovery is explicit. The
build-owner proof applies only to a record in `awaiting-gate` without a gate
result, where a missing owner is unsafe and refused; every earlier or
ownerless state, a direct snapshot or a release stopped in `preparing`, is
recovered through the operation lock, a live writer meaning lock contention
and a dead one letting item 1's acquisition recover the lock.

#### BBQ for Q08

A plumber who has opened a wall hangs a "work in progress" padlock on the
bathroom door. If the job stalls, the padlock can stay until the job is
finished or undone, or come off every evening, with a note on the door that
other workers may or may not read. In this picture: the padlock is the
retained operation lock, the stalled job is a pending transaction, the other
workers are `versions set` and `changelog`, and the note is the transaction
record.

#### Options for Q08

- Option A: keep the lock retained until the transaction is finished, check
  pending records on every writer's admission, and record an intent before
  every visible write (the design, amended after design review round 1).
  - pro: no standalone writer can rewrite owned files of a pending release,
    which the recovery's conflict checks would then refuse, even after a crash
    left the lock without a retained handoff.
  - pro: every interrupted state is classified from the record alone.
  - con: `uc` and `versions set` stay blocked until the person retries or
    recovers; a lost record needs the abandoned-lock path; the writers of
    items 2 and 4 gain an admission check.
- Option B: release the lock at the end of every run.
  - pro: fewer blocked commands.
  - con: items 2 and 4's writers do not read item 5's records, so `uc` could
    rewrite a pending release's `CHANGELOG.md`.
- Option C: release the lock, and teach items 2 and 4's writers to stop on a
  pending item 5 record.
  - pro: one explicit pending check.
  - con: a foundation change in both writers and two mechanisms for one rule.

#### Recommended option for Q08 (with arguments for this choice)

Option A: item 1 designed the retained lock for exactly this, ownership
through handoffs without a live process, and items 2 and 4 already stop on a
retained owner. Keeping it while pending protects the owned files with no new
code in the other writers.

#### Answer to Q08: option A (with reason why it must be accepted as the answer)

Option A: the pending release's files cannot be changed by a cooperating
command, so its recovery stays possible without conflicts the engine itself
caused.

User decision: confirmed — A: the operation lock stays retained until the
transaction is finished, a run ending pending saving a fresh capability and
retaining it again; the standalone writers of items 2 and 4 also check for a
pending lifecycle record on admission, which covers a crash while a process
held the lock; every visible write is recorded as an intent first. Recorded
2026-12-17, with no amendment, after the explanation followed `uc` run the
evening after an `unvalidated` release, and a crash during `post`, through
each option. The recommendation's "with no new code in the other writers"
predates the admission check of design review round 2; that wording is left
to the follow-up review.

Covered correction after design review round 5: the recommendation's "with no
new code in the other writers" is superseded. Retaining the lock uses item 1's
existing checks, while the admission check after acquisition is new code in all
four standalone writers, `versions set`, `changelog`, `fixes init` and
`fixes convert`, as the pending section and the foundation table now name them.

### Q09: How unverifiable records and orphan evidence are treated

Question description: a transaction record that cannot be decoded, lifecycle
evidence whose owner has no record, or a retained lock naming no readable
record cannot prove that a transaction finished. The design treats each as
pending: releases and snapshots are refused, diagnostics name the files, and
the cleanup never lists them.

Amended after design review round 1: a missing record is now distinguished
from a finished owner whose cleanup stopped. The confirmed cleanup removes a
transaction's `record.json` last (Q24), so a finished owner keeps its record
while any of its files remains; evidence without a record therefore comes only
from a record lost or removed by hand.

Amended after design review round 2: the status report follows the same rule:
`status --invocation` answers `uncertain`, never `none`, while such unprovable
state remains in the root. Partly cleaned evidence stays tied to its finished
owner, since each evidence directory loses its manifest last (Q24).

Amended after design review round 3: an automated caller stops on that
result: item 7 stops on `uncertain` instead of drawing a new identifier, and
reports the uncertainty and the root's pending state.

#### BBQ for Q09

A bank vault holds a deposit box whose ledger page is torn. The bank can treat
the box as still in use until someone sorts it out, or ignore it and rent the
slot again with a warning, or ignore it unless the new tenant has the same
name. In this picture: the box is the evidence or record, the torn ledger page
is the unverifiable record, renting the slot again is starting a new release,
and the same name is the same release version.

#### Options for Q09

- Option A: treat them as pending (the design).
  - pro: nothing unproven can be overwritten or deleted.
  - con: a damaged record blocks releases until a person inspects it.
- Option B: ignore them with a warning.
  - pro: never blocks.
  - con: a new release could write over files whose originals only that
    evidence holds.
- Option C: block only when they name the same version or tag.
  - pro: blocks less.
  - con: an unreadable record names nothing, so the rule cannot apply to the
    damaged case it is meant for.

#### Recommended option for Q09 (with arguments for this choice)

Option A: items 2 and 4 already stop on unreadable evidence, and the
requirement never lets missing proof become success. Blocking with a precise
diagnostic is the consistent choice.

#### Answer to Q09: option A (with reason why it must be accepted as the answer)

Option A: it follows the evidence rule of items 2 and 4 and never trades a
recoverable original for convenience.

User decision: confirmed — A: an unverifiable record, lifecycle evidence whose
owner has no record, and a retained lock naming no readable record are treated
as pending: releases and snapshots are refused before any write, the
diagnostics name each file, the cleanup never lists them, `status --invocation`
answers `uncertain` and item 7 stops on it. Recorded 2026-12-17, with no
amendment, after the explanation followed orphan changelog evidence left by a
hand-removed record of an incomplete restoration, which held the only original
`CHANGELOG.md`, through each option.

### Q10: How the engine files of a transaction are laid out

Question description: the design puts the record and the tag message in a
directory `a.release-transaction.<id>/`, the handoff at the top of the
artifact home as `a.release-handoff.<id>.bat`, and the version and changelog
evidence where items 2 and 4 allocate it, at the top level, owned by the
transaction id. The listing joins them by id. Alternatives gather everything in
one directory or keep every file flat.

Amended after design review round 1: the listing joins the files by the
verified owner and the project root, and the deletion order and resumability
are those of Q24.

Amended after design review round 2: that relationship stays verifiable
throughout a deletion: the transaction's record goes last, and inside each
evidence directory its manifest, which names the owner, goes last.

Covered correction after design review round 5: "owned by the transaction id"
above means that the evidence directory's manifest names that id. The
directory's own name is `<prefix><timestamp>-<pid>` and never carries the
transaction id, so the listing joins evidence by the manifest's owner and the
project root, never by a name.

#### BBQ for Q10

A workshop keeps each job's paperwork. The job folder holds the order and the
invoice, the delivery slip is pinned on the board by the door, and the spare
parts sit in the shared parts shelves, labelled with the job number. One could
instead put the slip and the parts inside the job folder, or pin every sheet
loose on the board. In this picture: the job folder is the transaction
directory, the order and invoice are the record and tag message, the delivery
slip is the handoff, the labelled parts are the evidence directories owned by
the transaction id, and the board is the top level of the artifact home.

#### Options for Q10

- Option A: transaction directory for record and tag message, handoff and
  evidence at the top level (the design).
  - pro: items 2 and 4's evidence location and leftover scan stay unchanged;
    the handoff path stays short.
  - con: one transaction spreads over several top-level entries.
- Option B: everything inside the transaction directory, evidence included.
  - pro: one tree per transaction.
  - con: changes items 2 and 4's evidence allocation and scan, with two
    layouts living side by side for standalone and lifecycle evidence.
- Option C: flat files at the top level.
  - pro: the simplest names.
  - con: more top-level files and no grouping.

#### Recommended option for Q10 (with arguments for this choice)

Option A: it groups what is item 5's own and leaves the shipped evidence
mechanism of items 2 and 4 untouched, while the owner field already ties the
evidence to its transaction for the listing and the recovery.

#### Answer to Q10: option A (with reason why it must be accepted as the answer)

Option A: no foundation change to the evidence layout, and every file of a
transaction is still found and listed through its id.

User decision: confirmed — A: `record.json` and `tag-message.txt` sit in the
transaction directory `a.release-transaction.<id>/`; the handoff
`a.release-handoff.<id>.bat` and the version and changelog evidence
directories of items 2 and 4 stay at the top of the artifact home, owned by the
transaction id; the listing joins them by the verified owner and the project
root, and the evidence allocation and leftover scan of items 2 and 4 stay
unchanged. Recorded 2026-12-18, with no amendment, after the explanation, given
again on resume, followed one validated release's files through the three
layouts.

### Q11: Whether every ordinary build writes its own handoff

Question description: every `pre` writes a handoff, and the requirement covers
the handoff of an ordinary build with the confirmed cleanup rule. The design
gives each build its own `a.release-handoff.<id>.bat`, kept until a confirmed
cleanup, with a counting line on each ordinary build. Every `b` therefore adds
one small file.

Amended after design review round 1: an ordinary handoff is protected until
its launcher has consumed it: its first line names its build owner, and the
handoff is listable only once that owner has ended.

Amended after design review round 2: the same protection now covers the
handoff and the record of a `build.bat snap`, whose snapshot commits and
releases the lock before the handoff is written: a transaction with a recorded
build owner is listable only once that owner is proved dead, and every
acceptance checks it again.

#### BBQ for Q11

A gym hands each visitor a numbered towel, and towels are only collected when
the manager says so. The gym can hand a new towel each visit, or keep one towel
per locker that every visitor reuses, or one per membership card. In this
picture: the towel is the handoff file, the manager's word is the confirmed
cleanup, a new towel per visit is a unique handoff per build, the shared locker
towel is one fixed handoff per worktree, and the membership card is a handoff
per console.

#### Options for Q11

- Option A: a unique handoff per build, kept until a confirmed cleanup (the
  design).
  - pro: two builds in one worktree never read each other's values.
  - pro: follows the go-ahead rule as confirmed.
  - con: files accumulate; the counting line grows until `cleanup` runs.
- Option B: one fixed ordinary-build handoff per worktree, replaced by each
  build.
  - pro: one file at most.
  - con: two concurrent builds can call each other's `build_params`;
    replacing the previous file deletes it without a go-ahead.
- Option C: one handoff per console, keyed on the command processor.
  - pro: bounded count.
  - con: process identities in file names, and still a file per console.

#### Recommended option for Q11 (with arguments for this choice)

Option A: correctness of the build variables matters more than the file count,
and the counting line plus `cleanup` keep the accumulation visible and easy to
clear with one confirmation.

#### Answer to Q11: option A (with reason why it must be accepted as the answer)

Option A: it is the only option that never mixes two builds' values and never
deletes a file without the user's go-ahead.

User decision: confirmed — A: every ordinary build's `pre` writes its own
`a.release-handoff.<id>.bat` under a fresh invocation id, kept until a
confirmed cleanup; its first line names its build owner, and it is listable
only once that owner is proved dead; each ordinary build prints the counting
line and never asks. Recorded 2026-12-18, with no amendment, after the
explanation followed two concurrent builds in one worktree and a day of about
30 builds through each option.

### Q12: How a caller's confirmation is bound to the cleanup listing

Question description: a non-interactive cleanup deletes only with an explicit
confirmation bound to a listing that the caller displayed (requirement Q02).
The first version of the design mirrored item 4's `--accept`: a
non-interactive `cleanup` printed its listing and remembered it privately, and
`cleanup --accept` deleted exactly the files of that last listing that were
unchanged, recognized by size and SHA-256. No token was shown or passed.

Amended after design review round 1: with that binding, A lists X, B lists X
and Y, and A's acceptance deletes Y, which A never saw; item 4's convention
does not solve overlapping deletion. The reviewer recommended option C or an
equivalent caller-bound preview handle. Option D below, a handle the caller
chooses itself, is now the design: `cleanup --listing <handle>` lists and
remembers under that handle, `cleanup --listing <handle> --accept` deletes at
most that listing, and `--accept` without a handle fails closed.

Amended after design review round 2: consent must stay bound to the exact
preview even when two callers supply the same name, and an acceptance must not
be replayed. Handles are now exclusive and single-use per checkout: a handle
binds one listing, ever; a listing with a handle already bound, live or
consumed, is refused under the lock without replacing anything; an accepted
listing is consumed, a second acceptance fails closed, and the consumed handles
stay in a cleanup registry that no cleanup deletes. Handles are lowercase, at
least eight characters, and item 7 draws a fresh random one per listing.

Amended after design review round 3: an acceptance claims and consumes its
listing atomically under the operation lock before it deletes the first file,
so a crash, a failed deletion or a skip never leaves a live authorization; a
fresh listing resumes what remains. `cleanup --listing <handle> --discard`
retires an abandoned listing without reusing its name. The live listing
records and the registry of consumed handles are disclosed as persistent,
project-local coordination state: never listed or deleted by any cleanup,
growing by one short entry per listing, removable only by a person when no
caller can replay an old handle.

#### BBQ for Q12

A shop shows a customer the list of items in a basket before charging. The
customer can say "yes to the list you just showed", read back every item by
name, quote a receipt code printed under the list, or say "yes to the list
under my name". At a busy counter, "the list you just showed" may be the next
customer's. In this picture: the basket list is the cleanup listing, "yes to
the list" is `--accept` on the last listing, reading back every item is passing
explicit paths, the receipt code is an engine-printed listing token, and the
customer's own name is a handle the caller chooses.

#### Options for Q12

- Option A: `--accept` accepts the last listing of this checkout (the first
  version of the design).
  - pro: same shape as item 4's accepted preview, which item 7 already drives.
  - pro: no digest or token in any option, as item 4's Q01 decided.
  - con: two overlapping cleanup flows in one checkout accept the latest
    listing, so one can delete a file it never showed.
- Option B: the caller passes the paths it showed.
  - pro: explicit.
  - con: long command lines and the batch-character rule on paths; a caller
    could pass paths it never showed.
- Option C: a token printed with the listing and passed back.
  - pro: binds to one listing exactly.
  - con: a token in options and output, which item 4 rejected.
- Option D: an exclusive, single-use handle the caller chooses:
  `cleanup --listing <handle>` lists and remembers under it,
  `cleanup --listing <handle> --accept` deletes at most that listing, a handle
  binds only once, and `--accept` without a live listing fails closed (added
  after design review round 1, now the design; exclusivity and single use
  added after round 2).
  - pro: binds consent to the caller's own listing, so overlapping flows never
    accept each other's files, a colliding handle replaces nothing and a replay
    deletes nothing.
  - pro: the handle is the caller's own word, such as item 7's invocation
    identifier, never a digest or token the engine prints.
  - con: two more options than item 4's plain `--accept` (`--listing` and
    `--discard`), and a persistent registry of consumed handles kept in the
    artifact home as coordination state, which no cleanup ever deletes and
    which grows by one entry per listing.

#### Recommended option for Q12 (with arguments for this choice)

Option D: it keeps consent bound to exactly what the caller showed, which A
cannot do when flows overlap, without the engine-printed token that item 4's
Q01 rejected. The changed-file check still protects against anything that moved
after the listing.

#### Answer to Q12: option D (with reason why it must be accepted as the answer)

Option D: a deletion can never cover a file its caller did not show, even
when two callers pick the same handle or one replays an acceptance, and no
digest or engine token ever reaches an option or the output.

User decision: confirmed — D: `cleanup --listing <handle>` lists and remembers
under a handle the caller chooses, `cleanup --listing <handle> --accept`
claims and consumes that listing under the operation lock before deleting at
most its files, and `cleanup --listing <handle> --discard` retires it; a handle
binds one listing ever, a colliding listing is refused and replaces nothing, a
replay or an `--accept` without a live listing fails closed, and the registry
of consumed handles stays as coordination state no cleanup deletes. Recorded
2026-12-18, with no amendment, after the explanation followed an item 7
listing overlapped by a second session's larger listing through each option.

### Q13: Which tooling version is compared with minimum-version

Question description: Q10 of the requirement stops a release when the tooling
checkout is older than the project expects. `.release.ini` already accepts
`[tooling] minimum-version`, but the engine has no comparison. The design uses
the highest eligible stable release reachable from the tooling's HEAD, through
item 2's selector. Alternatives read the tooling's `version.txt` or require the
exact minimum tag in the tooling's ancestry.

Amended after design review round 1: versions compare by their numeric major,
minor and patch components; an unknown tooling version fails closed; and the
minimum is only one input to umbrella decision 36, whose actual compatibility
checks of configuration and operations stay with the strict `.release.ini`
validation and item 6's upgrade path.

#### BBQ for Q13

A recipe says "use a stove of model 15 or later". One can read the model plate
riveted on by the factory, read the sticker the owner wrote, or check that a
model-15 part is somewhere inside. In this picture: the factory plate is the
highest eligible release tag reachable from the tooling's HEAD, the owner's
sticker is the tooling's `version.txt` token, and the model-15 part is the
exact minimum tag in the tooling's ancestry.

#### Options for Q13

- Option A: the highest eligible stable release reachable from the tooling's
  HEAD (the design).
  - pro: reuses the shared selector; any higher release satisfies the minimum.
  - con: a tooling clone without tags reads as unknown and is refused.
- Option B: the tooling's `version.txt` token, snapshot suffix dropped.
  - pro: needs no tags.
  - con: `0.15.0-SNAPSHOT` claims a release that does not exist yet.
- Option C: the minimum's own tag must be an ancestor of the tooling's HEAD.
  - pro: precise for a linear history.
  - con: fails when that exact tag is not fetched, even with a higher release
    present.

#### Recommended option for Q13 (with arguments for this choice)

Option A: a released tooling version is what a project can depend on, the
selector already gives it without new rules, and an untagged clone is a setup
problem item 6 repairs, not a version to guess.

#### Answer to Q13: option A (with reason why it must be accepted as the answer)

Option A: the comparison rests on a published release of the tooling, read
through the same classifier as every other release decision.

User decision: confirmed — A, with the user's qualification: the tooling
version is the highest eligible stable release reachable from the tooling's
HEAD, read through item 2's selector on the tooling repository and compared
numerically by major, minor and patch with `[tooling] minimum-version`; an
unreleased snapshot or an unvalidated tag never counts. Checking that its own
tags have been fetched is llm-shared's responsibility, so the comparison never
fails just because a tag was not fetched: when a command that stops below the
minimum would stop because the version is unknown or below, the engine runs
`git -C <tooling> fetch --tags <remote>` once, with the remote the tooling's
`main` tracks, before the tooling fingerprint is captured, then compares
again. Only a version still unknown or below, or a failed fetch, stops it with
status 2, naming the tooling path, the version read, the required minimum, the
fetch result and the update. Commands that only warn never fetch; their
warning says the tooling's tags may not be fetched. Recorded 2026-12-19: A
with no amendment after the explanation followed a project requiring 0.15.0
through four states of the tooling checkout (`main` today, a later
`0.16.0-SNAPSHOT`, a clone without tags, only `v0.15.1` fetched) under each
option; the qualification came with the Q14 answer, and its mechanism, a fetch
only when a writer would stop, was picked after a follow-up comparing it with
a fetch before every comparison and with leaving the fetch to item 6's setup.
The body of "Tooling identity, modified tooling and the minimum version" and
the acceptance row for a tooling clone without tags now state it.

### Q14: Which commands stop when the tooling is below the minimum

Question description: the requirement only says that a release stops before
mutation and an ordinary build still builds. The design stops the release, the
snapshot, `versions set` and `changelog` with status 2, and lets an ordinary
build's `pre`, `version`, `status`, `recover` and `cleanup` run with a warning,
without validating the project's domain declarations. Today any
`minimum-version` fails every command.

Amended after design review round 1: the design now gives an exhaustive
command table, ordinary and release `post`, the retry, the alias `build`
route, `fixes` and every read mode included, and separates the compatibility
needed to decode recovery data (the record's schema version, refused safely
when unknown) from the domain checks used for new writes.

#### BBQ for Q14

An old forklift may not be certified for the new racks. The warehouse can ban
it from lifting anything while still letting it drive to the exit and move a
stranded pallet back down, or ban it from moving at all, or only ban it from
the tallest racks. In this picture: lifting is a release, a snapshot or a
version or changelog write, driving to the exit is an ordinary build or a read,
moving the stranded pallet down is `recover`, and the tallest racks are the
release alone.

#### Options for Q14

- Option A: writers stop; reads, ordinary builds, `recover` and `cleanup` warn
  (the design, with the exhaustive command table added after design review
  round 1).
  - pro: no rule the old tooling may misread is ever applied; a pending
    transaction can be recovered whenever this tooling can decode its record's
    schema, and a record from a newer schema is refused safely, without any
    mutation.
  - con: three classes of behavior to document.
- Option B: every engine command stops except an ordinary build's `pre`.
  - pro: the simplest rule.
  - con: a pending release cannot be recovered with the installed tooling, and
    `gv` fails.
- Option C: only the release stops.
  - pro: least disruption.
  - con: a snapshot or `uc` could write with declarations the old tooling does
    not understand.

#### Recommended option for Q14 (with arguments for this choice)

Option A: what matters is that an old tooling never writes from declarations it
may not understand, and never strands a pending transaction it can read.
`recover` works from its record and evidence alone, which need no domain
declaration, and its schema check refuses what it cannot decode, so allowing
it is safe.

#### Answer to Q14: option A (with reason why it must be accepted as the answer)

Option A: it blocks every write that depends on project declarations and keeps
every path back to a clean state open.

User decision: confirmed — A: below the minimum, or with an unknown tooling
version, the writers (`pre` for a release and for `snap`, `snapshot`,
`versions set`, `changelog`, `fixes init`, `fixes convert`) stop with status 2
before mutation; an ordinary build's `pre` and `post`, the reads, `status`,
`cleanup` and the alias `build` route run with one warning and trust no domain
declaration; the release `post`, its retry and `recover` run from the record
and evidence alone, refusing a record schema they cannot decode. Recorded
2026-12-19, with no amendment to Q14, after the explanation followed a pending
release left by a crash with a re-cloned, untagged tooling, and a snapshot
under a tooling below the minimum, through each option. The same answer added
a qualification to Q13, recorded there.

### Q15: Which files are the tooling's executable inputs

Question description: requirement Q05 refuses a release when an untracked file
sits among the tooling's executable inputs, which `describe --dirty` misses.
The design defines them as the files Python loads for the engine, the
`tools/release_workflow` package and the `tools` package file above it, and the
two launchers, ignored or not, bytecode caches excluded.

Amended after design review round 1: option A is a starting set; the
implementation plan must prove it covers every imported module, data file and
helper, ignored inputs included. External executables are accounted for by
their own checks: Git by item 1's pinned version, git-cliff by item 3's
verified cache entry, Python by item 1's runtime record.

#### BBQ for Q15

A pharmacy checks that no unlabelled bottle sits on the shelf it dispenses
from. It can check the dispensing shelf and its two counters, every shelf in
the building, or only the main shelf. In this picture: the dispensing shelf is
the engine package, the counters are the two launchers, every shelf in the
building is the whole tooling checkout, and an unlabelled bottle is an
untracked file.

#### Options for Q15

- Option A: the engine package, its parent package file and the two launchers
  (the design).
  - pro: covers what Python and the launchers can load, ignored files included.
  - con: the list must follow the engine if it starts loading another place.
- Option B: every untracked file that is not ignored, anywhere in the tooling.
  - pro: no list to maintain.
  - con: a maintainer's scratch file refuses every consumer release, and an
    ignored module that Python imports is missed.
- Option C: the engine package only.
  - pro: the smallest set.
  - con: an untracked launcher or package parent escapes.

#### Recommended option for Q15 (with arguments for this choice)

Option A: it matches what actually executes, counts ignored files that Python
would import, and leaves unrelated scratch in the tooling out of the decision.

#### Answer to Q15: option A (with reason why it must be accepted as the answer)

Option A: the trailer's truthfulness depends on what runs, and this set is what
runs.

User decision: confirmed — A: the executable inputs are the
`tools/release_workflow` package, the `tools` package file above it and the
two launchers, ignored or not, bytecode caches excluded, with the
implementation plan proving that the set covers every module the engine
imports, its data files and its helpers. Recorded 2026-12-19, with no
amendment, after the explanation followed real and hypothetical untracked
files through each option: the work-in-progress module untracked in the
consumers' `main` checkout, which option B would let block every consumer
release, and shadowing files that Python would load first. The explanation
also showed that the literal list is incomplete in today's code:
`bootstrap.py` puts the tooling root first on the import path, so modules
first imported after it (`argparse`, `ctypes`, `gettext` at the CLI import)
could be shadowed from the tooling root, and `artifacts.py` loads
`tools/review_exchange_models.py` outside the package; this is left to the
follow-up review as a finding for the coverage proof.

### Q16: How llm-shared's own release proves its identity at validation

Question description: when llm-shared releases itself, the release commit moves
the tooling's own HEAD, so the tooling fingerprint changes by design (umbrella
decision 32). The design accepts the release commit as HEAD only when its only
parent is the captured HEAD, its tree differs from the parent's only at the
enumerated release paths, none of them is an executable input, and the
executable inputs are clean with no untracked one.

Amended after design review round 1: the parent and tree checks alone miss
changes outside the commit. Option A now adds a normalized comparison of all
other tooling content, which for llm-shared is the whole project: index and
working tree compared as Git sees them, so a tracked edit outside the engine
during the run also fails validation, as the umbrella's tooling provenance
rule requires, while the same edit in a consumer project only warns. The
trailer keeps the describe value captured before the transaction.

#### BBQ for Q16

A watchmaker repairs a watch with the same watch on his wrist. The inspector
accepts that the hands moved, as long as the only change since the start is the
new date on the dial and the movement inside is untouched. He can compare the
before and after parts lists, weigh the movement before and after, or require
the watchmaker to use a second watch. In this picture: the watch is llm-shared
as both project and tooling, the moved hands are the HEAD transition to the
release commit, the new date is the enumerated release paths, the movement is
the executable inputs, the parts lists are the parent and release trees, the
weighing is a content digest of the engine, and the second watch is a separate
tooling clone.

#### Options for Q16

- Option A: tree comparison of the parent and the release commit plus clean
  executable inputs (the design).
  - pro: proves both that the HEAD move is the owned one and that the engine
    did not change.
  - con: relies on the index and working-tree checks as well.
- Option B: a content digest of the executable inputs recorded at `pre` and
  compared at `post`.
  - pro: direct and simple.
  - con: does not prove the HEAD move is the owned one; an extra commit without
    engine change would pass.
- Option C: llm-shared releases only through a separate tooling clone.
  - pro: no special case.
  - con: needs a second checkout and contradicts the requirement's "llm-shared's
    own build uses its own launcher".

#### Recommended option for Q16 (with arguments for this choice)

Option A: decision 32 allows only the owned preparation-to-release transition
and the enumerated file changes; the tree comparison checks precisely that,
with Git objects the engine already reads.

#### Answer to Q16: option A (with reason why it must be accepted as the answer)

Option A: it is the only proof that covers both halves of decision 32, the
owned HEAD transition and the unchanged engine.

User decision: confirmed — A: when llm-shared releases itself, check 4
accepts the tooling's HEAD on the release commit only when that commit's only
parent is the captured HEAD and its tree differs from the parent's only at the
enumerated release paths, none of them an executable input; every other
tracked path of the tooling, which is the whole project, is compared with its
state at the start as Git sees it (index and working tree, line endings and
filters normalized), and no untracked executable input may appear; the
trailer keeps the describe value captured before the transaction. Recorded
2026-12-20, with no amendment, after the explanation followed four cases
through each option: nothing else changed (validated), an engine file edited,
a tracked file outside the engine (`rules/chat.md`) edited, and an untracked
engine file appearing (each fails validation with status 1, `unvalidated`).
It showed that option B would validate the `rules/chat.md` edit, against
decision 32's "all other tooling content must stay unchanged", and that B's
raw-byte digest adds little on top of A, so it is not added. Finding left to
the follow-up review: identity check 1 already refuses an extra commit on top
of the release commit under every option, so option B's con ("an extra commit
without engine change would pass") overstates B's gap; B's real gap is the
tracked content outside the executable inputs.

Covered correction after design review round 5: option B's con above is
inaccurate as written. Identity check 1 already rejects an extra commit on top
of the release commit under every option. B's actual gap is that a digest of
the executable inputs alone misses a staged or working edit to a tracked file
elsewhere in the tooling, which option A's comparison catches; no extra digest
is needed.

### Q17: What a snapshot level counts from

Question description: requirement Q08 lets a snapshot start from a release form
or raise an existing snapshot. The design counts `patch`, `minor` and `major`
from the highest eligible stable release reachable from HEAD, so the level
names the kind of the next release: after `v0.14.0`, `minor` from
`0.14.1-SNAPSHOT` gives `0.15.0-SNAPSHOT`, and `minor` again is refused. The
alternative increments the current snapshot's own core.

Amended after design review round 1: the design now defines the case where the
highest reachable release is above a release form's own token (that release is
the base) and the zero base when no release is reachable (`0.0.1`, `0.1.0` or
`1.0.0`), both with acceptance cases.

#### BBQ for Q17

A publisher numbers editions. "Next minor edition" can mean the next one after
the last printed edition, so asking twice gives the same answer, or the next
one after the draft on the desk, so asking twice skips a number never printed.
In this picture: the last printed edition is the last eligible stable release,
the draft on the desk is the current snapshot, and asking twice is choosing the
same level from a snapshot that already prepares it.

#### Options for Q17

- Option A: count from the highest eligible stable release reachable from
  HEAD, even when it exceeds a release form's own token, and from `0.0.0` when
  none is reachable (the design).
  - pro: a level means the kind of the next release; no number is skipped; a
    repeated level is refused.
  - con: differs from a plain increment of the current version.
- Option B: increment the current core.
  - pro: simple arithmetic.
  - con: `patch` from `0.14.1-SNAPSHOT` gives `0.14.2-SNAPSHOT`, skipping a
    release that never existed.
- Option C: from a snapshot, only an explicit target.
  - pro: no ambiguity.
  - con: widening a snapshot's scope always means typing a version.

#### Recommended option for Q17 (with arguments for this choice)

Option A: requirement Q08 keeps raising a snapshot so that its scope can widen,
for example from a patch to a minor release. Counting from the last release
expresses exactly that intent and never creates a gap in the release numbers.

#### Answer to Q17: option A (with reason why it must be accepted as the answer)

Option A: the level keeps one meaning in both starting states, the kind of the
next release, and repeated choices cannot drift the version upward.

User decision: confirmed — A: `patch`, `minor` and `major` count from the
highest eligible stable release reachable from HEAD, also when it exceeds a
release form's own token, and from `0.0.0` when none is reachable; a level
whose result is not above the current version is refused, and an explicit
`X.Y.Z-SNAPSHOT` stays the way to choose any other higher target. Recorded
2026-12-20, with no amendment, after the explanation followed this
repository's own skipped release (`0.11.0-SNAPSHOT` raised to
`0.12.0-SNAPSHOT`, then `v0.12.0` released from `v0.10.0`, no `v0.11.0` tag)
and the widening, older-token and no-release cases through each option.
Finding left to the follow-up review: the acceptance row "Snapshot from
`0.15.0-SNAPSHOT` to `0.15.1-SNAPSHOT` with no tag" does not say how the
target is given; under this answer, with `v0.14.0` as the last release, only
the explicit token reaches it.

Covered correction after design review round 5: the row now reads "From
`0.15.0-SNAPSHOT` with no tag, run `uver 0.15.1-SNAPSHOT`", since `patch`
counted from the base `0.0.0` would give `0.0.1`.

### Q18: How a snapshot replaces the title and notes in a console

Question description: the next snapshot keeps the title and notes unless they
are explicitly replaced, and the requirement lists the title and description
among the prompts. The design accepts a UTF-8 payload in both modes and, in a
console without a payload, asks for a new title, an empty answer keeping it,
then note lines until an empty line, an empty first line keeping the notes.

Amended after design review round 1: console answers are taken as typed; a
payload of one line replaces the title and keeps the notes; an empty or blank
first payload line is refused; the notes cannot be cleared, since a release
needs them.

#### BBQ for Q18

A form at a counter can be filled by talking to the clerk, who writes each
answer down, or by handing over a typed sheet. Talking is quick but the clerk
stops at the first pause; a sheet can hold anything. In this picture: talking
to the clerk is the console prompt, the first pause is the empty line that ends
the notes, and the typed sheet is the UTF-8 payload file.

#### Options for Q18

- Option A: console prompts plus a payload in both modes (the design).
  - pro: quick in a console, complete through a file, nothing through batch
    arguments.
  - con: notes holding empty lines need the payload.
- Option B: payload only.
  - pro: one input path.
  - con: drops prompts the requirement lists.
- Option C: prompts only.
  - pro: one interactive path.
  - con: automation cannot replace the title and notes.

#### Recommended option for Q18 (with arguments for this choice)

Option A: it keeps the requirement's prompts for people, gives automation the
payload channel item 1 designed for titles and notes, and the empty-line limit
is natural for a console.

#### Answer to Q18: option A (with reason why it must be accepted as the answer)

Option A: both people and automation can replace the title and notes, and no
text ever goes through a batch argument.

User decision: confirmed — A: in a console without a payload, the snapshot
asks for a new title, an empty answer keeping it, then for note lines until an
empty line, an empty first line keeping the notes, answers taken as typed; a
UTF-8 payload through item 1's options replaces them in both modes, its first
line the title and the rest the notes, a one-line payload keeping the notes,
an empty or blank first line refused with status 2; the notes are never
cleared and no text goes through a batch argument. Recorded 2026-12-20, with
no amendment, after the explanation compared today's `update-version.bat`
(title required, notes read with `set /p` until `END`, blank lines dropped,
special characters breaking the `echo`) with each option, and showed that
multi-paragraph notes such as `main`'s 32-line `version.txt` go through the
payload. Findings left to the follow-up review: no acceptance row covers the
console's empty answers or the refused blank first payload line, and the
design does not say what a console title answer made only of spaces does
(kept, refused like the payload's blank line, or written).

### Q19: What an ordinary build returns when the gate status is above 3

Question description: an ordinary build returns the gate's own status through
`post`, but the launchers' public statuses are 0 to 3 and any other value
becomes 1 with the raw value in a diagnostic. A gate that exits 4 or 5 therefore
reaches the caller as 1. The design accepts that mapping.

Amended after design review round 1: the design now states the observable
status in a table: with the tooling, the gate's status from 0 to 3, 1 for a
value above 3 or negative, 1 when `post` fails after a green gate, the mapped
gate status when both fail; without the tooling, the gate's own status
unmapped. It no longer promises an unchanged code where the launcher maps it.

#### BBQ for Q19

A switchboard can only show four lamps. A caller's detailed message is written
in the log, and the lamp shows "failure" for anything the four lamps cannot
represent. One could add a lamp for ordinary calls, or route ordinary calls
around the switchboard. In this picture: the four lamps are the public statuses
0 to 3, the log is the diagnostic with the raw status, adding a lamp is an
exemption for ordinary `post`, and routing around is `build.bat` exiting with
the raw gate status itself.

#### Options for Q19

- Option A: map to 1 through `post`, raw status in the diagnostics (the
  design).
  - pro: one status path and the requirement's `exit /b` after `post` unchanged.
  - con: a caller loses raw gate codes above 3.
- Option B: `build.bat` exits with the raw gate status for an ordinary build.
  - pro: raw codes preserved.
  - con: extra branching in every consumer `build.bat`, with `post` failures
    still to handle.
- Option C: the launcher exempts an ordinary `post` from the mapping.
  - pro: raw codes without build-file logic.
  - con: breaks item 1's public 0 to 3 contract for one command.

#### Recommended option for Q19 (with arguments for this choice)

Option A: consumer gates use 0 for success and a failure code otherwise, the
raw value stays visible in the diagnostics, and keeping item 1's status
contract intact avoids a special case in every launcher and build file.

#### Answer to Q19: option A (with reason why it must be accepted as the answer)

Option A: success and failure stay exact, the raw code stays readable, and no
contract gains an exception.

User decision: confirmed — A: an ordinary build's gate status reaches the
caller through `post` and the launcher's public statuses; a value above 3 or
negative becomes 1 with the raw value in the diagnostics, as the ordinary-build
status table states, and neither `build.bat` nor the launcher gains an
exception. Recorded 2026-12-20, with no amendment, after the explanation
followed pytest's usage error (status 4), which llm-shared's `build.bat`
returns raw today, through each option, noting that nothing in this effort
reads raw ordinary codes (item 7 reads `status`) and that a project wanting
pytest's 5 as success already turns it into 0 inside its gate. Finding left
to the follow-up review: no acceptance row covers the ordinary-build status
table (gate status 4 or negative, green gate with a failed `post`, both
failing, missing tooling).

### Q20: How tag mutations are serialized across linked worktrees

Question description: linked worktrees share tags. The design adds a
repository mutex, named from the common Git directory's file identity, around
the reservation check and the tag creation, the finalization and the tag
removal, and makes every ref write a compare-and-swap. Git checks out `main` in
one worktree at a time by default, but a forced checkout can bypass that, so
the design never relies on it; a snapshot elsewhere also checks the same
reservations.

Amended after design review round 1: a mutex around tag writers alone does not
order a snapshot that checked a free target before a linked worktree created
the tag. The snapshot now rechecks both spellings of its target and the
eligible baseline under the repository mutex and keeps it through the
compare-and-swap that publishes its commit; locks are taken in one order, the
operation lock first; and no guarantee relies on Git's single checkout of
`main`, which a forced checkout bypasses.

#### BBQ for Q20

Several offices of one company book rooms in one shared calendar. Each booking
already fails if the slot was taken a second before; a short "booking in
progress" token can also make the check of both spellings of a room and the
booking one step, or each office can keep a written lock in the shared drive.
In this picture: the shared calendar is the common tag namespace, a booking
that fails if taken is a compare-and-swap ref write, the token is the
repository mutex, the two spellings are `vX.Y.Z` and `X.Y.Z`, and the written
lock in the shared drive is a lock file in the common Git directory.

#### Options for Q20

- Option A: repository mutex plus compare-and-swap ref writes, each tag
  decision and its write in one critical section, the snapshot's through its
  commit publication (the design, amended after design review round 1).
  - pro: the reservation of both spellings and the creation, or the snapshot's
    reservation check and its commit, are one step among engine processes,
    with no file written into `.git`.
  - con: the mutex coordinates only engine processes; a legacy script still
    races, though its tag write still meets the compare-and-swap.
- Option B: compare-and-swap only.
  - pro: nothing new.
  - con: the check of the legacy spelling and the creation of `vX.Y.Z` are not
    one step.
- Option C: a lock file in the common Git directory, retained across the gate.
  - pro: persistent.
  - con: engine state inside the consumer's `.git` and another abandoned-lock
    path, for decisions that a short mutex plus compare-and-swap already
    serialize.

#### Recommended option for Q20 (with arguments for this choice)

Option A: it closes the only real window, between checking both spellings and
creating the tag, with the same kind of short mutex item 1 already uses, and
the compare-and-swap keeps every ref write safe even against tools that ignore
the mutex.

#### Answer to Q20: option A (with reason why it must be accepted as the answer)

Option A: it gives atomic reservation across worktrees without new persistent
state.

User decision: confirmed — A: a repository mutex named from the common Git
directory's file identity makes each tag decision and its write one critical
section (a release's recheck of both spellings and its tag creation, a
snapshot's recheck of both spellings and of the eligible baseline through the
compare-and-swap that publishes its commit, every finalization and tag
removal), locks taken in one order, the operation lock first, and every ref
write is a compare-and-swap. Recorded 2026-12-20, with no amendment, after the
explanation followed a release and a snapshot of the same core in two linked
worktrees through each option, and showed that this repository has two
worktrees holding `main` at once. An optional amendment was offered and not
chosen: writing the tag, the snapshot publication and the removals as one Git
ref transaction that also verifies both spellings absent, which a scratch test
on Git 2.56.1 showed failing at `prepare` while the other spelling's lock file
existed. Finding left to the follow-up review: the facts table row on Git
worktrees states that releases of one repository run in the one worktree
holding `main`, which a forced checkout disproves, as the serialization
section already says.

Covered correction after design review round 5: the facts table row now says
that Git normally refuses a second checkout of `main`, that a forced checkout
bypasses that, and that the repository mutex of the common Git directory and
the compare-and-swap ref writes give the stated guarantees. The chosen
mechanism is unchanged, and the ref-transaction amendment stays unselected.

### Q21: How the build aliases reach the project's build.bat

Question description: the aliases `b`, `br`, `brel` and `uverr` dispatch
through the shared alias launcher, which resolves the current worktree's root.
The design keeps item 1's split: the engine validates the root and returns it,
then the batch adapter calls `<root>\build.bat` in the caller's console. The
alternatives run the build as a Python child or compute the root in batch.

Amended after design review round 1: the adapter starts `build.bat` in its own
child command processor in the caller's console, so the build owner of Q23
ends with the build. The aliases need a working launcher; the missing-tooling
fallback lives in the consuming `build.bat`, is reached by calling it
directly, and is tested through the representative consuming build file.

Amended after design review round 2, aligned after round 3: the adapter now
simply calls `build.bat` in the caller's console, and `build.bat` itself
starts its dedicated build-scoped command processor (Q23 option D), for an
aliased build and a direct call alike.

#### BBQ for Q21

A receptionist checks a visitor's badge and tells them which room to go to; the
visitor then walks in on their own. The receptionist could instead escort the
visitor and relay every word, or the visitor could read the room number off a
board without showing a badge. In this picture: checking the badge is the
engine's root validation, walking in alone is the batch adapter calling
`build.bat` in the caller's console, escorting and relaying is running the
build as a Python child, and the board is a `git rev-parse` in a doskey macro.

#### Options for Q21

- Option A: the engine validates and returns the root; the batch adapter runs
  `build.bat` (the design).
  - pro: live output, the build's own status, and item 1's root validation.
  - con: the launcher reads one data line before calling the build.
- Option B: the engine runs `build.bat` as a child with an inherited console.
  - pro: one process starts the build.
  - con: a Python parent around every build, status mapping and console
    interruption handling in between.
- Option C: the macro computes the root in batch and calls `build.bat`.
  - pro: no engine call.
  - con: no root validation, against the requirement's shared-launcher rule.

#### Recommended option for Q21 (with arguments for this choice)

Option A: item 1's design gives the Python dispatcher the validation and a
shell adapter the execution of the build; following it keeps the gate's output
and status untouched.

#### Answer to Q21: option A (with reason why it must be accepted as the answer)

Option A: the aliases get validated roots and the build runs exactly as if the
person had typed it.

User decision: confirmed — A: the engine's `build` handler discovers and
validates the current directory's worktree root through item 1, checks that
`<root>\build.bat` exists and returns the root as data; the alias launcher's
batch adapter then calls `build.bat` with the remaining words in the caller's
console, its output live and its status returned unchanged, `build.bat`
starting its own build-scoped command processor. Recorded 2026-12-20, with no
amendment, after the explanation contrasted today's aliases, bound to the
`PRJ_DIR` expanded when `senv.bat` ran, with each option. Finding left to the
follow-up review: no acceptance row covers alias root discovery (from a
subfolder, outside a worktree, at a root without `build.bat`) or the status
passing through unchanged; the adapter wording keeps its dependency on Q23's
build owner.

### Q22: How an abandoned retained lock is removed

Question description: item 1 left to item 5 the deliberate human recovery of a
retained lock whose handoff can no longer be validated. The design has
`recover`, when the lock names a handoff without a readable record, change no
project file, name the lock and the handoff, and remove the lock record after a
confirmation in a console; non-interactive, it only reports.

Amended after design review round 1: the removal covers the exact abandoned
lock only: it is reread under item 1's transition mutex and removed only if
still exactly the record shown; every evidence directory stays; and the action
never reports a restored or recovered release.

#### BBQ for Q22

A padlock hangs on a storeroom door, but the work order that placed it is lost.
The caretaker can cut it after the person in charge says yes on the spot, or
anyone may cut it by ticking a box on a form, or the handbook can explain how
to cut it by hand. In this picture: the padlock is the retained lock record,
the lost work order is the missing transaction record, saying yes on the spot
is the console confirmation in `recover`, the ticked box is a non-interactive
option, and the handbook is documented manual removal.

#### Options for Q22

- Option A: `recover` offers the removal after a console confirmation;
  non-interactive, it reports (the design).
  - pro: a person decides, as item 1 asked, through the command already named
    for recovery.
  - con: automation cannot clear it.
- Option B: a `recover` option removes it in both modes.
  - pro: automation can clear it.
  - con: an automated caller can drop a lock without a person looking at it.
- Option C: documented manual removal only.
  - pro: no code.
  - con: the person edits the artifact home by hand, with no checks.

#### Recommended option for Q22 (with arguments for this choice)

Option A: item 1 calls it explicit human recovery, which a console confirmation
is; the engine still checks that the lock is the retained one it describes
before removing it.

#### Answer to Q22: option A (with reason why it must be accepted as the answer)

Option A: the abandoned lock is cleared only by a person who saw what it is,
through a checked command.

User decision: confirmed — A: when the lock is retained by a handoff whose
record is missing or unreadable, `recover` changes no project file, names the
lock record and the handoff, and in a console removes that lock record after a
confirmation, only if a reread under item 1's transition mutex finds exactly
the record shown; every evidence directory stays, the report never claims a
restored release, and the non-interactive form only reports. Recorded
2026-12-20, with no amendment, after the explanation noted that the engine
cannot tell from a lost record whether the owning build still runs, which only
the person can check. Findings left to the follow-up review: the lock is
retained only after `pre` wrote its version and changelog evidence, so once the
lock is removed that evidence, and an unreadable record when present, still
block every release and snapshot under Q09, and the design does not say how a
person releases them after inspection; no acceptance row covers the removal
itself (confirmation, unchanged record only, evidence kept, report only when
non-interactive).

### Q23: How a running build excludes recovery and how a dead build is recognized

Question description: added after design review round 1, which found that
`recover` could transfer the retained lock and roll back a release while its
gate was still running in another window. The design needs a rule for when a
build is still live and when it is interrupted. It records the build owner,
the command processor that runs `build.bat` and starts `pre`, by process id
and creation time. While the record awaits its gate and that process is alive,
`recover` and the retry form refuse; a dead owner, by item 1's process probe,
is an interrupted build. `recover` run inside the recorded owner itself is also
allowed, since a command processor that accepts a new command has finished its
build. The alias `build` route starts each build in its own child command
processor, so its owner ends with the build; a `build.bat` typed at a prompt
has that console as owner.

Amended after design review round 2: the same-owner exception lets a gate
that calls another batch file running `recover` in the same live command
processor roll its own release back, and it contradicts the unconditional
refusal. The reviewer recommended a new option D, now the design: every build,
direct or aliased, runs in a dedicated build-scoped command processor that
`build.bat` starts itself; recovery and the retry refuse while a result is
awaited unless that owner is proved dead, an unverifiable probe included,
with no exception, and the owner is proved dead again under the lock.

Amended after design review round 3: the liveness rule is limited to the
state that needs it, a record in `awaiting-gate` without a gate result, where
a missing owner is unsafe and refused; every other pending state, a direct
snapshot or a release stopped in `preparing` included, is recovered through
the operation lock. The child command processor is synchronous and
non-interactive, transports the arguments unchanged and returns its status at
once; its one-use entry marker is cleared on entry, so a nested build never
inherits the exemption.

#### BBQ for Q23

A crane may not be dismantled while its operator is in the cab. The site can
check that the operator's cab light is on, which goes off when the operator
leaves; trust a sign "work in progress" that someone may have forgotten; or
assume every job lasts at most a day. When the operator works from the site
office instead of a cab, the office light stays on all day, so the operator
must dismantle it from the office or leave the office first. In this picture:
the crane is the pending release, dismantling is `recover`, the operator in the
cab is the build owner process, the cab light is its liveness through the
process probe, the forgotten sign is the record state alone, the one-day rule
is a time lease, and the site office is an interactive console that outlives
the build.

#### Options for Q23

- Option A: a live build owner: recovery waits while the recorded command
  processor lives, except from inside it; aliases run each build in its own
  command processor (the round 1 design).
  - pro: an interrupted aliased build frees recovery at once.
  - con: a gate that runs `recover` through another batch file inside the same
    live owner passes the exception and rolls its own release back.
  - con: a `build.bat` typed at a prompt keeps recovery from another window
    waiting until that console ends.
- Option B: no liveness rule: `recover` always proceeds.
  - pro: never blocked.
  - con: a live gate can be rolled back under it, the case the review found.
- Option C: a time lease: a gate older than a fixed duration counts as
  interrupted.
  - pro: no process lookup.
  - con: a long gate is cut off, a short interruption waits for the lease, and
    elapsed time alone proves nothing, as item 1's lock design says.
- Option D: a dedicated build-scoped owner for every build, direct or aliased,
  started by `build.bat` itself; recovery and the retry refuse while a result
  is awaited unless that owner is proved dead, an unverifiable probe refusing
  too, with no exception for a caller inside the owner; the owner is proved
  dead again under the lock (added after design review round 2, now the
  design).
  - pro: no gate can roll its own release back, whatever batch files it calls.
  - pro: every interrupted build, direct ones included, frees recovery at once
    from the same prompt, which stays usable.
  - con: the consuming `build.bat` contract gains a rule, starting its own
    command processor, which item 6's template installs.

#### Recommended option for Q23 (with arguments for this choice)

Option D: item 1 already identifies owners by process id and creation time and
refuses elapsed time as proof of an operation's end. Giving every build its own
owner makes that rule exact for direct and aliased builds alike, and removing
the exception closes the nested-recovery hole that option A left.

#### Answer to Q23: option D (with reason why it must be accepted as the answer)

Option D: recovery never races a running gate, not even one started from
inside the gate, and every interrupted build is recognized exactly.

User decision: confirmed — D: every build, direct or aliased, runs in a
dedicated build-scoped command processor that `build.bat` starts itself,
recorded by process id and creation time; while the record is in
`awaiting-gate` without a gate result, `recover` and the retry form refuse
unless item 1's process probe proves that owner dead, an unknown answer
refusing too, with no exception for a caller inside the owner, and the owner is
proved dead again under the lock; every other pending state is recovered
through the operation lock. Recorded 2026-12-20, with no amendment, after the
explanation followed a `crel` from a second window, an interrupted build, a
gate calling `crel` through another batch file and an unreadable probe
through each option. The dependencies recorded under Q05 and assumed by Q21
on this option hold; neither needs reconciling.

### Q24: How a stopped cleanup keeps the proof that a transaction finished

Question description: added after design review round 1, which found that a
cleanup deleting `record.json` before an evidence directory could leave
orphan evidence when a file changed or a deletion failed; under Q09, that
orphan evidence would then block every later release. The design deletes one
transaction's files in a fixed order, the handoff, the tag message, the
evidence directories and `record.json` last, then the empty directory; a
changed file or a failed deletion stops that transaction's deletion with its
record kept, so it stays provably finished and blocks nothing, and the next
cleanup resumes.

Amended after design review round 2: the same order applies inside each
evidence directory: its copies first, its `manifest.json`, which names the
owner, last, then the empty directory. While a copy remains, the manifest ties
the directory to its finished owner; a stop after the manifest leaves an empty
directory, which the shared leftover check already removes as residue holding
nothing.

Amended after design review round 3: since an acceptance now consumes its
listing before the first deletion (Q12), a stopped cleanup is resumed by a
fresh listing and its acceptance, never by replaying the consumed one.

#### BBQ for Q24

A warehouse clears out a finished order: the packing slips, the spare boxes
and, last, the order card that says the order is closed. If a box turns out to
belong to someone else, the clearing stops and the order card stays pinned, so
everyone still sees the order is closed; tomorrow's clearing carries on. If
the card went first, the leftover boxes would look like an open order nobody
can account for. In this picture: the order is a finished transaction, the
slips and boxes are its handoff, tag message and evidence directories, the
order card is `record.json`, a box belonging to someone else is a changed file
or a failed deletion, and the unaccounted boxes are orphan evidence.

#### Options for Q24

- Option A: delete `record.json` last, and inside each evidence directory its
  manifest last; stop a transaction's deletion with its record kept on any
  changed file or failure; resume at the next cleanup (the design, amended
  after design review round 2).
  - pro: a finished transaction keeps its proof while any file remains, so a
    stopped cleanup never blocks a release.
  - con: a transaction can stay partly cleaned until the next cleanup.
- Option B: delete `record.json` first, then the rest as far as possible.
  - pro: the transaction disappears from listings at once.
  - con: any leftover becomes orphan evidence, which Q09 treats as pending,
    blocking every later release.
- Option C: rename the transaction's files into a trash directory, then
  delete it.
  - pro: one rename hides them at once.
  - con: the trash still needs its own proof and recovery, and a rename across
    held files can fail the same way.

#### Recommended option for Q24 (with arguments for this choice)

Option A: removing the proof last is the only order in which every
intermediate state is either still provably finished or fully gone, so a
stopped cleanup can never turn a finished transaction into a blocking one.

#### Answer to Q24: option A (with reason why it must be accepted as the answer)

Option A: cleanup becomes resumable and harmless when it stops, and Q09's
strict rule on unproven evidence never fires because of the engine's own
cleanup.

User decision: confirmed — A: an accepted cleanup deletes one transaction's
files in a fixed order, its handoff, its tag message, its evidence directories
(inside each, the copies first, its `manifest.json` last, then the empty
directory) and its `record.json` last, then the empty transaction directory; a
changed file or a failed deletion stops that transaction's deletion with its
record kept, so it stays provably finished and blocks nothing, and a fresh
listing with its acceptance resumes the deletion. Recorded 2026-12-20, with no
amendment, after the explanation followed a held changelog copy that refused
its deletion through each option. Finding left to the follow-up review: a stop
after `record.json` and before the empty transaction directory leaves an empty
`a.release-transaction.<id>/` that the design does not classify, unlike the
empty evidence directory it treats as residue, and no acceptance row covers
that stop.

### Q25: How the tooling tag fetch treats a Git directory the project shares

Question description: added after design review round 5. Q13's qualification
fetches the tooling's tags once when a stopping command would stop for an
unknown or lower tooling version. When the tooling shares the project's common
Git directory, as in llm-shared's own release, where the tooling is the
project itself, the fetched tags land in the project's own tag namespace. The
project's tag checks read that namespace: the target's reservation, the
eligible releases, the changelog range and the snapshot base. The requirement
says that a release "is a local transaction; it never pushes" and that a
snapshot keeps "unchanged tags". The design body states the fetch for a tooling
with its own Git directory and leaves this case to this question.

Revised after design review round 6: no option establishes that a target free
locally is free upstream. The attempt runs only when the minimum would stop,
so even option A sees upstream tags only on those runs; a veto of a release by
a tag that exists only upstream would need a fetch on every run, which the
requirement's local transaction and the user's Q13 qualification do not ask
for, so it is not offered here.

#### BBQ for Q25

Two neighbors share one mailbox. One orders a catalog to check a price. With
separate mailboxes the catalog changes nothing for the other neighbor; in the
shared one it lands among the other neighbor's letters, which that neighbor
sorts every week. The catalog can land there, go into a temporary tray emptied
after reading, or not be ordered at all, the other neighbor fetching it by
hand. In this picture: the shared mailbox is the common Git directory, the
catalog the fetched tags, the weekly sorting the project's tag checks, and the
temporary tray a private ref namespace.

#### Options for Q25

- Option A: shared fetch: the same fetch as for a tooling with its own Git
  directory; the fetched tags join the shared namespace, even on a refused run
  or a snapshot, and every project tag check runs after the fetch on the
  updated set.
  - pro: one mechanism; on a run that fetches, the project's checks also see
    the upstream tags.
  - con: a refused run or a snapshot changes the project's tags, against the
    requirement's unchanged tags for a snapshot; the order of the fetch and the
    project's tag reads becomes part of every check.
- Option B: isolated fetch: when the tooling shares the project's common Git
  directory, the tags are fetched into a fresh namespace private to the
  invocation, `refs/release-workflow/tooling-tags/<owner>/*`, with automatic
  tag following off. The invocation keeps the fetched names and object ids
  through its last minimum check, combines them with the local tags for the
  minimum, and the locked replan checks them again, with eligibility and
  reachability at the current tooling HEAD, without another fetch. It then
  deletes its own private refs, on success and on refusal. Project tags, the
  project's own selections and the local describe value never read the
  private refs; a crashed invocation's namespace is never read again for
  version selection, is named by a diagnostic, and is removed only by hand, as
  the reference page documents.
  - pro: the project's tags stay unchanged on every path, as the requirement
    asks, and the user's Q13 qualification still holds.
  - con: per-invocation refs to keep, check and delete, and a rare crash
    residue a person removes by hand; the trailer does not describe the fetched
    tags.
- Option C: no fetch when the Git directory is shared: the command stops as
  without the qualification, naming `git fetch --tags` for the person to run.
  - pro: the simplest; no write at all.
  - con: the case the user's qualification wanted handled, a missing fetch
    failing a stopping command, still fails for llm-shared's own release; it
    skips the attempt the user confirmed.

#### Recommended option for Q25 (with arguments for this choice)

Option B: it keeps both rules at once, the user's qualification that
llm-shared checks its own tags were fetched and the requirement's unchanged
project tags. The private namespace holds nothing the project reads; being
private to the invocation, it is never reused after a crash, so a tag deleted
upstream never counts from a stale ref, and no invocation deletes another's.
The reviewers of rounds 5 and 6 favored isolation too.

#### Answer to Q25: option B (with reason why it must be accepted as the answer)

Option B: use a fresh private tag view for this invocation through the last
minimum check; check eligibility and reachability again at the current tooling
HEAD under the lock without another fetch; leave project tags, the project's
own selections and the local describe value independent of the private refs.
It is the only option that honors the Q13 qualification and the requirement's
local, tag-preserving transactions together. It does not establish that a
target free locally is free upstream.

User decision: confirmed — Option B, the private tag view: when the tooling
shares the project's common Git directory, the single fetch attempt writes into
a fresh namespace private to the invocation, used only for the tooling minimum
through the last minimum check and deleted afterwards, on success and on
refusal; project tags, the project's own selections and the trailer's describe
value never read it; a crashed invocation's namespace is diagnostic only and
removed by hand. Confirmed on 2026-12-21 through the decision picker, after
the explanation of the shared-directory case, with no amendment.

### Q26: What a title or notes made only of spaces do in a snapshot replacement

Question description: added after design review round 5. Q18 A keeps the
title on an empty console answer and the notes on an empty first note line,
refuses a payload whose first line is blank, takes answers as typed, spaces
included, and never clears the notes. It leaves open a console title answer
made only of spaces, and replacement notes made only of blank or space-only
lines, in the console or in a payload. Taken literally, a spaces-only title
becomes the release title in `version.txt` and in the tag's first line, and
blank-only notes would clear the notes, which Q18 forbids.

Revised after design review round 6: whitespace means spaces and tabs, and a
line ending is never part of a value. A zero-length console answer, an empty
first note line and a payload whose notes are absent (nothing after the first
line's ending) keep the value under every option. A supplied whitespace-only
value is a title answer or payload title made only of spaces and tabs, or
supplied notes whose every line is empty or whitespace only. A payload whose
first line is empty or whitespace only stays refused, and no route clears the
notes, under every option; the design body defines these inputs in the
snapshot section.

#### BBQ for Q26

A sign painter asks what to write on the shop sign. Saying nothing keeps the
old sign. Handing over a blank card is odd: the painter can paint a blank sign,
keep the old one, or hand the card back and ask again. In this picture: saying
nothing is an empty answer, the blank card a title made only of spaces,
painting it option C, keeping the old sign option B and handing the card back
option A.

#### Options for Q26

- Option A: refuse: a supplied whitespace-only title or supplied
  whitespace-only notes are refused with status 2 before any write, in a
  console and in a payload, naming the field; a zero-length answer and absent
  notes still keep the value; nothing is trimmed, so surrounding spaces, tabs
  and blank lines between note lines stay as typed.
  - pro: one rule for every route, matching the payload's refused blank first
    line; no unusable title is written and no answer is reinterpreted.
  - con: a console user has to start the snapshot again.
- Option B: keep: a supplied whitespace-only value counts as zero-length and
  keeps the current value, with a notice. For the title, only a console answer
  can receive this treatment: a payload whose first line is whitespace only is
  refused under every option.
  - pro: no refusal.
  - con: reinterprets what was typed, even with the notice, unlike the
    payload's refusal of a blank first line.
- Option C: literal title, protected notes: a whitespace-only console title
  answer is written as typed, the payload's whitespace-only first line staying
  refused; whitespace-only notes are refused.
  - pro: follows Q18's "taken as typed" literally for the title.
  - con: a title of spaces is stored in `version.txt`, where a later release
    may refuse it as empty or carry it into the tag: an unusable stored title
    either way.

#### Recommended option for Q26 (with arguments for this choice)

Option A: every input route then follows the payload's rule, so none writes an
unusable title or clears the notes, and nothing the person typed is altered.
The reviewers of rounds 5 and 6 favored status 2 too.

#### Answer to Q26: option A (with reason why it must be accepted as the answer)

Option A: it closes the gap Q18 left without trimming or reinterpreting an
answer.

User decision: confirmed — Option A, refuse: a supplied whitespace-only title
or supplied whitespace-only notes are refused with status 2 before any write,
in the console and in a payload, naming the field; a zero-length answer and
absent notes keep the value; nothing is trimmed. Confirmed on 2026-12-21
through the decision picker, after the explanation of the console and payload
cases, with no amendment.

### Q27: Who may retire residual evidence when no verified record can be recovered

Question description: added after design review round 5. After Q22's removal
of an abandoned lock, the evidence `pre` wrote, and an unreadable record when
one is present, stay pending under Q09. The design now gives a manual path:
copy the originals aside, reconcile the branch, tag, index and files, restore a
verified record when one is available, then run `recover`. When no verified
record can be recovered, that evidence blocks every release and snapshot
forever, since the engine never releases unknown evidence.

Revised after design review round 6: a retained lock proves neither which
evidence exists nor that it is complete, and a manifest proves only the bytes,
digests and owner of the files it copied, never the earlier branch, tag, commit
or index. Every option therefore acts on the transaction's whole identified
set: its transaction directory, with the unreadable record or none and any
`tag-message.txt`, every evidence directory whose manifest names its id, and its
handoff. Every option acts only after a complete reconciliation in which the
branch, tag, commit and index were checked against independently verified
evidence; while anything stays uncertain, the set stays and the block stays.

#### BBQ for Q27

A storage unit holds boxes, but its rental card is lost. The manager will not
rent the unit again while unexplained boxes sit there. Once the owner has
checked every box against the inventory, someone must be allowed to move them
to the archive room, or the unit stays closed for good. In this picture: the
boxes are the orphan evidence, the lost card the unreadable record, the
manager's refusal Q09, and moving the boxes to the archive room the
retirement.

#### Options for Q27

- Option A: documented human-only archive: after the reconciliation, with no
  build or engine command of the project running and no lock retained, the
  person moves the whole identified set, unchanged, into a fresh subdirectory
  of an archive location the inventory excludes by name,
  `a.release-archive/<timestamp>-<id>/` in the artifact home, never merging
  into or overwriting an existing one; evidence naming another transaction and
  standalone evidence stay; an inventory of the artifact home taken before and
  after shows exactly that set moved unchanged and every other entry
  unchanged, and `status` and the refusal diagnostics no longer report that
  id. The reference page explains it; the engine never moves anything.
  - pro: no engine code acts on unknown evidence; the originals survive; the
    person who reconciled decides.
  - con: a manual file operation, which a person can get wrong; moving only
    part of the set leaves it pending.
- Option B: engine retirement: a console-only `recover --retire-evidence`
  lists the whole identified set, asks for a confirmation that the
  reconciliation was done, and moves the set into a fresh archive subdirectory
  under the operation lock, rechecking each entry first; the non-interactive
  form never retires.
  - pro: exact moves of the complete set, rechecked under the lock and
    reported.
  - con: new engine surface that acts on evidence it cannot verify.
- Option C: deletion by hand: the reference page says the person may delete
  the whole identified set after the reconciliation; nothing is archived.
  - pro: nothing new to build.
  - con: the originals are lost, and a mistaken deletion cannot be undone.

#### Recommended option for Q27 (with arguments for this choice)

Option A: retiring the evidence stays a human decision after a human
reconciliation, the originals survive, and the engine keeps its rule of never
releasing unknown evidence. The reviewers of rounds 5 and 6 favored a
documented human-only archive.

#### Answer to Q27: option A (with reason why it must be accepted as the answer)

Option A: it gives the stuck case a way out without letting the engine judge
evidence it cannot verify.

User decision: confirmed — Option A, the human-only archive: after a complete
manual reconciliation with independent evidence, with no build running and no
lock retained, the person moves the whole residual set, unchanged, into a fresh
`a.release-archive/<timestamp>-<id>/` that the engine's inventory and cleanup
exclude, checked by a before-and-after inventory of the artifact home; the
engine never moves or deletes that set. Confirmed on 2026-12-21 through the
decision picker, after the explanation of the unreadable-record case, with no
amendment.

### Q28: How an empty transaction directory is classified

Question description: added after design review round 5. Under Q24 A,
`record.json` goes last and the empty `a.release-transaction.<id>/` after it.
A stop or a failed removal after the record is deleted leaves that empty
directory, and so can a stop between creating the directory and writing a
transaction's first record. A genuinely empty directory proves neither a
pending transaction nor a success. Item 4's shared leftover check already
removes an empty evidence directory left by a failed cleanup as residue, with a
notice (`tools/release_workflow/managed_evidence.py:28-29`). The amendment
suggested with Q24, residue removed with a notice, was not chosen, so it
grants no authorization. Whatever is chosen never extends to an unreadable
directory, a directory holding any file, or a retained lock.

Revised after design review round 7: whatever is chosen also never extends to
an empty transaction directory beside evidence naming its id or beside a
transaction handoff of its id; with its record lost, that handoff belongs to
the id's orphan set, pending under Q09, so the directory is part of that set,
not residue.

#### BBQ for Q28

After a move, an empty cardboard box sits in the hall with no label. It holds
nothing, so it blocks nobody, but it says nothing either. One can put it on the
list of things to throw out at the next clear-out, leave it in the hall, or
throw it out on sight. In this picture: the box is the empty transaction
directory, the clear-out list the cleanup listing, and throwing it out on sight
an automatic removal.

#### Options for Q28

- Option A: listed residue: a verified empty transaction directory blocks
  nothing and is listed as residue by the counting line and `cleanup`, deleted
  only on an accepted listing, like every other engine file. Having no file
  digest and no owner record, it gets a directory-specific check: the listing
  records its name, its file-system identity and that it was empty; the
  acceptance, holding the operation lock, checks again the same identity, the
  emptiness, that no evidence directory names its id and that no transaction
  handoff of that id exists, then removes that one directory nonrecursively; a
  replaced or repopulated directory is skipped and named.
  - pro: the same consent path as every deletion; nothing accumulates unseen.
  - con: one more listing entry until the next cleanup, and a directory check
    beside the file checks.
- Option B: left in place: it blocks nothing and is reported by a diagnostic,
  never listed or deleted by the engine.
  - pro: nothing new to delete.
  - con: empty directories accumulate until a person removes them by hand.
- Option C: removed automatically, with a notice, by the next listing or
  cleanup, as item 4 does for an empty evidence directory.
  - pro: no residue; item 4's precedent.
  - con: a deletion without the go-ahead the requirement asks for, which needs
    its own explicit authorization.

#### Recommended option for Q28 (with arguments for this choice)

Option A: it blocks nothing, keeps every deletion behind the person's
go-ahead, and leaves no residue that the person never sees. The reviewer of
round 5 favored leaving it in place, and noted that automatic removal needs an
explicit authorization; option A only lists it. The reviewer of round 6 now
favors option A, since an accepted listing supplies the consent and makes the
residue visible, provided the directory-specific check above.

#### Answer to Q28: option A (with reason why it must be accepted as the answer)

Option A: the empty directory gets a classification, and its removal happens
only on an accepted listing, after the directory-specific recheck.

User decision: confirmed — Option A, listed residue: a verified empty
transaction directory blocks nothing, is counted and listed with its name, its
file-system identity and its emptiness, and is removed nonrecursively only on
an accepted listing, after the acceptance, holding the operation lock, rechecks
the same identity, the emptiness, that no evidence directory names its id and
that no transaction handoff of that id exists; a replaced or repopulated
directory is skipped and named. Confirmed on 2026-12-21 through the decision
picker, after the explanation of the failed final removal, with no amendment.

### Q29: Whether the executable inputs include the two shared modules the artifact reader imports

Question description: added after design review round 5. Q15 A set the
executable inputs to the engine package, the `tools` package file above it and
the two launchers, the plan proving that this set covers every imported
module. Today `tools/release_workflow/artifacts.py` (lines 81-82 and 108-109)
lazily imports `tools.review_artifact_configuration` and
`tools.review_exchange_models` to read `.review-artifacts.ini`; those two
modules import only the standard library and each other. The coverage proof
would fail on them, and an edit to either during a gate would go unseen. The
reviewer asked either to remove that dependency from the engine's runtime path
or to include its modules, and to ask before the list grows.

Revised after design review round 6: the sentence above overstates the gap. A
tracked edit to either module is already seen during the gate by the
comparison of every tracked path, and already marks a consumer's tooling
modified. What their absence from the executable inputs misses is the
classification: for llm-shared's own release, a difference in them counts as
unrelated dirty work instead of refusing under decision 32, and an untracked
or ignored alternative that Python would load in their place, such as a
`tools/review_exchange_models/` package directory, goes unseen.

#### BBQ for Q29

A sealed toolbox is checked before and after each job, but the drill inside
borrows its charger from the shelf next to it. Either the charger is sealed in
the box too, or the drill gets its own charger, or the shelf's charger moves
into the box and the shelf borrows it back. In this picture: the toolbox is the
executable-input set, the drill the engine, the charger the two shared review
modules, and checking the box the fingerprint.

#### Options for Q29

- Option A: add both files: the executable inputs also hold
  `tools/review_artifact_configuration.py` and `tools/review_exchange_models.py`,
  bound exactly before any of their code runs: the bootstrap checks both
  sources exist, loads each from its exact path and registers it, so no other
  resolution is ever searched; a missing source refuses without fallback; the
  origin check after loading and the gate checks stay; the fingerprint records
  the absence of any alternative Python would resolve first, a package
  directory or an extension module of the same name. The coverage proof, lazy
  and transitive local imports included, fails whenever the actual import
  closure grows beyond the list.
  - pro: no code moves; the fingerprint covers exactly what runs.
  - con: an uncommitted edit to the review modules now refuses llm-shared's own
    release under decision 32, even with `--allow-unrelated-dirty`; the list
    names files outside the engine.
- Option B: remove the dependency: the engine reads `.review-artifacts.ini`
  through its own module inside `tools/release_workflow`, and Q15's list stays
  as agreed.
  - pro: a self-contained engine; Q15's list stays literal.
  - con: two readers of one configuration file, which tests must keep in
    agreement.
- Option C: move the artifact-home configuration and its error type into the
  engine package, the review exchange importing them from there.
  - pro: one reader; Q15's list unchanged.
  - con: the review tooling then depends on the release engine package, a
    refactor outside item 5's scope.

#### Recommended option for Q29 (with arguments for this choice)

Option A: it is the smallest change that makes the set true today, the
coverage proof keeps it true, and no configuration reader is duplicated or
moved. The reviewer of round 6 favored option A too, with the explicit binding
to the two named files.

#### Answer to Q29: option A (with reason why it must be accepted as the answer)

Option A: the fingerprint then covers every file the engine loads, the two
named sources being the ones loaded, with no second reader of the artifact
configuration.

User decision: confirmed — Option A, add both files:
`tools/review_artifact_configuration.py` and
`tools/review_exchange_models.py` join the executable inputs, bound exactly
before any of their code runs, loaded from their exact paths with no fallback
for a missing source, and the absence of any alternative Python would resolve
first is fingerprinted; the coverage proof fails whenever the import closure
grows beyond the list. Confirmed on 2026-12-21 through the decision picker,
after the explanation of an uncommitted review-module edit during
llm-shared's own release, with no amendment.
