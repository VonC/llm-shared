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

Yes. Step 1 has been fully implemented.

The bootstrap registers only the `tools` package from its exact file, binds the
two shared review modules before the engine is imported and no longer touches
the import path. The inventory names every executable input, and one test case
per file checks it against the sources. Code review round 1 found three ways a
new dependency could escape that check and a quadratic directory filter; each
is repaired with its own cases (see "Code review round 1 repairs" below).

### Goal for Step 1

The bootstrap resolves only the `tools` package from the tooling root, binds the
two shared review modules from their exact files, and one closed inventory names
every executable input, proven complete by a test.

### Step 1 improvement expectations

- No file at the tooling root can shadow a standard module.
- Both review modules are bound before any of their code runs.
- The inventory equals the measured import closure and data files.

### What was implemented for Step 1

- **Bootstrap**: `register_tools` loads `tools/__init__.py` by exact path, which
  leaves `tools` as the only search location of its submodules. `load_engine`
  then binds the review modules, except for the download worker, and imports the
  engine module of the entry kind. The insertion of the root in `sys.path` is
  gone; `rg -n 'sys.path.insert' tools/release_workflow` finds nothing. `_load`
  serves both the private helpers and the package.
- **Binding**: `bind_review_modules` checks that both sources exist, loads
  `review_exchange_models` then `review_artifact_configuration` from their exact
  files, registers them on the `tools` package and checks each origin. A missing
  source gives status 2 and names the file, 69 for `gcliff`, before either
  module runs and without a fallback to bytecode.
- **Inventory**: `inventory` lists the engine's package with its data files, and
  the six fixed files outside it. A folder that cannot be listed is an error,
  and a linked folder is listed by its own name, since the walk does not enter
  it. `alternatives` names the package folders and extension modules Python
  would load before either review source.
- **Closure checks**: each Python input is one case. Its `tools` imports stay in
  the inventory. Every other way to load a module or locate a file is declared
  use by use, with its whole expression: loaders, `__file__`, the paths derived
  from it, the tooling root and the `tools` package object. The checks found one
  reference beyond the files named in the plan: `review_exchange_models.py`
  locates `.review-exchange.ini` from its own path. It is declared, since the
  engine takes only the error class and the artifact-home reader, and neither
  opens that file. The names `tools/__init__.py` re-exports on demand have their
  own list of allowed imports.
- **Code review round 1 repairs**: a loader under another name, a lazy attribute
  of the `tools` package and a second read derived from a declared path are now
  refused, each seeded in a copy of a real input; so are a loader or the package
  named in a string, a wildcard import, a path under another name, a read below
  the tooling root and a declared read changed in place. The inventory looks
  linked folders up in a set, with regular and linked siblings in its case.
- **Limit of the closure checks**: they follow names, not values. A path passed
  to a function under another parameter name is seen where it is handed over,
  not where it is read.
- **Files beyond the plan's list**: `memory_imports.py` lets Python's import
  system read the in-memory scratch files, without which the shadow tests would
  pass for lack of a shadow; `conftest.py` restores the `tools` registration in
  `bootstrap_state`. `test_changelog_history_acceptance_tdd.py` was already
  close to the CPU limit, at the same cost before and after this step, and
  stopped the gate on a busy machine: its cases now start from authored states,
  which new cases hold byte for byte to a real revision and a real move.
- **CPU cost of whole changelog commands**: the same limit stopped a later gate
  in cases this step does not touch, so their shared cost is lower. In
  `changelog/text.py` the fence tracker skips a line without three backticks or
  tildes, which no fence can open on. The simulated file system
  (`tests/memory_filesystem.py`, `tests/scenario_storage.py`) answers the common
  path probes directly, and two cases in `tests/unit/test_scenario_storage.py`
  hold those answers to the native route.
