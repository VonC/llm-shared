# v0.14.0 build-release-lifecycle implementation tracking and validation

Yes, it is implemented.

This document tracks the fourteen steps that add the guarded release, its
recovery and the next snapshot to the release engine. All fourteen are
implemented.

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

Yes. Step 4 has been fully implemented.

Review round 3 closed the remaining fingerprint findings. The comparisons
now distinguish a second submodule move under the same index entry and a
change of link target even when both targets are missing or have equal
contents. The link tests use simulated targets on this Windows host.

### Goal for Step 4

The engine fingerprints the tooling that runs it, compares the declared minimum
with the tooling's highest eligible release, fetches tags at most once when a
command would stop, and carries the new options to the context.

### Step 4 improvement expectations

- One fetch attempt at most per invocation, and none for a warning command.
- Project tags never change when the common directory is shared.
- Below the minimum no domain declaration is trusted.

### What was implemented for Step 4

- **Minimum alone**: `configuration.read_declarations` reads the file once and
  checks that one key. The CLI and `gcliff` compare it, then
  `load_configuration` validates that same reading, so a file changed in between
  is not used. The loader reports the minimum and no longer refuses it.
- **A minimum raised during a run**: `read_domain` refuses a minimum higher than
  the one this run compared, since nobody compared the new one.
- **Version of the tooling**: the highest validated release its HEAD reaches. A
  refused history, or no such release, is an unknown version with its reason.
- **Comparison**: a refusal names the project file, both versions, the fetch
  result and how to update the tooling.
- **Fetch**: `MinimumCheck.fetch_once` runs the caller's refusals, then one
  attempt under the repository mutex. A failed attempt stops the command even
  when the tags it added would suffice.
- **Shared common directory**: `PrivateTags` fetches into a namespace named after
  this process. The tags are checked against their recorded ids at each
  comparison and deleted by compare-and-swap. Other runs' namespaces are named
  as running, ended or undetermined, and never read or deleted. Every tag name
  Git accepts is listed and deleted, a no-break space or a line separator
  included.
- **Fingerprint**: HEAD, tracked and staged differences, untracked and ignored
  executable inputs, and alternatives of the review modules. The description is
  captured once: `recapture` reads the rest again and keeps it.
- **Submodules and links**: a differing submodule is kept by Git's flags for it, its
  own checked-out commit and its own differing files, read the same way. A link is
  kept by its target. Git reports the same status after a second change of either.
- **Self-release comparison**: each differing regular file keeps the blob Git would
  store for it beside its raw digest. `differences(..., self_release=True)` compares
  the blobs, so another line ending is no change there. It leaves HEAD to the
  caller, which checks the release commit.
- **Policy**: an untracked input always refuses. A consumer needs the option or
  an answer for a tracked difference. A self-release refuses any changed input,
  a deleted or renamed one included.
- **Command classes**: `version`, `versions list`, `check` and `range`, and
  `fixes dry-run` warn; the four writers stop. `version` and `versions range`
  need no declaration, so they still answer below the minimum. The other three
  readers warn, then end with status 2, because they need one.
- **Options and identifiers**: seven new options, refused before any read with the
  commands that take them. The four identifier forms live in `invocation.py`.
- **`gcliff`**: status 2 below the minimum or with an unknown version, before any
  provisioning and without a fetch. Other failures keep status 69.
- **Not wired yet**: only the comparison runs in a shipped command. The writers
  stop without a fetch until Step 6, as the plan says.
- **Change from the plan's text**: the version comes from `tags.select_range` at
  HEAD instead of `tags.release_history`. It is that function's first selection,
  so an old ambiguous release below a validated one does not make the version
  unknown.
- **Beyond the plan's list**: `lifecycle/minimum_class.py` keeps the dispatcher's
  imports small. `git.py` lists the tags of any namespace, and `git_refs.py`
  deletes several refs in one transaction. `git_queries.py` gives the blob ids of
  files without storing them, and the submodule field of a status record with the
  queries of its checkout. `executable_inputs.py` tests one path.
  `versions.py` and `changelog/inputs.py` follow the new configuration rules.
  `minimum_support.py`, the two simulations and the tests of these modules
  changed with them, and the closure test declares the new use of the tooling
  root.
- **Validation evidence**: `ghog day --full=speed --whole-suite` ended with exit 0,
  100% coverage, no outlier and no exclusion. The native record was made again at
  milestone `final`. The namespace listing, the batch deletion, unusual tag names,
  the self-release comparison and a submodule moved twice were run against Git 2.56.1 in temporary SHA-1
  and SHA-256 repositories.
- **Timing of two other tests**: `test_frozen_inputs_root_only` of item 4 went over
  its CPU limit of 0.1 s in several runs, at 0.109 s to 0.266 s, and
  `test_empty_collected_module_is_validated` in one. Another project's checks ran
  on the machine during at least part of that time. Each passes on a quieter
  machine. This step adds no file read or Git call to the first and does not touch
  the second.
- **Line counts**: `tooling_minimum.py` has 311 lines and `tooling.py` 237,
  against estimates of 380 and 330.

### New types or classes introduced for Step 4

- `MinimumClass`: what a command does below the minimum.
- `Declarations`: one reading of `.release.ini`, its minimum checked.
- `UntrustedConfigurationError`: the declarations cannot be used, status 2.
- `ToolingVersion`, `FetchAttempt` and `MinimumVerdict`: what was read, tried and
  concluded.
- `MinimumCheck` and `MinimumPorts`: one invocation's minimum and its boundaries.
- `PrivateTags`: the tags fetched for a shared common directory.
- `ToolingFingerprint`, `TrackedDifference`, `SubmoduleState` and
  `ToolingRefusedError`: the state of the tooling and the refusal of a modified one.
- `MinimumWorld`: test support, a project with its tooling and remote tags.

### Architecture check for Step 4

- **Boundaries**: refs, mutex and process identity reach `MinimumCheck` through
  `MinimumPorts`. Every Git call still goes through `GitExecutionContext.run`.
- **Dependency direction**: `lifecycle` depends on the adapters, `tags`, `paths`
  and `configuration`. The dispatcher imports `minimum_class` only, and
  `invocation.py` loads the comparison when a project declares a minimum.
- **Decisions stay with the caller**: `MinimumCheck` returns a verdict, and the
  command's class decides. A busy mutex reaches the caller as its own error.
- **Size**: `git.py` has 562 lines, above the 550 the plan aims for and below the
  650 limit. It had 556 before this step.

No, there is nothing that needs to be done at this stage. The next step that adds
to `git.py` should first move its tag parser to a module of its own.

### Performance check for Step 4

- **No declared minimum**: `.release.ini` is read once, as before this step, with
  no Git call.
- **Comparison**: one graph listing and one tag listing per read, O(n) in commits
  and tags, with set and dictionary lookups.
- **Fingerprint**: one status, one index listing and one hash of the differing files.
  Only differing files and
  untracked inputs are hashed. Paths are sorted for display, O(p log p) in the
  few that differ.
- **Private tags**: one transaction deletes them all. Only a refusal falls back to
  one call per tag.
- **Submodules**: a differing one costs its own commit, status and hash calls. An
  unchanged one costs none.
- **Second observation**: `recapture` runs no `describe`.

No, there is nothing that needs to be done at this stage.

### Unit test coverage check for Step 4

- **`lifecycle/tooling_minimum.py`**: `test_lifecycle_tooling_minimum/` has one file
  for a separate Git directory and one for a shared one.
- **`lifecycle/tooling.py`**: `test_lifecycle_tooling/` covers each difference and
  each branch of the policy.
- **`configuration.py`, `invocation.py`, `cli.py` and `git_cliff/launcher.py`**: their
  own test packages cover the new paths. A shipped command is run below the
  minimum for each operation.
- **`git.py`, `git_refs.py` and `versions.py`**: the namespace vector, the batch
  deletion with its refusals, and the readers without declarations have cases.
- **`executable_inputs.py`**: the policy cases of `test_lifecycle_tooling/` cover the
  new path rule on both sides.
- **Property test**: none was added. The identifier forms are closed patterns, and
  the cases take both length limits.
- **Scope of the evidence**: `pyproject.toml` measures `tools`, and the speed run
  reports 100% line coverage for it.
- **Regressions of review round 1**: a minimum added or raised right after the
  reading, in the CLI and in `gcliff`; a no-break space and a line separator in
  private tags, after a successful and a failed fetch; a second observation
  whose `describe` would fail; and a self-release with another line ending, new
  content, a staged-only change and a deletion.

- **Regressions of review round 2**: a submodule that moves, is edited or gains a
  file after a first move; an edit after an edit there; one that is not checked
  out; a link with another missing target or another target of equal content; and
  a link written as a plain file. Links are simulated, since creating one needs a
  privilege on Windows. Both comparisons are covered.

No class to complete to reach 100%.

### Feature integrity for Step 4

- **Projects without a minimum**: every command behaves as before.
- **Projects with a minimum**: they were refused by every command, and now pass when
  the tooling is recent enough.
- **Option message**: the refusal of `--accept` and `--commit-list-lines` now names
  the commands that take each one.
- **`fixes dry-run`**: below the minimum it warns and still ends with status 2, since
  it needs the changelog declarations.

No feature lost: a file replaced after the comparison is not used.

---

## Step 5. Build words, build owner and the handoff file

### Analysis of Step 5 implementation state

Yes. Step 5 has been fully implemented.

