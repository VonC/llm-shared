# v0.14.0 changelog-management implementation plan -- generated and curated changelogs

Add the changelog domain to the release engine: a byte-preserving document
model, git-cliff renders over item 2's selector ranges, declarative fix rules,
archive placement with provable ownership, curated validation and one locked,
restorable changelog transition that item 5 reuses, each delivered behind
tests that start no process.

- **Foundation extensions**: tagger dates and path status in Git observations,
  the release history and version reservation in the selector, the changelog
  domain of `.release.ini`, a fresh domain read, a yes or no prompt, and the
  shared managed-file transition with creation, deletion and both evidence
  prefixes.
- **Changelog content**: the document model, the version classification, the
  fix rules and their Perl conversion, the git-cliff configuration check, the
  renderer and the section composer.
- **Placement and writes**: placement, provenance and repartition, the first
  render and the explicit revision, curated validation, the planned and
  confirmed transition, the parity recordings, then the `changelog` and
  `fixes` commands (the first word typed after the engine's launcher, see
  "Handler table") with the `uc` and `uvf` aliases.

> Markdown lint note: never leave a space immediately inside an inline code span
> (MD038); when a snippet starts or ends with a space, write that space as the
> literal token `[space]`, as in `` `[space]${x}` ``. End any line that would be
> only italic text with a period after the closing `_` (MD036).

## Plan goal for v0.14.0 changelog-management

Implement the approved [design](design.v0.14.0.changelog-management.md) and
[requirement](feature-request.v0.14.0.changelog-management.md), beside the
[focused draft](draft.v0.14.0.changelog-management.md). This is item 4 of the
[sibling release tooling umbrella](draft.v0.14.0.sibling_release_tooling.md);
it builds on [the item 1 plan](plan.v0.14.0.release-project-root.md),
[the item 2 plan](plan.v0.14.0.version-sources.md) and
[the item 3 plan](plan.v0.14.0.git-cliff-provisioning.md).

- **Step 1 goal**: the foundation observations and settings: tagger dates and
  path status in `git.py`, the release history and the version reservation in
  `tags.py`, the changelog domain and its cross-section validation, a fresh
  read of one domain, the interactive confirmation and the `changelog`
  provisioning caller.
- **Step 2 goal**: the shared managed-file transition, extracted from the
  version transition and extended with creation and deletion, with the
  evidence check over both prefixes (design Q23, Q31).
- **Step 3 goal**: the changelog document model: lines and line endings,
  fenced blocks, generated and curated headings, preambles and sections as
  byte spans.
- **Step 4 goal**: the classification of the `version.txt` version and the
  agreement of releases and sections.
- **Step 5 goal**: the fix rules: the TOML format on bytes, the built-ins, the
  legacy parser and Perl subset converter, the transition reader, the starter
  template and the recorded Perl differential corpus.
- **Step 6 goal**: the git-cliff configuration check with its closed key set,
  the validated private copy, the renderer with its render cache, the section
  composer and the default `cliff.toml`.
- **Step 7 goal**: placement across the root and archives, the provenance
  record, ownership evidence for obsolete archives, repartition detection and
  the completeness and order checks.
- **Step 8 goal**: the first render of missing history and the explicit
  revision of a released section.
- **Step 9 goal**: curated validation, curated archive links and the
  read-only lookup.
- **Step 10 goal**: the planned changelog transition: plan digest, preview and
  its private record, the brief lock reconciliation, the locked replan with
  render reuse, the ordered writes, and item 5's entry points.
- **Step 11 goal**: the parity recorder and its recorded expected files, the
  membership check of the full argument vector, and the parity tests.
- **Step 12 goal**: the `changelog` and `fixes` commands with `--accept` and
  `--commit-list-lines`, the `uc` and `uvf` alias fragment, the integrated
  acceptance matrix and the reference documentation.

No Step 0 is planned; see
[Performance-gate assessment for v0.14.0 changelog-management](#performance-gate-assessment-for-v0140-changelog-management).

---

## Scope anchors for v0.14.0 changelog-management plan

This plan implements the design's five outcomes:

1. `changelog` renders a generated changelog set or validates a curated one,
   through item 1's dispatcher, with the `uc` and `uvf` aliases.
2. Generated text comes from git-cliff runs whose ranges are item 2's
   selector ranges, so snapshot markers and unvalidated engine releases never
   open a section or lose a commit.
3. Released sections are authoritative: ordinary runs keep them byte for
   byte, archive moves carry them whole and provably, and only an explicit
   revision changes one.
4. `fixes` replaces the Perl fix step with declarative rules matched exactly
   as Perl matched them, and converts the legacy `.changelog.fixes`.
5. Every write is one planned, locked and restorable changelog transition,
   reused by item 5 inside its release transaction.

The following are explicitly **in scope** for this plan:

- Every row of the design's "Foundation changes required by changelog
  management" table, with its test updates.
- The `tools/release_workflow/changelog/` package, its default `cliff.toml`,
  the closed git-cliff key set beside item 3's manifest, and the starter
  `templates/changelog-fixes.template.toml`.
- The tracked provenance record `docs/CHANGELOG.provenance.json` as a format
  and its upkeep in every changelog write (llm-shared's own record is written
  by item 8, when it declares its archives).
- The in-process entry points item 5 calls: planning with a captured release
  date, apply under a held lock with a restore handle, curated release
  validation and the rules transition reader.
- The parity recorder, its recorded expected files and the Perl differential
  corpus, run by hand outside pytest.
- `bin/changelog.doskey` and the reference documentation of the commands,
  statuses, configuration and rules.

The following are explicitly **deferred** beyond this item:

- Release commits, tags, the tag annotation format with `--cleanup=verbatim`,
  the transaction record and its recovery, and calling the entry points from
  release `pre` (item 5).
- Archive range proposals and `.release.ini` writes during setup, and the
  aliases for consumers that do not load llm-shared's alias file (item 6).
- `/prepare-release` Steps 10, 11 and 13 with their menus, staging and
  `prepare_release_notes` (item 7).
- llm-shared's own archive ranges and rule conversion, the `senv.doskey`
  lines, removing `filter.changelog`, removing `update-changelog.sh` and the
  complete-pipeline rehearsals (item 8).
- Creating a missing historical section in an existing root, a general
  broken-link audit, fix rules on curated files, and a recovery command for
  interrupted evidence.

---

## Complexity Bound Clarification for v0.14.0

The scaling target for all v0.14.0 changelog-management code paths is:

- **O(1) amortized per line or per section**: each line is classified once
  (fence state, heading form, link candidate); each section is looked up by
  its version key in a dictionary; each destination is found by a lookup over
  the declared ranges, a handful per project; each render is looked up in the
  render cache by its inputs.
- **O(n) total per phase**: parsing is linear in the bytes of the root and
  the archives; the assembled-set checks are linear in sections; each fix
  rule is one linear `re.sub` over a generated section; the plan digest is
  linear in the write set. The release history is the one phase that is not
  linear; its bound follows.
- **Release history, O((R + 1) x (V + E + T)) (pending Q13)**: with R the
  eligible releases, V the commits HEAD reaches, E their parent edges and T
  the tag records. Reading the inputs is linear: three Git calls, the graph
  parsed once in O(V + E). Then `select_range` runs R + 1 times over the
  in-memory adapter, once per release and once for HEAD. Each run makes at
  most three graph traversals of O(V + E) each (commits reachable from the
  target, from the baseline, and the strict ancestors of all candidates for
  the independence check, one traversal for any number of candidates), and
  at most two scans of the T records (reachable tags, tags between baseline
  and target), so O(V + E + T) per run. No traversal result is cached across
  runs, so memory stays O(V + E + T). For llm-shared today: R + 1 <= 15,
  V = 1,415, E = 1,444 (30 merges), T = 14.

The only sorts are the newest-first order of sections inside one file, the
byte order of the write set and of the provenance entries, and the order of
declared ranges, each bounded by the number of releases or archives. The
revision's candidate search scans one section once per recorded list length.
No v0.14.0 code path may introduce a pairwise comparison of all sections, all
tags or all rules. The release history's R + 1 scans of the tag records are
the single stated exception, bounded above; they reuse `select_range` rather
than compare tags with each other. Any new path that breaks this bound must
be called out as a defect before merge.

---

## File-based IO cost clarification for v0.14.0 changelog-management

| Path | Reads | Writes | Process starts |
| --- | --- | --- | --- |
| Curated `changelog` and lookup | `version.txt`, the root and each existing declared archive, once each | none; no artifact home, no lock | Git calls of the release history only (a fixed number) |
| Generated `changelog`, first pass | `version.txt`, `changelog-header.md`, the root, declared archives, one listing of `docs/`, candidate archives, the provenance record, the rules file or `.changelog.fixes`, the chosen `cliff.toml`, once each | none, except the private preview record under a brief lock | the fixed Git calls of the history, one status call when a candidate archive exists, one provisioning with its version check, one git-cliff run per section created or rebuilt |
| Generated `changelog`, locked pass | the same inputs again, once each, as the design requires | evidence copies and manifest, then one atomic write or delete per file in the fixed class order, then the read-back | the same Git calls; git-cliff only for a render whose inputs changed |
| `fixes init`, `fixes convert` | the rules files and `.release.ini` | the new rules file through the transition | none |
| `fixes dry-run` | the rules file, the root and each existing declared archive | none | none |
| Curated `fixes` operations | `.release.ini` only | none | none |

- No directory tree is walked: candidate archives come from one listing of
  `docs/`, leftover evidence from one listing of the artifact home.
- git-cliff output stays in memory; the only temporary file is the validated
  `cliff.toml` copy in a private directory outside the project, removed after
  each planning pass.
- Every project write goes through item 1's `managed_files` boundary (flushed
  same-parent temporary file, revalidation, atomic replacement); deletions go
  through the same containment check.
- Item 1's configuration loader still reads `.release.ini` once per
  invocation; the locked pass reads only the changelog domain again.

---

## Confirmed technical facts for v0.14.0 plan viability

Inspection baseline: 2026-12-02, branch `changelog-management` at `151d263e`,
before implementation. The effort documents share `docs/v0.14.0/`; the two
plans are written beside the design. Line counts are physical lines, the
repository big-file gate's metric.

**Files over the 650-line repository limit** (must be split by
responsibility):

- None among the files this plan edits.

**Files in the 550-through-650 risk band** (avoid growth where practical):

- `tests/unit/tools/release_workflow/version_support.py`: **552 lines** --
  not edited; changelog tests use their own `changelog_support.py`.

**Files below 550 and safe to extend** (current lines, expected additions):

- `tools/release_workflow/git.py`: 384 -- tagger date field and a path
  status observation, about +50.
- `tools/release_workflow/tags.py`: 342 -- release history and version
  reservation, about +130.
- `tools/release_workflow/schemas.py`: 245 -- registers the changelog domain,
  about +5.
- `tools/release_workflow/configuration.py`: 160 -- fresh read of one domain,
  about +35.
- `tools/release_workflow/inputs.py`: 69 -- yes or no confirmation, about +35.
- `tools/release_workflow/cli.py`: 176 -- two handlers (the `changelog` and
  `fixes` entries of the command table, see "Handler table" below) and two
  options, about +45.
- `tools/release_workflow/invocation.py`: 202 -- `accept` and
  `commit_list_lines` request fields, about +15.
- `tools/release_workflow/version_transition.py`: 390 -- becomes the version
  layer over the shared transition, about -170.
- `tools/release_workflow/version_evidence.py`: 357 -- keeps the version
  prefix and re-exports the shared evidence names, about -290.
- `tools/release_workflow/git_cliff/provisioning.py`: 349 -- docstring names
  the `changelog` caller, about +2.
- `tests/unit/tools/release_workflow/repository_simulation.py`: 279 -- tagger
  dates and path status, about +60.

**What does not exist yet (all new for v0.14.0)**:

- `tools/release_workflow/managed_evidence.py` and
  `tools/release_workflow/managed_transition.py`.
- `tools/release_workflow/git_cliff/config_keys.py`.
- `tools/release_workflow/changelog/` with `__init__.py`, `cliff.toml`,
  `settings.py`, `text.py`, `headings.py`, `document.py`,
  `classification.py`, `rules.py`, `legacy_rules.py`, `cliff_config.py`,
  `render.py`, `compose.py`, `placement.py`, `provenance.py`,
  `first_render.py`, `revision.py`, `curated.py`, `planning.py`,
  `preview_record.py`, `transition.py`, `commands.py` and
  `fixes_command.py`.
- `templates/changelog-fixes.template.toml`, `bin/changelog.doskey`,
  `wiki/reference/changelog-management.md`.
- Every `test_changelog_*` leaf, `test_managed_transition/`, and the helpers
  `changelog_support.py`, `changelog_cliff_fake.py`,
  `changelog_parity_recorder.py` and `changelog_perl_corpus.py`.

**Other confirmed technical facts that affect plan shape**:

- **Tag records**: `git.py:70` reads `refname`, object type and name, the
  peeled type and name, and `contents`, separated by NUL; adding
  `%(taggerdate:raw)` gives the epoch seconds and the `+HHMM` offset of an
  annotated tag and an empty field for a lightweight one.
- **Evidence names are public**: the version tests import only public names
  (`EvidenceManifest`, `EvidenceState`, `STANDALONE`, `allocate`,
  `evidence_files`, `find_evidence`, `write_evidence`, `remove_managed`,
  `set_versions`, `TransitionPorts`, `TransitionOutcome`, `TransitionError`,
  `LifecycleOwnership`), so moving the implementation behind re-exports
  keeps every version test unchanged.
- **Evidence manifest bytes**: a version manifest carries `version`, `owner`,
  `target`, `state`, `created` and `files` with `path`, `sha256`, `exists`
  and `copy`. The shared format adds an `action` member to a file entry only
  when it is `create` or `delete`, so a version manifest stays byte for byte
  what item 2 writes. A member is one `"name": value` pair of a JSON object,
  as `"path": "version.txt"` is in a file entry. The `action` member is the
  pair `"action": "create"` or `"action": "delete"`: it tells the read-back to
  require the planned bytes or the absence of the path, and the restoration
  to remove a created file or to write back the copy of a deleted one. An
  entry without it is a replaced file, as every entry item 2 writes. Step 2
  builds this format in `managed_evidence.py`.
- **Handler table**: `cli.py:55` holds `version` and `versions`; `_select`
  rejects tokens through each handler's validator before any read. The new
  options need a per-handler allowance so other handlers reject them. A
  handler is a `Handler` record (`cli.py:41-53`): `execute`, the function
  that runs the operation, `requires_input`, and `validate_arguments`, the
  check of its trailing tokens. `SHIPPED_HANDLERS` maps each command name to
  its handler, and `cli.main` runs only what that table lists, so code a step
  builds is reachable from the command line only once its handler is added.
  The last step adds `changelog` and `fixes`. The command name comes from
  `_parse` (`cli.py:93`): `bin/release_workflow.bat` and
  `bin/release_alias.bat` start `bootstrap.py`, which passes the typed words
  to `cli.main`; `_parse` takes the first as the command, the next ones as
  operation tokens and the `--` words as options. `_select` (`cli.py:124`)
  fails an unlisted command with status 2 before any read (today
  `Release operation 'changelog' is unavailable in this tooling checkout`).
  The last step's `bin/changelog.doskey` makes `uc` and `uvf` type
  `release_alias.bat changelog`.
- **Payload prompt**: `inputs.py` prompts only for a payload and honours
  `non_interactive`; a confirmation is a new function on the same console
  rule.
- **Provisioning caller**: `provision(..., caller=...)` takes a free caller
  kind written in the lock record (`engine`, `gcliff`, `harness` today); the
  changelog renderer passes `changelog`.
- **Default configuration**: `tools/dev_workflow/cliff.toml` (92 lines) and
  item 3's evidence copy `git_cliff/bundles/2.14.2/cliff.toml` hold the
  current policy; the engine default is a new file, the bundle copy stays
  untouched (its bytes are recorded in `bundle.json`).
- **Anchor reader**: `sources/anchor.py` `parse_document` gives the token, the
  title and the notes after the first line feed, unchanged; the composer
  reads them through it.
- **Fixture history**: `git_cliff/fixture_history.py` writes a fast-import
  stream with stable and `-SNAPSHOT` tags; the parity and membership
  recordings reuse it.
- **No legacy coverage**: no test covers `update-changelog.sh`; its parity
  output is recorded once by hand (Step 11).
- **Test group**: the requirement says `- Test group: whole suite`, so
  `pw scope day` prints `ghog day --whole-suite` today; resolve it again at
  execution time.

---

## Current test-tree validation snapshot for v0.14.0 changelog-management

Existing test packages that v0.14.0 changelog-management must not break:

- `tests/unit/tools/release_workflow/` (items 1 to 3). The Git, tags,
  schemas, configuration, inputs, CLI, invocation and provisioning leaves
  gain cases as listed per step; every version leaf runs unchanged through
  the re-exports, and `test_version_transition` gains one cross-domain file.
- `tests/acceptance/release_workflow/`: unchanged.
- `tests/unit/tools/test_instruction_structure/`: unchanged; `senv.doskey` is
  not edited.

New test leaf directories to create, one per production module with topic
files prefixed by the module name, directly in
`tests/unit/tools/release_workflow/` as item 3's plan decision Q11 set. Each
has an `__init__.py` holding a one-line docstring and `# eof`:

- `test_managed_transition/` (Step 2).
- `test_changelog_settings/` (Step 1).
- `test_changelog_text/`, `test_changelog_headings/`,
  `test_changelog_document/` (Step 3).
- `test_changelog_classification/` (Step 4).
- `test_changelog_rules/`, `test_changelog_legacy_rules/` (Step 5).
- `test_changelog_cliff_config/`, `test_changelog_render/`,
  `test_changelog_compose/` (Step 6).
- `test_changelog_placement/`, `test_changelog_provenance/` (Step 7).
- `test_changelog_first_render/`, `test_changelog_revision/` (Step 8).
- `test_changelog_curated/` (Step 9).
- `test_changelog_planning/`, `test_changelog_transition/` (Step 10).
- `test_changelog_parity/` (Step 11, with its `recorded/` data directory).
- `test_changelog_commands/`, `test_changelog_fixes_command/`,
  `test_changelog_acceptance/` (Step 12).

---

## Runtime file note for v0.14.0 changelog-management plan

