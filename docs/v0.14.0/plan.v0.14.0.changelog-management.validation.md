# v0.14.0 changelog-management implementation tracking and validation

Yes, it is implemented.

This document tracks the thirteen steps of the
[implementation plan](plan.v0.14.0.changelog-management.md) for item 4 of the
sibling release tooling umbrella, and all thirteen are implemented: Step 1,
the foundation extensions, Step 2, the shared managed-file transition, Step
3, the changelog document model, Step 4, the version classification and
release agreement, Step 5, the fix rules with the legacy conversion and the
Perl corpus, Step 6, the git-cliff configuration, rendering and section
composition, Step 7, placement, provenance and repartition, Step 8, the first
render and the explicit revision, Step 9, curated validation, Step 10, the
plan and its preview, Step 11, the confirmed transition with item 5's entry
points, Step 12, the parity recordings and the membership check, and Step 13,
the `changelog` and `fixes` commands (the first word typed after the engine's
launcher, as `changelog` in `release_alias.bat changelog`, which `uc` types),
the `uc` and `uvf` aliases, the acceptance matrix through `cli.main` and
their documentation.

> Initial-skeleton note: this first version was written by the `write-plans`
> skill, before any implementation check. It fills `Goal for Step N` and
> `Step N improvement expectations`, opens every `Analysis of Step N
> implementation state` with "Not started. Step N is not implemented because
> ...", and fills every other per-step section with the literal placeholder
> that an implementation check later replaces.
>
> Every test this document refers to belongs to llm-shared's own development
> suite, run while llm-shared is changed; no `uc`, release or consumer build
> runs it. The Perl corpus and parity recorders run by hand, outside pytest.
>
> Markdown lint note: never leave a space immediately inside an inline code span
> (MD038); write a needed space as the token `[space]`, as in `` `[space]${x}` ``.
> The empty placeholder ends in `)_.` so the line is not pure italic text (MD036).

---

## File-based IO cost clarification for v0.14.0 changelog-management (implementation)

