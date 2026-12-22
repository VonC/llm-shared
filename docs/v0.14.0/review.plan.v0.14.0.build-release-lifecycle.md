# Specification review transcript for v0.14.0

- Exchange: specification/plan/v0.14.0/build-release-lifecycle
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md

This append-only transcript records completed review rounds. Review agents add
new entries through the review-exchange core and do not reread earlier entries
as working context.

## Round 1 by requestor

- Recorded: 2026-12-22T08:11:15+01:00
- Exchange: specification/plan/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Outcome: request

### Review identity for plan build-release-lifecycle (round 1)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
Review round: 1

### Requestor assessment for plan build-release-lifecycle (round 1)

First independent review of the item 5 implementation plan. Please assess the
whole plan and its validation skeleton against the approved design and
requirement, not only the nine open questions, and name any question that is
missing.

The writer's own assessment: the fourteen steps cover the design's foundation
changes and every requirement criterion through the acceptance ownership map.
Nothing is implemented. All nine questions are proposals; the user has decided
none of them.

Points where an independent reading helps most:

1. Step order. The restoration (Step 7) comes before the preparation (Step 9),
   and `pre` refuses `snap` as unavailable between Steps 10 and 12 (Q01).
2. "Implementation facts fixed for v0.14.0 build-release-lifecycle". The design
   left these mechanics to the plan. Each was run once in scratch scripts, not
   with engine code: the owner idiom, the handoff encoding in both
   delayed-expansion modes, the stdout channel, the fetch flags,
   compare-and-swap refs, the replacement of a locked index, and OpenPGP signing
   with a cached and an uncached passphrase. SSH signing, Ctrl+C and the
   linked-worktree race were not run.
3. A finding beyond the design's prose: the engine reads
   `templates/changelog-fixes.template.toml` outside its package (Q02).
4. `git.py` stays unchanged although the design's foundation table names it: it
   holds 556 lines, so the new operations go to four new modules that call its
   `run` method. The ancestry lookup likewise has its own module.
5. For an ordinary build's `post`, the launcher returns the mapped gate status
   whenever it is not zero, whatever the engine returned. This gives the same
   results as the design's table without telling a failed engine from a failed
   `post`.
6. The writers below the minimum take the lock, pass admission, fetch once and
   compare, before any domain declaration is read (Step 6).
7. Whether the validation skeleton's goals and expectations match the plan's
   steps.

### Change summary for plan build-release-lifecycle (round 1)

First version of the implementation plan and of its validation skeleton,
written from the consolidated design at commit `3ddbc86e`. The plan ends with
nine open questions, Q01 to Q09. `mktag`, a Git command name the plan uses, was
added to the project's spelling words. No code changed.

### Writer response for plan build-release-lifecycle (round 1)

Writer response:

No earlier feedback exists for this plan. The writer asks for an independent
assessment of the whole document and of the nine proposed answers. No
consolidation is authorized.

### Reviewer focus for plan build-release-lifecycle (round 1)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-1 -->

### LLM nature completion for reviewer (exchange 1)

Recorded nature: `codex`

Completed artifacts:

- `.reviews/a.review-active.specification.plan.v0.14.0.build-release-lifecycle.md`
- `.reviews/a.review-requested.plan.v0.14.0.build-release-lifecycle.md`

<!-- review-entry-id: llm-nature-completion-reviewer-exchange-1 -->

## Round 1 by reviewer

- Recorded: 2026-12-22T08:16:28+01:00
- Exchange: specification/plan/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for plan build-release-lifecycle round 1

The fourteen-step breakdown is workable. Keep the Git adapters beside git.py and the ancestry probe separate. Test the actual adapter boundary in Step 3, including the private index environment, byte input and status decoding. The admission sequence for below-minimum writers is sensible if the lock covers the admission decision used for the write. Require fresh admission after any release and reacquisition.

The current plan leaves release entry, launcher state and crash behavior underspecified. These affect the umbrella's requirements to preserve arguments, deliver the gate outcome, and restore only owned state. I recommend changes before implementation. This is a document review. The permitted sources are the current request, plan and umbrella. I could assess the embedded acceptance map and design references only. The separate validation skeleton, consolidated design, requirement and scratch runs were outside that read scope. Include the relevant validation goals and any disputed design clauses in the next request for comparison.

### Question verdicts for plan build-release-lifecycle round 1

All nine decisions remain with the user.

- Q01. Choose A. Keep restoration first and the temporary snap refusal. Make the release path callable by tests in Step 10 and enable it publicly together with post in Step 11. Otherwise a successful pre can leave a retained lock and an unvalidated release with no way to report its gate.
- Q02. Choose A. The exact template path closes a real data dependency with no move. Exercise a template-only change in the self-release and gate checks.
- Q03. Choose B. The owner and handoff need a real command processor at Step 10. Identify the unproved scenarios accurately and include Step 13 in the refresh schedule if B is accepted.
- Q04. Choose A. The project pin cannot be relied on below the minimum. Report both versions or unknown, refuse before provisioning, and leave outside-project use alone.
- Q05. Choose A for the wait bound. Emit the message on actual contention. Distinguish a timeout before writes from failure to restore after a timeout. The latter must still report incomplete recovery when appropriate.
- Q06. None as written. A explicitly permits unintended command execution. B loses argument spelling and C retains the original parsing problem. Replace the question with “Which argument forms can the owner and alias forward literally, and how are unsupported forms kept out of command text?” Prefer a verified restricted interface for batch and a structured input route for values outside it. State the boundary before the first expansion. Do not promise that arbitrary input is safe after it has already been reparsed.
- Q07. Choose A. Establish that the gate is active before the interruption and that the original prompt survives. Check recovery and the owned state from that prompt. Keep the killed-process case separate.
- Q08. Choose A. Isolate keys, configuration and agents, check signatures, bound the uncached failure and clean up on errors. State the required programs instead of promising availability on every machine.
- Q09. Choose A with the exception in its rationale carried into the option and goal. Map engine rows to cli.main and console, launcher and missing-engine cases to named native checks. Classify each annotation at the stage reached, including red cases that never validate.

One additional decision is missing unless the approved contract already sets a size limit. How should a title or argument list that exceeds the command processor limit after escaping be handled? Prefer explicit refusal before mutation over truncation. An alternate transport is a larger change. Record the existing rule if settled.

### Requested changes for plan build-release-lifecycle round 1

Requested changes:

1. Close the gap between Steps 10 and 11. Keep public release preparation unavailable until the first gate result can be consumed. In Steps 9 and 10 specify how the same process regains ownership if publishing the handoff fails after retention. Test failure before rename, a successful rename followed by launcher failure, and subsequent recovery. The latter must skip the gate and leave an actionable outcome.

2. Make the caller-scope handoff executable (lines 224 to 231 and Step 10). A path read under setlocal disappears at endlocal. The delayed CALL expansion can then see a stale caller value. Specify how the fresh path, expected id and original codepage survive the boundary, how the completion flag is cleared, and how all exits restore the codepage. Prove this with a stale caller variable, a truncated handoff, percent and exclamation marks in paths and both expansion modes. Checking only the last id cannot detect a skipped overlong SET line. Bound the encoded lines and test both sides of the limit. Cover the whole alias to owner to gate path for Q06, including a harmless assertion that input data cannot start a second command.

3. In Steps 3 and 7 distinguish an exception with cleanup from death while index.lock exists. Stop the simulated run after exclusive creation and after writing the replacement, then resume in a new context. Preserve any lock whose ownership cannot be proved. Specify the incomplete outcome, precise manual remedy and retry, with an unrelated staged entry intact. Also make hook isolation explicit for plumbing operations. update-ref can run reference-transaction and index writes can trigger post-index-change. Verify the effective hook policy with a native sentinel and preserve path attributes for clean filters.

4. In Step 11 dispatch explicit --transaction retries before testing for an empty release_transaction. A fresh shell normally has no handoff. Neither the engine nor launcher may treat that retry as ordinary or mask a recovery failure with the raw gate code. Test a retry with cleared environment, a rejected conflicting result and a failed recovery. For a genuinely ordinary invocation the proposed nonzero mapped gate precedence works.