- `<artifact home>/a.changelog-transition.<timestamp>-<pid>/`: evidence
  copies and `manifest.json`, removed after the completion boundary of a
  standalone run; ignored by the artifact home's `.gitignore`.
- `<artifact home>/a.changelog-preview.local.json`: the private preview
  record (plan digest and time); ignored bookkeeping, never a managed project
  file.
- A private temporary directory outside the project per planning pass,
  holding the validated `cliff.toml` copy, removed after the pass.
- `docs/CHANGELOG.provenance.json` and `docs/CHANGELOG.vA.B.C-vD.E.F.md` in a
  consuming project: tracked files the transition writes, never runtime
  residue.
- `tests/unit/tools/release_workflow/test_changelog_parity/recorded/` and
  `test_changelog_rules/perl_corpus.v1.json`: committed recordings with each
  file's SHA-256 and the recording date, no absolute path, user name or host
  name.

---

## Shared execution command checklist for all v0.14.0 changelog-management steps

Apply this checklist for every numbered step, filling in the step-specific
paths.

1. Start or resume the step journal with `pw step-journal <x>`; record the
   baseline line count of every file listed by the step, package initializers
   included.
2. Write the step's tests first and confirm through groundhog that they fail
   at the intended boundary; then implement that boundary.
3. Run the step's targeted tests through groundhog, with the named existing
   regressions.
4. Run the step's `rg` checks and read every match; a match is a lead, not
   automatically a fault.
5. Resolve and run the command printed by `pw scope day`; follow its printed
   repair and restart lines until it reports the requested objective
   (`exit=0`). Never freeze a selector.
6. When the step edits a file whose digest a committed recording holds (the
   Perl corpus, the parity recordings), rerun the matching recorder and commit
   the refreshed recording; its test refuses a stale digest.
7. Count lines after the edits and compare them with the step's line-budget
   checkpoint. A Python file above 650 lines stops the step until the split
   guidance is applied; an advisory estimate exceeded at or below 650 is
   recorded as variance, not missing work.
8. Record evidence and counts in the matching step of the
   [validation plan](plan.v0.14.0.changelog-management.validation.md), with
   repository-relative paths only, then follow the normal implementation-check,
   review and authorized commit workflow.

---

## Ready-to-run command templates for all v0.14.0 changelog-management steps

Follow [run-pw](../../instructions/run-pw.md),
[command execution](../../rules/run_commands.md) and
[groundhog](../../instructions/groundhog.md). Resolve `<LLM_SHARED_DIR>` from
the location of the canonical instruction; it is documentation notation, not
an environment variable.

- Line count before and after: `[System.IO.File]::ReadAllLines($path).Count`
  in PowerShell for these UTF-8 files, the gate's metric.
- Targeted tests: `& "<LLM_SHARED_DIR>\bin\ghog.bat" single <step test files>`
  (groundhog runs the tests; never a direct `pytest`).
- Grep checks: `rg -n '<step pattern>' tools/release_workflow tests/unit/tools/release_workflow bin templates`.
- Ready-to-run command and shared gate loop: run
  `& "<LLM_SHARED_DIR>\bin\prompt_workflow.bat" scope day` and execute the
  printed `ghog` command through the resolved `ghog.bat` launcher. Follow its
  repair and restart lines until `exit=0`. The default level runs `check.bat`
  plus affected tests and deliberately skips full.
- Final coverage proof (Step 12): `scope day --full=cov`, executed the same
  way.