`pre`'s tokens go through their own ordered scanner before `argparse`. The
handoff file is encoded for both expansion modes, published without replacing
anything, and read back strictly. The build owner is matched on the nearest
command processor. No shipped command uses the last two yet: Step 10 ships `pre`.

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

- **Words**: `words.scan` reads the tokens once, in order. An engine option is
  read wherever it sits, with its value. Every row of the design's word table has
  one result; a doubled word, `prj_error` included, is refused.
- **Characters**: a word or build argument that holds `& | < > ^ % ! "` is
  refused by name, whatever the entry kind. The value of an engine option is not
  checked there, since a project root may hold `&`.
- **Arguments for the gate**: `build_params` puts each argument between quotes.
  Backslashes that end an argument are doubled, so they cannot escape the closing
  quote.
- **Dispatcher**: `cli._parse` finds the command `pre` behind any engine option
  and gives `argparse` the engine options only. The words travel on in
  `request.operation`, in a form that scans to the same words, so
  `invocation.py` did not change and the native record stays valid.
- **Handoff**: `Handoff` derives the eleven variables of each kind of build from
  its fields, and refuses a mixed kind or the other kind's id. The file has the
  owner comment, the mode detection and one block of assignments for each mode.
- **Strict reader**: `decode` reads the first block, encodes the values again and
  requires the same bytes. A cut or edited file is undecodable, never ordinary.
- **Limits**: `check_size` counts the UTF-16 code units of the longer encoding:
  7000 pass and 7001 are refused. A line break, NUL, the end-of-file character
  and an unpaired surrogate are refused too.
- **Build owner**: `build_owner` wants the whole owner command line on the
  nearest `cmd.exe`, and `release_build_root` naming this root. A process whose
  executable cannot be read ends the search, since it might be a nearer `cmd`.
- **Changes from the plan's text**: `publish` takes the prepared artifacts alone,
  which already hold the home. A build without an owner writes `unknown` in the
  owner comment; a release without one stays refused by Step 10.
- **Validation evidence**: `ghog day --whole-suite` ended with exit 0, and the speed
  run before the review gives the coverage. A scratch run called real handoffs
  through `cmd` in both modes: 18 titles, among them long non-ASCII ones, and
  each control character a line can hold, at the start, middle and end of a title.
  All arrived unchanged. The owner idiom of the plan was found through a real
  process chain, and a nested `cmd /c` was not. Step 10 records these checks.
- **Line counts**: `words.py` has 155 lines, `handoff.py` 203 and `owner.py` 62,
  against estimates of 210, 330 and 130. `cli.py` has 267.

### New types or classes introduced for Step 5

- `BuildKind`: an ordinary build, a release or a snapshot.
- `BuildWords`: the meaning of the tokens, with the arguments and engine options.
- `WordsError`: words `pre` cannot accept, status 2.
- `Handoff`: the values one `pre` hands to its build.
- `HandoffError`: a value no handoff can carry, or an undecodable file, status 2.
- `UnexpectedCommandError`: test support, a command the model of `cmd` does not
  expect in a handoff.

### Architecture check for Step 5

- **Pure rules**: `words.py` and the codec of `handoff.py` read no file, process
  or environment. Publication goes through `managed_files`, as every other write.
- **Injected facts**: `owner.py` receives the ancestors, the environment and the
  root. It queries no process itself.
- **Dependency direction**: `words` depends on `handoff` for the size limit, and
  `handoff` on the identifier forms of `invocation.py`. Neither knows the
  dispatcher, which imports the scanner only for `pre`.
- **One option list each**: the scanner names the options of `pre`; a test
  compares them with the dispatcher's table.

No, there is nothing that needs to be done at this stage.

### Performance check for Step 5

- **Scanner, encoder and reader**: O(n) in the length of the tokens or the file.
- **Owner**: O(a) in the ancestors, stopping at the first command processor.
- **Files**: one handoff is written; no directory is listed.

No, there is nothing that needs to be done at this stage.

### Unit test coverage check for Step 5

- **`lifecycle/words.py`**: `test_lifecycle_words/` has a case for each row of the
  table, each option position and each refused character, and a property on order
  and spelling. It also covers the change of `cli.py`.
- **`lifecycle/handoff.py`**: `test_lifecycle_handoff/` covers the three kinds, the
  limits, publication and its failure, and sixteen damaged files. A property
  takes any title through the model of `cmd` in both modes; another case takes
  every supported character of three blocks of 4096.
- **`lifecycle/owner.py`**: `test_lifecycle_owner/` covers the idiom, a prompt, a
  nested processor, another root and unreadable processes.
- **Scope of the evidence**: `pyproject.toml` measures `tools`; the speed run
  gives the line coverage.

No class to complete to reach 100%.

### Feature integrity for Step 5

- **Shipped commands**: every command but `pre` parses as before, even with a token
  `pre` among its arguments.
- **`pre`**: still unavailable, with status 2; contradictory words are now named
  before that message.

No feature lost.

---

## Step 6. Transaction record, intents, pending rules and writer admission

### Analysis of Step 6 implementation state

Yes. Step 6 has been fully implemented.

A transaction keeps one strict JSON record, replaced whole before each step it
announces. One scan of the artifact home says what is pending, and the four
standalone writers ask it under their own lock. No command starts a transaction
yet: Steps 7 to 11 do.

### Goal for Step 6

A durable, strictly decoded record holds a transaction's baseline, plan, states,
intents and capability, one scan decides what is pending or finished, and the
four standalone writers consult it on admission.

### Step 6 improvement expectations

- Each announced step has its state on disk first.
- An unverifiable record blocks and is named.
- Finished evidence blocks no standalone writer.

### What was implemented for Step 6

- **Record**: `TransactionRecord` holds the design's fields and refuses a history
  that does not follow the allowed changes. An unknown, missing, doubled or
  mistyped field makes it unverifiable; another schema is refused by name.
- **Private values**: the capability and the digest of the gate secret stay out of
  `repr`, and no message repeats a value it refuses.
- **Later versions**: `check_successor` lets a record add states, evidence and
  intents. What was captured, the first gate result and the build are settled.
- **Transaction**: `begin`, `advance`, `record_gate`, `plan`, `perform`, `retain`,
  `resume` and `close`. The disk is written before the memory follows.
- **Intents**: a write is recorded as possibly applied before it is issued. Only a
  refusal the caller names proves a failure; any other error leaves it possibly
  applied.
- **Lock between processes**: the capability is saved before the lock is kept.
  `resume` transfers a kept lock, or acquires one, then reads the record again. A
  failure there gives the lock back as it was.
- **Scan**: records, evidence, handoffs and the kept lock are joined by transaction
  id. What no readable record explains is pending and named. An empty transaction
  directory is residue only when nothing else has its id.
- **Admission**: `versions set`, `changelog`, `fixes init` and `fixes convert` stop
  with status 2 beside a pending transaction and pass beside a finished one.
- **Below the minimum**: a writer takes the lock, admits itself, makes the one
  fetch and compares again before any domain is read. It then releases the lock,
  and its own locked run admits itself again.
- **Changes from the plan's text**: the codec is a module of its own,
  `record_codec.py`, since `record.py` had reached 539 lines. `admit_writer` also
  takes the process probe.
- **Files changed beyond the plan's list**: `changelog/commands.py` calls
  `prepare_minimum`. `invocation.py` hands a writer below the minimum an untrusted
  configuration instead of stopping, so that it can fetch.
  `managed_evidence.py` classifies names already listed, and the lock protocol of
  `managed_transition.py` gains `verify_held`.
- **Native record**: the change of `invocation.py` made the git-cliff record stale.
  Its checks were run again with git-cliff 2.14.2, and all passed.
- **Validation evidence**: `ghog day --whole-suite` ended with exit 0. The search of
  `record.py` for `capability|token` shows no value reaching a message.
- **Line counts**: `record.py` has 475 lines, `record_codec.py` 102,
  `transaction.py` 339, `pending.py` 239 and `admission.py` 183.
  `managed_transition.py` has exactly 550 and `changelog/transition.py` 536.

### New types or classes introduced for Step 6

- `TransactionRecord`: everything a later process needs of one transaction.
- `Kind`, `State`, `Outcome`, `Step`: what the transaction is, where it stands and
  with which status it ends.
- `Intent`, `IntentKind`, `IntentState`: one visible write and what is known of it.
- `PathState`, `OwnedPath`, `KeptPath`, `Original`, `Target`,
  `EvidenceDirectoryName`, `GateResult`: the parts of a record.
- `RecordError`, `RecordSchemaError`, `RecordChangeError`: an unverifiable record,
  another schema, and a change that is not allowed.
- `Transaction`, `TransactionPorts`, `TransactionError`: the durable changes, their
  injected boundaries and their failure.
- `RootState`, `KnownTransaction`, `Orphan`, `Finding`: the result of one scan.
- `WriterContext`, `PreparedWriter`: what an admission needs, and a writer whose
  declarations can be trusted.

### Architecture check for Step 6

- **Pure data**: `record.py` and `record_codec.py` read no file, clock or process.
- **Injected boundaries**: a transaction receives its writer, clock, probe and
  capability source; the scan receives the probe.
- **Existing owners kept**: record writes go through `managed_files`, the lock
  through `operation_lock` and evidence through `managed_evidence`.
- **Dependency direction**: the lifecycle depends on the managed transitions. The
  four writers call the admission; `managed_transition.py` does not know it.

