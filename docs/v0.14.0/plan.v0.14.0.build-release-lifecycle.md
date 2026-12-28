# v0.14.0 build-release-lifecycle implementation plan -- guarded release, recovery and snapshot

Add the release lifecycle to the engine: `pre` and `post` around a project's
own build gate, a durable transaction that restores only what it wrote, the
next snapshot, and a cleanup that deletes only what was shown, each delivered
behind tests that start no process.

- **Foundations**: an isolated bootstrap, a repository mutex, a checked
  rollback, conditional Git writes, the tooling identity and the minimum
  version.
- **Transaction**: the handoff file, the durable record with its intents, the
  pending rules and the checked restoration.
- **Commands**: `pre`, `post`, `recover`, `snapshot`, `status` and `cleanup`,
  then the aliases, the reference page and the acceptance matrix.

> Markdown lint note: never leave a space immediately inside an inline code span
> (MD038); when a snippet starts or ends with a space, write that space as the
> literal token `[space]`, as in `` `[space]${x}` ``. End any line that would be
> only italic text with a period after the closing `_` (MD036).

## Plan goal for v0.14.0 build-release-lifecycle

Implement the approved [design](design.v0.14.0.build-release-lifecycle.md) and
[requirement](feature-request.v0.14.0.build-release-lifecycle.md), beside the
[focused draft](draft.v0.14.0.build-release-lifecycle.md). This is item 5 of the
[sibling release tooling umbrella](draft.v0.14.0.sibling_release_tooling.md);
it builds on the plans of
[item 1](plan.v0.14.0.release-project-root.md),
[item 2](plan.v0.14.0.version-sources.md),
[item 3](plan.v0.14.0.git-cliff-provisioning.md) and
[item 4](plan.v0.14.0.changelog-management.md).

- **Step 1 goal**: the bootstrap resolves only the `tools` package from the
  tooling root, binds the two shared review modules from their exact files, and
  one closed inventory names every executable input, proven complete by a test.
- **Step 2 goal**: the lock accepts a supplied capability and a confirmed
  removal, a repository mutex and an ancestry lookup exist, and the shared
  transition restores from disk without ever overwriting someone else's bytes.
- **Step 3 goal**: one adapter holds every Git write the lifecycle needs, each
  bound to an expected previous value, with the read-only identity and signing
  queries and the tag-only tooling fetch, and a simulation serves all of them
  without a process.
- **Step 4 goal**: the engine fingerprints the tooling that runs it, compares
  the declared minimum with the tooling's highest eligible release, fetches tags
  at most once when a command would stop, and carries the new options to the
  context.
- **Step 5 goal**: `pre`'s words are classified without a parser error on build
  arguments, the build-scoped owner is recognized from the process ancestry, and
  the handoff file is encoded, published and decoded exactly.
- **Step 6 goal**: a durable, strictly decoded record holds a transaction's
  baseline, plan, states, intents and capability, one scan decides what is
  pending or finished, and the four standalone writers consult it on admission.
- **Step 7 goal**: one restoration, built from the record and the evidence on
  disk, returns every owned element to its baseline or stops with the exact
  conflict, and `recover` runs it under the ownership rules.
- **Step 8 goal**: the eleven release checks run in the design's order without a
  project write, with the refusals that need no tag before the single fetch
  attempt, and end in one plan the locked replan rebuilds.
- **Step 9 goal**: under the lock, the release writes its versions and
  changelog, commits exactly the planned bytes, creates the unvalidated tag and
  retains the lock, restoring at once when any write fails.
- **Step 10 goal**: `pre` runs an ordinary build from the consuming build,
  publishes its handoff, and the launcher applies that handoff in its caller's
  scope or stops the build; the release path is complete and tested but stays
  refused to callers until Step 11 can receive its gate result.
- **Step 11 goal**: `post` accepts one first gate result from the build that ran
  the gate, validates an intact release by compare-and-swap, restores a red one,
  and maps every ordinary build status.
- **Step 12 goal**: `snapshot`, and `pre` for `snap`, move the project to its
  next snapshot in one owned commit without touching a tag, with the replaced
  title and notes validated before anything is fetched or written.
- **Step 13 goal**: `status` answers for one invocation without ever hiding
  uncertainty, and `cleanup` deletes only files that were shown, belong to a
  finished transaction and have not changed.
- **Step 14 goal**: the seven aliases reach the engine through the shared
  launcher, the reference page documents the contract, every acceptance row the
  engine can answer passes through `cli.main`, and the console, launcher and
  missing-engine rows pass as named native checks on the final sources.

## Scope anchors for v0.14.0 build-release-lifecycle plan

In scope:

- The package `tools/release_workflow/lifecycle/` and the foundation modules
  the design's "Foundation changes required by the build release lifecycle"
  table names.
- Both release launchers, `bin/release.doskey` and the reference pages.
- A representative consuming `build.bat`, kept as a test fixture.

Deferred to their owners:

- Installing the `build.bat` template and the missing-tooling branch in
  projects, and offering a tooling upgrade: item 6.
- The caller that reads `status`, `--invocation` and the admission file:
  item 7.
- The cutover of llm-shared's own `build.bat` and the retirement of
  `tools/dev_workflow`: item 8. This plan changes neither.
- Signed release tags: excluded from v0.14.0 by design Q03.

---

## Complexity Bound Clarification for v0.14.0 build-release-lifecycle

- **O(p) per phase**, with p the owned paths: one blob, one index entry, one
  digest and one comparison per path. No path is compared with every other.
- **O(s) for the dirty policy**, with s the entries of one status listing, plus
  s times the number of `.exempt-files` patterns, each compiled once.
- **O(e) for the pending scan and the inventory**, with e the entries of the
  artifact home's top level: one listing, then dictionary joins by transaction
  id.
- **Git calls are counted, not proportional to p**: blobs excepted, trees and
  index entries go through one call each. Tag eligibility keeps the bound of
  item 4's release history.

---

## File-based IO cost clarification for v0.14.0 build-release-lifecycle

The design's "File-based IO cost of the release lifecycle" sets the budget:

- Inputs of items 2 and 4 are read twice, in the preflight and under the lock.
- One status listing of the project and one of the tooling per phase.
- One atomic write per owned file, one evidence copy per replaced or deleted
  file, and a few atomic replacements of one small record.
- No directory tree is walked except the engine's own package, whose untracked
  files the tooling fingerprint needs; the artifact home is listed at its top
  level only.
- An ordinary build writes one handoff file and reads `version.txt` and the
  artifact home's top level.
- Network access is the conditional tooling fetch, at most once per
  invocation, and item 3's own download.

---

## Confirmed technical facts for v0.14.0 build-release-lifecycle viability

Physical line counts were taken at commit `3ddbc86e`.

Over the 650-line limit, a split required: none.

Risk band, 550 to 650 lines, no split forced:

- `tools/release_workflow/git.py`: 556. This plan leaves it unchanged; new Git
  operations go to new modules.
- `tools/release_workflow/changelog/planning.py`: 585. Unchanged.
- `tools/release_workflow/windows_child.py`: 619. Unchanged.
- `tests/unit/tools/release_workflow/version_support.py`: 552. Unchanged.

Close to the band, watched by their steps:

- `tools/release_workflow/tags.py`: 545. Unchanged.
- `tools/release_workflow/changelog/transition.py`: 526. Step 6 adds the
  admission call.
- `tools/release_workflow/managed_transition.py`: 502. Step 2 keeps the rebuilt
  restoration in its own module.

Every other changed Python file is below 470 lines. Every new file is created
below 500.

Other facts the steps rely on:

- `GitExecutionContext.run` accepts input bytes and returns text, so messages,
  index records and blobs need no change in `git.py`.
- `controlled_environment` removes an inherited `GIT_INDEX_FILE`; the adapter
  sets its own afterwards.
- `find_all_evidence` returns entries of both domains with their owner, and
  `LifecycleOwnership(lock, transaction)` is already accepted by
  `set_versions` and `apply_release_changelog`.
- `native_checks.v1.json` binds the digests of `bootstrap.py`, `git.py`,
  `invocation.py`, `windows_process.py` and `git_cliff/launcher.py`: Steps 1, 2
  and 4 must record it again.
- `.release.ini` and `.exempt-files` do not exist in llm-shared.

## Implementation facts fixed for v0.14.0 build-release-lifecycle

The design leaves these mechanics to the plan. Evidence is of two kinds:

- **Observed in scratch scripts** on Windows 11 (build 26200) with Git 2.56.1
  while this plan was written, never with engine code: the owner idiom, the
  argument capture, the handoff encoding, the launcher boundary, the expansion
  limit, the fetch flags, conditional refs, the replacement of a locked index,
  the hooks each plumbing command runs, and OpenPGP signing with a cached and
  an uncached passphrase.
- **Still due**: SSH signing, Ctrl+C at a prompt, the race between two linked
  worktrees, the alias as typed at a prompt, and every item above on the final
  sources. "Milestones of the lifecycle native record" says which step owes
  which.