- **Transcript correction**: one file name in the round 3 answer of
  `review.plan.v0.14.0.build-release-lifecycle.md` is now a code span, as the
  user authorized, because the Markdown check read `<id>` as HTML.
- **Validation evidence**: the shipped launchers ran with a temporary
  `argparse.py` at the root of this checkout, which never executed. The native
  record was refreshed at milestone `final`: 16 checks of 16 passed.
- **Line counts** for `bootstrap.py` and `executable_inputs.py` are 310 and 128.
  The longest staged Python file is `tests/scenario_storage.py` at 416 lines.
  All staged Python files remain below the 650-line ceiling.

### New types or classes introduced for Step 1

- `ExecutableInputs`: the root and the relative paths of one checkout's
  executable inputs; Step 4 fingerprints them.
- `InputsModule`: the bootstrap's typed view of the binding helper.
- `memory_imports`, `sourceless` and `import_state`: test support for the import
  system and for restoring what a bootstrap run registers.

### Architecture check for Step 1

- **Bootstrap boundary**: `executable_inputs.py` imports the standard library
  only, so the bootstrap loads it by exact path before `tools` is trusted.
- **Boundary direction** stays intact. The lazy imports in `artifacts.py`
  return the bound modules. The changelog optimization stays within the text
  parser and adds no dependency.
- **Two exact loaders**: the bootstrap needs one before any other module exists,
  and the binding needs one that never considers bytecode without a source.

No, there is nothing that needs to be addressed.

### Performance check for Step 1

- **Inventory**: O(n) in the entries of the engine's package. Linked folders are
  looked up in a set, so no directory is filtered in quadratic time.
- **Binding and alternatives**: a constant number of file checks and two module
  loads per run.
- **Test budget**: the simulated tooling holds short sources that hand over the
  loaded review modules, which removed about 35 ms per simulated run.

No, there is no performance issue that needs to be addressed.

### Unit test coverage check for Step 1

- **`executable_inputs.py`**: every function and branch is exercised by
  `test_executable_inputs/`: missing and failing sources, a module that replaces
  itself, a linked folder, an unlisted folder, and each kind of alternative.
- **`bootstrap.py`**: the new functions are exercised by
  `test_bootstrap_isolation_tdd.py` for a release, `gcliff` and the worker, with
  a missing and a failing package file; the refused load specification keeps its
  case in `test_bootstrap_tdd.py`.
- **Fence tracking** in `changelog/text.py` is exercised by
  `test_changelog_text_tdd.py` and `test_changelog_text_pbt.py` with plain
  lines, both fence characters and matching and mismatched closers.
- **Scenario probes** in `tests/memory_filesystem.py` and
  `tests/scenario_storage.py` are compared with the stat route in
  `tests/unit/test_scenario_storage.py`, including a replaced `Path.stat`.
- **Scope of the evidence** comes from `pyproject.toml`. The writer reports
  100% line coverage for the measured `tools` sources in the whole-suite speed
  run. Static review found references for the helpers outside that scope in
  fixtures, launcher simulations, the native catalog and collected tests.

No, there is no unit-tested class below 100% that needs completing for Step 1.
No top-level symbol outside the measured scope appears unreferenced.

### Feature integrity for Step 1

- **Existing commands**: every entry kind keeps its module, arguments and
  statuses; the existing bootstrap, launcher, artifact and download worker cases
  pass unchanged.
- **Diagnostics**: a missing review source is a new readiness failure, with the
  existing message and remedy.
- **Intentional change**: a module placed at the tooling root no longer loads.

No existing feature or reporting capability appears impaired.

---

## Step 2. Process, lock and shared transition foundations

### Analysis of Step 2 implementation state

Yes. Step 2 has been fully implemented.

The second review confirmed all four fixes. Rollback checks the destination
used for the write, lock removal rejects a redirected record, restoration
rejects contradictory evidence, and the repository mutex enforces its wait
limit. Each fix has regression tests.

### Goal for Step 2

