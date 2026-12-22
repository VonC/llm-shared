# v0.14.0 build-release-lifecycle implementation tracking and validation

No, it is not implemented.

This document tracks the fourteen steps that add the guarded release, its
recovery and the next snapshot to the release engine.

> Initial-skeleton note: this first version was written by the `write-plans`
> skill, before any implementation check. It fills `Goal for Step N` and
> `Step N improvement expectations`, opens every analysis with "Not started.",
> and fills every other per-step section with the literal placeholder that an
> implementation check later replaces.
>
> Markdown lint note: never leave a space immediately inside an inline code span
> (MD038); write a needed space as the token `[space]`, as in `` `[space]${x}` ``.
> The empty placeholder ends in `)_.` so the line is not pure italic text (MD036).

---

## File-based IO cost clarification for v0.14.0 build-release-lifecycle (implementation)

All implementation work must respect the IO classification established in
[the plan](plan.v0.14.0.build-release-lifecycle.md#file-based-io-cost-clarification-for-v0140-build-release-lifecycle).
The key constraints carried forward from the plan are:

- Inputs of items 2 and 4 are read twice, once per planning pass; each pass
  takes one status listing per repository.
- The artifact home is listed at its top level only.
- Every owned file has one atomic write, after its evidence.
- An ordinary build writes one handoff file and nothing else.
- One tooling fetch at most per invocation; no push on any path.

---

## Complexity Bound Clarification for v0.14.0 build-release-lifecycle (implementation)

The scaling target for all v0.14.0 build-release-lifecycle code paths is:

- **O(p) per phase** over the owned paths, with no pairwise comparison.
- **O(s)** over one status listing, each exemption pattern compiled once.
- **O(e)** over the artifact home's top-level entries, joined by transaction id.

Every implemented step should be reviewed against this bound in its
Performance check section.

---

## Step 1. Bootstrap isolation and the bound executable inputs

### Analysis of Step 1 implementation state

Not started. Step 1 is not implemented because `bootstrap.py` still puts the
whole tooling root at the front of Python's import path, and no inventory of the
executable inputs exists.

### Goal for Step 1

The bootstrap resolves only the `tools` package from the tooling root, binds the
two shared review modules from their exact files, and one closed inventory names
every executable input, proven complete by a test.

### Step 1 improvement expectations

- No file at the tooling root can shadow a standard module.
- Both review modules are bound before any of their code runs.
- The inventory equals the measured import closure and data files.

### What was implemented for Step 1

_(empty — no check has taken place yet.)_.

### New types or classes introduced for Step 1

_(empty — no check has taken place yet.)_.

### Architecture check for Step 1

_(empty — no check has taken place yet.)_.

### Performance check for Step 1

_(empty — no check has taken place yet.)_.

### Unit test coverage check for Step 1

_(empty — no check has taken place yet.)_.

### Feature integrity for Step 1

_(empty — no check has taken place yet.)_.

---

## Step 2. Process, lock and shared transition foundations

### Analysis of Step 2 implementation state

Not started. Step 2 is not implemented because `retain` creates its own
capability, no ancestry lookup exists, and `_put_back` writes the original back
without comparing the current bytes.

### Goal for Step 2

The lock accepts a supplied capability and a confirmed removal, a repository
mutex and an ancestry lookup exist, and the shared transition restores from disk
without ever overwriting someone else's bytes.

### Step 2 improvement expectations

- No restoration path writes over bytes the engine did not write.
- The capability can be recorded before the lock is retained.
- Mutex and ancestry logic is tested through injected kernel seams.

### What was implemented for Step 2

_(empty — no check has taken place yet.)_.

### New types or classes introduced for Step 2

_(empty — no check has taken place yet.)_.

### Architecture check for Step 2

_(empty — no check has taken place yet.)_.

### Performance check for Step 2

_(empty — no check has taken place yet.)_.

### Unit test coverage check for Step 2

_(empty — no check has taken place yet.)_.

### Feature integrity for Step 2

_(empty — no check has taken place yet.)_.

---

## Step 3. Git write, query and fetch adapter

### Analysis of Step 3 implementation state

Not started. Step 3 is not implemented because `git.py` only observes: no object
writing, ref update, index update, signing query or fetch exists.

### Goal for Step 3

One adapter holds every Git write the lifecycle needs, each bound to an expected
previous value, with the read-only identity and signing queries and the tag-only
tooling fetch, and a simulation serves all of them without a process.

### Step 3 improvement expectations

- Every ref and index write is conditional on an expected value.
- A stop while `index.lock` exists leaves it in place and reported, with
  unrelated staged entries intact.
- Index writes run no hook; ref writes run `reference-transaction` only.
- The only remote operation is `fetch_tags`.
- The simulation covers objects, refs, index, status, remote tags and failures.

### What was implemented for Step 3

_(empty — no check has taken place yet.)_.

### New types or classes introduced for Step 3

_(empty — no check has taken place yet.)_.

### Architecture check for Step 3

_(empty — no check has taken place yet.)_.

### Performance check for Step 3

_(empty — no check has taken place yet.)_.

### Unit test coverage check for Step 3

_(empty — no check has taken place yet.)_.

### Feature integrity for Step 3

_(empty — no check has taken place yet.)_.

---

## Step 4. Tooling identity, minimum version and lifecycle request fields

### Analysis of Step 4 implementation state

Not started. Step 4 is not implemented because `_minimum` in `configuration.py`
rejects every declared minimum, and neither a fingerprint nor the new options
exist.

### Goal for Step 4

The engine fingerprints the tooling that runs it, compares the declared minimum
with the tooling's highest eligible release, fetches tags at most once when a
command would stop, and carries the new options to the context.

### Step 4 improvement expectations

- One fetch attempt at most per invocation, and none for a warning command.
- Project tags never change when the common directory is shared.
- Below the minimum no domain declaration is trusted.

### What was implemented for Step 4

_(empty — no check has taken place yet.)_.

### New types or classes introduced for Step 4

_(empty — no check has taken place yet.)_.

### Architecture check for Step 4

_(empty — no check has taken place yet.)_.

### Performance check for Step 4

_(empty — no check has taken place yet.)_.

### Unit test coverage check for Step 4

_(empty — no check has taken place yet.)_.

### Feature integrity for Step 4

_(empty — no check has taken place yet.)_.

---

## Step 5. Build words, build owner and the handoff file

### Analysis of Step 5 implementation state

Not started. Step 5 is not implemented because no module reads the legacy build
words, recognizes a build owner or writes a handoff file.

### Goal for Step 5

`pre`'s words are classified without a parser error on build arguments, the
build-scoped owner is recognized from the process ancestry, and the handoff file
is encoded, published and decoded exactly.

### Step 5 improvement expectations

- No build argument is lost, reordered or read as an engine option.
- Handoff values reach the build unchanged in both expansion modes.
- An oversized value or an unsupported character is refused before any write.
- A prompt is never accepted as a build owner.

### What was implemented for Step 5

_(empty — no check has taken place yet.)_.

### New types or classes introduced for Step 5

_(empty — no check has taken place yet.)_.

### Architecture check for Step 5

_(empty — no check has taken place yet.)_.

### Performance check for Step 5

_(empty — no check has taken place yet.)_.

### Unit test coverage check for Step 5

_(empty — no check has taken place yet.)_.

### Feature integrity for Step 5

_(empty — no check has taken place yet.)_.

---

## Step 6. Transaction record, intents, pending rules and writer admission

### Analysis of Step 6 implementation state

Not started. Step 6 is not implemented because no transaction record or pending
scan exists, and the standalone writers know nothing of a release.

### Goal for Step 6

A durable, strictly decoded record holds a transaction's baseline, plan, states,
intents and capability, one scan decides what is pending or finished, and the
four standalone writers consult it on admission.

### Step 6 improvement expectations

- Each announced step has its state on disk first.
- An unverifiable record blocks and is named.
- Finished evidence blocks no standalone writer.

### What was implemented for Step 6

_(empty — no check has taken place yet.)_.

### New types or classes introduced for Step 6

_(empty — no check has taken place yet.)_.

### Architecture check for Step 6

_(empty — no check has taken place yet.)_.

### Performance check for Step 6

_(empty — no check has taken place yet.)_.

### Unit test coverage check for Step 6

_(empty — no check has taken place yet.)_.

### Feature integrity for Step 6

_(empty — no check has taken place yet.)_.

---

## Step 7. Checked restoration and the recover command

### Analysis of Step 7 implementation state

Not started. Step 7 is not implemented because no code restores a tag, a branch,
index entries and files together, and `recover` is not a command.

### Goal for Step 7

One restoration, built from the record and the evidence on disk, returns every
owned element to its baseline or stops with the exact conflict, and `recover`
runs it under the ownership rules.

### Step 7 improvement expectations

- A conflict found in the first pass changes nothing.
- A late conflict stops later writes and records what is back.
- A leftover `index.lock` is preserved and reported with its remedy, status 3,
  and a retry after its removal restores fully.
- `recover` acts only on an owner proved dead or a state that needs no owner.

### What was implemented for Step 7

_(empty — no check has taken place yet.)_.

### New types or classes introduced for Step 7

_(empty — no check has taken place yet.)_.

### Architecture check for Step 7

_(empty — no check has taken place yet.)_.

### Performance check for Step 7

_(empty — no check has taken place yet.)_.

### Unit test coverage check for Step 7

_(empty — no check has taken place yet.)_.

### Feature integrity for Step 7

_(empty — no check has taken place yet.)_.

---

## Step 8. Release preflight

### Analysis of Step 8 implementation state

Not started. Step 8 is not implemented because no code combines the Git,
version, changelog, dirty, tooling and signing checks of a release.

### Goal for Step 8

The eleven release checks run in the design's order without a project write,
with the refusals that need no tag before the single fetch attempt, and end in
one plan the locked replan rebuilds.

### Step 8 improvement expectations

- No refusal writes in the project.
- The cheap refusals always come before the fetch.
- Both annotations are classified before any write.

### What was implemented for Step 8

_(empty — no check has taken place yet.)_.

### New types or classes introduced for Step 8

_(empty — no check has taken place yet.)_.

### Architecture check for Step 8

_(empty — no check has taken place yet.)_.

### Performance check for Step 8

_(empty — no check has taken place yet.)_.

### Unit test coverage check for Step 8

_(empty — no check has taken place yet.)_.

### Feature integrity for Step 8

_(empty — no check has taken place yet.)_.

---

## Step 9. Release commit, tag and lock retention

### Analysis of Step 9 implementation state

Not started. Step 9 is not implemented because no code writes a release commit
or tag; `set_versions` and `apply_release_changelog` have no lifecycle caller.

### Goal for Step 9

Under the lock, the release writes its versions and changelog, commits exactly
the planned bytes, creates the unvalidated tag and retains the lock, restoring
at once when any write fails.

### Step 9 improvement expectations

- Every visible write has its intent on disk first.
- The commit's tree differs from its parent at the owned paths only.
- A failed preparation restores in the same process, after retention too, by
  regaining the lock with the recorded capability.

### What was implemented for Step 9

_(empty — no check has taken place yet.)_.

### New types or classes introduced for Step 9

_(empty — no check has taken place yet.)_.

### Architecture check for Step 9

_(empty — no check has taken place yet.)_.

### Performance check for Step 9

_(empty — no check has taken place yet.)_.

### Unit test coverage check for Step 9

_(empty — no check has taken place yet.)_.

### Feature integrity for Step 9

_(empty — no check has taken place yet.)_.

---

## Step 10. The pre command and its launcher handoff

### Analysis of Step 10 implementation state

Not started. Step 10 is not implemented because `pre` is not a command, and
`bin/release_workflow.bat` keeps nothing from the engine's stdout.

### Goal for Step 10

`pre` runs an ordinary build from the consuming build, publishes its handoff,
and the launcher applies that handoff in its caller's scope or stops the build;
the release path is complete and tested but stays refused to callers until Step
11 can receive its gate result.

### Step 10 improvement expectations

- The gate never starts with missing or stale variables.
- An ordinary build creates no transaction.
- No caller can start a release before `post` exists.
- A stale caller variable or a truncated handoff never passes the completion
  check.
- The argument check and the path channel fail closed: only one complete, valid
  result goes on, counted in physical lines and checked by its full file name.
- The engine's status survives the handoff.

### What was implemented for Step 10

_(empty — no check has taken place yet.)_.

### New types or classes introduced for Step 10

_(empty — no check has taken place yet.)_.

### Architecture check for Step 10

_(empty — no check has taken place yet.)_.

### Performance check for Step 10

_(empty — no check has taken place yet.)_.

### Unit test coverage check for Step 10

_(empty — no check has taken place yet.)_.

### Feature integrity for Step 10

_(empty — no check has taken place yet.)_.

---

## Step 11. Gate result, finalization and the post command

### Analysis of Step 11 implementation state

Not started. Step 11 is not implemented because `post` is not a command and
nothing can append `[valid]` to a release tag.

### Goal for Step 11

`post` accepts one first gate result from the build that ran the gate, validates
an intact release by compare-and-swap, restores a red one, and maps every
ordinary build status.

### Step 11 improvement expectations

- `[valid]` is written only by compare-and-swap on the owned object.
- A red gate always runs the checked restoration.
- The launcher and the engine map ordinary statuses alike.
- The id a release issues is accepted unchanged by the retry command.
- A retry from a fresh shell is never read as an ordinary build, and no launcher
  rule masks its status.
- The release gate is observed to run last-failed tests at most.

### What was implemented for Step 11

_(empty — no check has taken place yet.)_.

### New types or classes introduced for Step 11

_(empty — no check has taken place yet.)_.

### Architecture check for Step 11

_(empty — no check has taken place yet.)_.

### Performance check for Step 11

_(empty — no check has taken place yet.)_.

### Unit test coverage check for Step 11

_(empty — no check has taken place yet.)_.

### Feature integrity for Step 11

_(empty — no check has taken place yet.)_.

---

## Step 12. Next snapshot transition

### Analysis of Step 12 implementation state

Not started. Step 12 is not implemented because `snapshot` is not a command, and
`pre` refuses `snap` as unavailable.

### Goal for Step 12

`snapshot`, and `pre` for `snap`, move the project to its next snapshot in one
owned commit without touching a tag, with the replaced title and notes validated
before anything is fetched or written.

### Step 12 improvement expectations

- The base comes from item 2's selector, never from a describe string.
- Nothing typed is trimmed.
- An oversized title is refused before the commit, whether typed or kept.
- The snapshot shares the release's commit and restoration code.

### What was implemented for Step 12

_(empty — no check has taken place yet.)_.

### New types or classes introduced for Step 12

_(empty — no check has taken place yet.)_.

### Architecture check for Step 12

_(empty — no check has taken place yet.)_.

### Performance check for Step 12

_(empty — no check has taken place yet.)_.

### Unit test coverage check for Step 12

_(empty — no check has taken place yet.)_.

### Feature integrity for Step 12

_(empty — no check has taken place yet.)_.

---

## Step 13. Status, inventory and confirmed cleanup

### Analysis of Step 13 implementation state

Not started. Step 13 is not implemented because `status` and `cleanup` are not
commands, and nothing lists the files a release leaves.

### Goal for Step 13

`status` answers for one invocation without ever hiding uncertainty, and
`cleanup` deletes only files that were shown, belong to a finished transaction
and have not changed.

### Step 13 improvement expectations

- Nothing is deleted without a yes or a live listing's acceptance.
- The record is deleted last.
- Files of a pending transaction are never listed.

### What was implemented for Step 13

_(empty — no check has taken place yet.)_.

### New types or classes introduced for Step 13

_(empty — no check has taken place yet.)_.

### Architecture check for Step 13

_(empty — no check has taken place yet.)_.

### Performance check for Step 13

_(empty — no check has taken place yet.)_.

### Unit test coverage check for Step 13

_(empty — no check has taken place yet.)_.

### Feature integrity for Step 13

_(empty — no check has taken place yet.)_.

---

## Step 14. Aliases, reference pages, native checks and integrated acceptance

### Analysis of Step 14 implementation state

Not started. Step 14 is not implemented because no alias, reference page or
end-to-end lifecycle test exists.

### Goal for Step 14

The seven aliases reach the engine through the shared launcher, the reference
page documents the contract, every acceptance row the engine can answer passes
through `cli.main`, and the console, launcher and missing-engine rows pass as
named native checks on the final sources.

### Step 14 improvement expectations

- Every engine row passes through `cli.main`; every other row names its passing
  native check.
- Interruption, signing and batch parsing are proved on real processes.
- The alias calls `build.bat` only for one physical line naming a valid root.
- Existing commands, aliases and llm-shared's own build are unchanged.

### What was implemented for Step 14

_(empty — no check has taken place yet.)_.

### New types or classes introduced for Step 14

_(empty — no check has taken place yet.)_.

### Architecture check for Step 14

_(empty — no check has taken place yet.)_.

### Performance check for Step 14

_(empty — no check has taken place yet.)_.

### Unit test coverage check for Step 14

_(empty — no check has taken place yet.)_.

### Feature integrity for Step 14

_(empty — no check has taken place yet.)_.