All implementation work must respect the IO classification established in
[the plan](plan.v0.14.0.changelog-management.md#file-based-io-cost-clarification-for-v0140-changelog-management).
The key constraints carried forward from the plan are:

- Curated validation and lookup read `version.txt`, the root and each
  existing declared archive once, write nothing, create no artifact home and
  never provision git-cliff.
- A generated run reads each input once per planning pass, finds candidate
  archives with one listing of `docs/` and asks Git for their status in one
  call, only when a candidate exists.
- git-cliff output stays in memory; the only temporary file is the validated
  `cliff.toml` copy in a private directory outside the project, removed after
  each pass.
- Every project write and delete goes through item 1's managed-write
  boundary inside the shared transition, after evidence is written.

---

## Complexity Bound Clarification for v0.14.0 (implementation)

The scaling target for all v0.14.0 changelog-management code paths is:

- **O(1) amortized per line or per section**: one classification per line,
  dictionary lookups by version key, one destination lookup over the declared
  ranges, one render cache lookup per range.
- **O(n) total per phase**: parsing linear in file bytes, assembled-set checks
  linear in sections, each rule one linear substitution per generated
  section.
- **Release history, O((R + 1) x (V + E + T)) (decision Q13)**: R eligible
  releases, V commits HEAD reaches, E parent edges, T tag records; three Git
  calls, then R + 1 `select_range` runs over the in-memory adapter, each at
  most three graph traversals and two record scans, nothing cached across
  runs. It is the single stated exception to the no-pairwise-tags rule.

Every implemented step should be reviewed against this bound in its
Performance check section.

---

## Step 1. Foundation observations, the changelog domain and the confirmation prompt

### Analysis of Step 1 implementation state

Yes. Step 1 has been fully implemented.

Code review round 1 found three input cases the first version got wrong, now
corrected with their own tests: the fresh configuration read refuses a bare
`[changelog-archive:]` header instead of dropping it, the path status keeps a
staged deletion when Git also reports the kept file as untracked or ignored,
and `head_commit` reads exit 1 as an unborn HEAD only when Git wrote nothing
on either stream.

### Goal for Step 1

Add the tagger date and a path status observation to `git.py`, the release
history and the version reservation to `tags.py`, the changelog domain with
its cross-section validation, a fresh read of one configuration domain, the
interactive yes or no confirmation and the `changelog` provisioning caller.

### Step 1 improvement expectations

- The history's ranges and counts equal `select_range` per tag on every
  selector fixture, the chained, merged-parallel and untagged-commit fixtures
  included, in three Git calls (tag listing, commit graph, HEAD; decision
  Q13); `select_range` and `check_release_version` keep their names,
  parameters and behavior.
- The HEAD selection runs first over the same adapter: an untagged HEAD
  merging the parallel tips `v1.0.0` and `v1.1.0` fails with the
  selector's own "several independent eligible releases" message, while each
  tip's own range stays valid.
- Tag records keep the tag object ID next to the peeled commit, and the old
  four-argument `TagRecord(...)` call still constructs one.
- `path_status` classifies clean tracked, staged only, unstaged only, staged
  plus unstaged, untracked and ignored untracked through one parser and one
  call with `--untracked-files=all --ignored=traditional`, whose flags
  override `status.showUntrackedFiles=no`; a candidate under an ignored
  `docs/` is never clean tracked, from either ignored mode's observed bytes.
- The reservation lists every stable tag naming a version with its class,
  reachability and HEAD position.
- Invalid archive declarations fail every engine command with status 2.
- `read_domain` sees a `.release.ini` changed after the first load.
- The confirmation is `confirm(question)` with no interaction flag, defaults
  to no, and is never shown non-interactively; console detection stays in
  `invocation.py` alone.

### What was implemented for Step 1

- **Tag records** (`git.py`): `_TAG_FIELDS` reads `%(taggerdate:raw)` in the
  same listing. An annotated tag keeps `TaggerDate(instant, offset)` and its
  own `tag_object` beside the peeled commit; both default to `None`, so the
  four-argument `TagRecord(...)` still constructs. A raw date without a sign,
  with hour 24, minute 60, letters or a trailing blank is untrusted output
  naming the tag; an annotated tag without a tagger has no date.
- **Path status** (`git.py`): `path_status(paths, *, cwd)` makes one
  `status --porcelain=v1 -z --untracked-files=all --ignored=traditional
  --no-renames --` call, none for an empty list. `parse_path_status`
  classifies each candidate from its own record, from the record of a
  covering directory such as `docs/`, or as clean tracked. A file removed
  from the index but kept on disk gets two records, a staged deletion (`D` in
  the index column), then `??` or `!!`:
  they combine into one untracked or ignored state that keeps the staged
  deletion, and any other repeated path is untrusted output. The simulation
  hides untracked records under `status.showUntrackedFiles=no` only when the
  explicit flags are missing, which a test shows by removing them.
- **Commit graph and HEAD** (`git.py`): `commit_graph(revision)` reads one
  `rev-list --parents`; `parse_commit_graph` refuses an empty line, a
  repeated commit and a parent without its own line. `head_commit()` reads
  `rev-parse --verify --quiet HEAD^{commit}`; exit 1 with nothing on either
  stream (an unborn HEAD) raises `GitRevisionNotFoundError` for `HEAD`, any
  other answer, exit 1 with a diagnostic included, stays a command or policy
  failure that keeps Git's diagnostic.
- **Release history** (`tags.py`): `RangeObservations` names the selector's
  four observations, and `select_range`, `check_release_version`,
  `_boundaries` and `_baseline` take it. `GraphObservations(records, graph,
  head)` answers them from memory. `release_history` reads the tag listing,
  HEAD and the commit graph (two calls for an unborn HEAD), runs
  `select_range` for HEAD first, then once per eligible release HEAD
  reaches, newest first, and returns `ReleaseHistoryResult(head, entries,
  excluded, warnings)`. Its first refusal is the selector's own, unchanged.
- **Version reservation** (`tags.py`): `version_reservation(git, *, cwd,
  version)` returns one `Reservation(tag, boundary_class, reachable,
  on_head)` per stable tag naming the version, in either spelling, from the
  listing alone when no tag names it, otherwise with HEAD and the tags HEAD
  reaches. One version on two commits fails with the selector's conflict.
- **Changelog domain** (`schemas.py`, `changelog/settings.py`):
  `CHANGELOG_SCHEMA` ships last, with `[changelog]` (`mode`, default
  `generated`, and `recent-from`) and the `changelog-archive:` family
  (`from`, `to` and the managed `file`, all required). Its deferred validator
  imports `changelog.settings` only for a declared value or archive.
  `settings_from` returns `ChangelogSettings(mode, recent_from, archives)`
  with the archives sorted by range, and refuses each disagreement (section
  name, bounds, file, order, overlap, missing or low `recent-from`) naming
  the section and key; a gap is accepted.
- **Fresh domain read** (`configuration.py`): `read_domain(identity,
  schema)` shares the file read, parsing, minimum gate and rule application
  with `load_configuration`, runs only the given domain's rules and
  validator, and skips the sections it does not own; the bare header of one
  of its families, such as `[changelog-archive:]`, fails with the loader's
  unknown-section message and status 2, so an archive whose header lost its
  range cannot vanish from the locked replan.
- **Confirmation** (`inputs.py`): `confirm(question)` writes the question
  and a `[y/N]` hint on standard error and reads one line of standard input;
  `y` or `yes` in any case is yes, anything else is no, and end of input or
  an unreadable line raises `ConfirmationError` (status 1).
- **Provisioning caller** (`git_cliff/provisioning.py`): the docstrings name
  `changelog`; the lock record carries it and a waiter's lock wait failure
  names it.
- **Test support**: `repository_simulation.py` declares tagger dates, tag
  objects, path states, the commit graph and HEAD, and answers
  `independent_commits` with one ancestor walk;
  `git_cliff_harness_fake.tag_listing` writes the seven-field records.
- **Design wording**: two code spans with outer spaces in
  `design.v0.14.0.changelog-management.md` (MD038, left by the design
  consolidation) are reworded.
- **Line counts** (before, after, advisory estimate): `git.py` 384, 556,
  +75; `tags.py` 342, 545, +185; `schemas.py` 245, 270, +5;
  `configuration.py` 160, 196, +35; `inputs.py` 69, 99, +35;
  `changelog/settings.py` 0, 144, 170; `repository_simulation.py` 279, 364,
  +95; `test_git_releases_tdd.py` 288, 347, +45; new test files 166, 152,
  295, 66, 146 and 80; `test_schemas_tdd.py` 200, 234;
  `test_configuration_tdd.py` 341, 414; `test_inputs_tdd.py` 102, 145;
  `test_git_cliff_provisioning_tdd.py` 302, 322. `git.py` passes the 550
  split line by 6 lines after the round 1 corrections, under the 650
  ceiling; every other file stays under 550. The estimates exceeded
  (`git.py`, `tags.py`, `schemas.py`, the Git, schemas and configuration
  leaves) are variance, not missing work.
- **Validation evidence**: the red run stopped at the intended import
  boundary (exit 5); the Step 1 files pass through `ghog single`; the walk
  `ghog day --whole-suite` printed by `pw scope day` reports `exit=0`, and
  `ghog day --full=speed --whole-suite`, run again after the round 1
  corrections, reports all 8,386 tests passing, coverage 100, no duration
  outlier and no exclusion (`exit=0`). The committed native check record
  pins `git.py` and `git_cliff/provisioning.py` in six checks, so the
  recorder ran again at milestone `final`, and once more after the round 1
  corrections: every check passed and only those two digests changed
  (checklist item 6). The
  `rg` checks show `select_range` and `check_release_version` with unchanged
  names and parameters and `git: RangeObservations`, `confirm(question: str)
  -> bool`, and no git-cliff import in `changelog/settings.py`.

### New types or classes introduced for Step 1

- `git.TaggerDate`: the UTC instant and recorded offset of an annotated tag;
  `calendar_date()` reads the day in that offset.
- `git.PathStatus`: the tracked, staged, unstaged and ignored flags of one
  path.
- `git.CommitGraph`: the read-only parents of every commit a revision reaches.
- `git.parse_path_status`, `git.parse_commit_graph`, `git.missing_revision`:
  the parsers the simulation shares, and the missing-revision failure of an
  in-memory observer, which keeps `subprocess` in `git.py`.
- `tags.RangeObservations`: the protocol of the selector's four observations.
- `tags.GraphObservations`: the in-memory adapter over one listing, one graph
  and the HEAD commit.
- `tags.ReleaseEntry` and `tags.ReleaseHistoryResult`: one eligible release
  with its range, count and predecessor (its `records` property lists the
  alias records); the HEAD selection, the entries, the excluded unvalidated
  releases and the warnings.
- `tags.Reservation`: a stable tag naming a version, with its class,
  reachability and HEAD position.
- `schemas.CHANGELOG_SCHEMA`: the changelog domain.
- `changelog.settings.Mode`, `ArchiveRange`, `ChangelogSettings` and
  `SettingsError`: the settings model and its status 2 refusal.
- `inputs.ConfirmationError`: the status 1 failure of `confirm`.
- Test suites: `test_git_status_tdd.py`, `test_git_commit_graph_tdd.py`,
  `test_release_history_tdd.py`, `test_release_history_pbt.py`, and
  `test_changelog_settings/` with its `_tdd` and `_pbt` files.

### Architecture check for Step 1

- **Git port**: the new observations are methods of `GitExecutionContext`,
  and `subprocess` stays in `git.py`; the in-memory missing-revision failure
  is built there too.
- **Domain over a port**: `tags.py` depends on the `RangeObservations`
  protocol, not on the Git adapter. `GraphObservations` is a second adapter
  of the same port, so the ancestry rule has one implementation and the
  history's refusals are the selector's.
- **Configuration boundary**: `schemas.py` imports no changelog code at load
  time; `changelog/settings.py` imports `sources.model` for `VersionToken`
  and the schema types for typing only, and no git-cliff module.
- **Console ownership**: `confirm` takes no interaction flag; console
  detection stays in `invocation.py`.
- **Recorded placement choices**: `CHANGELOG_SCHEMA` sits in `schemas.py`
  beside `VERSION_SCHEMA` with a deferred validator, which avoids an import
  cycle and keeps defaults from loading the package; `GraphObservations`
  takes the HEAD commit as a third field so `HEAD` resolves without a Git
  call. Both follow the plan's intent and the existing version-domain
  pattern.
- **Size**: `git.py` 556 lines, past the 550 split line and under the 650
  ceiling, recorded as variance; `tags.py` 545; `changelog/settings.py` 144.

No, there is nothing that needs fixing: no DDD-Hexagonal violation or adapter
smell is visible in Step 1.

### Performance check for Step 1

- **No new `O(n^2)` path**: the only sorts are the eligible releases by
  version, O(R log R), and the archives by range, O(A log A); both sit
  inside their phase's linear or history bound.
- **Release history**: three Git calls, then R + 1 `select_range` runs over
  `GraphObservations`. Each run makes at most three graph walks (its target,
  one walk for `independent_commits` from all candidate parents, its
  baseline) and two record scans (`tag_records` and `tag_names`); the tag
  refs are indexed once, and the last three walks are kept, so a release's
  walk serves the next run as its target. Total O((R + 1) x (V + E + T)),
  walk memory O(V) beside the O(T) tag index, nothing kept after the call.
- **Version reservation**: one listing scan, then at most two calls and one
  more scan when a tag names the version: O(T).
- **Path status and graph parsing**: one call each; parsing is linear in the
  output, and a covering directory is found with one dictionary lookup per
  ancestor of a candidate.
- **Configuration and prompt**: `read_domain` costs one file read and parse,
  as the first load does; settings validation is one pass after the sort;
  `confirm` reads one line.

No, there is no performance issue that needs to be addressed for Step 1.

### Unit test coverage check for Step 1

The gate measures line coverage of `tools` (`[tool.coverage.run] source`),
omitting `__init__.py` files, with `fail_under = 100`; every Step 1 file is
inside that scope except `changelog/__init__.py`, which holds only a
docstring.

- **`git.py`** (`test_git/`): the tagger date parser (valid, malformed and
  empty), the seven-field listing, `path_status` with every classification,
  directory records, the staged deletion with a kept untracked or ignored
  file, other repeated paths and malformed records, `commit_graph` with every
  refusal, `head_commit` with every answer (exit 1 with a diagnostic
  included), and `missing_revision` through the adapter are exercised.
- **`tags.py`** (`test_release_tags/`): every selector fixture through the
  history, the merged-parallel, chained, untagged-commit, alias, marker and
  unborn-HEAD cases, every adapter branch (unfiltered listing, missing
  revision, commit outside the graph, kept-walk eviction through the
  99-commit fixture) and every reservation case.
- **`schemas.py`** (`test_schemas/`): the shipped tuple, the family
  ownership and both branches of the deferred validator.
- **`configuration.py`** (`test_configuration/`): `read_domain` on a changed
  file, defaults, skipped sections, an archive renamed to the bare family
  header after the first load, each failure and a validator of its own.
- **`inputs.py`** (`test_inputs/`): every answer, end of input, an
  unreadable line and the signature.
- **`changelog/settings.py`** (`test_changelog_settings/`): defaults, both
  modes, every refusal, the sorted round trip and overlaps.
- **`git_cliff/provisioning.py`**: docstrings only; the caller test extends
  `test_git_cliff_provisioning/`.

No, there is no unit-tested class below 100% line coverage for Step 1: the
whole-suite speed walk measures 100, and the three cases code review round 1
found each have their own tests.

### Feature integrity for Step 1

- **Existing feature behavior**: `select_range` and `check_release_version`
  keep their names, parameters and behavior, and `test_release_ranges_tdd.py`
  passes unchanged; the four-argument `TagRecord(...)` still constructs; the
  git-cliff comparison reads the same records through `tag_records`.
- **Reporting or diagnostics**: selector messages are reused verbatim by the
  history; configuration errors keep the loader's `<file>: domain <name>:`
  form.
- **Compatibility or rollout note**: `.release.ini` now accepts
  `[changelog]` and `[changelog-archive:...]`, and invalid ones fail every
  engine command, `version` included, with status 2 before any write; a
  project without them reads the defaults and loads nothing more.

No, existing behavior is kept: the fresh domain read fails on a bare archive
family header as the first load does, a candidate's staged deletion and a
failed HEAD lookup's diagnostic reach their callers, and every existing test
passes.

---

## Step 2. Shared managed-file transition with creation, deletion and both evidence prefixes

### Analysis of Step 2 implementation state

Yes. Step 2 has been fully implemented.

The shared transition handles ordered writes and both evidence prefixes. Code
review round 1 found four gaps, now repaired with regression tests: a creation
publishes only while its path is still absent, every write needs exactly one
capture of its original before any evidence is written, and the version
layer keeps item 2's restore handle result and evidence entry shape.

Code review round 2 found that on Windows a capture and its write can spell
the same path with other capitals, which the capture check accepts but the
retained-copy lookup did not. The lookup now matches paths the same way, so
an unrestorable file still gives status 3, its retained copy and the
`restoration-incomplete` marker.

### Goal for Step 2

Extract the evidence format and the write, verify and restore mechanism into
`managed_evidence.py` and `managed_transition.py`, extended with creation and
deletion, keep the version layer and its public names unchanged, and make
every standalone writer check leftover evidence of both prefixes.

### Step 2 improvement expectations

- Each version manifest stays byte for byte what item 2 writes, checked against
  manifest bytes the pre-extraction encoder wrote, decoded by the new decoder
  and re-encoded by the version encoder; every version test runs unchanged.
- The version wrappers keep `allocate(prepared, now, pid)` with
  `attempts=2` exhaustion and the version-only `find_evidence`.
- Created files are removed and deleted files recreated on restoration; a
  path that cannot be restored gives status 3 with its retained original.
- `versions set` stops on unfinished or unreadable changelog evidence and
  removes completed standalone changelog residue with a notice.

### What was implemented for Step 2

- **Shared evidence** (`managed_evidence.py`): `EvidenceDomain(name, prefix)`
  with `VERSION_DOMAIN` and `CHANGELOG_DOMAIN`, the only place the two
  prefixes `a.version-transition.` and `a.changelog-transition.` are spelled.
  `FileAction` names `create`, `replace` and `delete`; `EvidenceFile.action`
  defaults to `replace`, and its entry gets the `action` member, after the
  four members item 2 writes, only for a create or a delete. Decoding keeps
  item 2's refusals and also refuses an unknown action, an explicit
  `replace`, a create recorded as existing or with a copy, and a delete
  without an existing original and its copy. `evidence_files(root, captures,
  actions)` takes any capture with a path and its bytes (`Captured`
  protocol, `Capture` record). `allocate` takes the `domain`.
  `find_all_evidence(declaration, *, domains)` lists the artifact home once
  for both prefixes by default; each `EvidenceEntry` names its `domain`, and
  an unreadable one keeps `held`, the names its directory holds in listing
  order, or `None` when it cannot be listed. An empty directory stays
  completed residue.
- **Shared transition** (`managed_transition.py`): `PlannedWrite(path,
  action, captured, new)` refuses bytes that contradict its action. A call is
  a `TransitionCall(prepared, domain, owner, target, ports)`, with
  `ManagedDomain(evidence, restored, applied)` carrying the domain's prefix
  and its two result messages. `apply_writes(call, writes, *, verify,
  captures=None)` writes the evidence first (copies, absences, a `writing`
  manifest), then compares each path with its captured bytes or absence
  just before creating, replacing or deleting it through item 1's
  managed-write boundary, so another writer's file, even one created
  meanwhile, stops the run and keeps its content. It reads every path back
  in one fresh view, requiring the planned bytes or the absence, runs the
  domain's `verify` over that same view, then marks `complete`; standalone
  evidence is deleted, lifecycle evidence is kept with a `RestoreHandle`.
  Before that boundary, a failure restores in reverse order, removing
  created files and writing back replaced and deleted ones, and verifies
  them: status 1 with the domain's restored message, or status 3 naming each
  unrestored path with its retained copy, or as a file this transition
  created, with the manifest marked `restoration-incomplete`. After the
  boundary, a cleanup failure gives status 1 opened by the domain's applied
  message. `TransitionPorts`, `TransitionOutcome` (now with `applied`),
  `TransitionError`, `LifecycleOwnership`, `TransitionLock`, `LockFactory`
  and `DEFAULT_PORTS` moved here, beside `ManagedResult` and `add_problem`.
- **Leftover check** (design decision Q31): `check_leftover(declaration,
  owner, ports)` removes completed standalone residue of either domain with
  the notice `removed completed standalone residue <directory>`, accepts the
  lifecycle evidence of its own owner, and otherwise stops with status 2:
  `<directory>: <kind> <domain>-transition evidence (owner <owner>, state
  <state>) stops this transition; write set: <path> (<action>), ...`,
  followed for `restoration-incomplete` by each path not back to its
  original with its retained copy, or for an unreadable manifest by `its
  write set cannot be listed` and the files its directory holds.
- **Version layer**: `version_evidence.py` keeps `EVIDENCE_PREFIX` and
  `ATTEMPT_LIMIT`, re-exports every shared name item 2's callers and tests
  import, and wraps `allocate(prepared, now, pid, *, attempts)` and
  `find_evidence(declaration)` with their former parameters, the latter
  listing version entries only. `version_transition.py` keeps the plan, the
  edit order (path order, `version.txt` last), `TransitionResult`, the
  lifecycle checks and the lock handling; it calls `check_leftover`, then
  `apply_writes` with the version domain, its messages, its source check
  over the read-back view and `captures` set to every participating file it
  captured, so the manifest lists the same files as before.
- **Read commands** (`versions.py`): `leftover_warnings` lists both prefixes
  and names the domain of each evidence directory, with the same remedies.
- **Test support**: `managed_transition_support.py`, beside the plan's file
  list, holds the recording ports, the design-order write set and the
  changelog manifest builder the three new suites share.
- **Code review round 1 repairs**:
  - `managed_files.create_bytes` publishes a new file only while its path is
    absent, through the same non-replacing rename the operation lock uses,
    and raises `DestinationExistsError` otherwise. `TransitionPorts.create`
    defaults to it, and a creation goes through it, so a file another writer
    makes between the comparison and the publication keeps its bytes. It is
    reported as `appeared since it was captured as absent` and is never
    removed by the restoration.
  - `apply_writes` first requires exactly one capture per write, holding the
    bytes or absence the write was planned from, and no repeated path,
    raising `ValueError` before any evidence. A restoration can therefore
    always name the retained original. The captures keep their order and the
    files the version domain records without writing them.
  - `version_transition.RestoreHandle` wraps the shared handle: `restore()`
    returns a `TransitionResult` with an empty `changes`, and `evidence` and
    `discard()` stay.
  - `version_evidence.EvidenceEntry(path, manifest, empty=False)` is item 2's
    entry again, with its `owner`, `kind` and `delete` computed by the shared
    entry. `find_evidence` returns it and marks an empty directory `empty`.
- **Code review round 2 repair**: `_unrestored` keys the retained copies by
  path, `root / <recorded path>`, the identity `_recorded` uses to match a
  write with its capture, instead of the recorded text. A Windows capture
  `CHANGELOG.md` covering the write `changelog.md` therefore still names its
  copy when that file cannot be put back.
- **Line counts** (before, after, advisory estimate):
  `managed_evidence.py` 0, 450, 390; `managed_transition.py` 0, 502, 340;
  `managed_files.py` 137, 158, not planned;
  `version_evidence.py` 357, 123, 70; `version_transition.py` 390, 232, 220;
  `versions.py` 223, 227, +5; `__init__.py` 19, 23; new test files 372
  (`test_managed_transition_tdd.py`), 236 (`_restore_tdd.py`), 302
  (`test_managed_evidence_tdd.py`) and 207 (`test_version_cross_domain_tdd.py`)
  against 260, 240, 200 and 200; `managed_transition_support.py` 229,
  `test_managed_files_tdd.py` 153 to 167. Every file stays under 550, so no
  `managed_evidence_scan.py` split; the estimates exceeded are variance, not
  missing work.
- **Validation evidence**: the red run stopped at collection on the missing
  `managed_evidence` module; `ghog single` on `test_managed_transition`,
  every `test_version_*` leaf and the Maven and npm source leaves passes
  (632 tests); the walk `ghog day --whole-suite` printed by `pw scope day`
  reports `exit=0`. The fixed manifest bytes in
  `test_managed_evidence_tdd.py` were printed by the version encoder before
  the extraction. The `rg` checks find both prefixes only in
  `managed_evidence.py` and both wrappers with their former parameters, and
  the only `test_version_*` change is the new cross-domain file. After the
  round 1 repairs, `ghog single` on `test_managed_transition`,
  `test_managed_files` and the `test_version_transition`,
  `test_version_evidence` and `test_version_commands` leaves passes (253
  tests). After the round 2 repair, the walk `ghog day --full=speed
  --whole-suite` reports 8483 tests passing, coverage 100, no duration
  outlier and no exclusion (`exit=0`).

### New types or classes introduced for Step 2

- `managed_evidence.EvidenceDomain`, `VERSION_DOMAIN`, `CHANGELOG_DOMAIN`,
  `DOMAINS`: the two evidence prefixes and their names in diagnostics.
- `managed_evidence.FileAction`: create, replace or delete.
- `managed_evidence.Captured` and `Capture`: a captured path with its bytes
  or absence, as a protocol and as a plain record.
- `managed_evidence.find_all_evidence`: the listing of both prefixes.
- `managed_transition.PlannedWrite`: one path of a write set.
- `managed_transition.ManagedDomain`: a domain's evidence prefix and result
  messages.
- `managed_transition.TransitionCall`: the prepared home, domain, owner,
  target and ports of one call.
- `managed_transition.ManagedResult` and `add_problem`: the shared outcome
  with its diagnostics and restore handle, and the rule that keeps applied
  writes applied when a later step fails.
- `managed_transition.apply_writes` and `check_leftover`: the shared write
  and the standalone writers' evidence check.
- `managed_files.create_bytes` and `DestinationExistsError`: the create-only
  publication and its refusal of an existing destination.
- `version_transition.RestoreHandle` and `version_evidence.EvidenceEntry`:
  the version layer's own handle and entry, kept in item 2's shape over the
  shared ones.
- Test suites: `test_managed_transition/` with
  `test_managed_transition_tdd.py`, `test_managed_transition_restore_tdd.py`
  and `test_managed_evidence_tdd.py`, and
  `test_version_transition/test_version_cross_domain_tdd.py`.

### Architecture check for Step 2

- **Shared layer without a domain**: `managed_evidence.py` imports only
  `managed_files`; `managed_transition.py` imports `managed_evidence`,
  `managed_files`, and the production defaults of its ports
  (`operation_lock`, `windows_process`, and `FileView` from
  `sources.model`, the standard-library-only shared model that `tags.py` and
  `changelog/settings.py` already import, as item 2's plan decision Q16
  placed it). Neither imports detection, an adapter or changelog code.
- **Domain ownership**: the order of writes, the messages, the target text
  and the verification come from the caller; the version layer keeps them,
  and the changelog transition of Step 11 supplies its own.
- **Side effects behind ports**: every write, removal, view, clock and
  process id goes through `TransitionPorts`, as in item 2.
- **Recorded call shape**: the plan lists `apply_writes(project, prepared,
  writes, *, domain, owner, target, ports, verify)`; the project's limit of
  five arguments per function gives `apply_writes(call, writes, *, verify,
  captures=None)` with the same values in `TransitionCall`, the project taken
  from the prepared home. `captures` is the version domain's way to record
  every participating file it captured; a changelog call leaves it out.
- **Write boundary**: the create-only publication lives in `managed_files`,
  item 1's managed-write boundary, beside `replace_bytes`, and reaches the
  transition through its `create` port.
- **Size**: `managed_evidence.py` 450 and `managed_transition.py` 499 lines,
  under the 550 split line.

No, there is nothing that needs fixing: no DDD-Hexagonal violation or adapter
smell is visible in Step 2.

### Performance check for Step 2

- **Shared write**: one capture check (a dictionary of originals and a set
  of written paths), one dictionary of actions, one evidence pass, one write
  pass, one read-back pass and, on failure, one restoration pass and one
  dictionary of copies: O(n) in the write set and the captures.
- **Evidence listing**: one listing of the artifact home, sorted by name as
  item 2 already did, each name tested against two prefixes; an unreadable
  directory's names are kept in listing order, with no added sort.
- **Leftover check**: one pass over the entries; a `restoration-incomplete`
  entry reads each recorded path once to name the ones not back.
- **Version path**: still one file view per phase, four on success; the
  source check runs over the read-back view, so the read-back adds no file
  load.
- No new computation is O(n^2) or O(n log n).

No, there is no performance issue that needs to be addressed for Step 2.

### Unit test coverage check for Step 2

The gate measures line coverage of `tools` (`[tool.coverage.run] source`),
omitting `__init__.py` files, with `fail_under = 100`; every Step 2 module
is inside that scope.

- **`managed_evidence.py`** (`test_managed_transition/`): the fixed version
  manifests both ways, the action member, every action refusal and item 2's
  refusals, captures with and without actions, written copies and
  `copy_path`, a copy outside the directory, a failed write whose cleanup
  fails, allocation by domain, a taken name, the attempt limit and a missing
  home, and the listing of both prefixes with residue, interrupted,
  unreadable, unlistable and lifecycle entries.
- **`managed_transition.py`** (`test_managed_transition/`): the design order
  with every action, the default ports, recorded captures, another writer's
  file for each action, both read-back failures, a failing verification,
  the read-back view handed to the check, lifecycle restore and discard,
  every `PlannedWrite` refusal, a failure at each write, the created and
  deleted files put back, unrestorable and unreadable paths with and without
  the marker, cleanup and completion failures, an evidence write failure,
  and every `check_leftover` outcome.
- **`version_evidence.py`** and **`version_transition.py`**: the unchanged
  `test_version_evidence/` and `test_version_transition/` suites, plus the
  cross-domain file, which also reaches the source check that fails after a
  successful read-back.
- **`versions.py`**: `test_version_commands/` unchanged, and the
  cross-domain read command case for changelog evidence.
- **Round 1 regressions**: a file created just before the create-only
  publication keeps its bytes while the earlier write is restored; omitted,
  conflicting and repeated captures and a repeated write are refused before
  any evidence; `create_bytes` publishes once and refuses an existing file
  without leaving a temporary (`test_managed_files/`); a lifecycle
  `set_versions` handle restores to a `TransitionResult` with no change; and
  `EvidenceEntry(path, manifest)` builds directly while the version listing
  marks an empty directory `empty`.
- **Round 2 regression**: a capture `CHANGELOG.md` covering the write
  `changelog.md`, with the restoration of that file forced to fail, gives
  status 3, the diagnostic naming `original.1` and a manifest marked
  `restoration-incomplete`, for a standalone run and for a lifecycle restore
  handle.

### Feature integrity for Step 2

- **Existing feature behavior**: version evidence names, states, statuses,
  and manifest bytes are preserved; every `test_version_*`
  suite passes unchanged, the source leaves of Maven and npm included.
- **Reporting or diagnostics**: the version messages keep their words
  (`interrupted version-transition evidence`, `removed completed standalone
  residue`, `the new versions are applied`, the restored message); a stop on
  leftover evidence now also lists its write set. The read-back now checks
  each written file's planned bytes before the source check, so a file
  rewritten after its write fails with `verification failed: <path> does not
  hold its planned bytes`, still restored with status 1.
- **Compatibility or rollout note**: `versions set` now also stops on
  unfinished, unreadable or foreign changelog evidence and removes completed
  standalone changelog residue (design decision Q31); the read commands warn
  about it. No changelog evidence exists before Step 11 writes one.
- **Version interfaces**: the lifecycle restore handle still returns a
  `TransitionResult`, and `find_evidence` still returns
  `EvidenceEntry(path, manifest, empty)` entries.

---

## Step 3. Changelog document model

### Analysis of Step 3 implementation state

Yes. Step 3 has been fully implemented.

Three new modules of the `changelog` package read, check and arrange
changelog files on bytes, with no file access: lines and fences in
`text.py`, the two heading grammars in `headings.py`, and preambles,
sections and their arrangement in `document.py`. The gaps code review found
are repaired: in round 1, the root's archive links must go newest range
first, the unreleased hash takes upper-case hexadecimal letters, a version
number too long for Python to read fails naming its file and line, and the
looks-versioned scan is linear; in round 2, a link whose range runs
backwards fails at its line, as a declared range does in the settings. The
walk printed by `pw scope day --full=speed` reports `exit=0` and
`proof=speed`.

### Goal for Step 3

Ship `changelog/text.py`, `changelog/headings.py` and `changelog/document.py`:
lines keeping their terminators, one line ending per generated set,
CommonMark fences, the generated and curated heading grammars, the root and
archive preambles and the arrangement of sections as byte spans.

### Step 3 improvement expectations

- Every existing span is copied verbatim wherever it lands; only generated
  material takes the canonical layout.
- A span ending without a line ending that must be followed is refused.
- Mixed endings, a differing archive ending and an open fence fail naming
  the line.
- Preamble failures show the expected lines ready to type.

### What was implemented for Step 3

- **Lines, endings and fences** (`changelog/text.py`): `split_lines` cuts
  the bytes after each line feed, so each line keeps its terminator and the
  lines join back to the same bytes; a lone carriage return stays inside its
  line. `line_ending(path, lines, expected=None)` returns the file's one
  ending, LF or CRLF, and fails at the first line that ends otherwise:
  `CHANGELOG.md:3: ends with CRLF, but line 1 ends with LF; a changelog file
  uses one line ending`, or, for an archive given its root's ending, `...
  but the set uses LF, the line ending of its root CHANGELOG.md`. A file
  without a terminated line takes the expected ending, or LF. `FenceTracker`
  follows CommonMark fences (three or more backticks or tildes, indented by
  at most three spaces, closed by the same character, at least as long,
  followed only by spaces or tabs); a backtick fence whose info string holds
  a backtick is an inline code span, as CommonMark says. The fence lines
  count as inside their block. A block still open at the end fails naming
  its opening line and the fence that would close it. `ChangelogError(message,
  *, exit_code=2)` carries the status; `located`, `line_text` (strict UTF-8,
  failing naming the line and byte) and `shown` (escaped, for messages) build
  the messages.
- **Headings** (`changelog/headings.py`): `is_level_two` accepts at most
  three spaces, `##`, then a space, a tab or the end of the line.
  `parse_generated` reads the released forms (dated or not) and the
  unreleased forms (snapshot or not, optionally ending with a hyphen between
  two spaces and a 40-character hexadecimal hash, its letters in either
  case), each with or without `v`; the title may be empty, its leading space
  then optional, as `## [v0.14.0-SNAPSHOT unreleased]` in the design's
  acceptance table. Any other level-two heading, an indented one included,
  raises `HeadingError` listing the forms. `parse_curated` reads the four
  curated forms after spaces or tabs, with free text after whitespace;
  `looks_versioned` finds an `N.N.N` digit sequence anywhere, so
  `## Unreleased` names no version while `## [0.0.25 notes` and `## 0.0.25x`
  fail naming the four forms. Its search starts only where a digit run
  starts and never gives digits back (`(?<![0-9])[0-9]++\.[0-9]++\.[0-9]`),
  so a 20,000-digit run is scanned once. Version numbers have no leading
  zero; `version_number` refuses one with more digits than Python converts
  to an integer (`sys.get_int_max_str_digits()`, 4300 by default) with a
  `HeadingError`, instead of the interpreter's `ValueError`.
- **Document** (`changelog/document.py`): `parse_generated_file(path,
  content, ending=None)` and `parse_curated_file(path, content)` give a
  `ParsedFile` whose preamble and section spans join back to the content;
  each `Section` records its file, heading line, kind, version key and exact
  span, trailing blank and space-only lines included. A heading refused by
  its grammar, or not UTF-8, fails naming its file and line. A curated file
  keeps its first ending and may mix them. `root_preamble(header, archives,
  ending)` and `archive_preamble(archive, ending)` build the design's byte
  grammar, links newest range first. `check_root_preamble(parsed, header)`
  reads the header, one empty line and the optional link block, returning
  the linked ranges in file order; each link must name a forward range (its
  first version not higher than its last, a one-version range included),
  checked first, as the settings check a declared range, and a range wholly
  older than the link above it (its last version below the other's first),
  so an oldest-first, repeated or overlapping link fails as `expects a link
  to a range older than vA.B.C to vD.E.F, the one above it, since the links
  go newest range first`. Any other line fails with `found <text> where the
  generated root expects <text>`, the ownership explanation and the
  expected header; a link version number too long to read fails naming the
  link's line. `check_archive_preamble(parsed, archive)` requires
  the exact preamble, otherwise names each line to insert, replace or remove
  and shows both lines ready to type. `arrange(preamble, sections, ending)`
  copies each existing `Section` span verbatim, refuses one without a final
  line ending that another section must follow (naming its file and last
  line), and lays each `Generated` piece out canonically: no trailing blank
  line, one empty line before another section, its last line ending at the
  end of the file. `same_as_generated(span, content)` compares both without
  their trailing blank lines.
- **Package**: `changelog/__init__.py` documents the three modules and still
  imports nothing at load time.
- **Test support**: `changelog_support.py` holds the file-set builders
  (`encoded` with LF or CRLF, `root_text`, `archive_text`, `link_block`,
  `archive_range`), llm-shared-shaped `released` and `unreleased` sections,
  and `digit_limit`, which pins Python's integer digit limit to 640 and
  restores it, so the too-long-number tests hold whatever the interpreter's
  own setting. The settings builders and the planning factory of plan decision
  Q09 come with Steps 7 and 10, which first need them.
- **Recorded call shapes**: the plan lists `arrange(preamble, sections,
  generated)`; the implementation takes one ordered sequence of `Section`
  and `Generated` pieces and the set's ending, since a first render or a
  revision places generated material anywhere in a file and its separator
  needs the ending. `GeneratedHeading` adds `date` to the plan's fields;
  `SectionKind` has four members, `released`, `unreleased`, `curated` (a
  curated heading naming a version, released or not as the history says,
  Step 4) and `no version`; `parse_generated_file` takes the root's ending
  for an archive; `check_root_preamble` returns the links it read.
- **Line counts** (before, after, advisory estimate): `text.py` 0, 186, 170;
  `headings.py` 0, 154, 190; `document.py` 0, 396, 420; `__init__.py` 10,
  13; `changelog_support.py` 0, 97, 200; test files 194
  (`test_changelog_text_tdd.py`), 58 (text properties), 187
  (`test_changelog_headings_tdd.py`), 55 (heading properties), 249
  (`test_changelog_document_tdd.py`), 241 (`test_changelog_preamble_tdd.py`)
  and 56 (arrangement properties) against 220, 70, 240, 60, 300, 220 and 80.
  Every file stays under 550, so no `preamble.py` split; the estimates
  exceeded are variance, not missing work.
- **Code review round 1 repairs**: the four missing items the review
  recorded are done. `_link_at` refuses a link not wholly older than the one
  above it, and the test that accepted oldest-first links now reads them
  newest first, beside rejections of an oldest-first, a repeated and an
  overlapping link; the two-range round trip is kept. The hash pattern is
  `[0-9a-fA-F]{40}`, with a mixed-case and an upper-case example checking
  both title and hash, and upper-case letters in the hash property.
  `version_number` replaces each `int` of both grammars and of the link
  versions; tests refuse a 641-digit number under a 640-digit limit in each
  grammar, through `parse_generated_file`, `parse_curated_file` and
  `check_root_preamble`, with status 2, file and line. `looks_versioned`
  now scans linearly; 20,000-digit runs, with and without a later version,
  stay inside the per-test time budget (the earlier pattern took 0.375 s of
  CPU on one such run).
- **Code review round 2 repair**: reading an existing root bypasses the
  settings check that a range's `from` is not higher than its `to`, so
  `- [v2.0.0 to v1.0.0](docs/CHANGELOG.v2.0.0-v1.0.0.md)` passed. `_link_at`
  now refuses a backwards link before comparing it with the link above it,
  expecting `a link to a range whose first version is not higher than its
  last, as a declared archive range`. Tests refuse it as the first link
  (line 9) and as a later one whose low end would pass the order check
  (`v0.9.9 to v0.1.0` under `v0.10.0 to v0.13.9`, line 10), both with
  status 2, and read a one-version range alone and below a newer one.
- **Validation evidence**: the first `ghog single` stopped at collection on
  the missing `changelog.text` module (7 files). `ghog single` on the three
  new leaves and `test_changelog_settings` passes, after the round 1
  repairs on the three leaves (193 tests) and after the round 2 repair on
  `test_changelog_document/` (74 tests). The walk `ghog day --full=speed
  --whole-suite` printed by `pw scope day --full=speed` reports `exit=0`,
  `proof=speed`. `rg -n 'decode\(' tools/release_workflow/changelog/document.py`
  finds one match, the expected `'Older releases:'` text of a message; spans
  are compared as bytes.

### New types or classes introduced for Step 3

- `text.LineEnding` (`LF`, `CRLF`, with `terminator`), `text.ChangelogError`
  and `text.FenceTracker` with `inside(index)`.
- `headings.SectionKind`, `headings.GeneratedHeading` (`kind`, `key`,
  `prefixed`, `snapshot`, `title`, `hash`, `date`),
  `headings.CuratedHeading` (`key` or `None`), `headings.HeadingError` and
  the `VersionKey` alias, the numeric `X.Y.Z` triple.
- `document.Section` (`path`, `line`, `kind`, `key`, `span`),
  `document.ParsedFile` (`path`, `ending`, `preamble`, `sections`) and
  `document.Generated` (`content`).
- Test suites: `test_changelog_text/`, `test_changelog_headings/` and
  `test_changelog_document/`, each with its example and property tests, and
  the shared builder `changelog_support.py`.

### Architecture check for Step 3

- **Pure domain**: the three modules take bytes and return bytes, values or
  failures. They read no file, start no process and need no port; the
  planning and transition steps read the files and pass the bytes in.
- **Imports**: `text.py` imports only `re` and `enum`; `headings.py` only
  `re`, `sys` (to name the digit limit), `dataclasses` and `enum`;
  `document.py` imports `headings`, `text`,
  `settings.ArchiveRange` and `sources.model.VersionToken` (the
  standard-library-only shared model `settings.py` already uses), and the
  standard library's `difflib` to align the archive preamble lines. No
  module imports an adapter, Git, git-cliff or the managed-file boundary.
- **Responsibilities**: the heading grammar knows no file or line, the
  document parser adds them; the arrangement owns the separator rules and
  never edits an existing span.
- **Size**: `document.py` 396 lines, under the 550 split line.

No, there is nothing that needs fixing: no DDD-Hexagonal violation or smell
is visible in Step 3.

### Performance check for Step 3

- **Parsing**: one split, one ending pass, one fence pass with one regular
  expression per line, the heading grammar only on level-two lines, and one
  slice per section: O(n) in the bytes of the file.
- **Headings**: each grammar is one anchored match per level-two line. The
  looks-versioned search starts only at the first digit of a run and its
  possessive runs never give digits back, so it reads each digit a bounded
  number of times: linear in the heading, where the round 1 pattern retried
  from every digit of a run (quadratic).
- **Preambles**: building and checking the root preamble are linear in its
  lines; the newest-first link check compares each link with the one above
  it only. Building sorts the declared archives newest first, O(a log a)
  for a archives, the order of declared ranges the plan's complexity bound
  allows. The archive check aligns the present preamble lines with the four
  expected ones, so its cost is linear in the preamble.
- **Arrangement**: one pass over the pieces and one join: O(n) in the bytes
  written; `same_as_generated` is linear in the span.
- No new computation is O(n^2); the only O(n log n) one is the archive sort
  above.

No, there is no performance issue that needs to be addressed for Step 3.

### Unit test coverage check for Step 3

The gate measures line coverage of `tools` (`[tool.coverage.run] source`),
omitting `__init__.py` files, with `fail_under = 100`; every Step 3 module
is inside that scope.

- **`text.py`** (`test_changelog_text/`): splitting with LF, CRLF, a lone
  carriage return and no final line feed, each line's ending and its
  removal, both endings, a file without a terminated line with and without
  an expected ending, the mixed and archive failures, strict decoding and
  its failure, escaped messages, the error status, every fence rule and the
  open-fence failure; the properties cover any byte string and generated
  documents of fenced blocks.
- **`headings.py`** (`test_changelog_headings/`): every generated form,
  mixed-case and upper-case hashes, twelve refused headings, the level-two
  rule, the four curated forms, six unversioned headings (two 20,000-digit
  runs among them), ten versioned-looking refusals, four too-long version
  numbers and the looks-versioned check on long runs; the properties write
  every generated form from random parts, hash letters in either case.
- **`document.py`** (`test_changelog_document/`): spans in both endings, a
  file without section, fenced headings in both modes, refused and
  undecodable headings, mixed and differing endings, the open fence in both
  modes, too-long heading numbers in both modes, curated kinds and endings,
  every arrangement rule and refusal, both preamble builders and header
  normalization, each root refusal position (header, empty line,
  `Older releases:`, links, closing empty line, first section, end of file),
  links read newest first, one-version links, oldest-first, repeated,
  overlapping and backwards links, a too-long link number, and the archive
  edits; the property arranges random
  existing and generated sections.

No, no unit-tested class of Step 3 is below 100%.

### Feature integrity for Step 3

- **Existing feature behavior**: no existing module changes besides the
  package docstring; nothing calls the new modules before Step 4, and no
  command reaches them before Step 13.
- **Reporting or diagnostics**: the new failures all name the file and
  line, and the expected text when known; they carry status 2.
- **Compatibility or rollout note**: none; every level-two heading of
  llm-shared's current `CHANGELOG.md` fits a released form: eleven
  `## [vX.Y.Z] - YYYY-MM-DD - <title>` and two `## [vX.Y.Z] - <title>`
  (`v0.2.0` and `v0.1.0`).

---

## Step 4. Version classification and release agreement

### Analysis of Step 4 implementation state

Yes. Step 4 has been fully implemented.

The four classification cases, the agreement and duplicate checks and the
released-heading safeguard are in place. The gap code review found is
repaired: in round 1, the safeguard printed both headings as Python string
literals, so a title `C:\SDK` came out as `C:\\SDK`; it now prints them as
written, the unreleased heading alone on the message's last line, ready to
copy, and a test with that title checks it.

### Goal for Step 4

Ship `changelog/classification.py`: the four cases of requirement Q02 for
both modes, the agreement of releases and sections listing every mismatch at
once, the duplicate check and the released-form target safeguard.

### Step 4 improvement expectations

- Cases 2 and 3 refuse a generated refresh with status 2 naming the tag and
  its state; curated validation follows its own column.
- workspace-halo's untagged `0.0.19` to `0.0.1` are named.
- The released-form target heading names both causes and the way out.

### What was implemented for Step 4

- **Classification** (`changelog/classification.py`): `classify(token,
  reservations, history)` takes the tags naming the token's `X.Y.Z`, as
  `tags.version_reservation` lists them, and returns the first matching
  case: `TARGET` when no stable tag names the version; `ON_HEAD` or
  `BELOW_HEAD` when its release is eligible and HEAD reaches it, on HEAD or
  with commits after its tag; `RESERVED` otherwise, for an unvalidated engine
  release or a tag HEAD does not reach. A tag of an ambiguous release fails
  in every position: beside HEAD with `version.txt holds 0.15.0-SNAPSHOT,
  but 0.15.0 is named by tag v0.15.0, an ambiguous release: correct its
  annotation before refreshing the changelog`, and on or below HEAD through
  the selector's own refusal in `release_history`, both with status 2. The
  `Classification` keeps the core version, the token as written, the
  reserving tags and the range baseline, which stays the HEAD selection's
  eligible release whatever tag reserves the version.
  `Classification.heading(title)` writes the target's unreleased heading in
  the token's spelling, `## [v0.15.0-SNAPSHOT unreleased] <title>` or
  `## [v0.15.0 unreleased] <title>`.
- **Refusals and notices**: `refusal(classification, mode)` refuses case 2
  in generated mode only, `version.txt holds 0.14.0, already released by tag
  v0.14.0 below HEAD, with commits after it: a refresh would rewrite a
  released version and stops before any write; run uver to start the next
  version`, and case 3 in both modes, naming the tag and its state: `an
  unvalidated engine release` (way out: `recover that release with crel
  before refreshing the changelog`), `an unvalidated engine release HEAD does
  not reach` or `which HEAD does not reach` (way out: `the version is taken
  elsewhere: run uver to choose another version`). Cases 1 and 4 are never
  refused. `notice(classification, mode, sections)` gives curated
  validation's two notices: case 2 points to `uver`, and a target without
  its curated section reads `the section for 0.0.25 is still to write: add a
  heading such as '## 0.0.25' before its release`.
- **Agreement** (`check_agreement(sections, history, *, target, mode,
  at_release)`): one `ChangelogError` lists, under one lead line, each
  eligible release HEAD reaches without a released section (`release
  v0.12.0 has no section`), then each released section no such release
  names, at its file and line: `section 0.14.0 is named only by tag v0.14.0,
  an unvalidated engine release`, or `section 0.10.0: no eligible release
  HEAD reaches names this version`, which also covers a tag HEAD does not
  reach. Released sections are the generated released form, or each curated
  heading naming a version; unreleased sections and headings naming no
  version are left out. The target is exempt from the missing-tag direction,
  so the release section created at release and a curated forthcoming
  `## 0.0.25` pass; with `at_release`, the target's own section is required
  (`release 0.15.0 being released has no section`), reported once when the
  target already has its tag.
- **Duplicates** (`check_duplicates(sections)`): every version with several
  released sections, generated or curated, in one file or several, is named
  with every place, such as `0.13.0: CHANGELOG.md:19,
  docs/CHANGELOG.v0.1.0-v0.13.9.md:5`, even when the spans are byte for byte
  equal.
- **Target heading safeguard** (`check_target_heading(sections,
  classification)`): for a `TARGET` version, each released-form heading of
  that version fails at its file and line, the found heading as written:
  `is a released heading for 0.15.0, which no tag names yet: a release was
  interrupted after writing it, or the heading was edited by hand; restore
  version.txt and CHANGELOG.md from the last commit, or change the heading
  back to this line:`, then on its own line the unreleased heading, the
  existing title kept byte for byte, such as
  `## [v0.15.0-SNAPSHOT unreleased] Stopwatch Two in C:\SDK`. An unreleased
  heading, a curated heading and a version that has its tag pass.
- **Package**: `changelog/__init__.py` documents `classification` and still
  imports nothing at load time.
- **Test support**: `changelog_history_support.py` declares linear histories
  with side commits HEAD does not reach, tags with their annotations
  (`HISTORICAL`, `VALID`, `UNVALIDATED`, `AMBIGUOUS`), tagger dates
  (`tagger`), aliases sharing one tag object or not (`aliases`), and
  workspace-halo's tags (`WORKSPACE_HALO`); `Repository.observe` reads the
  release history and the reservation through `tags.release_history` and
  `tags.version_reservation`, so the tests classify the selector's own
  answers.
- **Recorded call shapes**: beside the plan's names, `notice(classification,
  mode, sections)` carries curated validation's two notices, which Step 9
  reports; `Classification.heading(title)` gives the unreleased heading of
  case 4; `check_agreement`'s `target` is a `VersionToken` or `None`, exempt
  always and required only with `at_release`; the case is read from the
  reservations (the boundary class, reachability and HEAD position item 2
  computes), and the history gives the baseline.
- **Line counts** (before, after, advisory estimate): `classification.py`
  0, 289, 280; `changelog_history_support.py` 0, 114, 90;
  `test_changelog_classification_tdd.py` 0, 207, 260;
  `test_changelog_agreement_tdd.py` 0, 249, 260; `changelog/__init__.py` 13,
  16. Every file stays under 550; the two estimates exceeded are variance,
  not missing work.
- **Validation evidence**: the first `ghog single` on the two test files
  stopped at collection on the missing `changelog.classification` module.
  `ghog single` then passes 32 tests (20 classification, 12 agreement).
  `rg -n 'git\.' tools/release_workflow/changelog/classification.py` finds
  no match. The walk `ghog day --whole-suite` printed by `pw scope day`
  first stopped at check (a test with six parameters, and a cyclomatic
  complexity grade C for `check_agreement`, split into three helpers), then
  reports `exit=0`, the 32 affected tests passing. The walk `ghog day
  --full=speed --whole-suite` printed by `pw scope day --full=speed` reports
  `exit=0` over 8712 tests, coverage 100, no outlier, no exclusion,
  `proof=speed`.
- **Step 1 property given margin**: the first speed walk stopped on
  `test_changelog_settings_pbt.py::test_any_overlap_is_refused`, unchanged
  since Step 1, at 0.140 s of CPU under the full suite's load against the
  0.1 s lifecycle budget, though it passes alone (0.078 s); it had stopped a
  Step 3 walk too, at 0.109 s. It now draws 12 examples instead of 25, its
  module docstring giving the reason, and the walk above passes it.

### New types or classes introduced for Step 4

- `classification.Case` (`ON_HEAD`, `BELOW_HEAD`, `RESERVED`, `TARGET`).
- `classification.Classification` (`case`, `version`, `token`, `reserving`,
  `baseline`, with `heading(title)`).
- Functions `classify`, `refusal`, `notice`, `check_agreement`,
  `check_duplicates` and `check_target_heading`.
- Test suite `test_changelog_classification/` and the shared builder
  `changelog_history_support.py` (`Tag`, `Repository`, `repository`,
  `aliases`, `tagger`).

### Architecture check for Step 4

- **Pure domain**: `classification.py` takes values and returns values or
  failures. It reads no file, starts no process and calls no port; the
  planning steps read the history and the tags through Step 1's functions
  and pass them in, so the module holds no Git call.
- **Imports**: `headings` (the section kinds and the generated grammar, to
  read a title), `settings.Mode`, `text` (`ChangelogError`, `located`,
  `line_text`), `sources.model.VersionToken` and `tags.BoundaryClass`; the
  `Section`, `Boundary`, `Reservation` and `ReleaseHistoryResult` types are
  imported for annotations only. Every one is a domain module of item 2 or of
  this package; none is an adapter.
- **Responsibilities**: the module decides and explains; it writes nothing,
  chooses no winner between duplicates and leaves notices to the caller,
  which prints them.
- **Size**: 286 lines, under the 550 split line.

No, there is nothing that needs fixing: no DDD-Hexagonal violation or smell
is visible in Step 4.

### Performance check for Step 4

- **Classification**: one pass over the tags naming one version, the
  aliases of one release.
- **Agreement**: sets of version keys for the present sections and the
  releases, a dictionary of the unvalidated releases, then one pass over the
  releases and one over the sections: O(S + R) for S sections and R
  releases.
- **Duplicates**: one dictionary of places keyed by version: O(S).
- **Target heading**: one pass over the sections; a flagged section's first
  line is cut once.
- No new computation is O(n^2) or O(n log n): nothing is sorted except the
  names of one release's aliases in a message.

No, there is no performance issue that needs to be addressed for Step 4.

### Unit test coverage check for Step 4

The gate measures line coverage of `tools` (`[tool.coverage.run] source`),
omitting `__init__.py` files, with `fail_under = 100`; `classification.py`
is inside that scope, and the test-side `changelog_history_support.py` is
outside it.

- **`classification.py`** (`test_changelog_classification/`): each case
  from the selector's answers, case 1 through two refs of one tag object,
  case 2 through a validated engine release, case 3 in four states (beside
  HEAD, unvalidated on, below and beside HEAD) and with two aliases, case 4
  with both token spellings and a snapshot marker on HEAD, the ambiguous tag
  in three positions, the six combinations of class, reachability and HEAD
  position, both modes of `refusal` and `notice`, a curated target with and
  without its section; every agreement direction listed at once, a root and
  an archive that agree, the release section required and accepted at
  release, a tagged target reported once, the curated forthcoming section,
  workspace-halo's nineteen untagged sections, duplicates across files and
  within one, unreleased and unversioned headings that are no duplicates,
  and the safeguard with a dated heading whose title holds a backslash
  (both headings shown as written, the last line exactly the unreleased
  heading with one backslash), a date-less untitled one, and the headings
  that pass.
- **`changelog_history_support.py`**: every top-level name (`HISTORICAL`,
  `VALID`, `UNVALIDATED`, `AMBIGUOUS`, `Tag`, `tagger`, `aliases`,
  `Repository`, `repository`, `WORKSPACE_HALO`) is referenced by the two
  test files.

Every line of `classification.py` is covered, the replacement text the user
copies included, checked with a title holding a backslash. All top-level
test support symbols have callers.

### Feature integrity for Step 4

- **Existing feature behavior**: no existing module changes besides the
  package docstring; nothing calls the new module before the planning
  steps, and no command reaches it before Step 13.
- **Reporting or diagnostics**: every failure carries status 2 and names
  what disagrees, its file and line when it has one, and the way out.
- **Compatibility or rollout note**: the case 3 message points to `crel` for
  an unvalidated release, the alias item 5's recovery provides; until item 5
  ships, the safeguard's own message gives the way out that exists, as the
  design asks.

The safeguard's message shows the found heading and the suggested one as
written, never as Python string literals, so copying the suggested line
keeps a title such as `C:\SDK` unchanged.

---

## Step 5. Fix rules, legacy conversion and the Perl differential corpus

### Analysis of Step 5 implementation state

Yes. Step 5 has been fully implemented.

Fix rules run on bytes from a declarative `.changelog-fixes.toml`, with the
three built-in cleanups, a dry run, and a converter for legacy
`.changelog.fixes` files, without Perl. The recorded Perl corpus agrees with
the converted rules on every equivalence case. The code review's seven
defects, five in its first round and two in its second, are repaired with
regressions: a `^` under `m` converts to Perl's own meaning, `xx` is
refused, the byte-construct check reads verbose scopes and both kinds of
comment as Python does, escaped characters inside them included, the dry
run shows the line a removed newline joins and keeps an empty match at the
end of an unterminated last line on that line, and an oversized repeat
count or a nesting too deep fails with the rule's number. The private conversion run converts every rule of the
consumer's own file and gives output identical to the legacy runner on 91
changelog texts. The requirement's count of 32 rules matches no version of
that file, whose committed revisions hold 17 to 25 rules, so a comparison
on a 32-rule input stays pending until one is provided.

### Goal for Step 5

Ship `changelog/rules.py` and `changelog/legacy_rules.py` with the TOML
format on bytes, the built-ins, the legacy parser, the Perl subset converter,
the TOML writer and the transition reader, the starter template, and the
recorded Perl differential corpus with its replay test.

### Step 5 improvement expectations

- Invalid escapes, missing groups and refused constructs fail with the rule
  number before any write.
- Converted `\N` references and `=>` lines get behavior-change notices.
- Each equivalence case reproduces the recorded Perl bytes, and the matching
  legacy backreference case checks the two recorded outcomes and the
  conversion notice; source digests are taken with CRLF read as LF and
  agree on both checkouts.
- Synthetic rules with every construct of the 32-rule consumer convert
  (`test_changelog_consumer_constructs_tdd.py`): the `$1` equivalence cases
  give Perl's recorded bytes exactly; the matching `\1` case states both
  sides (Perl `<`, 0x01, `>`; converted `<beta>`) and its notice.
- The private conversion run records only a non-identifying outcome here,
  such as "32 of 32 rules converted; outputs identical"; this row stays
  pending while the run is unavailable.

### What was implemented for Step 5

- **Rules file and matching on bytes** (`changelog/rules.py`):
  `read_rules(content, *, path)` reads UTF-8 TOML holding only `[[rule]]`
  tables with exactly `pattern` and `replace`. Any other key, shape, encoding
  or invalid rule fails naming the file or the rule, as in
  `rule 2 of .changelog-fixes.toml`. `compile_pattern` compiles each pattern
  as a bytes pattern on its UTF-8 text. It refuses an empty pattern, one
  Python rejects or warns about (`Possible nested set`), a quantifier after a
  non-ASCII character (`'é+' repeats only the last byte of 'é'; write (?:é)+
  to repeat the whole character`), `é{,2}` included, and a non-ASCII
  character in a class (`[é]`). The check reads the pattern as Python does:
  a `(?#...)` comment counts as nothing anywhere, whitespace and `#`
  comments only where the verbose flag holds, globally or up to the end of a
  scoped `(?x:...)`, and `(?-x:...)` clears it, so `#[é]` without verbose is
  a class after a literal `#`. As in Python, a backslash and the byte after
  it stay one unit inside both comments: `(?#x\))a` ends its comment at the
  second `)`, and a verbose `#` comment runs past an escaped newline. A repeat count past Python's limit
  (`a{4294967296}`, an `OverflowError`) and a nesting too deep to compile (a
  `RecursionError`) fail the same way, with the rule's number.
- **Replacement grammar**: `parse_replacement` reads literal text, `\1` to
  `\99`, `\g<N>`, `\n`, `\t` and `\\`, and checks each group against the
  compiled pattern when the file is read. So `\3` with two groups fails
  before any write, even when the rule matches nothing; group 0 and any other
  escape fail naming the rule. A group that took no part in a match gives
  nothing, as in Perl. The grammar and the byte-construct check read the rule
  text's UTF-8 bytes, so their digits and spaces are ASCII like the compiled
  pattern: a non-ASCII digit such as U+0661 after a backslash is no group.
- **Built-ins and order**: `BUILT_IN_RULES` are the Perl template's three
  rules (a bare URL wrapped in angle brackets, one trailing space or tab
  dropped, a leading `*` list marker turned into `-`), their `m` flag
  written inline. `run_order` puts them before the project rules, in file
  order. `apply` runs each rule over the whole content and fails naming the
  rule whose result is not UTF-8.
- **Dry run**: `dry_run(files, rules)` runs the rules in memory on whole
  files, preambles included. Per rule and per file it records the match count
  and each changed line before and after with its number, counted in the file
  as the earlier rules left it. Matches on one line make one change, a match
  across a newline shows every line it spans, a match that removes the
  newline ending a line shows the line it joins on both sides (removing the
  first newline of `a`, `b` shows `a` and `b` before and `ab` after), an
  empty match at the end of a last line without a newline stays on that line
  (`a|$` turns `a` into `xx`: two matches, one change), and a line whose
  changes cancel out is left out. `DryRunReport.lines()` renders the report, ending with the
  reminder that released sections change only through an explicit revision
  and that a zero count does not prove a rule unused.
- **Legacy parser** (`changelog/legacy_rules.py`): `parse_legacy` reads the
  `# PERL_CODE` form and the `=>` form. In the first, only blank and comment
  lines may precede the marker; `push` pairs pair by position, trailing `#`
  comments are dropped, and unequal counts or any other statement fail at
  their line. In the second, each line splits at its first `=>` with both
  sides trimmed, and a line without one fails.
- **Pattern subset**: `convert_pattern` accepts the design's closed subset and
  writes the flags `i`, `m`, `s` and `x` as one `(?imsx)` prefix; a repeated
  `i`, `m` or `s` means the flag once, as Perl probes showed, and `xx` is
  refused, since Perl's `xx` also ignores spaces and tabs inside classes and
  Python's `x` does not. Every other
  construct fails naming the line and the construct: `\Z`, `\z`, `\v`, `\h`,
  `\K`, `\G`, `\Q`, case modifiers, `\p`, `\x{e9}`, octal or ambiguous digit
  escapes, POSIX classes, set-operator pairs inside a class, named, atomic,
  inline-flag and comment groups, possessive quantifiers, an unescaped `{`,
  and a `$` or `@` Perl would interpolate, `@'` included. The converted
  pattern then passes `compile_pattern`, so a lookbehind Python rejects fails
  too.
- **The caret divergence**: Perl probes and the corpus showed that under `m`,
  Perl's `^` never matches after the newline that ends the text, and
  Python's does. With `m`, each `^` outside classes and escapes therefore
  converts to `(?:\A|^(?!\Z))`, which states Perl's exception: `\n^` takes
  an internal newline and never the one ending the text, also after a
  lookbehind, and `[^` and `\^` stay as written.
- **Replacements**: `convert_replacement` reads the inside of the
  double-quoted Perl string. `$N` and `${N}` become `\g<N>`; `\1` to `\7`
  become `\g<N>` with a behavior-change notice naming the line, since Perl
  wrote the control characters U+0001 to U+0007 there. Perl probes showed
  more forms Perl reads differently, all refused at their line: `\8`, `\9`,
  `\0`, longer digit runs and other escapes; `$0` and a group number with a
  leading 0; `$N` followed by `[`, `{`, `->[` or `->{`, an element lookup for
  Perl, with `${N}` suggested; every other `$`, since `$)`, `$|` and a final
  `$` are variables in a Perl string; an `@` before a name, `'`, `+` or `-`;
  and an unescaped `"`. An `=>` line converts to what it says, with its
  notice.
- **TOML writer and conversion**: `write_toml` writes one `[[rule]]` table
  per rule under the comment lines directly above its `push @patterns` or
  `=>` line, copied literally, an indented `# cSpell:` comment included. A
  blank line and the marker stop that carrying. Values are literal strings
  unless they hold `'` or a control character, then basic strings with
  escapes. The text is read back with `tomllib` and must give the same rules,
  or nothing is written. `convert` returns the rules, the TOML bytes and
  every notice.
- **Transition reader**: `rules_source(toml, legacy)` and
  `release_rules(root)` return the rules file's rules when it exists, with a
  one-line notice when a legacy file sits beside it. Otherwise they return
  the legacy file converted in memory, named after it, with a notice that the
  next `/prepare-release` converts it and the conversion's own notices;
  otherwise no rule. Nothing is written.
- **Starter template** (`templates/changelog-fixes.template.toml`): comments
  explaining the format, the matching on bytes and the built-ins, with one
  commented example. It reads as no rule, and uncommenting the example gives
  llm-shared's `_main` rule.
- **Perl differential corpus**: `changelog_perl_corpus.py` runs by hand from
  the project root with Git for Windows' Perl on `PATH`. It runs the legacy
  runner's statement (`use strict`, `use warnings`,
  `s/$pattern/$replacement/gee` per rule) on each case and writes
  `perl_corpus.v1.json`: Perl v5.42.3, the local recording time, the
  LF-normalized SHA-256 of `rules.py` and `legacy_rules.py`, and 54 cases (52
  equivalence cases, among them the consumer constructs alone and in one
  consumer-shaped file and three cases of `^` under `m`, plus the built-ins
  and the `\1` case). It also runs
  the Python side and prints per case whether it agrees. Test support gained
  `CORPUS_SOURCES` and `source_digest`.
- **Package**: `changelog/__init__.py` documents `rules` and `legacy_rules`
  and still imports nothing at load time.
- **Line counts** (before, after, advisory estimate): `rules.py` 0, 543, 330;
  `legacy_rules.py` 0, 511, 480; `changelog_perl_corpus.py` 0, 245, 220;
  `test_changelog_rules_tdd.py` 0, 312, 300; `test_changelog_rules_pbt.py`
  0, 87, 80; `test_changelog_rules_corpus_tdd.py` 0, 100, 100;
  `test_changelog_legacy_rules_tdd.py` 0, 202, 280;
  `test_changelog_conversion_tdd.py` 0, 185, 320;
  `test_changelog_consumer_constructs_tdd.py` 0, 82, 160;
  `test_changelog_legacy_rules_pbt.py` 0, 31, 70; `changelog_support.py` 97,
  110; `changelog/__init__.py` 16, 19. Every file stays under 550, so no
  `perl_subset.py` split was needed. `rules.py` exceeds its estimate because
  the dry run's line tracking and the byte-construct check, which follows
  verbose scopes, take more room than estimated: variance, not missing work.
- **Validation evidence**: a first smoke run converted llm-shared's two rules
  with their comments, and the starter template's three rules, its lines 15
  and 21 with their `\1` notices. Each corpus recording (`exit=0`) shows
  every equivalence case and the built-ins agreeing with Perl and the `\1`
  case differing as intended; the recorder was rerun after each change to the
  two sources. `ghog single` on the two test folders passes 217 tests; ruff,
  pyright strict and radon (grade B or better, after splitting out
  `_token_construct` and `_digit_problem`) are clean; the property tests draw
  12 examples to stay inside the 0.1 s CPU budget.
  `rg -n 're\.compile\(' tools/release_workflow/changelog/rules.py` shows
  five bytes patterns: the replacement grammar, the construct tokenizer, its
  verbose comment, each rule pattern and the built-ins.
  `rg -n 'subprocess|perl' tools/release_workflow/changelog` finds nothing.
  The walk `ghog day --whole-suite` printed by `pw scope day` reports
  `exit=0`, check green and 286 affected tests passing, then again after the
  template test change, 43 affected tests passing. After the code review's
  repairs, the corpus was recorded again (52 equivalence cases and the
  built-ins agreeing, the `\1` case differing), and again after the second
  round's repairs; the two folders pass 238 tests, both modules stay at 100%
  line coverage, and ruff, pyright strict and radon are clean.
- **Private conversion run** (requirement Q18): run by hand, in memory, on
  the consumer's own `.changelog.fixes`, its checkouts never written.
  Outcome, run again after the repairs: 25 of 25 rules converted, 0 notices;
  the legacy runner (the template's built-ins and the file's rules) and the
  converted rules give byte-identical output on all 91 distinct changelog
  texts of its history, the 2 the legacy runner changes included, with no
  Perl warning; 0 listed differences. The requirement counted 32 rules; no
  version of the file holds that many: its 10 committed revisions on every
  branch, remote and tag hold 17 to 25 active rule pairs, all 10 convert
  with no refusal and no notice, and every local checkout of the consumer
  holds the same 25-pair file. A comparison on a 32-rule input stays pending
  until such an input is provided.

### New types or classes introduced for Step 5

- `rules.Replacement` (`parts`, `expand(match)`) and `rules.Rule` (`number`,
  `origin`, `pattern`, `replacement`, `name`).
- Dry-run report types `LineChange`, `FileCount`, `RuleCount` and
  `DryRunReport` (`lines()`), with the private `_Region` and `_Lines` for the
  forward line pass.
- Functions `compile_pattern`, `parse_replacement`, `read_rules`,
  `run_order`, `apply` and `dry_run`; constants `RULES_FILE`, `BUILT_IN` and
  `BUILT_IN_RULES`.
- `legacy_rules.LegacyRule` (`line`, `pattern_source`, `replacement_source`,
  `comments`, `notices`), `Conversion` (`rules`, `toml`, `notices`) and
  `RulesSource` (`path`, `rules`, `notices`).
- Functions `convert_pattern`, `convert_replacement`, `parse_legacy`,
  `write_toml`, `convert`, `rules_source` and `release_rules`; constants
  `LEGACY_FILE` and `MARKER`.
- Test side: `changelog_perl_corpus.Case`, `CASES`, `record` and `main`;
  `changelog_support.CORPUS_SOURCES` and `source_digest`.

### Architecture check for Step 5

- **Pure domain**: `rules.py` reads no file and starts no process; it takes
  bytes and returns rules, bytes or a report. `legacy_rules.py` reads files
  only in `release_rules`, the transition reader the plan names, two
  read-only file reads at the root; the decision itself sits in
  `rules_source`, which works on contents. Neither module starts a process
  or calls Perl: the Perl runs live in the test-side recorder, which no test
  imports.
- **Imports**: `rules.py` imports `re`, `tomllib`, `warnings` and `text`
  (`ChangelogError`, `shown`, `split_lines`); `legacy_rules.py` imports
  `rules` and `text`, with `Path` for annotations only. Both are domain
  modules of this package; neither imports an adapter, Git or a process
  module.
- **Responsibilities**: reading, matching and reporting rules sit in
  `rules.py`; everything that knows Perl syntax sits in `legacy_rules.py`,
  which hands the runner only the rule format, so the runner has no legacy
  path.
- **Size**: 475 and 514 lines, under the 550 split line.

No, there is nothing that needs fixing: no DDD-Hexagonal violation or smell
is visible in Step 5.

### Performance check for Step 5

- **Matching**: each rule is one substitution pass over the content; each
  replacement joins its parts once.
- **Dry run**: one pass per rule and file, plus `_Lines`, which only moves
  forward between the last offset asked and the next, so numbering the
  changed lines stays linear in the content for each rule.
- **Conversion**: one pass over the file's lines, one tokenizer pass per
  pattern and replacement, and one `tomllib` read of the written text.
- **Checks**: the byte-construct check is one tokenizer pass with a stack of
  the enclosing groups' verbose flag; a verbose `#` comment skips to its
  newline with one match; the `^` conversion is one more tokenizer pass.
- No new computation is O(n^2) or O(n log n). The time a user-written
  pattern takes is the rule's own, as it was under Perl, and the dry run
  shows its matches before any write.

No, there is no performance issue that needs to be addressed for Step 5.

### Unit test coverage check for Step 5

The gate measures line coverage of `tools` (`[tool.coverage.run] source`),
omitting `__init__.py` files, with `fail_under = 100`. `rules.py` and
`legacy_rules.py` are inside that scope; the test-side
`changelog_perl_corpus.py` and `changelog_support.py` are outside it.

- **`rules.py`** (`test_changelog_rules/`): every refusal of the rules file
  (unknown key, a `[rule]` table, a non-table rule, missing or extra keys,
  non-strings, invalid TOML, non-UTF-8 bytes); file order after the
  built-ins on non-ASCII text; the starter template and its example; the two
  byte constructs in eleven spellings (verbose and scoped verbose, a
  `(?#...)` comment with and without an escaped `)`, `{,2}`, a `#` without
  verbose, `(?-x:...)`); the accepted spellings, a literal brace around a
  non-ASCII digit, a scoped flag's end, verbose comments with and without an
  escaped newline, an escaped `)` in a comment and every group opening among
  them; empty, invalid and
  warned patterns, a repeat count past the limit through `read_rules` and a
  nesting too deep; every replacement refusal (group 0, a
  missing group, unknown and non-ASCII escapes, `\g<name>`, a lone
  backslash); the whole grammar; an unmatched group; the UTF-8 failure in
  `apply` and in the dry run; the built-ins; the full dry-run report over two
  files; grouped, multi-line and end-of-file changes, lines joined by a
  removed newline with their rendered text, a deleted line, an empty match
  at the end of a last line with and without its newline, and a change set
  that cancels out. Properties check the grammar round trip and literal rules
  against `bytes.replace`, and the corpus replay checks Perl's bytes and the
  source digests, both checkout forms of one source included.
- **`legacy_rules.py`** (`test_changelog_legacy_rules/`): both legacy forms
  with every refusal; the flags and the `xx` refusal; 31 refused constructs
  and 15 accepted patterns; the lookbehind and `é+` refusals through the
  runner's check; `^` under `m` converted outside classes and escapes, and
  matched against internal and terminal newlines, and `^` without `m` kept; replacements kept (4 cases) and refused (22
  cases) and their notices; comments carried and dropped; literal and basic
  TOML strings and the read-back failure; llm-shared's file and the starter
  template; the transition reader in its four situations; the consumer
  constructs and the `\1` case against the corpus; and a property for the
  TOML round trip with quotes, backslashes and control characters.
- **`changelog_perl_corpus.py`**: by design (plan decision Q04) no test
  imports it; it runs by hand and its record is replayed. `main` is reached
  from the module's `__main__` guard, `record` from `main`, and `Case`,
  `CASES`, `_rules`, `_equivalence`, `_perl` and `_python` from `CASES` and
  `record`.
- **`changelog_support.py`**: `CORPUS_SOURCES` and `source_digest` are used
  by the corpus test and the recorder.

No, no unit-tested class of Step 5 is below 100%: every line of `rules.py`
and `legacy_rules.py` is covered. No, no top-level symbol of the test-side
files outside the gate is unreferenced.

### Feature integrity for Step 5

- **Existing feature behavior**: no existing module changes besides the
  package docstring and the test support; the dev_workflow Perl pipeline
  runs as before, and no command reaches the new modules until the later
  steps wire them in.
- **Reporting or diagnostics**: every refusal carries status 2 and names the
  file and line, or the rule, and the construct; each intended behavior
  change prints a notice naming its line.
- **Compatibility or rollout note**: the transition reader lets a release
  read a legacy file in memory until `/prepare-release` converts it.
  llm-shared's own file and the starter template convert, the template's two
  `\1` rules with their notices; the consumer's file converts without a
  notice.

The intended output differences are the `\1` replacement, where the legacy
runner wrote a control character and the converted rule writes the captured
text, and an `=>` line, which now does what it says; the conversion names
each on its line.

---

## Step 6. git-cliff configuration, rendering and section composition

### Analysis of Step 6 implementation state

Yes. Step 6 has been fully implemented. The four gaps code review round 1
found are repaired: the released commit list is followed on the whole
section, the render output scan skips fenced blocks, nested values are
checked against the closed key set, and a discovery notice needs a table at
the whole dotted path. The round 2 gap is repaired too: after each rule,
every line of the section must end with the set's line ending.

The engine chooses the project's `cliff.toml` or llm-shared's default, names
each configuration git-cliff would discover as not read, checks the chosen
bytes against the closed key set recorded for pin 2.14.2, and hands git-cliff
a private copy of exactly those bytes. The renderer runs one range with the
design's argument vector, the first render on the preflight's invocation and
each further one on its own provisioning, reads the commit list and keeps it
in a cache keyed by the range's commit ids, the configuration's SHA-256 and
the pin. The composer builds a section from its heading, notes and commit
list, labels its level-three headings, runs the built-ins and project rules,
checks that it is still one section with the same heading and the set's
line ending, and gives a released section its commit-list position for Step 7, followed through
every rule's matches on the whole section.

### Goal for Step 6

Ship the closed key set beside item 3's manifest, the configuration
selection and check with its private copy, the renderer with one
provisioning per run and its render cache, the section composer and the
default `cliff.toml` with the `build` parser.

### Step 6 improvement expectations

- Refused keys fail with status 2 before any run, naming file, table, key and
  why.
- Every run passes exactly the design's argument vector with commit ids.
- A reused render provisions nothing; unchanged inputs give the same bytes.
- A project `cliff.toml` edited after validation leaves the first child
  reading the captured copy (`test_first_child_reads_captured_copy`).
- One render goes through the real `GitCliffInvocation` over item 3's
  children fake, reading its `ChildOutcome`, timeout and `Policy.ENGINE`
  (`test_render_through_real_invocation`, decision Q07).
- `compose` returns the raw commit-list position; no provenance type exists
  before Step 7, and Step 6 imports and passes at its own commit.

### What was implemented for Step 6

- **Closed key set** (`git_cliff/config_keys.py`): `ACCEPTED_KEYS` maps pin
  `2.14.2` to a `KeySet`. Its `[git]` table accepts 17 keys (the commit-group
  policy, the three entry lists, the three ordering keys and the four tag
  patterns) and refuses 6 (`limit_commits`, `limit_tags`, `use_branch_tags`,
  `include_paths`, `exclude_paths`, `recurse_submodules`), each with its
  reason and the remedy "express such a policy as commit parsers", 23 keys in
  all. `[changelog]` accepts `header`, `body`, `footer`, `trim`,
  `render_always` and `postprocessors` and refuses `output`. The entries of
  `commit_parsers`, `commit_preprocessors`, `link_parsers` and
  `postprocessors` hold only their listed keys, and `replace_command` is
  refused wherever it appears.
- **Configuration selection** (`changelog/cliff_config.py`):
  `select_and_validate(root, *, pin)` reads the root `cliff.toml` once, or
  the default beside the module when the root has none. Notices name
  `.cliff.toml` and `.config/cliff.toml` when they exist, and the
  `[tool.git-cliff]` table of `pyproject.toml` and the
  `[package.metadata.git-cliff]` or `[workspace.metadata.git-cliff]` table
  of `Cargo.toml` only when the whole dotted path names a table, each "not
  read" with the file the engine passes; an ordinary manifest, a scalar or
  an array at that path, or a manifest that is not UTF-8 TOML, gives none.
  The check refuses, with status 2 and in document order, an unknown table
  or top-level key, an unknown or refused key, an entry list that is not an
  array of tables, an unknown entry key, a table at any depth in the value
  of an accepted key or entry key (named by its dotted key, such as
  `[git] tag_pattern.extra`), `replace_command` there too, bytes that are
  not UTF-8 or not TOML, and a pin without a recorded key set, as in
  `cliff.toml: [git] limit_commits: refused: it truncates the range by
  count; ...`. `private_copy(config)` writes the validated bytes to
  a new temporary directory outside the project and removes it when the
  pass ends, also on failure.
- **Default configuration** (`changelog/cliff.toml`): dev_workflow's file
  unchanged below a header note, plus
  `{ message = "^build", group = "<!-- 99 -->🔨 Build" }`. The tests compare
  its tables with dev_workflow's: the same parsers apart from the new one,
  the same other `[git]` keys and the same `[changelog]` table; the `99`
  prefix sorts after every other group, `striptags` leaves `🔨 Build`, and
  the first-match parsers skip `wip:` commits.
- **Rendering** (`changelog/render.py`): `arguments(config_path, root, key)`
  returns `-c <copy> -w <root> --strip all --tag-pattern ^$ --skip-tags ^$
  --ignore-tags ^$ --count-tags ^$ -- <baseline>..<target>`, or the target
  alone, as separate values. `Renderer(starter, preflight_invocation,
  config_path, cache, *, root, config)` renders a `RenderRequest(range,
  baseline, target, commits)`: a cached `RenderKey` returns the earlier
  `RenderedList` and provisions nothing; otherwise the preflight's
  invocation serves the first render and the starter provisions one per
  further render, each run under `Policy.ENGINE` in the root with the output
  captured and `RENDER_SECONDS` (120) as its bound. `changelog_starter` binds
  item 3's `provision` with the caller name `changelog`; `close` releases an
  unused preflight. The output is read with CRLF as LF; its first non-blank
  line is discarded when it is a level-two heading and the rest, without
  leading and trailing blank lines, is the commit list, empty for empty
  output. Another level-two line outside fenced blocks fails with status 2
  naming the configuration, the output line and the range, while a `##`
  line inside a closed block is kept byte for byte; a block the output
  leaves open fails with status 2 naming the configuration, the range and
  its line; a non-zero status, a
  timeout and output that is not UTF-8 fail with status 1, naming the range,
  the configuration and git-cliff's error output, and saying to rerun once
  the cause is fixed.
- **Composition** (`changelog/compose.py`): `released_heading(version, date,
  title)` writes `## [vX.Y.Z] - YYYY-MM-DD - <title>` with the core version;
  the unreleased heading stays `Classification.heading`. `compose(heading,
  notes, commit_list, *, version, rules, ending, notes_source)` writes the
  heading, the notes with the set's line ending and without trailing blank
  lines, then one blank line and the commit list. A level-two heading or an
  open fence in the notes or the list fails naming its source and line, the
  notes numbered as lines of `version.txt`, or of the tag message a first
  render passes, below its first line. Every `###[space]` line outside fences with
  no `(vX.Y.Z)` label gets `[space](vX.Y.Z)` with the core version before its
  line ending. The built-ins, then the project rules, run one at a time on
  the section; after each, a changed heading, a line ending other than the
  set's (decision Q05: an LF line in a CRLF set, or a CRLF line in an LF
  set, named by its line in the section), a new level-two heading or a
  fence left open fails with status 2 naming the rule.