The lock accepts a supplied capability and a confirmed removal, a repository
mutex and an ancestry lookup exist, and the shared transition restores from disk
without ever overwriting someone else's bytes.

### Step 2 improvement expectations

- No restoration path writes over bytes the engine did not write.
- The capability can be recorded before the lock is retained.
- Mutex and ancestry logic is tested through injected kernel seams.

### What was implemented for Step 2

- **Lock retention**: `retain` takes `secret`, checked for its form before the
  record changes; without one it issues its own, as before. `lock_records.py`
  holds the form, `new_capability` and `capability`. A refusal never repeats the
  value.
- **Lock inspection and removal**: `inspect_lock` reports an absent, held,
  retained or unreadable record without the mutex. `remove_abandoned` accepts a
  retained record only. Under the transition mutex it compares the bytes with
  those shown, runs the caller's recheck, then deletes the record. The record
  must also be at the path shown and be a plain file of the artifact home: when a
  link replaced it, before or after the inspection, the link and its target stay.
- **Mutex**: `transition_mutex` takes `wait_ms`, one second by default, and
  raises `MutexBusyError`, an `OSError`, when the wait times out.
  `repository_mutex` names its mutex from the common Git directory's file
  identity, tries once without waiting, then prints one stderr line and waits
  for the supplied interval, which defaults to 60 seconds. An interval outside 0
  to 60,000 milliseconds raises `ValueError` before Windows is called.
- **Ancestry**: `ancestors` returns the chain nearest first, each process read
  through one handle. A parent younger than its child ends the chain, and so
  does a process whose identity cannot be read. An unreadable executable or
  command line is `None`.
- **Rollback of a failed transition**: `put_back` compares each file just before
  writing. A file with other content keeps it and is reported unrestored with
  its retained copy, status 3. A deleted file comes back only while its path is
  still absent, and a file already back is not written again. The rollback works
  on the destination each write used and checks it first. A path that leads
  elsewhere since is left alone and reported unrestored, status 3, even when the
  other place holds the same bytes.
- **Rebuilt restoration**: `plan_restoration` checks each file's evidence
  against the expected digests, then the file itself. One conflict leaves the
  plan without any step. `restore_file` compares the file and its retained copy
  again before the write. Steps run in the reverse of the write order.
- **Destination and evidence of a rebuilt restoration**: `ExpectedFile.physical`
  gives the place the engine wrote to, relative to the project root. The plan and
  each step refuse a path that leads anywhere else. The transaction record of
  Step 6 therefore has to keep that place for each owned file. A file is taken as
  created by the engine only when its single manifest row says so without a digest
  or a copy; two rows for one path are a conflict.
- **Leftover check**: `check_leftover` takes `finished`. Evidence of those
  transactions stays in place without stopping a writer; pending, unknown,
  interrupted and unreadable evidence still stops it.
- **In-process restore handle**: `RestoreHandle.restore`, used after a completed
  transition, still restores without comparing. The design's foundation table
  gives it no change, and an existing case goes back past a later transition of
  the same transaction with it. The class says so and names
  `managed_restoration` for a restoration that must respect other edits; the
  release lifecycle restores through that module.
- **Signature beyond the plan**: `plan_restoration` takes the project as well,
  since an evidence entry does not hold it. Intent states and the domains a
  record marks started stay with Step 7, which chooses the files to pass.
- **Cases that changed with the rule**: the read-back cases of
  `test_managed_transition_tdd.py` and the altered-source case of
  `test_version_restoration_tdd.py` expected the rollback to overwrite altered
  files. They now expect status 3 and the altered content kept, as the design
  announces for items 2 and 4.
- **Files beyond the plan's list**: `test_lock_records_tdd.py`,
  `test_managed_transition_tdd.py` and `test_version_restoration_tdd.py`.