The rules below apply decisions Q02, Q03, Q06 and Q10 of the
[implementation decisions](#implementation-decisions-for-v0140-build-release-lifecycle).

### Owner idiom of a consuming build

The dedicated command processor is started by `build.bat` on itself:

```bat
@echo off
if defined _release_owner_root if "%_release_owner_root%"=="%~dp0" goto release_owner
setlocal DisableDelayedExpansion
set "ERRORLEVEL="
set "_release_owner_root=%~dp0"
set _release_owner_self="%~f0"
REM The check of "Supported build arguments" runs here.
set "_release_owner_args=%*"
if not defined _release_owner_args set "_release_owner_args= "
"%SystemRoot%\System32\cmd.exe" /d /v:on /s /c "!_release_owner_self! !_release_owner_args!"
exit /b %ERRORLEVEL%
:release_owner
setlocal DisableDelayedExpansion
set "_release_owner_root="
set "_release_owner_self="
set "_release_owner_args="
set "release_build_root=%~dp0"
```

- The child reads its path and arguments by delayed expansion, so this line
  expands nothing a second time; quoted arguments and statuses arrive
  unchanged.
- Without arguments the variable gets one space: an undefined one would reach
  the child as the literal text `!_release_owner_args!`.
- An inherited variable named `ERRORLEVEL` would hide the child's status, so the
  parent clears it; the launchers do the same after their `setlocal`.
- The marker is cleared on entry, so a nested `build.bat` starts its own owner.
- The command line keeps the literal text
  `/c "!_release_owner_self! !_release_owner_args!"`, which the ancestry lookup
  matches.
- The nearest `cmd.exe` ancestor of the engine must be that process. A chain
  passes through the virtual environment's redirecting `python.exe`, which the
  lookup skips.

### Supported build arguments

Copying `%*` runs whatever follows an unquoted `&`. The parent `build.bat`,
before its `set "_release_owner_args=%*"`, and `bin/release_alias.bat`, before it
calls `build.bat`, therefore print the list and check it as text:

```bat
setlocal EnableExtensions DisableDelayedExpansion
set "_release_args_dir="
for %%N in (1 2 3 4 5) do if not defined _release_args_dir call :new_directory
if not defined _release_args_dir goto release_arguments_refused
set "_release_args_file=%_release_args_dir%\args.txt"
set "prompt=#"
(
  for %%a in (1) do (
    echo on
    for %%b in (1) do rem [%*]#
  )
) > "%_release_args_file%" 2>nul
@echo off
"%SystemRoot%\System32\findstr.exe" /r /c:"^#rem \[[^&|<>^%%!]*\]# *$" "%_release_args_file%" >nul 2>&1 && goto release_text_checked
goto release_arguments_refused
```

- **One positive test**: the only way on is status 0 from `findstr` on one
  complete line, from the opening mark to the closing one, with no refused
  character. A missing, empty, cut or unreadable capture, and a checker that is
  absent or fails, all take the refusal. `&&` reads the real status, while
  `%ERRORLEVEL%` can be shadowed by a variable of that name.
- **No arguments** give the complete line `#rem []#`, unlike an empty file.
- **Fresh directory**: `:new_directory` runs `md` on a random name under
  `%TEMP%` and keeps it only when `md` succeeded, so an existing one is never
  reused. Both exits remove it. Nothing of the capture shows on the console.
- **Quotes**: once the text passed, a loop under delayed expansion counts them.
  Pairs that group words are supported, as in `-k "x y"`, `--x="a b"` and `""`.
  An odd count and `\"`, which makes a literal quote, are refused. A quote that
  still reaches a token is refused by item 1's rule, so both agree.
- **Refused** with status 2, inside quotes too: `& | < > ^ % !`. A list that is
  only `/?` is refused as well, since `rem` answers it with its help.
- Text that the calling prompt has already split into two commands never
  reaches this check.
- In the scratch run, eight lists with a refused character and three with bad
  quotes were refused. Five broken captures or checkers refused a harmless list
  and a marker command alike, and the marker never ran.

### Encoding of a handoff value

- The file is UTF-8 with CRLF line endings, called under codepage 65001.
- Each value is written as `@set name=value` without surrounding quotes, with
  `^` before each of `^ & | < > ( ) " !`, and `%` doubled.
- A first line detects the caller's delayed-expansion mode with
  `@if "!!"==""` and jumps to one of two blocks. The block for the enabled
  mode first turns `^` into `^^` and `!` into `^!` in a value that holds an
  `!`.
- Checked in both modes with percent signs, exclamation marks, carets,
  redirections, unbalanced quotes, leading and trailing spaces, an empty value
  and non-ASCII text.

### Size of a handoff value

- A `set` line of 40000 characters in a called file was read completely, so the
  file itself loses nothing. A later `%name%` on a command line that passes
  8191 characters does lose it: the command was dropped or failed, once
  without any message.
- **Limit** (plan decision Q10): a title or argument list whose encoded value exceeds 7000
  UTF-16 code units is refused with status 2; exactly 7000 passes. The unit is
  that of `cmd`, and the count runs over the encoded value alone, without
  `@set name=`. The two expansion modes can encode a value differently; the
  longer form counts.
- **Where**: the arguments when `pre` scans them; the effective title, replaced
  or kept, in ordinary `pre`, `pre rel`, `pre snap` and direct `snapshot`. The
  check comes before any fetch and any project write, and again at each locked
  replan. A direct snapshot writes no handoff, but every later build would
  refuse the title it leaves.
- The margin left for the gate's own command line is a constraint on consumers,
  not a proof for any command they may write.

### Forms of the identifiers

The design's wording is the authority for the first two rows: "A transaction id
is the local start time and 16 random hexadecimal digits, such as
`20261216T101502-8f3c2a91d04e7b65`", and an invocation identifier has "at least
16 random lowercase hexadecimal digits".

| Identifier | Form | Issued by | Read by |
| --- | --- | --- | --- |
| Transaction id | 8 digits, `T`, 6 digits, `-`, 16 lowercase hexadecimal digits | The engine, in Step 6 | `--transaction`, `release_transaction`, file names |
| Invocation id | 16 to 64 lowercase hexadecimal digits | The caller | `--invocation` |
| Ordinary build id | 32 lowercase hexadecimal digits | The engine, fresh for each ordinary `pre`, whatever `--invocation` holds | File name and `release_handoff_id` |
| Listing handle | 8 to 64 lowercase letters, digits or hyphens | The caller | `--listing` |

- `<id>` in a handoff's file name is the transaction id of a release or a
  `pre snap`, as the design says, and the ordinary build id otherwise. Both are
  32 characters long.
- One module holds the four patterns. The issuer, the option parser, the
  handoff decoder and the inventory use them; no id is changed to fit.

### Launcher channel for the handoff path

For `pre` only, the engine's stdout goes to a new file in a fresh directory,
made as above; stderr and stdin stay on the console. After a zero status the
launcher runs:

```bat
set "_release_handoff="
set "_release_id="
set "_release_line="
set "_release_extra="
"%SystemRoot%\System32\findstr.exe" /n "^" "%_release_out%" > "%_release_out%.lines" 2>nul || goto handoff_refused
"%SystemRoot%\System32\findstr.exe" /r /c:"^1:.*\\a\.release-handoff\.[0123456789abcdefT-][0123456789abcdefT-]*\.bat$" "%_release_out%.lines" >nul 2>&1 || goto handoff_refused
for /f "usebackq delims=" %%L in ("%_release_out%.lines") do if defined _release_line (set "_release_extra=1") else set "_release_line=%%L"
if not defined _release_line goto handoff_refused
if defined _release_extra goto handoff_refused
set "_release_handoff=%_release_line:~2%"
if not exist "%_release_handoff%" goto handoff_refused
if exist "%_release_handoff%\" goto handoff_refused
for %%F in ("%_release_handoff%") do set "_release_name=%%~nxF"
set "_release_id=%_release_name:~18,-4%"
if "%_release_id:~31,1%"=="" goto handoff_refused
if not "%_release_id:~32%"=="" goto handoff_refused
set "_release_stamp=0"
set "_release_hex=%_release_id%"
if not "%_release_id:~8,1%%_release_id:~15,1%"=="T-" goto handoff_id_parts
set "_release_stamp=%_release_id:~0,8%%_release_id:~9,6%"
set "_release_hex=%_release_id:~16%"
:handoff_id_parts
for /f "delims=0123456789" %%I in ("%_release_stamp%") do goto handoff_refused
for /f "delims=0123456789abcdef" %%I in ("%_release_hex%") do goto handoff_refused
if "%release_handoff_mode%"=="0" goto handoff_ready
if "%_release_handoff:!=%"=="%_release_handoff%" goto handoff_ready
set "_release_handoff=%_release_handoff:^=^^%"
set "_release_handoff=%_release_handoff:!=^!%"
:handoff_ready
endlocal & set "release_handoff_path=%_release_handoff%" & set "release_handoff_expected=%_release_id%" & set "release_handoff_codepage=%_release_cp%"
set "release_handoff_id="
call "%%release_handoff_path%%"
```

- **Physical lines**: `for /f` alone skips blank lines and lines that start with
  `;`. The output is therefore numbered first, so each physical line counts and
  none is skipped. A second line of any kind refuses the output.
- **Whole name**: the first line must end with `a.release-handoff.<id>.bat` and
  its normal CRLF ending. The path must name an existing file, not a directory.
- **Id**: the pattern admits the characters of both forms; the lines after it
  check the length and each part, so the id has exactly one of the two forms
  that "Forms of the identifiers" gives a handoff.
- The path and the expected id are cleared before the read, so an inherited
  value never stands in for a missing line. Every refusal comes before the call,
  with status 1.
- Scratch run: 33 outputs in both expansion modes, each with an inherited path
  of an older complete handoff. The two valid ones, one for each form of id,
  were called; the 31 others called nothing. Among them were the wrong
  extension, the extra blank line, the `;` line and eleven ids made of allowed
  characters in a wrong form.
- A refusal here deletes no lifecycle evidence. After a release it names
  `crel`; the transaction id is in the engine's own message on stderr.
- The launcher checks the name, not the home, which the design's single stdout
  line does not give. The engine resolves the home and prints the path only
  after reading the published file back from it; a test covers that.
- `pre` prints everything else on stderr, Step 13's counting line included.
- `bin/release_alias.bat` reads the root with the same rule: cleared first, one
  physical line, and an existing `build.bat` file under it.
- The launcher sets `release_handoff_mode` before its own `setlocal`, with
  `if "!!"==""`, which is true only when the caller enabled delayed expansion.
- The `endlocal` line is expanded before it runs, so the fresh values replace
  any stale one of the caller. Without the escaping, a path holding `!` failed
  for a caller in the enabled mode.
- `release_handoff_id` is cleared before the call, so a truncated file leaves it
  empty.
- Every exit, success or failure, restores the codepage after the call, clears
  the launcher's own variables and deletes the temporary file.

### Tag-only fetch of the tooling

```text
git fetch --no-tags --no-prune --no-recurse-submodules --no-write-fetch-head
  --no-auto-maintenance --refmap= <remote> refs/tags/*:<destination>
```

- With `tagOpt = --tags` configured, only the explicit mapping was fetched; no
  remote-tracking ref and no `FETCH_HEAD` appeared.
- An existing tag of the same name made the fetch fail and stayed unchanged.

### Conditional Git writes and signing

- `update-ref <ref> <new> <old>` refuses a changed ref, and an all-zero old
  value refuses an existing one.
- Holding `index.lock` made a concurrent `git add` fail; renaming the prepared
  index over it changed the owned entry only and kept another staged entry.
- `update-ref` ran `reference-transaction`; `read-tree`, `update-index` and
  `write-tree` ran `post-index-change`, on a private index too;
  `hash-object` and `commit-tree` ran no hook. An empty `core.hooksPath` on one
  call silenced `post-index-change`.
- `commit-tree` ignores `commit.gpgSign`: signing must be requested with `-S`.
- `gpg.program` set to a shell wrapper adding `--batch --pinentry-mode error`
  fails at once for a passphrase that is not cached, and signs when it is.

### Closed set of executable inputs

- The engine imports two modules outside its package, both named by the
  design.
- It also reads one data file outside it,
  `templates/changelog-fixes.template.toml`, through
  `changelog/inputs.py:58`. The inventory of Step 1 holds it with the package's
  own data files, `changelog/cliff.toml` and `git_cliff/bundles/`.

### Milestones of the lifecycle native record

This schedule applies plan decision Q03. Each milestone includes the
earlier ones, and a later edit of a recorded file makes the record stale.

| Step | Milestone | Checks added |
| --- | --- | --- |
| 10 | `step-10` | Owner and its lookup, argument forms and refusal, launcher boundary in both expansion modes |
| 11 | `step-11` | Green, red and killed releases, the last-failed gate, a launcher that cannot run `post` |
| 12 | `step-12` | `build.bat snap`, then a later `build.bat` |
| 13 | `step-12`, recorded again | None: the same checks, since `pre.py` and `post.py` changed |
| 14 | `final` | Typed aliases, `b snap` and `b` included, missing tooling, interruption, signing, worktree race, fetch, hook sentinel |

---

## Current test-tree validation snapshot for v0.14.0 build-release-lifecycle

Existing test packages that v0.14.0 build-release-lifecycle must not break:

- `tests/unit/tools/release_workflow/`: items 1 to 4, extended as listed per
  step.
- `tests/acceptance/release_workflow/`: unchanged.
- `tests/unit/tools/test_instruction_structure/`: unchanged; `senv.doskey` is
  not edited.

New test leaf directories, directly in `tests/unit/tools/release_workflow/`,
one per production module with topic files beside it. Each has an `__init__.py`
holding a one-line docstring and `# eof`:

- Step 1: `test_executable_inputs/`.
- Step 2: `test_process_ancestry/`, `test_repository_mutex/`,
  `test_managed_restoration/`.
- Step 3: `test_git_objects/`, `test_git_refs/`, `test_git_index/`,
  `test_git_queries/`, `test_git_write_simulation/`.
- Step 4: `test_lifecycle_tooling/`, `test_lifecycle_tooling_minimum/`.
- Step 5: `test_lifecycle_words/`, `test_lifecycle_handoff/`,
  `test_lifecycle_owner/`.
- Step 6: `test_lifecycle_record/`, `test_lifecycle_transaction/`,
  `test_lifecycle_pending/`, `test_lifecycle_admission/`.
- Step 7: `test_lifecycle_restoration/`, `test_lifecycle_recover/`.
- Step 8: `test_lifecycle_annotation/`, `test_lifecycle_dirty/`,
  `test_lifecycle_preflight/`.
- Step 9: `test_lifecycle_committer/`, `test_lifecycle_preparation/`.
- Step 10: `test_lifecycle_pre/`, `test_lifecycle_native_evidence/`.
- Step 11: `test_lifecycle_validation/`, `test_lifecycle_post/`.
- Step 12: `test_lifecycle_snapshot_inputs/`, `test_lifecycle_snapshot/`.
- Step 13: `test_lifecycle_status/`, `test_lifecycle_inventory/`,
  `test_lifecycle_cleanup/`.
- Step 14: `test_lifecycle_build_route/`, `test_lifecycle_acceptance/`.

---

## Runtime file note for v0.14.0 build-release-lifecycle plan

All of these are ignored by the artifact home's `.gitignore`; none is a project
file:

- `a.release-transaction.<id>/record.json` and `tag-message.txt`: kept until a
  confirmed cleanup.
- `a.release-handoff.<id>.bat`: one per successful `pre`, kept until a
  confirmed cleanup.
- `a.version-transition.*` and `a.changelog-transition.*`: evidence of items 2
  and 4, owned by the transaction id.
- `a.release-cleanup.<handle>.json` and `a.release-cleanup.handles.json`:
  coordination state, never listed.
- `a.release-archive/`: written by a person only, never read by the engine.
- `refs/release-workflow/tooling-tags/<owner>/`: private refs, deleted by the
  invocation that made them.
- Temporary capture directories in `%TEMP%`: one for each argument check, made
  by `build.bat` or the alias launcher, and one for the output of each `pre` or
  alias root lookup, made by the launcher. Each is removed on every exit by the
  file that made it, and none is lifecycle evidence.

---

## Shared execution command checklist for all v0.14.0 build-release-lifecycle steps

Apply this checklist for every numbered step, filling in the step-specific
paths.

1. Start or resume the step journal with `pw step-journal <x>`; count the lines
   of every file the step lists, package initializers included.
2. Write the step's tests first and confirm through groundhog that they fail
   at the intended boundary; then implement that boundary.
3. Run the step's targeted tests through groundhog, with the named existing
   regressions.
4. Run the step's `rg` checks and read every match; a match is a lead, not
   automatically a fault.
5. When the step edits a file whose digest a committed recording holds, the
   lifecycle record included from Step 10 on, run the matching recorder alone,
   not beside a test batch, and commit the refreshed recording. This comes
   before the gate, whose test refuses a stale digest; a later edit of such a
   file repeats it.
6. Resolve and run the command printed by `pw scope day`; follow its printed
   repair and restart lines until it reports `exit=0`. Never freeze a selector.
7. Count the lines again and compare them with the step's line-budget
   checkpoint. A Python file above 650 lines stops the step until its split
   guidance is applied; an estimate exceeded at or below 650 is recorded as
   variance, not missing work.
8. Record evidence and counts in the matching step of the
   [validation plan](plan.v0.14.0.build-release-lifecycle.validation.md), with
   repository-relative paths only, then follow the normal implementation-check,
   review and authorized commit workflow.

---

## Ready-to-run command templates for all v0.14.0 build-release-lifecycle steps

Follow [run-pw](../../instructions/run-pw.md),
[command execution](../../rules/run_commands.md) and
[groundhog](../../instructions/groundhog.md). Resolve `<LLM_SHARED_DIR>` from
the location of the canonical instruction; it is documentation notation, not
an environment variable.

- Line count before and after: `[System.IO.File]::ReadAllLines($path).Count`
  in PowerShell.
- Targeted tests: `& "<LLM_SHARED_DIR>\bin\ghog.bat" single <step test files>`.
- Grep checks: the step's own `rg` commands, from the project root.
- Shared gate loop: run
  `& "<LLM_SHARED_DIR>\bin\prompt_workflow.bat" scope day` and execute the
  printed `ghog` command through the resolved `ghog.bat` launcher.
- Final coverage proof (Step 14): `scope day --full=cov`, executed the same
  way.
- git-cliff native record (Steps 1, 2 and 4):
  `& .\venvs\<project venv>\Scripts\python.exe -m tests.unit.tools.release_workflow.git_cliff_native_checks --milestone final --output tests\unit\tools\release_workflow\test_git_cliff_native_evidence\native_checks.v1.json`.
- Lifecycle native record (Steps 10 to 14, with the milestone of the table
  above):
  `& .\venvs\<project venv>\Scripts\python.exe -m tests.unit.tools.release_workflow.lifecycle_native_checks --milestone <milestone> --output tests\unit\tools\release_workflow\test_lifecycle_native_evidence\lifecycle_checks.v1.json`.

No step schedules a direct `pytest` or `check.bat` call.

---

## Performance-gate assessment for v0.14.0 build-release-lifecycle

No Step 0 timeout gate or `xfail` is warranted. The design's cost promises are
counts: two reads of each input, one status listing per repository and phase,
one fetch at most, three ref updates at most. Each owning step asserts them by
counting calls on the simulation. Groundhog's lifecycle gate applies to every
new test, with no duration exclusion.

---

## Shared test architecture for v0.14.0 build-release-lifecycle

- **Process-free**: no test starts Git, Python, `cmd` or a signing program.
  Files live in `tmp_path`; clock, process ids, random ids, prompts and the
  process probe are injected.
- **Git writes**: `git_write_simulation.py` (Step 3) extends
  `repository_simulation.py`'s declared history with objects, refs, index
  entries, status, remote tags and one injected failure per operation.
- **Stoppable runs**: `lifecycle_support.py` (Step 6, extended in Steps 7 to 9)
  abandons a run at a named boundary, then opens a fresh context on the same
  directory with a chosen state for the lock owner and the build owner.
- **Batch text**: `command_expansion_model.py` (Step 5) models how `cmd` reads
  a handoff. Launcher files are checked as text and by the native record.
- **Native record**: `lifecycle_native_checks.py` (Step 10) is started by hand
  and imported by no test. Its committed record holds each check's expected
  and observed result with the digests of the files it exercised.
- **One scenario per test**, and a property test where the input domain is
  large and the function pure: build words, handoff values and the record
  codec.

---

## Numbered steps for v0.14.0 build-release-lifecycle

### Step 1. Bootstrap isolation and the bound executable inputs

#### Step 1 -- analysis and intent for bootstrap isolation

Issues to address:

- `tools/release_workflow/bootstrap.py:235` inserts the tooling root in
  `sys.path`, so an ignored `argparse.py` at that root would load in place of
  the standard module.
- `artifacts.py` lazily imports `tools.review_artifact_configuration` and
  `tools.review_exchange_models` by search, so a package directory of the same
  name would win over the source file.
- Nothing lists the files the engine loads, so a later fingerprint could miss
  one.

Fix intent:

- `executable_inputs.py`: the closed inventory, the exact binding of the two
  review modules and the search for their alternatives. It imports the standard
  library only, so the bootstrap can load it as one of its private helpers.
- `bootstrap.py`: register the `tools` package from `<root>/tools/__init__.py`
  with `<root>/tools` as its only search location, leave `sys.path` alone, then
  bind the review modules before the engine module is imported.
- A coverage test derives the engine's local import closure and its data files
  from the sources and compares them with the inventory.

Expected outcome:

- A root-level module named like a standard one never loads.
- A missing review source refuses with status 2 before either module runs, with
  no fallback to bytecode.
- The coverage test fails as soon as the import closure or a data file read
  outside the inventory grows.

Step framing:

- Design link: "Tooling identity, modified tooling and the minimum version" and
  the `bootstrap.py` row of "Foundation changes required by the build release
  lifecycle"; Q15, Q29.
- Execution checklist reference: [Shared execution command checklist for all
  v0.14.0 build-release-lifecycle
  steps](#shared-execution-command-checklist-for-all-v0140-build-release-lifecycle-steps).
- Command reference: [Ready-to-run command templates for all v0.14.0
  build-release-lifecycle
  steps](#ready-to-run-command-templates-for-all-v0140-build-release-lifecycle-steps).

#### Step 1 -- implementation for bootstrap isolation

**Files involved**:

- `tools/release_workflow/executable_inputs.py` (new, to be created).
- `tools/release_workflow/bootstrap.py` (existing, to be updated).
- `tests/unit/tools/release_workflow/test_executable_inputs/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_closure_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_bootstrap/test_bootstrap_isolation_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/launcher_simulation.py` (existing, to be updated: the simulated run restores the `tools` registration instead of the import path).
- `tests/unit/tools/release_workflow/git_cliff_native_checks.py` (existing, to be updated: the bootstrap checks bind `executable_inputs.py` too).
- `tests/unit/tools/release_workflow/test_git_cliff_native_evidence/test_git_cliff_native_evidence_tdd.py` (existing, to be updated: same sources in its catalog).
- `tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json` (existing, to be updated: recorded again at milestone `final`, checklist item 6).

**Tests first**:

- Isolation: an `argparse.py` at the tooling root that writes a marker file
  never runs; `sys.path` is the same list before and after `bootstrap.main`.
- Binding: both modules load from their exact files, `review_exchange_models`
  first; a later `import` returns the bound objects; each origin is the expected
  file.
- Alternatives: a package directory of the same name whose `__init__.py` writes
  a marker never runs, also through the artifact-home lookup, and an extension
  module of the same name is reported; both are named by `alternatives(root)`.
- Missing source: with only a sourceless `.pyc` beside it, status 2 names the
  source and neither module ran.
- Closure: every `tools.` import found in the syntax trees of the inventory's
  modules, at module level, inside functions and under `TYPE_CHECKING` alike,
  names an inventory file; every dynamic import and `__file__`-based read is in
  a declared list, and an undeclared one added to a copied tree fails the check.
- Existing `test_bootstrap`, `test_launchers`, `test_artifacts` and
  `test_git_cliff_download_worker` cases pass unchanged.

**Classes and behavior**:

- `executable_inputs.inventory(root) -> ExecutableInputs`: the files under
  `tools/release_workflow` (bytecode caches excluded), `tools/__init__.py`, the
  two review modules, `bin/release_workflow.bat`, `bin/release_alias.bat`, and
  `templates/changelog-fixes.template.toml`, which `changelog/inputs.py:58`
  reads.
- `executable_inputs.bind_review_modules(root) -> None`: check both sources,
  load each with a source loader on its exact path, register it in `sys.modules`
  and on the `tools` package, then check its origin.
- `executable_inputs.alternatives(root) -> tuple[Path, ...]`: package
  directories and extension modules Python would resolve before either source.
- `bootstrap.main`: the release and `gcliff` entry kinds bind both modules; the
  download worker imports neither and skips the binding.

**Completion criteria**:

- `rg -n 'sys.path.insert' tools/release_workflow` finds nothing.
- The closure test passes on the current tree and fails on its seeded undeclared
  import.
- The native check record is refreshed and its test passes.
- The command printed by `pw scope day` reports its objective (`exit=0`).

#### Step 1 -- addendums for bootstrap isolation

Line-budget checkpoint:

- [ ] `tools/release_workflow/executable_inputs.py`: before 0; below-550 safe; ceiling <= 650; expected 210 (advisory).
- [ ] `tools/release_workflow/bootstrap.py`: before 279; below-550 safe; ceiling <= 650; expected +40 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 300 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_closure_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 200 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_bootstrap/test_bootstrap_isolation_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 260 (advisory).
- [ ] `tests/unit/tools/release_workflow/launcher_simulation.py`: before 251; below-550 safe; ceiling <= 650; expected +20 (advisory).
- [ ] `tests/unit/tools/release_workflow/git_cliff_native_checks.py`: before 344; below-550 safe; ceiling <= 650; expected +5 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_git_cliff_native_evidence/test_git_cliff_native_evidence_tdd.py`: before 313; below-550 safe; ceiling <= 650; expected +5 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json`: before 533; no Python line gate; expected +0 (advisory).

Split guidance:

- `bootstrap.py` stays a thin caller: anything beyond the registration goes to
  `executable_inputs.py`.

Full workflow timing run readiness:

- `ghog single` on the Step 1 test files, then the command printed by
  `pw scope day`.

Time-gated status for Step 1:

- No perf gate is affected; every new test call stays under one second.

---

### Step 2. Process, lock and shared transition foundations

#### Step 2 -- analysis and intent for lock and transition foundations

Issues to address:

- `OperationLock.retain` generates the capability itself, so a stop between
  retaining and recording it would lose the lock.
- `transition_mutex` waits one second for a per-root name; no name exists for
  the repository that linked worktrees share.
- `managed_transition._put_back` overwrites a file someone changed since the
  transition wrote it.
- Restoring needs the in-memory handle, and `check_leftover` stops on the kept
  evidence of a finished release.

Fix intent:

- `operation_lock.py`: `retain` takes an optional supplied capability; a
  read-only inspection describes the record; a confirmed removal deletes one
  exact abandoned retained record under the transition mutex.
- `windows_process.py`: the mutex takes its wait bound as an argument; its
  default stays one second.
- `process_ancestry.py`: the parent chain of the current process with creation
  times and command lines.
- `managed_restoration.py`: the rebuilt restoration, so `managed_transition.py`
  (502 lines) does not enter the risk band.
- `managed_transition.py`: the rollback compares before each write, and
  `check_leftover` takes the finished owners.

Expected outcome:

- A concurrent edit during a rollback is kept, reported unrestored with its
  retained copy, status 3.
- Evidence of a finished owner stays in place without stopping a writer; pending
  and unknown owners still stop it.

Step framing:

- Design link: "Lock ownership across the pre, post and recover processes",
  "Restoration rebuilt from persisted evidence", "Conflict checks per owned
  element" (last paragraph), "Serialization of release mutations within and
  across worktrees"; Q08, Q20, Q22.
- Execution checklist reference: [Shared execution command checklist for all
  v0.14.0 build-release-lifecycle
  steps](#shared-execution-command-checklist-for-all-v0140-build-release-lifecycle-steps).
- Command reference: [Ready-to-run command templates for all v0.14.0
  build-release-lifecycle
  steps](#ready-to-run-command-templates-for-all-v0140-build-release-lifecycle-steps).

#### Step 2 -- implementation for lock and transition foundations

**Files involved**:

- `tools/release_workflow/operation_lock.py` (existing, to be updated).
- `tools/release_workflow/lock_records.py` (existing, to be updated).
- `tools/release_workflow/windows_process.py` (existing, to be updated).
- `tools/release_workflow/process_ancestry.py` (new, to be created).
- `tools/release_workflow/repository_mutex.py` (new, to be created).
- `tools/release_workflow/managed_transition.py` (existing, to be updated).
- `tools/release_workflow/managed_restoration.py` (new, to be created).
- `tools/release_workflow/managed_evidence.py` (existing, to be updated).
- `tests/unit/tools/release_workflow/test_process_ancestry/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_process_ancestry/test_process_ancestry_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_repository_mutex/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_repository_mutex/test_repository_mutex_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_managed_restoration/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_managed_restoration/test_managed_restoration_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_operation_lock/test_operation_lock_capability_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_windows_process/test_windows_process_tdd.py` (existing, to be updated).
- `tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_restore_tdd.py` (existing, to be updated).
- `tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_leftover_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json` (existing, to be updated: recorded again at milestone `final`, checklist item 6).

**Tests first**:

- Lock: `retain` with a supplied capability is transferable with it; without
  one, today's behavior; an invalid capability is refused before the record
  changes.
- Lock inspection and removal: the inspection changes nothing; the removal
  deletes only the exact record shown, refuses a changed one and calls the
  caller's recheck inside the mutex.
- Mutex: two linked worktrees give one name, two repositories give two; the wait
  bound reaches the kernel call; a timeout is a contention failure.
- Contention: no message when the mutex is free; one stderr line when the first
  attempt finds it held, then the bounded wait.
- Ancestry: a fake process table gives the chain; a parent created after its
  child ends it as a reused process id; an unreadable command line is reported
  as unknown, never as a match.
- Rollback: a file changed between the write and the rollback keeps its bytes;
  the others are restored; status 3 names the retained copy.
- Rebuilt restoration: replaced, created, deleted and absent files; an early
  conflict changes nothing; a late conflict stops the later writes; an already
  restored file is left alone; a repeated run is a no-op.
- Leftover: finished, pending, unknown and standalone owners, and residue.

**Classes and behavior**:

- `OperationLock.retain(handoff, *, secret=None)`;
  `inspect_lock(prepared) -> LockView`;
  `remove_abandoned(view, *, still_abandoned)`.
- `windows_process.transition_mutex(name, *, wait_ms=1000)`;
  `repository_mutex.repository_mutex(common_directory, *, wait_ms)` builds the
  name from the directory's file identity, as the per-root name is built, and
  waits 60 seconds at most because a tag fetch can hold it.
- `process_ancestry.ancestors(*, table=NATIVE) -> tuple[Ancestor, ...]`, each
  `Ancestor(identity, executable, command_line)`, nearest first, read with
  `NtQueryInformationProcess` through item 1's native seam.
- `managed_restoration.plan_restoration(entries, expected) -> RestorationPlan`
  classifies every file, then `restore_file(step)` compares the engine-written
  bytes immediately before each write. Both take digests, never a live handle.
- `check_leftover(declaration, owner, ports, *, finished=frozenset())`.

**Completion criteria**:

- Items 2 and 4 regressions pass: `test_version_transition`,
  `test_changelog_transition`, `test_managed_transition`,
  `test_release_locking`.
- The native check record is refreshed, since `windows_process.py` changed.
- The command printed by `pw scope day` reports its objective (`exit=0`).

#### Step 2 -- addendums for lock and transition foundations

Line-budget checkpoint:

- [ ] `tools/release_workflow/operation_lock.py`: before 244; below-550 safe; ceiling <= 650; expected +90 (advisory).
- [ ] `tools/release_workflow/lock_records.py`: before 71; below-550 safe; ceiling <= 650; expected +15 (advisory).
- [ ] `tools/release_workflow/windows_process.py`: before 132; below-550 safe; ceiling <= 650; expected +10 (advisory).
- [ ] `tools/release_workflow/process_ancestry.py`: before 0; below-550 safe; ceiling <= 650; expected 170 (advisory).
- [ ] `tools/release_workflow/repository_mutex.py`: before 0; below-550 safe; ceiling <= 650; expected 60 (advisory).
- [ ] `tools/release_workflow/managed_transition.py`: before 502; below-550 safe; ceiling <= 650; expected +35 (advisory).
- [ ] `tools/release_workflow/managed_restoration.py`: before 0; below-550 safe; ceiling <= 650; expected 280 (advisory).
- [ ] `tools/release_workflow/managed_evidence.py`: before 450; below-550 safe; ceiling <= 650; expected +20 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_process_ancestry/test_process_ancestry_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 220 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_repository_mutex/test_repository_mutex_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 110 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_managed_restoration/test_managed_restoration_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 380 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_operation_lock/test_operation_lock_capability_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 260 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_windows_process/test_windows_process_tdd.py`: before 105; below-550 safe; ceiling <= 650; expected +25 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_restore_tdd.py`: before 236; below-550 safe; ceiling <= 650; expected +110 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_leftover_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 180 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json`: before 533; no Python line gate; expected +0 (advisory).

Split guidance:

- `managed_transition.py` passing 550 moves `check_leftover` and its helpers to
  `managed_leftover.py`, re-exported.

Full workflow timing run readiness:

- `ghog single` on the Step 2 test files, then the command printed by
  `pw scope day`.

Time-gated status for Step 2:

- No perf gate is affected; every new test call stays under one second.

---

### Step 3. Git write, query and fetch adapter

#### Step 3 -- analysis and intent for Git writes

Issues to address:

- The engine cannot write a blob, tree, commit, tag, ref or index entry.
- No query reports symbolic HEAD, an operation in progress, the whole status,
  the resolvable identities or the signing readiness.
- `git.py` holds 556 lines, inside the 550-650 risk band.

Fix intent:

- Four modules beside `git.py`, which stays unchanged: each wraps
  `GitExecutionContext.run`, whose `input` bytes already carry blobs, index
  records and messages.
- A private index is selected by an environment copy holding `GIT_INDEX_FILE`,
  set by the adapter after the controlled environment removed any inherited one.
- `git_write_simulation.py` extends the declared repository facts with objects,
  refs, index entries, remote tags and injected failures.

Expected outcome:

- Every ref write names its expected old value; no command can move a ref
  unconditionally.
- Existing users of the Git context are unaffected.

Step framing:

- Design link: "The release commit built from the enumerated paths", "The
  annotated tag, its message and its trailer", check 10 of "Checks of the
  release preflight and their order", the constrained attempt in "Tooling
  identity, modified tooling and the minimum version"; Q01, Q02, Q03, Q13, Q25.
- Execution checklist reference: [Shared execution command checklist for all
  v0.14.0 build-release-lifecycle
  steps](#shared-execution-command-checklist-for-all-v0140-build-release-lifecycle-steps).
- Command reference: [Ready-to-run command templates for all v0.14.0
  build-release-lifecycle
  steps](#ready-to-run-command-templates-for-all-v0140-build-release-lifecycle-steps).

#### Step 3 -- implementation for Git writes

**Files involved**:

- `tools/release_workflow/git_objects.py` (new, to be created).
- `tools/release_workflow/git_refs.py` (new, to be created).
- `tools/release_workflow/git_index.py` (new, to be created).
- `tools/release_workflow/git_queries.py` (new, to be created).
- `tools/release_workflow/signing_batch.sh` (new, to be created: the non-interactive OpenPGP wrapper).
- `tests/unit/tools/release_workflow/git_write_simulation.py` (new, to be created: the shared simulation of Steps 4 to 14).
- `tests/unit/tools/release_workflow/test_git_objects/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_git_objects/test_git_objects_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_git_refs/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_git_refs/test_git_refs_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_git_index/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_git_index/test_git_index_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_git_queries/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_git_queries/test_git_queries_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_git_write_simulation/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_git_write_simulation/test_git_write_simulation_tdd.py` (new, to be created).

**Tests first**:

- Objects: exact argument vectors and input bytes; a blob is hashed with its
  path so attributes apply; a commit is signed only when `commit.gpgSign`
  resolves to true; a tag body is sent verbatim, `#` lines included.
- Refs: create requires absence, move and delete require the old id; a refusal
  gives a typed `RefRefusedError`; no vector contains a forced update.
- Index: the update runs while `index.lock` is held, compares each entry with
  its expected one first, leaves every other entry, and removes the lock on
  failure; a lock already present is contention, never deleted.
- Index lock: an exception after the exclusive creation removes the lock this
  call created. A run abandoned after the creation, and one abandoned after the
  replacement was written into it, both leave the lock; a new context finds it,
  never deletes it and reports it, with an unrelated staged entry intact.
- Adapter boundary: the private index variable reaches the child environment
  although an inherited one is removed; input bytes arrive unchanged; the status
  listing decodes non-ASCII and newline-holding names from its `-z` form.
- Hooks: every index-writing and tree-writing vector carries the empty hooks
  path; every ref write keeps the configured hooks, and a
  `reference-transaction` refusal is a refused write.
- Status and markers: staged, unstaged, untracked, renamed and unmerged records;
  merge, rebase, cherry-pick, revert and bisect markers; attached and detached
  HEAD, in a linked worktree too.
- Identity and signing: author and committer resolved or missing; SSH key held
  or not by the agent; OpenPGP key listed or not; no scope asking for signing
  runs no query; `tag.gpgSign` and `tag.forceSignAnnotated` reported.
- Fetch: the exact flags; unset, missing and local upstreams refuse without a
  call; non-interactive runs suppress every prompt.
- The simulation answers each adapter method like the recorded Git behavior,
  compare-and-swap refusals included.

**Classes and behavior**:

- `git_objects.GitObjects(git, cwd)`: `blob(path, content)`,
  `tree(base, entries)` over a private temporary index,
  `commit(tree, parent, message, *, sign, interactive)`,
  `tag(target, name, tagger, message)` through `mktag`, `read_tag(object_id)`.
- `commit-tree` ignores `commit.gpgSign`, so `commit` passes `-S` itself when
  the effective configuration asks for signing. Non-interactive OpenPGP signing
  sets `gpg.program` for that call to `signing_batch.sh`, which adds
  `--batch --pinentry-mode error`; SSH signing keeps its program with
  `SSH_ASKPASS_REQUIRE=force` and the failing askpass of the controlled
  environment.
- `git_refs.GitRefs(git, cwd)`: `create`, `move`, `delete`, `read`,
  `fetch_tags(remote, destination)`, `upstream_of_main()`.
- `git_index.IndexUpdate`: create `index.lock` exclusively, copy the index to a
  private file, compare, apply `update-index -z --index-info` there with the
  split index off, write the result into the lock file and rename it over the
  index. An exception removes the lock this call created; a lock found at the
  start is never deleted, since nothing proves whose it is.
- Hook policy: `core.hooksPath` is set to an empty location for index and tree
  commands, which would otherwise run `post-index-change`; `update-ref` keeps
  the user's hooks, because the design lets `reference-transaction` refuse a ref
  write. No plumbing command runs a commit hook. The policy leaves attributes
  alone, so clean filters still apply to `hash-object --path`.
- `git_queries.GitQueries(git, cwd)`: `status()`, `symbolic_head()`,
  `operation_in_progress()`, `index_entries(paths)`, `identities()`,
  `signing_readiness()`, `tag_signing_setting()`, `describe()`.

**Completion criteria**:

- `rg -n '"(push|reset|clean|stash|checkout)"' tools/release_workflow` finds no
  Git verb.
- `git.py` is unchanged by this step.
- Every adapter method has one vector test and one failure test.
- The command printed by `pw scope day` reports its objective (`exit=0`).

#### Step 3 -- addendums for Git writes

Line-budget checkpoint:

- [ ] `tools/release_workflow/git_objects.py`: before 0; below-550 safe; ceiling <= 650; expected 240 (advisory).
- [ ] `tools/release_workflow/git_refs.py`: before 0; below-550 safe; ceiling <= 650; expected 260 (advisory).
- [ ] `tools/release_workflow/git_index.py`: before 0; below-550 safe; ceiling <= 650; expected 180 (advisory).
- [ ] `tools/release_workflow/git_queries.py`: before 0; below-550 safe; ceiling <= 650; expected 290 (advisory).
- [ ] `tools/release_workflow/signing_batch.sh`: before 0; no Python line gate; expected 8 (advisory).
- [ ] `tests/unit/tools/release_workflow/git_write_simulation.py`: before 0; below-550 safe; ceiling <= 650; expected 480 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_git_objects/test_git_objects_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 260 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_git_refs/test_git_refs_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 340 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_git_index/test_git_index_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 240 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_git_queries/test_git_queries_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 380 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_git_write_simulation/test_git_write_simulation_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 220 (advisory).

Split guidance:

- `git_write_simulation.py` passing 550 moves the remote and private-namespace
  facts to `git_remote_simulation.py`.

Full workflow timing run readiness:

- `ghog single` on the Step 3 test files, then the command printed by
  `pw scope day`.

Time-gated status for Step 3:

- No perf gate is affected; every new test call stays under one second.

---

### Step 4. Tooling identity, minimum version and lifecycle request fields

#### Step 4 -- analysis and intent for tooling identity and minimum

Issues to address:

- A project declaring any `minimum-version` fails in every command.
- `create_context` validates every domain before the handler runs, so an
  ordinary build could not merely warn.
- Nothing compares the tooling at two moments, and no option of the lifecycle
  parses.

Fix intent:

- `configuration.py`: read the minimum alone first, then validate domains only
  for a tooling that satisfies it.
- `lifecycle/tooling_minimum.py`: the version of a tooling, the comparison, the
  single fetch attempt and the private namespace of a shared common directory.
- `lifecycle/tooling.py`: the fingerprint, the modified-tooling policy, the
  self-release rule and the comparison at `post`.
- `cli.py`: each handler declares how it behaves below the minimum;
  `invocation.py` carries the new fields.

Expected outcome:

- A satisfied minimum passes; an unsatisfied one stops or warns by the design's
  command table.
- `gcliff` in a project below the minimum refuses with status 2, since its pin
  is a domain declaration it cannot trust. It refuses before any provisioning
  and without a fetch, names both versions or says that the tooling's is
  unknown, and says what to update. Its use outside a project is unchanged.

Step framing:

- Design link: "Tooling identity, modified tooling and the minimum version";
  Q13, Q14, Q15, Q16, Q25, Q29.
- Execution checklist reference: [Shared execution command checklist for all
  v0.14.0 build-release-lifecycle
  steps](#shared-execution-command-checklist-for-all-v0140-build-release-lifecycle-steps).
- Command reference: [Ready-to-run command templates for all v0.14.0
  build-release-lifecycle
  steps](#ready-to-run-command-templates-for-all-v0140-build-release-lifecycle-steps).

#### Step 4 -- implementation for tooling identity and minimum

**Files involved**:

- `tools/release_workflow/lifecycle/__init__.py` (new, to be created).
- `tools/release_workflow/lifecycle/tooling.py` (new, to be created).
- `tools/release_workflow/lifecycle/tooling_minimum.py` (new, to be created).
- `tools/release_workflow/configuration.py` (existing, to be updated).
- `tools/release_workflow/invocation.py` (existing, to be updated).
- `tools/release_workflow/cli.py` (existing, to be updated).
- `tools/release_workflow/git_cliff/launcher.py` (existing, to be updated: the pin is read only for a satisfied minimum).
- `tests/unit/tools/release_workflow/test_lifecycle_tooling/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_tooling/test_lifecycle_tooling_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/test_lifecycle_tooling_minimum_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/test_tooling_private_namespace_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_configuration/test_configuration_tdd.py` (existing, to be updated).
- `tests/unit/tools/release_workflow/test_invocation/test_invocation_tdd.py` (existing, to be updated).
- `tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py` (existing, to be updated).
- `tests/unit/tools/release_workflow/test_git_cliff_launcher/test_git_cliff_launcher_tdd.py` (existing, to be updated).
- `tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json` (existing, to be updated: recorded again at milestone `final`, checklist item 6).

**Tests first**:

- Minimum: equal, higher, lower and unknown versions; a snapshot, unvalidated or
  unreachable tag never counts; no declaration means no comparison and no call.
- Fetch: sufficient after it, still below, unknown, unreachable or ineligible
  tags, failure, refused update, no upstream; one call at most per invocation,
  always under the repository mutex.
- Shared common directory: fetched refs land in the owner's namespace only;
  `refs/tags` is unchanged; the kept ids are checked again at the locked replan;
  the namespace is deleted on success, refusal and failure; another owner's is
  named as live, dead or indeterminate and never deleted.
- Fingerprint: tracked and staged differences, untracked and ignored executable
  inputs, alternatives of the review modules; a changed describe string alone is
  no difference.
- Policy: clean, opted in, refused, untracked input refused despite the opt-in,
  self-release refusing any difference in the inputs.
- Template: an edit of `templates/changelog-fixes.template.toml` alone refuses a
  self-release and shows as a tooling difference for a consumer.
- `gcliff`: a satisfied minimum uses the pin; an unsatisfied and an unknown one
  give status 2 with the versions named, no provisioning and no fetch; outside a
  project no minimum applies.
- Command classes: every shipped handler has one declared class; a warning
  command reads no domain declaration.
- Options: each new option is refused by every handler that does not declare it,
  before any read, with a message naming the commands that take it.
- Identifiers: each option accepts its own form at both length limits, rejects
  values outside its own form, including swapped transaction and invocation ids,
  and accepts an invocation id as a listing handle; the value reaches the
  request unchanged.

**Classes and behavior**:

- `configuration.read_minimum(identity) -> ReleaseVersion | None` checks the
  file and that one key; `load_configuration` keeps its strict validation and no
  longer rejects a minimum.
- `cli.Handler` gains `minimum: MinimumClass` with `STOPS`, `WARNS` and
  `RECORD_ONLY`; `InvocationContext.configuration` raises
  `UntrustedConfigurationError` below the minimum.
- `tooling_minimum.ToolingVersion.read(git, root)` through
  `tags.release_history`; `MinimumCheck.compare()` and
  `MinimumCheck.fetch_once(refusals)`, which runs the caller's cheap refusals
  first; `PrivateTags` keeps names and ids in memory and closes by
  compare-and-swap deletion.
- `tooling.ToolingFingerprint.capture(...)`,
  `.differences(other) -> tuple[str, ...]` and
  `accept_tooling(fingerprint, *, self_release, opted_in, confirm)`.
- `InvocationRequest` gains `allow_unrelated_dirty`, `allow_modified_tooling`,
  `transaction`, `invocation`, `admission_file`, `listing` and `discard`; each
  identifier is checked against its own row of "Forms of the identifiers", whose
  patterns live in `invocation.py`, and is kept as typed.

**Completion criteria**:

- `test_configuration` covers equal, higher, lower and unknown versions.
- Until Step 6 wires their admission, the four standalone writers stop below the
  minimum without a fetch.
- The native check record is refreshed, since `invocation.py` and
  `git_cliff/launcher.py` changed.
- The command printed by `pw scope day` reports its objective (`exit=0`).

#### Step 4 -- addendums for tooling identity and minimum

Line-budget checkpoint:

- [ ] `tools/release_workflow/lifecycle/__init__.py`: before 0; below-550 safe; ceiling <= 650; expected 12 (advisory).
- [ ] `tools/release_workflow/lifecycle/tooling.py`: before 0; below-550 safe; ceiling <= 650; expected 330 (advisory).
- [ ] `tools/release_workflow/lifecycle/tooling_minimum.py`: before 0; below-550 safe; ceiling <= 650; expected 380 (advisory).
- [ ] `tools/release_workflow/configuration.py`: before 202; below-550 safe; ceiling <= 650; expected +45 (advisory).
- [ ] `tools/release_workflow/invocation.py`: before 211; below-550 safe; ceiling <= 650; expected +45 (advisory).
- [ ] `tools/release_workflow/cli.py`: before 213; below-550 safe; ceiling <= 650; expected +60 (advisory).
- [ ] `tools/release_workflow/git_cliff/launcher.py`: before 176; below-550 safe; ceiling <= 650; expected +12 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_tooling/test_lifecycle_tooling_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 400 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/test_lifecycle_tooling_minimum_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 460 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/test_tooling_private_namespace_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 330 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_configuration/test_configuration_tdd.py`: before 414; below-550 safe; ceiling <= 650; expected +60 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_invocation/test_invocation_tdd.py`: before 224; below-550 safe; ceiling <= 650; expected +50 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py`: before 268; below-550 safe; ceiling <= 650; expected +80 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_git_cliff_launcher/test_git_cliff_launcher_tdd.py`: before 290; below-550 safe; ceiling <= 650; expected +30 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json`: before 533; no Python line gate; expected +0 (advisory).

Split guidance:

- `tooling_minimum.py` passing 550 moves `PrivateTags` to
  `lifecycle/private_tags.py`.

Full workflow timing run readiness:

- `ghog single` on the Step 4 test files, then the command printed by
  `pw scope day`.

Time-gated status for Step 4:

- No perf gate is affected; every new test call stays under one second.

---

### Step 5. Build words, build owner and the handoff file

#### Step 5 -- analysis and intent for build words and handoff

Issues to address:

- `argparse` would reject or reorder a build argument such as `-k`.
- Batch expansion can change a title holding `%`, `!`, `^`, `&` or quotes.
- Nothing tells the owner of a build apart from an ordinary prompt.

Fix intent:

- `words.py`: an ordered scanner for `pre` alone, used by `cli._parse` before
  `argparse` sees the tokens.
- `handoff.py`: encoder, atomic writer and strict decoder of the same grammar.
- `owner.py`: match the nearest command processor of the ancestry with the owner
  idiom fixed in "Implementation facts".

Expected outcome:

- Every row of the design's word table has one result.
- A handoff read back by the decoder, or by the model of `cmd`'s expansion in
  either mode, gives the original values.

Step framing:

- Design link: "How pre reads its words and the build arguments", "The handoff
  batch file written by pre", "Binding the gate result to its build"; Q05, Q11,
  Q23.
- Execution checklist reference: [Shared execution command checklist for all
  v0.14.0 build-release-lifecycle
  steps](#shared-execution-command-checklist-for-all-v0140-build-release-lifecycle-steps).
- Command reference: [Ready-to-run command templates for all v0.14.0
  build-release-lifecycle
  steps](#ready-to-run-command-templates-for-all-v0140-build-release-lifecycle-steps).

#### Step 5 -- implementation for build words and handoff

**Files involved**:

- `tools/release_workflow/lifecycle/words.py` (new, to be created).
- `tools/release_workflow/lifecycle/handoff.py` (new, to be created).
- `tools/release_workflow/lifecycle/owner.py` (new, to be created).
- `tools/release_workflow/cli.py` (existing, to be updated: `pre` tokens go through the scanner).
- `tests/unit/tools/release_workflow/command_expansion_model.py` (new, to be created: a model of `cmd`'s percent, escape and delayed expansion phases).
- `tests/unit/tools/release_workflow/test_lifecycle_words/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_words/test_lifecycle_words_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_words/test_lifecycle_words_pbt.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_handoff/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_handoff/test_lifecycle_handoff_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_handoff/test_lifecycle_handoff_pbt.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_owner/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_owner/test_lifecycle_owner_tdd.py` (new, to be created).

**Tests first**:

- Words: every row of the table; engine options before, between and after build
  arguments; `-k "x y"` kept in place and spelling; doubled words,
  `rel_title...` and contradictory `snap` forms refused with status 2.
- Characters: a token holding `&`, `|`, `<` or `>` is refused beside the batch
  characters item 1 already refuses, with a message naming the token.
- Size: an encoded argument list and an encoded title of 7000 units pass and
  7001 are refused, with escaped characters, a character outside the basic
  plane, and a value whose two encodings differ in length.
- Property: scanning then joining the build arguments preserves their order and
  spelling.
- Handoff: every variable assigned, empty ones included; the id assigned last; a
  failure before the rename leaves no usable file; a value with a line break is
  refused.
- Property: any title without a line break survives the expansion model in both
  delayed-expansion modes.
- Decoder: ordinary, release and snapshot handoffs; a truncated or edited file
  is undecodable, never ordinary.
- Owner: the idiom matches; a plain prompt, a nested `cmd /c`, another root and
  an unreadable command line do not.

**Classes and behavior**:

- `words.scan(tokens) -> BuildWords(kind, level, must_fail, arguments, options)`
  with `BuildKind` `ORDINARY`, `RELEASE` and `SNAPSHOT`.
- `handoff.check_size(name, value)` applies the limit of "Size of a handoff
  value" to the longer encoding; the scanner calls it for the arguments, and
  Steps 8, 10 and 12 for the effective title.
- `handoff.Handoff` holds the design's eleven variables and the owner comment;
  `encode()`, `decode(bytes)`, `publish(home, prepared)`; the engine never reads
  a value back from the environment except the three `post` names.
- `owner.build_owner(ancestors, environment, root) -> ProcessIdentity | None`:
  the nearest `cmd.exe` ancestor must carry the idiom, and `release_build_root`,
  set by the owner, must name this root.

**Completion criteria**:

- Both property tests pass with the project's Hypothesis profile.
- `rg -n 'shell=True' tools/release_workflow/lifecycle` finds nothing.
- The command printed by `pw scope day` reports its objective (`exit=0`).

#### Step 5 -- addendums for build words and handoff

Line-budget checkpoint:

- [ ] `tools/release_workflow/lifecycle/words.py`: before 0; below-550 safe; ceiling <= 650; expected 210 (advisory).
- [ ] `tools/release_workflow/lifecycle/handoff.py`: before 0; below-550 safe; ceiling <= 650; expected 330 (advisory).
- [ ] `tools/release_workflow/lifecycle/owner.py`: before 0; below-550 safe; ceiling <= 650; expected 130 (advisory).
- [ ] `tools/release_workflow/cli.py`: before 273; below-550 safe; ceiling <= 650; expected +25 (advisory).
- [ ] `tests/unit/tools/release_workflow/command_expansion_model.py`: before 0; below-550 safe; ceiling <= 650; expected 200 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_words/test_lifecycle_words_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 280 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_words/test_lifecycle_words_pbt.py`: before 0; below-550 safe; ceiling <= 650; expected 80 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_handoff/test_lifecycle_handoff_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 340 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_handoff/test_lifecycle_handoff_pbt.py`: before 0; below-550 safe; ceiling <= 650; expected 110 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_owner/test_lifecycle_owner_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 200 (advisory).

Split guidance:

- None expected; `handoff.py` passing 550 moves its decoder to
  `handoff_reader.py`.

Full workflow timing run readiness:

- `ghog single` on the Step 5 test files, then the command printed by
  `pw scope day`.

Time-gated status for Step 5:

- No perf gate is affected; every new test call stays under one second.

---

### Step 6. Transaction record, intents, pending rules and writer admission

#### Step 6 -- analysis and intent for the transaction record

Issues to address:

- Nothing survives the end of `pre` that `post` or `recover` could read.
- `versions set`, `changelog`, `fixes init` and `fixes convert` could write
  during a release stopped while its process held the lock.

Fix intent:

- `record.py`: the data, states, outcomes and strict codec.
- `transaction.py`: creation, state changes, the intent runner and the lock
  transitions between processes.
- `pending.py`: one scan of the artifact home's top level that joins records,
  handoffs, evidence and the lock.
- `admission.py`: the check the four writers call once they hold the lock, with
  their single fetch attempt.

Expected outcome:

- A stop at any point leaves either the previous or the new complete record.
- Unreadable or orphan state is pending and named, never ignored.

Step framing:

- Design link: "Release transactions and their durable record" with all its
  subsections, "Inventory, listing and the counting line" (handoff
  classification); Q08, Q09, Q10, Q28.
- Execution checklist reference: [Shared execution command checklist for all
  v0.14.0 build-release-lifecycle
  steps](#shared-execution-command-checklist-for-all-v0140-build-release-lifecycle-steps).
- Command reference: [Ready-to-run command templates for all v0.14.0
  build-release-lifecycle
  steps](#ready-to-run-command-templates-for-all-v0140-build-release-lifecycle-steps).

#### Step 6 -- implementation for the transaction record

**Files involved**:

- `tools/release_workflow/lifecycle/record.py` (new, to be created).
- `tools/release_workflow/lifecycle/transaction.py` (new, to be created).
- `tools/release_workflow/lifecycle/pending.py` (new, to be created).
- `tools/release_workflow/lifecycle/admission.py` (new, to be created).
- `tools/release_workflow/versions.py` (existing, to be updated).
- `tools/release_workflow/version_transition.py` (existing, to be updated).
- `tools/release_workflow/changelog/transition.py` (existing, to be updated).
- `tools/release_workflow/changelog/fixes_command.py` (existing, to be updated).
- `tests/unit/tools/release_workflow/lifecycle_support.py` (new, to be created: builders for records, homes, clocks, ids and a stoppable run).
- `tests/unit/tools/release_workflow/test_lifecycle_record/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_record/test_lifecycle_record_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_record/test_lifecycle_record_pbt.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_transaction/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_transaction/test_lifecycle_transaction_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_pending/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_pending/test_lifecycle_pending_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_admission/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_admission/test_lifecycle_admission_tdd.py` (new, to be created).

**Tests first**:

- Codec: round trip of every state; unknown, missing, duplicate and mistyped
  fields are unverifiable; a newer schema is refused by name.
- Transitions: every allowed state change and one refused case per state; the
  gate result never changes once written.
- Intents: planned, possibly applied, applied and proved failed are each durable
  before the next action; a stop right after a write reads possibly applied.
- Lock: a stop before and after the capability is saved, before and after
  retention, and after a transfer; each is recovered as the design's five
  transitions say.
- Pending: each row of "Pending, finished and what blocks"; a lone transaction
  handoff; an undecodable handoff; an empty transaction directory is residue
  only without evidence or handoff of its id; `a.release-archive/` is never
  scanned.
- Admission: each of the four writers stops on a pending record after a crash
  released its lock, passes beside a finished one, and below the minimum fetches
  once under the lock after its admission checks.
- Admission again: a pending record that appears between the release of the
  first lock and the writer's own acquisition stops the writer.

**Classes and behavior**:

- `record.TransactionRecord`, `State`, `IntentState`, `Outcome`, `OwnedPath`,
  `encode()` and `decode()`; `Outcome.status` gives the normalized 0 to 3.
- `transaction.Transaction`: `begin`, `advance(state)`,
  `perform(intent, action)`, `retain()` (capability saved first) and
  `resume(id)`, which transfers or acquires the lock and reads the record again.
- `transaction.new_id(clock, random) -> str` issues the transaction id; the
  pattern of `invocation.py` accepts every id it issues, which a property test
  checks.
- `pending.scan(declaration, *, probe) -> RootState` with `pending`, `finished`,
  `residue`, `orphans` and `finished_owners`, the last passed to
  `check_leftover`.
- `admission.admit_writer(context, lock) -> frozenset[str]` returns the finished
  owners or raises a status 2 stop. `admission.prepare_minimum(context)` handles
  a writer below the minimum: it takes the lock, runs admission, makes the one
  fetch attempt and compares, all before any domain is read. When it releases
  the lock, the writer's own locked run admits itself again: an earlier
  admission never covers a later write.

**Completion criteria**:

- Every state and intent state is stopped at least once in the tests.
- Items 2 and 4 command tests pass with the admission in place.
- `rg -n 'capability|token' tools/release_workflow/lifecycle/record.py` shows no
  value reaching a message.
- The command printed by `pw scope day` reports its objective (`exit=0`).

#### Step 6 -- addendums for the transaction record

Line-budget checkpoint:

- [ ] `tools/release_workflow/lifecycle/record.py`: before 0; below-550 safe; ceiling <= 650; expected 430 (advisory).
- [ ] `tools/release_workflow/lifecycle/transaction.py`: before 0; below-550 safe; ceiling <= 650; expected 380 (advisory).
- [ ] `tools/release_workflow/lifecycle/pending.py`: before 0; below-550 safe; ceiling <= 650; expected 330 (advisory).
- [ ] `tools/release_workflow/lifecycle/admission.py`: before 0; below-550 safe; ceiling <= 650; expected 150 (advisory).
- [ ] `tools/release_workflow/versions.py`: before 227; below-550 safe; ceiling <= 650; expected +15 (advisory).
- [ ] `tools/release_workflow/version_transition.py`: before 232; below-550 safe; ceiling <= 650; expected +15 (advisory).
- [ ] `tools/release_workflow/changelog/transition.py`: before 526; below-550 safe; ceiling <= 650; expected +18 (advisory).
- [ ] `tools/release_workflow/changelog/fixes_command.py`: before 254; below-550 safe; ceiling <= 650; expected +15 (advisory).
- [ ] `tests/unit/tools/release_workflow/lifecycle_support.py`: before 0; below-550 safe; ceiling <= 650; expected 340 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_record/test_lifecycle_record_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 380 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_record/test_lifecycle_record_pbt.py`: before 0; below-550 safe; ceiling <= 650; expected 90 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_transaction/test_lifecycle_transaction_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 420 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_pending/test_lifecycle_pending_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 400 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_admission/test_lifecycle_admission_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 300 (advisory).

Split guidance:

- `changelog/transition.py` starts at 526 lines: if the admission call pushes it
  past 550, its locked preamble moves to `changelog/locked_run.py`.

Full workflow timing run readiness:

- `ghog single` on the Step 6 test files, then the command printed by
  `pw scope day`.

Time-gated status for Step 6:

- No perf gate is affected; every new test call stays under one second.

---

### Step 7. Checked restoration and the recover command

#### Step 7 -- analysis and intent for restoration and recover

Issues to address:

- The legacy `crel` resets the branch and deletes the newest tag, whoever made
  it.
- A retained lock whose record is lost has no way out.

Fix intent:

- `restoration.py`: classify every element first, then restore tag, branch,
  files and index in that order.
- `recover.py`: find the pending transaction, prove the build owner dead when a
  gate result is awaited, resume the lock, then complete, restore or refuse.
- It comes before preparation because a failed `pre` restores in process through
  the same code.

Expected outcome:

- Restoring twice changes nothing the second time.
- `recover` never deletes a valid tag, a snapshot marker or a tag whose
  ownership is ambiguous.

Step framing:

- Design link: "Checked restoration of the owned state" with all its
  subsections, the intent table of "Intents before every visible write"; Q06,
  Q07, Q22, Q23, Q27.
- Execution checklist reference: [Shared execution command checklist for all
  v0.14.0 build-release-lifecycle
  steps](#shared-execution-command-checklist-for-all-v0140-build-release-lifecycle-steps).
- Command reference: [Ready-to-run command templates for all v0.14.0
  build-release-lifecycle
  steps](#ready-to-run-command-templates-for-all-v0140-build-release-lifecycle-steps).

#### Step 7 -- implementation for restoration and recover

**Files involved**:

- `tools/release_workflow/lifecycle/restoration.py` (new, to be created).
- `tools/release_workflow/lifecycle/recover.py` (new, to be created).
- `tools/release_workflow/lifecycle/messages.py` (new, to be created: outcome lines, manual steps and commands to type).
- `tools/release_workflow/cli.py` (existing, to be updated: the `recover` handler).
- `tests/unit/tools/release_workflow/test_lifecycle_restoration/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_restoration/test_lifecycle_restoration_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_restoration/test_lifecycle_restoration_intents_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_recover/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_recover/test_lifecycle_recover_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_recover/test_lifecycle_abandoned_lock_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/lifecycle_support.py` (existing, to be updated: records stopped at a chosen state).

**Tests first**:

- Intent table: the four intent states times three element values, for branch,
  tag, index entry and file.
- Evidence due: a domain not planned, not started, started without a manifest at
  baseline, started without a manifest and changed, and a copy missing.
- Order and stops: an injected failure at each step; a file edited between the
  first pass and its own step; HEAD detached or on another branch.
- Leftover `index.lock`: a run stopped in `committer` or in the restoration's
  index step leaves it; `recover` stops with status 3 before any change, names
  the file and the remedy, and restores fully once a person removed it.
- Repository mutex timeout: before the first write it is contention, status 1;
  during a restoration it is an incomplete restoration, status 3, naming what is
  not back.
- Recover: each pending state; a live, dead, unknown and unnamed build owner;
  the owner checked again under the lock; a green result with the owned valid
  tag completes instead of rolling back; two runs in a row.
- Abandoned lock: yes, no, non-interactive, lock changed meanwhile, record
  restored meanwhile, evidence still pending afterwards.
- A newer record schema is refused with status 2 and no change.

**Classes and behavior**:

- `restoration.classify(record, view) -> Assessment` with `restore`,
  `at_baseline`, `foreign` and `conflicts`;
  `restoration.run(transaction, assessment) -> Outcome`.
- Every step goes through `Transaction.perform`, the ref steps under the
  repository mutex, the index step through `IndexUpdate`, the file steps through
  `managed_restoration`.
- A present `index.lock` is a conflict of the first pass. The remedy text says:
  check that no Git process works in this repository, delete the named file, run
  `crel` again.
- `recover.RecoverCommand.__call__(context)`; a report names each element with
  its expected value, its found value, its retained copy and the manual step.

**Completion criteria**:

- All 48 cases of the intent table are parametrized and pass.
- `rg -n 'reset|stash|clean' tools/release_workflow/lifecycle` finds no Git
  call.
- The command printed by `pw scope day` reports its objective (`exit=0`).

#### Step 7 -- addendums for restoration and recover

Line-budget checkpoint:

- [ ] `tools/release_workflow/lifecycle/restoration.py`: before 0; below-550 safe; ceiling <= 650; expected 420 (advisory).
- [ ] `tools/release_workflow/lifecycle/recover.py`: before 0; below-550 safe; ceiling <= 650; expected 320 (advisory).
- [ ] `tools/release_workflow/lifecycle/messages.py`: before 0; below-550 safe; ceiling <= 650; expected 180 (advisory).
- [ ] `tools/release_workflow/cli.py`: before 298; below-550 safe; ceiling <= 650; expected +12 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_restoration/test_lifecycle_restoration_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 460 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_restoration/test_lifecycle_restoration_intents_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 420 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_recover/test_lifecycle_recover_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 440 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_recover/test_lifecycle_abandoned_lock_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 260 (advisory).
- [ ] `tests/unit/tools/release_workflow/lifecycle_support.py`: before 340; below-550 safe; ceiling <= 650; expected +60 (advisory).

Split guidance:

- `restoration.py` passing 550 moves the classification to
  `lifecycle/assessment.py`.

Full workflow timing run readiness:

- `ghog single` on the Step 7 test files, then the command printed by
  `pw scope day`.

Time-gated status for Step 7:

- No perf gate is affected; every new test call stays under one second.

---

### Step 8. Release preflight

#### Step 8 -- analysis and intent for the release preflight

Issues to address:

- The existing planners check one domain each; nothing checks `main`, an
  operation in progress, pending work, dirty paths or signing.
- Release notes holding a trailer or marker line would change how the tag is
  classified.

Fix intent:

- `annotation.py`: build the prepared and finalized annotations and classify
  both with item 2's reader.
- `dirty.py`: sort one status listing into managed, exempt and unrelated paths.
- `preflight.py`: run the checks, the conditional fetch and the planning, and
  return the `ReleasePlan`.

Expected outcome:

- Each refusal names what stopped, where and the way out, with status 2, and
  leaves every project file as it was.
- The same function plans before and under the lock; only the locked plan is
  written.

Step framing:

- Design link: "Release preflight on main" with all its subsections; Q02, Q03,
  Q13, Q14.
- Execution checklist reference: [Shared execution command checklist for all
  v0.14.0 build-release-lifecycle
  steps](#shared-execution-command-checklist-for-all-v0140-build-release-lifecycle-steps).
- Command reference: [Ready-to-run command templates for all v0.14.0
  build-release-lifecycle
  steps](#ready-to-run-command-templates-for-all-v0140-build-release-lifecycle-steps).

#### Step 8 -- implementation for the release preflight

**Files involved**:

- `tools/release_workflow/lifecycle/annotation.py` (new, to be created).
- `tools/release_workflow/lifecycle/dirty.py` (new, to be created).
- `tools/release_workflow/lifecycle/preflight.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_annotation/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_annotation/test_lifecycle_annotation_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_dirty/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_dirty/test_lifecycle_dirty_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_preflight/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_preflight/test_lifecycle_preflight_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_preflight/test_lifecycle_preflight_fetch_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/lifecycle_support.py` (existing, to be updated: a releasable project in generated and curated modes).

**Tests first**:

- Order: a recorder of calls shows checks 2, 3, 4 and 10 before a fetch, and
  checks 5 to 9 and 11 after it; no repository mutex is held when the operation
  lock is requested.
- Each check: one refusal and one pass, with the message's named path, version,
  tag or setting.
- Notes: a whole trailer line and a standalone `[valid]` line are refused before
  any fetch, then again with the actual trailer.
- Title: one that exceeds the handoff limit, at 7001 and not at 7000, is refused
  by check 4 before any fetch; one that grew before the locked replan is refused
  there, with nothing written.
- Dirty: managed paths are never exempt; an invalid `.exempt-files` line is
  status 2; renames and copies touching a managed path, and unmerged paths, are
  refused despite the option.
- Signing: unset in every scope, true globally and false in the repository, SSH
  and OpenPGP readiness, tag signing refused for a release.
- Changelog: provisioning failure, pending repartition, curated validation,
  invalid fix rules.
- Nothing is written: the project tree and the artifact home are identical after
  every refusal.

**Classes and behavior**:

- `annotation.prepared(text, date, trailer) -> bytes`,
  `annotation.finalized(prepared) -> bytes` and
  `annotation.check_verbatim(...)`, which names the offending line.
- `dirty.assess(status, managed, exempt, *, allowed) -> KeptWork`.
- `preflight.ReleasePreflight.run() -> ReleasePlan` and
  `.replan() -> ReleasePlan`, which never fetches; the plan holds the target,
  date, title, both domain plans, owned paths, kept work, tooling fingerprint
  and trailer.
- The version plan comes from `version_transition.plan_transition`, the
  changelog plan from `plan_release_changelog` or `validate_curated_release`;
  both are used as they are.

**Completion criteria**:

- Every AC1 row of the design has a named test in Step 1, 4 or 8.
- `rg -n 'write_bytes|write_text' tools/release_workflow/lifecycle/preflight.py`
  finds nothing.
- The command printed by `pw scope day` reports its objective (`exit=0`).

#### Step 8 -- addendums for the release preflight

Line-budget checkpoint:

- [ ] `tools/release_workflow/lifecycle/annotation.py`: before 0; below-550 safe; ceiling <= 650; expected 170 (advisory).
- [ ] `tools/release_workflow/lifecycle/dirty.py`: before 0; below-550 safe; ceiling <= 650; expected 200 (advisory).
- [ ] `tools/release_workflow/lifecycle/preflight.py`: before 0; below-550 safe; ceiling <= 650; expected 430 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_annotation/test_lifecycle_annotation_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 260 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_dirty/test_lifecycle_dirty_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 300 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_preflight/test_lifecycle_preflight_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 480 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_preflight/test_lifecycle_preflight_fetch_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 380 (advisory).
- [ ] `tests/unit/tools/release_workflow/lifecycle_support.py`: before 400; below-550 safe; ceiling <= 650; expected +70 (advisory).

Split guidance:

- `preflight.py` passing 550 moves checks 2, 3, 4 and 10 to
  `lifecycle/early_checks.py`, which Step 12 also needs.

Full workflow timing run readiness:

- `ghog single` on the Step 8 test files, then the command printed by
  `pw scope day`.

Time-gated status for Step 8:

- No perf gate is affected; every new test call stays under one second.

---

### Step 9. Release commit, tag and lock retention

#### Step 9 -- analysis and intent for release preparation

Issues to address:

- The legacy flow empties the index, runs consumer hooks and leaves partial
  writes when a sub-step fails.

Fix intent:

- `committer.py`: the plumbing commit, branch move and owned index entries,
  shared with the snapshot of Step 12.
- `preparation.py`: the ordered release writes, each through
  `Transaction.perform`, ending with the gate entry and lock retention.
- A failure after the first write calls the restoration of Step 7 in the same
  process.

Expected outcome:

- One commit holds only the owned paths; unrelated staged and unstaged work is
  untouched.
- The tag classifies as unvalidated in any clone.

Step framing:

- Design link: "Preparing the release commit and the annotated tag" with all its
  subsections, "Serialization of release mutations within and across worktrees";
  Q01, Q03, Q08, Q20.
- Execution checklist reference: [Shared execution command checklist for all
  v0.14.0 build-release-lifecycle
  steps](#shared-execution-command-checklist-for-all-v0140-build-release-lifecycle-steps).
- Command reference: [Ready-to-run command templates for all v0.14.0
  build-release-lifecycle
  steps](#ready-to-run-command-templates-for-all-v0140-build-release-lifecycle-steps).

#### Step 9 -- implementation for release preparation

**Files involved**:

- `tools/release_workflow/lifecycle/committer.py` (new, to be created).
- `tools/release_workflow/lifecycle/preparation.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_committer/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_committer/test_lifecycle_committer_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_preparation/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_preparation/test_lifecycle_preparation_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_preparation/test_lifecycle_preparation_failures_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/lifecycle_support.py` (existing, to be updated: a prepared release with an injected failure point).

**Tests first**:

- Commit: blobs come from planned bytes with path attributes; a deleted archive
  leaves the tree; unrelated staged entries stay out and stay staged; subject
  and parent are exact.
- Before the commit: a file edited after its write stops the release and is
  named; nothing is committed.
- Index: an owned entry staged by someone else is a conflict and changes no
  entry.
- Tag: message bytes, tagger instant, target, creation requiring absence; both
  spellings checked again inside the mutex.
- Failure at every boundary: each version write, each changelog write, record
  writes, commit, branch, index and tag; created and deleted archives; each ends
  `restored` with status 1.
- Failure while restoring: `incomplete`, status 3, naming each element and its
  copy.
- Signing failure at the commit: restored, no prompt in the non-interactive
  form.
- Retention: gate entry, owner, token digest and capability are on disk before
  the lock is retained.
- After retention: a failure in the same process transfers the retained lock
  back with the capability it saved, reads the record again and restores; a
  transfer that fails leaves the record `awaiting-gate` and names `crel`.

**Classes and behavior**:

- `committer.CommitRequest(baseline, paths, subject, sign)` and
  `committer.commit(transaction, request)`, which performs the three intents:
  object, branch move, index entries.
- `preparation.prepare_release(transaction, plan, ports) -> PreparedRelease(commit, tag, token)`;
  it marks each domain started before calling items 2 and 4 with their
  `LifecycleOwnership`.
- The admission file is created exclusively right after the first record, when
  the caller named one.
- `preparation.regain(transaction)` is that transfer: it uses the ordinary
  `resume` of Step 6 and never a private shortcut, so a failed handoff write and
  a `recover` follow one path.

**Completion criteria**:

- The failure matrix covers every write boundary the design lists.
- Item 2's classifier reads the written tag as unvalidated.
- The command printed by `pw scope day` reports its objective (`exit=0`).

#### Step 9 -- addendums for release preparation

Line-budget checkpoint:

- [ ] `tools/release_workflow/lifecycle/committer.py`: before 0; below-550 safe; ceiling <= 650; expected 260 (advisory).
- [ ] `tools/release_workflow/lifecycle/preparation.py`: before 0; below-550 safe; ceiling <= 650; expected 380 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_committer/test_lifecycle_committer_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 380 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_preparation/test_lifecycle_preparation_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 440 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_preparation/test_lifecycle_preparation_failures_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 460 (advisory).
- [ ] `tests/unit/tools/release_workflow/lifecycle_support.py`: before 470; below-550 safe; ceiling <= 650; expected +50 (advisory).

Split guidance:

- The failure file passing 550 splits by phase: writes before the commit, and
  commit to retention.

Full workflow timing run readiness:

- `ghog single` on the Step 9 test files, then the command printed by
  `pw scope day`.

Time-gated status for Step 9:

- No perf gate is affected; every new test call stays under one second.

---

### Step 10. The pre command and its launcher handoff

#### Step 10 -- analysis and intent for the pre command

Issues to address:

- The launcher ends its scope before returning, so nothing it reads reaches the
  build.
- The launcher restores the caller's codepage before returning, which would
  garble a UTF-8 handoff called afterwards.

Fix intent:

- `pre.py`: route the scanned words to the ordinary or release path. `rel` is
  refused as unavailable until Step 11 ships `post`, `snap` until Step 12; tests
  reach the release path through an injected `PreCommand` port.
- `lifecycle_native_checks.py`: the recorder with its first milestone, since the
  launcher and the owner are what the simulation can say least about.
- `bin/release_workflow.bat`: for `pre` only, redirect stdout to a private
  temporary file, read the path from it, and call the handoff in the caller's
  scope under codepage 65001, as "Launcher channel for the handoff path" writes
  it.

Expected outcome:

- An ordinary build works with a pending release or a tooling below the minimum,
  with one warning.
- A handoff that cannot be called completely stops the build with status 1.

Step framing:

- Design link: "Consuming build.bat contract around the project gate", "Output
  and statuses of the lifecycle commands", "Lock retention across the gate";
  Q05, Q11, Q14, Q23.
- Execution checklist reference: [Shared execution command checklist for all
  v0.14.0 build-release-lifecycle
  steps](#shared-execution-command-checklist-for-all-v0140-build-release-lifecycle-steps).
- Command reference: [Ready-to-run command templates for all v0.14.0
  build-release-lifecycle
  steps](#ready-to-run-command-templates-for-all-v0140-build-release-lifecycle-steps).

#### Step 10 -- implementation for the pre command

**Files involved**:

- `tools/release_workflow/lifecycle/pre.py` (new, to be created).
- `tools/release_workflow/cli.py` (existing, to be updated: the `pre` handler).
- `bin/release_workflow.bat` (existing, to be updated).
- `tests/unit/tools/release_workflow/test_lifecycle_pre/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_pre/test_lifecycle_pre_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_launchers/test_release_handoff_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/launcher_simulation.py` (existing, to be updated: the lifecycle Git ports reach the simulated run).
- `tests/unit/tools/release_workflow/lifecycle_consuming_project/build.bat` (new, to be created: the representative consuming build).
- `tests/unit/tools/release_workflow/lifecycle_native_checks.py` (new, to be created: the recorder, started by hand; milestone `step-10`).
- `tests/unit/tools/release_workflow/lifecycle_native_scenarios.py` (new, to be created: its scenarios on a temporary repository).
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json` (new, to be created: the committed record).

**Tests first**:

- Ordinary build: eleven variables, no lock, no record, version from
  `version.txt` only below the minimum, one warning per cause.
- Release: the handoff holds the transaction and the token; the record holds
  only the token's digest; stdout is the handoff path alone.
- Refusals: no owner, a pending transaction, a reused invocation identifier, a
  lost race under the lock with no admission file.
- Handoff publication after retention: a failure before the rename regains the
  lock and restores, status 1; a stop between retention and rename leaves
  `awaiting-gate`, recovered once the owner is dead.
- A successful rename followed by a launcher failure: status 1, the gate
  skipped, the message names the transaction and `crel`; a later `recover`
  restores.
- Until Step 11, a public `pre rel` is refused with status 2 and writes nothing.
- Launcher text: the redirection applies to `pre` only; every variable of the
  boundary is assigned from the ended scope; `release_handoff_id` is cleared
  before the call and compared after it; every exit restores the codepage,
  clears the launcher's own variables and removes the temporary file.
- Ordinary build: a title that exceeds the limit is refused with status 2 before
  the handoff is written.
- Published file: `pre` reads it back from the resolved home before it prints
  its path, and that path is the only stdout text of every form of `pre`.
- Native, path channel, both expansion modes: an empty, blank, unreadable and
  two-path output; a valid path with an extra blank line, and with a line
  starting with `;`, before and after it; a wrong name, an existing file with
  the right stem and the extension `.cmd`, a directory, an id of allowed
  characters in a wrong form, such as `-`, 32 hyphens, 31 or 33 digits or a
  letter in the time, and a missing file; each with an inherited
  `_release_handoff` naming an older complete handoff; status 1, nothing is
  called, the temporary directory is gone, the evidence stays and the codepage
  is restored.
- Native, owner: a call without arguments gives the gate none; the child's
  status survives an inherited `ERRORLEVEL`.
- Native, argument check: a missing, empty and cut capture, a directory that
  cannot be created, an absent and a failing checker, and an inherited
  `ERRORLEVEL`; status 2, no gate, no marker, no directory left.
- Native, both expansion modes: a stale caller `release_handoff_id` and path, a
  truncated handoff, and an artifact home whose path holds `%`, `!`, `&`, `^`, a
  space and a non-ASCII letter.
- Native, arguments: each supported form arrives unchanged from `build.bat` to
  owner to gate; a list holding `&`, `|`, `<`, `>`, `^`, `%` or `!` is refused
  by the parent `build.bat`, as are an odd quote and `\"`, and the harmless
  marker command inside it never runs.

**Classes and behavior**:

- `pre.PreCommand.__call__(context)` calls `words.scan`, then `_ordinary` or
  `_release`; `_release` runs preflight, lock, replan, preparation, handoff, in
  that order.
- Launcher sequence for a successful `pre`: detect the caller's expansion mode,
  clear the local path and id, read exactly one path, check its name, escape it
  for that mode, cross `endlocal`, clear the completion id, call, compare,
  restore the codepage, clear, exit 0 or 1. The console prompts of `pre` use
  stderr and stdin, which stay live.
- The launcher starts the engine directly, never through a second `cmd`, so the
  nearest command processor stays the build owner.

**Completion criteria**:

- Existing launcher tests pass; other commands keep their byte-for-byte output.
- `rg -n 'for /f' bin/release_workflow.bat` shows no engine call inside a
  `for /f` command.
- The `step-10` native record is committed and its test passes.
- The command printed by `pw scope day` reports its objective (`exit=0`).

#### Step 10 -- addendums for the pre command

Line-budget checkpoint:

- [ ] `tools/release_workflow/lifecycle/pre.py`: before 0; below-550 safe; ceiling <= 650; expected 330 (advisory).
- [ ] `tools/release_workflow/cli.py`: before 310; below-550 safe; ceiling <= 650; expected +25 (advisory).
- [ ] `bin/release_workflow.bat`: before 79; no Python line gate; expected +45 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_pre/test_lifecycle_pre_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 440 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_launchers/test_release_handoff_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 260 (advisory).
- [ ] `tests/unit/tools/release_workflow/launcher_simulation.py`: before 271; below-550 safe; ceiling <= 650; expected +45 (advisory).
- [ ] `tests/unit/tools/release_workflow/lifecycle_consuming_project/build.bat`: before 0; no Python line gate; expected 100 (advisory).
- [ ] `tests/unit/tools/release_workflow/lifecycle_native_checks.py`: before 0; below-550 safe; ceiling <= 650; expected 260 (advisory).
- [ ] `tests/unit/tools/release_workflow/lifecycle_native_scenarios.py`: before 0; below-550 safe; ceiling <= 650; expected 250 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 180 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json`: before 0; no Python line gate; expected 110 (advisory).

Split guidance:

- None expected; `test_lifecycle_pre_tdd.py` passing 550 moves its refusals to a
  second topic file.

Full workflow timing run readiness:

- `ghog single` on the Step 10 test files, then the command printed by
  `pw scope day`.

Time-gated status for Step 10:

- No perf gate is affected; every new test call stays under one second.

---

### Step 11. Gate result, finalization and the post command

#### Step 11 -- analysis and intent for post and finalization

Issues to address:

- The legacy `[valid]` is written with a forced tag, whatever the tag holds by
  then.
- A repeated or foreign `post` could change the outcome of a release.

Fix intent:

- `validation.py`: the four identity checks and the comparison with the gate
  entry.
- `post.py`: ordinary mapping, first result, retry form, finalization and
  red-gate restoration.
- `bin/release_workflow.bat`: for an ordinary `post` only, a non-zero mapped
  gate status is the exit status whatever the engine returned, and a failed
  engine after a green gate gives 1. A call holding `--transaction`, or with a
  nonempty `release_transaction`, always returns the engine's status.
- `pre rel` becomes available in the same step, once `post` can receive its
  result.

Expected outcome:

- The first recorded result never changes.
- A stop during finalization is finished by a retry without a second
  replacement.

Step framing:

- Design link: "Gate result, finalization and validation" with all its
  subsections, the ordinary-build table of "Output and statuses of the lifecycle
  commands"; Q05, Q06, Q16, Q19.
- Execution checklist reference: [Shared execution command checklist for all
  v0.14.0 build-release-lifecycle
  steps](#shared-execution-command-checklist-for-all-v0140-build-release-lifecycle-steps).
- Command reference: [Ready-to-run command templates for all v0.14.0
  build-release-lifecycle
  steps](#ready-to-run-command-templates-for-all-v0140-build-release-lifecycle-steps).

#### Step 11 -- implementation for post and finalization

**Files involved**:

- `tools/release_workflow/lifecycle/validation.py` (new, to be created).
- `tools/release_workflow/lifecycle/post.py` (new, to be created).
- `tools/release_workflow/lifecycle/pre.py` (existing, to be updated: `rel` is available).
- `tools/release_workflow/cli.py` (existing, to be updated: the `post` handler).
- `bin/release_workflow.bat` (existing, to be updated).
- `tests/unit/tools/release_workflow/test_lifecycle_validation/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_validation/test_lifecycle_validation_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_post/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_retry_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_launchers/test_release_post_status_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/lifecycle_native_checks.py` (existing, to be updated: milestone `step-11`).
- `tests/unit/tools/release_workflow/lifecycle_native_scenarios.py` (existing, to be updated).
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py` (existing, to be updated).
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json` (existing, to be updated: recorded again).

**Tests first**:

- Binding: missing token, wrong token, another owner, inherited id from a second
  window; each is status 2 with nothing recorded.
- Identity: another branch at the same commit, staged-only edit, missing file,
  replaced tag, tooling edit, untracked input or alternative appearing during
  the gate.
- Self-release: the owned commit accepted; any other movement, engine edit or
  tracked edit refused; the trailer unchanged after an unrelated tag fetch.
- Consumer gate: other tracked changes warn and stay; untracked output is
  ignored.
- Finalization: every row of "Finalization failures and idempotent retries".
- Retry: no recorded result, same result, different result, finished record,
  record removed by hand.
- Retry from a fresh shell, with the exact transaction id a simulated release
  has just issued, read from its record and passed through `cli.main` as a
  token, never a fixture written by hand: with every handoff variable absent,
  `post --transaction <id> 0` continues the release; a conflicting result
  returns 2 and a failed recovery returns 3, through the engine and through the
  launcher, also when the status argument is 1.
- Malformed ids: `-` alone, 32 hyphens, a transaction id with a letter in its
  time, with 15 final digits or with `T` and `-` exchanged, and an invocation id
  given as `--transaction`; status 2, nothing recorded.
- Rules template edited during a self-release gate: `unvalidated`.
- Native: a green and a red release, a build killed between `pre` and `post`, a
  launcher that cannot run `post`.
- Native, last-failed rule: the consuming gate writes the test names it ran; a
  release runs the last failed test only, runs none when that set is empty, and
  never falls back to the full suite.
- Ordinary: gate 0 to 3, 4, negative, green with a failed `post`, both failing,
  and a launcher that cannot start the engine.

**Classes and behavior**:

- `validation.check_identity(record, view) -> tuple[Finding, ...]` and
  `validation.gate_changes(record, view)` for warnings.
- `post.PostCommand.__call__(context)` tests `--transaction` first, which is the
  retry form whatever the environment holds; then a nonempty
  `release_transaction`, the handoff form; only then is it an ordinary build.
- The finalized object repeats the unvalidated one's target, name and tagger,
  and is read back before the ref moves under the repository mutex.
- `post.map_gate_status(raw)` returns 0 to 3 unchanged and 1 for anything else;
  the launcher applies the same rule to its last argument.

**Completion criteria**:

- Each status table of the design has one parametrized test covering every row.
- `rg -n 'fetch' tools/release_workflow/lifecycle/post.py` finds nothing.
- The command printed by `pw scope day` reports its objective (`exit=0`).

#### Step 11 -- addendums for post and finalization

Line-budget checkpoint:

- [ ] `tools/release_workflow/lifecycle/validation.py`: before 0; below-550 safe; ceiling <= 650; expected 280 (advisory).
- [ ] `tools/release_workflow/lifecycle/post.py`: before 0; below-550 safe; ceiling <= 650; expected 400 (advisory).
- [ ] `tools/release_workflow/lifecycle/pre.py`: before 330; below-550 safe; ceiling <= 650; expected +5 (advisory).
- [ ] `tools/release_workflow/cli.py`: before 335; below-550 safe; ceiling <= 650; expected +15 (advisory).
- [ ] `bin/release_workflow.bat`: before 124; no Python line gate; expected +25 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_validation/test_lifecycle_validation_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 420 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 460 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_retry_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 360 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_launchers/test_release_post_status_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 140 (advisory).
- [ ] `tests/unit/tools/release_workflow/lifecycle_native_checks.py`: before 260; below-550 safe; ceiling <= 650; expected +30 (advisory).
- [ ] `tests/unit/tools/release_workflow/lifecycle_native_scenarios.py`: before 250; below-550 safe; ceiling <= 650; expected +110 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py`: before 180; below-550 safe; ceiling <= 650; expected +20 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json`: before 110; no Python line gate; expected +90 (advisory).

Split guidance:

- `post.py` passing 550 moves finalization to `lifecycle/finalization.py`.

Full workflow timing run readiness:

- `ghog single` on the Step 11 test files, then the command printed by
  `pw scope day`.

Time-gated status for Step 11:

- No perf gate is affected; every new test call stays under one second.

---

### Step 12. Next snapshot transition

#### Step 12 -- analysis and intent for the snapshot transition

Issues to address:

- `versions set` changes versions but neither checks the starting state nor
  commits, and cannot replace the title or notes.

Fix intent:

- `snapshot_inputs.py`: the level, payload and console answers, with their
  validation.
- `snapshot.py`: starting state, base, target, locked replan, owned writes and
  commit through `committer.py`.
- `version_transition.py`: an optional replacement of the text after the version
  token in the same owned `version.txt` write.
- `pre.py`: route `snap` and write the handoff with `release_snapshot_done=1`.

Expected outcome:

- A failed snapshot is restored like a release, status 1, or reported
  incomplete, status 3.
- Every question is asked once, before a possible fetch.

Step framing:

- Design link: "Current version read and the next snapshot transition" with all
  its subsections, the snapshot row of the stopping-route table; Q12, Q17, Q18,
  Q20, Q26.
- Execution checklist reference: [Shared execution command checklist for all
  v0.14.0 build-release-lifecycle
  steps](#shared-execution-command-checklist-for-all-v0140-build-release-lifecycle-steps).
- Command reference: [Ready-to-run command templates for all v0.14.0
  build-release-lifecycle
  steps](#ready-to-run-command-templates-for-all-v0140-build-release-lifecycle-steps).

#### Step 12 -- implementation for the snapshot transition

**Files involved**:

- `tools/release_workflow/lifecycle/snapshot_inputs.py` (new, to be created).
- `tools/release_workflow/lifecycle/snapshot.py` (new, to be created).
- `tools/release_workflow/lifecycle/pre.py` (existing, to be updated).
- `tools/release_workflow/inputs.py` (existing, to be updated: one-line and multi-line questions on stderr).
- `tools/release_workflow/version_transition.py` (existing, to be updated).
- `tools/release_workflow/cli.py` (existing, to be updated: the `snapshot` handler).
- `tests/unit/tools/release_workflow/test_lifecycle_snapshot_inputs/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_snapshot_inputs/test_lifecycle_snapshot_inputs_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_snapshot/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_snapshot/test_lifecycle_snapshot_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_snapshot/test_lifecycle_snapshot_failures_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_version_transition/test_version_replacement_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/lifecycle_native_checks.py` (existing, to be updated: milestone `step-12`).
- `tests/unit/tools/release_workflow/lifecycle_native_scenarios.py` (existing, to be updated: `build.bat snap` and a later `build.bat`).
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py` (existing, to be updated).
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json` (existing, to be updated: recorded again).

**Tests first**:

- Targets: every example of "Starting states, levels and targets of a snapshot",
  both stable spellings, no reachable release, a higher reachable release than
  the current form.
- Starts refused: detached HEAD, operation in progress, pending transaction,
  unvalidated or ambiguous tag, dirty managed path.
- Inputs: empty, whitespace-only, spaced, tabbed, one-line with and without an
  ending, blank lines inside notes; payload and console; missing level without a
  console.
- Fetch order: an invalid answer makes no fetch in either repository layout; a
  valid one makes one and is asked once.
- Title size: a replaced title and a kept one, at 7000 and 7001 with escaped
  characters, through `snapshot` and `pre snap`; a refusal makes no fetch,
  writes nothing and commits nothing, at the locked replan too.
- Commit: subject, owned paths only, unrelated work kept, tags unchanged, record
  `committed`, lock released.
- Failures at every write and at the commit; a tag reserved between the plan and
  the mutex.
- `build.bat snap`: the handoff says done; a failed handoff after the commit
  names the snapshot as committed.

**Classes and behavior**:

- `snapshot_inputs.collect(context, ask) -> SnapshotInputs(level, title, notes)`;
  `None` keeps the current value.
- `snapshot.next_target(current, highest, level) -> VersionToken` is pure.
- The effective title, replaced or kept, goes through `handoff.check_size` with
  the other input checks and again in the locked replan, so a snapshot never
  commits a title its handoff must refuse.
- `snapshot.run(context, inputs, *, owner) -> Outcome`, used by both commands;
  the reservation check and the branch move share one repository mutex section.
- `set_versions(..., text: ReplacedText | None = None)`; without it, its
  behavior and tests are unchanged.

**Completion criteria**:

- Every AC9 row of the design has a named test.
- No test or code path of this step creates, moves or deletes a tag.
- The command printed by `pw scope day` reports its objective (`exit=0`).

#### Step 12 -- addendums for the snapshot transition

Line-budget checkpoint:

- [ ] `tools/release_workflow/lifecycle/snapshot_inputs.py`: before 0; below-550 safe; ceiling <= 650; expected 220 (advisory).
- [ ] `tools/release_workflow/lifecycle/snapshot.py`: before 0; below-550 safe; ceiling <= 650; expected 400 (advisory).
- [ ] `tools/release_workflow/lifecycle/pre.py`: before 335; below-550 safe; ceiling <= 650; expected +45 (advisory).
- [ ] `tools/release_workflow/inputs.py`: before 99; below-550 safe; ceiling <= 650; expected +35 (advisory).
- [ ] `tools/release_workflow/version_transition.py`: before 247; below-550 safe; ceiling <= 650; expected +40 (advisory).
- [ ] `tools/release_workflow/cli.py`: before 350; below-550 safe; ceiling <= 650; expected +15 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_snapshot_inputs/test_lifecycle_snapshot_inputs_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 340 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_snapshot/test_lifecycle_snapshot_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 480 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_snapshot/test_lifecycle_snapshot_failures_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 380 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_version_transition/test_version_replacement_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 160 (advisory).
- [ ] `tests/unit/tools/release_workflow/lifecycle_native_checks.py`: before 290; below-550 safe; ceiling <= 650; expected +15 (advisory).
- [ ] `tests/unit/tools/release_workflow/lifecycle_native_scenarios.py`: before 360; below-550 safe; ceiling <= 650; expected +40 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py`: before 200; below-550 safe; ceiling <= 650; expected +10 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json`: before 200; no Python line gate; expected +30 (advisory).

Split guidance:

- `snapshot.py` passing 550 moves target selection to
  `lifecycle/snapshot_target.py`.

Full workflow timing run readiness:

- `ghog single` on the Step 12 test files, then the command printed by
  `pw scope day`.

Time-gated status for Step 12:

- No perf gate is affected; every new test call stays under one second.

---

### Step 13. Status, inventory and confirmed cleanup

#### Step 13 -- analysis and intent for status and cleanup

Issues to address:

- Item 7 has no machine-readable outcome to read.
- Records, handoffs and evidence accumulate with no safe way to delete them.

Fix intent:

- `status.py`: the JSON report over `pending.scan`.
- `inventory.py`: what is listable, its size and digest, and the counting line.
- `cleanup.py`: listings bound to a handle, single-use handles, and the ordered
  deletion.
- `pre.py` prints the counting line on stderr, never on stdout, `post.py` makes
  its own offer or lists what it left.

Expected outcome:

- `none` and `uncertain` are never read as a success.
- A deletion stopped at any point leaves its transaction provably finished, or
  named as pending.

Step framing:

- Design link: "The status command and the outcome item 7 reads", "Engine files
  in the artifact home and their confirmed cleanup"; Q04, Q11, Q12, Q24, Q27,
  Q28.
- Execution checklist reference: [Shared execution command checklist for all
  v0.14.0 build-release-lifecycle
  steps](#shared-execution-command-checklist-for-all-v0140-build-release-lifecycle-steps).
- Command reference: [Ready-to-run command templates for all v0.14.0
  build-release-lifecycle
  steps](#ready-to-run-command-templates-for-all-v0140-build-release-lifecycle-steps).

#### Step 13 -- implementation for status and cleanup

**Files involved**:

- `tools/release_workflow/lifecycle/status.py` (new, to be created).
- `tools/release_workflow/lifecycle/inventory.py` (new, to be created).
- `tools/release_workflow/lifecycle/cleanup.py` (new, to be created).
- `tools/release_workflow/lifecycle/pre.py` (existing, to be updated).
- `tools/release_workflow/lifecycle/post.py` (existing, to be updated).
- `tools/release_workflow/cli.py` (existing, to be updated: the `status` and `cleanup` handlers).
- `tests/unit/tools/release_workflow/test_lifecycle_status/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_status/test_lifecycle_status_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_inventory/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_inventory/test_lifecycle_inventory_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_cleanup/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_cleanup/test_lifecycle_cleanup_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_cleanup/test_lifecycle_cleanup_deletion_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json` (existing, to be updated: recorded again at `step-12`, since `pre.py` and `post.py` change).

**Tests first**:

- Status: `found`, `uncertain` and `none` with every cause; `pending_in_root`
  beside each; no capability, token or digest in the report; other owners'
  private namespaces named on stderr.
- Two invocations each read their own outcome; one reused identifier answers for
  its own transaction only.
- Inventory: live, dead and unknown owners; ordinary, transaction and
  undecodable handoffs; excluded names (listing records, handle registry,
  admission files, effort files).
- Handles: collision, replay, race, discard, acceptance without a handle or
  listing, and a stop after the first deletion.
- Deletion: the exact order; changed, extra and recreated files before each
  ownership file; a file arriving before a directory removal; an empty
  transaction directory by identity.
- `post`'s offer: yes, no, and the non-interactive listing by path with the
  total size.

**Classes and behavior**:

- `status.StatusCommand.__call__(context)` prints one JSON object with the
  design's keys.
- `inventory.listable(root_state, *, probe, consumed=None) -> Listing`;
  `consumed` is the transaction `post` just finished.
- `cleanup.CleanupCommand.__call__(context)`; live listings are
  `a.release-cleanup.<handle>.json` and consumed handles
  `a.release-cleanup.handles.json` in the artifact home.
- `cleanup.delete(listing)` checks size and SHA-256 again before each file,
  lists a directory again before its ownership file, and removes directories
  nonrecursively.

**Completion criteria**:

- Every AC11 and AC13 row of the design has a named test.
- The lifecycle native record is refreshed and its test passes.
- `rg -n 'rmtree' tools/release_workflow/lifecycle` finds nothing.
- The command printed by `pw scope day` reports its objective (`exit=0`).

#### Step 13 -- addendums for status and cleanup

Line-budget checkpoint:

- [ ] `tools/release_workflow/lifecycle/status.py`: before 0; below-550 safe; ceiling <= 650; expected 220 (advisory).
- [ ] `tools/release_workflow/lifecycle/inventory.py`: before 0; below-550 safe; ceiling <= 650; expected 290 (advisory).
- [ ] `tools/release_workflow/lifecycle/cleanup.py`: before 0; below-550 safe; ceiling <= 650; expected 420 (advisory).
- [ ] `tools/release_workflow/lifecycle/pre.py`: before 380; below-550 safe; ceiling <= 650; expected +15 (advisory).
- [ ] `tools/release_workflow/lifecycle/post.py`: before 400; below-550 safe; ceiling <= 650; expected +40 (advisory).
- [ ] `tools/release_workflow/cli.py`: before 365; below-550 safe; ceiling <= 650; expected +25 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_status/test_lifecycle_status_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 340 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_inventory/test_lifecycle_inventory_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 340 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_cleanup/test_lifecycle_cleanup_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 460 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_cleanup/test_lifecycle_cleanup_deletion_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 460 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json`: before 230; no Python line gate; expected +0 (advisory).

Split guidance:

- `cleanup.py` passing 550 moves the listing records and handles to
  `lifecycle/listings.py`.

Full workflow timing run readiness:

- `ghog single` on the Step 13 test files, then the command printed by
  `pw scope day`.

Time-gated status for Step 13:

- No perf gate is affected; every new test call stays under one second.

---

### Step 14. Aliases, reference pages, native checks and integrated acceptance

#### Step 14 -- analysis and intent for aliases and acceptance

Issues to address:

- `b` and `brel` still run the legacy scripts wherever a project loads the
  shared aliases.
- Batch parsing, interruption, signing programs and real linked worktrees cannot
  be proved by the simulation.

Fix intent:

- `build_route.py` with `bin/release_alias.bat`: validate the root, then call
  its `build.bat` with the words left after `build`.
- `bin/release.doskey`: the seven lines the design gives.
- The recorder's `final` milestone: the earlier scenarios again on the final
  sources, with the alias, signing, interruption, race and fetch scenarios
  added.
- Acceptance files grouped by requirement criterion, driven through `cli.main`.

Expected outcome:

- Every design acceptance row maps to a passing test or a named native check.
- No alias is named `uv` or `uvr`; llm-shared's own `build.bat` is unchanged,
  since its cutover is item 8.

Step framing:

- Design link: "Aliases and the build route of the alias launcher", "The
  missing-tooling branch and the legacy arguments", "The representative
  consuming gate of the tests", "Testing approach under the process-free
  policy", "Acceptance cases for the build-release-lifecycle design"; Q21, Q23,
  Q27.
- Execution checklist reference: [Shared execution command checklist for all
  v0.14.0 build-release-lifecycle
  steps](#shared-execution-command-checklist-for-all-v0140-build-release-lifecycle-steps).
- Command reference: [Ready-to-run command templates for all v0.14.0
  build-release-lifecycle
  steps](#ready-to-run-command-templates-for-all-v0140-build-release-lifecycle-steps).

#### Step 14 -- implementation for aliases and acceptance

**Files involved**:

- `tools/release_workflow/lifecycle/build_route.py` (new, to be created).
- `tools/release_workflow/cli.py` (existing, to be updated: the alias-only `build` handler).
- `bin/release_alias.bat` (existing, to be updated).
- `bin/release.doskey` (new, to be created).
- `wiki/reference/build-release-lifecycle.md` (new, to be created).
- `wiki/reference/aliases-and-launchers.md` (existing, to be updated).
- `wiki/reference/automation-and-direct-invocation.md` (existing, to be updated).
- `wiki/reference/version-sources.md` (existing, to be updated).
- `wiki/README.md` (existing, to be updated).
- `tests/unit/tools/release_workflow/test_lifecycle_build_route/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_build_route/test_lifecycle_build_route_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_launchers/test_release_alias_build_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/lifecycle_native_checks.py` (existing, to be updated: milestone `final`).
- `tests/unit/tools/release_workflow/lifecycle_native_scenarios.py` (existing, to be updated: alias, race and fetch).
- `tests/unit/tools/release_workflow/lifecycle_native_console.py` (new, to be created: the pseudo console and the interruption).
- `tests/unit/tools/release_workflow/lifecycle_native_signing.py` (new, to be created: throwaway keys, homes and agents).
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py` (existing, to be updated).
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json` (existing, to be updated: recorded again at `final`).
- `tests/unit/tools/release_workflow/test_lifecycle_acceptance/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_preflight_acceptance_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_release_acceptance_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_recovery_acceptance_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_snapshot_acceptance_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_cleanup_acceptance_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_concurrency_acceptance_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py` (existing, to be updated: the shipped command names).

**Tests first**:

- Alias fragment: the seven exact lines, no other name.
- Build route: from a subfolder with a stale `PRJ_DIR`, outside a worktree, at a
  root without `build.bat`; the words after `build` unchanged; `build.bat`'s
  status unchanged. Natively, from the typed alias to the owner to the gate,
  with a refused list whose marker command never runs; `b snap`, then `b`.
- Root channel, natively: an empty output, two roots, and a valid root with an
  extra blank line or a line starting with `;`, each with an inherited root
  naming another project; a failure status, no `build.bat` called and no
  temporary directory left.
- Acceptance: every engine row of the design's table through `cli.main`, by file
  as the ownership map shows; a table in the acceptance package names the native
  check of every other row, and a test refuses a row with neither.
- Interleavings: a release and a snapshot in two linked worktrees racing on one
  tag, in both orders; a cleanup in both windows of a `build.bat snap`.
- Annotations: each one is classified at the stage it reached: unvalidated when
  prepared, validated only after a green finalization, and still unvalidated in
  a red, refused or interrupted case.
- Snapshot histories: a stable release, a marker and more commits; a marker on
  HEAD; markers only and no tag; legacy marker spellings.
- Native record: each due check passed with its expected observation, for the
  current digests of the launchers, the consuming build and the lifecycle
  modules it exercises; no absolute path or user name.

**Classes and behavior**:

- `build_route.BuildRoute.__call__(context)` returns the validated root on
  stdout; the handler exists for the `alias-batch` entry only and receives no
  build word.
- `bin/release_alias.bat` checks its words as "Supported build arguments" says,
  reads the root as "Launcher channel for the handoff path" says, then calls
  `build.bat` in the caller's console and returns its status unmapped.
- Native scenarios added here: missing tooling with status 4 and with `rel`; a
  title of batch metacharacters; two linked worktrees racing; a fetch from a
  local remote; a hook sentinel proving that no commit hook and no
  `post-index-change` ran and that `reference-transaction` did.
- Interruption: in a pseudo console, start a prompt, run `build.bat rel`, wait
  for the marker the gate writes, send Ctrl+C, answer the batch question, check
  that the same prompt still answers, run `crel` there, then compare the branch,
  tag, index and files with the baseline. The killed process stays a separate
  check.
- Signing: keys, configuration and agents live in short temporary homes; each
  signature is verified; the uncached passphrase must fail within a bound;
  agents and homes are removed on error too. The recorder needs `ssh-keygen`,
  `ssh-agent` and `gpg`, and names a missing one instead of skipping.
- The reference page holds the `build.bat` contract with the owner idiom,
  commands and statuses, the last-failed gate rule, recovery with the manual
  reconciliation and archive steps, cleanup, and the removal of private tag
  namespaces and of the handle registry.

**Completion criteria**:

- `scope day --full=cov` reports 100% coverage of the new and changed production
  modules.
- The recorder ran on the final sources and its record's test passes.
- `rg -n '^(uv|uvr)=' bin/release.doskey` finds nothing.
- markdownlint and cSpell pass on the new and changed Markdown files.
- The command printed by `pw scope day` reports its objective (`exit=0`).

#### Step 14 -- addendums for aliases and acceptance

Line-budget checkpoint:

- [ ] `tools/release_workflow/lifecycle/build_route.py`: before 0; below-550 safe; ceiling <= 650; expected 80 (advisory).
- [ ] `tools/release_workflow/cli.py`: before 390; below-550 safe; ceiling <= 650; expected +12 (advisory).
- [ ] `bin/release_alias.bat`: before 79; no Python line gate; expected +30 (advisory).
- [ ] `bin/release.doskey`: before 0; no Python line gate; expected 7 (advisory).
- [ ] `wiki/reference/build-release-lifecycle.md`: before 0; no Python line gate; expected 420 (advisory).
- [ ] `wiki/reference/aliases-and-launchers.md`: before 234; no Python line gate; expected +30 (advisory).
- [ ] `wiki/reference/automation-and-direct-invocation.md`: before 212; no Python line gate; expected +20 (advisory).
- [ ] `wiki/reference/version-sources.md`: before 205; no Python line gate; expected +8 (advisory).
- [ ] `wiki/README.md`: before 280; no Python line gate; expected +3 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_build_route/test_lifecycle_build_route_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 160 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_launchers/test_release_alias_build_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 180 (advisory).
- [ ] `tests/unit/tools/release_workflow/lifecycle_native_checks.py`: before 305; below-550 safe; ceiling <= 650; expected +60 (advisory).
- [ ] `tests/unit/tools/release_workflow/lifecycle_native_scenarios.py`: before 400; below-550 safe; ceiling <= 650; expected +70 (advisory).
- [ ] `tests/unit/tools/release_workflow/lifecycle_native_console.py`: before 0; below-550 safe; ceiling <= 650; expected 260 (advisory).
- [ ] `tests/unit/tools/release_workflow/lifecycle_native_signing.py`: before 0; below-550 safe; ceiling <= 650; expected 260 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py`: before 210; below-550 safe; ceiling <= 650; expected +40 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json`: before 230; no Python line gate; expected +150 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_preflight_acceptance_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 460 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_release_acceptance_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 460 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_recovery_acceptance_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 480 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_snapshot_acceptance_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 420 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_cleanup_acceptance_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 420 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_concurrency_acceptance_tdd.py`: before 0; below-550 safe; ceiling <= 650; expected 360 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py`: before 212; below-550 safe; ceiling <= 650; expected +10 (advisory).

Split guidance:

- An acceptance file passing 550 splits by requirement criterion.
- The console and signing scenarios already have their own files.

Full workflow timing run readiness:

- `ghog single` on the Step 14 test files, then the command printed by
  `pw scope day`, then `scope day --full=cov`. The recorder runs alone, never
  beside a test batch.

Time-gated status for Step 14:

- No perf gate is affected; every new test call stays under one second.

---

## Acceptance ownership map for v0.14.0 build-release-lifecycle

AC1 to AC16 number the requirement's acceptance criteria as the design does.
The end-to-end proof of an engine row runs through `cli.main`; a console,
launcher or missing-engine row is proved by the native check named here.
The acceptance files are those of Step 14, all in
`test_lifecycle_acceptance/`.

| Requirement | Design acceptance rows | Unit proof | End-to-end proof |
| --- | --- | --- | --- |
| AC1 | Preflight refusals, dirty policy, signing readiness, tooling policy, minimum and fetch | Steps 1, 3, 4, 8 | `test_lifecycle_preflight_acceptance_tdd.py`; native signing and fetch scenarios |
| AC2 | Release commit, curated mode, clean filter, concurrent edits, marker on HEAD | Steps 3, 9 | `test_lifecycle_release_acceptance_tdd.py`; native green release |
| AC3 | Consuming gate, ordinary build statuses | Step 11 | Release acceptance; native last-failed gate and launcher status checks |
| AC4 | Identity checks, self-release, build owner and token, no push | Steps 5, 11 | Release acceptance |
| AC5 | Injected failures, intent states, late conflicts | Steps 2, 6, 7, 9 | `test_lifecycle_recovery_acceptance_tdd.py` |
| AC6 | Recovery, live gate, abandoned lock, orphan evidence, newer schema | Steps 6, 7 | Recovery acceptance; native killed and interrupted builds |
| AC7 | Linked worktrees, admission of standalone writers, two projects, handoff encoding | Steps 2, 5, 6 | `test_lifecycle_concurrency_acceptance_tdd.py`; native race and metacharacter title |
| AC8 | Aliases, build route, next snapshot | Steps 12, 14 | `test_lifecycle_snapshot_acceptance_tdd.py`; alias launcher tests |
| AC9 | Snapshot states, levels, title and notes, fetch order | Steps 4, 12 | Snapshot acceptance |
| AC10 | `build.bat snap`, `rel_title`, `prj_error` | Steps 5, 10, 12 | Snapshot acceptance; native `build.bat snap`, then `b snap` in Step 14 |
| AC11 | `status` answers, identifiers, admission files | Steps 6, 9, 13 | Concurrency acceptance |
| AC12 | Builds, releases, snapshots and cleanup while a release is pending | Steps 6, 10, 13 | Recovery acceptance |
| AC13 | Listings, handles, ordered deletion, residue | Step 13 | `test_lifecycle_cleanup_acceptance_tdd.py` |
| AC14 | Missing tooling | Step 14 | Native consuming build, since no engine runs |
| AC15 | Durable first result, retries | Steps 6, 11 | Release and recovery acceptance |
| AC16 | Annotation classification | Step 8 | Every acceptance test that writes an annotation, classified at the stage it reached |

---

## Planning risk pass and rollout order for v0.14.0 build-release-lifecycle

The order is one of dependencies: foundations (Steps 1 to 5), the record and
its restoration (Steps 6 and 7), then the commands. Restoration comes before
preparation, so no code can write a release it cannot undo. The aliases come
last, so no person reaches an unfinished command by habit.

| Risk | Where it is closed |
| --- | --- |
| A bootstrap change breaks `gcliff` or the download worker, which share it | Step 1 runs their tests and records the native checks again |
| The checked rollback changes items 2 and 4's behavior on a concurrent edit | Step 2 changes only that case and runs both items' transition tests |
| A repository mutex held during a slow fetch makes another worktree fail | Step 2 bounds its wait at 60 seconds, reported as contention |
| `git.py` or `changelog/transition.py` grows past its band | Step 3 leaves `git.py` alone; Step 6 names the split for the other |
| A tooling below the minimum blocks an ordinary build through domain validation | Step 4 reads the minimum before any domain |
| A writer admits itself between a crash and its recovery | Step 6 checks records on admission, after the lock |
| The simulation agrees with the code but not with Git or `cmd` | Most mechanics were observed in scratch scripts; the native record checks them from Step 10 and again on the final code |
| Ctrl+C at a prompt behaves differently from a killed process | Step 14 has a separate native scenario for each |
| An argument holding an operator starts a second command when a batch line repeats it | Steps 5 and 10 refuse the list as text before any line repeats it |
| A caller starts a release before `post` exists | Step 10 refuses `rel`; Step 11 enables it with `post` |
| A stop leaves `index.lock` behind and blocks Git | Steps 3 and 7 preserve and name it, with the remedy |
| A long title or argument list disappears in a build's own line | Steps 5, 8, 10 and 12 refuse it when it exceeds 7000 |
| A failed check or an empty engine output lets a stale value through | Both batch contracts accept one complete result only and refuse everything else |
| The acceptance matrix makes one test file too large | Step 14 groups it in six files with a split rule |
| An interrupted effort leaves commands half available on the umbrella branch | Each command ships with its own refusals; nothing reaches `main` before all umbrella items |

## Implementation decisions for v0.14.0 build-release-lifecycle

The user decided each question after an explanation on 2026-12-22, always
choosing the recommended option and adding no qualification. Independent review
round 6 found the ten decisions consistent with each other and with the design,
and asked for two corrections of the umbrella draft. Round 7 confirmed them,
with no missing question. The question blocks are kept in the commit
`docs(plan): record pre-consolidation questions`.

The numbers below are the plan's own. A `Qxx` in the design link of a step names
a decision of the design.

| Question | Decision | Integrated in | Rejected alternatives |
| --- | --- | --- | --- |
| Q01 | Fourteen steps, with the checked restoration (Step 7) before release preparation (Step 9). The undo code is part of preparing a release, so no commit holds code that writes a release it cannot undo; `rel` stays refused until Step 11 and `snap` until Step 12 | Numbered steps; Planning risk pass and rollout order; Steps 7, 9, 10, 11 and 12 | Preparation first (B: ships without its required failure behavior); one merged step (C: about 3000 lines, hard to review) |
| Q02 | The inventory of executable inputs holds `templates/changelog-fixes.template.toml` by its exact path, since the design asks the plan to prove full coverage; a closure test refuses any other outside file | Closed set of executable inputs; Steps 1, 4 and 11 | Moving the template into the package (B: moves a file item 4 delivered); leaving it out (C: an edited template passes as unrelated work) |
| Q03 | The native recorder starts in Step 10, grows in Steps 11 and 12, is recorded again in Step 13 and is complete in Step 14, so a launcher fault shows in the step that wrote it | Milestones of the lifecycle native record; Shared execution command checklist; Steps 10 to 14 | One recorder in Step 14 (A: a fault reopens four finished steps); scratch checks by hand first (C: nothing durable) |
| Q04 | `gcliff` below the declared minimum refuses with status 2 before any provisioning or fetch, naming both versions or an unknown one, because older tooling cannot trust the pin | Step 4 | Running the default version after a warning (B: renders with another version than asked); using the pin after a warning (C: trusts an untrusted declaration) |
| Q05 | A command waits up to 60 seconds for the repository mutex, with one line on stderr only on real contention; a timeout is status 1 before the first write and status 3 during a restoration | Steps 2 and 7; Planning risk pass and rollout order | One second (B: any fetch in another worktree fails a release); no bound (C: a stuck fetch blocks every worktree) |
| Q06 | The build argument list is checked as text before any line repeats it, goes on only after one complete, safe result, and is refused with status 2 when it holds an operator or expansion character, inside quotes too; grouping quotes stay allowed | Supported build arguments; Steps 5, 10 and 14 | The same check with an argument file (B: an option the design does not have); accepting the characters inside quotes (C: a later line can still run part of the list) |
| Q07 | Ctrl+C is proved in a scripted Windows pseudo console: one prompt starts the release, is interrupted while the gate runs, then runs `crel`, and the restored state is compared with the baseline | Step 14, interruption scenario; Milestones of the lifecycle native record | A control event sent to the process group (B: does not show that the prompt survives); a manual check (C: not repeatable) |
| Q08 | The signing checks use throwaway keys, homes and agents, verify each signature and clean up on errors; a missing signing program is reported, never skipped | Step 14, signing scenarios | The developer's key (B: depends on one machine, can open a passphrase window); stand-in programs (C: prove only that Git calls a program) |
| Q09 | Every acceptance row the engine can answer runs through `cli.main`, variants grouped as parameters; console, launcher and missing-engine rows are named native checks, and a test refuses a row with neither | Acceptance ownership map; Step 14 | One or two rows for each criterion (B: order faults can pass); the native record alone (C: too slow for the failure rows) |
| Q10 | A title or argument list is refused with status 2 before any write when the longer of its two encoded forms exceeds 7000 UTF-16 code units, in ordinary builds, releases, `pre snap` and direct `snapshot`, so no text is lost in a batch line | Size of a handoff value; Steps 5, 8, 10 and 12 | Cutting the value (B: the gate could run other tests than asked); a file each build reads (C: new code in every consumer and a design change) |