No, there is nothing that needs to be done at this stage.

### Performance check for Step 6

- **Scan**: one listing of the artifact home and each transaction directory,
  with O(n log n) sorting for deterministic order and O(n) joins by id.
  The bounded artifact sets introduce no performance issue.
- **Record**: each change writes the whole record once, in O(r) of its size, as
  the design asks. Its owned paths are the release files of one project.
- **Writers**: one scan for each admission; the fetch stays a single attempt.

No, there is nothing that needs to be done at this stage.

### Unit test coverage check for Step 6

- **`record.py` and `record_codec.py`**: `test_lifecycle_record/` covers every state,
  every pair of states, 30 damaged documents and what a later version may change.
  A property reads back any text.
- **`transaction.py`**: `test_lifecycle_transaction/` stops a run around the writes
  of states, intents and the capability, then resumes from the disk. A property
  checks the ids against the pattern of `invocation.py`.
- **`pending.py`**: `test_lifecycle_pending/` covers each row of the design's table.
- **`admission.py`**: `test_lifecycle_admission/` runs the four writers through
  `cli.main`, above and below the minimum.
- **Scope of the evidence**: `pyproject.toml` measures `tools`. A full run before
  the native record was refreshed measured 100% of every file, with that record's
  test as its one failure. The speed run before the review measures it again.

- **Reviewer evidence**: `ghog check` and
  `ghog affected --no-cov --scope-file=<round scope>` passed for round 1.
  The scope is the whole suite, bound to the published request. Coverage was
  assessed statically rather than measured again; the source files changed
  in this step are inside the configured `tools` coverage scope. The tests
  exercise the state, intent, lock, pending and admission branches.

No unit-tested class was found below 100% that needs completing.

### Feature integrity for Step 6

- **Standalone writers**: unchanged when nothing is pending. Evidence left by a
  standalone command keeps its own rules and messages.
- **Evidence a release owns**: still stops a writer with status 2; the message now
  names the transaction that is pending.
- **Below the minimum**: the four writers used to stop at once. They now prepare the
  artifact home and try one fetch first.

No feature lost.

---

## Step 7. Checked restoration and the recover command

### Analysis of Step 7 implementation state

Yes. Step 7 has been fully implemented.

One restoration compares every element a transaction may have written with its
record and its evidence, then undoes the engine's own values or names each
conflict. `recover` finds the pending transaction and runs it. No command starts
a transaction yet, so the tests build the released project they restore.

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

- **Classification**: `classify` reads HEAD, the tag, the branch, the files and the
  index entries against the state of their intents. Each element is at its
  baseline, to restore, left alone or in conflict.
- **Ambiguous tag**: a tag whose creation was never confirmed stays, with the
  command that deletes exactly that object once a person knows whose it is.
- **Evidence due**: a domain never started is compared with the record alone. A
  started one without a manifest passes only while its files are at their
  originals.
- **Restoration**: `run` undoes tag, branch, files in reverse, then index entries.
  The refs change under the repository mutex. Each step is an intent of the
  transaction and compares its element again.
- **Outcome**: a second reading decides it, not the list of steps done. A result
  that cannot be recorded is reported as incomplete.
- **Reports**: each conflict gives the expected value, the found one, the retained
  copy and the manual step. After a late stop, every element that is not back is
  named too.
- **`recover`**: it refuses a release whose build is not proved dead, before the
  lock and again under it. It completes a release whose own valid tag is in place
  after a green gate, and restores everything else. With nothing pending, it
  changes nothing and ends with status 0.
- **Lost record**: in a console, one question offers to remove the lock kept for
  it. The record and the lock are read again before the removal. Nothing else is
  deleted, and what remains is still pending, with the manual path.
- **Newer record**: refused with status 2, with no offer to remove its lock.
- **Declarations**: `recover` reads none, so a broken `.release.ini` cannot prevent
  a recovery.
- **Repository mutex**: a timeout during a restoration gives status 3 and names
  what is not back. Its other half, status 1 before the first write, belongs to
  the commands that make a first write: Steps 9 and 12.
- **Files changed beyond the plan's list**: `managed_restoration.py` offers its
  comparison as `read_file` and keeps the steps a conflict withheld. `record.py`
  keeps where a linked path leads and refuses an unknown domain. The schema
  number stays 1, since no command has written a record yet.
- **Fence scan**: `changelog/text.py` no longer follows line by line a text that
  holds no fence mark. The first full walk had failed on the CPU time of an
  existing changelog test, `test_frozen_inputs_root_only`, not on Step 7's code.
- **Import check**: `test_package_exports.py` loaded the whole engine again to see
  its imports, and had come to exceed its CPU limit. It now executes each engine
  module alone and refuses an import of another tool, for every module.
- **Test support**: `recover_support.py` runs the command through the dispatcher.
  Restorations in tests, and that changelog test, store their files with a plain
  write, `write_plainly`; other tests prove the atomic one.
- **Validation evidence**: `ghog day --whole-suite` ended with exit 0. The search of
  the lifecycle for `reset|stash|clean` finds one docstring word and no Git call.
- **Line counts**: `restoration.py` has 478 lines, `recover.py` 208, `messages.py`
  106, `record.py` 490, `managed_restoration.py` 343 and `text.py` 202. No split was needed.

### New types or classes introduced for Step 7

- `RestorationView`, `ProjectAccess`: one reading of a project, and the adapters it
  goes through.
- `Assessment`, `Difference`: every element classified, and one the restoration
  does not write.
- `RefStep`, `FileStep`, `IndexStep`: what a restoration can undo.
- `Restoration`: its outcome, its last reading and what stopped it.
- `RecoverCommand`, `RecoverPorts`: the handler and its boundaries.
- `FileReading`: how one file compares, in `managed_restoration.py`.

### Architecture check for Step 7

- **Decision apart from effects**: `classify` takes a record and a view, and writes
  nothing. Only the steps change the project.
- **Existing owners kept**: refs, index entries, files and the lock are written by
  `git_refs`, `git_index`, `managed_restoration` and `operation_lock`.
- **Injected boundaries**: the adapters, the mutex, the file writes, the probe and
  the question are ports, with production defaults.
- **Texts in one place**: `messages.py` words every command a person may type and
  runs none.
- **Dependency direction**: `recover` depends on the restoration, which knows no
  command. Steps 9 and 11 can call it the same way.

No, there is nothing that needs to be addressed.

### Performance check for Step 7

- **Classification**: O(n + m) for n owned paths and evidence entries and m kept
  intents, with one Git call for all index entries. Review round 1 found that each
  file searched the whole intent history again; the latest intents are now read
  once, into a dictionary.
- **Restoration**: each step writes the record three times, as the intents ask, and
  the project is read twice in all.
- **Fence scan**: still O(n) in the text, now one search when it holds no fence.

No, there is no performance issue that needs to be addressed.

### Unit test coverage check for Step 7

- **`restoration.py`**: `test_lifecycle_restoration/` runs the 48 cases of the intent
  table, each through a whole restoration. The other cases inject a failure at
  each step, edit a file between the passes, detach HEAD and leave an
  `index.lock`. One counts the intents read for 30 files and 30 kept intents.
- **`recover.py`**: `test_lifecycle_recover/` runs each pending state, each answer
  about the build, the completion of a valid tag and every way the abandoned lock
  can end.
- **`messages.py`**: both directories assert its outcome lines, commands and manual
  path.
- **`managed_restoration.py` and `record.py`**: their own tests, with the withheld
  steps, the linked path and the unknown domain covered from Step 7's.
- **`changelog/text.py`**: its own tests follow texts with and without fences.
- **Scope of the evidence**: `pyproject.toml` measures `tools`; all changed
  executable production modules are inside that source scope. Test support and
  initializers carry no production coverage percentage. The reviewer assessed
  coverage statically and found no branch requiring completion.
- **Independent review evidence**: round 2 passed `ghog check` and
  `ghog affected --no-cov --scope-file=<round scope>` using the published
  whole-suite capture. Coverage was not measured again. The current validation
  resolver matches the request.

No, there is no unit-tested class below 100% that needs completing.

### Feature integrity for Step 7

- **Shipped commands**: `version`, `versions`, `changelog` and `fixes` are unchanged.
- **`crel`**: the old shell alias stays until the step that replaces the aliases.
- **Changelog parsing**: the fenced lines found are the same.
- **Restoration of files**: a plan with a conflict still has no step to run.

No feature lost.

---

## Step 8. Release preflight

### Analysis of Step 8 implementation state

Yes. Step 8 has been fully implemented.

`ReleasePreflight` runs the eleven checks and returns one `ReleasePlan`, before
the lock with `run` and under it with `replan`. No command calls it yet: Step 9
writes what it plans.

### Goal for Step 8

The eleven release checks run in the design's order without a project write,
with the refusals that need no tag before the single fetch attempt, and end in
one plan the locked replan rebuilds.

### Step 8 improvement expectations

- No refusal writes in the project.
- The cheap refusals always come before the fetch.
- Both annotations are classified before any write.

### What was implemented for Step 8

- **Annotations**: `annotation.py` builds the prepared and the finalized tag
  message, and item 2's reader classifies both. Notes that would mislead it are
  refused, with the line named. A NUL is refused too, since Git ends a message
  there.
- **Dirty policy**: `dirty.py` sorts one listing into managed, exempt and unrelated
  differences. A managed path is refused on either side of a rename or a copy,
  whatever the option and the patterns say.