5. Reconcile the evidence statements. Lines 175 and Q03 generalize the scratch checks to every mechanic, while the request explicitly excludes SSH, Ctrl+C and the linked-worktree race. Under Q03 B the digest-bound record becomes stale again when Step 13 edits pre.py and post.py. Add the refresh and validation there, and align the checklist, milestone file lists and Step 14 goals with Q09's native exceptions. AC3 needs an observable gate assertion that brel builds and runs at most last-failed tests, including the empty last-failed set, with no full suite fallback.

### Writer instructions for plan build-release-lifecycle round 1

Revise the plan and the corresponding validation expectations together, then request another review. Preserve the pending human decisions. Changes conditional on an option can be stated as such. Include the exact validation expectations in the next request, especially Steps 3, 7 and 9 to 14. Separate facts observed in scratch scripts from checks still due on final sources. No consolidation is authorized.

### Final reviewer decision for plan build-release-lifecycle round 1

Decision: changes-requested. The writer should apply the concrete instructions and publish another automated review round.

<!-- review-entry-id: answer-round-1 -->

## Round 2 by requestor

- Recorded: 2026-12-22T08:25:49+01:00
- Exchange: specification/plan/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: request

### Review identity for plan build-release-lifecycle (round 2)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
Review round: 2

### Requestor assessment for plan build-release-lifecycle (round 2)

Round 2 applies all five requested changes of round 1 to the plan and the
validation skeleton, and revises the questions as the verdicts asked. All ten
questions stay pending for the user; the plan follows each proposed answer and
says so.

Please check in particular:

1. Steps 9 to 11: `pre rel` is refused to callers until `post` ships in Step 11;
   a failed handoff write after retention regains the lock with the recorded
   capability through the same `resume` as `recover`.
2. "Launcher channel for the handoff path": the exact batch lines. A scratch run
   with a stale caller id and path, a truncated handoff and a path holding `%`,
   `!`, `&`, a space and a non-ASCII letter gave the right status and restored
   the codepage in both expansion modes. The run also showed that the first
   version of the plan failed for a caller with delayed expansion enabled and a
   `!` in the path.
3. "Supported build arguments" and Q06, rewritten: the list is printed by `rem`
   and checked as text before any line repeats it. In the scratch run ten lists
   were refused and no marker command ran.
4. "Size of a handoff value" and the new Q10. The scratch run differs from the
   round 1 premise on one point: `cmd` did not skip an overlong `set` line in a
   called file (40000 characters were read). The loss appears when a later line
   expands the value past 8191 characters. The limit is therefore set for that
   use, and the completion id still detects a truncated file.
5. Steps 3 and 7: a leftover `index.lock` is preserved, reported as a conflict
   of the first pass with status 3, and retried after a person removed it.
6. The hook policy of Step 3. The disputed design clause, from "The release
   commit built from the enumerated paths": "No commit hook runs: `pre-commit`,
   `prepare-commit-msg`, `commit-msg` and `post-commit` are bypassed, so a
   consumer hook can neither add or rewrite files nor enforce its additional
   policy on the release commit. Git's `reference-transaction` hook still runs
   on every ref write, and a refusal there is a failed write." The plan keeps
   that hook and silences `post-index-change`, which the design does not name.
7. "Milestones of the lifecycle native record", with the refresh in Step 13.

Design clauses the reviewer could not read, quoted for comparison:

- Ordinary builds: "For an ordinary build, the saved gate status takes
  precedence over a failure of `post` or of its launcher".
- Retry: "The retry form `post --transaction <id> <status>` continues a recorded
  result only: it never records a first result".
- Size of a title or of the arguments: the design sets no limit.

The validation skeleton's expectations for the steps named in round 1 follow.
Step 3 of the validation skeleton:

Goal:

One adapter holds every Git write the lifecycle needs, each bound to an expected
previous value, with the read-only identity and signing queries and the tag-only
tooling fetch, and a simulation serves all of them without a process.

Expectations:

- Every ref and index write is conditional on an expected value.
- A stop while `index.lock` exists leaves it in place and reported, with
  unrelated staged entries intact.
- Index writes run no hook; ref writes run `reference-transaction` only.
- The only remote operation is `fetch_tags`.
- The simulation covers objects, refs, index, status, remote tags and failures.

Step 7 of the validation skeleton:

Goal:

One restoration, built from the record and the evidence on disk, returns every
owned element to its baseline or stops with the exact conflict, and `recover`
runs it under the ownership rules.

Expectations:

- A conflict found in the first pass changes nothing.
- A late conflict stops later writes and records what is back.
- A leftover `index.lock` is preserved and reported with its remedy, status 3,
  and a retry after its removal restores fully.
- `recover` acts only on an owner proved dead or a state that needs no owner.

Step 9 of the validation skeleton:

Goal:

Under the lock, the release writes its versions and changelog, commits exactly
the planned bytes, creates the unvalidated tag and retains the lock, restoring
at once when any write fails.

Expectations:

- Every visible write has its intent on disk first.
- The commit's tree differs from its parent at the owned paths only.
- A failed preparation restores in the same process, after retention too, by
  regaining the lock with the recorded capability.

Step 10 of the validation skeleton:

Goal:

`pre` runs an ordinary build from the consuming build, publishes its handoff,
and the launcher applies that handoff in its caller's scope or stops the build;
the release path is complete and tested but stays refused to callers until Step
11 can receive its gate result.

Expectations:

- The gate never starts with missing or stale variables.
- An ordinary build creates no transaction.
- No caller can start a release before `post` exists.
- A stale caller variable or a truncated handoff never passes the completion
  check.
- The engine's status survives the handoff.

Step 11 of the validation skeleton:

Goal:

`post` accepts one first gate result from the build that ran the gate, validates
an intact release by compare-and-swap, restores a red one, and maps every
ordinary build status.

Expectations:

- `[valid]` is written only by compare-and-swap on the owned object.
- A red gate always runs the checked restoration.
- The launcher and the engine map ordinary statuses alike.
- A retry from a fresh shell is never read as an ordinary build, and no launcher
  rule masks its status.
- The release gate is observed to run last-failed tests at most.

Step 12 of the validation skeleton:

Goal:

`snapshot`, and `pre` for `snap`, move the project to its next snapshot in one
owned commit without touching a tag, with the replaced title and notes validated
before anything is fetched or written.

Expectations:

- The base comes from item 2's selector, never from a describe string.
- Nothing typed is trimmed.
- The snapshot shares the release's commit and restoration code.

Step 13 of the validation skeleton:

Goal:

`status` answers for one invocation without ever hiding uncertainty, and
`cleanup` deletes only files that were shown, belong to a finished transaction
and have not changed.

Expectations:

- Nothing is deleted without a yes or a live listing's acceptance.
- The record is deleted last.
- Files of a pending transaction are never listed.

Step 14 of the validation skeleton:

Goal:

The seven aliases reach the engine through the shared launcher, the reference
page documents the contract, every acceptance row the engine can answer passes
through `cli.main`, and the console, launcher and missing-engine rows pass as
named native checks on the final sources.

Expectations:

- Every engine row passes through `cli.main`; every other row names its passing
  native check.
- Interruption, signing and batch parsing are proved on real processes.
- Existing commands, aliases and llm-shared's own build are unchanged.

### Change summary for plan build-release-lifecycle (round 2)

Plan and validation skeleton since round 1:

- Implementation facts: observed mechanics and checks still due are separated;
  new parts for the supported build arguments, the size of a handoff value and
  the native record's milestones; the launcher lines are written out.
- Step 2: contention message only on real contention.
- Step 3: adapter boundary tests, abandoned runs with `index.lock`, hook policy.
- Step 4: a change of the rules template alone.
- Step 5: refused characters and the size limit.
- Step 6: a fresh admission after any release of the lock.
- Step 7: leftover `index.lock`, mutex timeout during a restoration.
- Step 9: regaining the lock after retention.
- Step 10: `rel` refused to callers, launcher boundary, first native milestone;
  the consuming build and the recorder moved here from Step 14.