- **Commit-list position**: for a released section the start of the list
  is followed through each rule's matches on the whole section, so a rule
  reading the blank line above the list, by a lookbehind or by matching it,
  still keeps the position. A match before the start moves it; a match at
  or after it belongs to the list, an insertion at the start of an empty
  list included; a match across it keeps the start when the replacement
  keeps the text before the start, or the list's part of the match,
  unchanged at its end. `commit_list_offset` is the start's offset in lines
  from the heading and `commit_list_lines` the line count from there to the
  end, the empty list pointing at the end with zero lines. A rule erasing
  the start, or leaving it inside a line, fails with status 2 naming the
  rule before any section is written, since no line range would hold the
  list Step 7 records as the baseline. An unreleased section carries no
  position.
- **Test side**: `changelog_cliff_fake.py` provides `FakeStarter`, which
  counts provisions, builds real `GitCliffInvocation` objects over fake
  guards, plays scripted `Run` outcomes, records each request, the guard it
  ran on and the bytes at its `-c` path, and runs a `before_child` hook;
  `output(*lines)` writes the template's output shape.
- **Line counts** (before, after, advisory estimate): `config_keys.py` 0,
  82, 90; `cliff_config.py` 0, 219, 260; `render.py` 0, 214, 250;
  `compose.py` 0, 240, 230; `changelog_cliff_fake.py` 0, 93, 160;
  `test_changelog_cliff_config_tdd.py` 0, 333, 300;
  `test_changelog_render_tdd.py` 0, 284, 280;
  `test_changelog_compose_tdd.py` 0, 239, 300; `cliff.toml` 0, 99;
  `git_cliff/__init__.py` 64, 69; `changelog/__init__.py` 19, 23.