- **Exemption patterns**: each is searched at the end of the root-relative path, as
  the design says. The legacy filter anchored it on the whole path, so a pattern
  that names only the end of a path now matches where it did not. Review round 1
  found that a line with several leading flag groups was refused. A line is now
  compiled as it is written, and its match must reach the end of the path.
- **Order**: checks 2, 3, 4 and 10 run before the single tag fetch, and the others
  after it. When no fetch is needed, check 10 runs between checks 9 and 11.
- **Second plan**: `replan` reads the project and its declarations again, never
  fetches and never asks. It refuses a minimum raised meanwhile. An unchanged
  tooling keeps its first description and its consent.
- **One listing**: each pass lists the project once and the tooling once. The digests
  of the changelog files are taken just before that listing and compared after
  the changelog is planned, so an edit made in between is refused.
- **Interrupted writers**: check 3 also refuses the evidence of a `versions set` or a
  `changelog` that did not end. It would stop the release after its first write.
- **Owned paths**: check 11 refuses a path Git does not track as a regular file, and
  a version source that lies in a changelog file. It records where a linked path
  leads.
- **Statuses**: every refusal is status 2, a Git or git-cliff failure included. Only a
  repository another run keeps busy is status 1.
- **Found by this check**: the worktree was listed twice in each pass, against the
  design's cost section, and no test proved that git-cliff is downloaded only
  after the fetch and the passing comparison. Both are corrected.
- **AC1 rows**: the preflight half of each row has a named test in Step 1, 3, 4, 6 or 8.
  Some rows also describe commands that do not exist yet: the warnings of `b`,
  its `post` and the `build` route, `status` on a live namespace, `uver patch`,
  the signature that fails at the commit, and the staged file that stays out of
  the release commit. Those halves stay with the steps that add the commands.
- **Test support**: the releasable project is in the new `preflight_support.py`. The
  plan named `lifecycle_support.py`, which it would have taken to 533 lines.
- **Validation evidence**: `ghog day --full=speed --whole-suite` ended with exit 0 and
  coverage 100. The search of `preflight.py` for `write_bytes|write_text` finds
  nothing.
- **Line counts**: `annotation.py` has 85 lines, `dirty.py` 142 and `preflight.py` 481.
  No split was needed.

### New types or classes introduced for Step 8

- `AnnotationError`, `DirtyError`, `PreflightError`: the refusals, each with its
  status.
- `KeptWork`: the exempt and the unrelated differences a release leaves as they are.
- `PreflightPorts`: the queries, the minimum's adapters, git-cliff, the question, the
  clock and the process probe.
- `ReleasePlan`: the target, both domain plans, the owned paths, the kept work, the
  tooling fingerprint and the tag message.
- `ReleasePreflight`: the checks, inside one `with` block that deletes private tags.

### Architecture check for Step 8

- **Pure decisions**: `annotation.py` starts no process and reads no file. `dirty.py`
  sorts a listing it is given, and reads only `.exempt-files`.
- **Existing planners kept**: versions, changelog, tags, tooling and minimum are
  checked by the modules that own them, used as they are.
- **Injected boundaries**: Git runs through the invocation's own context. The
  queries, git-cliff, the clock and the question are `PreflightPorts`, with
  production defaults.
- **Dependency direction**: the preflight depends on both domains, and neither knows
  it: they still call only the lifecycle's admission. The default git-cliff
  starter is the one `changelog` runs, taken from `changelog/commands.py`, so
  both provision the same binary.
- **Shared checks**: checks 2, 3, 4 and 10 are module functions, so Step 12 can call
  them without a release.

No, there is nothing that needs to be addressed.

### Performance check for Step 8

- **Dirty policy**: O(s × p) for s differences and p patterns, each path being tried
  against the project's few patterns. A pattern found in a path is tried again
  from each later character of that path, until a match reaches its end. Managed
  paths are looked up in a set.
- **Planning**: the version sources are planned twice in a pass, once at the snapshot
  and once at the target, from one read of each file.
- **Files**: each changelog file is read twice more in a pass, for its digest.
- **Git**: one listing of each repository and one call for all index entries.

No, there is no performance issue that needs to be addressed.

### Unit test coverage check for Step 8

- **`annotation.py`**: `test_lifecycle_annotation/` classifies both forms, and refuses
  each misleading line, the NUL and a broken trailer.
- **`dirty.py`**: `test_lifecycle_dirty/` covers the three classes, renames, copies,
  unmerged paths and each invalid `.exempt-files`. Round 1's regressions run several
  flag groups, verbose mode with a trailing comment, and longer suffixes.
- **`preflight.py`**: `test_lifecycle_preflight/` has a refusal and a pass for each
  check. A second file covers the order around the fetch, the second plan, the
  private tags and contention.
- **Nothing written**: `refused` compares the project files, the artifact home, the
  index and the refs before and after a refusal. A test whose refusal follows an
  edit made during the run cannot use it, and checks the message only.
- **Scope of the evidence**: `pyproject.toml` measures `tools`, which holds the three
  new modules. Test support carries no coverage percentage.
- **Independent review evidence**: round 1 passed `ghog check` and
  `ghog affected --no-cov --scope-file=<round scope>` using the published
  whole-suite capture. Coverage was not measured again by the reviewer. The
  validation resolver matched the request.

- **Replacement review evidence**: round 2 passed `ghog check` and the bound
  whole-suite `ghog affected --no-cov --scope-file=<round scope>` once each.
  Freshness checks passed, and the current resolver still matches the request.
  Static inspection confirms the flag, verbose-comment and suffix regressions
  exercise the replacement matcher through `assess`. The carried finding is
  resolved; coverage was not measured again.

No, there is no unit-tested class below 100% that needs completing.

### Feature integrity for Step 8

- **Existing modules**: none is changed, so every shipped command behaves as before.
- **`brel`**: the old alias and its dirty filter stay until the step that replaces
  them.

No feature lost.

---

## Step 9. Release commit, tag and lock retention

### Analysis of Step 9 implementation state

Yes. Step 9 has been fully implemented.

`prepare_release` takes the locked plan of Step 8 to a commit, an unvalidated tag
and a lock kept for the build, and undoes everything when a write fails. No
command calls it yet: Step 10 adds `pre`.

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

- **Commit**: `committer.py` stores the planned bytes through the filters of their
  paths, builds the tree from the captured HEAD, and records the index entries
  before the first intent. The commit object, the branch move and the index
  update follow, each an intent. A file no longer holding what was written stops
  it before anything is stored.
- **First record**: `begin_release` writes it from the plan. It holds the owned paths,
  the work kept under the option, the fingerprint and both free tag names.
- **Order**: `prepare_release` writes the admission file, the version sources, the
  generated changelog, the commit, `tag-message.txt` and the tag. It then records
  what the gate starts from, enters `awaiting-gate` and leaves the lock.
- **Tag**: the object holds the prepared message byte for byte, with the user as
  tagger at the instant the release started. The ref is created under the
  repository mutex, after both spellings are checked again there.
- **Versions bound to the plan** (code review, round 1): the version domain used to
  plan again from the files it found, so a source that appeared late could be
  written outside the recorded paths. `apply_version_plan` now reads the sources
  again and refuses, before any evidence or write, whatever differs from the
  locked plan. `versions set` keeps planning for itself.
- **Edits made meanwhile**: a file changed since the plan is found before the first
  write, and one changed between the two domains is refused by the changelog
  transition. Both keep the edit and end `restored`. A file changed after the
  engine wrote it is a conflict, as the design says: status 3, its original named.
- **Failed domain**: a domain that took back all its writes is recorded as proved
  failed, so a user's edit in it does not block the restoration of the rest.
- **Results the record missed**: when a write succeeds and its result cannot be
  recorded, `Transaction.confirm` records it again before the restoration. Without
  it, a tag this process had just created would have read as possibly someone
  else's. When the second attempt fails too, the tag stays as a conflict.
- **After the lock was left**: `regain` resumes the transaction as any other process
  would, then `undo` restores. A lock or a record that cannot be taken back leaves
  the release awaiting its gate, status 3, and names `crel`.
- **Admission file**: it must be a new `a.*` file directly in the artifact home and
  not one of the engine's own `a.release-*` names. Anything else is refused with
  status 2 before the record.
- **Plan of Step 8 completed**: `ReleasePlan` now carries the invocation whose
  declarations it was made with, so the writes use the same ones, and gives the
  planned bytes of each owned path.
- **Left to Step 10**: the refusal of an invocation identifier some record already
  holds, and the lookup of the build owner, which the ports receive here.
- **Test support**: the prepared release is in the new `preparation_support.py`. The
  plan named `lifecycle_support.py`, which stays as it was.
- **Validation evidence**: `ghog day --full=speed --whole-suite` ended with exit 0 and
  coverage 100.
- **Line counts**: `committer.py` has 113 lines, `preparation.py` 319 and the largest
  test file 424. No split was needed.

### New types or classes introduced for Step 9

- `CommitRequest`: the captured HEAD, the planned bytes, the subject and whether to
  sign.
- `Committer`: the adapters of one project and the commit they make.
- `PreparationError`: a release that stopped before its gate, with its status and
  its report.
- `PreparationPorts`: the committer, the build owner, the file writes, the token and
  the ports of the transaction.
- `PreparedRelease`: the commit, the tag object, the token and the notices.

### Architecture check for Step 9