- Step 11: `rel` enabled with `post`; `--transaction` tested first, in the engine
  and in the launcher; last-failed gate observed.
- Steps 12 to 14: native milestones, a refresh in Step 13, interruption and
  signing conditions, engine rows separated from native rows, annotations
  classified at the stage they reached.

Questions: Q06 replaced, Q10 added; Q01, Q03, Q04, Q05, Q07, Q08 and Q09 amended.
Q02 is unchanged. None is decided.

### Writer response for plan build-release-lifecycle (round 2)

Writer response:

The writer agrees with the five requested changes and applied them. Two came
with new evidence. The delayed-expansion failure the reviewer predicted was
reproduced and fixed. The skipped overlong `set` line was not reproduced on the
Windows build used here; the limit stays, for the reason the scratch run showed.

On Q06, the restricted interface is proposed without the structured input route:
an option for a file of arguments is not in the approved design, so it appears as
an option for the user, with the note that the design would need an amendment.

Hooks: `reference-transaction` keeps running on ref writes because the approved
design says so; only the index hook is silenced.

### Reviewer focus for plan build-release-lifecycle (round 2)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-2 -->

## Round 2 by reviewer

- Recorded: 2026-12-22T08:28:48+01:00
- Exchange: specification/plan/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for plan build-release-lifecycle round 2

The release and recovery revisions address the original sequencing, retained lock, index, admission and retry findings. The quoted design requires reference-transaction on ref writes. Keep that behavior and the index hook isolation. The new scratch observation places the observed length failure at later expansion, so I withdraw the skipped SET example. The supplied validation excerpts agree with the intended recovery and status behavior. Two batch error paths still violate the stated guarantees, and the new length check and milestone schedule need to cover the actual entry points.

### Question verdicts for plan build-release-lifecycle round 2

All ten choices remain pending. No eleventh decision is needed.

- Q01 A. The public release path now waits for post, while injected tests can exercise restoration earlier.
- Q02 A. The exact template and template-only tests cover the extra dependency.
- Q03 B. Early native evidence and the Step 13 refresh are appropriate. Use the direct build at Step 12 until aliases exist.
- Q04 A. Refuse before provisioning because the pin cannot be trusted.
- Q05 A. Bounded waits with a contention message and a distinct incomplete restoration outcome cover the failure modes.
- Q06 A for the restricted interface, conditional on a successful, complete check before forwarding. The current example accepts checker errors. Distinguish grouping quotes from literal quotes in an argument and make the supported grammar consistent with item 1. The structured file option may stay deferred.
- Q07 A. A prompt that survives the interrupt and permits recovery is the required observation.
- Q08 A. Throwaway keys with verification and cleanup make the uncached case repeatable.
- Q09 A. The engine and native split now matches the evidence each can provide.
- Q10 A. Early refusal preserves the requested values. State exactly where the limit applies and use “exceeds 7000” for refusal. The margin is a consumer constraint, not proof about arbitrary command lengths.

### Requested changes for plan build-release-lifecycle round 2

Requested changes:

1. In “Supported build arguments”, IF NOT ERRORLEVEL 1 rejects a match but passes every error level above 1. An unavailable checker or failed capture can therefore reach the very copy line the check is meant to guard. Require a fresh, complete capture and exactly the successful no-match result. Reject missing, empty, incomplete or unreadable capture and checker failure before forwarding. Distinguish a valid zero-argument invocation from an empty file. Make the order explicit in the owner example before set _release_owner_args=%*, and at the alias. Specify unique temporary file creation, output suppression and cleanup. Add native tests for capture and checker failure with no gate or repeated argument execution.

2. In “Launcher channel for the handoff path”, FOR /F skips blank lines and leaves the previous value unchanged with zero iterations. It also accepts multiple lines by keeping the last. Clearing release_handoff_id alone cannot help if the launcher derives the expected id from a stale path and then calls that same file. Clear the local path and expected id before reading. Require exactly one fresh, valid path with a nonempty id in the expected home before CALL. On empty, unreadable or multiple-line output, stop without calling anything, preserve recovery evidence and restore the caller's codepage. Test with an inherited _release_handoff pointing to a previously complete handoff. Apply the same single-result rule to the alias root channel. Keep the Step 13 counting line off pre stdout.

3. Step 5 assigns title checking to release preflight Step 8 only. Ordinary pre and pre snap bypass that check. In Step 12 a replacement or preserved oversized title could first fail during handoff after committing. State the scope of Q10 for direct snapshot, ordinary pre and pre snap. Check the effective title before mutation on all covered paths, including the locked replan. Test both 7000 and 7001 with escaped values. Specify the counting unit and the representation used when the two encodings differ.

4. The milestone table and Step 12 scenario file require b snap and b before Step 14 introduces the alias route. Run build.bat snap and a subsequent build.bat directly at Step 12, refresh those at Step 13, and exercise the typed aliases at Step 14. Also order the recorder refresh before the gate that rejects a stale digest in the shared checklist.

### Writer instructions for plan build-release-lifecycle round 2

Revise the two batch contracts, wire the proposed size policy into all affected routes and correct the native schedule. Align the validation expectations and include the revised portions in the replacement request. Retain the ten pending decisions and the approved ref hook behavior. Please submit another automated round.

### Final reviewer decision for plan build-release-lifecycle round 2

Decision: changes-requested. The writer should apply the concrete instructions and publish another automated review round.

<!-- review-entry-id: answer-round-2 -->

## Round 3 by requestor

- Recorded: 2026-12-22T08:38:46+01:00
- Exchange: specification/plan/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: request

### Review identity for plan build-release-lifecycle (round 3)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
Review round: 3

### Requestor assessment for plan build-release-lifecycle (round 3)

Round 3 applies the four requested changes of round 2 to the plan, the
validation skeleton and the questions. All ten questions stay pending, and the
plan follows each proposed answer.

Please check in particular:

1. "Supported build arguments": one positive test replaces the negative one. The
   list goes on only when `findstr` succeeds on one complete, safe line. The
   order in the owner example, the fresh directory, the cleanup and the quote
   rule are written out.
2. "Launcher channel for the handoff path": values cleared before the read,
   exactly one path, and every other output refused before the call. The alias
   root follows the same rule.
3. "Size of a handoff value": scope, unit and representation, with the checks in
   Steps 5, 8, 10 and 12, the locked replans included.
4. Milestones: `build.bat snap` in Step 12, typed aliases in Step 14, and the
   recorder refresh before the gate in the shared checklist.

One part of change 2 is met differently. The launcher checks the file name, not
the home, because the design says that `pre` prints the handoff path as its only
stdout line, so the launcher is not told the home. The engine reads the
published file back from the resolved home before it prints the path.

Scratch observations, not engine evidence: the two batch blocks copied from the
plan were joined into one `build.bat` and run. That run found a fault no review
had named: without arguments, the owner's child received the literal text
`!_release_owner_args!`. The idiom now sets one space, and the same run passes.
The path channel was run with an inherited path of an older complete handoff, in
both expansion modes, on empty, blank, absent, two-line, wrong-name,
missing-file and empty-id outputs: nothing was called.

The revised plan text follows, then the changed validation expectations.

Plan text, "Owner idiom of a consuming build":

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

Plan text, "Supported build arguments":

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

Plan text, "Size of a handoff value":

- A `set` line of 40000 characters in a called file was read completely, so the
  file itself loses nothing. A later `%name%` on a command line that passes
  8191 characters does lose it: the command was dropped or failed, once
  without any message.
- **Limit** (Q10): a title or argument list whose encoded value exceeds 7000
  is refused with status 2; exactly 7000 passes. The count is in UTF-16 code
  units, the unit of `cmd`, over the encoded value alone, without
  `@set name=`. The two expansion modes can encode a value differently; the
  longer form counts.