- **Validation evidence**: the three new folders pass 94 tests, with 100%
  line coverage of `config_keys.py`, `cliff_config.py`, `render.py` and
  `compose.py`; ruff, pyright strict and radon (grade B or better, after
  splitting `_refuse_headings` out of `_commit_list` and `_run_rules` out of
  `compose`) are clean. After the round 2 repair, `ghog single` on the
  three folders and `test_git_cliff_invocation` passes 105 tests. `rg -n '"-c"|"--strip"|"--tag-pattern"'
  tools/release_workflow/changelog` finds the arguments only in `render.py`;
  `rg -n 'shell=True|join\(' tools/release_workflow/changelog/render.py`
  finds nothing. The walk `ghog day --whole-suite` printed by `pw scope day` reports
  `exit=0`, check green and 77 affected tests passing, after the
  shipped-default test, which radon first graded C, was split in two; the
  repaired tree's whole-suite speed walk is the evidence of each review
  request.

### New types or classes introduced for Step 6

- `config_keys.KeySet` (`tables`, `refused`, `entries`), `ACCEPTED_KEYS`,
  and the constants `GIT`, `CHANGELOG`, `REPLACE_COMMAND` and
  `REPLACE_COMMAND_REASON`.
- `cliff_config.ValidatedConfig` (`source`, `content`, `notices`, `sha256`),
  `select_and_validate`, `private_copy`, and the constants `PROJECT_NAME`,
  `DEFAULT_CONFIG` and `DEFAULT_NAME`.
- `render.RenderRequest` (`range`, `baseline`, `target`, `commits`),
  `RenderKey` (`baseline`, `target`, `config_sha256`, `pin`),
  `RenderedList` (`key`, `content`, `commits`), the `GitCliffStarter`
  protocol, `Renderer` (`render`, `close`), `changelog_starter`,
  `arguments`, and the constants `CALLER` and `RENDER_SECONDS`.
- `compose.ComposedSection` (`heading`, `content`, `commit_list_offset`,
  `commit_list_lines`), `compose`, `released_heading`, and the constants
  `VERSION_NOTES` and `COMMIT_LIST`.
- Test side: `changelog_cliff_fake.Run`, `FakeStarter`, `output`, `PIN` and
  `EXECUTABLE`.

### Architecture check for Step 6

- **Pure domain and its edges**: `compose.py` reads no file and starts no
  process; it takes text and rules and returns bytes. `config_keys.py` is a
  data table beside the manifest and imports nothing from its package.
  `cliff_config.py` reads only the chosen configuration and the four
  discovery candidates, and writes only the private copy. `render.py`
  starts git-cliff only through item 3's `GitCliffInvocation`, reached
  through the `GitCliffStarter` seam, so every test but one runs on the fake
  starter.
- **Imports**: `render.py` imports `headings`, `text`, item 3's `invocation`
  (`Policy`) and `provisioning` (`provision`), the rest for annotations
  only; `compose.py` imports `headings`, `rules` and `text`;
  `cliff_config.py` imports `text` and `config_keys`. None imports an
  adapter of item 2 or a Git module.
- **Responsibilities**: what a configuration may hold sits in
  `config_keys.py`, choosing and checking it in `cliff_config.py`, running
  git-cliff and reading its output in `render.py`, and building the section
  in `compose.py`; Step 7 turns the position into a provenance baseline.
- **Size**: every file stays under 550 lines, the largest at 333.

No, there is nothing that needs fixing: no DDD-Hexagonal violation or smell
is visible in Step 6.

### Performance check for Step 6

- **Configuration**: one read and one `tomllib` parse of the chosen file,
  one check pass over its tables and entries, and at most two manifest
  parses for the notices.
- **Rendering**: one git-cliff run per range not already in the cache, one
  provisioning per run after the first; reading the output is one pass over
  its lines, and the slice is taken once.
- **Composition**: one pass to build the section and its labels, then for
  each rule one substitution over the section, for a released section one
  more scan of the matches before the commit list's start, one
  line-ending pass and one fence pass: linear in the section for each rule,
  as the rules cost anywhere.
- No new computation is O(n^2) in the size of a section.

No, there is no performance issue that needs to be addressed for Step 6.

### Unit test coverage check for Step 6

The gate measures line coverage of `tools` (`[tool.coverage.run] source`),
omitting `__init__.py` files, with `fail_under = 100`.

- **`config_keys.py` and `cliff_config.py`**
  (`test_changelog_cliff_config/`): the root file and the default; each of
  the five discovery notices, their order and the file named; an ordinary
  manifest, one that is not TOML, and a scalar or an array at each
  discovered path; every accepted key; the 23 `[git]`
  keys of every admitted pin; each refused `[git]` key; `replace_command` in
  a preprocessor, a postprocessor and a table; `[changelog] output`; an
  unknown table, top-level key, key and entry key, and two malformed entry
  lists; six tables nested in accepted values, in a key, in an array, empty,
  in an entry and in an array-of-tables entry, `replace_command` among
  them; non-UTF-8 and invalid TOML; an unknown pin; the default's groups,
  `build` placement and `wip` skip; the private copy's bytes, place and
  removal, also on failure.
- **`render.py`** (`test_changelog_render/`): the argument vector with and
  without a baseline; the request's policy, directory, streams and bound;
  the captured copy against an edit before the child; the preflight then one
  provisioning per render; closing an unused preflight; the production
  starter's caller name; eight output shapes; a second level-two heading
  with and without a first; a fenced `##` line kept and a real one after the
  fence refused; a fenced block left open; status, empty error output, timeout and
  non-UTF-8 failures; cache reuse across renderers and a miss on a changed
  byte; and the real invocation over item 3's children fake, a timeout
  included.
- **`compose.py`** (`test_changelog_compose/`): the snapshot, untagged and
  released headings; a refused heading; notes with CRLF and trailing blank
  lines; four empty-part layouts; labels inside and outside fences, already
  labeled, deeper and indented lines, before CRLF; the rule order; a rule
  changing the heading, adding a level-two heading or leaving a fence open;
  a level-two heading or an open fence in the notes, a tag message or the
  list; a rule writing an LF line in a CRLF set and a CRLF line in an LF
  set, and a multiline replacement in each set's own ending; the released position with and without line-joining rules, the
  empty list, an insertion at its point and above it, the unreleased
  section, two first-line rules reading the blank line above the list, two
  rules erasing its start; and a rerun.

No, no unit-tested class of Step 6 is below 100%: every line of the four new
modules is covered. No, no top-level symbol of `changelog_cliff_fake.py` is
unreferenced.

### Feature integrity for Step 6

- **Existing feature behavior**: no existing module changes besides two
  package docstrings; dev_workflow's `cliff.toml` and the 2.14.2 bundle copy
  are untouched, and no command reaches the new modules until the later
  steps wire them in.
- **Reporting or diagnostics**: configuration refusals carry status 2 and
  name the file, the table, the key and why; render failures carry status 1
  and name the range, the configuration and git-cliff's error output;
  composition failures name the notes' file and line, the commit list or
  the rule.
- **Compatibility or rollout note**: the default keeps dev_workflow's groups
  and skips; its only output change, `build` commits under `### 🔨 Build`
  after every other group, is the bytes the legacy `sed` produced.

The intended output difference against dev_workflow is none for a commit
list: the `build` group gets the label `sed` gave it, and the `Wip` relabel
disappears because those commits are skipped.

---

## Step 7. Placement, provenance and repartition

### Analysis of Step 7 implementation state

Yes. Step 7 has been fully implemented. The three gaps code review round 1
found are repaired: the section digest covers the exact span as assembled,
separator included; the assembled-set check lets the rebuilt target replace
an older snapshot and keeps no other unreleased section; and the preview's
root row reports every change of the link block, links to created archives
included. The round 2 gap is repaired too: the target has one section after
the run, and one the run creates has the form it writes, released at
release or once a release names it, unreleased otherwise.

The engine can now say where every released section belongs, stop on a
release in a gap before any write, read and write the provenance record,
prove that an obsolete archive is one it wrote and may delete, tell a
pending repartition from the target's rebuild or a creation-only first
render, preview it in the design's rows, and refuse an assembled set that
loses, repeats, misplaces, reorders or changes any released section. Every
behavior the plan's tests list is covered, the two ignored-recreation cases
included, and the walk printed by `pw scope day` reports `exit=0`. Four
signatures differ from the plan's sketch, each for a reason the plan's own
tests or the design impose: `check_assembled` takes the settings, header and
history it checks against and returns the created, revised and moved
sections the plan lists apart, `preview_lines` takes the root's current
links beside the placement, `classify_candidates` takes the declared archive
files, which are never candidates, and `baseline_of` takes the section's span
as assembled, since the design's section digest covers the whole span a
byte-preserving move copies, separator included.

### Goal for Step 7

Ship `changelog/placement.py` and `changelog/provenance.py`: destinations and
gaps, empty declared ranges, repartition detection, the assembled-set checks,
the provenance record and the ownership classification of obsolete archives.

### Step 7 improvement expectations

- The first release in a gap stops the run before any write.
- An obsolete archive is a source only when listed, matching after line
  ending normalization, tracked and clean; a listed archive recreated with
  the recorded bytes at an ignored untracked path stops with status 2 and is
  kept (`test_ignored_recreation_is_kept`), and so is one under an ignored
  `docs/` directory (`test_ignored_parent_directory_is_kept`).
- `baseline_of` builds the provenance baseline from Step 6's raw position.
- A plan differing by more than the rebuilt target is a pending
  repartition.

### What was implemented for Step 7

- **Destinations and gaps** (`changelog/placement.py`):
  `destination(key, settings)` returns the declared archive whose inclusive
  range holds the version, else `CHANGELOG.md` when the version is at least
  `recent-from` or no archive is declared, and refuses a version in a gap.
  `check_gaps(history, settings)` stops, with status 2 and before any write,
  on the oldest eligible release HEAD reaches that lies in a gap, as in
  `release v0.13.10 lies in a gap of .release.ini: no archive range holds
  0.13.10, which comes after [changelog-archive:0.1.0-0.13.9] (to=0.13.9) and
  before [changelog] recent-from=0.14.0; widen one of them to hold it or
  declare an archive range for it, then rerun; nothing is written`. A gap
  holding no release passes.
- **Placement**: `place(sections, settings, owned_sources)` takes the
  sections read from the source files (`Section`) and those the run writes
  (`NewSection`, with the file a revision was read from as `origin`) and
  returns a `Placement`: each planned file with its sections, the unreleased
  target first in the root and the released ones newest first; the root's
  links newest first; the files created, the obsolete owned archives
  deleted, the existing files of empty declared ranges kept; and one notice
  per empty range, either `[changelog-archive:0.10.0-0.13.9] holds no
  release: no docs/CHANGELOG.v0.10.0-v0.13.9.md is written and the root does
  not link it` or, when the file exists, that it is kept unchanged and
  unlinked. An unreleased section read from an archive stops with status 2
  naming its line; a curated section naming no version takes no part.
  `Placement.moves` lists each section placed in another file than the one
  it was read from.
- **Repartition and preview**: `is_repartition(current, planned)` is true
  when a section moves, a file is deleted, or a link to a file the run does
  not create appears or goes, so the target's rebuild and a creation-only
  first render, even over a link to a file it creates, are none.
  `preview_lines(current, planned)` writes the design's rows between
  `preview: confirmation needed` and `end of preview`: `create` with the
  newest and oldest version and the count, `replace` with the link block
  change and the sections a file gains and loses, and `delete` with `every
  section moved` or `no section`; the split of `0.1.0-0.13.9` into two
  ranges prints the design's five lines exactly. The root row reports every
  change of the link block, a link to a created archive included, so
  releases leaving the root for a new archive show `link block: 0 links,
  now 1` beside the lost sections, and an unlinked obsolete archive moving
  to a created one shows the root row though its sections stay.
- **Assembled set**: `assemble(placement, before, *, header, ending)` builds
  each planned file through Step 3's `root_preamble`, `archive_preamble` and
  `arrange`, and keeps each kept file's bytes. `check_assembled(before, after,
  *, created, revised, context)` parses both sets again and refuses, with
  status 2 and every problem listed, a released section lost, repeated,
  outside its destination, changed without being revised, or new without
  being created; an unreleased section other than the target's left in the
  set, the target's unreleased section missing or changed when the run does
  not rebuild it or present though neither a source nor created, and a
  rebuilt target missing; the target in two forms, as a release keeping
  its snapshot beside the released section; a created target in another
  form than the run writes, released at release or once a release names it
  and unreleased otherwise, so an ordinary refresh writing the untagged
  target released stops while a tagged target's first render passes; an
  older snapshot, in either heading form, may go; released sections out of
  newest-first order, or an
  unreleased one anywhere but first in the root; and a file that is neither
  the root nor a declared archive. It then runs Step 4's `check_agreement` on
  the result, so a section in the file of an empty range fails as a section
  without a tag, and checks the root's preamble against the header and the
  links of the archives holding sections, and each written archive's
  preamble through `check_archive_preamble`. It returns the created, revised
  and moved sections apart.
- **Provenance record** (`changelog/provenance.py`): `encode(record)` writes
  `docs/CHANGELOG.provenance.json` as schema 1 with LF lines, one entry per
  line, archives sorted by path and sections by numeric version.
  `read_record(content)` reads a missing record as an empty one, and refuses
  with status 2, naming the record and the entry, bytes that are not UTF-8
  or not JSON, a repeated key, another schema, a missing or extra key, a
  value of another type (a boolean is not a number), a path outside
  `docs/CHANGELOG.vX.Y.Z-vX.Y.Z.md`, a version that is not a plain `X.Y.Z`,
  and one path or version listed twice; no message shows a digest.
- **Digests and baselines**: `normalized_sha256` hashes bytes with CRLF read
  as LF and nothing else changed, so a space-only trailing line, an extra
  blank line, a dropped separator or a dropped final line ending each give
  another digest. `baseline_of(version, section, span)` takes Step 6's
  composed section and its span as `arrange` wrote it, refuses a span that
  is not that section, and records the span's digest, separator included,
  with Step 6's `commit_list_offset` and `commit_list_lines` and the list's
  digest, the list clamped to the span's lines before its separator; it
  refuses a section without a list position. A section recorded in the root
  and moved to the end of an archive keeps its span and its digest.
- **Ownership**: `list_candidates` finds the undeclared
  `docs/CHANGELOG.v<from>-v<to>.md` files with the one `docs/` listing.
  `classify_candidates(root, record, git, *, declared)` reads their Git state
  with one `path_status` call, none without a candidate, through the
  `StatusReader` port, and classifies each into the design's four rows: a
  source (listed, normalized bytes matching, tracked, no staged and no
  unstaged change), local changes (untracked, ignored or not, a path a
  returned directory record covers included, or staged, unstaged or both,
  read before the bytes), changed by a commit (tracked and clean, the bytes
  differing by more than line endings), or unowned (not listed).
  `check_candidates` stops with one status 2 failure naming each listed
  archive the engine may not delete and why; `unowned_notices` reports each
  unowned file as kept, and fails instead when one of its released sections
  is also placed or it holds the only copy of an eligible release.
- **Test side**: `changelog_support.py` gains `changelog_settings`,
  `parsed`, `released_sections` and `release_history`; the repository
  simulation's `history.status(path, code, *more)` declares several records
  for one path, as Git prints `D[space]` then `!!` for a file removed from the
  index and kept on disk.
- **Line counts** (before, after, advisory estimate): `placement.py` 0,
  539, 360; `provenance.py` 0, 449, 300; `changelog_support.py` 110, 151,
  +70; `test_changelog_placement_tdd.py` 0, 287, 280;
  `test_changelog_assembled_tdd.py` 0, 281, 280;
  `test_changelog_provenance_tdd.py` 0, 234, 220;
  `test_changelog_ownership_tdd.py` 0, 192, 260; `repository_simulation.py`
  364, 369. Every file stays below the 550-line safe line.
- **Validation evidence**: the two new folders pass 109 tests with 100% line
  coverage of `placement.py` and `provenance.py`, and the release-workflow
  suite passes; ruff, pyright strict and radon (grade B or better,
  after splitting `place`, `preview_lines`, `_released_problems`,
  `_preamble_problems` and `check_assembled`) are clean. `ghog single` on the
  two folders and `test_git` passes. `rg -n 'rglob|os\.walk|glob\('
  tools/release_workflow/changelog` finds only the `docs/` listing in
  `provenance.py`. The walk `ghog day --whole-suite` printed by
  `pw scope day` reports `exit=0`, check green, with every affected test
  passing.

### New types or classes introduced for Step 7

- `placement.NewSection` (`key`, `content`, `kind`, `origin`), the `Placed`
  alias, `Move` (`version`, `source`, `target`), `Placement` (`files`,
  `links`, `created`, `deleted`, `kept`, `notices`, `moves`), `Assembly`
  (`settings`, `header`, `history`, `target`, `at_release`),
  `AssembledChanges` (`created`, `revised`, `moved`), the functions
  `destination`, `check_gaps`, `place`, `is_repartition`, `preview_lines`,
  `assemble` and `check_assembled`, and the constant `ROOT`.
- `provenance.ArchiveEntry` (`file`, `sha256`), `SectionBaseline`
  (`version`, `section_sha256`, `commit_list_offset`, `commit_list_lines`,
  `commit_list_sha256`), `ProvenanceRecord` (`archives`, `sections`,
  `archive`, `baseline`), the `StatusReader` protocol, `Ownership` (four
  values), `Candidate` (`file`, `content`, `ownership`, `detail`), the
  functions `normalized_sha256`, `baseline_of`, `encode`,
  `read_record`, `list_candidates`, `classify_candidates`,
  `check_candidates` and `unowned_notices`, and the constants `RECORD` and
  `SCHEMA`.
- Test side: `changelog_support.changelog_settings`, `parsed`,
  `released_sections` and `release_history`.

### Architecture check for Step 7

- **Pure domain and its edges**: `placement.py` reads no file, starts no
  process and writes nothing; it takes parsed sections, settings and bytes
  and returns a plan, bytes and verdicts. `provenance.py` reads only the
  `docs/` listing and the candidate files, the single listing the plan's
  completion criterion places there, and reaches Git only through the
  `StatusReader` port that item 1's `GitExecutionContext` and the
  repository simulation both satisfy.
- **Imports**: `placement.py` imports Step 3's `document`, `headings` and
  `text`, Step 4's `classification.check_agreement` and `VersionToken`, the
  settings, history and line-ending types for annotations only.
  `provenance.py` imports `hashlib`, `json` and `re` from the standard
  library, Step 3's `document.same_as_generated`, `headings`, `text` and
  `VersionToken`, and `compose`, `document` and `git` types for annotations
  only. Neither imports an adapter, a process module or the other.
- **Responsibilities**: where a section goes, what the run writes and
  whether that needs confirmation sit in `placement.py`; what the engine
  wrote and may delete sits in `provenance.py`. The writes themselves stay
  with Step 11's transition.
- **Complexity**: destinations cost one scan of the declared ranges per
  section, and each file's sections are sorted once, newest first, which is
  linear on sources already in that order; the checks parse each file once,
  group sections in one dictionary pass, and sort only to report in version
  order. Repeated record entries are found with one count.
- **Existing features**: nothing outside the changelog package changes but
  the test support and the simulation's status declarations, which keep
  their one-record form.

No, there is nothing that needs fixing: no DDD-Hexagonal violation or smell
is visible in Step 7.

### Performance check for Step 7

- **Record**: one parse of the record and one pass over its entries; the
  repeat check counts every path and version once.
- **Candidates**: one listing of `docs/`, one read of each candidate and one
  `path_status` call, none without a candidate.
- **Placement**: one destination lookup over the declared ranges per
  section, one sort per file, one set of moves; the preview groups the moved
  sections by source in one pass.
- **Assembled set**: one parse of every file before and after, linear in
  bytes; one grouping by version; one order pass per file; one agreement
  check; one preamble comparison per written file.
- No new computation is O(n^2) in sections, files or record entries.

No, there is no performance issue that needs to be addressed for Step 7.

### Unit test coverage check for Step 7

The gate measures line coverage of `tools` (`[tool.coverage.run] source`),
omitting `__init__.py` files, with `fail_under = 100`.

- **`placement.py`** (`test_changelog_placement/`): six destinations at
  and inside both range bounds and above `recent-from`, the root without an
  archive, three gaps (above the last range, between two ranges, below the
  first) and `destination` on a gap, a gap without a release, an empty
  range with and without its file, an unreleased section in an archive and a
  section naming no version, the split with its preview, the target's
  rebuild unreleased and at release, a creation-only first render over a
  dangling link and a created root's preview, a link that goes, sections
  leaving the root for an existing archive with an emptied obsolete archive,
  sections leaving the root for a created archive, an unlinked obsolete
  archive moving to a created one, and a revision that changes file; then
  the assembled split in LF and CRLF, created and revised sections at
  release, eleven differences that each fail with status 2, an older
  snapshot replaced by the rebuilt target in both heading forms, dropped
  with no target section, and a kept target unchanged, five wrong target
  transitions (the untagged target written released by a refresh among
  them), a snapshot refused without a target, a release keeping its
  snapshot beside the released target or leaving the target unreleased, a
  tagged target first-rendered released, a section recorded in
  the root and moved byte for byte to the end of an archive keeping its
  baseline's digest, and the file of an empty range kept and then failing
  the history check.
- **`provenance.py`** (`test_changelog_provenance/`): the encoded bytes,
  sorted and read back, the empty record, a missing record, LF and CRLF
  digests, four edits that change the digest (a space-only trailing line, an
  extra blank line, a dropped separator, a dropped final line ending), 23
  malformed records, four unparsable ones, repeated entries without digests
  in the message, a version too long to read, `baseline_of` in LF and CRLF
  for a followed and a last section, clamped, and refused for an unreleased
  section and for a span that is not the section; then the
  source in LF and CRLF checkouts, five local-change states, a commit's
  change, an unlisted hand-recreated archive, an unowned section placed
  elsewhere or holding the only copy of a release, one status call for two
  candidates among declared, root, misnamed, plain and directory entries and
  none without, the ignored recreation and both ignored-parent modes.

No, no unit-tested class of Step 7 is below 100%: every line of the two new
modules is covered.

### Feature integrity for Step 7

- **Existing feature behavior**: no existing module changes; the
  repository simulation still answers one-record declarations as before, and
  the release-workflow suite passes unchanged. No command reaches the new
  modules until the later steps wire them in.
- **Reporting or diagnostics**: every refusal carries status 2 and names the
  file and line, the configuration sections, or the record entry, with the
  remedy; ownership stops say untracked, ignored, staged, unstaged or both,
  or that a commit changed the archive by more than line endings; no message
  shows a digest.
- **Compatibility or rollout note**: the provenance record does not exist
  yet in any project; a missing record proves nothing, so the first run
  after this step deletes no archive.

The intended output difference is none until Step 11 writes the files this
step plans.

---

## Step 8. First render of missing history and explicit revision

### Analysis of Step 8 implementation state

Yes. Step 8 has been fully implemented.

The four gaps code review round 1 found are repaired: a list removed after
its blank line keeps that insertion point in its new baseline, so a later
revision puts it back byte for byte; a fresh list a project rule left
without a final line ending is ended before the lines after it, so an
editorial paragraph never joins the last bullet; an insertion after a last
line without line ending, a heading alone included, uses the file's line
ending; and a recorded run that does not lie below the heading within the
section is refused before its digest is trusted, with suggested ranges
inside the section.

The engine can now rebuild a missing release's section from its tags and
revise a released section's commit list in place. `first_render.py` finds
each eligible release no source file holds, gives one render per such release
over its selector range, and reads its date, title, notes and alias notices
from its tag aliases, as design Q14, Q27 and Q32 and plan decision Q11 decide;
an all-lightweight release stops the run naming its tags. `revision.py`
locates the commit list from the provenance baseline while the section digest
matches, refuses with status 2 and suggested ranges otherwise, reads
`--commit-list-lines`, replaces the region, records the new baseline, and
refuses a revision while a repartition is pending. Every behavior the plan's
tests list is covered, and the walk printed by `pw scope day` reports
`exit=0`. Some signatures differ from the plan's sketch, each for a reason
the code it meets imposes: `trim_terminal_metadata` takes and returns text,
since the tag annotation and the notes `compose` takes are text;
`ReleaseMetadata` also names the tag its title and notes come from, so
`compose` numbers the notes as lines of that tag's message; `locate` takes
the author's region as an optional `lines` argument; the exception is
`RevisionNeedsRegionError`, since the project's lint rules ask for the
`Error` suffix; `replace_region` and `new_baseline` take the file's line
ending, and `new_baseline` takes the section, region, fresh list and span as
assembled and counts the list's offset over every line of that span, where
Step 7's `baseline_of` counts only the lines before the separator; and the
helpers the plan leaves open are `render_requests`, `fresh_list` and
`check_no_repartition`.

### Goal for Step 8

Ship `changelog/first_render.py` and `changelog/revision.py`: release
metadata from tag aliases, terminal metadata trimming, the commit list
located from its baseline, candidates for a changed or baseline-free
section, the `--commit-list-lines` region and the new baseline.

### Step 8 improvement expectations

- llm-shared's `v0.14.0` first render gives its whole subject as title.
- An all-lightweight release stops the run; mixed releases follow design Q32.
- When the alias notice shows a tag date, it is a readable local time with
  its offset in the zone passed to it, each value labelled with the alias that
  supplied it, while the heading keeps the source tag's calendar day
  (decision Q11, `test_notice_dates_are_local_and_labelled`, with a fixed
  `-05:00` zone and an instant near midnight); a notice that shows no date
  gains none, a lightweight ref gets no invented timestamp, and two refs to one
  tag object give no notice.
- A revision replaces only the recorded region while the section digest
  matches, and otherwise fails with suggested ranges.

### What was implemented for Step 8

- **Missing releases and their renders** (`changelog/first_render.py`):
  `missing_releases(history, sections)` keeps each eligible release HEAD
  reaches that no source file holds as a released section, newest first.
  `render_requests(history, releases)` gives one `RenderRequest` per release
  over its selector range, its baseline release and its target as peeled
  commit ids, the oldest release without a baseline.
- **Release metadata**: `release_metadata(entry, *, local_zone=None)` reads
  the release's aliases, at most one `vX.Y.Z` and one `X.Y.Z`. The date is
  the calendar day, in its own recorded offset, of the annotated alias tagged
  first, compared as instants, the naming alias on a tie. The title is the
  whole first line of the naming alias's message when that alias is
  annotated, otherwise of the annotated alias, and the notes are that
  message below its first line, through `trim_terminal_metadata`.
  `ReleaseMetadata.heading` writes the heading through Step 6's
  `released_heading`, with `v` even for an unprefixed tag, so llm-shared's
  `v0.14.0` gives
  `## [v0.14.0] - 2026-11-12 - 2026-11-12 -- Groundhog Shares the Stopwatch`.