- **Existing writers kept**: the versions and the changelog are written by their own
  transitions, under the lifecycle's lock and identity. The preparation orders
  them and never writes one of their files.
- **One restoration**: `undo` calls the restoration of Step 7, the one `recover` uses.
- **Shared commit**: `committer.py` knows neither tags nor changelogs, so Step 12 can
  use it for a snapshot.
- **Injected boundaries**: Git, files, mutex, clock, token and process probe are
  ports with production defaults.
- **Dependency direction**: the preparation depends on both domains, and neither
  imports it.
- **Helpers opened**: `expected_file`, `working_digest`, `Transaction.leave` and the
  recovery wording are now shared, instead of being repeated.

No, there is nothing that needs to be addressed.

### Performance check for Step 9

- **Files**: each owned file is read twice more by the preparation, once before the
  first write and once before the commit. The version sources are detected again
  under the domain, as `versions set` does.
- **Git**: one blob per written file, and one adapter call each for the tree, the
  commit, the branch, the index entries and the tag. The signing setting and the
  identities are asked once more before the first write. One listing of the
  worktree gives the gate entry.
- **Record**: a release writes about 25 versions of it, whatever the project's size.
  Its path is now authorized once per transaction. The writer still checks it at
  each write.
- **Order of growth**: every pass is linear in the owned paths or in the differences
  of the worktree.

The recorded-plan comparison is linear in its inventory and captures. Only a
refusal sorts the changed paths for its diagnostic, O(k log k) for k changed
paths. No new quadratic scan was found.

No, there is no performance issue that needs to be addressed.

### Unit test coverage check for Step 9

- **`committer.py`**: `test_lifecycle_committer/` compares the commit with the declared
  one, and covers the filters, the file mode, unrelated staged work, a changed
  file, a staged owned entry, a moved branch and the signing flags.
- **`preparation.py`**: `test_lifecycle_preparation/` covers the order, the tag and its
  class, the critical section, the first record, the gate entry, the admission
  file, the order of retention, and `regain` with a lost record or a lost lock.
- **Failures**: the second file fails each file write, each evidence write, each
  version of the record and each Git write, the latter before and after its
  effect. A full run counts the file and record writes, so a new one shows.
- **Late sources**: a `package.json` that appears, or a `version.txt` edited, when the
  versions are marked as started stops the release with no file written and no
  commit. One that appears during the writes takes them back, untouched itself.
- **`version_transition.py`**: a recorded plan is applied as it is, and a source that
  appeared, disappeared or changed since is named before any evidence.
- **Archives**: a created and a deleted archive are part of the file failures and of
  one failure after every file is written.
- **Interruptions**: the process also ends after each version of the record of a
  curated release, and `recover` restores in another process.
- **Changed modules**: `transaction.py`, `dirty.py`, `preflight.py`, `restoration.py`,
  `recover.py`, `pending.py`, `tooling.py`, `messages.py` and `version_transition.py`
  stay at 100.
- **Scope of the evidence**: `pyproject.toml` measures `tools`, which holds both new
  modules. Test support carries no coverage percentage.

- **Reviewer replacement check (round 2)**: the bound whole-suite
  `ghog affected --no-cov --scope-file=<round scope>` completed with exit 0 and
  a fresh log. Static review confirms that `apply_version_plan` compares the full
  inventory and captures before evidence or writes, and the new regressions
  preserve late user bytes without expanding the recorded paths. The carried
  finding is resolved. Coverage was not measured again by the reviewer.

No, there is no unit-tested class below 100% that needs completing.

### Feature integrity for Step 9

- **`versions set`**: it behaves as before. The part a lifecycle caller uses is now
  shared with `apply_version_plan`.
- **`recover`**: it behaves as before. Its private helper that passes the lock on is
  now `Transaction.leave`, with the same warning.
- **Preflight**: its checks and messages are unchanged. Its plan has one more field.
- **`brel`**: the old alias stays until the step that replaces it.

No feature lost.

---

## Step 10. The pre command and its launcher handoff

### Analysis of Step 10 implementation state

Yes. Step 10 has been fully implemented.

`pre` hands an ordinary build its version, title and arguments through the
launcher. The release path is complete and tested up to its published handoff,
but the shipped command refuses `rel` until Step 11 and `snap` until Step 12.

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

- **Ordinary build**: `pre` reads `version.txt` and no declaration, so it works below
  the tooling minimum and beside a pending release, with one warning for each. It
  takes no lock and writes no record. A value no batch line can carry is refused
  before the artifact home is made.
- **Release**: the checks, the lock, the checks again, the first record, the writes and
  the handoff, in that order. The handoff holds the token, and the record only
  its digest. A release without a build owner is refused.
- **Invocation identifier**: one that any record of the project holds is refused before
  the checks, and again under the lock just before the record. The loser of a
  race gets no admission file.
- **Handoff not published**: the lock is taken back and the project restored, status 1.
  When the lock cannot be taken back, the release keeps waiting, status 3, and the
  report gives both causes.
- **Output**: the path is printed only after the published file was read back from the
  home the declarations give now. It is the only text on stdout, with a normal
  batch line ending. A file that reads back otherwise gives status 1.
- **Kinds of build**: `PreCommand.available` names what the command prepares. The
  shipped one has ordinary builds only; tests pass the release kind.
- **Minimum per operation**: a handler had one class for a whole command, but an
  ordinary `pre` warns below the minimum while a release stops. `Handler.stops`
  names the operations that stop.
- **Launcher**: for `pre` alone, the engine's stdout goes to a file in a new private
  directory. The launcher checks its lines, the path and the id, calls the
  handoff in the caller's scope under code page 65001 and compares the
  completion id. One way out restores the code page and removes the directory
  and its own variables.
- **First word**: the launcher knows `pre` by its first argument. An option before it
  would hide it, so the engine refuses that order for a batch entry.
- **Inherited `ERRORLEVEL`**: the launcher drops a variable of that name, which would
  have hidden every status it reads.
- **Consuming build**: the representative `build.bat` starts one command processor per
  build, checks its arguments as text, and runs `pre`, the gate and `post`. It
  passes its root in a variable, since a batch argument cannot hold `%`, `^` or
  `!`. Without the tooling it still makes an ordinary build.
- **Native record**: milestone `step-10` has six checks. They cover 28 outputs of the
  engine in both expansion modes, a home with awkward characters, a truncated
  handoff, the owner, eight argument forms, ten refused lists and six ways the
  argument check itself can fail.
- **Consoles of the recorder**: the code page belongs to the console, so each native
  run gets one of its own. Two builds at the same time in one console could
  change each other's code page; the launcher then refuses the handoff, status 1.
- **`launcher_simulation.py`**: its code did not need to change. The simulated adapters
  reach the run through the injected handler, which its docstring now says.
- **Validation evidence**: `ghog day --full=speed --whole-suite` ended with exit 0 and
  coverage 100.
- **Line counts**: `pre.py` has 241 lines, `cli.py` 295, the largest new test file 360
  and the largest support file 414. No split was needed.

### New types or classes introduced for Step 10

- `PreCommand`: the handler, with its boundaries and the kinds of build it prepares.
- `PrePorts`: the preflight, the writes of a release, the ancestry, the build id and
  the publication.
- `PreError`: a build refused before any write.
- `_Started`: a release whose first record is written, with its locked plan.

### Architecture check for Step 10

- **Orchestration only**: `pre.py` orders the words, the preflight, the lock, the
  preparation and the handoff. Each rule stays in its own module.
- **One refusal of the lock**: `lock_refusal` was a part of `admission.py` and is now
  shared, so `pre` and the standalone writers say the same thing.
- **Injected boundaries**: processes, Git, files, clock and random values are ports
  with production defaults.
- **Dependency direction**: `cli.py` imports `pre.py` only when `pre` runs, and nothing
  of the lifecycle imports it.
- **Channel**: the launcher checks the form of a path and nothing of a release; the
  engine alone knows the artifact home.

No, there is nothing that needs to be addressed.

### Performance check for Step 10

- **Ordinary build**: one read of `version.txt`, one listing of the artifact home, one
  written and one read file. The records found there are read once each.
- **Release**: it plans twice, before and under the lock, as the design asks. The
  identifier check reads the records of the home, twice.
- **Launcher**: `pre` starts two more short programs, both `findstr`. Other commands
  start none.
- **Start of the engine**: the lifecycle modules load only for `pre`.
- **Order of growth**: every pass is linear in the records of the home.

No, there is no performance issue that needs to be addressed.

### Unit test coverage check for Step 10

- **`pre.py`**: `test_lifecycle_pre/` runs the command through the dispatcher. It covers
  both kinds of build, every refusal, the race under the lock, the three failures
  after retention and the recovery once the build ended.
- **`cli.py`**: `test_cli/` holds the class of each operation and the shipped commands.
- **`admission.py`**: its tests and those of `pre` cover both answers of `lock_refusal`.
- **Batch files**: `test_release_handoff_tdd.py` holds their order and wording, and runs
  `pre` through the real bootstrap for the exact bytes. `test_gcliff_source_tdd.py`
  removes the `pre` blocks before it compares both launchers.
- **Native record**: `test_lifecycle_native_evidence/` repeats the catalog, checks the
  digest of each source and refuses twelve broken records.
- **Scope of the evidence**: `pyproject.toml` measures `tools`, which holds `pre.py`. The
  batch files, the recorder and its scenarios carry no coverage percentage.