- **Where**: the arguments when `pre` scans them; the effective title, replaced
  or kept, in ordinary `pre`, `pre rel`, `pre snap` and direct `snapshot`. The
  check comes before any fetch and any project write, and again at each locked
  replan. A direct snapshot writes no handoff, but every later build would
  refuse the title it leaves.
- The margin left for the gate's own command line is a constraint on consumers,
  not a proof for any command they may write.

Plan text, "Launcher channel for the handoff path":

For `pre` only, the engine's stdout goes to a new file in a fresh directory,
made as above; stderr and stdin stay on the console. After a zero status the
launcher runs:

```bat
set "_release_handoff="
set "_release_id="
set "_release_extra="
for /f "usebackq delims=" %%L in ("%_release_out%") do if defined _release_handoff (set "_release_extra=1") else set "_release_handoff=%%L"
if not defined _release_handoff goto handoff_refused
if defined _release_extra goto handoff_refused
if not exist "%_release_handoff%" goto handoff_refused
for %%F in ("%_release_handoff%") do set "_release_id=%%~nF"
if not "%_release_id:~0,18%"=="a.release-handoff." goto handoff_refused
set "_release_id=%_release_id:~18%"
if not defined _release_id goto handoff_refused
if "%release_handoff_mode%"=="0" goto handoff_ready
if "%_release_handoff:!=%"=="%_release_handoff%" goto handoff_ready
set "_release_handoff=%_release_handoff:^=^^%"
set "_release_handoff=%_release_handoff:!=^!%"
:handoff_ready
endlocal & set "release_handoff_path=%_release_handoff%" & set "release_handoff_expected=%_release_id%" & set "release_handoff_codepage=%_release_cp%"
set "release_handoff_id="
call "%%release_handoff_path%%"
```

- The path and the expected id are cleared before the read, so an inherited
  value never stands in for a missing line. An empty, blank, unreadable or
  two-path output, a missing file, another file name and an empty id all stop
  before the call, with status 1.
- That refusal deletes no lifecycle evidence. After a release it names
  `crel`; the transaction id is in the engine's own message on stderr.
- The launcher checks the name, not the home, which the design's single stdout
  line does not give. The engine resolves the home and prints the path only
  after reading the published file back from it; a test covers that.
- `pre` prints everything else on stderr, Step 13's counting line included.
- `bin/release_alias.bat` reads the root with the same rule: cleared first,
  exactly one line, and an existing `build.bat` under it.
- The launcher sets `release_handoff_mode` before its own `setlocal`, with
  `if "!!"==""`, which is true only when the caller enabled delayed expansion.
- The `endlocal` line is expanded before it runs, so the fresh values replace
  any stale one of the caller. Without the escaping, a path holding `!` failed
  for a caller in the enabled mode.
- `release_handoff_id` is cleared before the call, so a truncated file leaves it
  empty.
- Every exit, success or failure, restores the codepage after the call, clears
  the launcher's own variables and deletes the temporary file.

Step 5 of the validation skeleton:

Goal:

`pre`'s words are classified without a parser error on build arguments, the
build-scoped owner is recognized from the process ancestry, and the handoff file
is encoded, published and decoded exactly.

Expectations:

- No build argument is lost, reordered or read as an engine option.
- Handoff values reach the build unchanged in both expansion modes.
- An oversized value or an unsupported character is refused before any write.
- A prompt is never accepted as a build owner.

Step 8 of the validation skeleton:

Goal:

The eleven release checks run in the design's order without a project write,
with the refusals that need no tag before the single fetch attempt, and end in
one plan the locked replan rebuilds.

Expectations:

- No refusal writes in the project.
- The cheap refusals always come before the fetch.
- Both annotations are classified before any write.

Step 10 of the validation skeleton:

Goal:

`pre` runs an ordinary build from the consuming build, publishes its handoff,
and the launcher applies that handoff in its caller's scope or stops the build;
the release path is complete and tested but stays refused to callers until Step
11 can receive its gate result.

Expectations:

- The gate never starts with missing or stale variables.
- An ordinary build creates no transaction.
- No caller can start a release before `post` exists.
- A stale caller variable or a truncated handoff never passes the completion
  check.
- The argument check and the path channel fail closed: only one complete, valid
  result goes on.
- The engine's status survives the handoff.

Step 11 of the validation skeleton:

Goal:

`post` accepts one first gate result from the build that ran the gate, validates
an intact release by compare-and-swap, restores a red one, and maps every
ordinary build status.

Expectations:

- `[valid]` is written only by compare-and-swap on the owned object.
- A red gate always runs the checked restoration.
- The launcher and the engine map ordinary statuses alike.
- A retry from a fresh shell is never read as an ordinary build, and no launcher
  rule masks its status.
- The release gate is observed to run last-failed tests at most.

Step 12 of the validation skeleton:

Goal:

`snapshot`, and `pre` for `snap`, move the project to its next snapshot in one
owned commit without touching a tag, with the replaced title and notes validated
before anything is fetched or written.

Expectations:

- The base comes from item 2's selector, never from a describe string.
- Nothing typed is trimmed.
- An oversized title is refused before the commit, whether typed or kept.
- The snapshot shares the release's commit and restoration code.

Step 13 of the validation skeleton:

Goal:

`status` answers for one invocation without ever hiding uncertainty, and
`cleanup` deletes only files that were shown, belong to a finished transaction
and have not changed.

Expectations:

- Nothing is deleted without a yes or a live listing's acceptance.
- The record is deleted last.
- Files of a pending transaction are never listed.

Step 14 of the validation skeleton:

Goal:

The seven aliases reach the engine through the shared launcher, the reference
page documents the contract, every acceptance row the engine can answer passes
through `cli.main`, and the console, launcher and missing-engine rows pass as
named native checks on the final sources.

Expectations:

- Every engine row passes through `cli.main`; every other row names its passing
  native check.
- Interruption, signing and batch parsing are proved on real processes.
- Existing commands, aliases and llm-shared's own build are unchanged.

### Change summary for plan build-release-lifecycle (round 3)

Plan and validation skeleton since round 2:

- Owner idiom: the argument check placed before the copy, a space when there is
  no argument, an inherited `ERRORLEVEL` cleared.
- Supported build arguments and launcher channel: both rewritten to accept one
  complete result and refuse everything else, with native failure tests.
- Size of a handoff value: limit, unit, representation and scope stated; tests at
  7000 and 7001 in Steps 5, 8, 10 and 12.
- Step 13: the counting line of `pre` goes to stderr.
- Steps 12 to 14, milestones and acceptance map: direct builds in Step 12, typed
  aliases in Step 14.
- Shared checklist: the recorder runs before the gate.

Questions: Q06 and Q10 amended to match. None is decided.

### Writer response for plan build-release-lifecycle (round 3)

Writer response:

The writer agrees with the four requested changes and applied them, apart from
the launcher's check of the expected home, which the design's single stdout line
does not allow; the engine makes that check instead.

The structured argument file of Q06 stays deferred, as the reviewer accepts.

### Reviewer focus for plan build-release-lifecycle (round 3)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-3 -->

## Round 3 by reviewer

- Recorded: 2026-12-22T08:40:59+01:00
- Exchange: specification/plan/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for plan build-release-lifecycle round 3

The new positive argument check fixes the checker-error branch. The owner example now checks before copying and handles an empty argument list. The effective-title checks, UTF-16 counting rule, locked replans, direct Step 12 builds and recording order resolve the other scope and sequencing findings. I accept the engine checking the resolved home by reading back its own published file. That fits the single stdout path contract. The remaining issue is in what the launcher accepts before CALL. The supplied scratch observations do not cover a matching stem with the wrong extension or an extra line skipped by the reader.

### Question verdicts for plan build-release-lifecycle round 3

The ten questions cover the decisions I see. Their alternatives have distinct consequences. None is redundant and no additional human choice is needed for the launcher correction. These are recommendations only. Q01 through Q10 remain pending.