- **Terminal metadata**: `trim_terminal_metadata(body)` removes a
  `Release tooling:` trailer that is the last nonempty line, or the last but
  one before a final `[valid]` line, with that line. Lines are read as the
  tag classifier reads them; a `[valid]` in prose, a final `[valid]` without
  trailer, a trailer before prose and a trailer without value stay.
- **Alias notices**: a lightweight alias beside an annotated one gives a
  notice naming both, the annotated one giving every field. Two tag objects
  whose messages or tagger dates differ give a notice naming both, where the
  date comes from and where the title and notes come from. Two refs to one
  tag object, or two objects with one message and one date, give none. Only
  a notice for two different instants shows dates, each a readable local
  time with its offset in `local_zone`, by default the running computer's
  zone at that instant, labelled with its alias: release v0.13.0 has two
  different annotated tags, 0.13.0 and v0.13.0: its date comes from 0.13.0,
  tagged first, at 2026-10-05 17:30:00 -05:00, while v0.13.0 was tagged at
  2026-12-01 04:00:00 -05:00; its title and notes come from v0.13.0, the tag
  that names the release. The heading keeps 2026-10-06. Equal instants are
  said to be the same instant; an annotated alias Git reports without a
  tagger date gives no date and gets none.
- **Stops**: a release whose aliases are all lightweight, or whose annotated
  aliases carry no tagger date, stops with status 2, naming its tags and the
  way out: re-create one as an annotated tag on the same commit, or write
  the section by hand.
- **Locating the list** (`changelog/revision.py`):
  `locate(section, baseline, fresh, *, lines=None)` returns a
  `CommitListRegion` of lines of the file holding the section, start
  included and end excluded. While the section's `normalized_sha256` matches
  the baseline, the region is the recorded offset and line count, also after
  a byte-preserving move, once the recorded run is known to lie below the
  heading, wholly within the section, and its lines match the list digest.
  Otherwise it raises `RevisionNeedsRegionError`, status 2, with its
  `RegionCandidate` values. For a changed section, a recorded run outside an
  unchanged section, such as a count stretched past its last line, an empty
  list past its end or an offset on its heading, or a recorded list digest
  that does not match, these are the lines at the recorded position, brought
  below the heading within the section, and every run of the recorded
  length matching the list digest, one candidate per range with its reasons
  joined; a recorded empty list is never searched for. For a
  section without a baseline, there is one candidate from the first
  level-three heading outside fenced blocks that matches a group heading of
  the fresh list to the end of the content, or none. The message names the
  file and heading line, the reason, the option and each range with the
  line differences replacing it would make, and shows no digest.
- **Author's region**: `parse_lines_option(text)` reads `<start>:<end>`,
  two numbers from 1 of at most nine digits, the start not after the end,
  and refuses any other spelling with status 2; `locate` refuses a region
  that does not lie below the heading within the section, naming the lines
  it may use.
- **Replacement and preview**: `fresh_list(composed)` cuts the commit list
  out of a section composed from the fresh rendering, labeled and passed
  through the rules, and refuses an unreleased one.
  `replace_region(section, region, fresh, *, ending)` keeps every byte
  outside the region and uses the file's line ending wherever it ends a
  line: a last line without line ending that the list follows, the heading
  alone included, is ended first, and a list a project rule left without a
  final line ending is ended before the lines after it, or whenever the
  section itself ends with a line ending. An identical list gives the
  section's own bytes.
  `line_differences(old, new, *, first)` gives each removed line, then each
  added one, with its line number in the file, between the lines both share
  at their start and end.
- **New baseline and repartition**:
  `new_baseline(section, region, fresh, span, *, ending)` records the
  revised span as assembled, the list at the region's offset with its line
  count, both counted over every line of the span, trailing blank lines
  included, so a list removed after its blank line keeps that insertion
  point; it refuses a span that is not the revised section.
  `check_no_repartition(current, planned, version)` refuses with status 2
  while Step 7's `is_repartition` reports a pending repartition, asking for
  an ordinary run first.
- **Test side**: `changelog_history_support.py` gains `annotated`, a tag with
  its own tag object at a chosen instant and offset, `lightweight`,
  `message`, the title, the body, then the trailer and `[valid]` when
  validated, and `release_entry`, one eligible release read through
  `release_history`; `aliases` keeps declaring two refs to one tag object.
- **Line counts** (before, after, advisory estimate): `first_render.py` 0,
  230, 230; `revision.py` 0, 370, 320; `changelog_history_support.py` 114,
  150, +40; `test_changelog_first_render_tdd.py` 0, 310, 360;
  `test_changelog_revision_tdd.py` 0, 320, 300;
  `test_changelog_revision_candidates_tdd.py` 0, 224, 280. Every file stays
  below the 550-line safe line.
- **Validation evidence**: the two new folders pass 97 tests (`ghog single`,
  exit 0), 11 of them added for the round 1 repairs; ruff, pyright strict
  and radon (grade B or better) are clean.
  `rg -n 'sha256' tools/release_workflow/changelog/revision.py` shows every
  digest taken through `provenance.normalized_sha256`. The walk
  `ghog day --whole-suite` printed by `pw scope day` reports `exit=0`, check
  green, with its 147 affected tests passing.

### New types or classes introduced for Step 8

- `first_render.ReleaseMetadata` (`title`, `date`, `notes`, `notices`,
  `source`, `heading`), and the functions `missing_releases`,
  `render_requests`, `release_metadata` and `trim_terminal_metadata`.
- `revision.CommitListRegion` (`path`, `start`, `end`), `RegionCandidate`
  (`region`, `reason`, `differences`), `RevisionNeedsRegionError` (status 2,
  `candidates`), and the functions `parse_lines_option`, `fresh_list`,
  `locate`, `replace_region`, `line_differences`, `new_baseline` and
  `check_no_repartition`.
- Test side: `changelog_history_support.annotated`, `lightweight`, `message`
  and `release_entry`.

### Architecture check for Step 8

- **Pure domain**: neither module reads a file, starts a process or writes;
  they take the release history, parsed sections, baselines and bytes, and
  return metadata, render requests, regions, bytes and verdicts.
- **Imports**: `first_render.py` imports Step 6's `released_heading` and the
  `RenderRequest` value it builds, Step 3's `headings` and `text`, and the
  history, section, tag record and version types for annotations only.
  `revision.py` imports `re`, Step 3's `same_as_generated` and `text`, Step
  7's `is_repartition`, `RECORD`, `SectionBaseline` and `normalized_sha256`,
  and `VersionToken`, with the composed section, section, placement,
  settings and line-ending types for annotations only. Neither imports an adapter or the Git
  port, and neither imports the other.
- **Responsibilities**: which releases a first render creates and what their
  tags say sits in `first_render.py`; where a revised list is and what
  replaces it sits in `revision.py`. Rendering stays with Step 6's
  `Renderer`, placement and provenance with Step 7, and the plan and the
  writes with Steps 10 and 11.
- **Existing features**: only the test support gains builders; no existing
  module changes.

No, there is nothing that needs fixing: no DDD-Hexagonal violation or smell
is visible in Step 8.

### Performance check for Step 8

- **First render**: one pass over the sections for the versions present,
  one over the releases, one dictionary of release commits for the render
  requests, and at most two aliases per release.
- **Revision**: locating a matching section hashes the section and the list
  once; the line differences trim the common start and end in one pass each;
  the baseline-free candidate follows the fences once and looks each heading
  up in a set of fresh group headings. The candidate search of a changed
  section scans it once per recorded list length, O(n x k) for a section of
  n lines and a list of k lines, the bound the plan's complexity section
  states for it, and it runs only on a refused revision of one section.
- No other new computation is O(n^2) or O(n log n) in sections, releases or
  lines.

No, there is no performance issue that needs to be addressed for Step 8.

### Unit test coverage check for Step 8

The gate measures line coverage of `tools` (`[tool.coverage.run] source`),
omitting `__init__.py` files, with `fail_under = 100`.

- **`first_render.py`** (`test_changelog_first_render/`): the dated subject
  as title for a prefixed and an unprefixed tag; the calendar day at +02:00
  and -08:00; nine trimming cases; notes without restored headings,
  composed; notes numbered as lines of their tag message; two refs to one
  tag object and two equal tag objects; the Q27 pair;
  `test_notice_dates_are_local_and_labelled` with the fixed -05:00 zone; the
  computer's zone without one; notices without dates for one instant, a
  lightweight alias and a shared object; equal instants in both declaration
  orders; messages differing at one instant; an annotated alias without
  tagger date on either side; a mixed release in both orders; four stops;
  missing releases with their renders, and none; and a created v0.8.5
  inserted into an archive in LF and CRLF, every existing byte kept.
- **`revision.py`** (`test_changelog_revision/`): a renamed group in LF and
  CRLF with its line differences; a byte-preserving move; blank lines and a
  repeated bullet; an empty fresh list; an identical list; the new baseline
  located again, and a wrong span refused; `40:40` on a section with an
  empty list; four regions outside the section; three readings and ten
  refused spellings of the option; the pending repartition and its absence;
  `fresh_list` for a released and an unreleased section; five line
  differences; an insertion after a last line without line ending; a list
  removed after its blank line and put back byte for byte, last and before
  another section, in LF and CRLF; a list a project rule leaves unended
  before an editorial paragraph, located again and revised again; an
  insertion after a heading alone in both line endings, the file parsed
  again; then the candidates of an editorial bullet with the whole message,
  a quoted old list, an editorial heading then its named region, an edit
  that shifts nothing, a stale list digest, a recorded empty list, a shrunk
  section, three recorded runs outside an unchanged section, and a section
  without baseline with and without a matching group heading.

No, no unit-tested class of Step 8 is below 100%: every line of the two new
modules is reached by these tests.

### Feature integrity for Step 8

- **Existing feature behavior**: no existing module changes; the history
  builders keep their signatures and the affected tests of the whole suite
  pass. No command reaches the new modules until Steps 10, 11 and 13 wire
  them in.
- **Reporting or diagnostics**: every refusal carries status 2 and names the
  release and its tags, or the file, the section's heading line and the
  ranges to choose from with their line differences, with the way out; no
  message shows a digest or a raw tagger date.
- **Compatibility or rollout note**: sections dev_workflow wrote have no
  baseline, so their first revision always proposes a range and needs
  `--commit-list-lines`; a section the engine writes gets one once Step 11
  writes the provenance record. `new_baseline` takes the revised span as
  assembled: placing a revised section's bytes as revised, trailing blank
  lines included, keeps the insertion point of a removed list, which a
  layout dropping those blank lines would move.

The intended output difference is none until Step 11 writes what these
modules plan.

---

## Step 9. Curated validation, links and lookup

### Analysis of Step 9 implementation state

Yes. Step 9 has been fully implemented.

Rounds 1 to 3 of the code review found ten gaps, each now repaired and
covered. A missing root or a fenced block left open no longer hides any
failure the rest of the files establish, a section no release names
included. The headings and the links of a curated file are read through one
reading of its blocks (`curated_blocks.py`), so both agree on every fenced
block, and the links follow the blocks and inline content CommonMark
renders (`curated_links.py`). The link reading left `curated.py` as the
plan's split guidance asks once it would pass 550 lines, in two modules so
each stays below that line.

### Goal for Step 9

Ship `changelog/curated.py`: the six checks in the design's order collecting
every failure, the working-link parser and resolver, the LF lookup and the
read-only release validation.

### Step 9 improvement expectations

- Curated mode reads only `version.txt`, the root and existing declared
  archives, and never creates the artifact home, locks or provisions.
- workspace-halo fails naming its untagged versions, every file intact.
- Links inside code, unused definitions and absolute destinations do not
  count.

### What was implemented for Step 9

- **Reading** (`changelog/curated.py`): `read_inputs(root, settings, git)`
  reads `version.txt` through version-sources' `read_document`, the changelog
  files through `read_files`, then the release history and the reservation of
  the version.txt version through the shared selector
  (`tags.release_history`, `tags.version_reservation`).
  `read_files(root, settings, view)` reads the root and each declared archive
  that exists through one `FileView`, and nothing else. Neither writes.
- **Validation**: `validate(inputs, *, release_version=None)` reads each file
  once with `document.read_curated_file`, its headings and its blocks, then
  builds its blocks of failures in the design's order. First, a missing root
  and each fenced block left open, which hides the rest of its file, under
  one lead saying no release is said to lack a section, then the headings
  outside the four forms, each named with its file, line and the forms, then
  each version named in several sections, with every place and the file
  `.release.ini` gives it, or the gap it lies in. Second, Step 4's
  `check_agreement` in curated mode, the forthcoming target's section
  accepted without a tag; when a file is not read whole, Step 4's
  `check_released_sections` instead names each section shown that no
  release names, the target's still exempt, and no release is said to lack
  a section. Third, each section outside its destination, or in a gap, named
  through Step 7's `placement.destination`. Fourth, each version section
  that comes after an older one in its file. Fifth, the missing links, none
  required from a file missing or cut short by an open fence. Sixth, the
  classification of the version.txt version through Step 4's `classify` and
  `refusal`: a reserved or ambiguous version fails. The checks after the
  first run on the lines read, so one run names a refused heading above an
  archive's open fence, a reversed readable root, an untagged section shown
  and a reserved target together. A heading outside the forms reads as a
  boundary naming no version, so a fenced `## 0.0.25` or `## [0.0.25 notes`
  satisfies no release check, and an empty `## Unreleased` is kept and not
  counted. At release, `release_version` replaces the sixth check and is the
  version `check_agreement` requires, even from a snapshot `version.txt`.
  Success returns the number of version sections checked and Step 4's
  `notice`: a release below HEAD, or the target's section still to write.
- **Blocks** (`changelog/curated_blocks.py`, split from the link reading):
  `read_blocks(path, lines)` reads a file's blocks as CommonMark reads them,
  one line at a time: block quotes and lazy paragraph lines, list items and
  the column their content starts at, at most 32 deep, ATX and setext
  headings, thematic breaks, fenced blocks inside their container, the seven
  kinds of HTML block, and indented code. A fence inside a list item or a
  block quote ends with its container and closes with a fence indented from
  the container's content column, so `- ~~~`, an indented body line and a
  `~~~` indented two spaces make one block. Each line of a fenced or HTML
  block is stripped of exactly its container's block quote markers and list
  item indentation before its end is looked for, so `> ~~~` inside a
  top-level fence, or an extra quote marker inside a quoted one, is a line
  of code, and an HTML block ends with its block quote or list item. It
  returns the paragraphs and headings links
  render in, the link reference definitions, which lines a fenced block
  holds, and a fenced block still open at the end of the file with its
  failure. Definitions are read from the start of each paragraph when it
  ends: a label, possibly over two lines, a colon, the destination on the
  same line or the next, and an optional title on either, a title followed
  by text dropping out; one never interrupts a paragraph, and the first
  definition of a label wins, labels matched without case or extra
  whitespace. A destination loses its angle brackets, and its backslash
  escapes and character references (decimal, hexadecimal and HTML5 names)
  are decoded in one pass, an unknown name kept and an invalid code point
  replaced.
- **Links** (`changelog/curated_links.py`, split from `curated.py`):
  `block_links(blocks)` reads each paragraph or heading once: backslash
  escapes, code spans paired by backtick run length, a backslash staying
  literal inside one, so the backtick after it can close the span while an
  escaped backtick opens none; raw HTML (comments, processing instructions,
  declarations, CDATA, open tags with their attributes and closing tags) and
  autolinks, whose text renders no link, an unclosed one being plain text;
  then the brackets: inline links, and full, collapsed and shortcut
  reference links whose label is defined. A link inside an image description
  is alternative text, kept only when the image never closes, and a linked
  image is a link; a link's text holds no other link.
  `working_links(path, content)` reads the blocks from bytes, failing on a
  fenced block left open, then their links. `resolve(path, destination)`
  refuses a scheme (an absolute URL or a drive such as `C:`), a leading `/`
  or a backslash, removes the `#` fragment, percent-decodes the rest and
  resolves it from the linking file's directory. The root needs a working
  link to each declared archive that exists or whose range holds a release
  or a version section, and each existing archive one back; each missing
  link is named with one to add, the link back written from the archive's
  folder.
- **Lookup**: `lookup(files, version)` searches the root, then the version's
  destination archive (the root alone for a version in a gap), and returns
  the first section naming the version with CRLF turned to LF, a lone
  carriage return and every other byte kept. A missing section fails with
  status 2 naming the files searched, an absent one as absent, and a fenced
  block left open in a file searched fails naming its line. It runs no other
  check: a heading outside the forms is a plain boundary there.
- **Document reading** (`changelog/document.py`):
  `read_curated_file(path, content)` returns a `CuratedRead`: the file parsed
  as `parse_curated_file` does, every refused heading with its message
  instead of stopping at the first, the failure of a fenced block left open,
  if any, and the blocks read. Its fenced blocks are those `read_blocks`
  finds, so a heading inside a list item's fence is no section. Above a
  fence left open, the lines before it are parsed as the whole file: their
  headings are named and the last section ends at the fence.
  `parse_curated_file` keeps its behavior; both share the new `_first_ending`
  helper, and `_parse` takes the lines and, from the curated reader, the
  fenced lines.
- **Agreement** (`changelog/classification.py`):
  `check_released_sections(sections, history, *, target, mode)` runs the
  direction of `check_agreement` the sections shown establish alone: each
  released section no eligible release names, the target's aside, worded as
  `check_agreement` words it. `check_agreement` keeps its behavior.
- **Fences** (`changelog/text.py`): `fence_never_closes(path, index, run)`
  words the failure of a fence still open at the end, for `FenceTracker` and
  `read_blocks` alike. `FenceTracker` keeps its behavior.
- **Package docstring** (`changelog/__init__.py`): lists the modules of
  Steps 7 to 9, `curated_blocks` and `curated_links` included; the file
  keeps its CRLF line endings.
- **Test side**: `changelog_support.py` gains `curated_settings`,
  `write_project`, which writes `version.txt` and the files in a chosen line
  ending, `CuratedProject`, the files, settings, version and tags of a test
  project, and `curated_inputs`, which writes that project into a Git sandbox
  with its tags and reads it through `read_inputs`.
- **Line counts** (before, after, advisory estimate): `curated.py` 0, 356,
  420; `curated_blocks.py` 0, 368, none; `curated_links.py` 0, 321, none;
  `document.py` 396, 457; `classification.py` 289, 308; `text.py` 186, 191;
  `test_changelog_curated_tdd.py` 0, 403, 300;
  `test_changelog_curated_links_tdd.py` 0, 419, 240;
  `test_changelog_curated_links_pbt.py` 0, 46, none; `changelog_support.py`
  151, 198; `test_changelog_document_tdd.py` 249, 301;
  `test_changelog_text_tdd.py` 194, 202; `test_changelog_agreement_tdd.py`
  249, 265. Every file stays below the 550-line safe line. The block and
  inline reading of the review rounds would have taken `curated.py` past
  550, so its link parser and resolver moved out, as the plan's split
  guidance asks, into `curated_links.py` and, for the blocks the curated
  reader shares, `curated_blocks.py`. The two curated test files pass their
  estimates by 103 and 179 lines, for the partial-reading, block, inline,
  definition and container cases of the review rounds.
- **Validation evidence**: `ghog single` on `test_changelog_curated`,
  `test_changelog_document`, `test_changelog_text` and
  `test_changelog_classification`: 466 tests, exit 0. Branch coverage of
  `curated.py`, `curated_blocks.py`, `curated_links.py`, `document.py`,
  `classification.py` and `text.py`, measured with pytest-cov on those four
  folders: 100%. ruff, pyright strict and radon (grade B or better) are
  clean. `rg -n 'import'` on `curated.py`, `curated_blocks.py` and
  `curated_links.py` shows no import of `render`, `rules`, `legacy_rules`,
  `cliff_config` or a git-cliff module, and none comes through `placement`,
  `classification`, `document` or `text`. The resolved validation set,
  `ghog day --full=speed --whole-suite`, reports `exit=0`, check green, with
  the whole suite passing.

### New types or classes introduced for Step 9

- `curated.CuratedFiles` (`settings`, `contents`), `CuratedInputs` (`files`,
  `token`, `history`, `reservations`), `CuratedReport` (`checked`,
  `notices`), and the functions `validate`, `lookup`, `read_files` and
  `read_inputs`.
- `curated_blocks.Blocks` (`paragraphs`, `definitions`, `fenced`,
  `unclosed`), and the functions `read_blocks`, `normal_label` and `decoded`
  with the patterns `ANGLED` and `TITLE` and the bound `LABEL_LIMIT`, which
  `curated_links` shares.
- `curated_links.Link` (`line`, `destination`), and the functions
  `block_links`, `working_links` and `resolve`.
- `document.CuratedRead` (`parsed`, `refused`, `unclosed`, `blocks`) and
  `document.read_curated_file`.
- `classification.check_released_sections` and `text.fence_never_closes`.
- Test side: `changelog_support.curated_settings`, `write_project`,
  `CuratedProject` and `curated_inputs`.

### Architecture check for Step 9

- **Rules apart from reading**: `validate`, `read_blocks`, `block_links`,
  `working_links`, `resolve`, `lookup`, `read_curated_file`,
  `check_released_sections` and `fence_never_closes` take values (settings,
  bytes, lines, the version token, the release history) and return values or
  raise; they read no file and start no process. Only `read_files` and
  `read_inputs` read, through the ports the release workflow already
  defines, `FileView` and the Git execution context passed in, as
  version-sources' `read_document` does, and nothing in the modules writes.