- **Independent review evidence (round 1)**: the bound whole-suite
  `ghog affected --no-cov --scope-file=<round scope>` completed with exit 0
  and a fresh log. Static review checked the launcher boundary and cleanup,
  publication failures and recovery, and the staged native catalog. All six
  retained native observations pass, and every listed source digest matches the
  current files. The reviewer did not repeat the native runs or measure coverage.

No, there is no unit-tested class below 100% that needs completing. No top-level
symbol of the recorder or its scenarios is unreferenced.

### Feature integrity for Step 10

- **Other commands**: they still write straight to their caller. The native record
  compares the output of `version` with the engine's own.
- **`gcliff.bat`**: unchanged.
- **Standalone writers**: their lock messages are the same.
- **`brel`**: the old alias stays until the step that replaces it.

No feature lost.

---

## Step 11. Gate result, finalization and the post command

### Analysis of Step 11 implementation state

Yes. Step 11 has been fully implemented.

`post` receives the status of a gate. An ordinary build gets it back, and a
release is validated or restored. `pre rel` is available, so `build.bat rel` makes
a complete local release; `snap` stays refused until Step 12.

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

- **Three forms**: `--transaction` is a retry, a nonempty `release_transaction` a
  release, and anything else an ordinary build. They are tested in that order.
- **Ordinary build**: a status from 0 to 3 is returned unchanged and any other gives 1,
  with the raw value on stderr. Nothing is read or written.
- **First result**: it is accepted only for a record that awaits its gate, from the
  recorded build owner, with the token whose digest the record holds. The check
  runs before the lock and again under it. A refusal is status 2 and records
  nothing.
- **Recorded result**: it is written before anything moves, and never changes. The same
  result continues or acknowledges the release; another one is status 2.
- **Retry**: it continues a recorded result only. Without one, only `crel` settles the
  release.
- **Identity**: `check_identity` compares HEAD, the branch, the tag, each owned file, its
  index entry and the tooling with the record. Each difference is named, and one
  is enough to leave the release unvalidated.
- **Release of the tooling by itself**: its HEAD may move to the release commit only. That
  commit has one parent, the captured HEAD, and changes only owned paths, none
  of them an executable input.
- **Consumer gate**: another tracked file that the gate changed is named in a warning and
  kept. Untracked output is ignored.
- **Finalization**: a new tag object repeats the target, name and tagger, with one
  `[valid]` line more. It is read back, then takes the place of the unvalidated
  one by compare and swap, under the repository mutex.
- **Outcome**: the tag is read again after the attempt and alone decides: `validated` 0,
  `unvalidated` 1 or `unresolved` 1. Nothing is rolled back after a green gate.
- **Stop during finalization**: a retry that finds the valid object finishes without a
  second replacement. With the unvalidated object, every check runs again.
- **Red gate**: the checked restoration of Step 9 runs. Restored is 1, incomplete 3.
- **Restoration already begun**: a green release that someone started to undo is never
  validated, status 3.
- **Launcher**: for an ordinary `post`, a red gate status is the exit status whatever the
  engine returned, and an engine that fails after a green gate gives 1. This
  holds when no engine can start. A call with `--transaction` or a handoff always
  ends with the engine's status.
- **Tooling minimum**: an ordinary `post` warns below it. The two release forms read no
  declaration, so `Handler.record_only` tells them apart by the request and the
  environment.
- **One more Git read**: `GitQueries.commit_change` gives the parents and the changed paths
  of a commit, from one `diff-tree` call. The plan did not list `git_queries.py`;
  the rule for the tooling's own release needs it.
- **Shared parts**: `completed` moved from `recover.py` to `restoration.py`, and
  `messages.finish` words the ways on for `post` and for a pending release.
- **Native record**: milestone `step-11` has five more checks. They cover 55 calls of the
  launcher, green and red releases, a build killed during its gate, a launcher
  that cannot run `post`, and retries from a fresh shell.
- **Last-failed rule**: the native gate runs the real `pytest` on a small suite. A release
  runs the last failed test alone, or none when that set is empty.
- **Scenario file**: the new scenarios are in `lifecycle_native_releases.py`, since
  `lifecycle_native_scenarios.py` would have passed 550 lines.
- **Validation evidence**: `ghog day --full=speed --whole-suite` ended with exit 0 and
  coverage 100.
- **Line counts**: `post.py` has 292 lines, `validation.py` 179, `cli.py` 331 and the largest
  new test file 469. `post.py` needed no split.

### New types or classes introduced for Step 11

- `PostCommand`: the handler, with its three forms.
- `PostPorts`: the project, its tag objects, the tooling's queries, the ancestry and
  the record's boundaries.
- `_Finalization`: the validation of one release after its green gate.
- `GateFailedError`: the cause a restoration reports after a red gate.
- `ReleaseView`: one reading of a release and of its tooling.
- `Finding`: one part of the release that differs, with both values.
- `CommitChange`: the parents and the changed paths of a commit.

### Architecture check for Step 11

- **Observation and decision**: `observe` reads, and `check_identity` and `gate_changes`
  compare without any read. Tests can change one value of a view.
- **One restoration**: a red gate goes through `preparation.undo`, as a failed `pre` does.
- **One proof of a valid tag**: `recover` and `post` share `completed`.
- **Injected boundaries**: Git, processes, files, clock and mutex are ports with
  production defaults.
- **Dependency direction**: `cli.py` imports `post.py` only when `post` runs, and nothing
  of the lifecycle imports it.
- **Launcher**: it knows the last argument, one option and one variable. It knows
  nothing of a record.

No, there is nothing that needs to be addressed.

### Performance check for Step 11

- **Ordinary build**: no file and no Git call of its own.
- **Release**: one read of the record before the lock and one under it, the owned files,
  and one status listing for each repository. The tooling's own release lists
  its repository once.
- **Network**: `post` contacts no remote.
- **Launcher**: it starts no more program for `post` than before.
- **Order of growth**: owned-file checks are linear in the owned paths, and ref
  checks make a fixed number of intent scans. The tooling fingerprint and
  warning lists sort differing path names, so their comparison is
  `O(d log d)` for `d` differing paths.

No, there is no performance issue that needs to be addressed.

### Unit test coverage check for Step 11

- **`post.py`**: `test_lifecycle_post_tdd.py` covers the ordinary statuses, each binding
  refusal, every finalization failure and the red gate.
  `test_lifecycle_post_retry_tdd.py` covers each recorded state, the malformed
  ids, and an id that a simulated `pre rel` has just issued.
- **`validation.py`**: `test_lifecycle_validation/` changes one thing at a time, for a
  consumer and for the tooling's own release.
- **`git_queries.py`**: vector tests hold the form of Git's answer for an ordinary, a
  merge, an empty and a first commit.
- **`cli.py`**: `test_cli/` holds the class of each form of `post`.
- **Batch file**: `test_release_post_status_tdd.py` applies the launcher's rule to nine
  statuses and checks its lines as text. `test_gcliff_source_tdd.py` still
  compares both launchers.
- **Native record**: `test_lifecycle_native_evidence/` repeats the catalog with the five
  new checks.
- **Scope of the evidence**: `pyproject.toml` measures `tools`. The batch files, the
  recorder and its scenarios carry no coverage percentage.

- **Independent review, round 1**: the request-time index matched. The reviewer
  ran the bound `ghog affected --no-cov` scope and `ghog check` once each; both
  ended with exit 0 on 2026-12-26. Static inspection covered first-result
  binding, identity checks, interrupted finalization, red-gate restoration and
  launcher status mapping. All eleven retained native observations passed,
  with matching LF-normalized digests for their 22 listed sources and a passing
  recorder timeout proof. The reviewer did not repeat the native scenarios or
  the requestor-owned full coverage walk.

No, there is no unit-tested class below 100% that needs completing.

### Feature integrity for Step 11

- **Ordinary builds**: they now end with the status of their gate, no longer with the
  refusal of a missing `post`.
- **Other commands**: the launcher treats them as before, and `gcliff.bat` is unchanged.
- **`recover`**: its behavior and its messages are the same.
- **`brel`**: the old alias stays until the step that replaces it.

No feature lost.

---

## Step 12. Next snapshot transition

### Analysis of Step 12 implementation state

Yes. Step 12 has been fully implemented.

`snapshot` moves the project to its next snapshot in one commit, and
`build.bat snap` does the same, then ends the build without a gate. A failure
before that commit is in place is restored like a release.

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

- **Inputs**: the level comes from the command or the console, the title and the notes
  from a payload or the console. Each question is asked once. An empty console
  answer keeps the current value, and a blank title or blank notes are refused by
  name, status 2.
- **Text as typed**: spaces and tabs around a title or a note stay. Only the ending of a
  line is taken off, and the file keeps its own line ending.
- **Order of the checks**: branch, pending work, identity, signature and `version.txt`
  come before any question. The questions and the title size come before the
  possible fetch of the tooling's tags.
- **Starting state**: a project at a release form needs the eligible tag of that release,
  in either spelling, reachable from HEAD. A snapshot form needs no tag.
- **Target**: a level raises one number of the highest eligible release HEAD reaches, or of
  `0.0.0`. The target must be higher than the current version and than that
  release, and no tag may name its core.
- **Dirty paths**: a managed path that differs from the last commit is refused, status 2.
  Other work is listed, kept, and left out of the commit, without an option.
- **Second check**: the whole plan is made again under the operation lock. The second plan
  is the one written.