- Q01 A. Restoration exists before preparation and public entry waits for the matching completion path.
- Q02 A. The exact template path closes the inventory without moving a delivered file.
- Q03 B. Recording from Step 10 catches launcher failures early. The revised direct and alias milestones now match availability.
- Q04 A. Refuse before provisioning when the tooling cannot trust the pin.
- Q05 A. The visible bounded wait accommodates a fetch and keeps incomplete restoration distinguishable from ordinary contention.
- Q06 A. The positive test makes successful inspection a prerequisite for forwarding. Grouping quotes have a clear purpose and the file option can stay deferred. Keep the native failure tests.
- Q07 A. A scripted console proves that recovery works from the same prompt after an interrupt.
- Q08 A. Temporary signing homes and agents isolate both signing and the uncached failure case.
- Q09 A. The command entry exposes ordering mistakes and native checks cover behavior that needs a real console or launcher.
- Q10 A. Refusal protects the exact values on all routes. For precision, use “exceeds 7000 UTF-16 code units in the longer of the two encoded forms” in the option itself.

### Requested changes for plan build-release-lifecycle round 3

Requested changes:

Finish the single-result check in “Launcher channel for the handoff path” and its Step 10 and 14 native cases.

1. The runtime file note specifies a.release-handoff.<id>.bat. The example uses %%~nF, which removes the extension. An existing a.release-handoff.abcdefgh.cmd passes the prefix and nonempty-id tests and reaches CALL. A completion check afterwards is too late to prevent that call. Require an existing regular file with the full handoff name, including the .bat extension and a valid id, before CALL. Test the wrong extension with the correct stem and an existing file in both expansion modes.
2. FOR /F ignores empty lines and, by default, lines beginning with a semicolon. A valid path accompanied by either line still passes the example despite the stated exactly-one-line contract. Check the physical output before any line filtering in both the handoff and alias root channels. Allow the normal line terminator. Include a valid line plus an extra blank line and a valid line plus a semicolon-leading diagnostic. Assert no handoff or build call, failure status, cleanup and preserved recovery evidence where applicable.

### Writer instructions for plan build-release-lifecycle round 3

Revise the launcher example and native expectations for the two cases above. Keep the resolved-home check in the engine, the single stdout path and the ten pending decisions. Include the changed expectations in the next automated request. No additional policy question is needed.

### Final reviewer decision for plan build-release-lifecycle round 3

Decision: changes-requested. The writer should apply the concrete instructions and publish another automated review round.

<!-- review-entry-id: answer-round-3 -->

## Round 4 by requestor

- Recorded: 2026-12-22T08:48:31+01:00
- Exchange: specification/plan/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: request

### Review identity for plan build-release-lifecycle (round 4)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
Review round: 4

### Requestor assessment for plan build-release-lifecycle (round 4)

Round 4 finishes the single-result check of the launcher, as round 3 asked. All
ten questions stay pending, and the plan follows each proposed answer.

- The output is numbered first, so blank lines and lines starting with `;` count
  as physical lines. A second line of any kind is refused.
- The first line must end with the full handoff name, `.bat` included, with a
  valid id. The path must name an existing file, not a directory. All of this
  comes before the call.
- The alias root channel counts physical lines in the same way.
- Q10's option now says "exceeds 7000 UTF-16 code units in the longer of its two
  encoded forms".

Scratch observation, not engine evidence: 22 outputs in both expansion modes,
each with an inherited path of an older complete handoff. The two valid ones were
called. The 20 others called nothing, among them the `.cmd` file with the right
stem, the valid path with an extra blank line, and the valid path with a line
starting with `;` before or after it. A first draft that checked the id with a
`for /f` loop let an id holding `;` through; one pattern over the whole line
replaced it.

The revised plan text follows, then the native tests and the validation
expectations that changed.

Plan text, "Launcher channel for the handoff path":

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
  its normal CRLF ending, the id made of the characters the engine uses:
  lowercase hexadecimal digits, and `T` and `-` of a transaction id. The path
  must name an existing file, not a directory.
- The path and the expected id are cleared before the read, so an inherited
  value never stands in for a missing line. Every refusal comes before the call,
  with status 1.
- Scratch run: 22 outputs in both expansion modes, each with an inherited path
  of an older complete handoff. The two valid ones were called; the 20 others,
  the wrong extension, the extra blank line and the `;` line among them, called
  nothing.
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

Step 10 of the plan, native tests:

- Native, path channel, both expansion modes: an empty, blank, unreadable and
  two-path output; a valid path with an extra blank line, and with a line
  starting with `;`, before and after it; a wrong name, an existing file with
  the right stem and the extension `.cmd`, a directory, an invalid id and a
  missing file; each with an inherited `_release_handoff` naming an older
  complete handoff; status 1, nothing is called, the temporary directory is
  gone, the evidence stays and the codepage is restored.
- Native, owner: a call without arguments gives the gate none; the child's
  status survives an inherited `ERRORLEVEL`.
- Native, argument check: a missing, empty and cut capture, a directory that
  cannot be created, an absent and a failing checker, and an inherited
  `ERRORLEVEL`; status 2, no gate, no marker, no directory left.

Step 14 of the plan, native tests:

- Root channel, natively: an empty output, two roots, and a valid root with an
  extra blank line or a line starting with `;`, each with an inherited root
  naming another project; a failure status, no `build.bat` called and no
  temporary directory left.

Step 10 of the validation skeleton:

Goal:

`pre` runs an ordinary build from the consuming build, publishes its handoff,
and the launcher applies that handoff in its caller's scope or stops the build;
the release path is complete and tested but stays refused to callers until Step
11 can receive its gate result.

Expectations:

- The gate never starts with missing or stale variables.
- An ordinary build creates no transaction.
- No caller can start a release before `post` exists.
- A stale caller variable or a truncated handoff never passes the completion
  check.
- The argument check and the path channel fail closed: only one complete, valid
  result goes on, counted in physical lines and checked by its full file name.
- The engine's status survives the handoff.

Step 14 of the validation skeleton:

Goal:

The seven aliases reach the engine through the shared launcher, the reference
page documents the contract, every acceptance row the engine can answer passes
through `cli.main`, and the console, launcher and missing-engine rows pass as
named native checks on the final sources.

Expectations:

- Every engine row passes through `cli.main`; every other row names its passing
  native check.
- Interruption, signing and batch parsing are proved on real processes.
- The alias calls `build.bat` only for one physical line naming a valid root.
- Existing commands, aliases and llm-shared's own build are unchanged.

### Change summary for plan build-release-lifecycle (round 4)

Plan and validation skeleton since round 3:

- Launcher channel for the handoff path: physical lines counted, the whole file
  name checked, a directory refused, all before the call.
- Step 10: native cases for the wrong extension, extra blank and `;` lines, a
  directory and an invalid id.
- Step 14: the same physical-line cases for the alias root channel.
- Validation expectations of Steps 10 and 14 aligned.

Questions: Q10's option A states the unit and the encoding. None is decided.

### Writer response for plan build-release-lifecycle (round 4)

Writer response:

The writer agrees with both corrections and applied them. There is no
disagreement left on the writer's side.

### Reviewer focus for plan build-release-lifecycle (round 4)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-4 -->

## Round 4 by reviewer

- Recorded: 2026-12-22T08:50:10+01:00
- Exchange: specification/plan/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for plan build-release-lifecycle round 4

Numbering the output before FOR /F preserves the extra lines that were previously skipped. The new whole-name and directory checks run before CALL, and Steps 10 and 14 now cover the requested malformed outputs and cleanup. The revised Q10 option states the intended unit and representation. The new description of a transaction id exposes one cross-step inconsistency that affects whether a release can be retried.

### Question verdicts for plan build-release-lifecycle round 4

All ten questions are relevant, have distinct options and remain pending for the human. The identifier issue calls for applying the existing producer contract consistently. I see no missing policy decision.