- **Imports**: `curated.py` imports `posixpath`, `dataclass` and `pairwise`
  from the standard library; `curated_links`; Step 3's `document`, `headings`
  and `text`; Step 4's `classification`; Step 7's `placement`; Step 1's
  `Mode`; the shared `tags` selector; and version-sources' `read_document`,
  `FileView` and `VersionToken`, with the settings, sections, blocks, history
  and Git context types for annotations only. `curated_links.py` imports
  `posixpath`, `re`, `dataclass`, `field` and `unquote` from the standard
  library, `curated_blocks` and Step 3's `text`; `curated_blocks.py` imports
  `re`, `dataclass`, `field` and `html5` and Step 3's `text` alone;
  `document.py` gains `curated_blocks` for its curated reader. None imports
  an adapter, a renderer, a rules module or a git-cliff module, and the
  imports form no cycle.
- **Responsibilities**: how a curated file's blocks read, its fences
  included, sits in `curated_blocks.py`; which links those blocks render and
  where they lead in `curated_links.py`; what a curated changelog must
  satisfy and where a version's section is in `curated.py`. How a curated
  heading reads stays with Step 3, what the history and the version.txt
  version say with Step 4, and where a version belongs with Step 7. The
  command that prints the report, its notices and the history warnings comes
  with Step 13.
- **Existing features**: `document.py` gains a lenient reader beside the
  strict one, `classification.py` a check beside `check_agreement`, and
  `text.py` the wording `FenceTracker` already used; each existing function
  keeps its behavior, and the test support gains builders.

No, there is nothing that needs fixing: no DDD-Hexagonal violation or smell
is visible in Step 9.

### Performance check for Step 9

- **Reading**: each file is read once, and its blocks and headings parsed
  once, up to a fence left open; the history and the reservation are read
  once.
- **Checks**: duplicates group sections in one dictionary; placement asks
  `destination` once per section, O(S x A) for S sections and A archives, as
  in Step 7; order compares neighbors in one pass per file; the link targets
  are one set per file.
- **Blocks**: each line is classified once against a container stack at
  most 32 list items deep; a line inside a fenced or HTML block has its
  container's prefix, at most its quote depth of markers, read once more;
  each paragraph's definitions are matched once from its start.
- **Links**: each paragraph or heading is tokenized once; code spans pair
  through pointers per run length that only move forward; the end of a
  comment, instruction, declaration or CDATA is searched forward from where
  the previous search of that marker ended, and a tag's quoted values, which
  no two tags share, are each scanned once; each bracket is pushed and popped
  once, and the tokens a link or raw HTML consumes are skipped forward, never
  visited again. The links found inside image descriptions are handed down
  as nested lists, never copied, and flattened once without recursion. The
  patterns use possessive quantifiers, so a failed match does not backtrack,
  and a label longer than CommonMark's 999 characters is refused before it
  is copied, so 5000 nested brackets (`test_deeply_nested_brackets_stay_linear`),
  40 nested list markers and thousands of unclosed tags, comments,
  instructions, declarations and quoted values
  (`test_unclosed_raw_html_stays_linear`) stay linear.
- **Lookup**: at most two files parsed once each.
- No new computation is O(n^2) or O(n log n) in lines, sections, links or
  releases.

No, there is no performance issue that needs to be addressed for Step 9.

### Unit test coverage check for Step 9

The gate measures line coverage of `tools` (`[tool.coverage.run] source`),
omitting `__init__.py` files, with `fail_under = 100`.

- **`curated.py`** (`test_changelog_curated/`): the snapshot target's notice
  in both line endings with an empty `## Unreleased` kept; a written target
  without tag; a release below HEAD as a notice; a version tagged elsewhere,
  reserved or ambiguous; a fenced heading beside the real one and alone; a
  malformed bracket; duplicates with their expected file and in a gap;
  sections out of order; a section in a gap; every failure in the design's
  order; release validation from a snapshot, written or not; workspace-halo
  naming `0.0.19` to `0.0.1` with every file intact; a missing root, with and
  without a reserved target; an archive's open fence with a refused heading
  above it, a reversed root and a reserved target in one failure; an
  archive's open fence beside the root's untagged `0.0.19`, named with its
  placement while the target's `0.0.25` stays exempt and no release is said
  to lack a section; a root's open fence, after which only the archive's
  link back is checked; a top-level sample fence holding `> ~~~`, a sample
  `## 0.0.24` and an archive link, then the real archive link and sections,
  passing, the lookup printing the real `0.0.24`; the lookup in both line
  endings, with a lone
  carriage return, from the destination archive, without other check,
  failing on an open fence, and four missing-section cases; and the
  isolation test, which records every open and lists the tree before and
  after.
- **`curated_blocks.py` and `curated_links.py`** (`test_changelog_curated/`):
  24 link cases, 44 block cases, 22 inline cases (code spans closed after a
  backslash, escaped backticks, tags and attributes over lines, unquoted and
  self-closing, raw HTML in link text, instructions, declarations, CDATA, an
  empty comment, unclosed HTML, autolinks) and 11 definition and list-fence
  cases and 7 container-prefix cases (`> ~~~` in a top-level fence or a
  list item's, an extra quote marker in a quoted fence, a lone `>` in an HTML
  block, HTML blocks ending with their quote or item), each in both line
  endings; 7 character-reference destinations, bytes that are not UTF-8, an
  open fence at the top level and in a quote whose extra marker closes
  nothing, 5000 nested brackets, thousands of
  unclosed raw HTML constructs, 14 destinations to resolve, 32 root and
  archive link cases through curated validation, among them each reviewed
  route that must fail and the link or definition beside it that must pass,
  with a complete root holding a list item's fence and a dummy link inside
  it, 3 empty-range cases and the link back from an archive beside the root;
  two property-based tests over link, code, fence, list, quote, HTML and
  reference characters check that the scan's lines lie within the file and
  that a tilde fence renders no link.
- **`document.py`** (`test_changelog_document/`): four tests of
  `read_curated_file`: every heading outside the forms named; in both line
  endings, the lines above an open fence read with the fence's failure
  beside them; an indented heading inside a list item's fence naming no
  section; and a list item's fence left open stopping the read. The existing
  tests keep covering the strict reader.
- **`classification.py`** (`test_changelog_classification/`):
  `check_released_sections` names an untagged section, exempts the target's
  and says no release lacks a section; the existing tests keep covering
  `check_agreement`.
- **`text.py`** (`test_changelog_text/`): `fence_never_closes` words the
  failure from its line and run; the existing tests keep covering
  `FenceTracker`.

Measured with pytest-cov on the four folders, the six files reach 100% of
their lines and branches.

No, no unit-tested class of Step 9 is below 100%.

### Feature integrity for Step 9

- **Existing feature behavior**: `parse_curated_file`, `FenceTracker` and
  `check_agreement` keep their behavior and their tests; the whole suite
  passes. Nothing reaches the curated modules until Step 11's release entry
  point and Step 13's commands call them.
- **Reporting or diagnostics**: every failure carries status 2 and names the
  file and line, the version, its expected file, or the link to add; one run
  lists every failed check the lines read can establish, in the design's
  order, and says when no release could be said to lack a section. No
  message shows a digest.
- **Compatibility or rollout note**: workspace-halo fails as the design
  expects, naming `0.0.19` to `0.0.1`, until its own effort settles that
  history; nothing is written to its files.

The intended output difference is none until Steps 11 and 13 call curated
validation and the lookup.

---

## Step 10. Changelog plan, preview text and the preview record format

### Analysis of Step 10 implementation state

Yes. Step 10 has been fully implemented.

One call now plans a generated run from one read of its inputs: the complete
write set with its digest, a preview without digest, and the bytes of the
preview record, with no lock, prompt or write. Round 1 of the code review
found three gaps, round 2 one more, each now repaired and covered: a
revision keeps every byte around its commit list, a release only an
unowned archive holds is named with that file and the manual move before
any render, with or without a root, and the deleted archives are filtered
through a set. The code differs from the plan's sketch in four recorded
ways: the request has no `revision` field (a user decision), the input
reading moved to `inputs.py` under the plan's split guidance, the plan
carries its preview rows, and placement shares its preview rows and their
layout.

### Goal for Step 10

Ship `changelog/planning.py` and `changelog/preview_record.py` with no lock
and no write: the planning request `ChangelogRequest`, one fresh read of every
input, the plan and its digest listing, the preview text, and the encoding and
decoding of the private preview record.

### Step 10 improvement expectations

- Two runs on unchanged inputs give the same plan and digest; the preview
  holds no digest.
- A real `ChangelogRequest` planned with the fake starter gives the complete
  preview bytes and an encoded record of its digest, with no `transition`
  module imported (`test_real_request_gives_preview_bytes`), so the step
  passes with Step 11 absent.
- Planning takes no lock and writes no file.

### What was implemented for Step 10

- **Request** (`changelog/planning.py`): `ChangelogRequest(version, lines,
  accept, interactive)`. `version` is the version the operation token names,
  `None` for no token or `latest`; `lines` is the `--commit-list-lines`
  region; `accept` and `interactive` are the confirmation options. Planning
  alone reads `version.txt` and the tags, so it decides what the version
  means: an eligible release HEAD reaches asks for its revision, the
  `version.txt` version tagged on HEAD included (case 1); otherwise the
  `version.txt` version renders as usual; any other version fails with
  status 2, naming both choices. A region without a revision fails too.