- **One write of `version.txt`**: `ReplacedText` puts the title and the notes in the same
  write as the version. Without it, `versions set` behaves as before.
- **Commit**: `committer.py` commits the owned paths alone, with the subject
  `chore(release): prepare for new '<version>'`.
- **Reserved versions**: `CommitRequest.guard` surrounds the branch move. The snapshot reads
  the tags again there, and one section of the repository mutex holds that reading
  and the move.
- **Failure**: the checked restoration of Step 9 runs, status 1, or 3 when something is
  not restored. An interruption leaves the record to `crel`.
- **`pre snap`**: the handoff holds `release_snapshot_done=1`, the new version and the new
  title. If only the handoff fails, the message says that the snapshot is
  committed and stays, status 1.
- **Shared parts**: `TrustedContext` holds the tooling minimum, its one fetch and its
  comparison under the lock. The release preflight had them, and both commands
  use them now. The plan did not list this file.
- **Inputs as a callable**: `snapshot.run` receives a function that gives the inputs,
  because only `run` knows when the earlier refusals have passed. It returns the
  committed snapshot, which the handoff needs.
- **Native record**: milestone `step-12` has one more check. After a real release,
  `build.bat snap` commits without a gate, a second one is refused, and the next
  `build.bat` runs its gate with the new title.
- **Scenario file**: that check is in `lifecycle_native_releases.py`, which has the helpers
  of complete releases, not in `lifecycle_native_scenarios.py`.
- **Validation evidence**: `ghog day --full=speed --whole-suite` ended with exit 0 and
  coverage 100.
- **Line counts**: `snapshot.py` has 432 lines, `snapshot_inputs.py` 162, `pre.py` 238 and the
  largest new test file 472. `snapshot.py` needed no split.

### New types or classes introduced for Step 12

- `SnapshotInputs`: the level, and the title and notes that replace the current ones.
- `Asker`: the two questions of the console.
- `ReplacedText`: the new title and notes, and how they enter `version.txt`.
- `Choice`: the target, and the release it was counted from.
- `SnapshotPlan`: all that a snapshot writes, and what it was planned from.
- `CommittedSnapshot`: the finished record, its commit and the title.
- `SnapshotCommand`: the handler of `snapshot`.
- `SnapshotPorts`: the boundaries of a snapshot.
- `TrustedContext`: the declarations of a project, once the tooling minimum allows them.

### Architecture check for Step 12

- **Pure rules**: `next_target` and `ReplacedText.apply` compute from values, without any read.
- **One path for both commands**: `snapshot` and `pre snap` call the same `run`.
- **One restoration and one committer**: the snapshot has none of its own.
- **Injected boundaries**: Git, files, clock, mutex and console are ports with production
  defaults.
- **Dependency direction**: `snapshot.py` uses the preflight and preparation modules, and
  neither imports it. `cli.py` imports it only when the command runs.
- **Tags**: the step has no call that creates, moves or deletes a tag of the project.

No, there is nothing that needs to be addressed.

### Performance check for Step 12

- **Two plans**: one before the lock and one under it, as for a release.
- **Tags**: they are listed for each plan and once more under the mutex.
- **Network**: one fetch at most, and only when the tooling is below the minimum.
- **Order of growth**: choosing the target is linear in the number of tags. The sorts
  are those of the few version sources of a project, which existed before.

No, there is no performance issue that needs to be addressed.

### Unit test coverage check for Step 12

- **`snapshot_inputs.py`**: `test_lifecycle_snapshot_inputs/` covers each form of a level, a
  payload and a console answer.
- **`snapshot.py`**: `test_lifecycle_snapshot_tdd.py` covers targets, starting states, the
  order of questions and fetch, and the commit.
  `test_lifecycle_snapshot_failures_tdd.py` fails each write, each record and each
  Git write in turn, and adds a tag just before the mutex.
- **`version_transition.py`**: `test_version_replacement_tdd.py` covers the replaced text.
- **`trusted_context.py`**: `test_lifecycle_trusted_context/` covers both comparisons, what
  is loaded after them, and when the private tags go.
- **`pre.py`, `cli.py` and `inputs.py`**: their existing test folders have the new cases.
- **AC9**: each row of the design has a named test.
- **Native record**: `test_lifecycle_native_evidence/` repeats the catalog with the new
  check.
- **Scope of the evidence**: `pyproject.toml` measures `tools`. The recorder and its
  scenarios carry no coverage percentage.
- **One test of Step 11 split**: the retry of a real release went over the 0.1 s CPU limit
  in three runs in a row. Its two cases are two tests now, with every check kept.

- **Independent review, round 1**: the request-time index matched. The reviewer
  ran the bound `ghog affected --no-cov` scope and `ghog check` once each; both
  ended with exit 0 on 2026-12-26. Static inspection covered target selection,
  input and fetch order, locked replanning, the reservation guard, owned writes,
  restoration and the snapshot handoff. All twelve retained native observations
  passed, with matching LF-normalized digests for their 29 listed sources and a
  passing recorder timeout proof. The reviewer did not repeat the native
  scenarios or the requestor-owned full coverage walk.

No, there is no unit-tested class below 100% that needs completing.

### Feature integrity for Step 12

- **`versions set`**: the same results and the same messages.
- **Release**: the preflight makes the same checks in the same order. Two refusals
  are worded for both commands now: an untracked source, and a minimum that
  changed under the lock.
- **Ordinary builds**: they are unchanged, also right after a snapshot.
- **`uver`**: the old alias stays until the step that replaces it.

No feature lost.

---

## Step 13. Status, inventory and confirmed cleanup

### Analysis of Step 13 implementation state

Yes. Step 13 has been fully implemented.

`status` gives one JSON answer about one invocation, and says so when something
unreadable may hold it. `cleanup` deletes only files that were shown, that belong to
finished work and that have not changed since.

### Goal for Step 13

`status` answers for one invocation without ever hiding uncertainty, and
`cleanup` deletes only files that were shown, belong to a finished transaction
and have not changed.

### Step 13 improvement expectations

- Nothing is deleted without a yes or a live listing's acceptance.
- The record is deleted last.
- Files of a pending transaction are never listed.

### What was implemented for Step 13

- **`status`**: one JSON object with the fields of the design. `found` needs exactly
  one matching readable record, even beside other unreadable work. Two matching
  records, or no match beside unreadable work, give `uncertain`; `none` is
  missing proof. `pending_in_root` stands beside each answer.
- **Without `--invocation`**: the report is about the transaction started last.
- **On stderr**: what is pending, and the private tags of other runs with the state of
  each run. The report itself has no capability, token or digest.
- **Inventory**: the files of a finished transaction whose build is proved ended, the
  handoff of an ordinary build that ended, and empty transaction directories. All else
  that belongs to the engine is named with its reason, and never listed.
- **Protected transaction**: a finished transaction beside an unexplained file of its own
  id keeps all its files.
- **`cleanup` in a console**: it lists, asks once, then deletes. While an unfinished
  release keeps the lock it only lists, since the deletion would be refused.
- **Handles**: `--listing` binds what is listed to a handle, once per checkout. An
  acceptance or a discard writes the handle into the registry under the operation lock
  before any deletion.
- **Deletion**: handoff, tag message, evidence with each manifest last, record, directory.
  Size and SHA-256 are read again before each file. A manifest or a record goes only when
  a new listing shows it alone.
- **Last ownership check**: just before a record goes, every evidence manifest at the top of
  the home is read again. One that names the transaction, or that became unreadable since
  the scan, keeps the record.
- **A discrepancy**: it ends the deletion of that transaction, whose record stays. The
  others go on, and the command ends with status 1.
- **`pre`**: an ordinary build prints one line with the number and the size of the files
  that can be deleted, or none when there is nothing. A file that disappears meanwhile
  does not fail the build.
- **`post`**: a validated release offers the deletion of its own files in a console, and
  lists them by path otherwise. `release_non_interactive` counts as no console. A failure
  there is a warning: the release stays validated, status 0.
- **`pending.py`**: the scan now returns the handoffs of ordinary builds, which it only
  ignored before, and the way to end a pending transaction is a property that `status`
  shares. The plan did not list this file.
- **One module for the cleanup**: `cleanup.py` has 492 lines, so the listing records and
  the handles stay in it, and `listings.py` was not needed.
- **Native record**: recorded again at `step-12`. Its sources now include `pending.py`,
  `inventory.py` and `cleanup.py`.
- **Validation evidence**: `ghog day --full=speed --whole-suite` ended with exit 0 and
  coverage 100. No `rmtree` is in `tools/release_workflow/lifecycle`.

### New types or classes introduced for Step 13

- `StatusCommand` and `StatusPorts`: the `status` handler and its boundaries.
- `ListedFile`, `ListedTransaction`, `EmptyDirectory` and `Listing`: what was shown.
- `Settled`: what a scan shows to be finished and needed by no build.
- `BuildHandoff`: the handoff of an ordinary build and that build.
- `CleanupCommand` and `CleanupPorts`: the `cleanup` handler and its boundaries.
- `Cleaner` and `Deletion`: the deletion of a listing, and what it did or left.
- `Handles`: the live listings and the consumed handles.
- `HandleError` and `StoppedError`: a handle that cannot be used, and a file that stays.

### Architecture check for Step 13

- **One scan**: `status`, the inventory and the deletion all start from `pending.scan`.
- **One rule for what may go**: `settled` decides for the listing, for the counting line and
  again for the deletion.