- **Validation evidence**: the native record was refreshed at milestone `final`,
  16 checks of 16 passed. `ghog day --whole-suite` and
  `ghog day --full=speed --whole-suite` ended with exit 0, 100% coverage, no
  outlier and no exclusion, after the repairs of the first review round. An
  earlier run stopped on two CPU overruns in tests this step does not touch; both
  files then passed on their own.
- **Line counts**: `managed_transition.py` has 550 lines, its split point, so the
  next addition to it moves `check_leftover` out first. The other changed or new
  modules have between 65 and 472. All stay below the 650-line ceiling.

### New types or classes introduced for Step 2

- `LockState` and `LockView`: what an inspection found; the view's text leaves
  out the record's bytes, which hold the capability.
- `MutexBusyError`: contention, as opposed to an unusable mutex.
- `Ancestor`, `ProcessEntry`, `ProcessTable` and `NativeTable`: one process, its
  recorded parent, the table a chain is read from and the Windows one.
- `ExpectedFile`, `RestorationStep`, `RestorationPlan`, `FileConflict` and
  `RestorationConflictError`: the inputs, result and refusals of the rebuilt
  restoration.
- `FileState` and `RestorationPorts`: how a file compares, and the three managed
  writes a restoration needs.

### Architecture check for Step 2

- **Windows calls** stay in `windows_process.py` and `process_ancestry.py`,
  behind one function each that tests replace. `repository_mutex.py` calls no
  Windows function itself.
- **Dependency direction**: `managed_transition.py` imports
  `managed_restoration.py`, which knows neither transitions nor release records.
  Its writes come through `RestorationPorts`, which `TransitionPorts` satisfies.
- **Lock record**: `_LockFile` holds the path, mutex and strict reading that
  the lock and the removal share, and the inspection reuses the same decoder.

No, there is nothing that needs to be addressed.

### Performance check for Step 2

- **Restoration**: O(n) in the expected files plus the evidence entries. Domains
  and paths are looked up in dictionaries, and the plan reads each file and each
  copy once. Each step reads its own file and copy once more.
- **Ancestry**: one read per ancestor, with visited ids in a set.
- **Rollback**: one more read per written file, only after a failure.
- **Contention**: a caller waits one minute at most for the repository mutex,
  since a longer or negative interval is refused.

No, there is nothing that needs to be addressed.

### Unit test coverage check for Step 2

- **`process_ancestry.py`**: `test_process_ancestry/` covers the order, each end
  of the chain and each refused query through fake Windows functions. One case
  reads this process's own facts from Windows.
- **`repository_mutex.py`**: `test_repository_mutex/` covers the name, a free
  mutex, contention, the timeout, the refused intervals, an unusable mutex and a
  contention raised by the body.
- **`managed_restoration.py`**: `test_managed_restoration/` covers the four kinds
  of write, early and late conflicts, damaged copies, missing, contradictory and
  ambiguous evidence, a folder redirected before and after the plan, a folder
  that was a link all along, and a repeated run.
- **`operation_lock.py`, `lock_records.py` and `windows_process.py`**: the new
  functions are covered in their own test folders, with the existing cases
  unchanged. A lock replaced by a link is covered before and after the
  inspection.
- **`managed_transition.py` and `managed_evidence.py`**:
  `test_managed_transition/` covers the four kinds of changed file, a file
  appearing during the rollback, a redirected folder with and without identical
  files, the unchanged handle and each leftover owner.
- **Scope of the evidence**: `pyproject.toml` measures `tools`, and the speed run
  reports 100% line coverage for it. The step stages no Python file outside that
  scope except tests.

No unit-tested class of this step is below 100% line coverage.

### Feature integrity for Step 2

- **Existing commands**: successful `versions` and `changelog` runs, their
  messages and statuses are unchanged; their transition, acceptance and locking
  cases pass.
- **Intentional change**: a failed run that finds a file someone changed after
  its write now ends with status 3 and keeps that content, where it used to
  overwrite it and report status 1.