- Perl differential corpus (Step 5, outside pytest, from the project root,
  Git for Windows' `perl` on `PATH`):
  `& .\venvs\<project venv>\Scripts\python.exe -m tests.unit.tools.release_workflow.changelog_perl_corpus --output tests\unit\tools\release_workflow\test_changelog_rules\perl_corpus.v1.json`.
- Parity recorder (Step 11, outside pytest, from the project root, Git for
  Windows' `bash` and `perl`, network allowed for the first git-cliff
  provisioning):
  `& .\venvs\<project venv>\Scripts\python.exe -m tests.unit.tools.release_workflow.changelog_parity_recorder --output tests\unit\tools\release_workflow\test_changelog_parity\recorded`.

No step schedules a direct `pytest` or `check.bat` call.

---

## Performance-gate assessment for v0.14.0 changelog-management

No Step 0 timeout gate or `xfail` is warranted. The design's cost promises are
counts, not durations: a fixed number of Git calls for the history, one
provisioning per git-cliff run, one render for an ordinary `uc`, none for a
rerun on a tagged HEAD, and no second render when the locked replan reuses
unchanged inputs. Each owning step asserts them by counting calls on the
repository simulation and on the fake git-cliff starter. Groundhog's lifecycle
gate (0.1-second CPU, one-second wall, setup and teardown included) applies to
every new test, with no duration exclusion; module-level fixtures share the
parsed llm-shared-sized changelog and the corpus.

---

## Shared test architecture for v0.14.0 changelog-management

- **Where these tests run**: every test here belongs to llm-shared's own
  development suite, run by groundhog while llm-shared is changed. No `uc`,
  release or consumer build runs it.
- **Process-free**: no test starts Git, git-cliff, bash or Perl. Git comes
  from `repository_simulation.py`, extended with tagger dates and path status;
  git-cliff comes from `changelog_cliff_fake.py`; files live in `tmp_path`.
- **Fakes and the starter**: a fake is a stand-in a test passes in place of a
  real component; it answers like the component without doing its work. The
  starter is the function `render.py` receives to get each git-cliff run: in
  production it provisions the pinned 2.14.2 through item 3 and returns one
  `GitCliffInvocation`, which starts the binary under `Policy.ENGINE`. The
  fake starter in `changelog_cliff_fake.py` takes its place in tests: it
  starts nothing, asserts the argument vector it receives and returns the
  test's chosen stdout, recorded by Step 11's recorder or written for the
  case, or plays a failure, a timeout or non-UTF-8 bytes. It keeps each test
  call under one second with no binary, network or real repository. Item 3's
  `git_cliff_children_fake.py` is a deeper fake: it keeps the real
  `GitCliffInvocation` and replaces only the child process under it.
- **Shared builders**, each created by the step that first needs it, all in
  `tests/unit/tools/release_workflow/`:
  - `changelog_support.py` (Step 3, extended in Steps 4, 7 and 10): file-set
    builders (root, archives, header, `version.txt`) with LF or CRLF,
    llm-shared-shaped sample sections, history builders with tagger dates and
    aliases, settings builders and a declared-input factory for planning;
  - `changelog_cliff_fake.py` (Step 6): a fake starter that records each
    provisioning, asserts the exact argument vector of each run, returns
    recorded or synthetic stdout per range and can fail, time out or return
    non-UTF-8 bytes at a chosen run.
- **Recorders outside pytest**: `changelog_perl_corpus.py` (Step 5) and
  `changelog_parity_recorder.py` (Step 11) run by hand with real Perl, bash,
  Git and git-cliff, as item 3's native check recorder does. Their committed
  outputs are read by tests that replay them; each recording holds the SHA-256
  of every source file it depends on, and its test refuses a stale digest.
- **One scenario per test**: each test declares its files, tags and settings
  and asserts one outcome.
- **Property tests**: used where the input domain is large and the function
  pure: line splitting and joining round trips, fence tracking, heading
  grammars, the plan digest listing, TOML writer round trips, the
  replacement grammar and span arrangement preserving every existing byte.

---

## Numbered steps for v0.14.0 changelog-management

### Step 1. Foundation observations, the changelog domain and the confirmation prompt

#### Step 1 -- analysis and intent for the foundation

Issues to address:

- Tag records carry no tagger date, which a first render needs for its
  heading date, and drop the tag object's own ID, which tells two refs to one
  annotation from two annotations; Git has no path status observation for
  candidate archives.
- The selector returns one range; the changelog needs every eligible release
  of the history with its range, and every stable tag naming a version with
  its state.
- The tag listings, one independence check and HEAD cannot decide every
  predecessor and count: a chain `v1`, `v2`, `v3` and two parallel releases
  `v1` and `v2` merged by `v3` give the same reachable tags and the same
  single independent tip, yet `select_range(target="v3")` accepts the chain
  and refuses the merge; untagged commits change counts without adding a
  tag.
- `.release.ini` refuses `[changelog]` and `[changelog-archive:...]` as
  unknown sections.
- The configuration is read once per invocation; the locked replan needs a
  fresh read of one domain.
- No yes or no prompt exists.

Fix intent:

- Add `TagRecord.tagger_date` and `TagRecord.tag_object`, both defaulted to
  `None` so every existing constructor call keeps its form (Q11), and
  `GitExecutionContext.path_status(paths)`, one status call whose explicit
  flags report every untracked and ignored candidate whatever the user's
  configuration.
- Add `GitExecutionContext.commit_graph(revision)`: one
  `git rev-list --parents <revision>` listing, the bulk observation of
  ancestry and counts (pending Q13, whose answer also amends the design's call
  list in "Release history from the shared selector").
- Add `tags.release_history` and `tags.version_reservation`: the history
  calls `select_range` itself first for HEAD (`target=None`), then once per
  eligible boundary, over an in-memory adapter that answers its four
  observations from the tag listing and the commit graph, so the ancestry
  rule has one implementation and the HEAD range (the generated target's)
  fails with the selector's own diagnostic within the same three Git calls.
- Ship `changelog/settings.py` with the domain schema and its cross-section
  validator, registered after the git-cliff domain.
- Add `configuration.read_domain(identity, schema)`.
- Add `inputs.confirm(question)`, interactive only. Console detection keeps
  its one owner, `invocation.py`
  (`non_interactive = request.non_interactive or not stdin_console`); a
  caller asks only when the context is interactive.

Expected outcome:

- Existing observations, `select_range` and `check_release_version` are
  unchanged; the history's ranges and counts equal `select_range` per tag on
  every selector fixture, the merged-parent and untagged-commit fixtures
  included, in three Git calls whatever the tag count.
- Invalid changelog settings fail every engine command, `version` included,
  with status 2 before any write.
- The prompt defaults to no and is never shown when the run is
  non-interactive, by flag or by redirected stdin.

Step framing:

- Design link: "Release history from the shared selector", "The changelog
  domain of .release.ini", "Foundation changes required by changelog
  management" (rows `inputs.py`, `schemas.py`, `git.py`, `tags.py`,
  provisioning caller, `configuration.py`); requirement "Per-project
  changelog settings and their defaults" and Q10.
- Execution checklist reference: [Shared execution command checklist for all
  v0.14.0 changelog-management steps](#shared-execution-command-checklist-for-all-v0140-changelog-management-steps).

#### Step 1 -- implementation for the foundation

**Files involved**:

- `tools/release_workflow/git.py` (existing, to be updated).
- `tools/release_workflow/tags.py` (existing, to be updated).
- `tools/release_workflow/schemas.py` (existing, to be updated).
- `tools/release_workflow/configuration.py` (existing, to be updated).
- `tools/release_workflow/inputs.py` (existing, to be updated).
- `tools/release_workflow/git_cliff/provisioning.py` (existing, to be updated).
- `tools/release_workflow/__init__.py` (existing, to be updated).
- `tools/release_workflow/changelog/__init__.py` (new, to be created).
- `tools/release_workflow/changelog/settings.py` (new, to be created).
- `tests/unit/tools/release_workflow/repository_simulation.py` (existing, to be updated).
- `tests/unit/tools/release_workflow/test_git/test_git_releases_tdd.py` (existing, to be updated).
- `tests/unit/tools/release_workflow/test_git/test_git_status_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_git/test_git_commit_graph_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_release_tags/test_release_history_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_release_tags/test_release_history_pbt.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_schemas/test_schemas_tdd.py` (existing, to be updated).
- `tests/unit/tools/release_workflow/test_configuration/test_configuration_tdd.py` (existing, to be updated).
- `tests/unit/tools/release_workflow/test_inputs/test_inputs_tdd.py` (existing, to be updated).
- `tests/unit/tools/release_workflow/test_git_cliff_provisioning/test_git_cliff_provisioning_tdd.py` (existing, to be updated).
- `tests/unit/tools/release_workflow/test_changelog_settings/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_settings/test_changelog_settings_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_settings/test_changelog_settings_pbt.py` (new, to be created).

**Tests first**:

- Git: the tag format parses an annotated tag's tagger date with its offset
  (`1731400000 +0100` gives that instant and offset) and its tag object ID,
  distinct from the peeled commit; a lightweight tag gives `None` for both; a
  nested annotated tag keeps its outer tagger and outer object; the old
  four-argument `TagRecord(...)` call still constructs a record.
- Path status: one `git status --porcelain=v1 -z --untracked-files=all
  --ignored=traditional --no-renames -- <paths>` call for all paths, none
  for an empty list. Its explicit flags override
  `status.showUntrackedFiles=no` and a global excludes file, so every
  untracked or ignored candidate prints a line, and a candidate the `docs/`
  listing found with no line, and under no returned directory, is tracked
  and clean. `--ignored=matching` is not used: with `docs/` ignored it
  returns only the directory. The same parser classifies clean tracked,
  staged only (`M` in the index column, the work-tree column blank),
  unstaged only (the reverse), staged plus unstaged (`MM`), untracked
  (`??`) and ignored untracked (`!!`), each in its own case, also with
  `status.showUntrackedFiles=no` in the simulated configuration.
- Ignored parent directory, from bytes observed with Git 2.56 on a candidate
  `docs/CHANGELOG.v0.1.0-v0.2.0.md`, `docs/` in `.gitignore` and
  `status.showUntrackedFiles=no`: the traditional mode's record
  `!! docs/CHANGELOG.v0.1.0-v0.2.0.md` then NUL classifies the candidate as
  ignored untracked; the matching mode's record `!! docs/` then NUL, fed to
  the same parser, also classifies every candidate under `docs/` as ignored
  untracked, since a returned directory record (ending with `/`) covers its
  descendants. Neither record ever yields clean tracked.
- Commit graph: `commit_graph` parses `rev-list --parents` output into each
  commit's parents in one call; a root commit has none, a merge has two.
- Simulation: `ReleaseHistory.tag(..., tagger=(instant, offset))`, the tag
  object ID, `RepositoryObservations.path_status` from declared states
  (ignored paths included), and `RepositoryObservations.commit_graph` giving
  the same raw `rev-list --parents` listing real Git gives for the declared
  commits and merges.
- Release history: on every selector fixture of `test_release_ranges_tdd.py`,
  each entry's range and count equal `select_range(target=<tag>)`; markers
  and unvalidated engine releases are excluded as data with the selector's
  warnings; conflicting, ambiguous and independent tips fail as
  `select_range` does; the historical `0.13.0` plus `v0.13.0` boundary is
  named `v0.13.0` with both records attached. New fixtures: the chain
  `v1.0.0`, `v1.1.0`, `v1.2.0` (predecessors `v1.1.0` then `v1.0.0`); the
  tagged merge of parallel `v1.0.0` and `v1.1.0` by `v1.2.0`, which fails as
  `select_range(target="v1.2.0")` does, naming both; an untagged HEAD
  merging the parallel tips `v1.0.0` and `v1.1.0`, where each tip's own
  entry equals `select_range(target=<tip>)` and the history fails with the
  message `select_range()` gives for HEAD ("several independent eligible
  releases: ..."); and a history with untagged commits before, between and
  after releases, each entry's count equal to the selector's. The history
  costs three Git calls (the tag listing, the commit graph, HEAD) whatever
  the tag count, including the HEAD selection and its failure.
- Version reservation: `0.15.0` reserved by an unreachable `v0.15.0`
  (reachable false), by a tag on HEAD, below HEAD, by an unvalidated engine
  release, by both spellings, and by nothing; an ambiguous tag naming the
  version is reported as such.
- History PBT: random linear histories with stable tags and markers give
  contiguous ranges whose commit counts sum to the count through the newest
  release.
- Changelog settings: defaults (`mode = generated`, no `recent-from`, no
  archive); `mode = curated`; `recent-from = v0.14.0`, `0.14`, `0.14.0-rc` and
  an empty value refused; an archive whose instance name, bounds and `file`
  disagree in any of the three, `from` above `to`, two overlapping ranges, an
  archive without `recent-from`, `recent-from` not above every `to`, and a
  `file` with backslashes are each refused with the section and key; a gap
  between ranges is accepted (placement checks it).
- Settings PBT: generated valid range sets round-trip; any overlap is refused.
- Schemas and configuration: `SHIPPED_SCHEMAS` ends with the changelog
  schema; `[changelog-archive:0.1.0-0.13.9]` is owned by the family;
  `version` fails with status 2 on an invalid archive declaration;
  `read_domain` returns the changelog values of a `.release.ini` changed
  after the first load and fails on an invalid one, while the invocation's
  configuration object keeps its first values.
- Inputs: `confirm(question)` returns true for `y` and `yes` in any case,
  false for anything else and for an empty line, and raises a status 1
  failure on EOF; it takes no interaction flag. The existing
  `test_interaction_policy` keeps proving that redirected stdin without
  `--non-interactive` gives a non-interactive context; Step 10 proves the
  changelog flow then never calls `confirm`.
- Provisioning: a `changelog` caller is written in the lock record and named
  in the contention line.

**Classes and behavior**:

- `git.TagRecord.tagger_date: TaggerDate | None = None` with
  `TaggerDate(instant: datetime, offset: timedelta)` and `calendar_date()`
  in its own offset; `git.TagRecord.tag_object: str | None = None`, kept
  from the `%(objectname)` field already read for annotated tags;
  `_TAG_FIELDS` gains `%(taggerdate:raw)`.
- `GitExecutionContext.path_status(paths: Sequence[str], *, cwd) ->
  Mapping[str, PathStatus]`, `PathStatus` (frozen: `tracked`, `staged`,
  `unstaged`, `ignored`).
- `git.CommitGraph` (frozen: `parents: Mapping[str, tuple[str, ...]]`) and
  `GitExecutionContext.commit_graph(revision, *, cwd) -> CommitGraph`.
- `tags.RangeObservations` (protocol of the four observations `select_range`
  uses, which `GitExecutionContext` already satisfies);
  `tags.GraphObservations(records, graph)` answers them in memory;
  `select_range` and `check_release_version` keep their names, parameters
  and behavior, `git` annotated with the protocol.
- `tags.ReleaseEntry` (frozen: `boundary`, `records`, `range`, `commits`,
  `predecessor`); `tags.release_history(git, *, cwd) -> ReleaseHistoryResult`
  (`head: RangeSelection`, `entries` newest first, `excluded`, `warnings`):
  `select_range(GraphObservations(...), cwd=cwd)` for HEAD first, its
  `RangeError` propagated unchanged, then one `select_range` call per
  eligible boundary over the same adapter, which resolves `HEAD` from the
  HEAD call and `refs/tags/<name>` from the tag listing.
- `tags.Reservation` (frozen: `tag`, `boundary_class`, `reachable`,
  `on_head`); `tags.version_reservation(git, *, cwd, version) ->
  tuple[Reservation, ...]`.
- `changelog.settings.ArchiveRange` (frozen: `first`, `last`, `file`),
  `ChangelogSettings` (frozen: `mode`, `recent_from`, `archives` sorted by
  range), `CHANGELOG_SCHEMA` (fixed `changelog` section and
  `changelog-archive:` family), `settings_from(configuration)`.
- `configuration.read_domain(identity, schema) -> Mapping[str, ...]`: reads
  and validates `.release.ini` again for one domain, no cache.
- `inputs.confirm(question: str) -> bool` on stderr and stdin, with no
  interaction parameter.

**Completion criteria**:

- The command printed by `pw scope day` reports the objective (`exit=0`) in
  the current effort scope.
- `rg -n 'def select_range|def check_release_version' tools/release_workflow/tags.py`
  shows both names and parameters unchanged, the `git` parameter annotated
  with `RangeObservations`.
- `rg -n 'def confirm' tools/release_workflow/inputs.py` shows
  `confirm(question: str) -> bool`.
- `rg -n 'import' tools/release_workflow/changelog/settings.py` shows no
  import of a git-cliff module.
- The existing `test_release_tags`, `test_git` and `test_configuration`
  suites pass unchanged apart from the listed additions.

#### Step 1 -- addendums for the foundation

Line-budget checkpoint:

- [ ] `tools/release_workflow/git.py`: before 384; below-550 safe; repository ceiling <= 650; expected +75 (advisory).
- [ ] `tools/release_workflow/tags.py`: before 342; below-550 safe; ceiling <= 650; expected +185 (advisory).
- [ ] `tools/release_workflow/schemas.py`: before 245; below-550 safe; ceiling <= 650; expected +5 (advisory).
- [ ] `tools/release_workflow/configuration.py`: before 160; below-550 safe; ceiling <= 650; expected +35 (advisory).
- [ ] `tools/release_workflow/inputs.py`: before 69; below-550 safe; ceiling <= 650; expected +35 (advisory).
- [ ] `tools/release_workflow/changelog/settings.py`: before 0; below-550 safe; ceiling <= 650; expected 170 (advisory).
- [ ] `tests/unit/tools/release_workflow/repository_simulation.py`: before 279; below-550 safe; ceiling <= 650; expected +95 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_git/test_git_releases_tdd.py`: before 288; below-550 safe; ceiling <= 650; expected +45 (advisory).
- [ ] New test files: before 0; ceiling <= 650; expected 170, 80, 380, 70, 220 and 60 (advisory).
- [ ] Other updated test files: before 200, 341, 102 and 302; below-550 safe; ceiling <= 650; expected +15, +40, +50 and +20 (advisory).

Split guidance:

- `tags.py` lands near 527: if it would pass 550, move the history, the
  reservation and `GraphObservations` to
  `tools/release_workflow/release_history.py`, importing the boundary model
  and `select_range` from `tags.py`.

Full workflow timing run readiness:

- `ghog single` on the Step 1 test files with `test_release_tags`,
  `test_git` and `test_configuration`, then the command printed by
  `pw scope day`.

Time-gated status for Step 1:

- No perf gate is affected; the history's Git call count is asserted. The
  commit graph of llm-shared is 1,415 commits, about 117 KB of
  `rev-list --parents` output, read once per run.

---

### Step 2. Shared managed-file transition with creation, deletion and both evidence prefixes

#### Step 2 -- analysis and intent for the shared transition

Issues to address:

- The evidence and restoration mechanism lives in the version domain and can
  only replace files; a changelog write creates and deletes files.
- `versions set` looks only for `a.version-transition.` evidence, so an
  interrupted changelog write would not stop it (design Q31).

Fix intent:

- Move the evidence format and directory handling to `managed_evidence.py`,
  parameterized by prefix, with a per-file action.
- Move the write, compare, read-back, mark and reverse restoration to
  `managed_transition.py`, over planned writes with `create`, `replace` and
  `delete`, each domain supplying its order, prefix and messages.
- Keep `version_evidence.py` and `version_transition.py` as the version
  layer with every public name re-exported, and a version-domain wrapper for
  each public function whose shared signature changes (`allocate`,
  `find_evidence`), so item 2's tests run unchanged.
- Make the leftover-evidence check look for both prefixes for every
  standalone writer.

Expected outcome:

- Version evidence names, states, statuses, manifest bytes and lifecycle
  reuse are unchanged.
- Creation restores by removal, deletion restores by recreation, and a
  path that cannot be restored gives status 3 with its retained original.
- `versions set` stops with status 2 on `writing`, `restoration-incomplete`
  or unreadable changelog evidence, and removes completed standalone
  changelog residue with a notice.

Step framing:

- Design link: "Recovery evidence, ordered writes and restoration" and the
  foundation rows for the shared transition and both prefixes; design
  decisions Q23, Q28, Q31; item 2's design decisions Q05 to Q07.
- Execution checklist reference: [Shared execution command checklist for all
  v0.14.0 changelog-management steps](#shared-execution-command-checklist-for-all-v0140-changelog-management-steps).

#### Step 2 -- implementation for the shared transition

**Files involved**:

- `tools/release_workflow/managed_evidence.py` (new, to be created).
- `tools/release_workflow/managed_transition.py` (new, to be created).
- `tools/release_workflow/version_evidence.py` (existing, to be updated).
- `tools/release_workflow/version_transition.py` (existing, to be updated).
- `tools/release_workflow/versions.py` (existing, to be updated).
- `tools/release_workflow/__init__.py` (existing, to be updated).
- `tests/unit/tools/release_workflow/test_managed_transition/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_restore_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_managed_transition/test_managed_evidence_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_version_transition/test_version_cross_domain_tdd.py` (new, to be created).

**Tests first**:

- Shared evidence: a manifest with a created and a deleted file encodes
  `action` only for them; decode refuses an unknown action;
  `find_all_evidence` lists both prefixes, each entry naming its domain; an
  unreadable manifest is reported with the files the directory holds.
- Fixed manifest bytes: before the extraction, the current
  `version_evidence` encoder writes one standalone and one lifecycle
  manifest, and their bytes are committed as constants in
  `test_managed_evidence_tdd.py`. The new decoder reads both constants to the
  expected manifest records, and the version-domain encoder writes each back
  byte for byte, so a bug shared by the new encoder and decoder cannot make
  both sides agree.
- Version call contract: the wrapper `allocate(prepared, now, pid)` creates
  the version-prefixed directory, `attempts=2` still stops after two taken
  names with the existing error, and the version `find_evidence` ignores a
  changelog-prefixed directory.
- Shared transition: create, replace and delete in a domain order; each file
  compared with its captured bytes or absence just before its write; a file
  created by another writer meanwhile stops the run; the read-back requires
  planned bytes or absence; `complete` is marked after the read-back;
  standalone evidence deleted, lifecycle evidence kept with a restore handle.
- Restoration: an injected failure on the third of four writes restores in
  reverse, removing created files and recreating deleted ones, status 1; a
  failure while restoring gives status 3 naming the unrestored path and its
  retained copy and marks `restoration-incomplete`; a cleanup failure after
  the boundary gives status 1 with the written state stated.
- Cross-domain (Q31): `versions set` with leftover `writing` changelog
  evidence stops with status 2 naming its directory, owner, state and every
  path of its write set; completed standalone changelog residue is removed
  with a notice; complete changelog evidence owned by a lifecycle transaction
  stops it and stays; the same three cases after recovering a dead owner's
  lock, and on an unchanged `versions set`.
- Every existing `test_version_*` suite runs unchanged.

**Classes and behavior**:

- `managed_evidence`: `EvidenceDomain` (frozen: `name`, `prefix`),
  `VERSION_DOMAIN`, `CHANGELOG_DOMAIN`; `EvidenceFile` gains
  `action: FileAction = REPLACE`;
  `allocate(prepared, now, pid, *, domain, attempts=ATTEMPT_LIMIT)`;
  `write_evidence(...)` copies existing files and records absences;
  `find_all_evidence(declaration) -> tuple[EvidenceEntry, ...]` over both
  prefixes; `EvidenceEntry.domain`.
- `managed_transition`: `PlannedWrite` (frozen: `path`, `action`,
  `captured: bytes | None`, `new: bytes | None`); `TransitionPorts`,
  `TransitionOutcome`, `TransitionError`, `LifecycleOwnership` moved here;
  `check_leftover(declaration, owner, ports) -> tuple[str, ...]`;
  `apply_writes(project, prepared, writes, *, domain, owner, target, ports,
  verify) -> ManagedResult` with `RestoreHandle`.
- `version_evidence` keeps `EVIDENCE_PREFIX`, `ATTEMPT_LIMIT` and the
  shared names it re-exports, plus two thin wrappers whose call contract does
  not change: `allocate(prepared, now, pid, *, attempts=ATTEMPT_LIMIT)`
  passes `VERSION_DOMAIN` and the caller's `attempts`, and
  `find_evidence(declaration)` returns the version entries only, as today;
  `version_transition.set_versions` orders its edits as today and calls
  `apply_writes` with the version domain and its source verification.

**Completion criteria**:

- The command printed by `pw scope day` reports the objective (`exit=0`) in
  the current effort scope.
- `git diff --stat -- tests/unit/tools/release_workflow/test_version_*`
  shows only the new cross-domain file.
- `rg -n 'a\.version-transition\.|a\.changelog-transition\.' tools/release_workflow`
  finds each prefix only in `managed_evidence.py` (and the re-export).
- `rg -n 'def allocate|def find_evidence' tools/release_workflow/version_evidence.py`
  shows both wrappers with their current parameters.

#### Step 2 -- addendums for the shared transition

Line-budget checkpoint:

- [ ] `tools/release_workflow/managed_evidence.py`: before 0; below-550 safe; ceiling <= 650; expected 390 (advisory).
- [ ] `tools/release_workflow/managed_transition.py`: before 0; below-550 safe; ceiling <= 650; expected 340 (advisory).
- [ ] `tools/release_workflow/version_evidence.py`: before 357; below-550 safe; ceiling <= 650; expected 70 (advisory).
- [ ] `tools/release_workflow/version_transition.py`: before 390; below-550 safe; ceiling <= 650; expected 220 (advisory).
- [ ] `tools/release_workflow/versions.py`: before 223; below-550 safe; ceiling <= 650; expected +5 (advisory).
- [ ] New test files: before 0; ceiling <= 650; expected 260, 240, 200 and 200 (advisory).

Split guidance:

- If `managed_evidence.py` passes 550, move the directory listing and entry
  classification to `managed_evidence_scan.py`.

Full workflow timing run readiness:

- `ghog single` on the Step 2 test files with every `test_version_*` leaf,
  then the command printed by `pw scope day`.

Time-gated status for Step 2:

- No perf gate is affected.

---

### Step 3. Changelog document model

#### Step 3 -- analysis and intent for the document model

Issues to address:

- Nothing parses a changelog into byte spans, line endings, fences, headings
  and preambles.

Fix intent:

- `changelog/text.py`: lines keeping their terminators, the set's line ending,
  CommonMark fence tracking and the open-fence failure.
- `changelog/headings.py`: the generated and curated heading grammars and the
  looks-versioned check.
- `changelog/document.py`: sections as spans, the root and archive preambles
  (parse and build), and the arrangement of spans with the separator rules.

Expected outcome:

- Every existing span is copied verbatim wherever it lands; only generated
  material takes the canonical layout; a span ending without a line ending
  that must be followed by another section is refused (design Q05).
- A mixed file, or an archive whose ending differs from the root's, fails
  naming its first differing line.
- Every failure names file and line and the expected text when known.

Step framing:

- Design link: "The changelog document model" and its four subsections;
  design decisions Q04 to Q07; requirement Q04, Q09, Q13, Q21.
- Execution checklist reference: [Shared execution command checklist for all
  v0.14.0 changelog-management steps](#shared-execution-command-checklist-for-all-v0140-changelog-management-steps).

#### Step 3 -- implementation for the document model

**Files involved**:

- `tools/release_workflow/changelog/text.py` (new, to be created).
- `tools/release_workflow/changelog/headings.py` (new, to be created).
- `tools/release_workflow/changelog/document.py` (new, to be created).
- `tools/release_workflow/changelog/__init__.py` (existing, to be updated).
- `tests/unit/tools/release_workflow/changelog_support.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_text/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_pbt.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_headings/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_headings/test_changelog_headings_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_headings/test_changelog_headings_pbt.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_document/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_document/test_changelog_preamble_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_pbt.py` (new, to be created).

**Tests first**:

- Text: LF, CRLF and a final line without terminator split and join back to
  the same bytes; a mixed file fails naming its first differing line;
  backtick and tilde fences of three or more, indented up to three spaces,
  closed only by the same character with at least the same length; a fence
  open at the end fails naming its opening line.
- Text PBT: any byte string splits and joins to itself; fence state never
  marks a line outside an open block as inside.
- Headings: each released and unreleased generated form, with and without
  `v`, with an empty title and with the 40-character hash; `## [v0.13.0]
  notes`, an indented heading and `##text` refused as headings or ignored per
  the design; curated `## X.Y.Z`, `## vX.Y.Z`, `## [X.Y.Z]`, `## [vX.Y.Z]`
  with free text after whitespace; `## [0.0.25 notes` and `## 0.0.25x` fail
  naming the four forms; `## Unreleased` names no version.
- Headings PBT: generated forms built from random versions and titles parse
  back to the same parts.
- Document: sections from the first byte of the heading to the byte before
  the next, trailing blank and space-only lines included; a fenced `## 0.0.25`
  is not a heading; the root preamble parses as header, one blank line and an
  optional link block, and any other line fails naming it with the expected
  header; an archive preamble must equal its two lines exactly, the failure
  naming each line to insert, replace or remove and showing both ready to
  type; preamble bytes built per the design's byte grammar.
- Arrangement: inserting a section above an archive's final section that ends
  with a space-only line and two empty lines keeps those bytes; a former last
  section ending with its line ending moved ahead of another keeps its span
  and the next heading follows directly; a span without a final line ending
  that must be followed is refused naming the file; a generated section ends
  with one empty line before another section and with its last line ending at
  the end of a file.
- Document PBT: random arrangements of existing spans keep every existing
  byte, in order, inside each span.

**Classes and behavior**:

- `text.LineEnding` (`LF`, `CRLF`), `split_lines(content) -> tuple[bytes,
  ...]`, `line_ending(path, lines)`, `FenceTracker` with `inside(index)`,
  `ChangelogError(message, *, exit_code=2)` naming file and line.
- `headings.GeneratedHeading` (frozen: `kind`, `key`, `prefixed`,
  `snapshot`, `title`, `hash`), `parse_generated(line)`,
  `CuratedHeading` (frozen: `key` or `None`), `parse_curated(line)`.
- `document.Section` (frozen: `path`, `line`, `kind`, `key`, `span`),
  `ParsedFile` (frozen: `path`, `ending`, `preamble`, `sections`),
  `parse_generated_file`, `parse_curated_file`, `root_preamble(header,
  archives, ending)`, `archive_preamble(range, ending)`,
  `check_root_preamble`, `check_archive_preamble`, `arrange(preamble,
  sections, generated) -> bytes`, `same_as_generated(span, content)`.

**Completion criteria**:

- The command printed by `pw scope day` reports the objective (`exit=0`) in
  the current effort scope.
- `rg -n 'decode\(' tools/release_workflow/changelog/document.py` shows
  spans compared as bytes, decoding only for messages and grammar checks.

#### Step 3 -- addendums for the document model

Line-budget checkpoint:

- [ ] `tools/release_workflow/changelog/text.py`: before 0; below-550 safe; ceiling <= 650; expected 170 (advisory).
- [ ] `tools/release_workflow/changelog/headings.py`: before 0; below-550 safe; ceiling <= 650; expected 190 (advisory).
- [ ] `tools/release_workflow/changelog/document.py`: before 0; below-550 safe; ceiling <= 650; expected 420 (advisory).
- [ ] `tests/unit/tools/release_workflow/changelog_support.py`: before 0; below-550 safe; ceiling <= 650; expected 200 (advisory).
- [ ] New test files: before 0; ceiling <= 650; expected 220, 70, 240, 60, 300, 220 and 80 (advisory).

Split guidance:

- If `document.py` passes 550, move the preamble grammar and builders to
  `preamble.py`.

Full workflow timing run readiness:

- `ghog single` on the Step 3 test files, then the command printed by
  `pw scope day`.

Time-gated status for Step 3:

- No perf gate is affected.

---

### Step 4. Version classification and release agreement

#### Step 4 -- analysis and intent for the classification

Issues to address:

- Nothing decides whether the `version.txt` version is the target, an
  already released version or a reserved one, or checks released sections
  against the release history.

Fix intent:

- `changelog/classification.py` classifies the core version into the four
  cases of requirement Q02 from the version reservation, and checks released
  sections against the release history (requirement Q05).

Expected outcome:

- Cases 2 and 3 refuse a generated refresh with status 2 naming the tag and
  its state; curated validation follows its own column.
- Every mismatch between releases and sections is listed at once.
- A released-form heading for the untagged target stops an ordinary refresh
  and a revision, naming both causes and the way out (design Q08).
- Two released sections of one version stop the run, naming both places.

Step framing:

- Design link: "Version classification and release agreement"; design
  decision Q08; requirement Q02, Q05, Q08.
- Execution checklist reference: [Shared execution command checklist for all
  v0.14.0 changelog-management steps](#shared-execution-command-checklist-for-all-v0140-changelog-management-steps).

#### Step 4 -- implementation for the classification

**Files involved**:

- `tools/release_workflow/changelog/classification.py` (new, to be created).
- `tests/unit/tools/release_workflow/changelog_support.py` (existing, to be updated).
- `tests/unit/tools/release_workflow/test_changelog_classification/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_classification/test_changelog_classification_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_classification/test_changelog_agreement_tdd.py` (new, to be created).

**Tests first**:

- Classification, generated and curated columns: tag on HEAD (case 1);
  `0.14.0` with `v0.14.0` below HEAD and commits after (case 2, pointing to
  `uver`); `0.15.0-SNAPSHOT` with `v0.15.0` on a branch HEAD does not reach,
  and an unvalidated engine `v0.15.0` (case 3); no tag (case 4) giving the
  heading in the token's spelling; an ambiguous tag fails in every case; the
  range baseline stays the eligible release.
- Agreement: a release without a section, a section no eligible reachable tag
  names, a section named only by an unvalidated or unreachable tag, all
  listed at once; the target's created section accepted at release; a
  curated forthcoming `## 0.0.25` accepted; workspace-halo's `0.0.19` to
  `0.0.1` named; the released-form target heading message naming both causes
  and the restore or heading way out; duplicates with equal bytes still
  refused.

**Classes and behavior**:

- `classification.Case` (`ON_HEAD`, `BELOW_HEAD`, `RESERVED`, `TARGET`),
  `Classification` (frozen: `case`, `version`, `token`, `reserving`,
  `baseline`), `classify(token, reservations, history)`,
  `refusal(classification, mode) -> ChangelogError | None`.
- `check_agreement(sections, history, *, target, mode, at_release) ->
  None` raising one `ChangelogError` listing every mismatch;
  `check_duplicates(sections)`; `check_target_heading(sections,
  classification)`.

**Completion criteria**:

- The command printed by `pw scope day` reports the objective (`exit=0`) in
  the current effort scope.
- `rg -n 'git\.' tools/release_workflow/changelog/classification.py` finds no
  Git call: the module works on the history and reservations it is given.

#### Step 4 -- addendums for the classification

Line-budget checkpoint:

- [ ] `tools/release_workflow/changelog/classification.py`: before 0; below-550 safe; ceiling <= 650; expected 280 (advisory).
- [ ] `tests/unit/tools/release_workflow/changelog_support.py`: before about 200; below-550 safe; ceiling <= 650; expected +60 (advisory).
- [ ] New test files: before 0; ceiling <= 650; expected 260 and 260 (advisory).

Split guidance:

- None expected.

Full workflow timing run readiness:

- `ghog single` on the Step 4 test files, then the command printed by
  `pw scope day`.

Time-gated status for Step 4:

- No perf gate is affected.

---

### Step 5. Fix rules, legacy conversion and the Perl differential corpus

#### Step 5 -- analysis and intent for the fix rules

Issues to address:

- Fix rules run in Perl over the whole file with `s///gee`; nothing reads a
  declarative rules file, converts `.changelog.fixes` or reads it in memory
  at release.

Fix intent:

- `changelog/rules.py`: the `.changelog-fixes.toml` reader, bytes patterns,
  the replacement grammar checked against each pattern, the two refused
  non-ASCII constructs, the three built-ins and the dry-run report.
- `changelog/legacy_rules.py`: the shared legacy parser (Perl `push` pairs
  and `=>` lines), the Perl subset converter, the replacement converter, the
  TOML writer with read-back, comment carrying and the transition reader.
- `templates/changelog-fixes.template.toml`: the commented starter.
- `changelog_perl_corpus.py`: the by-hand recorder of Perl's results on the
  accepted subset, committed as `perl_corpus.v1.json`.

Expected outcome:

- An invalid escape, a missing group or a refused construct fails with the
  rule number before any write, even when the rule matches nothing.
- Conversion keeps llm-shared's two rules and their directly-above comments;
  each converted `\N` and each `=>` line gets a behavior-change notice.
- Each equivalence case reproduces the recorded Perl bytes, and the matching
  legacy backreference case checks the two recorded outcomes and the
  conversion notice; a divergent construct is refused by both the converter
  and the runner.

Step framing:

- Design link: "Fix rules without Perl" and its subsections; "Parity with
  dev_workflow on frozen inputs" (the differential corpus paragraph); design
  decisions Q19 to Q22; requirement Q14 to Q17, Q20, Q24.
- Execution checklist reference: [Shared execution command checklist for all
  v0.14.0 changelog-management steps](#shared-execution-command-checklist-for-all-v0140-changelog-management-steps).

#### Step 5 -- implementation for the fix rules

**Files involved**:

- `tools/release_workflow/changelog/rules.py` (new, to be created).
- `tools/release_workflow/changelog/legacy_rules.py` (new, to be created).
- `templates/changelog-fixes.template.toml` (new, to be created).
- `tests/unit/tools/release_workflow/changelog_perl_corpus.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_rules/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_rules/test_changelog_rules_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_rules/test_changelog_rules_pbt.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_rules/test_changelog_rules_corpus_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_rules/perl_corpus.v1.json` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_legacy_rules/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_legacy_rules_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_conversion_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_consumer_constructs_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_legacy_rules_pbt.py` (new, to be created).

**Tests first**:

- Rules file: only `[[rule]]` tables with exactly `pattern` and `replace`;
  file order kept after the built-ins; the draft-name rule on non-ASCII text;
  `é+` and `[é]` refused naming the rule and construct; `\3` with two groups
  refused before any write; a result that is not UTF-8 fails naming the rule;
  the built-ins wrap a bare URL, strip one trailing space or tab and turn a
  leading `*` into `-`.
- Dry-run report: per rule and per file, match count and each changed line
  before and after with its line number, preambles included.
- Rules PBT: replacement strings with literal text and valid escapes parse
  and render; literal-only rules equal `bytes.replace`.
- Corpus replay: each equivalence case reproduces the recorded Perl bytes.
  The matching legacy backreference case checks the two recorded outcomes
  and the conversion notice. The test refuses a corpus whose recorded source
  digests differ from `rules.py` and `legacy_rules.py`. A source digest is the SHA-256 of the
  source bytes read with CRLF as LF, so a clean LF checkout and a clean CRLF
  checkout give the same digest; a test feeds both forms of one source.
- Synthetic 32-rule constructs (requirement Q18): in
  `test_changelog_consumer_constructs_tdd.py`, synthetic `push` rules using
  each construct the requirement lists for the 32-rule consumer (a
  lookbehind, `\S`, `[\r\n]`, `\s*?`, a non-capturing group, `$1` and `\1`
  replacements with `\n`) in its three rule kinds (a typo fix, an empty old
  release heading filled in, backticks added around an identifier) convert
  without refusal. Two expectations, kept apart:
  - Equivalence cases, every construct above with `$1` (never `\1`): the
    converted rules give exactly the corpus-recorded Perl bytes on non-ASCII
    changelog text.
  - Intentional conversion (design Q20), a matching rule
    `push @patterns, qr/(beta)/;` with
    `push @replacements, '"<\1>"';` on the input `beta`: the test states
    both sides explicitly. Perl's recorded output is `<`, the byte 0x01, `>`;
    the converted rule `<\g<1>>` gives `<beta>`; the conversion emits the
    `\1` behavior-change notice naming the rule's line. The test asserts the
    two outputs differ in exactly that way, so the difference is expected,
    not tolerated.
- Legacy parser: `# PERL_CODE` form with comments before it, pairs by index,
  trailing `#` comments dropped, unequal counts refused; `=>` lines split at
  the first `=>` and trimmed; `push @patterns, qr/\Z/;` refused naming the
  line and `\Z`; every unsupported construct of the design's list refused;
  flags become `(?imsx)`; a Python-rejected lookbehind refused.
- Conversion: `'"<\1>"'` and `'"<$1>"'` both become `\g<1>`, only the first
  with a notice; `v1\.2 => version 1.2` matches a literal dot, with a notice;
  the directly-above comment stays with its rule, `# PERL_CODE` and comments
  above it dropped, a `# cSpell:` comment copied literally; the starter
  template's lines 15 and 21 accepted; the TOML read back equals the rules.
- Transition reader: with only `.changelog.fixes`, rules read in memory, a
  notice, no file written; with both files, the TOML read and a one-line
  notice for the legacy file.
- Legacy PBT: TOML writer round trip for random pattern and replacement
  strings with quotes and control characters.

**Classes and behavior**:

- `rules.Rule` (frozen: `number`, `origin`, `pattern: re.Pattern[bytes]`,
  `replacement: Replacement`), `Replacement` (parts: literal bytes or group
  numbers), `parse_replacement(text, groups, *, rule)`,
  `BUILT_IN_RULES`, `read_rules(content, *, path) -> tuple[Rule, ...]`,
  `apply(content: bytes, rules) -> bytes` (raises naming the rule on a
  non-UTF-8 result), `dry_run(files, rules) -> DryRunReport`.
- `legacy_rules.LegacyRule` (frozen: `line`, `pattern_source`,
  `replacement_source`, `comments`, `notices`), `parse_legacy(content, *,
  path)`, `convert_pattern(source, flags, *, line) -> str`,
  `convert_replacement(source, *, line) -> tuple[str, tuple[str, ...]]`,
  `write_toml(rules) -> bytes`, `convert(content, *, path) ->
  Conversion`, `release_rules(root) -> RulesSource` (TOML or in-memory legacy,
  with notices).
- `changelog_perl_corpus.main(argv)`: runs Perl's `s///gee` statement of the
  legacy runner and the Python runner on the corpus, the synthetic consumer
  rules included, writes inputs, Perl bytes, the recording date and the
  LF-normalized source digests.

**Completion criteria**:

- The command printed by `pw scope day` reports the objective (`exit=0`) in
  the current effort scope.
- `rg -n 're\.compile\(' tools/release_workflow/changelog/rules.py` shows
  only bytes patterns.
- `rg -n 'subprocess|perl' tools/release_workflow/changelog` finds no Perl
  call in production code.
- The committed corpus passes its replay test with current digests.

#### Step 5 -- addendums for the fix rules

Line-budget checkpoint:

- [ ] `tools/release_workflow/changelog/rules.py`: before 0; below-550 safe; ceiling <= 650; expected 330 (advisory).
- [ ] `tools/release_workflow/changelog/legacy_rules.py`: before 0; below-550 safe; ceiling <= 650; expected 480 (advisory).
- [ ] `tests/unit/tools/release_workflow/changelog_perl_corpus.py`: before 0; below-550 safe; ceiling <= 650; expected 220 (advisory).
- [ ] New test files: before 0; ceiling <= 650; expected 300, 80, 100, 280, 320, 160 and 70 (advisory).

Split guidance:

- If `legacy_rules.py` passes 550, move the Perl pattern tokenizer and subset
  check to `perl_subset.py`.

Private conversion run (requirement Q18, design "Recorded legacy and
git-cliff outputs"):

- Execution point: after Step 5's gate passes, by hand, outside the test
  suite, in a local checkout of the 32-rule consumer that is never written:
  the converter runs in memory on its `.changelog.fixes`, then the converted
  rules and the legacy Perl runner are applied to the same copy of its
  `CHANGELOG.md` in a temporary directory.
- Pass criteria: every rule converts with no refusal, and the two outputs are
  byte-identical, apart from a converted `\1` whose notice explains the
  difference.
- Tracked evidence: only a non-identifying outcome goes in the validation
  plan, such as "32 of 32 rules converted; outputs identical; 0 listed
  differences", with no path, project name, rule text or changelog content.
- If the run is not available, Step 5's validation row stays pending with
  that reason; the synthetic tests above do not replace it.

Full workflow timing run readiness:

- `ghog single` on the Step 5 test files, then the command printed by
  `pw scope day`.

Time-gated status for Step 5:

- No perf gate is affected; the corpus test loads its record once per module.

---

### Step 6. git-cliff configuration, rendering and section composition

#### Step 6 -- analysis and intent for rendering

Issues to address:

- No engine code chooses, checks or copies a `cliff.toml`, runs git-cliff on
  a selector range, reads its commit list or composes a section.

Fix intent:

- `git_cliff/config_keys.py`: the closed tables and keys for pin 2.14.2,
  beside item 3's manifest (design Q12).
- `changelog/cliff_config.py`: selection of the root `cliff.toml` or the
  default, notices for configurations git-cliff would discover, the closed
  key check with `tomllib`, and the validated private copy.
- `changelog/render.py`: the argument vector, one provisioning per run (the
  first served by the preflight's invocation), output parsing and the render
  cache keyed by range commits, configuration bytes and pin.
- `changelog/compose.py`: heading, notes, commit list, labels, built-ins and
  project rules, then the reparse checks.
- `changelog/cliff.toml`: dev_workflow's policy plus the `build` parser.

Expected outcome:

- A refused key, `replace_command` anywhere or `[changelog] output` fails
  with status 2 before any run, naming file, table, key and why.
- Every run passes exactly the design's arguments, with the range as commit
  ids; a non-zero status, timeout or non-UTF-8 output fails with status 1.
- Rerunning on unchanged inputs gives the same bytes; a reused render
  provisions nothing.

Step framing:

- Design link: "Rendering a generated section with git-cliff" and its
  subsections; design decisions Q06, Q09 to Q13, Q26.
- Execution checklist reference: [Shared execution command checklist for all
  v0.14.0 changelog-management steps](#shared-execution-command-checklist-for-all-v0140-changelog-management-steps).

#### Step 6 -- implementation for rendering

**Files involved**:

- `tools/release_workflow/git_cliff/config_keys.py` (new, to be created).
- `tools/release_workflow/git_cliff/__init__.py` (existing, to be updated).
- `tools/release_workflow/changelog/cliff.toml` (new, to be created).
- `tools/release_workflow/changelog/cliff_config.py` (new, to be created).
- `tools/release_workflow/changelog/render.py` (new, to be created).
- `tools/release_workflow/changelog/compose.py` (new, to be created).
- `tests/unit/tools/release_workflow/changelog_cliff_fake.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_cliff_config/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_cliff_config/test_changelog_cliff_config_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_render/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_render/test_changelog_render_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_compose/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_compose/test_changelog_compose_tdd.py` (new, to be created).

**Tests first**:

- Configuration: the root file wins over the default; `.cliff.toml`,
  `.config/cliff.toml`, a `pyproject.toml` with `[tool.git-cliff]` and a
  `Cargo.toml` with `[package.metadata.git-cliff]` each named as not read; a
  plain `pyproject.toml` gives no notice; every accepted key passes; each of
  the six refused `[git]` keys, `replace_command` in a preprocessor and a
  postprocessor, `[changelog] output` and an unknown table fail before any
  run with the reason; the shipped default passes; the private copy holds the
  validated bytes and is removed after the pass, also on failure.
- Edit before the first child (design acceptance row "Project `cliff.toml`
  edited after validation and before git-cliff starts"):
  `test_changelog_render_tdd.py::test_first_child_reads_captured_copy` edits
  the project `cliff.toml` after `select_and_validate` returns and before the
  fake child starts; the fake records the bytes at its `-c` path, which equal
  the validated bytes, not the edited file.
- Render: the argument vector equals the design's, with `--` and
  `<baseline>..<target>` or the target alone; one provisioning per run, the
  first run on the preflight's invocation; the caller name `changelog`; at
  most one level-two heading, discarded; empty output is an empty list;
  another level-two heading fails naming the configuration; status, timeout
  and non-UTF-8 failures give status 1 with the range and stderr; a cache hit
  for equal range commits, configuration bytes and pin provisions nothing; a
  changed byte of the configuration misses.
- Compose: the snapshot, untagged and released headings in the token's
  spelling; notes from the `version.txt` body with the set's ending and
  trailing blank lines removed; the commit list after one blank line; every
  unlabeled level-three heading outside fences labeled with the core version,
  notes headings included; built-ins then project rules on the section only;
  a rule changing the heading or adding a level-two heading fails naming it;
  a fence left open by the notes or by a rule fails naming its source; a
  released section returns its raw commit-list position (offset and line
  count in the composed bytes), which Step 7 turns into a provenance
  baseline; rerun on the same inputs gives the same bytes.
- Default configuration: a `build:` commit lands in `### 🔨 Build` after
  every other group, and the `^wip` parser skips work in progress.

**Classes and behavior**:

- `config_keys.ACCEPTED_KEYS: Mapping[str, KeySet]` keyed by pin, with the
  23 `[git]` keys classified and the entry key sets of `commit_parsers`,
  `commit_preprocessors`, `link_parsers` and `postprocessors`.
- `cliff_config.ValidatedConfig` (frozen: `source`, `content`, `notices`),
  `select_and_validate(root, *, pin) -> ValidatedConfig`,
  `private_copy(config) -> ContextManager[Path]`.
- `render.RenderKey` (frozen: `baseline`, `target`, `config_sha256`,
  `pin`), `RenderedList` (frozen: `key`, `content`, `commits`),
  `GitCliffStarter` (protocol: `__call__() -> GitCliffInvocation`),
  `Renderer(starter, preflight_invocation, config_path, cache)`,
  `render(request) -> RenderedList`, `arguments(config_path, root, key)`.
- `compose.ComposedSection` (frozen: `heading`, `content`,
  `commit_list_offset: int | None`, `commit_list_lines: int`),
  `compose(heading, notes, commit_list, *, version, rules, ending)`. Step 6
  defines no provenance type; Step 7's
  `provenance.baseline_of(version, section)` adds the digests.

**Completion criteria**:

- The command printed by `pw scope day` reports the objective (`exit=0`) in
  the current effort scope.
- `rg -n '"-c"|"--strip"|"--tag-pattern"' tools/release_workflow/changelog`
  finds the arguments only in `render.py`.
- `rg -n 'shell=True|join\(' tools/release_workflow/changelog/render.py`
  finds no joined command line.

#### Step 6 -- addendums for rendering

Line-budget checkpoint:

- [ ] `tools/release_workflow/git_cliff/config_keys.py`: before 0; below-550 safe; ceiling <= 650; expected 90 (advisory).
- [ ] `tools/release_workflow/changelog/cliff_config.py`: before 0; below-550 safe; ceiling <= 650; expected 260 (advisory).
- [ ] `tools/release_workflow/changelog/render.py`: before 0; below-550 safe; ceiling <= 650; expected 250 (advisory).
- [ ] `tools/release_workflow/changelog/compose.py`: before 0; below-550 safe; ceiling <= 650; expected 230 (advisory).
- [ ] `tests/unit/tools/release_workflow/changelog_cliff_fake.py`: before 0; below-550 safe; ceiling <= 650; expected 160 (advisory).
- [ ] New test files: before 0; ceiling <= 650; expected 300, 280 and 300 (advisory).

Split guidance:

- None expected.

Full workflow timing run readiness:

- `ghog single` on the Step 6 test files with `test_git_cliff_invocation`,
  then the command printed by `pw scope day`.

Time-gated status for Step 6:

- No perf gate is affected; render and provisioning counts are asserted on
  the fake.

---

### Step 7. Placement, provenance and repartition

#### Step 7 -- analysis and intent for placement

Issues to address:

- Nothing decides a released section's destination, detects gaps, proves
  that the engine wrote an obsolete archive, or checks the assembled set.

Fix intent:

- `changelog/placement.py`: destinations, gaps, empty declared ranges,
  repartition detection and the completeness, order, history and preamble
  checks on the assembled set.
- `changelog/provenance.py`: the provenance record (schema 1, normalized
  digests, sorted entries), its validation, the candidate archive listing
  and the ownership classification with one status call.

Expected outcome:

- Every released section has exactly one destination; the first release in a
  gap stops the run before any write.
- An obsolete archive is a source only when listed, its normalized bytes
  match, it is tracked and clean; every other case is named with the reason.
- A plan differing by more than the rebuilt target section is a pending
  repartition.

Step framing:

- Design link: "Placement across the root and archives" and its four
  subsections; design decisions Q17, Q18; requirement Q11 to Q13, Q22.
- Execution checklist reference: [Shared execution command checklist for all
  v0.14.0 changelog-management steps](#shared-execution-command-checklist-for-all-v0140-changelog-management-steps).

#### Step 7 -- implementation for placement

**Files involved**:

- `tools/release_workflow/changelog/placement.py` (new, to be created).
- `tools/release_workflow/changelog/provenance.py` (new, to be created).
- `tests/unit/tools/release_workflow/changelog_support.py` (existing, to be updated).
- `tests/unit/tools/release_workflow/test_changelog_placement/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_placement_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_assembled_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_provenance/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_provenance/test_changelog_provenance_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_provenance/test_changelog_ownership_tdd.py` (new, to be created).

**Tests first**:

- Placement: destinations by inclusive range, else the root at or above
  `recent-from` or with no archive; `to = 0.13.9`, `recent-from = 0.14.0`
  and release `0.13.10` gives a gap failure naming the release and sections;
  a gap without release accepted; an empty declared range gets no file and no
  link, with a notice; a file at that path kept, unlinked, and its sections
  checked; an unreleased section in an archive refused.
- Repartition: the split of `0.1.0-0.13.9` into two ranges plans two
  creations, one deletion and a link block change, and the preview lines of
  the design; the target's rebuild alone is not a repartition; a
  creation-only first render is not one.
- Assembled set: every pre-existing released section exactly once, identical,
  in its destination; created, revised and moved sections listed apart; any
  other difference fails with status 2; newest-first order in each file with
  the unreleased target first in the root; expected preambles.
- Provenance: schema 1 encoding sorted by path and version; LF and CRLF
  bytes give the same digest; an unparsable record, an unknown schema or a
  path outside the naming rule fails naming the record; a missing record
  proves nothing; `baseline_of` turns a composed section's raw commit-list
  position into a `SectionBaseline` with digests on LF bytes.
- Ownership: listed, matching, tracked and clean (source, deleted once its
  sections are placed); untracked, staged, unstaged or both (stop naming
  which); changed by a commit (stop saying a commit changed it); unlisted
  (notice, or failure when its sections exist in a destination); a clean CRLF
  checkout of LF-recorded bytes matches; a hand-recreated file with the
  engine's preamble kept; one status call for all candidates, none when no
  candidate exists.
- Ignored recreation:
  `test_changelog_ownership_tdd.py::test_ignored_recreation_is_kept` lists
  an archive in the record, deletes it from the index, and recreates it with
  the exact recorded bytes at a path a `.gitignore` rule ignores, with
  `status.showUntrackedFiles=no` set: the run stops with status 2 naming it
  untracked, and the file is still there with its bytes. A second case,
  `test_ignored_parent_directory_is_kept`, ignores the whole `docs/`
  directory instead, with the simulation returning the observed bytes of
  both ignored modes: the same stop, the same kept file.

**Classes and behavior**:

- `placement.destination(key, settings) -> str`, `check_gaps(history,
  settings)`, `Placement` (frozen: files, links, notices),
  `place(sections, settings, owned_sources) -> Placement`,
  `is_repartition(current, planned) -> bool`,
  `check_assembled(before, after, *, created, revised) -> None`,
  `preview_lines(placement_changes) -> tuple[str, ...]`.
- `provenance.ProvenanceRecord` (frozen: `archives`, `sections`),
  `ArchiveEntry`, `SectionBaseline` (frozen: `version`, `section_sha256`,
  `commit_list_offset`, `commit_list_lines`, `commit_list_sha256`),
  `read_record(bytes | None)`, `encode(record) -> bytes`,
  `normalized_sha256(content)`, `baseline_of(version, section:
  ComposedSection) -> SectionBaseline`, `classify_candidates(root, record,
  git) -> tuple[Candidate, ...]`, which treats a path with `tracked` false,
  ignored or not, as untracked, including a path covered by a returned
  directory record.

**Completion criteria**:

- The command printed by `pw scope day` reports the objective (`exit=0`) in
  the current effort scope.
- `rg -n 'rglob|os\.walk|glob\(' tools/release_workflow/changelog` finds only
  the single `docs/` listing in `provenance.py`.

#### Step 7 -- addendums for placement

Line-budget checkpoint:

- [ ] `tools/release_workflow/changelog/placement.py`: before 0; below-550 safe; ceiling <= 650; expected 360 (advisory).
- [ ] `tools/release_workflow/changelog/provenance.py`: before 0; below-550 safe; ceiling <= 650; expected 300 (advisory).
- [ ] `tests/unit/tools/release_workflow/changelog_support.py`: before about 260; below-550 safe; ceiling <= 650; expected +70 (advisory).
- [ ] New test files: before 0; ceiling <= 650; expected 280, 280, 220 and 260 (advisory).

Split guidance:

- If `changelog_support.py` passes 550, move the history and tag builders to
  `changelog_history_support.py`.

Full workflow timing run readiness:

- `ghog single` on the Step 7 test files, then the command printed by
  `pw scope day`.

Time-gated status for Step 7:

- No perf gate is affected; the status call count is asserted.

---

### Step 8. First render of missing history and explicit revision

#### Step 8 -- analysis and intent for first render and revision

Issues to address:

- A missing root cannot be rebuilt from tags, and a released section cannot
  be revised without overwriting editorial text.

Fix intent:

- `changelog/first_render.py`: one section per eligible release no source
  file holds, its date from the oldest annotated alias, its title and notes
  from the naming alias or the annotated alias (design Q27, Q32), its notes
  without the terminal trailer and `[valid]` line (design Q14).
- `changelog/revision.py`: locating the commit list from the baseline, the
  candidates of a changed or baseline-free section, the
  `--commit-list-lines` region, the replacement, the line differences for
  the preview and the new baseline.

Expected outcome:

- llm-shared's `v0.14.0` gives
  `## [v0.14.0] - 2026-11-12 - 2026-11-12 -- Groundhog Shares the Stopwatch`.
- An all-lightweight release stops the run naming it.
- A revision replaces only the recorded region while the section digest
  matches; otherwise it fails with status 2 and shows candidates as
  suggested ranges.

Step framing:

- Design link: "First render of missing history", "Explicit revision of a
  released section"; design decisions Q14 to Q16, Q27, Q32; requirement Q01,
  Q07.
- Execution checklist reference: [Shared execution command checklist for all
  v0.14.0 changelog-management steps](#shared-execution-command-checklist-for-all-v0140-changelog-management-steps).

#### Step 8 -- implementation for first render and revision

**Files involved**:

- `tools/release_workflow/changelog/first_render.py` (new, to be created).
- `tools/release_workflow/changelog/revision.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_first_render/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_first_render/test_changelog_first_render_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_revision/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_revision/test_changelog_revision_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_revision/test_changelog_revision_candidates_tdd.py` (new, to be created).

**Tests first**:

- First render: one render per missing release over its selector range; the
  heading always with `v`; the date as the calendar date in the tag's
  offset; the whole subject as title; notes without a final `Release
  tooling:` trailer and `[valid]` line, a `[valid]` inside prose kept; two
  refs with the same `tag_object` count as one annotation, with no notice,
  while two distinct tag objects whose messages or tagger dates differ give
  the notice naming both; annotated
  `0.13.0` with lightweight `v0.13.0` and the reverse (Q32); `0.13.0` of
  2025-10-06 and `v0.13.0` of 2026-12-01 with different messages (Q27, the
  notice naming both); equal instants in different offsets pick the naming
  alias; an annotation that lost its `#` lines restores no heading; an
  all-lightweight release fails; insertion into an existing archive newest
  first keeping every byte.
- Revision: digest match replaces the list at the recorded offset (also after
  a byte-preserving move); renamed group `Old` to `New` replaces the region;
  an editorial bullet inside the list, a quoted old list in the notes, and an
  editorial heading above the list each fail with status 2 and the expected
  candidates (recorded offset, digest matches); blank lines between groups
  and a bullet repeated in the notes give no false refusal; an empty fresh
  list removes the region; a baseline-free section proposes the candidate
  from the first matching group heading; `--commit-list-lines 40:40` inserts
  before line 40; a pending repartition refuses the revision; an identical
  result is unchanged; the new baseline is returned for the write.

**Classes and behavior**:

- `first_render.ReleaseMetadata` (frozen: `title`, `date`, `notes`,
  `notices`), `release_metadata(entry) -> ReleaseMetadata`,
  `trim_terminal_metadata(body) -> bytes`, `missing_releases(history,
  sections)`.
- `revision.CommitListRegion` (frozen: `path`, `start`, `end`),
  `locate(section, baseline, fresh) -> CommitListRegion` raising
  `RevisionNeedsRegion` with candidates, `parse_lines_option(text)`,
  `replace_region(section, region, fresh) -> bytes`,
  `line_differences(old, new) -> tuple[str, ...]`, `new_baseline(...)`.

**Completion criteria**:

- The command printed by `pw scope day` reports the objective (`exit=0`) in
  the current effort scope.
- `rg -n 'sha256' tools/release_workflow/changelog/revision.py` shows every
  digest taken through `provenance.normalized_sha256`.

#### Step 8 -- addendums for first render and revision

Line-budget checkpoint:

- [ ] `tools/release_workflow/changelog/first_render.py`: before 0; below-550 safe; ceiling <= 650; expected 230 (advisory).
- [ ] `tools/release_workflow/changelog/revision.py`: before 0; below-550 safe; ceiling <= 650; expected 320 (advisory).
- [ ] New test files: before 0; ceiling <= 650; expected 320, 300 and 280 (advisory).

Split guidance:

- None expected.

Full workflow timing run readiness:

- `ghog single` on the Step 8 test files, then the command printed by
  `pw scope day`.

Time-gated status for Step 8:

- No perf gate is affected.

---

### Step 9. Curated validation, links and lookup

#### Step 9 -- analysis and intent for curated mode

Issues to address:

- A hand-written changelog has no validation of headings, history,
  placement, order and links, and no lookup of a version's section.

Fix intent:

- `changelog/curated.py`: the six checks in the design's order, collecting
  every failure, the link parser (inline and reference links outside fences
  and code spans, used definitions only, relative destinations resolved after
  removing the fragment and percent-decoding), the lookup with LF output and
  the read-only release validation item 5 calls.

Expected outcome:

- Curated mode reads `version.txt`, the root and each existing declared
  archive and nothing else; it never prepares the artifact home, locks or
  provisions.
- workspace-halo as it is fails naming `0.0.19` to `0.0.1`, every file
  intact.

Step framing:

- Design link: "Curated validation" and its three subsections; requirement
  Q08, Q09, Q22, Q23.
- Execution checklist reference: [Shared execution command checklist for all
  v0.14.0 changelog-management steps](#shared-execution-command-checklist-for-all-v0140-changelog-management-steps).

#### Step 9 -- implementation for curated mode

**Files involved**:

- `tools/release_workflow/changelog/curated.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_curated/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_links_tdd.py` (new, to be created).

**Tests first**:

- Checks: a fenced `## 0.0.25` beside the real one; `## [0.0.25 notes`;
  an empty `## Unreleased` kept; `0.0.25-SNAPSHOT` without its section is a
  notice with status 0; duplicates, misplaced sections with their expected
  file, newest-first order; every failure collected in the design's order;
  release validation requires the release version's section even from a
  snapshot `version.txt`.
- Links: an archive linked only inside inline code, only by an unused
  definition, and by `[archive][old]` with its definition; absolute URLs,
  `/`, `\` and `C:` destinations refused; a `#fragment` and `%20` resolved; a
  file kept at an empty declared range checked both ways.
- Lookup: a CRLF file prints the section with LF, every other byte kept; a
  missing section fails naming the files searched.
- Isolation: the test's sentinel files (`changelog-header.md`, a rules file,
  `cliff.toml`) are never opened, and no artifact home is created.

**Classes and behavior**:

- `curated.validate(inputs, *, release_version=None) -> CuratedReport`
  (`checked`, `notices`), raising one `ChangelogError` listing every
  failure; `working_links(path, content) -> tuple[Link, ...]`;
  `lookup(inputs, version) -> bytes`.

**Completion criteria**:

- The command printed by `pw scope day` reports the objective (`exit=0`) in
  the current effort scope.
- `rg -n 'import' tools/release_workflow/changelog/curated.py` shows no import
  of `render`, `rules`, `legacy_rules`, `cliff_config` or a git-cliff module.

#### Step 9 -- addendums for curated mode

Line-budget checkpoint:

- [ ] `tools/release_workflow/changelog/curated.py`: before 0; below-550 safe; ceiling <= 650; expected 420 (advisory).
- [ ] New test files: before 0; ceiling <= 650; expected 300 and 240 (advisory).

Split guidance:

- If `curated.py` passes 550, move the link parser and resolver to
  `curated_links.py`.

Full workflow timing run readiness:

- `ghog single` on the Step 9 test files, then the command printed by
  `pw scope day`.

Time-gated status for Step 9:

- No perf gate is affected.

---

### Step 10. Planned changelog transition, preview acceptance and item 5's entry points

#### Step 10 -- analysis and intent for the transition

Issues to address:

- The pieces of Steps 3 to 9 are not assembled into one plan, confirmed,
  locked, replanned and written.

Fix intent:

- `changelog/planning.py`: one fresh read of every input, the generated plan
  (target section, first render, revision, placement, automatic `init` in
  memory after the preflight), the plan digest listing and the preview text.
- `changelog/preview_record.py`: `a.changelog-preview.local.json`, read and
  changed only under the operation lock, each change after reading it again.
- `changelog/transition.py`: the standalone flow of "Planning, locking and
  the confirmed plan" (first pass, brief lock reconciliation before a check
  failure, refusal, preview or prompt, prompt before the lock, lock for every
  run, evidence check, locked replan reusing unchanged renders, digest
  comparison, ordered writes through the shared transition), and the entry
  points item 5 calls.

Expected outcome:

- A run that ends before its transition writes no project file and leaves no
  lock record or evidence; only a non-interactive preview writes its private
  record.
- `--accept` writes only a replan whose digest equals the remembered one;
  otherwise status 1 with the new preview remembered.
- An empty plan under another operation's lock is status 1, never
  `unchanged`; an ordinary refresh runs git-cliff once.

Step framing:

- Design link: "Target flow of the changelog commands", "Commands, operation
  tokens and options" (`--accept` and the record), "The changelog transition
  and its write set", "Reuse by item 5's release lifecycle"; design decisions
  Q01, Q24, Q25, Q29, Q30, Q31; requirement Q11, Q19.
- Execution checklist reference: [Shared execution command checklist for all
  v0.14.0 changelog-management steps](#shared-execution-command-checklist-for-all-v0140-changelog-management-steps).

#### Step 10 -- implementation for the transition

**Files involved**:

- `tools/release_workflow/changelog/planning.py` (new, to be created).
- `tools/release_workflow/changelog/preview_record.py` (new, to be created).
- `tools/release_workflow/changelog/transition.py` (new, to be created).
- `tests/unit/tools/release_workflow/changelog_support.py` (existing, to be updated).
- `tests/unit/tools/release_workflow/test_changelog_planning/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_transition/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_transition_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_acceptance_flow_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_lifecycle_tdd.py` (new, to be created).

**Tests first**:

- Planning: two runs on unchanged inputs give the same plan and digest, the
  notes once; an earlier hash-bearing unreleased heading replaced; another
  version's unreleased section dropped and named; the digest listing has one
  tab-separated line per path in byte order with `absent` where due; the
  automatic `init` converts or creates the starter after the preflight and
  joins the write set; a rerun on the tagged HEAD with the rules file present
  plans nothing; the preview lines start with `preview: confirmation needed`
  and end with `end of preview`, with no digest anywhere.
- Planning PBT: the digest is independent of the order paths are planned in
  and changes with any byte of any captured or new content.
- Transition, standalone: an ordinary refresh with unchanged inputs between
  the passes provisions once and renders once; the class order (created
  archives, replaced archives, root, rules file, provenance record, deleted
  archives); a failure after the first write restores the whole set,
  including a rules file the automatic `init` created; the cleanup failure
  after the boundary; the empty plan under another lock is status 1.
- Acceptance flow: non-interactive preview without `--accept` (status 1,
  record written under the lock, no project file); `--accept` after an
  unchanged preview writes and removes the record; the root edited before
  the first plan or between the first plan and the lock (status 1, new
  preview remembered, an immediate `--accept` writes it); `.release.ini`
  ranges changed between the passes; `--accept` with no record; contention
  during a would-be preview (no stdout, no record); a fresh checkout's
  preview creates only the home's `.gitignore` and the record; two flows in
  one checkout (Q30); a check failure between a preview and `--accept`; the
  interactive yes then a change before the lock; the prompt shown with no
  lock held; redirected stdin without `--non-interactive` (a context built
  with `stdin_console=False`) never calls `confirm` and gives the
  non-interactive preview; leftover evidence of either domain replacing an
  early check failure or a preview with the evidence diagnostic.
- Configuration edit across both passes (design acceptance row "Project
  `cliff.toml` edited after validation and before git-cliff starts"), in
  `test_changelog_acceptance_flow_tdd.py`, each editing the project
  `cliff.toml` after the first pass validated it and before its first fake
  child starts:
  `test_renamed_group_between_passes_stops` renames an output group: the
  first child reads the captured copy, the locked pass validates and copies
  again, reuses no render and renders with the new bytes; the confirmed plan
  stops with status 1, the new preview printed and remembered, no project
  file written; `test_comment_edit_between_passes_keeps_confirmation` adds
  only a comment: the locked pass renders again, the planned bytes and digest
  match, and the confirmed plan is written.
- Lifecycle: planning with a captured release date gives the released
  heading and exposes the exact write and delete set; apply with a held lock
  verifies it, never acquires or releases it, keeps lifecycle evidence and
  returns a restore handle; a pending repartition at release fails with the
  preview; curated release validation and the rules transition reader are
  read-only.

**Classes and behavior**:

- `planning.ChangelogInputs` (frozen: every input's bytes or absence, the
  history, reservations, candidate status, settings), `read_inputs(context,
  *, fresh_settings)`, `ChangelogPlan` (frozen: `writes:
  tuple[PlannedWrite, ...]`, `created`, `revised`, `moved`, `dropped`,
  `renders`, `notices`, `needs_confirmation`), `plan_generated(inputs,
  request, renderer) -> ChangelogPlan`, `plan_digest(plan) -> str`,
  `preview_text(plan) -> str`.
- `preview_record.PreviewRecord` (frozen: `digest`, `created`),
  `read_record(prepared)`, `write_record(prepared, record)`,
  `remove_record(prepared, *, digest)`.
- `transition.ChangelogRequest` (frozen: `version`, `revision`, `lines`,
  `accept`, `interactive`), `run_changelog(context, request, ports) ->
  ChangelogResult`, `plan_release_changelog(context, *, version,
  release_date) -> ChangelogPlan`, `apply_release_changelog(plan, *,
  lifecycle) -> ManagedResult`, `validate_curated_release(context, version)`,
  `release_rules(context)`.

**Completion criteria**:

- The command printed by `pw scope day` reports the objective (`exit=0`) in
  the current effort scope.
- `rg -n 'print\(|sys\.stdout' tools/release_workflow/changelog` finds no
  output outside the command layer of Step 12.
- `rg -n 'digest' tools/release_workflow/changelog/planning.py` shows the
  digest absent from `preview_text`.

#### Step 10 -- addendums for the transition

Line-budget checkpoint:

- [ ] `tools/release_workflow/changelog/planning.py`: before 0; below-550 safe; ceiling <= 650; expected 470 (advisory).
- [ ] `tools/release_workflow/changelog/preview_record.py`: before 0; below-550 safe; ceiling <= 650; expected 110 (advisory).
- [ ] `tools/release_workflow/changelog/transition.py`: before 0; below-550 safe; ceiling <= 650; expected 420 (advisory).
- [ ] `tests/unit/tools/release_workflow/changelog_support.py`: before about 330; below-550 safe; ceiling <= 650; expected +80 (advisory).
- [ ] New test files: before 0; ceiling <= 650; expected 320, 70, 320, 470 and 240 (advisory).

Split guidance:

- If `planning.py` passes 550, move the input reading to
  `changelog/inputs.py` and keep the plan assembly.
- If `test_changelog_acceptance_flow_tdd.py` passes 550, split the evidence
  reconciliation cases into `test_changelog_evidence_flow_tdd.py`.

Full workflow timing run readiness:

- `ghog single` on the Step 10 test files with `test_managed_transition` and
  `test_operation_lock`, then the command printed by `pw scope day`.

Time-gated status for Step 10:

- No perf gate is affected; render and provisioning counts are asserted.

---

### Step 11. Parity recordings and the membership check

#### Step 11 -- analysis and intent for parity

Issues to address:

- No recording shows that the engine reproduces the legacy root output apart
  from listed differences, or that git-cliff renders exactly the selector's
  commits under the engine's arguments.

Fix intent:

- `changelog_parity_recorder.py`, run by hand: builds the snapshot histories
  of the requirement with item 3's fast-import fixture and llm-shared's
  inputs at a fixed commit whose `version.txt` holds a snapshot; runs
  `update-changelog.sh latest` unchanged with `PRGS` pointing at a directory
  whose `git-cliffs/current/git-cliff.exe` is the pinned 2.14.2; records the
  engine's git-cliff output for each exact argument vector; records the
  membership check: on a fixture with markers on both sides of the baseline,
  an unvalidated engine release, a merged branch and a project `cliff.toml`
  setting the four tag keys, the rendered commits equal `git rev-list` of the
  range after the commit groups, with the default and with each accepted
  ordering key.
- Frozen llm-shared inputs (pending Q03): the full commit ID
  `cb525363238b242ee1e5f189b1b762d4fb309f06`, plus every tag ref the
  recorder's clone holds, each with its object ID and peeled commit, written
  to `index.json`. A later tag alias or moved tag changes the input of both
  pipelines, so the recorder builds its clone with exactly those refs and
  the replay test refuses an index whose ref list is missing.
- `test_changelog_parity/`: replays the recordings through the fake starter
  and compares the engine's root-only output with the legacy output byte for
  byte, apart from the differences listed in the validation plan.

Expected outcome:

- The committed recordings carry each file's SHA-256, the recording date and
  the source digests; a stale digest fails the replay test.
- Every difference is one of the design's intentional differences, listed
  with its reason in the validation plan before it is accepted.

Step framing:

- Design link: "Parity with dev_workflow on frozen inputs", "Testing approach
  under the process-free policy"; requirement Q18 and "Snapshot histories
  each switched reader is tested on".
- Execution checklist reference: [Shared execution command checklist for all
  v0.14.0 changelog-management steps](#shared-execution-command-checklist-for-all-v0140-changelog-management-steps).

#### Step 11 -- implementation for parity

**Files involved**:

- `tests/unit/tools/release_workflow/changelog_parity_recorder.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_parity/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_parity/test_changelog_parity_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_parity/test_changelog_membership_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_parity/recorded/index.json` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_parity/recorded/` input, legacy and git-cliff output files (new, to be created).
- `.gitattributes` (existing, to be updated).

**Tests first**:

- Parity replay: for each frozen input, the root-only output equals the
  recorded legacy output apart from the listed differences (the hash-free
  heading and the untagged stable form, marker and unvalidated ranges, the
  two llm-shared rules applied only to generated content, a converted `\N`,
  removed `sed` fragments); the group order and labels of `### 🔨 Build`
  match `sed`'s bytes.
- Membership replay: after the commit-group and skip policy, the recorded
  rendered commit identities equal the recorded `rev-list` identities with
  multiplicity (a count per commit, not a set), for the default
  and each ordering key; order is checked separately, as the ordered
  sequence of each recording against the default's: on this fixture only
  `sort_commits` changes it (design acceptance row with `topo_order` and
  `sort_commits`).
  `test_changelog_membership_tdd.py::test_duplicated_entry_fails` replays a
  rendered output with one entry repeated: its set equals the range, and the
  check still fails naming the repeated commit.
- Index: every recorded file is listed with its SHA-256; the recorder's
  source digests match `render.py`, `compose.py`, `rules.py` and the default
  `cliff.toml`. Each source digest is the SHA-256 of the source read with
  CRLF as LF, the same rule as the Perl corpus, so the replay passes on LF
  and CRLF checkouts alike; a test feeds both forms of one source. The
  recorded outputs themselves stay raw, protected by the `-text` entry.

**Classes and behavior**:

- `changelog_parity_recorder.main(argv)`: `--output <dir>`; builds inputs in
  a temporary directory outside the repository, provisions 2.14.2 through
  item 3, runs bash and the engine argument vectors, writes the files and
  `index.json` (the frozen commit, the tag refs with object IDs and peeled
  commits, file digests, LF-normalized source digests, the recording date);
  records no absolute path, user name or host name.
- `.gitattributes`: `tests/unit/tools/release_workflow/test_changelog_parity/recorded/** -text`,
  so recorded bytes stay exact on every checkout.

**Completion criteria**:

- The command printed by `pw scope day` reports the objective (`exit=0`) in
  the current effort scope.
- `rg -n '[A-Za-z]:[\\/]|/Users/|/home/' tests/unit/tools/release_workflow/test_changelog_parity`
  finds no absolute path.
- The validation plan lists every observed difference with its reason.

#### Step 11 -- addendums for parity

Line-budget checkpoint:

- [ ] `tests/unit/tools/release_workflow/changelog_parity_recorder.py`: before 0; below-550 safe; ceiling <= 650; expected 420 (advisory).
- [ ] New test files: before 0; ceiling <= 650; expected 280 and 230 (advisory).

Split guidance:

- If the recorder passes 550, move the history builders to
  `changelog_parity_inputs.py`.

Full workflow timing run readiness:

- The recorder once by hand, then `ghog single` on the Step 11 test files,
  then the command printed by `pw scope day`.

Time-gated status for Step 11:

- No perf gate is affected; the recordings load once per module.

---

### Step 12. Commands, aliases, integrated acceptance and documentation

#### Step 12 -- analysis and intent for commands and rollout

Issues to address:

- `changelog` and `fixes` are not shipped operations; `--accept` and
  `--commit-list-lines` do not parse; no alias fragment or reference page
  exists.

Fix intent:

- `cli.py`: the two handlers with token validators, the two options, and a
  per-handler allowance so every other handler rejects them.
- `invocation.py`: the request carries `accept` and `commit_list_lines`.
- `changelog/commands.py`: the `changelog` handler with the output contract
  and statuses; `changelog/fixes_command.py`: `init`, `convert`, `dry-run`
  and the curated plain-language notices.
- `bin/changelog.doskey`: the `uc` and `uvf` lines.
- `wiki/reference/changelog-management.md` and the reference pages that list
  commands and aliases.
- `test_changelog_acceptance/`: the design's acceptance matrix end to end
  through `cli.main` with the simulation and the fake starter.

Expected outcome:

- Every design acceptance row passes, mapped below; every failure message has
  the shape what, where, why and what to type.
- The documentation points authors to `version.txt` for release notes and to
  fix rules for wording corrections (requirement Q06).

Step framing:

- Design link: "Command surface of changelog management", "The uc and uvf
  aliases", "fixes init, convert and dry-run", "Acceptance cases for the
  changelog-management design"; design decisions Q01 to Q03, Q22;
  requirement acceptance criteria AC1 to AC7.
- Execution checklist reference: [Shared execution command checklist for all
  v0.14.0 changelog-management steps](#shared-execution-command-checklist-for-all-v0140-changelog-management-steps).

#### Step 12 -- implementation for commands and rollout

**Files involved**:

- `tools/release_workflow/cli.py` (existing, to be updated).
- `tools/release_workflow/invocation.py` (existing, to be updated).
- `tools/release_workflow/changelog/commands.py` (new, to be created).
- `tools/release_workflow/changelog/fixes_command.py` (new, to be created).
- `tools/release_workflow/changelog/__init__.py` (existing, to be updated).
- `bin/changelog.doskey` (new, to be created).
- `wiki/reference/changelog-management.md` (new, to be created).
- `wiki/reference/aliases-and-launchers.md` (existing, to be updated).
- `wiki/reference/automation-and-direct-invocation.md` (existing, to be updated).
- `wiki/reference/templates.md` (existing, to be updated: the starter rules template).
- `wiki/README.md` (existing, to be updated).
- `tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py` (existing, to be updated).
- `tests/unit/tools/release_workflow/test_invocation/test_invocation_tdd.py` (existing, to be updated).
- `tests/unit/tools/release_workflow/test_changelog_commands/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_commands/test_changelog_commands_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_fixes_command/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_fixes_command/test_changelog_fixes_command_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_acceptance/__init__.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_generated_acceptance_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_archive_acceptance_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_curated_acceptance_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_rules_acceptance_tdd.py` (new, to be created).
- `tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_recovery_acceptance_tdd.py` (new, to be created).

**Tests first**:

- CLI: `changelog`, `changelog latest`, `changelog v0.13.0`, `changelog
  0.13.0`, `fixes init|convert|dry-run` parse; a snapshot token, a malformed
  version, an extra token and an unknown operation fail with status 2 before
  any read; `--accept` and `--commit-list-lines 40:41` reach the handler;
  either option on `versions` fails with status 2; `--commit-list-lines` on
  anything but a revision fails before any read; `--accept` on a run with
  nothing to confirm is a notice.
- Commands: `created`, `replaced` and `deleted` records then `rendered
  <version> range=<range> commits=<n>`; `unchanged`; the complete preview on
  stdout first line to last; curated `valid` with the count; the lookup text;
  every notice and failure on stderr; statuses 0 to 3 per the design's table.
- Fixes command: `created .changelog-fixes.toml` or `unchanged`; `convert`
  over an existing TOML (status 2); dry-run report and its two statements;
  the three curated notices word for word with `unchanged` on stdout for
  `init` and `convert`, no rules or changelog file read; curated `convert`
  over an existing TOML fails with status 2.
- Acceptance: every row of the design's acceptance table, grouped by file as
  the ownership map below shows, through `cli.main` with the repository
  simulation, the fake starter and `tmp_path`.

**Classes and behavior**:

- `cli.Handler` gains `options: frozenset[str] = frozenset()`;
  `SHIPPED_HANDLERS` adds `changelog` and `fixes`; `_parse` adds `--accept`
  (store true) and `--commit-list-lines` (append, single).
- `invocation.InvocationRequest` gains `accept: bool` and
  `commit_list_lines: str | None`.
- `commands.validate_changelog(tokens)`, `ChangelogCommand.__call__(context)
  -> OperationResult`; `fixes_command.validate_fixes(tokens)`,
  `FixesCommand.__call__(context) -> OperationResult`.
- `bin/changelog.doskey`: `uc="%LLM_SHARED_DIR%\bin\release_alias.bat" changelog $*`
  and the same line for `uvf`.

**Completion criteria**:

- The command printed by `pw scope day` reports the objective (`exit=0`) in
  the current effort scope; then `scope day --full=cov` reports 100%
  coverage of the new and changed production modules.
- `rg -n 'uv=|uvr=' bin/changelog.doskey` finds nothing.
- `rg -n 'sha256|digest' wiki/reference/changelog-management.md` finds no
  digest shown to a reader.
- markdownlint and cSpell pass on the new and changed Markdown files.

#### Step 12 -- addendums for commands and rollout

Line-budget checkpoint:

- [ ] `tools/release_workflow/cli.py`: before 176; below-550 safe; ceiling <= 650; expected +45 (advisory).
- [ ] `tools/release_workflow/invocation.py`: before 202; below-550 safe; ceiling <= 650; expected +15 (advisory).
- [ ] `tools/release_workflow/changelog/commands.py`: before 0; below-550 safe; ceiling <= 650; expected 260 (advisory).
- [ ] `tools/release_workflow/changelog/fixes_command.py`: before 0; below-550 safe; ceiling <= 650; expected 200 (advisory).
- [ ] `tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py`: before 201; below-550 safe; ceiling <= 650; expected +70 (advisory).
- [ ] New test files: before 0; ceiling <= 650; expected 300, 240, 450, 450, 300, 260 and 300 (advisory).

Split guidance:

- An acceptance file passing 550 splits by requirement criterion into a
  further `test_changelog_<criterion>_acceptance_tdd.py`.

Full workflow timing run readiness:

- `ghog single` on the Step 12 test files, then the command printed by
  `pw scope day`, then `scope day --full=cov`.

Time-gated status for Step 12:

- No perf gate is affected.

---

## Acceptance ownership map for v0.14.0 changelog-management

AC1 to AC7 number the requirement's acceptance criteria as the design does:
generated mode (AC1), headings and ranges (AC2), archives (AC3), curated mode
(AC4), fix rules (AC5), git-cliff preflight (AC6), writes and parity (AC7).

| Design acceptance rows | Requirement | Unit proof | End-to-end proof |
| --- | --- | --- | --- |
| Repeated `uc`, hash-bearing heading replaced, untagged heading, cases 2 and 3 refusals, tag on HEAD unchanged | AC1, AC2 | Steps 4, 6, 10 | `test_changelog_generated_acceptance_tdd.py` |
| Marker below and on HEAD, unvalidated engine release, project tag settings, `limit_commits`, `include_paths` | AC2 | Steps 1, 6 | generated acceptance; Step 11 membership recording |
| Release history on chained, merged-parallel and untagged-commit histories (foundation row `tags.py`) | AC2 | Step 1 (`test_release_history_tdd.py`) | generated acceptance |
| Project `cliff.toml` edited after validation and before git-cliff starts (renamed group, comment only) | AC2 | Step 6 `test_first_child_reads_captured_copy`; Step 10 `test_renamed_group_between_passes_stops`, `test_comment_edit_between_passes_keeps_confirmation` | generated acceptance |
| Project ordering keys (`topo_order`, `sort_commits`): same commits, counted with multiplicity | AC2 | Step 11 `test_duplicated_entry_fails` | Step 11 membership replay |
| Duplicate released sections, bad heading, preamble line, span layouts, missing line ending | AC1, AC2, AC3 | Steps 3, 4 | generated and archive acceptance |
| Revision rows (baseline, renamed group, move, editorial edits, no baseline, `--commit-list-lines`, `40:40`, pending repartition) | AC1 | Step 8 | generated acceptance |
| Split interactive and non-interactive, `--accept` rows, contention, fresh checkout, two flows, failure then `--accept`, ranges changed, no digest | AC3 | Steps 7, 10 | `test_changelog_archive_acceptance_tdd.py` |
| Ownership rows (unlisted, staged edit, CRLF, changed by commit, recreated by hand, recreated at an ignored untracked path), first render with an archive, gap, missing `recent-from`, missing link back, lightweight-only release | AC1, AC3 | Steps 1, 7, 8 | archive acceptance |
| First render titles, notes, aliases (Q27, Q32), cleaned annotations | AC1 | Step 8 | generated acceptance |
| Curated rows (fence, bad heading, `Unreleased`, snapshot notice, workspace-halo, links, lookup) | AC4 | Step 9 | `test_changelog_curated_acceptance_tdd.py` |
| Rule rows (draft-name rule, `é+`, `\Z`, `=>` line, `\1`, both files, invalid group, existing TOML, curated `fixes`) | AC5 | Step 5 | `test_changelog_rules_acceptance_tdd.py` |
| 32-rule consumer conversion (requirement Q18) | AC5, AC7 | Step 5 `test_changelog_consumer_constructs_tdd.py` | Step 5 private conversion run (non-identifying outcome only; pending while unavailable) |
| Provisioning failure, curated without git-cliff, release reader, tagged-HEAD and repartition rules file creation | AC6 | Steps 6, 10 | generated and rules acceptance |
| Injected write and restore failures, leftover evidence of either domain, rules file then render failure, empty plan under lock, mixed endings, open fences | AC7 | Steps 2, 3, 10 | `test_changelog_recovery_acceptance_tdd.py` |
| llm-shared frozen inputs, root only | AC7 | Step 11 | Step 11 parity replay |

---

## Planning risk pass and rollout order for v0.14.0 changelog-management

The steps are sequential: Steps 1 and 2 extend the foundation; Steps 3 to 9
build pure changelog functions on it, each tested alone; Step 10 assembles
them into the transition; Step 11 records parity on the assembled planner;
Step 12 exposes the commands. Every step passes its own gate without a
placeholder module for a later step, and no step is reachable from a command
before Step 12.

Implementation risks found by the second pass:

- **Version evidence bytes**: the shared manifest must encode a version
  manifest exactly as item 2 does; the `action` member is written only for
  `create` and `delete`, and a byte comparison test guards it (Step 2).
- **Re-exported names**: version tests import from `version_evidence` and
  `version_transition`; every name they use stays importable there, and the
  Step 2 completion check proves no version test file changed.
- **Q31 widens `versions set`**: after Step 2, a leftover changelog evidence
  directory stops `versions set`; nothing writes such evidence before Step 10,
  so the change is observable only through tests until then.
- **Configuration takes effect early**: registering the changelog schema in
  Step 1 makes an invalid `[changelog]` fail every engine command; no
  consumer declares one yet, and llm-shared declares none until item 8.
- **Byte patterns and Perl**: the corpus is recorded with Git for Windows'
  Perl; its version is part of the recording, and a construct where the two
  differ is refused before Step 10's automatic `init` can write a converted
  file.
- **Bytes and text boundaries**: spans and rules stay bytes end to end;
  decoding happens only to check grammars and to build messages, so CRLF and
  non-ASCII content are never normalized by accident.
- **Temporary configuration copy**: the private directory is created outside
  the project and removed in a `finally`, so a failed pass never leaves it
  behind and git-cliff never reads a project file.
- **Prompt before lock**: the interactive prompt runs with no lock held; the
  brief lock before it only reconciles evidence, and tests assert that the
  lock record is absent while the prompt is shown.
- **Git status cost**: the ownership check makes one status call only when a
  candidate exists; tests count calls on the simulation.
- **Status absence is not proof by default**: ordinary `git status` omits a
  clean tracked file and an ignored one alike, and `status.showUntrackedFiles`
  can hide untracked files; `path_status` passes `--untracked-files=all` and
  `--ignored=traditional`, which names an ignored candidate even when its
  whole directory is ignored (the matching mode returns only `docs/`), and a
  returned directory record covers its descendants, so only a clean tracked
  candidate prints no line.
- **History needs the commit graph**: the tag listings cannot tell a chain
  from merged parallel releases, nor count untagged commits; the history
  answers `select_range` from one `rev-list --parents` listing instead of
  reimplementing its rule (pending Q13, a design amendment). Its Python work
  grows with the number of releases times the graph size, not linearly; see
  the complexity section.
- **Recorded files on CRLF checkouts**: the parity recordings are marked
  `-text` in `.gitattributes`, as item 3's bundle is; the Python and TOML
  sources they are checked against are digested with CRLF read as LF.

Roll out by keeping every legacy path unchanged: `update-changelog.sh`,
`uc` from `senv.doskey` and the Perl step stay as they are until items 7 and 8
switch them; `bin/changelog.doskey` is loaded by no `senv` file in this item.
No private path or sensitive term is needed by any planned file, fixture or
recording.

## Open questions for the v0.14.0 changelog-management implementation plan

### Q01: Module layout of the shared managed-file transition

Question description: Step 2 moves the evidence format and the write, verify
and restore mechanism out of the version domain so the changelog can create
and delete files (design Q23). The plan creates `managed_evidence.py` and
`managed_transition.py` and keeps `version_evidence.py` and
`version_transition.py` as a thin version layer re-exporting every public
name the version tests import. Another layout would change fewer files or
fewer imports.

#### BBQ for Q01

Two cooks now share one grill that used to belong to the burger cook. The
grill can stay in the burger station with a sign saying the sausage cook may
use it, move to a shared spot with the burger station keeping a small
pointer to it, or both stations can get one merged station.

In this picture: the grill is the evidence and restoration mechanism, the
burger station is `version_evidence.py` and `version_transition.py`, the
sausage cook is the changelog transition, and the pointer is the re-export
layer that keeps item 2's imports working.

#### Options for Q01

- Option A: two new shared modules, `managed_evidence.py` and
  `managed_transition.py`, with the version modules kept as a thin layer that
  re-exports the moved names.
  - pro: each module has one job and a neutral name; every version test runs
    unchanged; each file stays near 350 lines.
  - con: two more modules and a re-export layer to read.
- Option B: generalize `version_evidence.py` and `version_transition.py` in
  place and let the changelog import from them.
  - pro: no new module; fewer files changed in Step 2.
  - con: the changelog depends on modules named after another domain;
    `version_transition.py` would grow toward the 550 band.
- Option C: one shared module `managed_transition.py` holding evidence and
  transition together.
  - pro: one place to read for the whole mechanism.
  - con: about 700 lines, over the 650 ceiling, so it would need a split
    anyway.

#### Recommended option for Q01 (with arguments for this choice)

Option A: it gives the shared mechanism neutral names, keeps every file far
below the ceiling, and the re-export layer is what lets Step 2 prove that no
version test file changed.

#### Answer to Q01: option A (with reason why it must be accepted as the answer)

Option A: it is the only layout that both keeps item 2's tests untouched and
stays below the line budget without a later split.

User decision: confirmed — option A, chosen by the user on 2026-12-03: Step 2
creates `managed_evidence.py` and `managed_transition.py` for the shared
evidence and the write, verify and restore mechanism, and keeps
`version_evidence.py` and `version_transition.py` as a thin version layer that
re-exports every public name item 2's tests import, with version-domain
wrappers for `allocate` and `find_evidence`, so no version test file changes.
No user comment. The round 3 reviewer also recommended A.

### Q02: Evidence manifest entries for created and deleted files

Question description: a changelog transition records, for each path, whether
it is created, replaced or deleted. Item 2's version manifest has file
entries with `path`, `sha256`, `exists` and `copy`, and the design requires
the version evidence format to stay unchanged. The plan adds an `action`
member only when it is `create` or `delete`.

#### BBQ for Q02

A delivery slip lists parcels to swap. Now some parcels are new and some are
to be taken away. The slip can get a note only on those lines, every line can
get a new column with a new slip version, or the new jobs can use a different
slip.

In this picture: the slip is the evidence `manifest.json`, a line is a file
entry, the note is the optional `action` member, the new slip version is a
manifest `version` 2, and the different slip is a separate changelog manifest
class.

#### Options for Q02

- Option A: an optional `action` member written only for `create` and
  `delete`; absent means `replace`.
  - pro: a version manifest stays byte for byte what item 2 writes; one
    decoder for both domains.
  - con: a reader must know that absence means `replace`.
- Option B: manifest `version` 2 with `action` on every entry, for both
  domains.
  - pro: every entry is explicit.
  - con: changes the version evidence format that the design keeps
    unchanged; item 2's evidence tests would change.
- Option C: a separate manifest class for the changelog domain.
  - pro: no change at all to the version format.
  - con: two decoders and two leftover-evidence readers, while Q31 needs one
    check over both prefixes.

#### Recommended option for Q02 (with arguments for this choice)

Option A: it keeps the version format exactly as the design requires and
still lets one leftover-evidence check read both domains.

#### Answer to Q02: option A (with reason why it must be accepted as the answer)

Option A: a byte comparison test proves the version manifest unchanged, and
the shared decoder serves the both-prefix check of design Q31.

User decision: confirmed — option A, chosen by the user on 2026-12-03: an
optional `action` member, `"action": "create"` or `"action": "delete"`, is
written only for created and deleted files; an entry without it is a replaced
file, so a version manifest stays byte for byte what item 2 writes, and one
decoder reads both domains for the design Q31 check. Comment: before
choosing, the user asked what "action member" means; the notion is now
explained in "Confirmed technical facts for v0.14.0 plan viability" and in the
design's "Recovery evidence, ordered writes and restoration". The round 3
reviewer also recommended A.

### Q03: Frozen llm-shared commit for the parity recording

Question description: the design leaves to the plan the choice of
"llm-shared's inputs at a fixed commit whose `version.txt` holds a snapshot"
for the root-only parity comparison. Candidates on this branch:
`cb525363` (`0.14.0-SNAPSHOT`, a hash-bearing unreleased heading, 238
commits after `v0.13.0`) and `5a5d9737` (`0.13.0-SNAPSHOT`, 142 commits after
`v0.12.0`).

#### BBQ for Q03

To check that a new oven bakes like the old one, both bake the same frozen
dough. The dough can come from the latest big batch, from an older smaller
batch, or be mixed fresh today.

In this picture: the oven is the engine, the old oven is
`update-changelog.sh`, the dough is the llm-shared inputs at one commit
(`CHANGELOG.md`, the header, `version.txt`, `.changelog.fixes` and tags), the
latest big batch is `cb525363`, the older batch is `5a5d9737`, and the fresh
mix is a new snapshot commit made for the recording.

#### Options for Q03

- Option A: `cb525363`, the `prepare for v0.14.0 release` commit.
  - pro: the latest real snapshot state, with the hash-bearing heading the
    engine replaces, notes headings such as `### Key changes`, and the
    largest range (238 commits) for group order and labels.
  - con: one commit before the `v0.14.0` tag, so its range ends just before
    a release; a larger recording.
- Option B: `5a5d9737`, the `prepare for v0.13.0 release` commit.
  - pro: a smaller range and recording.
  - con: an older state with fewer commit types exercised.
- Option C: a new snapshot commit made on a throwaway branch from the
  current HEAD.
  - pro: the newest content.
  - con: not a commit anyone can check out from history; the recording would
    depend on a private branch.

#### Recommended option for Q03 (with arguments for this choice)

Option A: it is a real, reachable commit with every feature the comparison
must show (hash-bearing heading, notes, a large mixed range), and anyone can
rerun the recorder on it.

#### Answer to Q03: option A (with reason why it must be accepted as the answer)

Option A: the comparison is only worth its cost on the richest real input,
and `cb525363` is the richest snapshot state in history.

User decision: confirmed — option A, chosen by the user on 2026-12-03: Step 11
freezes llm-shared's inputs at `cb525363238b242ee1e5f189b1b762d4fb309f06`
(`chore(release): prepare for v0.14.0 release`, `0.14.0-SNAPSHOT`, 238
commits after `v0.13.0` covering nine commit types, one commit before the
`v0.14.0` tag), with every tag ref of the recorder's clone written to
`index.json` with its object ID and peeled commit. No user comment. The round
3 reviewer also recommended A.

### Q04: Location of the two by-hand recorders

Question description: the Perl differential corpus (Step 5) and the parity
recorder (Step 11) run Perl, bash, Git and git-cliff by hand, outside pytest.
The plan places them in `tests/unit/tools/release_workflow/` as
`changelog_perl_corpus.py` and `changelog_parity_recorder.py`, with their
recordings in the test leaves, as item 3's plan decision Q07 did for its
native check recorder.

#### BBQ for Q04

A lab keeps a reference scale that is used once a year to calibrate the
shop scales. It can sit in the lab, on the shop floor, or in the storeroom of
old tools.

In this picture: the reference scale is the recorder, the lab is the test
tree, the shop floor is the shipped engine package
`tools/release_workflow/changelog/`, and the storeroom is
`tools/dev_workflow/`.

#### Options for Q04

- Option A: test-side helper modules run by hand, recordings in the test
  leaves that replay them.
  - pro: no process-starting code in the shipped engine; follows item 3's
    Q07; the replay tests sit beside their data.
  - con: a module in the test tree that pytest never runs.
- Option B: engine modules under `tools/release_workflow/changelog/`.
  - pro: next to the code they record.
  - con: ships process-starting code to every consumer and needs coverage
    that only fakes could give.
- Option C: scripts in `tools/dev_workflow/`.
  - pro: beside the legacy pipeline they call.
  - con: item 8 removes that pipeline; the recorders would move again.

#### Recommended option for Q04 (with arguments for this choice)

Option A: it keeps the shipped engine free of Perl and bash calls and repeats
a placement the umbrella already accepted.

#### Answer to Q04: option A (with reason why it must be accepted as the answer)

Option A: the recorders serve llm-shared's own development only, so they
belong with the tests that read their recordings.

User decision: confirmed — option A, chosen by the user on 2026-12-03:
`changelog_perl_corpus.py` (Step 5) and `changelog_parity_recorder.py`
(Step 11) are test-side modules in `tests/unit/tools/release_workflow/`, run
by hand outside pytest, with their recordings in the test leaves that replay
them, as item 3's `git_cliff_native_checks.py`; the shipped engine never
starts Perl or bash. No user comment. The round 3 reviewer also recommended
A.

### Q05: Location of the closed git-cliff key set

Question description: the design records the accepted `cliff.toml` tables and
keys "beside item 3's manifest" and changes them only with a new pin. The
plan adds `tools/release_workflow/git_cliff/config_keys.py`, a table keyed by
pin version.

#### BBQ for Q05

A permit lists which tools a contractor may bring. It can be a separate
sheet stapled next to the contract, a page inside the sealed inspection
folder, or a line written into the contract itself.

In this picture: the permit is the closed key set, the contract is
`git_cliff/manifest.py` with its `AdmittedPin` records, the sealed folder is
the reviewed bundle `git_cliff/bundles/2.14.2/` whose file digests
`bundle.json` records, and the stapled sheet is `config_keys.py`.

#### Options for Q05

- Option A: `git_cliff/config_keys.py`, a Python table keyed by pin.
  - pro: beside the manifest as the design says; imported without file IO;
    a new pin adds one entry.
  - con: one more small module.
- Option B: a JSON file in `git_cliff/bundles/2.14.2/`.
  - pro: kept with the pin's evidence.
  - con: changes the reviewed bundle's file set, whose digests and review
    binding item 3 recorded; needs a file read.
- Option C: a field of `AdmittedPin` in `manifest.py`.
  - pro: one record per pin.
  - con: mixes configuration policy into the download identity record and
    grows a module every provisioning call imports.

#### Recommended option for Q05 (with arguments for this choice)

Option A: it matches the design's placement without touching item 3's
reviewed evidence or its manifest record.

#### Answer to Q05: option A (with reason why it must be accepted as the answer)

Option A: the key set changes with the pin, like the manifest, but is read
only by the changelog, so a separate table beside it is the clean fit.

User decision: confirmed — option A, chosen by the user on 2026-12-03: the
closed key set is `tools/release_workflow/git_cliff/config_keys.py`, a Python
table `ACCEPTED_KEYS` keyed by pin version, beside item 3's `manifest.py`;
item 3's reviewed bundle and its `AdmittedPin` record stay unchanged, and a
new pin adds one entry. No user comment. The round 3 reviewer also
recommended A.

### Q06: Size of Step 10

Question description: Step 10 holds `planning.py`, `preview_record.py`,
`transition.py` and item 5's entry points, with about 1350 lines of new tests,
the largest step of the plan and the one with the most side effects (preview
record, brief lock, prompt, locked replan, ordered writes).

#### BBQ for Q06

A builder must install the plumbing and also turn on the water. Doing both in
one visit is quicker to book, but a leak is harder to trace; two visits let
the inspector check the pipes dry before the water runs.

In this picture: the plumbing is the pure planning (inputs, plan, digest,
preview text, preview record), turning on the water is the locked flow and
the writes through the shared transition, and the inspector is the step's
implementation check and code review.

#### Options for Q06

- Option A: keep one Step 10.
  - pro: twelve steps; one review for the whole integration.
  - con: the largest diff of the item in one review.
- Option B: split it: Step 10 for planning, digest, preview text and the
  preview record; Step 11 for the locked flow, the transition and item 5's
  entry points; parity and commands become Steps 12 and 13.
  - pro: the side-effect step is reviewed on its own, over planning already
    checked; each review is about half the size.
  - con: thirteen steps and one more review round.
- Option C: move item 5's entry points into Step 12 with the commands.
  - pro: Step 10 shrinks without adding a step.
  - con: the lifecycle entry points have no command and would sit beside
    unrelated CLI work.

#### Recommended option for Q06 (with arguments for this choice)

Option B: the locked flow is where design Q24, Q25, Q30 and Q31 meet; checking
it separately, on a planner already reviewed, makes a defect there easy to
place.

#### Answer to Q06: option B (with reason why it must be accepted as the answer)

Option B: one more review round costs less than a mixed review where a
locking defect hides among planning details.

User decision: confirmed — option B, chosen by the user on 2026-12-03: Step 10
is split in two. Step 10 delivers planning, the internal plan digest, the
preview text and the preview record (`planning.py`, `preview_record.py`) with
no lock and no write; Step 11 delivers the brief lock reconciliation, the
prompt, the locked replan with render reuse, the ordered writes through the
shared transition and item 5's entry points (`transition.py`); parity and
commands become Steps 12 and 13, for thirteen steps. At consolidation, step
numbers, acceptance owners and validation rows are kept aligned. No user
comment. The round 3 reviewer also recommended B.

Consolidation instruction from review round 4 (2026-12-05): carry the
thirteen-step numbering into step goals, validation headings and totals, test
ownership, rollout prose and cross-references, including the parity recorder
(Q03, Q04: Step 12), the recordings of Q08, the command exposure of Q10
(Step 13) and the lifecycle entry points of Q12 (all four together in
Step 11). Step 10 declares the planning request, `ChangelogRequest` or its
required fields, beside the planner `plan_generated(inputs, request,
renderer)`, so Step 10 passes with Step 11 absent; Step 11's `transition.py`
consumes it. Preview-record encoding and decoding belong to Step 10, its
lock-protected write and removal to Step 11, and Step 10's check runs a real
request and real preview bytes without Step 11. Each mixed acceptance row of
today's Step 10 goes to the step that proves it: plan, digest and preview
serialization checks to Step 10; lock, prompt, preview-file persistence,
replan and managed-write checks to Step 11.

### Q07: Depth of the git-cliff fake in unit tests

Question description: the renderer starts git-cliff through item 3's
`GitCliffInvocation` under `Policy.ENGINE`. The plan's
`changelog_cliff_fake.py` replaces the starter with a fake that records
arguments and returns output. Item 3 also offers `git_cliff_children_fake.py`,
which plays child outcomes under the real invocation object.

#### BBQ for Q07

To test a new espresso recipe, you can use a toy machine that pours whatever
you ask, the real machine fed by a fake water line, or the toy for most tries
and the real machine with the fake water line for one cup.

In this picture: the toy machine is the protocol-level fake starter, the real
machine is `GitCliffInvocation`, the fake water line is item 3's children
fake, and the cup is one render test.

#### Options for Q07

- Option A: the protocol-level fake starter only.
  - pro: simple and fast tests.
  - con: never checks that the renderer reads the real invocation's captured
    outcome, timeout and environment policy correctly.
- Option B: the real invocation over item 3's children fake in every render
  test.
  - pro: every test runs the real path.
  - con: heavier fixtures in every planning and acceptance test.
- Option C: the fake starter for unit and acceptance tests, plus one render
  test through the real `GitCliffInvocation` with item 3's children fake.
  - pro: one test pins the contract with item 3 (`ChildOutcome`, timeout,
    `Policy.ENGINE`); the rest stays light.
  - con: two fakes to keep in step.

#### Recommended option for Q07 (with arguments for this choice)

Option C: the real boundary is proven once, where it matters, and every other
test keeps the fast fake.

#### Answer to Q07: option C (with reason why it must be accepted as the answer)

Option C: it covers the item 3 contract without paying for it in every test.

User decision: confirmed — option C, chosen by the user on 2026-12-03: unit
and acceptance tests use the fake starter of `changelog_cliff_fake.py`, and
one render test goes through the real `GitCliffInvocation` over item 3's
`git_cliff_children_fake.py`, pinning `ChildOutcome`, the timeout and
`Policy.ENGINE`. Comment: before choosing, the user asked what "fake
git-cliff" or "fake starter" means and why fakes are needed; the notion is now
explained in "Shared test architecture for v0.14.0 changelog-management"
(bullet "Fakes and the starter") and in the design's "Recorded legacy and
git-cliff outputs". The round 3 reviewer also recommended C.

### Q08: Level of the acceptance tests

Question description: the final step needs acceptance tests larger than unit
tests. The plan runs the design's acceptance matrix through `cli.main` with
the repository simulation, the fake starter and temporary directories, and
relies on the Step 11 recordings for native proof (real Git and git-cliff).

#### BBQ for Q08

A flight school tests pilots in a full simulator and keeps the logs of a few
real flights. It could also put every student in a real plane, or only test
each instrument on the bench.

In this picture: the full simulator is `cli.main` with the repository
simulation and the fake starter, the flight logs are the Step 11 parity and
membership recordings, the real plane is real Git and git-cliff in
`tests/acceptance/`, and the bench is calling the handlers directly.

#### Options for Q08

- Option A: `cli.main` end to end, process-free, with the recorded native
  proof.
  - pro: every acceptance row runs the real parser, preflight, handler and
    renderer path within the one-second budget; the recordings prove the
    native facts.
  - con: real Git is seen only through the recordings.
- Option B: add acceptance tests with real Git and git-cliff under
  `tests/acceptance/release_workflow/`.
  - pro: real processes every run.
  - con: breaks the process-free policy, needs the cached binary or network,
    and exceeds the lifecycle budget.
- Option C: call the `changelog` and `fixes` handlers directly.
  - pro: simpler setup.
  - con: skips option parsing, token validation and the status rendering of
    `cli.main`.

#### Recommended option for Q08 (with arguments for this choice)

Option A: it exercises everything a user reaches, keeps the suite's policy,
and leaves native behavior to recordings the design already requires.

#### Answer to Q08: option A (with reason why it must be accepted as the answer)

Option A: it is the widest test the process-free policy allows, and items 2
and 3 used the same level.

User decision: confirmed — option A, chosen by the user on 2026-12-03: the
final step runs every acceptance row through `cli.main`, process-free, with
the repository simulation, the fake starter and temporary directories, and
relies on the by-hand parity and membership recordings for native proof of
Git and git-cliff, as item 2's `test_version_acceptance_tdd.py` does. No user
comment. The round 3 reviewer also recommended A.

Consolidation instruction from review round 4 (2026-12-05): complete the
end-to-end column of the acceptance ownership map. The project ordering-key
row (`topo_order`, `sort_commits`) and the llm-shared frozen-inputs row name
only a membership or parity replay as end-to-end proof; each also gets a
Step 13 generated acceptance case through `cli.main` that replays the frozen
inputs or the recorded child outputs and checks the observable result, while
the Step 12 native membership and parity recordings stay as native proof. The
private 32-rule conversion run stays a separate proof, distinguished from what
the public command-line suite can reproduce. No test starts Git, Perl or
git-cliff.

### Q09: Shape of the shared test builders

Question description: the plan creates one `changelog_support.py` in Step 3
and extends it in Steps 4, 7 and 10 to about 410 lines (file sets, settings,
histories with tagger dates and aliases, planning inputs). Item 3's plan
decision Q12 chose helper modules by concern instead of one module split
late.

#### BBQ for Q09

A workshop keeps its jigs in one big drawer that is sorted when it gets full,
or in two drawers labeled from the start, or a few jigs at each bench.

In this picture: the jigs are the test builders, the big drawer is one
`changelog_support.py`, the two drawers are `changelog_support.py` (files and
settings) and `changelog_history_support.py` (tags, tagger dates, aliases),
and the benches are each leaf's `conftest.py`.

#### Options for Q09

- Option A: one `changelog_support.py`, split only if it passes 550.
  - pro: one import for every test.
  - con: a late split rewrites imports in reviewed tests.
- Option B: two modules by concern from Step 3 and Step 4.
  - pro: each stays small; no late split; follows item 3's Q12.
  - con: two imports in tests that need both.
- Option C: builders in each leaf's `conftest.py`.
  - pro: local to each test.
  - con: the same builders duplicated across a dozen leaves.

#### Recommended option for Q09 (with arguments for this choice)

Option B: the two concerns are clear from the start, and splitting early
avoids touching reviewed tests later.

#### Answer to Q09: option B (with reason why it must be accepted as the answer)

Option B: it applies the umbrella's own precedent to a helper that would
otherwise approach the risk band.

User decision: confirmed — option B, chosen by the user on 2026-12-03: two
builder modules by concern, `changelog_support.py` (file sets, settings and
planning inputs, created in Step 3) and `changelog_history_support.py` (tags,
tagger dates and aliases, created in Step 4), each extended by the later
steps that need it, so no late split rewrites reviewed tests, as item 3's
plan decision Q12 chose. No user comment. The round 3 reviewer also
recommended B.

Consolidation instruction from review round 4 (2026-12-05): remove Step 7's
instruction to move the history and tag builders to
`changelog_history_support.py` only once `changelog_support.py` passes 550
lines, since Step 4 creates that module; update the new-file inventory, the
line budgets and the per-step file lists to match.

### Q10: When the changelog command first becomes reachable

Question description: the plan ships both handlers in the last step, after
every module exists. Curated validation is complete at Step 9, so a curated
`changelog` could ship earlier while generated mode waits.

#### BBQ for Q10

A new station can open its doors when every line runs, or open one
platform early while the other is still built behind a barrier.

In this picture: the station is the `changelog` command, the platforms are
curated and generated mode, the barrier is a handler that refuses generated
mode until Step 12, and opening the doors is adding the handler to
`SHIPPED_HANDLERS`.

#### Options for Q10

- Option A: both handlers in Step 12.
  - pro: no partially shipped command and no placeholder refusal; each
    earlier step is tested through its functions.
  - con: the first end-to-end run waits until the last step.
- Option B: the curated path of `changelog` in Step 9, generated mode in
  Step 12.
  - pro: an earlier end-to-end test on a workspace-halo shape.
  - con: a handler that refuses generated mode for three steps, the kind of
    placeholder the plan avoids.

#### Recommended option for Q10 (with arguments for this choice)

Option A: the umbrella reaches `main` only as a whole, so an early curated
command buys no user value and adds a temporary refusal path.

#### Answer to Q10: option A (with reason why it must be accepted as the answer)

Option A: each step already proves its module through unit tests, and Step 12
proves the command end to end once.

User decision: confirmed — option A, chosen by the user on 2026-12-04: the
`changelog` and `fixes` handlers join `SHIPPED_HANDLERS` together in the last
step (Step 13 once Q06 B is applied), with no placeholder refusal; until then
the engine answers that `changelog` is unavailable, and each earlier step is
tested through its functions. User comment: the user first asked what a
"handler" is, then what the "commands" run by those handlers are; both
notions are now introduced in the effort's documents, and neither changed the
decision. The round 3 reviewer also recommended A.

### Q11: Format of the tagger date read from Git

Question description: Step 1 adds the tagger date to `TagRecord`. The first
render needs the instant (to find the oldest alias) and the tagger's own
offset (to write the calendar date, design Q27).

#### BBQ for Q11

A letter's postmark can be read as a time stamp with its time zone, as a
formatted date string, or by asking the post office separately for each
letter.

In this picture: the postmark is the tagger date, the time stamp with its
zone is `%(taggerdate:raw)` (epoch seconds and `+HHMM`), the formatted string
is `%(taggerdate:iso-strict)`, and the separate request is one more Git call.

#### Options for Q11

- Option A: `%(taggerdate:raw)` added to the existing tag listing.
  - pro: exact instant and offset, no parsing ambiguity; no extra Git call.
  - con: the field must be converted to a `datetime` with its offset.
- Option B: `%(taggerdate:iso-strict)` in the same listing.
  - pro: readable in a debugger.
  - con: parsing a formatted string; same information.
- Option C: a separate Git call for the dates.
  - pro: leaves the tag format untouched.
  - con: breaks the fixed number of Git calls of the release history.

#### Recommended option for Q11 (with arguments for this choice)

Option A: it carries exactly the two values the first render needs in the
listing the history already makes.

#### Answer to Q11: option A (with reason why it must be accepted as the answer)

Option A: no extra call and no date-string parsing.

User decision: confirmed — option A with one qualification, chosen by the user
on 2026-12-04: Step 1 reads `%(taggerdate:raw)` in the existing tag listing,
and that value stays internal, never printed, written or typed by a person.
Qualification: when the alias notice of design Q27 and Q32 shows tag dates,
it writes each one as a readable local time with its offset, such as
`2026-10-06 09:38:57 +02:00`, in the time zone of the computer running the
command. The heading date stays the calendar date in the tagger's recorded
offset, as design Q27 decided. User comment: the user asked whether this
timestamp is one a user can see or need, because a visible one must be in the
user's time zone and readable; the answer was that only the heading date and
possibly the alias notice reach a person. The round 3 reviewer recommended A;
the qualification is new and the follow-up review must check it against the
design's alias notice and Step 8's notice tests.

Consolidation instruction from review round 4 (2026-12-05): carry the
qualification into the design's "First render of missing history" (aliases
bullet), the Step 8 first-render test and its validation expectations, keeping
the condition "when the notice shows a tag date": the rule adds no date to a
notice that shows none. The notice labels the alias that supplied each value,
since a local notice time can fall on another day than the heading. The test
fixes the local zone it passes to the notice, so the suite never depends on
the machine running it, and uses two distinct tag objects with an instant near
midnight: a displayed date is a readable local time with the offset in effect
at that instant, and the heading keeps the source tag's calendar day. A
lightweight ref gets no invented timestamp, and two refs to one tag object
still give no notice.

### Q12: Home of item 5's changelog entry points

Question description: item 5 calls planning with a captured release date,
apply under its held lock, curated release validation and the rules
transition reader. The plan puts them in `changelog/transition.py`, beside
the standalone flow, as item 2 put its lifecycle entry in
`version_transition.py`.

#### BBQ for Q12

A restaurant's kitchen serves the dining room and a caterer. The caterer can
order at the same counter, or through a separate window built for it.

In this picture: the kitchen is the changelog transition, the dining room is
the `changelog` command, the caterer is item 5's release lifecycle, the
counter is `changelog/transition.py`, and the separate window is a new
`changelog/lifecycle.py`.

#### Options for Q12

- Option A: in `changelog/transition.py`.
  - pro: same layout as item 2; the standalone and lifecycle paths share
    private helpers without a public seam.
  - con: the module holds two audiences.
- Option B: a separate `changelog/lifecycle.py`.
  - pro: one module names item 5's whole surface.
  - con: shared helpers must become public; differs from item 2.

#### Recommended option for Q12 (with arguments for this choice)

Option A: it repeats item 2's accepted shape, and the shared helpers stay
private.

#### Answer to Q12: option A (with reason why it must be accepted as the answer)

Option A: item 5 then finds both domains' lifecycle entries in the same kind
of place.

User decision: confirmed — option A, chosen by the user on 2026-12-04: item
5's four entry points (planning with a captured release date, apply under a
held lock with a restore handle, curated release validation and the rules
transition reader) live in `changelog/transition.py`, beside the standalone
flow, as item 2's `version_transition.py` serves both `versions set` and item
5; the shared lock, replan and write steps stay private. They land in Step 11
once Q06 B is applied. No user comment. The round 3 reviewer also recommended
A.

### Q13: Bulk history observation for the release history (design amendment)

Question description: the design section "Release history from the shared
selector" says the history applies item 2's ancestry rule unchanged, gives
for each release exactly the range `versions range <tag>` prints, and costs a
fixed number of Git calls: the tag listing with tagger dates, the
reachable-tag listing, one independence check and the HEAD commit. Those four
outputs cannot decide every predecessor and count. Example: a chain where
`v1.0.0`, then `v1.1.0`, then `v1.2.0` follow each other, and a history
where `v1.0.0` and `v1.1.0` sit on two parallel branches that `v1.2.0`
merges. In both, the same three tags are reachable and `v1.2.0` is the only
independent tip, yet `select_range(target="v1.2.0")` takes `v1.1.0` as the
baseline of the chain and refuses the merge ("several independent eligible
releases"). The same holds for the current HEAD: an untagged HEAD merging
the parallel tips `v1.0.0` and `v1.1.0` has no unique baseline, although
each tip's own range is valid. Untagged commits between releases also
change each range's count without adding a tag. Every
answer changes one sentence of the consolidated design: either its list of
Git calls or its claim of a fixed number of calls. The plan's Step 1 is
written with the recommended answer, marked pending Q13.

#### BBQ for Q13

A barbecue cook must label every brisket on the rack with the brisket smoked just
before it, and how many sausages went on in between. The order book says
which briskets exist, but not which went on before which. The cook can
photograph the whole rack once and read every label from the photo, walk to
the rack once per brisket, or draw their own chart from the photo with a new
reading method.

In this picture: a brisket is an eligible release tag; the brisket before it
is the predecessor; the sausages are untagged commits counted in a range; the
order book is the tag listing; the single photo is one
`git rev-list --parents HEAD` listing (every commit HEAD reaches, each with
its parents); walking once per brisket is one `select_range` call per release
against real Git; and the new reading method is a second implementation of
the ancestry rule.

#### Options for Q13

- Option A: one commit-graph listing, answered through `select_range`
  itself. `git.commit_graph` reads `git rev-list --parents HEAD` once; an
  in-memory adapter answers the four observations `select_range` makes (tags
  reachable from a target, independent tips, tags between two revisions,
  commit count) from that graph and the tag listing; the history calls
  `select_range` over the adapter first for HEAD, which reports the
  selector's own diagnostic, then once per eligible release. Cost: three Git
  calls (tag listing, graph, HEAD) whatever the tag count; the graph has one
  line per commit and one ID per parent edge, 1,415 commits, 1,444 edges and
  about 117 KB for llm-shared today. With R eligible releases, V commits, E
  edges and T tag records, the Python work is O((R + 1) x (V + E + T)): at
  most three graph traversals and two record scans per selection. The
  design's call list becomes "the tag listing with tagger dates, one
  commit-graph listing and the HEAD commit".
  - pro: one implementation of the ancestry rule, so the history agrees with
    `select_range` by construction; a fixed and small number of Git calls;
    the simulation exposes the same raw listing real Git gives.
  - con: amends the design's call list; the run reads the whole graph even
    when only the newest release matters; Python walks the graph up to three
    times per selection, R + 1 selections in all, so the history is not
    linear in the graph; the plan's complexity section states it as the one
    exception.
- Option B: call `select_range` against real Git once per eligible release.
  - pro: no new observation and no adapter; the design's wording "applying
    its ancestry rule unchanged" holds literally.
  - con: up to four Git calls per release, so llm-shared's 14 tags cost up to 56
    calls; breaks the design's claim of a fixed number of calls, which the
    design also uses as its cost target.
- Option C: one commit-graph listing with a dedicated history algorithm
  (walk the graph from HEAD, assign predecessors and counts directly).
  - pro: one pass over the graph, the cheapest in Python.
  - con: a second implementation of item 2's seven-step rule that can drift
    from `select_range`; amends the design's call list as A does.

#### Recommended option for Q13 (with arguments for this choice)

Option A: it is the only option that keeps both design promises that
matter, the same ranges as `versions range` and a fixed number of Git calls,
and it does so by reusing `select_range` rather than copying its rule. The
merged-parent and untagged-commit fixtures then prove the agreement.

#### Answer to Q13: option A (with reason why it must be accepted as the answer)

Option A: the history's correctness rests on `select_range` itself, and the
design amendment is limited to naming one listing in place of the reachable
tag listing and the independence check.

User decision: confirmed — option A, chosen by the user on 2026-12-04: one
`git rev-list --parents HEAD` listing read by `git.commit_graph`, an in-memory
adapter answering `select_range`'s four observations, and the history calling
`select_range` itself, HEAD first, then once per eligible release: three Git
calls whatever the tag count. At consolidation, the design's sentence in
"Release history from the shared selector" becomes "the tag listing with
tagger dates, one commit-graph listing and the HEAD commit". Measured on this
checkout on 2026-12-04: one graph listing of 1,415 commits took 0.32 s, while
the four Git calls of one range selection took 1.36 s, so per-release calls
would cost roughly 15 to 20 s on every `uc` in llm-shared. No user comment.
The round 1 and round 3 reviewers also recommended A.

Consolidation instruction from review round 4 (2026-12-05): the design
sentence covers both the release history and the version reservation, so its
replacement separates them: the history reads the tag listing with tagger
dates, one commit-graph listing and the HEAD commit, and calls `select_range`
over the adapter for HEAD and for each eligible boundary; the reservation
still sees matching unreachable tags from the full tag listing. The
2026-12-04 measurement illustrates the choice on one checkout; it is no
portable time limit.