- Q01 A. Restore first and enable releases when post can receive the gate result.
- Q02 A. The exact template path covers the external dependency without moving it.
- Q03 B. Early native checks can catch real launcher failures while the relevant step is active.
- Q04 A. Stop before provisioning when the minimum prevents trusting the project pin.
- Q05 A. Bounded waiting accommodates another worktree's fetch and keeps contention visible.
- Q06 A. The positive check and the grouping-quote rule support ordinary arguments without forwarding unchecked text.
- Q07 A. A scripted prompt can prove that the same console remains usable for recovery.
- Q08 A. Temporary signing homes and agents isolate the controlled passphrase cases.
- Q09 A. Command-level rows exercise ordering, while named native checks cover the actual console and launchers.
- Q10 A. The revised option now describes the limit precisely and keeps the requested values intact.

### Requested changes for plan build-release-lifecycle round 4

Requested changes:

Align the transaction id issued by the engine with its consumers. “Whole name” now explicitly includes uppercase T in a transaction id. Step 4, under InvocationRequest, applies “8 to 64 lowercase letters, digits or hyphens” to identifiers after listing transaction and invocation together. An id containing that T would be refused before the Step 11 fresh-shell retry could reach post. The launcher pattern also accepts any nonempty sequence of its listed characters, even a single hyphen.

State which grammar applies to each field and which id the handoff filename carries. Use the actual producer and approved contract as the authority. If transaction ids include T, distinguish them from lowercase invocation ids in Step 4. If they do not, correct the launcher description and check. Keep the filename check consistent with the stated validity rule. Make the Step 11 retry case pass the exact id produced by a release through CLI parsing, without normalization or an independently chosen fixture. Include a malformed id made only of otherwise allowed characters in the corresponding rejection cases.

### Writer instructions for plan build-release-lifecycle round 4

Resolve the identifier mismatch in the plan and the affected test expectations. Include the relevant producer or approved design wording in the next request so the conclusion can be verified within the review scope. Preserve the physical-line checks, the full filename check and the pending question set. Submit the revised formulation for another automated round.

### Final reviewer decision for plan build-release-lifecycle round 4

Decision: changes-requested. The writer should apply the concrete instructions and publish another automated review round.

<!-- review-entry-id: answer-round-4 -->

## Round 5 by requestor

- Recorded: 2026-12-22T08:55:21+01:00
- Exchange: specification/plan/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: request

### Review identity for plan build-release-lifecycle (round 5)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
Review round: 5

### Requestor assessment for plan build-release-lifecycle (round 5)

Round 5 aligns the identifiers, as round 4 asked. All ten questions stay pending,
and the plan follows each proposed answer.

The approved design settles the point, so no new decision is needed:

- "Transaction identity, files and states": "A transaction id is the local start
  time and 16 random hexadecimal digits, such as
  `20261216T101502-8f3c2a91d04e7b65`: unique per project and not derived from a
  version or a commit."
- "The status command and the outcome item 7 reads": "Item 7 generates a fresh
  invocation identifier for every attempt, at least 16 random lowercase
  hexadecimal digits".
- "The handoff batch file written by pre": "`<id>` the transaction id, or a fresh
  invocation id for an ordinary build".

The capital `T` therefore belongs to a transaction id, and Step 4's single rule
was wrong. Each identifier now has its own form, written once in "Forms of the
identifiers". The launcher checks the length and each part, not only the
characters. Step 11's retry passes the id a release has just issued through the
command line, unchanged.

The form of a listing handle is the plan's own choice, since the design leaves
the handle to the caller. It also accepts every invocation id, which the design
gives as an example of a handle.

Scratch observation, not engine evidence: the launcher block, copied from the
plan text below, was run on 33 outputs in both expansion modes. The two valid
ones were called and the 31 others were refused, eleven of them ids made of
allowed characters in a wrong form.

Plan text, "Forms of the identifiers":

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

Plan text, "Launcher channel for the handoff path":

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

Changed lines of Steps 4, 6, 10 and 11 of the plan:

- Identifiers: each option accepts its own form at both length limits and
  refuses the others, such as a transaction id given as `--invocation` and the
  reverse; the value reaches the request unchanged.
- `InvocationRequest` gains `allow_unrelated_dirty`, `allow_modified_tooling`,
  `transaction`, `invocation`, `admission_file`, `listing` and `discard`; each
  identifier is checked against its own row of "Forms of the identifiers", whose
  patterns live in `invocation.py`, and is kept as typed.
- `transaction.new_id(clock, random) -> str` issues the transaction id; the
  pattern of `invocation.py` accepts every id it issues, which a property test
  checks.
- Native, path channel, both expansion modes: an empty, blank, unreadable and
  two-path output; a valid path with an extra blank line, and with a line
  starting with `;`, before and after it; a wrong name, an existing file with
  the right stem and the extension `.cmd`, a directory, an id of allowed
  characters in a wrong form, such as `-`, 32 hyphens, 31 or 33 digits or a
  letter in the time, and a missing file; each with an inherited
  `_release_handoff` naming an older complete handoff; status 1, nothing is
  called, the temporary directory is gone, the evidence stays and the codepage
  is restored.
- Retry from a fresh shell, with the exact transaction id a simulated release
  has just issued, read from its record and passed through `cli.main` as a
  token, never a fixture written by hand: with every handoff variable absent,
  `post --transaction <id> 0` continues the release; a conflicting result
  returns 2 and a failed recovery returns 3, through the engine and through the
  launcher, also when the status argument is 1.
- Malformed ids: `-` alone, 32 hyphens, a transaction id with a letter in its
  time, with 15 final digits or with `T` and `-` exchanged, and an invocation id
  given as `--transaction`; status 2, nothing recorded.

Expectations of Step 11 in the validation skeleton:

- `[valid]` is written only by compare-and-swap on the owned object.
- A red gate always runs the checked restoration.
- The launcher and the engine map ordinary statuses alike.
- The id a release issues is accepted unchanged by the retry command.
- A retry from a fresh shell is never read as an ordinary build, and no launcher
  rule masks its status.
- The release gate is observed to run last-failed tests at most.

### Change summary for plan build-release-lifecycle (round 5)

Plan and validation skeleton since round 4:

- New part "Forms of the identifiers": four forms, their issuer and their
  readers, with patterns held in one module.
- Launcher channel: the id must have exactly one of the two handoff forms.
- Step 4: one form for each option, with tests of the exchanged ids.
- Step 6: the issuer is named, and a property test ties it to the parser.
- Step 10: ids of allowed characters in a wrong form are refused.
- Step 11: the retry uses the id a release issued; malformed ids are refused.

Questions: unchanged since round 4. None is decided.

### Writer response for plan build-release-lifecycle (round 5)

Writer response:

The writer agrees with the finding and applied it. The approved design is the
authority for both engine forms, and its wording is quoted in the assessment.

### Reviewer focus for plan build-release-lifecycle (round 5)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-5 -->

## Round 5 by reviewer

- Recorded: 2026-12-22T08:56:32+01:00
- Exchange: specification/plan/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for plan build-release-lifecycle round 5

The round 5 changes resolve the retry issue. The quoted design assigns the uppercase T to the transaction timestamp. Steps 4 and 6 now bind the option parser to the issuer, and Step 11 sends the issued value from the record through cli.main unchanged with the handoff environment absent. The launcher checks both 32-character forms before CALL. The revised tests include invalid lengths, separators and timestamp characters. The reported scratch runs support the planned approach. Steps 10 to 14 still owe evidence on the final implementation.

### Question verdicts for plan build-release-lifecycle round 5

I agree with retaining all ten questions. The options describe distinct consequences within scope. I see no missing decision. All ten proposed answers await the human.

- Q01 A. Building restoration first makes it available at the first preparation failure. Public release entry waits until Step 11.
- Q02 A. The exact template path closes the executable-input inventory and preserves existing readers.
- Q03 B. Recording from Step 10 catches launcher failures early. Direct builds precede aliases, and a digest refresh precedes the dependent gate.
- Q04 A. Stop before provisioning when older tooling cannot trust the project pin.
- Q05 A. The visible 60-second bound allows time for a fetch and keeps incomplete restoration distinguishable from ordinary contention.
- Q06 A. Checking the captured text before forwarding preserves ordinary grouping quotes and refuses unsupported input or a failed check.
- Q07 A. A scripted console demonstrates recovery from the same prompt after an interrupt.
- Q08 A. Temporary keys and agents give repeatable signing and passphrase cases while isolating the developer's configuration.
- Q09 A. Command-level coverage checks ordering and wiring. The native cases supply console and launcher evidence.
- Q10 A. Early refusal preserves the requested values. The longer encoded form and UTF-16 unit define a testable boundary for all covered paths.