- **Limit of the comparison**. Restoration checks the destination and content
  before writing. A concurrent edit between the last check and replacement or
  removal can still race the write. Restoring a deleted file uses a create
  operation that refuses an occupied path.
- **Callers of the lock and the mutex**: the new arguments are optional, and the
  cache lock and provisioning still use the one-second default.

No existing feature is lost.

---

## Step 3. Git write, query and fetch adapter

### Analysis of Step 3 implementation state

Yes. Step 3 has been fully implemented.

Four adapters beside an unchanged `git.py` write objects, refs and index entries,
answer the read-only questions of the preflight and fetch tags. Each ref and
index write names the value it expects. A simulation answers the same methods
without a process for the later steps.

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

- **Objects**: `git_objects.py` writes a blob with its path, so clean filters
  apply; a tree on a private index; a commit signed only when the caller asks;
  and an unsigned tag whose body is sent byte for byte. A commit is recorded as
  UTF-8 whatever `i18n.commitEncoding` says.
- **Signing without a console**: OpenPGP goes through `signing_batch.sh`, which
  runs the program the user configured with its prompts turned off. SSH gets an
  askpass that fails. Another format, such as `x509`, is refused, since the
  design covers these two only.
- **Refs**: `git_refs.py` creates, moves and deletes by compare-and-swap, with
  the user's hooks active. `RefRefusedError` covers the two exit statuses by
  which `update-ref` refuses. Any other failure stays a `GitCommandError`: the ref
  may have changed, so Step 6 has to leave such a write possibly applied.
- **Tag fetch**: one explicit mapping with the plan's flags. A refused tag fails
  the attempt, but Git may already have added the other tags of the mapping.
- **Index**: `git_index.py` compares and changes the owned entries on a private
  copy while it holds `index.lock`, then renames the result over the index. An
  exception removes the lock this call created, recognized by its file identity,
  even when it comes while the lock is being set up. A lock found at the start
  is reported and kept.
- **File and directory collisions**: Git silently drops an entry `d/x` when `d` is
  added, and the reverse. The index update and the tree writer refuse both cases
  unless the same change removes the entry in the way.
- **Object format**: a removal carries a zero id of the repository's length, read
  from the listed entries or from the base id, so SHA-256 repositories work.
- **SSH key command**: `gpg.ssh.defaultKeyCommand` is split into words as Git does,
  without a shell. A key printed by a command or listing that fails is ignored.
- **Queries**: `git_queries.py` reads the status, HEAD, an operation in progress,
  index entries, identities, signing readiness, the tag-signing setting and the
  describe string. An unmerged path keeps its stage, so it never equals an
  expected entry.
- **Describe on a private index**: `git describe --dirty` was seen to rewrite the
  user's index and run `post-index-change`, even with `--no-optional-locks`. It
  therefore runs on a copy.
- **Signing readiness**: the signing programs are started through Git's own
  shell, so the program found is the one Git would use. An OpenPGP key must be
  listed as a present, valid signing key; its agent answers that listing.
- **Simulation**: `git_write_simulation.py` subclasses the adapters. Its index is
  a real file, so the production lock, comparison and rename run on it, and it
  keeps the release history of `repository_simulation.py` up to date.
- **Beyond the plan's list**: `git_calls.py` holds what the four adapters share.
  `GitRefs.under` lists a namespace, which Step 4 needs. `.gitattributes` keeps
  LF line endings in `signing_batch.sh`, which a shell needs. The test support
  gains `git_vector_support.py`, `test_git_calls/` and a fixture in `conftest.py`.
- **Executable inputs**: the closure test of Step 1 declares the wrapper and its
  use, as it does for the other data files of the engine.