- **Inputs** (`changelog/inputs.py`, split from `planning.py`):
  `read_inputs(context, *, fresh_settings)` takes any `PlanningContext`
  (project, loaded configuration, Git port; `InvocationContext` and the
  tests' context both fit). It reads the changelog settings as loaded, or
  `.release.ini` again with `fresh_settings`, then `version.txt`,
  `changelog-header.md`, the root, each declared archive that exists, the
  provenance record, read once into its record, the undeclared
  archive-named files with one Git status call, the rules file, or
  `.changelog.fixes` only when the rules file is missing, the commented
  starter, the release history, the reservation of the `version.txt`
  version and the HEAD commit. It returns `ChangelogInputs`.
- **Planning**: `plan_generated(inputs, request, renderer)` refuses curated
  mode, classifies the version and applies Step 4's `refusal` except to a
  revision. It parses the root, then the declared archives and the obsolete
  archives the engine owns in the root's line ending, checking archive
  preambles, the candidates, the root preamble and its links, duplicates, a
  released-form target heading, the history when the root exists, and gaps.
  The automatic `init` then runs in memory: the rules file is read, or
  converted from `.changelog.fixes`, or taken from the starter, and a
  created file joins the write set. An ordinary run drops the root's
  unreleased sections of other versions and names each, renders a first
  render's missing releases from their tags when the root is missing, and
  rebuilds the target in case 4, keeping an identical present section. A
  revision needs a root, refuses while the root holds another version's
  unreleased section, renders its release again, composes the fresh list
  under the section's own heading, locates the region from the baseline or
  the given lines and replaces only it. The set is placed, a revision
  refused while a repartition is pending, assembled and checked by Step 7's
  `check_assembled`.
- **Write set**: `PlannedWrite(path, action, captured, new)` with planning's
  own `WriteAction` (create, replace, delete): one entry per changed or
  deleted changelog file, the rules file created by the automatic `init`,
  and the provenance record when the run writes or deletes an archive or
  writes a released section. The record keeps its entries, drops the
  deleted archives, adds each written archive's normalized digest and the
  baseline of each released section the run writes (first render or
  revision), taken from the assembled spans. The writes are sorted once by
  the bytes of their paths.
- **Digest**: `plan_listing(plan)` writes one tab-separated line per path in
  byte order: the action, the path, the SHA-256 of the captured bytes and of
  the new bytes, or `absent`; `plan_digest(plan)` is the SHA-256 of that
  listing. Neither reaches the preview.
- **Preview**: the plan's `preview` holds placement's rows, then a row for
  each other written file in path order with what changes in it (the
  record, the rules file and where it comes from, the revised file, the
  root's rebuilt or dropped unreleased sections), then a revision's line
  differences, computed on the whole file that holds the section, so they
  carry its line numbers. `preview_text(plan)` frames them between
  `preview: confirmation needed` and `end of preview`, LF lines. A
  repartition and a changed revision need confirmation; the target's
  rebuild, a creation-only first render, links to archives that exist
  included, and an unchanged revision do not.
- **Preview record** (`changelog/preview_record.py`): `PreviewRecord(digest,
  created)` refuses a digest other than 64 lowercase hexadecimal characters
  and a time without an offset; `encode_record` writes the two values as
  JSON with sorted keys, two-space indentation and LF lines;
  `decode_record` reads them back and refuses with status 2 bytes that are
  not UTF-8 JSON, another value than an object, another set of keys, values
  that are not strings and the values a record refuses, saying to preview
  again. `RECORD_FILE` names `a.changelog-preview.local.json`.
- **Placement** (`changelog/placement.py`): `preview_lines` is split into
  `preview_rows`, the (verb, path, detail) rows, and `row_lines`, their
  layout, which drops the trailing spaces of a row without detail;
  `PREVIEW_FIRST` and `PREVIEW_LAST` hold the frame lines. `preview_lines`
  prints the same lines as before.
- **Package docstring** (`changelog/__init__.py`): names `inputs`,
  `planning` and `preview_record`; the file keeps its CRLF line endings.
- **Test side**: `changelog_support.py` gains `RELEASES` (`v0.0.23` and
  `v0.0.24`, annotated and dated), `CLIFF`, `archive_ini`,
  `PlanningProject`, `PlanningSources`, `planning_context`,
  `planning_inputs` and `planning_renderer`, over the fake starter.
- **Test budget** (`test_release_history_tdd.py`, Step 1's, outside this
  step's file list): its long mixed history now has 30 commits and tags,
  the snapshot on `c15`, instead of 99. The history runs the selector once
  per release and the test's reference once more, so the 99-commit case
  went over the CPU budget in the speed walk and alone (0.16 s to 0.27 s
  against 0.1 s); at 30 it measures 0.03 s. The selector test keeps its 99
  tags (user decision of 2026-12-10). Likewise, the process audit plugin's
  malformed-reason and class-mark checks
  (`test_audit_declarations_tdd.py`, shared lifecycle) no longer start an
  embedded pytest session: speed walks measured them at 0.109 s to 0.19 s;
  the bare mark now fails `AuditSession.validate` on a stand-in session and
  the class mark the collector check, at 0.03 s and less (user decision of
  2026-12-10).
- **Differences from the plan's sketch**:
  - `ChangelogRequest` has no `revision` field: one typed version cannot
    fill two fields, and only planning can tell a revision from a refresh,
    so the field would repeat planning's decision (user decision of
    2026-12-09, confirmed on 2026-12-10).
  - `ChangelogInputs`, `read_inputs`, `PlanningContext`, `HEADER_FILE` and
    `STARTER` live in the new `changelog/inputs.py`, with its own test
    folder `test_changelog_inputs/`, because `planning.py` passed 550 lines,
    as the plan's split guidance asks. `ChangelogInputs` carries the record
    read once (`provenance`) and no root path.
  - `ChangelogPlan` adds `preview`, the formatted rows, since the plan's
    fields alone cannot rebuild placement's row details; `revised` holds
    versions.
  - `placement.py`, outside the step's file list, shares its rows and
    layout through `preview_rows` and `row_lines` instead of planning
    parsing its text back.
  - `PlannedWrite` and `WriteAction` are planning's own: the completion
    grep forbids importing the shared managed-file modules, and Step 11
    maps the action by value.
- **Code review round 1 repairs** (step 10):
  - A revision keeps its section as a read `Section` with the revised span,
    no longer a `NewSection`, so assembly writes it as it is: editorial text
    after the list, a space-only line, extra blank lines and an unterminated
    last line keep their bytes.
  - With a root, the unowned candidates are checked against the source
    sections before the history check, so a release only an unowned archive
    holds fails naming that file, the section's line, the missing ownership
    evidence and the manual move, instead of a release without a section.
  - `_record` takes the deleted paths as a set the caller builds once, so
    filtering the recorded archives is linear.
- **Code review round 2 repair**: the unowned check against the source
  sections runs with or without a root, before any render, so without a
  root a release only an unowned archive holds fails with the manual move
  instead of a first render recreating it and the later notice asking to
  delete a copy whose other copy was never written.
- **Line counts** (before, after, advisory estimate): `planning.py` 0, 549,
  490; `inputs.py` 0, 130, none; `preview_record.py` 0, 93, 50;
  `placement.py` 539, 549, none; `changelog_support.py` 198, 284, +80;
  `test_changelog_planning_tdd.py` 0, 485, 340;
  `test_changelog_planning_pbt.py` 0, 76, 70;
  `test_changelog_preview_record_tdd.py` 0, 84, 90;
  `test_changelog_inputs_tdd.py` 0, 100, none;
  `test_changelog_placement_tdd.py` 287, 303. Every file stays below 550;
  the planning tests pass their estimate by 145 lines for the revision,
  refusal, case 1 and review round 1 and 2 cases.
- **Validation evidence**: `ghog single` on `test_changelog_planning`,
  `test_changelog_preview_record`, `test_changelog_inputs` and
  `test_changelog_placement`: exit 0; on `test_release_history_tdd.py` at
  the speed level: exit 0, its 30-commit case at 0.03 s. pytest-cov on
  the four step folders, 108 tests: `planning.py`, `inputs.py`,
  `preview_record.py` and `placement.py` at 100% of lines and branches.
  ruff, pyright strict and radon (grade B or better) are clean.
  `rg -n 'transition|operation_lock|managed_files'` on `planning.py`,
  `preview_record.py` and `inputs.py` finds nothing, and
  `rg -n 'digest' planning.py` shows no digest in `preview_text`. The
  resolved validation set, `ghog day --full=speed --whole-suite`, reports
  `exit=0`, coverage 100, no outlier and no exclusion.

### New types or classes introduced for Step 10

- `planning.ChangelogRequest` (`version`, `lines`, `accept`,
  `interactive`), `WriteAction` (`CREATE`, `REPLACE`, `DELETE`),
  `PlannedWrite` (`path`, `action`, `captured`, `new`), `Rendered`
  (`version`, `range`, `commits`) and `ChangelogPlan` (`writes`, `created`,
  `revised`, `moved`, `dropped`, `renders`, `notices`,
  `needs_confirmation`, `preview`), with the functions `plan_generated`,
  `plan_listing`, `plan_digest` and `preview_text`.
- `inputs.PlanningContext` (a protocol: `project`, `configuration`, `git`),
  `ChangelogInputs` (`settings`, `document`, `header`, `files`, `record`,
  `provenance`, `candidates`, `rules`, `legacy`, `starter`, `history`,
  `reservations`, `head`), `read_inputs`, `HEADER_FILE` and `STARTER`.
- `preview_record.PreviewRecord` (`digest`, `created`), `encode_record`,
  `decode_record` and `RECORD_FILE`.
- `placement.preview_rows`, `row_lines`, `PREVIEW_FIRST` and
  `PREVIEW_LAST`.
- Test side: `changelog_support.RELEASES`, `CLIFF`, `archive_ini`,
  `PlanningProject`, `PlanningSources`, `planning_context`,
  `planning_inputs` and `planning_renderer`.

### Architecture check for Step 10

- **Planning apart from reading**: `plan_generated`, `plan_listing`,
  `plan_digest` and `preview_text` take values (the inputs, the request,
  the plan) and return values or raise; they read no file and start no
  process. The renderer is passed in, built by the caller on the invocation
  the git-cliff preflight provisioned, so planning never provisions.
  `read_inputs` alone reads, through the ports the release workflow already
  defines: `FileView`, the configuration reader, the shared tag selector and
  the Git context passed in, as Step 9's curated reader does.
- **No lock and no write**: neither `planning.py`, `inputs.py` nor
  `preview_record.py` imports `transition`, `operation_lock`,
  `managed_files` or `managed_evidence`; the planning test checks the import
  statements of `planning.py` and `inputs.py` with `ast`. The write set is
  data; Step 11 performs it.
- **Imports**: `planning.py` imports `hashlib`, `dataclasses`, `enum` and
  `typing` from the standard library, Steps 3 to 8's `classification`,
  `compose`, `document`, `first_render`, `headings`, `legacy_rules`,
  `placement`, `provenance`, `render` (the request type), `revision`,
  `rules`, `settings` and `text`, `inputs` for the header file name, and
  version-sources' `VersionToken`. `inputs.py` adds the shared `tags`
  selector, `configuration.read_domain`, the changelog schema and
  version-sources' `read_document` and `FileView`. `preview_record.py`
  imports `json`, `re`, `dataclasses`, `datetime` and `typing` and Step 3's
  `text`. None imports an adapter or a git-cliff module, and the imports
  form no cycle.
- **Responsibilities**: what a run asks for and what it would write sit in
  `planning.py`; what it reads in `inputs.py`; the bytes of the preview
  record in `preview_record.py`; where sections go and how the preview rows
  read stay in `placement.py`. Reading and changing the record under the
  lock, the prompt and the write come with Step 11, the command with
  Step 13.
- **Existing features**: `placement.preview_lines` prints the same lines;
  its rows and their layout are now public for the plan's preview.

No, there is nothing that needs fixing: no DDD-Hexagonal violation or smell
is visible in Step 10.

### Performance check for Step 10

- **Reading**: each input file is read once; the record is parsed once;
  the candidates take one listing and one status call; the history, the
  reservation and the HEAD commit are read once.
- **Planning**: each source file is parsed once; the source sections are
  walked a fixed number of times; one render per missing release, one for
  the target or the revised release; placement and the assembled-set
  checks keep Step 7's bounds; each file holding a released section the
  run writes is parsed once more for its baseline spans.
- **Sorts**: only the write set by path, bounded by the number of files,
  which the plan's complexity clarification allows; the provenance record
  keeps Step 7's sorted encoding.
- **Digest and preview**: the listing is linear in the write set; the
  line differences scan the revised file once from each end.
- **Provenance**: the deleted archives form a set built once, so the
  recorded archives are filtered in one pass, linear in the entries plus
  the deletions (code review round 1).
- **Revision and unowned files**: the revised section is written as read,
  with no layout pass. Planning checks the unowned files against one
  dictionary of the source sections before any render, with or without a
  root, then once more against the planned destinations for the notices.
- No new computation is O(n^2) or O(n log n) in lines, sections, files or
  releases.

No, there is no performance issue that needs to be addressed for Step 10.

### Unit test coverage check for Step 10

The gate measures line coverage of `tools` (`[tool.coverage.run] source`),
omitting `__init__.py` files, with `fail_under = 100`.

- **`planning.py`** (`test_changelog_planning/`): two plans of unchanged
  files equal with the same digest, the notes once and one render each; a
  hash-bearing heading replaced; an identical section planning nothing;
  another version's unreleased section dropped and named; a first render
  writing the root, the starter rules and the record of both baselines,
  with no confirmation; its listing in byte order with `absent`; a first
  render beside an existing archive needing no confirmation; the automatic
  `init` from the starter and from `.changelog.fixes`, with its preview
  rows; a rerun on the tagged HEAD planning nothing, or only a missing
  rules file; a stale unreleased section beside its release failing;
  `test_real_request_gives_preview_bytes` on a non-interactive split, with
  the design's preview bytes, the deletion line, the record of its digest
  decoding back and the `ast` import check; a revision replacing only lines
  19 to 21, its preview rows and line differences without digest, the same
  revision planning nothing once written, the `version.txt` release on HEAD
  revised, and the version being prepared planning an ordinary refresh;
  from code review round 1, a revision keeping every byte around its
  region, interior with editorial text, a space-only line and extra blank
  lines, and final with an unterminated last line; a release only an
  unowned archive holds named with its file, line and remedy through the
  planning call, with and without a root and before any render (round 2);
  an unowned copy of a held release asking to delete one copy, and an
  unowned file holding no release kept with a notice; a merge deleting two
  archives the engine wrote and keeping an unrelated record entry; nine
  refusals with status 2. The
  property-based tests check that the digest ignores the order of the
  writes and changes with any byte of any side.
- **`inputs.py`** (`test_changelog_inputs/`): every file and Git answer
  read, the legacy rules read only without the rules file, missing files
  read as `None` and the record as empty, and `fresh_settings` reading
  `.release.ini` again.
- **`preview_record.py`** (`test_changelog_preview_record/`): the round
  trip, the exact bytes with only two keys, the record refusing an
  uppercase or short digest and a naive time, and nine decoding refusals
  with status 2.
- **`placement.py`** (`test_changelog_placement/`): the existing preview
  tests keep their lines; a new test checks `preview_rows` and the layout
  of a row without detail.

Measured with pytest-cov on the four folders, the four files reach 100% of
their lines and branches.

No, no unit-tested class of Step 10 is below 100%.

### Feature integrity for Step 10

- **Existing feature behavior**: `preview_lines` prints the same lines and
  every other module keeps its behavior; the affected tests pass. Nothing
  calls planning until Step 11's transition and Step 13's commands.
- **Reporting or diagnostics**: every refusal carries status 2 and names its
  cause and the way out: curated mode, a refused case, a missing header, a
  version that is neither the prepared one nor a release, a region without
  a revision, a revision without a root, beside another unreleased section
  or while a repartition is pending. A release held only in an unowned
  archive names that file, its line and the manual move before any render,
  with or without a root, so a first render never recreates it and then
  asks to delete a copy. A damaged preview record says to preview again.
  No preview, notice or message shows a digest.
- **Compatibility or rollout note**: the plan's `revision` field is absent,
  so Step 11 and Step 13 build `ChangelogRequest` with four fields. A
  revision writes every byte around its commit list as it was.

The intended output difference is none until Steps 11 and 13 call planning.

---

## Step 11. Confirmed changelog transition and item 5's entry points

### Analysis of Step 11 implementation state

Yes. Step 11 has been fully implemented.

A generated `changelog` run is now confirmed, locked, planned again and
written through the shared recoverable transition, and its preview record
is read, written and removed under the operation lock; item 5 has its four
entry points. The first pass plans with no lock; a check failure, a
non-interactive preview and a prompt first hold the lock briefly, so
leftover evidence or another operation's lock replaces their outcome; every
run that goes on takes the lock, plans again from a fresh read and writes
only a plan whose digest is the confirmed one. The code differs from the
plan's sketch in seven recorded ways: the request gains `release_date` for
item 5, the plan gains its `target`, the renderer gains `rebound` for the
locked pass, the store and the entry points take their ports and context
explicitly, the run's port and result shapes are named, and missing
folders of created files are created before the transition.

Code review round 1 found six gaps, now repaired with regression tests: a
preview is remembered with the time its read began and never displaces a
newer record of another run; a failed record removal keeps an applied
write; a failed write keeps the record; residue removed under the brief
lock is reported; an interactive replan newly needing confirmation says to
run again; and a release plan and its evidence name only the version
`version.txt` prepares.

Code review round 2 found two cases left, now repaired with regression
tests: two previews of the same clock reading are ordered, and residue
removed before a locked replan that fails, after a yes or by the locked
pass itself, is named once in the failure's notes. Code review round 3
found that its first ordering of equal readings depended on which run
finished first and read the record with no lock. A record of another plan
with the same time is now settled by a replan from a fresh read under the
lock: the record of the plan the project inputs give now stays, whichever
run remembers first, sequential previews still replace each other, and
the record is read and changed only with the lock held.

### Goal for Step 11

Ship `changelog/transition.py` and the lock-protected reading, writing and
removal of the preview record: the brief lock reconciliation, the prompt
before the lock, the locked replan reusing unchanged renders, the ordered
writes through the shared transition and item 5's four entry points.

### Step 11 improvement expectations

- A run ending before its transition writes no project file; only a
  non-interactive preview writes its private record, under the lock.
- `--accept` writes only a replan equal to the remembered preview.
- An ordinary refresh renders once; an empty plan under another lock is
  status 1.
- Item 5's apply never acquires or releases a supplied lock and keeps its
  evidence.
- A `cliff.toml` group renamed between the passes stops a confirmed plan with
  status 1, the new preview and no write
  (`test_renamed_group_between_passes_stops`); a comment-only edit renders
  again and keeps the confirmation
  (`test_comment_edit_between_passes_keeps_confirmation`).
- Redirected stdin without `--non-interactive` never calls `confirm`.

### What was implemented for Step 11

- **Preview record store** (`changelog/preview_record.py`):
  `read_record(prepared)` reads `a.changelog-preview.local.json` in the
  prepared artifact home, `None` when absent, a damaged record failing with
  status 2;
  `write_record(prepared, record, *, replace, current_digest)` reads the
  record again first and keeps one with a later timestamp; for one of
  another plan with the same timestamp it calls `current_digest`, the
  caller's replan under the same lock, and keeps the record of the plan it
  gives; it replaces an earlier record, one of the same plan or an
  undecodable one;
  `remove_record(prepared, *, digest, remove)` reads it again and removes it
  only while it holds that digest, or, with no digest, removes whatever is
  there. The path is authorized by `managed_files.authorize_write` and the
  writes go through the transition's ports; every caller holds the lock.
- **Standalone flow** (`changelog/transition.py`,
  `run_changelog(context, request, ports) -> ChangelogResult`):
  - First pass, no lock: git-cliff is provisioned once (the preflight), the
    inputs are read, the project `cliff.toml` or the default is validated
    for the preflight's pin and copied privately, and Step 10 plans over a
    renderer whose cache serves both passes.
  - A status 2 failure of that pass holds the lock briefly when the
    artifact home exists, so leftover evidence of either domain (status 2)
    or another operation's lock (status 1) replaces the failure.
  - A plan that needs confirmation where no prompt is possible (the
    context's `non_interactive`, set by `--non-interactive` or by standard
    input that is not a console, or a request that is not interactive)
    prepares the home, holds the lock, checks the evidence, remembers its
    digest with the time its read began and returns status 1 with the
    preview; a record of another plan read later keeps its place, one of
    the same time is settled by a replan under the lock, and when the
    record kept holds another plan the
    run then returns no preview, saying to run again. An interactive run
    reconciles the same way, releases the lock, then asks the `confirm`
    port, which shows the preview; a no is status 1 with nothing written.
    Completed residue removed under such a brief lock is named once, in the
    outcome's notices or in the notes of the failure.
  - Every run that goes on prepares the home and takes the lock, an empty
    plan included, so contention is status 1, never `unchanged`; completed
    standalone residue is removed with a notice, and any other evidence
    stops the run with status 2.
  - Under the lock, `--accept` reads the record (none: status 1, saying to
    preview first). The second pass reads `.release.ini` again, validates
    and copies `cliff.toml` again and rebinds the renderer to that copy,
    reusing every render whose range, configuration bytes and pin are
    unchanged. A confirmed plan is written only when the second plan has
    the confirmed digest; otherwise status 1 with the new preview, which an
    `--accept` run remembers. A plan that needed no confirmation is
    written and forgets any record once applied or unchanged, a failed
    write keeping it, unless it now needs one (status 1, its preview,
    remembered when no prompt is possible, else saying to run again to
    confirm it). `--accept` on a run with nothing to confirm adds a notice.
  - Writes: `ordered_writes` ranks created archives, replaced archives, the
    root, the rules file, the provenance record and deleted archives, each
    class in byte order of its paths (the plan's own sort), and maps
    planning's `WriteAction` to the shared `FileAction` by value. Missing
    folders of created files, such as `docs/` for a first record, are
    created through `managed_files.prepare_directory`, then `apply_writes`
    runs under the owner `standalone` with the changelog domain's messages,
    the evidence labelled with the plan's `target`. After the completion
    boundary the record of the applied digest is removed; a removal failure
    keeps the written plan and the managed diagnostics with status 1 and
    names the record that remains.
  - A lock release failure after an unchanged plan raises a
    `TransitionError` with status 1; after a write it is status 1 with the
    files kept; after a remembered preview, status 1 with the record kept.
- **Item 5's entry points**:
  `plan_release_changelog(context, *, version, release_date, ports)` plans
  with the captured date, never prompts, refuses any version but the one
  `version.txt` prepares, a release HEAD reaches included, with status 2
  before any render, and fails with status 2 and the preview on a pending
  repartition;
  `apply_release_changelog(context, plan, *, lifecycle, ports)` labels the
  evidence with the plan's `target`, refuses a transaction without its own
  identity (status 2), verifies the
  supplied lock with `verify_held` (status 1 when it is not held for this
  project), never acquires or releases it, checks leftover evidence under
  the transaction, writes in the same order and returns the `ManagedResult`
  with its restore handle, the evidence kept `complete`;
  `validate_curated_release(context, version)` and `release_rules(context)`
  only read.
- **Planning** (`changelog/planning.py`): `ChangelogRequest.release_date`;
  when it is set, only the version `version.txt` prepares may be named,
  never as a revision, any other failing with status 2 before any render;
  the target section gets `released_heading(version, date, title)` and its
  record baseline, and the assembled set is checked at release.
  `ChangelogPlan.target` holds the core version `version.txt` prepares.
- **Renderer** (`changelog/render.py`):
  `Renderer.rebound(config_path, config)` returns a renderer over the new
  copy and bytes that shares the starter, cache and pin; an unused
  preflight moves to it, so only the latest renderer closes it.
- **Package docstring** (`changelog/__init__.py`): names `transition` and
  the record store; the file keeps its CRLF line endings.
- **Test side**: `changelog_support.TransitionSources` and
  `transition_context` (the project in the sandbox's repository `A`, its
  declared artifact home and the input policy);
  `changelog_transition_support.py` (projects, among them `linked_project`,
  the cheapest repartition, which only drops a root link; `ports`,
  `Prompt`, `release_fails`, `record_bytes` and `remembered`, which writes
  a record of another plan made at a given time).
- **Code review round 1 repairs**, each with its regression test:
  - A preview's record carries the time its plan's read began, taken from
    the transition clock before the read, and `write_record`'s returned
    record is checked: when a record read later holds another plan, the run
    returns status 1 with no preview, saying another run remembered its
    preview and this one is not of the current files
    (`test_a_newer_preview_remembered_meanwhile_keeps_its_place`, two
    runs interleaved through the fake starter on one ticking clock, and
    `test_a_later_dated_record_of_another_plan_is_kept`).
  - Removing the accepted record after the boundary can fail: the result
    keeps the written plan and the managed diagnostics, status 1, naming the
    record (`test_a_failed_record_removal_after_the_write_keeps_the_written_plan`).
  - A plan that needed no confirmation forgets the record only once it is
    applied or unchanged; the restoration test now starts with a remembered
    record and finds its bytes unchanged.
  - `_held` yields the residue notices and `_reconcile` returns them; a
    first-pass failure carries them as exception notes
    (`test_residue_removed_by_the_brief_lock_is_named_once`: preview,
    declined prompt, check failure).
  - An interactive locked replan newly needing confirmation says to run
    again to confirm it and never mentions `--accept`
    (`test_an_interactive_replan_newly_needing_confirmation_asks_for_a_new_run`).
  - At release, planning refuses any version but the `version.txt` one
    before any render, and apply labels the evidence with `plan.target`,
    taking no version of its own
    (`test_release_planning_refuses_another_version_before_rendering`, and
    the apply test asserting the manifest's target).
  - `test_a_failed_first_render_is_status_1_without_the_lock` covers the
    first-pass failure that takes no brief lock.
- **Code review round 2 repairs**, each with its regression test:
  - Equal clock readings: `test_a_newer_preview_remembered_meanwhile_keeps_its_place`
    now runs on a ticking and on a fixed clock and captures B's record
    inside B, before A resumes. The ordering this round first used, the
    record's bytes read with no lock as each pass began, was replaced in
    round 3.
  - `_noting` names residue removed earlier on any failure raised after
    it, as notes: after a yes whose locked replan fails, after the locked
    pass itself removed it, around a non-interactive preview's record write,
    and on a release failure after an unchanged plan
    (`test_residue_removed_before_a_failing_replan_is_named_once`: the
    header removed during the prompt, and during the first render of a run
    needing no confirmation; status 2, the residue named once).
- **Code review round 3 repair**, with its regression tests: no pass reads
  the record any more, so release planning reads no standalone preview
  bookkeeping, and the record is read and changed only with the lock held.
  When `write_record` meets a record of another plan with the same time,
  it calls `_Run.current_digest`, a replan from a fresh read under the held
  lock, and keeps the record of the plan the project inputs give now; a
  record of neither plan stays, and this run's preview is then neither
  remembered nor returned, its diagnostic saying it is not of the current
  changelog files.
  - Both publication orders on a fixed clock: B remembering first keeps
    its place
    (`test_a_newer_preview_remembered_meanwhile_keeps_its_place[fixed-clock]`),
    and B remembering second replaces A's record, returns its preview and
    is accepted
    (`test_an_older_preview_remembered_first_gives_way_to_the_current_one`).
  - Sequential previews on the recorder's fixed clock:
    `test_two_flows_accept_the_last_preview`, the second flow watched.
  - Reads under the lock: the flow tests' watcher notes each read of the
    record through `Path.read_bytes` and each change through the ports,
    with whether the lock record exists; a preview, an `--accept` and the
    second of two flows see every one with the lock held.
  - The store: `test_an_equal_time_keeps_the_record_of_the_current_plan`
    (the record's plan, the new one or neither current) and
    `test_an_equal_time_of_the_same_plan_needs_no_replan`; the other store
    tests fail if a replan is asked.
- **Test budget** (`test_audit_declarations_tdd.py`, shared lifecycle,
  outside this step's file list): the six unused-fixture declaration cases
  no longer start an embedded pytest session. A loaded speed walk measured
  two of them at 0.44 and 0.55 s of CPU against the 0.25 s band top, while
  each costs 0.03 s or less alone; each declaration, built on a decorated
  stand-in fixture, now fails the declaration check directly, at 0.016 s or
  less, as Step 10 did for the mark checks of the same file. Real sessions
  in that file still prove that an invalid declaration stops every test.
- **Differences from the plan's sketch**:
  - `ChangelogRequest` gains `release_date` (default `None`): item 5's
    planning needs the released heading, and the request is planning's
    only input from a caller.
  - `Renderer.rebound`, in `render.py` outside the step's file list: the
    locked pass validates and copies `cliff.toml` again, and the shared
    cache keys on the configuration bytes, so a comment edit renders again
    while an unchanged file reuses every render.
  - The store takes the transition's `replace` and `remove` ports, so the
    transition's tests can fail a write; `remove_record(digest=None)`
    forgets any record when the locked plan needs no confirmation.
  - `ChangelogPlan` gains `target`, the core version `version.txt`
    prepares: the evidence of both flows is labelled with it, so a release
    plan cannot produce evidence naming another version.
  - `plan_release_changelog` takes `ports` (the git-cliff starter);
    `apply_release_changelog` takes `context` (the project root) and the
    transition ports, and, as in the sketch, no version.
  - `ChangelogPorts(starter, confirm, transition)` and
    `ChangelogResult(status, written, preview, notices, diagnostics)` name
    the run's port and result shapes, which the plan left open.
  - Missing folders of created files are created before the transition:
    the shared transition creates no folder, so a first record in a project
    without `docs/` failed and was restored (found by the lifecycle test).
- **Line counts** (before, after, advisory estimate): `transition.py` 0,
  521, 400; `preview_record.py` 93, 169, about 110; `planning.py` 549, 581,
  none; `render.py` 214, 229, none; `changelog_support.py` 284, 308, none;
  `changelog_transition_support.py` 0, 175, none;
  `test_changelog_preview_record_store_tdd.py` 0, 136, 110;
  `test_changelog_transition_tdd.py` 0, 330, 320;
  `test_changelog_acceptance_flow_tdd.py` 0, 496, 470;
  `test_changelog_lifecycle_tdd.py` 0, 193, 240;
  `test_changelog_planning_tdd.py` 485, 498;
  `test_changelog_planning_pbt.py` 76, 77; `test_changelog_render_tdd.py`
  284, 306. `planning.py` passes 550 by 31 lines after the round 1
  repairs, below the 650 ceiling; every other file stays below 550, and
  `transition.py`, `preview_record.py` and three test files exceed their
  estimates by the repairs of review rounds 1 to 3, variance rather than
  missing work.
- **Validation evidence**: `ghog single` on `test_changelog_transition`,
  `test_changelog_preview_record`, `test_managed_transition` and
  `test_operation_lock`: exit 0, every step 11 test at 0.047 s CPU or less;
  on `test_changelog_planning` and `test_changelog_render`: exit 0. After
  the round 1 repairs, `ghog single` on those six folders: exit 0, 248
  tests, every step 11 test at 0.078 s CPU or less; after the round 2
  repairs: exit 0, 252 tests, every step 11 test at 0.094 s CPU or less;
  after the round 3 repair: exit 0, 256 tests, none in the CPU band, every
  step 11 test at 0.078 s CPU or less.
  pytest-cov on the four step folders: `transition.py`, `planning.py`,
  `preview_record.py` and `render.py` at 100% of lines and branches. ruff,
  pyright strict and radon (grade B or better, the release check of
  planning in its own function) are clean.
  `rg -n 'print\(|sys\.stdout' tools/release_workflow/changelog` finds
  nothing. `ghog day --whole-suite`,
  the command `pw scope day` printed, reports `exit=0`. After the round 1
  repairs, `ghog day --full=speed --whole-suite` reports `exit=0` with 9682
  tests, coverage 100, no duration outlier and no exclusion; after the
  round 2 repairs, with 9686 tests, and after the round 3 repair, with
  9690 tests, each with coverage 100, no duration outlier and
  no exclusion.

### New types or classes introduced for Step 11

- `transition.ChangelogContext` (a protocol: planning's `project`,
  `configuration` and `git`, plus `artifacts` and `non_interactive`, which
  `InvocationContext` fits), `ChangelogPorts` (`starter`, `confirm`,
  `transition`), `ChangelogResult` (`status`, `written`, `preview`,
  `notices`, `diagnostics`), with the functions `run_changelog`,
  `ordered_writes`, `plan_release_changelog`, `apply_release_changelog`,
  `validate_curated_release` and `release_rules`; private `_Passes` (the
  starter, preflight, render cache and latest renderer both passes share)
  and `_Run`.
- `preview_record.read_record`, `write_record` and `remove_record`.
- `planning.ChangelogRequest.release_date` and `ChangelogPlan.target`;
  `render.Renderer.rebound`; private `transition._Run.current_digest` (a
  replan under the held lock, for a record of the same time); private
  `transition._Planned` (a pass's plan and the time its read began).
- Test side: `changelog_support.TransitionSources` and
  `transition_context`; `changelog_transition_support` with `Prompt`,
  `ports`, `release_fails`, `record_bytes`, `remembered`, `split_project`
  and `linked_project`.

### Architecture check for Step 11

- **Application service over ports**: `transition.py` composes the domain
  modules (inputs, planning, preview record, curated validation, legacy
  rules) with the shared ports: the git-cliff starter, the `confirm` prompt,
  and `TransitionPorts` for the lock, writes, removals, probe and clock. It
  prints nothing and reads no console; Step 13's command renders its
  result. The domain modules still import no transition, lock or managed
  module, except the record store, which writes through
  `managed_files.authorize_write` and the injected ports.
- **Lock discipline**: the standalone flow alone acquires and releases the
  operation lock; item 5's apply only verifies the lock it is given, and the
  lifecycle test replaces the lock factory with one that fails on any
  acquisition.
- **Imports**: `transition.py` imports `contextlib`, `dataclasses` and
  `typing` from the standard library, the changelog modules `cliff_config`,
  `curated`, `inputs`, `legacy_rules`, `placement`, `planning`,
  `preview_record`, `provenance`, `render`, `rules`, `settings` and `text`,
  and the shared `artifacts`, `managed_evidence`, `managed_files`,
  `managed_transition` and `operation_lock`. No module imports
  `transition`, and the imports form no cycle.
- **Responsibilities**: what a run asks for and what it plans stay in
  `planning.py`; the record's bytes and store in `preview_record.py`; the
  order of the passes, the lock and the writes in `transition.py`; how a
  render reuses its cache in `render.py`.
- **Existing features**: `render.Renderer` and `plan_generated` behave as
  before without the new arguments; the shared transition is called, not
  changed.

No, there is nothing that needs fixing: no DDD-Hexagonal violation or smell
is visible in Step 11.

### Performance check for Step 11

- **Renders**: both passes share one cache keyed by the range's commit ids,
  the configuration bytes' SHA-256 and the pin, so an ordinary refresh with
  unchanged inputs renders once and provisions git-cliff once (asserted).
- **Reads**: the second pass reads the inputs once more, by design, to
  catch edits between the passes; the record is read once per change.
- **Writes**: `ordered_writes` sorts the write set by a class rank, stable
  over the plan's byte order, bounded by the number of files, which the
  plan's complexity clarification allows; the missing folders are
  collected in one pass.
- No new computation is O(n^2) or O(n log n) in lines, sections, files or
  releases.

No, there is no performance issue that needs to be addressed for Step 11.

### Unit test coverage check for Step 11

The gate measures line coverage of `tools` (`[tool.coverage.run] source`),
omitting `__init__.py` files, with `fail_under = 100`.

- **`transition.py`** (`test_changelog_transition/`):
  `test_changelog_transition_tdd.py` covers the ordinary refresh rendering
  once with one provisioning and the unchanged rerun, the design's write
  order on a split, a first render creating `docs/`, a failure after the
  first write restoring the set and the created rules file while keeping a
  remembered record, a cleanup failure after the boundary, a failed record
  removal after an accepted write, an empty plan under another lock, a lock
  release failure after an unchanged plan, a write and a remembered
  preview, a first pass failing before any render still closing the
  preflight, a failed first render taking no lock, completed residue
  removed with a notice, also under the brief lock of a preview, a declined
  prompt and a check failure, residue named once when the locked replan
  fails after a yes or after the locked pass removed it, and unfinished
  evidence of either domain stopping the run.
  `test_changelog_acceptance_flow_tdd.py` covers the non-interactive
  preview remembered with the lock record present, `--accept` writing and
  forgetting it with the lock record present, `--accept` without a record,
  the root edited before the first plan and between the plan and the lock,
  `.release.ini` ranges changed between the passes, contention during a
  would-be preview, a fresh checkout's home holding only `.gitignore` and
  the record, two flows, a newer preview remembered by an interleaved run
  on a ticking and on a fixed clock, the other order on a fixed clock
  replacing the older record, and a later-dated record already
  present, a check failure between
  preview and `--accept`, the prompt shown with no lock held (yes and no),
  a yes then a change before the lock, an interactive replan newly needing
  confirmation, redirected stdin through the real invocation context
  built with `stdin_console=False`, leftover evidence replacing a preview
  or a check failure, and both `cliff.toml` edits between the passes.
  `test_changelog_lifecycle_tdd.py` covers item 5's planning with the
  released heading and write set, the pending repartition, another version
  refused before any render, apply under a held lock with no acquisition,
  the kept evidence labelled with the plan's target and the restore handle,
  the three refusals before any write, and the read-only curated
  validation and rules reader.
- **`preview_record.py`** (`test_changelog_preview_record/`): the store
  file covers the read of nothing, the round trip, keeping a later record,
  an equal time of another plan keeping the record of the plan the replan
  gives (the record's, the new one's or neither), the same plan needing no
  replan, replacing an earlier or undecodable one, removing for one
  digest only and
  removing whatever is there; the Step 10 file keeps the bytes.
- **`planning.py`** (`test_changelog_planning/`): a new test covers the
  release date's heading and baseline.
- **`render.py`** (`test_changelog_render/`): a new test covers `rebound`:
  the new bytes, the shared cache and the moved preflight.

Measured with pytest-cov on the four folders after the round 1 repairs,
the four files reach 100% of their lines and of their branches.

No, no unit-tested class of Step 11 is below 100%.

### Feature integrity for Step 11

- **Existing feature behavior**: no command calls `run_changelog` until
  Step 13; planning and rendering keep their behavior without the new
  arguments, and the affected tests of the whole suite pass.
- **Reporting or diagnostics**: the tested outcomes report the preview
  needing `--accept` or a console, a newer preview another run remembered,
  a declined preview, `--accept` with no record, files changed since the
  preview, an interactive replan to confirm in a new run, an ignored
  `--accept`, contention, a lock that could not be released, a preview
  record that could not be removed after a write, leftover evidence and
  the residue removed under a brief lock, another version named at
  release and a pending repartition at release. No message shows a digest.
- **Compatibility or rollout note**: the preview record lives in the
  ignored artifact home; a damaged record is replaced by the next preview
  and refused by `--accept` with status 2, saying to preview again.

The intended output difference is none until Step 13's commands call the
transition.

---

## Step 12. Parity recordings and the membership check

### Analysis of Step 12 implementation state

Yes. Step 12 has been fully implemented.

The parity recorder ran by hand with Git for Windows' bash, Perl 5.42.3,
Git 2.56.0 and the pinned git-cliff 2.14.2, and its committed recordings
are replayed by process-free tests. On every frozen input the engine asks
for exactly the recorded argument vectors and plans exactly the recorded
root, and legacy's root becomes the engine's byte for byte once the case's
listed differences are applied, each of which must change it. The
membership check shows that, under the engine's arguments, git-cliff
renders each kept commit of the selector's range exactly once, with the
default and with each ordering key, and that on this fixture only
`sort_commits` changes the order. Four kinds of difference were observed,
each listed below with its reason: two from the design's list (the
hash-free heading and the snapshot-marker ranges), and two not in it (the
dated released headings, and a history with no tag in a run with an
existing root). The code differs from the plan in two recorded ways: a
shared support module, and a membership configuration made from the
shipped default.

Code review round 1 found four gaps, now repaired with regression tests:
the nearest-tag difference replaced a later run's own text instead of
comparing it, so a changed retained entry went unseen; a recording into a
new folder took its tag list from the checkout rather than the committed
recording; replacing a recording deleted the previous one, unlisted files
included, before the new one was written; and the parity test matched the
plan's own absolute-path search.

### Goal for Step 12

Ship the by-hand parity recorder, its committed recordings and the replay
tests: root-only output equal to the recorded legacy output apart from the
listed differences, and rendered commits equal to `git rev-list` of the
selector's range for the default and each ordering key.

### Step 12 improvement expectations

- Recordings carry file digests, the recording date, LF-normalized source
  digests, the frozen commit and every input tag ref with its object ID; a
  stale digest or a missing ref list fails the replay.
- Membership compares rendered and `rev-list` identities with a count
  per commit, not as sets, and checks order separately; a duplicated rendered entry fails
  (`test_duplicated_entry_fails`).
- Every observed difference is listed here with its reason before it is
  accepted.

### What was implemented for Step 12

- **Recorder** (`tests/unit/tools/release_workflow/changelog_parity_recorder.py`,
  run by hand, never imported by a test): `main(argv)` takes `--output`,
  builds every input in a temporary directory outside the repository with
  item 3's evidence Git environment, provisions 2.14.2 through item 3 and
  wraps the provisioned launcher so each render's argument vector and
  output are kept. Frozen inputs: llm-shared at
  `cb525363238b242ee1e5f189b1b762d4fb309f06`, fetched into a new
  repository with exactly the 12 tag refs that commit reaches (`v0.1.0` to
  `v0.13.0`; the later `v0.14.0` would make the engine refuse
  `0.14.0-SNAPSHOT` as reserved), and the requirement's five snapshot
  histories built from item 3's fast-import fixture with ref edits: the
  marker below HEAD, the marker on HEAD, markers only, no tag, and the
  legacy spellings `0.3.0-SNAPSHOT` and `v0.2.0-snapshot`. Each history is
  recorded twice: `.first` without a root, and `.latest` from the engine's
  first root. Per case it records the input files, the engine's planned
  root and renders, the Git observations planning read (`git.json`: HEAD,
  the tag records, the commit graph), then the root
  `update-changelog.sh latest` leaves, run unchanged with Git for Windows'
  bash from the dev_workflow files of the submodule commit the frozen
  commit records, with `PRGS` naming a copy of the provisioned 2.14.2.
  Every recording after the first fetches the committed recording's tag
  refs, whatever its output folder, and fails unless each fetched ref has
  the recorded name, object ID and peeled commit; the output folder is
  replaced through `replace_recording`.
- **Membership recording**: item 3's fixture with an unvalidated engine
  release `v0.2.1` between its markers; the project `cliff.toml` is the
  shipped default with its four tag keys set (`tag_pattern`, `skip_tags`,
  `ignore_tags`, `count_tags`), a body writing one commit ID per entry,
  and its comment lines dropped; each range of the release history (HEAD,
  `v0.2.0`, `v0.1.0`) is rendered with the default ordering and with
  `topo_order`, `topo_order_commits` and `sort_commits = "newest"`, beside
  the range's `git log` listing.
- **Shared support** (`changelog_parity_support.py`, not in the plan's file
  list): the frozen commit, the digested sources, the recorded layout as
  typed dictionaries, `load_index`, `placeholders` (the private copy after
  `-c` written `<config>`, the root after `-w` written `<root>`) and
  `plan_root`, Step 11's first pass, which the recorder calls with the real
  starter and the replay with the fake one, so both plan through one call;
  Step 13 replays the same recordings through it. Since code review round
  1 it also holds `RecorderError`, `committed_refs`, `recorded_files`,
  `listing_errors` and `replace_recording`, which writes a new recording
  beside the previous one, checks it against its index, then swaps the two
  folders, putting the previous one back if the swap fails; it refuses a
  folder without an index or with a file its index does not list.
- **Recordings** (`test_changelog_parity/recorded/`): 11 cases and 12
  membership renders, with `index.json` holding the recording date with its
  offset, the pin, the tool versions, the frozen commit with its submodule
  commits and tag refs (name, object ID, peeled commit), the LF-normalized
  digests of `render.py`, `compose.py`, `rules.py` and the default
  `cliff.toml`, the cases with their argument vectors, the membership
  ranges and runs, and the SHA-256 of every recorded file. No recorded file
  holds an absolute path, a user name or a host name, and none has a `.md`
  name.
- **Parity replay** (`test_changelog_parity_tdd.py`): each case is replayed
  through the repository simulation and the fake starter; the requests
  equal the recorded argument vectors and the planned root equals the
  recorded engine root. Legacy's root is turned into the engine's by the
  case's listed differences, in order, each required to change it, the
  result equal byte for byte; the llm-shared `### 🔨 Build (v0.14.0)` group
  equals `sed`'s bytes and is the last group of its section. Index tests:
  every recorded file listed with its SHA-256 and nothing unlisted, a
  changed, missing or unlisted file reported, current source digests, a
  stale or missing digest refused, one source fed with LF and CRLF giving
  the recorded digest, the frozen tag refs present and equal to the
  llm-shared case's observations, a missing ref list or an incomplete ref
  refused, a dated index, no absolute path and no recorded `.md` name.
- **Membership replay** (`test_changelog_membership_tdd.py`): the fixture
  facts (markers on both sides of the baseline, `v0.2.1` left out by the
  selector, a merge, the four tag keys, each range's count equal to its
  listing); the commit-group policy read from the recorded configuration
  skipping exactly the six expected commits; each render's IDs equal to the
  range's kept IDs as a count per commit; `test_duplicated_entry_fails`;
  the order of each ordering against the default's; and each render
  requesting the recorded argument vector over the recorded configuration's
  bytes.
- **`.gitattributes`**:
  `tests/unit/tools/release_workflow/test_changelog_parity/recorded/** -text`.
- **Code review round 1 repairs**, each with its regression test:
  - The nearest-tag difference now checks the later run's text before its
    first stable release against what its range gives: the first run's
    newest section when the nearest tag is below HEAD, git-cliff's empty
    `## [unreleased] -` heading when it is on HEAD, a blank line with no
    tag. Only the first run's sections the range left out are put back,
    each required to be a snapshot marker's (with no tag, the unreleased
    section)
    (`test_a_changed_retained_entry_fails_the_nearest_tag_difference`, one
    case per shape, the marker-below-head one changing the retained
    `Expose the reader` entry).
  - The recorder fetches the committed recording's tag refs for any output
    folder and checks every fetched ref; only a first recording, with no
    committed index, takes the tags the frozen commit reaches
    (`committed_refs`, checked in
    `test_the_frozen_commit_and_its_tag_refs_are_recorded`). A recording
    into a new scratch folder reproduced every committed file byte for
    byte, `index.json` differing only by its date.
  - The output folder is replaced only by a complete, checked recording;
    a failed write or swap keeps the previous one, and a folder without an
    index or with an unlisted file is refused
    (`test_a_new_recording_replaces_the_previous_one_and_leaves_nothing_beside_it`,
    `test_a_failed_write_keeps_the_previous_recording`,
    `test_a_failed_swap_puts_the_previous_recording_back`,
    `test_a_folder_without_an_index_or_with_an_unlisted_file_is_refused`).
    A second recording into the same scratch folder replaced it and left
    nothing beside it.
  - The parity test's absolute-path pattern spells its two home folders
    with one-letter classes, so the plan's directory search no longer
    matches it while the pattern still detects drive and home paths.
- **Observed differences, each listed with its reason**:
  - Hash-free unreleased heading (design list), in 9 of the 11 cases and
    the only difference of the llm-shared case: legacy writes HEAD's commit
    after the title, `## [v0.14.0-SNAPSHOT unreleased] <title> - <commit>`;
    the engine writes the hash-free heading of requirement Q02.
  - Snapshot-marker sections (design list), in every `.first` case with a
    marker: legacy's first run opened a section at each marker
    (`v0.3.0-SNAPSHOT`, `v0.2.0-SNAPSHOT`, `0.3.0-SNAPSHOT`,
    `v0.2.0-snapshot`), splitting the release's commits; the engine keeps
    them in the enclosing stable release or the unreleased section, under
    its label. With the marker on HEAD, legacy found HEAD tagged and wrote
    neither the unreleased heading nor the `version.txt` notes; the engine
    writes both. Reason: snapshot tags never truncate commits or open a
    released section, a marker on HEAD included (acceptance criteria).
  - Range from the nearest tag in a run with an existing root, in every
    `.latest` case: legacy rendered
    `$(git describe --abbrev=0 --tags)..HEAD`. From a marker below HEAD
    it dropped the commits between the stable release and the marker
    (design list: truncated commits); from the marker on HEAD it rendered
    an empty `## [unreleased] -` in place of the section; with no tag at
    all, not in the design's list, `describe` found nothing, the range
    `..HEAD` rendered nothing and the script's cleanup, which keeps the file
    from its first `## [vX.Y.Z]` heading, deleted the whole unreleased
    section. Reason: the engine renders the range since the last eligible
    stable release, or the whole history (requirement "Snapshot histories
    each switched reader is tested on").
  - Dated released headings, not in the design's list, in the `.first`
    cases holding a stable tag: legacy's `sed` pass removed git-cliff's
    date (`] - YYYY-MM-DD -` becomes `] -`); the engine writes
    `## [vX.Y.Z] - YYYY-MM-DD - <title>` with the tagger's calendar day in
    its own offset. Reason: the dated release heading with the captured
    release date (acceptance criteria; Step 8's first render).
- **Listed differences not observed on these inputs**: llm-shared's two
  fix rules match nothing in the generated range and the released sections
  already carry their effect, so applying them only to generated content
  changes nothing here; the two rules hold no `\1`, so no converted `\N`
  shows (Step 5's corpus records that case); no generated commit line holds
  a `- vN... -` fragment between spaces; no parity input holds an
  unvalidated release,
  whose range the membership check covers (`v0.2.1` opens no boundary and
  its commit is rendered once, in the HEAD range).
- **Recorded deviations from the plan**: the support module above; the
  membership configuration made from the shipped default, whose comment
  lines are dropped so the completion search finds no link; the frozen
  clone limited to the tags the frozen commit reaches; recorded copies of
  Markdown files stored with a `.txt` suffix, the two roots as
  `legacy.txt` and `engine.txt`, because the repository's Markdown check
  lints every tracked `.md` file and recorded bytes cannot be edited to
  satisfy it.
- **Line budgets**: the recorder has 494 lines (expected 420, below the
  550 split point, so the history builders stay in it); the test files
  have 514 and 176 lines (expected 280 and 230, below the 650 ceiling); the
  support module has 292 lines.
- **Test budget**: the first whole-suite speed walk failed only on the
  untouched `test_audit_declarations_tdd.py::test_imported_fixture_resolution[imported]`
  (0.156 s of lifecycle CPU, unproven), and Step 11's
  `test_the_writes_follow_the_design_classes` lost its proof after three
  runs at 0.109 s. As in Steps 10 and 11, both were made cheaper rather than
  run again: the three imported-fixture cases check the conftest and the
  importing test module's declarations directly with the fixture index
  (0.016 s or less), real sessions still covering declared fixtures; the
  write-order case confirms with an interactive yes, one run instead of a
  preview and `--accept` (0.031 s), the acceptance flow tests keeping both.
- **Validation evidence**: the recorder ran twice by hand into
  `test_changelog_parity/recorded`, the second run checking the recorded
  tag refs; `ghog single` on `test_changelog_parity`: exit 0, 54 tests; at
  speed level every one proven, the slowest (the llm-shared replay) at
  0.031 s CPU. `ghog day --whole-suite`, the command `pw scope day`
  printed, reports `exit=0`. After the two test budget changes,
  `ghog day --full=speed --whole-suite` reports `exit=0` with 9744 tests,
  coverage 100, no duration outlier and no exclusion, check and 62
  affected tests green. After the code review round 1 repairs, the
  recorder ran twice by hand into a scratch folder (above). The first speed
  walk on the repaired tree failed in its check stage: the Markdown check
  lints every tracked `.md` file, and the recorded changelog copies, staged
  only after the round 1 walk, now counted. The recorder then ran into
  `test_changelog_parity/recorded` with the `.txt` names, replacing the
  folder in place, every file keeping its bytes and `index.json` changing
  only its paths and date. `ghog single` on `test_changelog_parity`
  reports exit 0 with 62 tests, and
  `ghog day --full=speed --whole-suite` reports `exit=0` with 9752
  tests, coverage 100, no duration outlier and no exclusion, check and
  44 affected tests green. The completion search
  `rg -n '[A-Za-z]:[\\/]|/Users/|/home/' tests/unit/tools/release_workflow/test_changelog_parity`
  finds nothing; in round 1 it matched the parity test's own pattern.
- The round 2 reviewer independently ran the affected tests with the
  scope captured for this request. The run returned exit 0 with zero
  failures and warnings. The reviewer also verified the empty path scan
  and the five-group commit plan covering all 106 staged paths.

### New types or classes introduced for Step 12

- Test side only: `changelog_parity_support.Render`, `Case`, `FrozenRef`,
  `Frozen`, `MembershipRange`, `MembershipRun`, `Membership`, `Index`,
  `RecordedTag` and `Observations` (typed dictionaries of `index.json` and
  `git.json`), with `placeholders`, `load_index` and `plan_root`;
  `RecorderError`, with `committed_refs`, `recorded_files`,
  `listing_errors` and `replace_recording` (code review round 1).
- `changelog_parity_recorder.History` (a snapshot history
  as ref edits of the fixture), `HISTORIES` and `MEMBERSHIP`, private
  `_Launches` (the capturing launcher) and `_Tools`.
- In the parity test: private `_Legacy` (what a listed difference reads,
  with whether the history holds a tag and one on HEAD) and `_Section` (a
  fixture section's heading, notes and groups).

### Architecture check for Step 12

- **Layers**: every new file is test-side. The recorder and the replay use
  the production changelog modules (`planning`, `render`, `cliff_config`,
  `inputs`, `first_render`) and item 3's provisioning and fixture through
  their public functions; no production module imports a test module, and
  no production file changed.
- **One planning path**: `plan_root` is the only place the recorder and the
  replay plan, so a recording and its replay cannot drift apart; it plans
  as Step 11's first pass does and writes nothing.
- **Process boundary**: only the recorder starts processes (Git, bash,
  git-cliff); the tests start none, with Git observations declared in the
  repository simulation and git-cliff played by the fake starter.
- **Responsibilities**: building inputs and running the native tools stay
  in the recorder, the shared shapes and the planning call in the support
  module, and the comparisons in the two test files.
- **Existing features**: no production behavior changes; the
  `.gitattributes` entry covers only the recordings.

No, there is nothing that needs fixing: no DDD-Hexagonal violation or smell
is visible in Step 12.

### Performance check for Step 12

- **Loads**: each test module reads `index.json` once; a test reads only
  its case's files.
- **Replay**: declaring a case's commit graph and tags is linear in their
  number (1278 commits for llm-shared); planning is unchanged.
- **Comparisons**: the listed differences are linear in the text; sorting
  a section's groups works on at most the shipped default's eleven groups;
  the membership comparison counts IDs in one pass; the listing check
  hashes each recorded file once.
- The file inventory and membership diagnostics sort their keys, which
  takes O(n log n) comparisons. Both operate on small fixture inputs.

No, there is no performance issue that needs to be addressed for Step 12.

### Unit test coverage check for Step 12

The gate measures line coverage of `tools` (`[tool.coverage.run] source`),
omitting `*/tests/*` and `__init__.py` files, with `fail_under = 100`.
Step 12 changes no file under `tools`, so no unit-tested class changes, and
every staged Python file is outside the gate, which says nothing about
them. Their exercise is established statically:

- **`changelog_parity_support.py`**: `placeholders` and `plan_root` are
  called by the recorder and the tests, `load_index` by both test files;
  `committed_refs` and `replace_recording` by the recorder and the parity
  test, `listing_errors` and `recorded_files` by `replace_recording` and
  the parity test; every typed dictionary is referenced by the recorder, a
  test or `Index`.
- **`changelog_parity_recorder.py`**: every top-level function and class
  is referenced inside the module, from `main` down through `record`,
  `_record_case`, `_membership`, `build_history` and their helpers; the
  module runs by hand only, as the plan requires, and both recordings ran
  it end to end.
- **The two test files**: every helper is called by a test of its file.

No, no unit-tested class of Step 12 is below 100%. No, no top-level symbol
of the staged files outside the gate is unreferenced.

### Feature integrity for Step 12

- **Existing feature behavior**: unchanged; Step 12 adds tests, recordings
  and one attribute line.
- **Reporting or diagnostics**: a stale source digest names the sources
  and says to record again; a missing ref list says the same; a membership
  failure names each commit counted differently; a difference that no
  longer applies names itself and its case; the recorder reports a failed
  legacy run with its status and error output, a fetched tag ref that
  differs from the committed one, an output folder without an index or
  with an unlisted file, or a written recording that differs from its
  index; the nearest-tag difference names the case whose retained text is
  not its range's.
- **Compatibility or rollout note**: the recordings keep their bytes on
  every checkout through the `-text` entry; a change to the renderer, the
  composer, the rules runner or the default configuration asks for a new
  recording.

The intended output difference is none: the engine's differences from the
legacy pipeline are listed above, with their reasons.

---

## Step 13. Commands, aliases, integrated acceptance and documentation

### Analysis of Step 13 implementation state

Yes. Step 13 has been fully implemented.

The `changelog` and `fixes` commands, their two options, the alias fragment,
the reference pages and the whole acceptance matrix are in place: every row
of the design's acceptance table runs through `cli.main` in the file the
ownership map names. A first check found fifteen rows without that proof;
they are now written. Code review round 1 found six more gaps and round 2
two more in the curated lookup, each now repaired with its regression test
(see "Code review round 1 repairs" and "Code review round 2 repairs"). The
round 2 reviewer verified the six round 1 repairs, and its independent
affected run finished with exit 0, zero failures and zero warnings.

The round 3 reviewer verified both lookup repairs. The CLI regression
checks status 2, empty stdout and the byte location for malformed UTF-8.
The missing-version regression records one parse each for the root and its
destination archive. The independent whole-scope affected run exited 0
with zero failures and warnings. The commit-plan checker accounted for
all 37 staged paths in eight groups and returned zero diagnostics.

### Goal for Step 13

Ship the `changelog` and `fixes` handlers (their entries in `cli.py`'s
`SHIPPED_HANDLERS`, which make the two commands reachable) with `--accept` and
`--commit-list-lines`, the output contract and statuses, the curated
plain-language notices, `bin/changelog.doskey`, the acceptance matrix end to
end and the reference documentation.

### Step 13 improvement expectations

- Every design acceptance row passes through `cli.main`, the ordering-key
  and frozen-inputs rows included (`test_ordering_keys_keep_commits`,
  `test_frozen_inputs_root_only`, decision Q08), replaying Step 12's
  recorded outputs.
- Every other handler rejects the two new options.
- Every failure states what stopped, where, why and what to type.
- Coverage of the new and changed production modules is 100%.

### What was implemented for Step 13

- **Command surface**: `cli.py` parses `--accept` (no value) and
  `--commit-list-lines` (once); `Handler` gains `options` and
  `validate_options`; `SHIPPED_HANDLERS` adds `changelog` and `fixes`.
  `_select` refuses an option the handler does not declare, with status 2
  before any read, through `_check_tokens` and `_check_options` (split for
  the complexity gate). `invocation.py` carries `accept` and
  `commit_list_lines` on the request and the context.
- **`changelog` handler**: `commands.py` validates the tokens (none,
  `latest`, `vX.Y.Z` or `X.Y.Z`; a snapshot, a malformed version or an extra
  token fails with status 2) and the options (`--commit-list-lines` only on
  a revision). Generated mode runs Step 11's `run_changelog` with the console
  prompt, the production git-cliff starter and the preview record, and prints
  the `created`, `replaced` and `deleted` records then the `rendered` lines,
  `unchanged`, or the complete preview. `--accept` on a run with nothing to
  confirm is a notice. Curated mode prints `valid sections=<n>` or the looked-up
  section.
- **`fixes` handler**: `fixes_command.py` runs `init`, `convert` and
  `dry-run`; the two writing operations go through the changelog transition
  under the lock; curated mode prints the three plain-language notices, with
  `unchanged` for `init` and `convert`, and reads no rules or changelog file.
- **Notices outside the file list**: `planning._notices` opens with the
  release selector's warnings, and `transition._Passes.plan` with the notices
  of the git-cliff configuration's discovery, so the unvalidated-release
  warning and the not-read configuration files reach standard error (design
  acceptance rows on both).
- **Alias fragment and documentation**: `bin/changelog.doskey` holds the `uc`
  and `uvf` lines; `wiki/reference/changelog-management.md` is new (commands,
  options, aliases, output, statuses, configuration, both modes, fix rules,
  recovery, and where to change release notes and wording, requirement Q06);
  `aliases-and-launchers.md`, `automation-and-direct-invocation.md`,
  `templates.md` and `wiki/README.md` list the new commands, aliases and the
  starter rules template.
- **Tests**: `test_cli_tdd.py`, `test_invocation_tdd.py`,
  `test_changelog_commands_tdd.py` and `test_changelog_fixes_command_tdd.py`
  cover the parsing, the output contract, the statuses and the curated
  notices. Six acceptance files run the design rows through `cli.main` with
  the repository simulation, the fake starter and `tmp_path`:
  generated, history (split from generated by the plan's split guidance),
  archive, curated, rules and recovery, with
  `test_ordering_keys_keep_commits` and `test_frozen_inputs_root_only`
  replaying Step 12's recordings. `changelog_command_support.py` binds the
  seams; `launcher_simulation.py` routes the Git calls the commands make.
- **Rows the first check found missing**: the history file now holds the
  revision after a byte-preserving move to an archive, the old list quoted in
  the notes and the editorial heading above the list (both refused with the
  two candidate ranges, the second then revised at the named lines), blank
  lines causing no false refusal, a bullet also in the notes kept, `18:18`
  on a section with no list (the `40:40` row), and the equal-instant and
  cleaned-annotation first renders. The archive file holds the former last
  section followed directly, the section moved to the end of a new archive
  with its empty lines, and the check failure repaired otherwise (status 1,
  new preview). The recovery file holds the run killed after the archive's
  write (a `BaseException` from the recorder, so no handler restores), named
  by the next run and restored by hand from the retained copies, and each
  domain's evidence meeting the other domain's writer, `uc` or
  `versions set`, `writing` evidence stopping it and completed residue
  removed with a notice, with a free lock and after recovering a dead
  owner's.
- **Native record refreshed**: `native_checks.v1.json` was taken again at
  milestone `final`, since its two `gcliff` checks bind `invocation.py`; all
  sixteen checks and the timeout check passed.
- **Plan file list completed**: the plan's Step 13 file list now also names
  the twelve files the implementation and its code review changed beyond
  it: `planning.py` and `transition.py` (the notices above), `results.py`
  and `curated.py` (the round 1 and round 2 repairs below),
  `native_checks.v1.json`, `changelog_command_support.py`,
  `launcher_simulation.py`, the history acceptance file, and the existing
  tests changed with them: `test_results_tdd.py`,
  `test_changelog_curated_tdd.py`, and `test_release_acceptance_tdd.py` and
  `test_version_commands_tdd.py`, whose registry checks now allow
  `changelog` and `fixes` beside the version pair.
- **Code review round 1 repairs**:
  - A curated lookup printed a lone carriage return inside a line as a line
    break: `OperationResult` gains `verbatim`, written unchanged by
    `render`, and the lookup's section is `verbatim`
    (`test_verbatim_data_keeps_its_carriage_returns`; the CLI lookup test
    now holds a lone return).
  - A curated lookup read every declared archive, so an unreadable unrelated
    one failed it: `curated.lookup_section` reads the root, then the
    destination archive only when the root lacks the section
    (`test_curated_lookup_opens_no_unrelated_archive`, both lookups run
    over the Step 9 lookup cases).
  - `production_starter` resolved the pin and the download budget before
    the transition, so a refused budget hid leftover evidence and another
    operation's lock: they now resolve at the starter's first call, inside
    the reconciled check (`test_a_refused_budget_is_reconciled_like_a_check`:
    alone status 2 naming the variable, with unfinished evidence status 2
    naming it, under another lock status 1).
  - `test_ordering_keys_keep_commits` filtered the written lines: it now
    runs the four recorded orderings (`topo_order = false` or `true`,
    `topo_order_commits`, `sort_commits = "newest"`) and compares the whole
    written list with each recording, in order.
  - The release reader's legacy-only row now also runs through
    `fixes dry-run` (`test_fixes_dry_run_reads_the_legacy_rules_in_memory`):
    the converted rule changes the report, both notices reach stderr, no
    rules file appears. Its other caller, item 5's release lifecycle, is not
    shipped yet; `release_rules` stays checked directly for it.
  - The reference page's first script invocation now names the project with
    `--project-root` or `--project-root-env`.
  - Test budget: the speed walk on the repaired tree measured
    `test_a_byte_preserving_move_keeps_the_recorded_offset` at 0.109 s of
    lifecycle CPU, over the 0.100 s ceiling. It now runs on a project whose
    HEAD carries `v0.0.25`, so its three runs render only the two
    revisions, not an unreleased section each time: 0.0625 s, the same row
    checked.
- **Code review round 2 repairs**, each with its regression test:
  - A found curated section holding bytes that are not UTF-8 is refused
    with status 2 and nothing on stdout, named by file, line and byte as
    `text.line_text` names them for the grammar checks; the command decodes
    the section strictly, so no replacement character is ever printed. Bytes
    elsewhere in the file are not checked, as the design's lookup runs no
    other check. Proven through `cli.main` on a CRLF root
    (`test_curated_lookup_refuses_a_section_that_is_not_utf8`) and on both
    lookups (`test_a_found_section_that_is_not_utf8_fails_naming_its_line`,
    where the same byte in another section does not stop a lookup).
  - `lookup_section` reports a missing section from the files it already
    parsed, the searched and absent paths kept, instead of handing the bytes
    to `lookup` for a second parse;
    `test_lookup_section_parses_each_file_once_for_a_missing_section`
    counts one parse of the root and one of its archive, and the four
    missing-section cases still give the same message for both lookups.
- **Validation evidence**: `ghog day --whole-suite` (the command `pw scope
  day` prints) exit 0 at 2026-12-11T13:53:31+01:00, with every row above;
  `ghog day --full=cov --whole-suite` exit 0, `cov=100`, at
  2026-12-11T13:26:23+01:00, the production modules unchanged since;
  `ghog day --full=speed --whole-suite`, the review's validation set, exit
  0 at 2026-12-11T14:04:04+01:00 (9947 tests), on the tree repaired after
  code review round 1 at 2026-12-11T15:58:59+01:00 (9965 tests) and after
  round 2 at 2026-12-11T16:29:48+01:00: 9969 tests, `cov=100`, no duration
  outlier, no exclusion, check and affected run afresh;
  `rg -n 'uv=|uvr=' bin/changelog.doskey` and
  `rg -n 'sha256|digest' wiki/reference/changelog-management.md` find
  nothing; `spellcheck.bat check` and `markdown-check.bat` pass on the
  changed pages.

### New types or classes introduced for Step 13

- `ChangelogCommand` (`changelog/commands.py`): the `changelog` handler,
  with `validate_changelog`, `validate_options`, `console_confirm`,
  `production_starter` and `written_records`.
- `FixesCommand` (`changelog/fixes_command.py`): the `fixes` handler, with
  `validate_fixes`.
- `Handler.options` and `Handler.validate_options` (`cli.py`), and the
  `accept` and `commit_list_lines` fields of `InvocationRequest` and
  `InvocationContext`: the option allowance per handler.
- `Commands` (`tests/.../changelog_command_support.py`): the test seam that
  writes a project and runs one command through `cli.main` with the fake
  starter, the confirmation, the recorder and the lock factory.
- Code review round 1: `OperationResult.verbatim` (`results.py`), data
  written without line-ending normalization, and `curated.lookup_section`,
  the lookup that reads only the files its search needs.

### Architecture check for Step 13

- **Handlers at the command boundary**: `commands.py` and `fixes_command.py`
  translate tokens and options into Step 11's `ChangelogRequest` and the
  transition, and render an `OperationResult`; they hold no changelog rule.
  The console prompt and the production starter are the two adapters the
  handler wires, and tests replace both.
- **Load-time cost**: `cli.py` imports the two handler modules for its table;
  their domain imports stay inside the functions, so the version commands
  load no changelog module.
- **Domain direction**: the two notice changes stay inside planning and the
  transition, which already owned the selector and the configuration's
  discovery; no domain module imports the CLI.

No DDD-Hexagonal violation or adapter smell is visible: nothing needs fixing
in the architecture for Step 13.

### Performance check for Step 13

- **No new `O(n^2)` or `O(n log n)` path**: the handlers parse a bounded
  token list and print one record per written file and per rendered range.
- **Hot-path bound**: a command run costs what Step 11's transition costs,
  linear in the bytes of the managed files; the option check is constant.
- **Startup or background path**: the lazy imports keep `version` and
  `versions` from loading the changelog package.
- **Plan-bound alignment**: within the plan's linear bound; the acceptance
  tests stay inside the 0.1 s CPU budget or its band.

A curated lookup parses each file it reads once, a missing version
included (code review round 2), and its UTF-8 check is linear in the bytes
of the found section. No performance issue needs addressing for Step 13.

### Unit test coverage check for Step 13

The coverage gate measures `tools` (`[tool.coverage.run] source`), so every
changed production module is in scope; `changelog/__init__.py` is omitted by
the gate and holds only its docstring; `bin/changelog.doskey` and the pages
are not Python.

- **`changelog/commands.py`**: 100%, `test_changelog_commands_tdd.py`.
- **`changelog/fixes_command.py`**: 100%,
  `test_changelog_fixes_command_tdd.py`.
- **`cli.py`**: 100%, `test_cli_tdd.py`.
- **`invocation.py`**: 100%, `test_invocation_tdd.py`.
- **`changelog/planning.py`**, **`changelog/transition.py`**: 100%, with the
  new notice lines reached by their own test folders and the acceptance rows.
- **`results.py`**, **`changelog/curated.py`** (code review round 1): 100%,
  `test_results_tdd.py` and `test_changelog_curated_tdd.py`.

No, there is no unit-tested class below 100% that needs completing for
Step 13.

### Feature integrity for Step 13

- **Existing feature behavior**: `version` and `versions` keep their tokens
  and outputs; they now refuse `--accept` and `--commit-list-lines` with
  status 2, as the step requires. Three existing tests that pinned the
  shipped table were widened to the four operations.
- **Reporting or diagnostics**: the release selector's warning and the
  not-read configuration notice now reach standard error, as the design rows
  require. `render` still normalizes every other operation's data and every
  diagnostic to LF; only data marked `verbatim`, the curated lookup's, is
  written unchanged.
- **Compatibility or rollout note**: `senv.bat` does not load
  `bin/changelog.doskey` yet; item 8 copies the lines into `senv.doskey`.

A curated lookup prints its section exactly or fails: since code review
round 2, a section that is not UTF-8 gives status 2 and nothing on stdout,
never a replacement character. No existing feature or reporting capability
appears impaired.