- **One deletion**: `cleanup` and the offer of `post` call the same `Cleaner.delete`.
- **Injected boundaries**: process states, the question, the removal, the clock and the refs
  are ports with production defaults.
- **Dependency direction**: `inventory.py` knows nothing of handles or commands. `cli.py`
  imports both commands only when they run.
- **No Git write**: `status` lists refs, and the cleanup only asks Git whether the artifact
  home is tracked.

No, there is nothing that needs to be addressed.

### Performance check for Step 13

- **Ordinary build**: it reads sizes, not contents, after the one scan it already made.
- **Listing**: linear in the entries of the artifact home, plus one reading of each listed
  file for its digest.
- **Deletion**: one more scan and one more reading of each file. Before each record, one
  listing of the home's names and one reading of the evidence manifests still there, as
  the design asks. The cost is therefore the transactions deleted times those manifests.
  Only a cleanup that a person or a caller accepted pays it, and the manifests are small.
- **No sort was added.**

No, there is no performance issue that needs to be addressed.

### Unit test coverage check for Step 13

- **`status.py`**: `test_lifecycle_status/` covers each state, each cause of `uncertain`, two
  attempts side by side, an admitted attempt, private tags and secrets.
- **`inventory.py`**: `test_lifecycle_inventory/` covers owners that live, ended or cannot be
  judged, each kind of handoff, and the names that are never listed.
- **`cleanup.py`**: `test_lifecycle_cleanup_tdd.py` covers the question and the handles, with
  a collision, a replay, a race and a stop. `test_lifecycle_cleanup_deletion_tdd.py` covers
  the order, and a file changed, added or made again before each ownership file.
- **`post.py`**: `test_lifecycle_post_offer_tdd.py` covers yes, no, the list by path and an
  answer that cannot be read, with the build still alive.
- **`pre.py`, `pending.py` and `cli.py`**: their existing test folders have the new cases.
- **AC11 and AC13**: each row of the design has a named test. The rows about a refused
  identifier, a race for one and the admission file have theirs in
  `test_lifecycle_pre_tdd.py` since Step 10.
- **Scope of the evidence**: `pyproject.toml` measures `tools`. The recorder and its
  scenarios carry no coverage percentage.
- **One test of Step 9 made lighter**: it went over the CPU limit once, 0.125 s for 0.1 s. It
  resolves the declarations once now, with every check kept, and takes 0.047 s.
- **Review, round 1**: the reviewer found that the last ownership check trusted what the
  scan had read of other transactions. The check reads the manifests again now. Tests
  replace a known directory, rewrite a manifest in place and make one unreadable. All
  three fail on the earlier code.

- **Independent review, round 2**: the request-time index matched. The bound
  `ghog affected --no-cov` scope and `ghog check` each ran once and ended with
  exit 0 on 2026-12-27. Static review confirmed the cached-owner map was removed
  and the final record check reads current evidence manifests. The new tests
  cover directory replacement, an in-place owner change and newly unreadable
  ownership. All twelve retained native observations passed, with matching
  LF-normalized digests for their 32 listed sources and a passing timeout
  proof. The reviewer did not repeat the native scenarios or the full coverage
  walk. The round 1 finding is resolved.

No, there is no unit-tested class below 100% that needs completing.

### Feature integrity for Step 13

- **Release**: `post` has the same outcome line and the same statuses. A validated release
  adds its files after that line, on stderr.
- **Ordinary builds**: stdout still holds the handoff path alone. The new line is on stderr,
  and only when something can be deleted.
- **Standalone writers**: they treat evidence as before, and an interrupted cleanup never
  stops them.
- **`recover`**: unchanged, with the same messages.

No feature lost.

---

## Step 14. Aliases, reference pages, native checks and integrated acceptance

### Analysis of Step 14 implementation state

Yes. Step 14 has been fully implemented.

The seven aliases reach the engine through the shared launcher, and the reference page
holds the contract of a consuming `build.bat`. Each row of the design's acceptance table
names a passing test or a native check recorded on the final sources.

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

- **`bin/release.doskey`**: the seven lines of the design. None is named `uv` or `uvr`, and
  `senv.bat` does not load the file yet.
- **The `build` operation**: `build_route.py` prints the root of the caller's worktree when
  it has a `build.bat`. A new field of `Handler`, `entries`, keeps it to the alias launcher.
- **`bin/release_alias.bat`**: after `build`, it checks the words as text, reads the root
  from a private file and accepts one line only. It then starts the project's `build.bat`
  in the caller's console, and returns that build's own status.
- **Acceptance tests**: they run `cli.main` on the declared Git, files and processes of the
  other tests. A declared release that waits for its gate, or that lost its build, gives
  most of them their start.
- **Citation of the rows**: each test names the design rows it proves. One test reads the
  table of the design and refuses a row that neither a test nor a native check names.
- **Native record**: made again at `final`, 21 checks, on this host. The nine new ones are
  `alias-root-channel`, `typed-aliases`, `missing-tooling`, `batch-title`, `project-hooks`,
  `linked-race`, `tooling-fetch`, `release-interrupted` and `signed-release`.
- **Interruption**: a pseudo console types `build.bat rel`, sends Ctrl+C while the gate
  runs, answers the batch question, then types `crel` in the same prompt.
- **Reference pages**: `build-release-lifecycle.md` is new. The pages about launchers,
  automation and version sources, and the wiki index, point to it.
- **Limit found and documented**: a processor started with `cmd /q` never echoes, so the
  argument check of `build.bat` refuses every call made from it, with status 2.
- **Files the plan does not list**: `lifecycle_native_aliases.py` and
  `lifecycle_native_repositories.py` keep the native modules short.
  `lifecycle_acceptance_support.py`, `acceptance_rows.py` and the matrix test serve the
  acceptance files. The preflight and recovery files are split by subject.
  `lifecycle_native_releases.py`, `preflight_support.py` and `test_cli_tdd.py` changed too.
- **Validation evidence**: `ghog day --full=speed --whole-suite` ended with exit 0 and
  coverage 100. markdownlint and cSpell report nothing on the changed pages.

### New types or classes introduced for Step 14

- `BuildRoute`: the `build` handler of the alias launcher.
- `World`: a project with its release, its build and its owners, that the acceptance tests
  drive through `cli.main`.
- `Prompt`: a command prompt in a pseudo console, for the native checks.

### Architecture check for Step 14

- **Split kept**: the dispatcher validates the project and returns it as data. The launcher
  runs the build, so the gate's output stays live.
- **No build word in the engine**: `build_route.py` receives none of them.
- **Dependency direction**: `cli.py` imports the handler only when it runs, as for the other
  lifecycle commands. The handler depends on the invocation and the result only.
- **Existing boundaries**: the acceptance tests replace the ports the commands already had.
  Production code got no hook for them.
- **llm-shared's own `build.bat`**: unchanged. Its move is item 8.

No, there is nothing that needs to be addressed.

### Performance check for Step 14

- **An aliased build**: one engine start more than a direct call, for the root.
- **Production Python handlers**: no loop or sort was added. The batch route
  scans argument text, uses up to five attempts per temporary directory and
  numbers output lines before accepting one root.
- **Tests**: each one stays below 1 s, and below the CPU limit or its proved band. Most start
  from a declared pending release, since a real preparation takes half of that limit.
- **Native checks**: they run outside pytest, in about three minutes.

No, there is no performance issue that needs to be addressed.

### Unit test coverage check for Step 14

- **`build_route.py` and `cli.py`**: `test_lifecycle_build_route/` and `test_cli/` cover a
  subfolder with a stale `PRJ_DIR`, a place outside a worktree, a root without `build.bat`,
  and the entries that are refused. Both modules are at 100%.
- **`release_alias.bat`**: `test_release_alias_build_tdd.py` binds its text and the alias
  file. The native checks run it with an empty output, two roots, an extra line, and an
  inherited root of another project.
- **AC1 to AC16**: `test_lifecycle_acceptance/` holds the engine rows. The matrix test counts
  them against the design, and against the native record.
- **Interleavings**: a release and a snapshot on one tag in both orders, a cleanup in both
  windows of `build.bat snap`, two acceptances of one listing, and two attempts with one
  identifier.
- **Native record**: `test_lifecycle_native_evidence/` compares each observation, and the
  digest of each source it exercises.
- **Scope of the evidence**: `pyproject.toml` measures `tools`. The recorder and its
  scenarios carry no coverage percentage.

- **Independent review, round 1**: the request-time index matched. The bound
  `ghog affected --no-cov` scope and `ghog check` each ran once and ended with
  exit 0 on 2026-12-27. Static review covered the alias-only entry, argument and
  root channels, the acceptance mapping, reference guidance, and the native
  interruption and signing boundaries. All 21 retained observations at `final`
  passed, with matching LF-normalized digests for their 46 listed sources and
  a passing recorder timeout proof. The reviewer did not repeat the native
  scenarios or the requestor-owned full coverage walk.

No, there is no unit-tested class below 100% that needs completing.

### Feature integrity for Step 14

- **Other operations of the alias launcher**: `version`, `changelog` and the rest take the
  same path as before, with the same statuses.
- **`brel` in this repository**: still the legacy build, until `senv.bat` loads the new file.
- **Release, recovery, snapshot and cleanup**: no line of these commands changed.
- **Explicit launcher and native entry**: they refuse `build`, which they never had.

No feature lost.