- **Validation evidence**: `ghog day --full=speed --whole-suite` ended with exit
  0, 100% coverage, no outlier and no exclusion. The adapters were also run once
  against Git 2.56.1 in a temporary repository: filters, hooks, the index lock,
  refused refs, both fetch destinations, an SSH signature, and an SSH key whose
  passphrase nobody can type behaved as the tests declare. The native record of Step 14 still owes
  these checks on the final sources, a complete OpenPGP signature included.
- **Line counts**: the five modules have between 133 and 337 lines and the
  simulation 520, against estimates of 180 to 290 and 480. All stay below 550.

### New types or classes introduced for Step 3

- `GitObjects` and `RawTag`: the object writer and the parts of a stored tag.
- `GitRefs`, `RefRefusedError`, `NoUpstreamError` and `TagFetchError`: the ref
  writer and its three refusals.
- `IndexUpdate`, `IndexEntry`, `IndexChange`, `IndexConflict`,
  `IndexLockedError` and `IndexConflictError`: the index writer, its input and
  its refusals.
- `GitQueries`, `StatusRecord`, `Identity`, `Identities`, `SigningReadiness` and
  `IdentityMissingError`: the questions and their answers.
- `PrivateIndex`: one index file of our own, without hooks or split index.
- `WriteSimulation`, `WriteFacts` and the four simulated adapters, `VectorGit`,
  `GitCall` and `Reply`: test support.

### Architecture check for Step 3

- **One process boundary**: every call goes through `GitExecutionContext.run`.
  No new module imports `subprocess` at run time.
- **Dependency direction**: the adapters depend on `git.py`, `git_environment.py`
  and `git_calls.py`. They know no transaction, release or version rule; the
  caller decides what a conflict means.
- **Order of locks**: the repository mutex and the operation lock stay with the
  callers, as the plan says. The adapters take Git's index lock only.
- **Forbidden commands**: the plan's search finds no push, reset, clean, stash or
  checkout.

No, there is nothing that needs to be addressed.

### Performance check for Step 3

- **Calls**: a changed tree uses `read-tree`, one listing, one bulk
  `update-index` and `write-tree`. An index update uses metadata, one listing and
  one bulk update. Blob hashing costs one call per blob.
- **Parsing**: O(n) in the records of one listing, with dictionary lookups.
- **Index**: the file is copied once and written once per update.

No, there is nothing that needs to be addressed.

### Unit test coverage check for Step 3

- **`git_calls.py`**: `test_git_calls/` covers object ids, variables, prompts,
  the private index and settings.
- **`git_objects.py`**: `test_git_objects/` covers each vector and input, the
  signing modes, the wrapper's text and a failure of each command.
- **`git_refs.py`**: `test_git_refs/` covers each write and refusal, a hook, an
  interruption, reads, the upstream and the fetch.
- **`git_index.py`**: `test_git_index/` covers the replacement, conflicts, a Git
  failure, an interruption, a failed rename, both killed runs and the parsers.
- **`git_queries.py`**: `test_git_queries/` has one file for the queries and one
  for signing.
- **`git_write_simulation.py`**: `test_git_write_simulation/` checks it through
  the adapters' own methods.
- **Property test**: none was added. The parsers read closed record formats, and
  the cases list their boundaries.
- **Scope of the evidence**: `pyproject.toml` measures `tools`, and the speed run
  reports 100% line coverage for it. `signing_batch.sh` is outside that scope: a
  test checks its text, and real Git started it once.
- **Regressions of the first review**: collisions in both directions, failed lock
  setups, removals alone in both object formats, split and failed key commands,
  and the simulated refusals of missing objects each have their own case.

The second review found all five earlier findings covered. No measured class
is reported below 100% line coverage. The tests reference the wrapper and
exercise the support code. No unmeasured top-level symbol is unreferenced.

### Feature integrity for Step 3

- **Existing Git users**: `git.py` and `git_environment.py` are unchanged, and no
  existing module imports the new ones yet.
- **Existing simulation**: `repository_simulation.py` is unchanged.

No existing feature is lost.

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