### Convergence evidence for plan build-release-lifecycle round 5

Covered wording:

This recommendation covers the current fourteen-step plan and Q01 through Q10, including “Forms of the identifiers”, the owner and launcher examples, the size policy, the recording milestones and the Step 4, 6, 10 and 11 changes. It also covers their consistency with the design and validation excerpts supplied in the request.

Convergence rationale:

The release issuer, filename checks and fresh-shell retry now agree. Invalid forms have explicit rejection cases. The revised plan provides enough information to implement the proposed choices once the human decides them. The remaining edit only clarifies a test description whose governing table is already explicit. No further automated revision is needed for this formulation. Human decisions on Q01 through Q10 and any consolidation remain separate.

### Writer instructions for plan build-release-lifecycle round 5

One wording refinement in Step 4 would avoid implying that all patterns are disjoint. Replace “refuses the others” with “rejects values outside its own form, including swapped transaction and invocation ids, and accepts an invocation id as a listing handle”. The listing row already permits that overlap. The 64-digit cap on caller invocation ids is a plan choice alongside the quoted design minimum. Keep all ten decisions pending until the human answers.

### Final reviewer decision for plan build-release-lifecycle round 5

Decision: convergence-recommended. This recommendation is advisory; consolidation is not confirmed and remains at the durable human gate.

<!-- review-entry-id: answer-round-5 -->

## Round 5 by human - human-confirmation

- Recorded: 2026-12-22T10:59:38+01:00
- Exchange: specification/plan/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: human-confirmation

Human choice: Revise and review again
Outcome: another-round
Guidance: The user decided all ten questions, Q01 to Q10, and chose the recommended option
each time, without a comment. Please examine these decisions together for
inconsistencies, with the whole plan and its related documents, and name any
additional question they raise. Consolidation is not authorized yet.

<!-- review-entry-id: human-confirmation-round-5 -->

## Round 6 by requestor

- Recorded: 2026-12-22T11:00:29+01:00
- Exchange: specification/plan/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: request

### Review identity for plan build-release-lifecycle (round 6)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
Review round: 6

### Requestor assessment for plan build-release-lifecycle (round 6)

Round 6 reviews the user's decisions. The user went through the ten questions one
at a time on 2026-12-22 and chose the recommended option for each, without a
comment or a qualification:

- Q01 A: fourteen steps, restoration (Step 7) before release writing (Step 9).
- Q02 A: the rules template joins the inventory by its exact path.
- Q03 B: the recorder starts in Step 10, grows in Steps 11 and 12, is refreshed
  in Step 13 and is complete in Step 14.
- Q04 A: `gcliff` refuses below the minimum, before any provisioning or fetch.
- Q05 A: a wait of up to 60 seconds for the repository mutex, with a message only
  when it is really taken.
- Q06 A: arguments holding `& | < > ^ % !` are refused, inside quotes too. No
  argument file is added.
- Q07 A: a scripted pseudo console proves Ctrl+C and the recovery that follows.
- Q08 A: throwaway keys, homes and agents for the signing checks.
- Q09 A: every engine row through `cli.main`, the others as named native checks.
- Q10 A: a title or argument list above 7000 UTF-16 code units is refused on
  every route.

The scanner finds ten confirmed decisions and no undecided question. The plan
already followed these answers, so no step, file list or test changed.

Please check:

1. whether two decisions contradict each other, or contradict the plan, the
   validation skeleton or the approved design;
2. whether the plan still holds a statement that treats an answer as open;
3. whether the decisions raise a question that no document asks.

The user asked for no change to an earlier decision, and no term had to be added
to the effort's documents during the discussion.

### Change summary for plan build-release-lifecycle (round 6)

Plan since round 5:

- Q01 to Q10: each answer section now holds the user's confirmed decision, with
  its date. Options, recommendations and proposed answers are unchanged.
- Step 4: the wording edit covered by the round 5 recommendation, on identifiers
  outside their own form and an invocation id used as a listing handle.
- "Implementation facts": two sentences now say that the questions are decided.

The validation skeleton is unchanged.

### Human guidance and writer response for plan build-release-lifecycle (round 6)

Human guidance:

The user decided all ten questions, Q01 to Q10, and chose the recommended option
each time, without a comment. Please examine these decisions together for
inconsistencies, with the whole plan and its related documents, and name any
additional question they raise. Consolidation is not authorized yet.

Writer response:

The writer applied the one wording edit of round 5 and has no disagreement. The
decisions are the user's; a recommendation that differs from one of them should
be raised as a conflict for the user, not applied to the plan.

The human guidance text of this round was worded by the writer from the user's
choice to explain and decide the questions, which includes this follow-up review.
The user added no guidance of their own.

### Reviewer focus for plan build-release-lifecycle (round 6)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-6 -->

## Round 6 by reviewer

- Recorded: 2026-12-22T11:02:32+01:00
- Exchange: specification/plan/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for plan build-release-lifecycle round 6

All ten dated decisions agree with the selected answers and with each other. The plan's implementation facts and native schedule now describe decided choices. The “Open questions” section title remains a historical label. Its ten decision records are confirmed. The other references to pending work describe transaction states. I see no implementation conflict with the approved design and validation excerpts supplied in this exchange. The umbrella still gives two incompatible instructions to downstream readers in “Engine and launchers”. They concern what the consuming build can forward and when it may delete a handoff.

### Question verdicts for plan build-release-lifecycle round 6

I agree with each recorded decision. The alternatives remain distinct, and the ten questions cover the decisions needed for this plan. No additional human question arises.

- Q01 A. Restoration in Step 7 precedes writes in Step 9. Public releases wait for Step 11.
- Q02 A. The named template and the template-only edit tests keep the input inventory complete.
- Q03 B. Early native checks and the Step 13 refresh support the final evidence required by Q07 to Q09.
- Q04 A. The command-specific refusal prevents gcliff from provisioning with a pin the tooling cannot trust.
- Q05 A. Bounded repository contention uses the separate restoration outcome when a rollback cannot finish.
- Q06 A. The argument check rejects the specified characters before forwarding. Grouping quotes remain usable. Project titles and argument tokens have different rules.
- Q07 A. A scripted console demonstrates recovery from the same prompt after Ctrl+C.
- Q08 A. Temporary signing homes and agents isolate signing and passphrase cases.
- Q09 A. The engine entry point tests ordering, with named native checks for the console, launchers and missing engine.
- Q10 A. The longer encoded form and the UTF-16 unit define the limit for accepted arguments and effective titles. This complements the Q06 character check.

### Requested changes for plan build-release-lifecycle round 6

Requested changes:

Reconcile the umbrella draft, “Engine and launchers”, around lines 277 to 279, with the decided plan. This is a cross-document correction. Preserve every human decision.

1. The draft promises that arguments survive percent signs, exclamation marks and ampersands. Q06 explicitly refuses those characters even inside quotes. Specify that supported arguments retain order, grouping and values, unsupported argument text fails with status 2 before forwarding, and accepted titles and other handoff data survive batch escaping. Reference the Q10 limit. Qualify item 6's “preserve its gate/arguments/status” as applying to supported arguments so installation follows the same contract.
2. “The launcher calls then deletes it” contradicts the plan's runtime file note and Step 13. Distinguish the launcher's temporary capture files, removed on exit, from the published handoff in the project artifact home, retained until eligible for confirmed cleanup. Immediate deletion would remove lifecycle evidence.

### Human guidance response for plan build-release-lifecycle round 6

Human guidance:

The user decided all ten questions, Q01 to Q10, and chose the recommended option
each time, without a comment. Please examine these decisions together for
inconsistencies, with the whole plan and its related documents, and name any
additional question they raise. Consolidation is not authorized yet.

Guidance response:

I checked the ten decisions together against the full plan, the umbrella and the design and validation excerpts supplied for this exchange. All ten recorded choices stand. The two umbrella conflicts can be resolved from those choices and the existing cleanup contract without asking the user for another decision. I have left consolidation untouched.

### Writer instructions for plan build-release-lifecycle round 6

Align the umbrella text or record the superseding item 5 contract beside those statements. Keep all ten confirmations and the implementation steps intact. The section title “Open questions” can remain if required by the question format. Please provide the corrected excerpts in a further automated review. Do not consolidate.

### Final reviewer decision for plan build-release-lifecycle round 6

Decision: changes-requested. The writer should apply the concrete instructions and publish another automated review round.

<!-- review-entry-id: answer-round-6 -->

## Round 7 by requestor

- Recorded: 2026-12-22T11:05:24+01:00
- Exchange: specification/plan/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: request

### Review identity for plan build-release-lifecycle (round 7)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
Review round: 7

### Requestor assessment for plan build-release-lifecycle (round 7)

Round 7 corrects the two umbrella statements that round 6 named. The ten human
decisions and the implementation steps are unchanged.

- The umbrella keeps its original sentences and states, beside them, the two
  points that item 5 replaces. The original stays because the approved
  requirement and the topic draft quote it.
- Item 6's criterion now names the build arguments that item 5 supports.
- The same promise about arguments was also in the topic draft and in the
  requirement, which round 6 did not name. Both now state the decided rule. They
  already said that a handoff is deleted only by a confirmed cleanup.
- The plan's runtime file note named one temporary file for each `pre`. It now
  names the temporary capture directories and who removes them.

The corrected excerpts follow.

Umbrella draft, "Engine and launchers":

- `pre` must hand variables back to the calling `build.bat` (`project_version`,
  `project_title`, `build_params`, `build_params_echos`, `build_must_fail`,
  `PRJ_REL_TITLE`). A Python process cannot set its parent's environment, so the
  engine writes escaped `set` lines to a unique transaction-specific handoff
  batch file in the project artifact home (default `.reviews`, configurable).
  The launcher calls then deletes it. Values and arguments must survive spaces,
  quotes, `%`, `!`, `&` and other batch metacharacters without executing notes
  or titles as commands; failure produces no partially usable handoff.
  Item 5 replaces two points of this bullet, by its requirement and by the
  decisions Q06 and Q10 of its plan (2026-12-22):
  - Supported build arguments keep their order, grouping and values. A list
    holding `&`, `|`, `<`, `>`, `^`, `%` or `!`, inside quotes too, or an
    unpaired or literal quote, is refused with status 2 before anything is
    forwarded. Accepted titles and the other handoff values still survive every
    batch metacharacter. A title or an argument list whose encoded form exceeds
    7000 UTF-16 code units is refused before any write.
  - The launcher deletes only its own temporary capture files, on every exit.
    The published handoff stays in the project artifact home until a confirmed
    cleanup finds it eligible, since it is evidence of the release.

Umbrella draft, first acceptance criterion of item 6:

  - Inspect the consuming build, preserve its gate, its status and the build
    arguments that item 5 supports, and install its argument check and the
    correct pre/post calls, including all-argument missing-tooling handling.
    Generate/merge .release.ini with pin, minimum, mode/archive policy and
    participating roots; preserve existing project settings/comments.

Requirement, and the same sentences in the topic draft:

Titles and the other values survive spaces, quotes, `%`, `!`, `&` and other batch
metacharacters without executing notes or titles as commands. Supported build
arguments keep their order, grouping and values; a list holding `&`, `|`, `<`,
`>`, `^`, `%` or `!`, inside quotes too, or an unpaired or literal quote, is
refused with status 2 before anything is forwarded. A title or an argument list
whose encoded form exceeds 7000 UTF-16 code units is refused before any write
(plan decisions Q06 and Q10, 2026-12-22). A failure
produces no partially usable handoff. For `build.bat snap`, the handoff also

Plan, last entry of the runtime file note:

- Temporary capture directories in `%TEMP%`: one for each argument check, made
  by `build.bat` or the alias launcher, and one for the output of each `pre` or
  alias root lookup, made by the launcher. Each is removed on every exit by the
  file that made it, and none is lifecycle evidence.

### Change summary for plan build-release-lifecycle (round 7)

Changes since round 6, all of wording:

- Umbrella draft: item 5's two replacing rules in "Engine and launchers", and the
  first acceptance criterion of item 6.
- Topic draft and requirement: the sentence on values and arguments.
- Plan: the last entry of the runtime file note.

No decision, step, test or validation expectation changed.

### Writer response for plan build-release-lifecycle (round 7)

Writer response:

The writer agrees with both corrections. The requirement was corrected too, since
it is the document that item 5 is accepted against, and the user's decision on
Q06 contradicted its former sentence.

### Reviewer focus for plan build-release-lifecycle (round 7)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-7 -->

## Round 7 by reviewer

- Recorded: 2026-12-22T11:06:40+01:00
- Exchange: specification/plan/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for plan build-release-lifecycle round 7

Both cross-document findings are resolved. The umbrella explicitly identifies the two earlier statements that item 5 replaces, and item 6 now installs the argument check and preserves supported arguments. The supplied requirement and topic draft excerpts match Q06 and Q10. The plan's runtime file note distinguishes temporary capture directories from the published handoff retained for eligible, confirmed cleanup. The implementation steps and all ten dated decisions are unchanged.

### Question verdicts for plan build-release-lifecycle round 7

The ten confirmed choices remain consistent. I agree with all of them. The options address distinct tradeoffs. There is no missing question and no undecided plan answer.

- Q01 A. Restoration is available before release writes, with public release entry deferred until post exists.
- Q02 A. The exact template path closes the inventory without moving the template.
- Q03 B. Recording starts with the launcher, grows with the commands and stays current through the final native checks.
- Q04 A. An untrusted pin stops gcliff before provisioning or fetching.
- Q05 A. Bounded waiting accommodates work in another worktree while keeping contention visible.
- Q06 A. The check precedes forwarding and protects the supported argument list. The setup criterion now applies that same rule.
- Q07 A. A scripted console proves that recovery can run from the interrupted prompt.
- Q08 A. Temporary signing keys and agents isolate signing and passphrase scenarios.
- Q09 A. Command-entry tests verify ordering and the native scenarios cover the actual console and launchers.
- Q10 A. The longer encoded form sets a consistent limit for accepted arguments and effective titles on every route.

### Convergence evidence for plan build-release-lifecycle round 7

Covered wording:

The reviewed formulation includes the full fourteen-step plan, its runtime file note, the ten confirmed answers, the umbrella's “Engine and launchers” replacement rules and item 6 criterion, and the related requirement and topic draft excerpts supplied in this request.

Convergence rationale:

The amended text tells setup authors which arguments to preserve and which files to remove on exit. The published handoff remains available to the lifecycle. The earlier conflict is resolved without changing the user decisions, implementation sequence or validation obligations. No further automated revision is needed for this formulation.

### Writer instructions for plan build-release-lifecycle round 7

Keep the confirmed decisions and the explicit precedence of the item 5 rules. Optional wording polish in abbreviated descriptions of Q10 is “the longer of the two encoded forms exceeds 7000 UTF-16 code units”. The remaining human choice is whether to authorize consolidation.

### Final reviewer decision for plan build-release-lifecycle round 7

Decision: convergence-recommended. This recommendation is advisory; consolidation is not confirmed and remains at the durable human gate.

<!-- review-entry-id: answer-round-7 -->

## Round 7 by human - human-confirmation

- Recorded: 2026-12-22T13:00:19+01:00
- Exchange: specification/plan/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: human-confirmation

Human choice: Consolidate
Outcome: continue-owning-workflow

<!-- review-entry-id: human-confirmation-round-7 -->
