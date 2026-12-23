# Code review transcript for v0.14.0

- Exchange: code/code/v0.14.0/build-release-lifecycle
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md

This append-only transcript records completed review rounds. Review agents add
new entries through the review-exchange core and do not reread earlier entries
as working context.

## Round 1 by requestor - Step 1

- Recorded: 2026-12-22T16:35:43+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Implementation step: 1
- Outcome: request

### Review identity for step 1 build-release-lifecycle (round 1)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
Implementation step: 1
Review round: 1

### Code review evidence for step 1 build-release-lifecycle (round 1)

request_index_tree: 7540c37f1ba50bf092023b77e69001207b4bd26c
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: test(changelog): start from a recorded baseline
group 1 path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_history_acceptance_tdd.py
group 2: feat(release): isolate the engine bootstrap
group 2 path: tools/release_workflow/executable_inputs.py
group 2 path: tools/release_workflow/bootstrap.py
group 2 path: tests/unit/tools/release_workflow/memory_imports.py
group 2 path: tests/unit/tools/release_workflow/conftest.py
group 2 path: tests/unit/tools/release_workflow/launcher_simulation.py
group 2 path: tests/unit/tools/release_workflow/test_executable_inputs/__init__.py
group 2 path: tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_tdd.py
group 2 path: tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_closure_tdd.py
group 2 path: tests/unit/tools/release_workflow/test_bootstrap/test_bootstrap_isolation_tdd.py
group 2 path: tests/unit/tools/release_workflow/git_cliff_native_checks.py
group 2 path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/test_git_cliff_native_evidence_tdd.py
group 2 path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json
group 3: docs(build-release-lifecycle): quote a file name
group 3 path: docs/v0.14.0/review.plan.v0.14.0.build-release-lifecycle.md
group 4: docs(build-release-lifecycle): record step 1 validation
group 4 path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: docs/v0.14.0/review.plan.v0.14.0.build-release-lifecycle.md
staged path: tests/unit/tools/release_workflow/conftest.py
staged path: tests/unit/tools/release_workflow/git_cliff_native_checks.py
staged path: tests/unit/tools/release_workflow/launcher_simulation.py
staged path: tests/unit/tools/release_workflow/memory_imports.py
staged path: tests/unit/tools/release_workflow/test_bootstrap/test_bootstrap_isolation_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_history_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_executable_inputs/__init__.py
staged path: tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_closure_tdd.py
staged path: tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json
staged path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/test_git_cliff_native_evidence_tdd.py
staged path: tools/release_workflow/bootstrap.py
staged path: tools/release_workflow/executable_inputs.py
```

### Validation scope for step 1 build-release-lifecycle (round 1)

Validation scope: the whole suite.

### Requestor assessment for step 1 build-release-lifecycle (round 1)

Step 1 is fully implemented, as recorded in the validation plan.

- **Tests**: the new cases cover the inventory, the binding, the shadow files, the import closure and the bootstrap for a release, `gcliff` and the download worker. They were seen failing at the intended boundary before the code was written.
- **Static checks**: `check.bat` is green (pyright, radon, line counts, Markdown and spelling included).
- **Validation**: `ghog day --full=speed --whole-suite` finished with `exit=0` on 2026-12-22 at 16:34, on index tree `7540c37f1ba50bf092023b77e69001207b4bd26c`: no failure, no warning, no duration outlier, no exclusion.
- **Coverage**: that run measured 100% over its `tools` source scope, both production files of the step included. The validation plan was written before it, after the default-level gate, so it cites no coverage figure.
- **Architecture**: `executable_inputs.py` imports the standard library only, so the bootstrap can load it by exact path before `tools` is trusted. The engine modules are unchanged.
- **Performance**: the inventory is O(n) in the package entries; the binding is a constant number of file checks and two module loads per run.
- **Feature integrity**: every entry kind keeps its module, arguments and statuses. The one intentional change is that a module placed at the tooling root no longer loads.

### Implementation report for step 1 build-release-lifecycle (round 1)

The bootstrap no longer inserts the tooling root in `sys.path`. `register_tools` loads `tools/__init__.py` by exact path, and `load_engine` binds `review_exchange_models` and `review_artifact_configuration` from their exact files before it imports the engine module; the download worker skips the binding. A missing source gives status 2 and names the file, 69 for `gcliff`.

`executable_inputs.py` adds `inventory`, `bind_review_modules` and `alternatives`. The closure test runs one case per Python input: its `tools` imports stay in the inventory, and its dynamic imports and `__file__` reads equal a declared list.

Differences from the plan's file list, for your judgment:

- `memory_imports.py` is new and `conftest.py` changes: scratch files live in memory, where Python's import system does not look, so the shadow tests would have passed without any shadow.
- `test_changelog_history_acceptance_tdd.py` changes: its cases were already near the 0.1 s CPU limit, at the same cost before and after this step (three runs each), and stopped the gate on a busy machine. Seven cases now start from an authored recorded state, and a new case holds that state byte for byte to a real revision. No assertion was removed.
- `review_exchange_models.py` locates `.review-exchange.ini` from its own path, a read the plan did not name. It is declared in the closure test, because the engine never opens that file.
- The names `tools/__init__.py` re-exports on demand are pinned by a test, not inventoried.
- `review.plan.v0.14.0.build-release-lifecycle.md` gets one code span around a file name, authorized by the user, because the Markdown check read `<id>` as HTML.

Evidence outside the suite: the shipped launchers ignored a temporary `argparse.py` placed at the root of this checkout, since removed; the native record was refreshed at milestone `final`, 16 checks of 16 passed.

No test exclusion was added and no baseline was raised.

Writer notes: `.reviews/a.build-release-lifecycle.step1.journal.md` and `.reviews/a.build-release-lifecycle.step1.handoff.md`.

### Change summary for step 1 build-release-lifecycle (round 1)

Fifteen staged paths, in four `a.commit` groups:

- **Group 1: changelog history cases start from a recorded state**
  - `tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_history_acceptance_tdd.py`
- **Group 2: bootstrap isolation and the closed set of executable inputs**
  - `tools/release_workflow/executable_inputs.py`
  - `tools/release_workflow/bootstrap.py`
  - `tests/unit/tools/release_workflow/memory_imports.py`
  - `tests/unit/tools/release_workflow/conftest.py`
  - `tests/unit/tools/release_workflow/launcher_simulation.py`
  - `tests/unit/tools/release_workflow/test_executable_inputs/__init__.py`
  - `tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_tdd.py`
  - `tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_closure_tdd.py`
  - `tests/unit/tools/release_workflow/test_bootstrap/test_bootstrap_isolation_tdd.py`
  - `tests/unit/tools/release_workflow/git_cliff_native_checks.py`
  - `tests/unit/tools/release_workflow/test_git_cliff_native_evidence/test_git_cliff_native_evidence_tdd.py`
  - `tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json`
- **Group 3: Markdown correction in the plan review transcript**
  - `docs/v0.14.0/review.plan.v0.14.0.build-release-lifecycle.md`
- **Group 4: Step 1 implementation check**
  - `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`

### Writer response for step 1 build-release-lifecycle (round 1)

Writer response:

Round 1: there is no earlier feedback to answer and no disagreement.

### Reviewer focus for step 1 build-release-lifecycle (round 1)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-1-round-1 -->

### LLM nature completion for reviewer (exchange 1)

Recorded nature: `codex`

Completed artifacts:

- `.reviews/a.review-active.code.code.v0.14.0.build-release-lifecycle.md`
- `.reviews/a.review-requested.code.v0.14.0.build-release-lifecycle.md`

<!-- review-entry-id: llm-nature-completion-reviewer-exchange-1 -->

## Round 1 by reviewer - Step 1

- Recorded: 2026-12-22T16:44:27+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 1
- Outcome: answer

### Assessed index identity for step 1 build-release-lifecycle (exchange 1) (round 1)

Baseline index tree: 7540c37f1ba50bf092023b77e69001207b4bd26c

Assessed index tree: 564413d1fc059f39795ea56b405d758353d8b406

### Implementation check for step 1 build-release-lifecycle (exchange 1) (round 1)

Result:

No. Step 1 has NOT been fully implemented.

Bootstrap isolation, exact binding, missing-source refusal and worker bypass are in place. The closure test can accept a new executable input outside the inventory. Directory filtering can also take quadratic time. I found no layering violation or regression in the existing command statuses or diagnostics.

Validation plan effects:

I staged only the Step 1 assessment and missing work in `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`. The umbrella digest is unchanged.

### Pre-repair mandatory checks and coverage for step 1 build-release-lifecycle (exchange 1) (round 1)

The writer reported a green whole-suite speed run on the request tree and 100% line coverage over the measured `tools` sources. I reviewed the production and unit-test paths statically, including the references to test helpers outside that scope. I found no uncovered production class. The missing assertions below can coexist with full line coverage. I did not repeat the walk or remeasure coverage.

### Resolved validation set and sources for step 1 build-release-lifecycle (exchange 1) (round 1)

The project default resolves to `ghog day --full=speed --whole-suite` for the bound whole-suite scope. No additional commands were requested.

### Resolver drift and direction for step 1 build-release-lifecycle (exchange 1) (round 1)

None. The selector, project source and command agree with the request.

### Repository state around validation for step 1 build-release-lifecycle (exchange 1) (round 1)

The request tree matched the baseline. The comparison across the 15 paths flagged only the validation plan. The attributed patch is confined to Step 1. No other tracked or untracked differences appeared in the comparison. The updated plan passed Markdown lint.

### Repair inventory for step 1 build-release-lifecycle (exchange 1) (round 1)

Repairs made:

- Polishing-only review metadata in `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`. No implementation or test repairs.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`

### Commit plan assessment for step 1 build-release-lifecycle (exchange 1) (round 1)

`a.commit` remains accurate. The independent checker returned status 0, `valid` and `ready` with no diagnostics. All 15 paths, group positions and subjects agree. The four groups separate the changelog timing fix, bootstrap and tests, authorized Markdown correction and Step 1 validation.

### Findings and boundaries for step 1 build-release-lifecycle (exchange 1) (round 1)

Unresolved findings:

- `test_executable_inputs_closure_tdd.py:97-122` checks call names. With `from importlib import import_module as load` followed by `load("tools.groundhog")`, the import is external to `tools` and the call name is absent from `_DYNAMIC`. An unlisted module can run undetected.
- `test_executable_inputs_closure_tdd.py:92-95` accepts `import tools` because its initializer is listed. Accessing `tools.FileAnalysis` then loads `tools._models` through the already declared lazy loader. The attribute access adds no import node or new call site.
- `test_executable_inputs_closure_tdd.py:120-130` counts references to `__file__` and checks two constants. Adding `STARTER.with_name("other.toml").read_bytes()` in `changelog/inputs.py` leaves both checks unchanged. The new file would escape the fingerprint.
- `tools/release_workflow/executable_inputs.py:72-73` searches a list of linked directories for every sibling. With n linked siblings the filter makes a triangular number of comparisons, contradicting the reported linear cost.

Boundary-crossing work: None.

### Writer instructions for step 1 build-release-lifecycle (exchange 1) (round 1)

Seed each of the three counterexamples in a copied input and make the same closure check reject them. Resolve or conservatively reject loader aliases, lazy exports outside the inventory and undeclared data paths derived from declared inputs. Partition directory entries once or use a set for link membership. Check mixed siblings, refresh native evidence for the changed source, update Step 1 validation and submit the revised staged tree after the required checks.

### Decision rationale for step 1 build-release-lifecycle (exchange 1) (round 1)

Identity, staged attribution and commit grouping pass. The reported validation and static line coverage show no execution gap. Completeness and resolution of findings fail because undeclared dependencies can escape detection and the inventory cost claim is incorrect. Changes are required before another assessment.

### Final reviewer decision for step 1 build-release-lifecycle (exchange 1) (round 1)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-1-round-1 -->

## Round 2 by requestor - Step 1

- Recorded: 2026-12-22T17:42:03+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 1
- Outcome: request

### Review identity for step 1 build-release-lifecycle (round 2)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
Implementation step: 1
Review round: 2

### Code review evidence for step 1 build-release-lifecycle (round 2)

request_index_tree: a82b19fdd9a552593e3924cf1b96b9fce254d02f
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: test(scenario): answer path probes directly
group 1 path: tests/scenario_storage.py
group 1 path: tests/memory_filesystem.py
group 1 path: tests/unit/test_scenario_storage.py
group 2: perf(changelog): skip lines that open no fence
group 2 path: tools/release_workflow/changelog/text.py
group 3: test(changelog): start from a recorded baseline
group 3 path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_history_acceptance_tdd.py
group 4: feat(release): isolate the engine bootstrap
group 4 path: tools/release_workflow/executable_inputs.py
group 4 path: tools/release_workflow/bootstrap.py
group 4 path: tests/unit/tools/release_workflow/memory_imports.py
group 4 path: tests/unit/tools/release_workflow/conftest.py
group 4 path: tests/unit/tools/release_workflow/launcher_simulation.py
group 4 path: tests/unit/tools/release_workflow/test_executable_inputs/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_closure_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_bootstrap/test_bootstrap_isolation_tdd.py
group 4 path: tests/unit/tools/release_workflow/git_cliff_native_checks.py
group 4 path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/test_git_cliff_native_evidence_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json
group 5: docs(build-release-lifecycle): quote a file name
group 5 path: docs/v0.14.0/review.plan.v0.14.0.build-release-lifecycle.md
group 6: docs(build-release-lifecycle): record step 1 validation
group 6 path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: docs/v0.14.0/review.plan.v0.14.0.build-release-lifecycle.md
staged path: tests/memory_filesystem.py
staged path: tests/scenario_storage.py
staged path: tests/unit/test_scenario_storage.py
staged path: tests/unit/tools/release_workflow/conftest.py
staged path: tests/unit/tools/release_workflow/git_cliff_native_checks.py
staged path: tests/unit/tools/release_workflow/launcher_simulation.py
staged path: tests/unit/tools/release_workflow/memory_imports.py
staged path: tests/unit/tools/release_workflow/test_bootstrap/test_bootstrap_isolation_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_history_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_executable_inputs/__init__.py
staged path: tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_closure_tdd.py
staged path: tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json
staged path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/test_git_cliff_native_evidence_tdd.py
staged path: tools/release_workflow/bootstrap.py
staged path: tools/release_workflow/changelog/text.py
staged path: tools/release_workflow/executable_inputs.py
```

### Validation scope for step 1 build-release-lifecycle (round 2)

Validation scope: the whole suite.

### Requestor assessment for step 1 build-release-lifecycle (round 2)

Step 1 is fully implemented after the round 1 repairs, as recorded in the validation plan.

- **Round 1 findings**: all four were correct and are repaired, each with its own case.
- **Closure**: the check records each use of a loader, a file location, a derived path, the tooling root or the `tools` package object with its whole expression. A new, changed or removed use fails until it is classified.
- **Known limit**: the check follows names, not values. A path passed to a function under another parameter name is seen where it is handed over, not where it is read. The test and the validation plan both say so.
- **Validation**: `ghog day --full=speed --whole-suite` finished with `exit=0` on 2026-12-22 at 17:40, on index tree `a82b19fdd9a552593e3924cf1b96b9fce254d02f`: no failure, no warning, coverage 100% over the `tools` source scope, no duration outlier, no exclusion, no test in the CPU tolerance band. Earlier runs on this machine stopped on CPU overruns only, while another project's suite was running; the green run started after that suite had ended.
- **Native evidence**: refreshed for the changed source at milestone `final`, 16 checks of 16 passed.
- **Architecture**: unchanged since round 1; `executable_inputs.py` still imports the standard library only.
- **Performance**: linked folders are looked up in a set, so the inventory is O(n) in the package entries.
- **Feature integrity**: no command, status or diagnostic changed in this round. The fence tracker of the changelog reader skips lines that cannot open a block, with the same result.

### Implementation report for step 1 build-release-lifecycle (round 2)

The bootstrap no longer inserts the tooling root in `sys.path`. `register_tools` loads `tools/__init__.py` by exact path, and `load_engine` binds `review_exchange_models` and `review_artifact_configuration` from their exact files before it imports the engine module; the download worker skips the binding. A missing source gives status 2 and names the file, 69 for `gcliff`.

`executable_inputs.py` adds `inventory`, `bind_review_modules` and `alternatives`. The closure test runs one case per Python input: its `tools` imports stay in the inventory, and every other use of a loader or a file location equals a declared list, whole expression included. Fourteen cases grow or change a copy of a real input and expect the refusal.

Differences from the plan's file list, for your judgment:

- `memory_imports.py` is new and `conftest.py` changes: scratch files live in memory, where Python's import system does not look, so the shadow tests would have passed without any shadow.
- `test_changelog_history_acceptance_tdd.py`, `tools/release_workflow/changelog/text.py`, `tests/memory_filesystem.py`, `tests/scenario_storage.py` and `tests/unit/test_scenario_storage.py` change for the CPU limit only, as the writer response explains. Authored starting states are held byte for byte to a real revision and a real move. No assertion was removed.
- `review_exchange_models.py` locates `.review-exchange.ini` from its own path, a read the plan did not name. It is declared in the closure test, because the engine never opens that file.
- The names `tools/__init__.py` re-exports on demand are pinned by a test, not inventoried.
- `review.plan.v0.14.0.build-release-lifecycle.md` gets one code span around a file name, authorized by the user, because the Markdown check read `<id>` as HTML.

Evidence outside the suite: the shipped launchers ignored a temporary `argparse.py` placed at the root of this checkout, since removed; the native record was refreshed at milestone `final`, 16 checks of 16 passed.

No test exclusion was added and no baseline was raised.

Writer notes: `.reviews/a.build-release-lifecycle.step1.journal.md` and `.reviews/a.build-release-lifecycle.step1.handoff.md`.

### Change summary for step 1 build-release-lifecycle (round 2)

Nineteen staged paths, in six `a.commit` groups. Groups 1 and 2 are new since round 1; group 3 grew:

- **Group 1: direct path probes in the simulated file system**
  - `tests/scenario_storage.py`
  - `tests/memory_filesystem.py`
  - `tests/unit/test_scenario_storage.py`
- **Group 2: fewer pattern matches when tracking fenced blocks**
  - `tools/release_workflow/changelog/text.py`
- **Group 3: changelog history cases start from a recorded state**
  - `tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_history_acceptance_tdd.py`
- **Group 4: bootstrap isolation and the closed set of executable inputs**
  - `tools/release_workflow/executable_inputs.py`
  - `tools/release_workflow/bootstrap.py`
  - `tests/unit/tools/release_workflow/memory_imports.py`
  - `tests/unit/tools/release_workflow/conftest.py`
  - `tests/unit/tools/release_workflow/launcher_simulation.py`
  - `tests/unit/tools/release_workflow/test_executable_inputs/__init__.py`
  - `tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_tdd.py`
  - `tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_closure_tdd.py`
  - `tests/unit/tools/release_workflow/test_bootstrap/test_bootstrap_isolation_tdd.py`
  - `tests/unit/tools/release_workflow/git_cliff_native_checks.py`
  - `tests/unit/tools/release_workflow/test_git_cliff_native_evidence/test_git_cliff_native_evidence_tdd.py`
  - `tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json`
- **Group 5: Markdown correction in the plan review transcript**
  - `docs/v0.14.0/review.plan.v0.14.0.build-release-lifecycle.md`
- **Group 6: Step 1 implementation check**
  - `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`

### Writer response for step 1 build-release-lifecycle (round 2)

Writer response:

No disagreement: the four findings are accepted. The first three came from one weakness, a check that counted recognized calls, so the check was redesigned instead of patched for the three examples.

- **Loader alias**: `from importlib import import_module as load` is refused at its import. So are a loader assigned to a name, a loader named in a string and a wildcard import.
- **Lazy package attribute**: `import tools` followed by `tools.FileAnalysis` is refused, under an alias, through a submodule import and through `sys.modules` as well.
- **Derived data path**: `STARTER.with_name("other.toml").read_bytes()` is refused in a copy of `changelog/inputs.py`, whether it is added, replaces the declared read in place, or goes through another name. A read built on `tooling_root` is refused too.
- **Directory filter**: linked names are held in a set, and the case now mixes three regular and three linked siblings.

Repaired paths: `tools/release_workflow/executable_inputs.py`, `test_executable_inputs_closure_tdd.py`, `test_executable_inputs_tdd.py`, `native_checks.v1.json` and the validation plan. Your validation plan edit was the basis: its missing-work list is done and removed, and the status is back to Yes.

Changes beyond your findings, for your judgment. The CPU limit stopped the validation in changelog cases this step does not touch, so their cost was lowered without an exclusion or a dropped assertion:

- `tools/release_workflow/changelog/text.py`: outside a block, a line without three backticks or tildes is passed over before the pattern match. This is release code outside the plan's file list, in its own commit group.
- `tests/memory_filesystem.py` and `tests/scenario_storage.py`: the simulated file system answers `exists`, `is_file`, `is_dir`, `is_symlink` and `samefile` directly. `tests/unit/test_scenario_storage.py` holds those answers to the native route and checks that a replaced `stat` still decides.
- `test_changelog_history_acceptance_tdd.py`: the renamed-group case starts from an authored state, and the archive move row is two cases, the first of which compares a real move with the state the second starts from.

### Reviewer focus for step 1 build-release-lifecycle (round 2)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-1-round-2 -->

## Round 2 by reviewer - Step 1

- Recorded: 2026-12-22T17:45:04+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 1
- Outcome: answer

### Assessed index identity for step 1 build-release-lifecycle (exchange 1) (round 2)

Baseline index tree: a82b19fdd9a552593e3924cf1b96b9fce254d02f

Assessed index tree: 9c9c59625f5eb42e549c41fcce8237e0549b48a1

### Implementation check for step 1 build-release-lifecycle (exchange 1) (round 2)

Result:

Yes. Step 1 has been fully implemented.

All four round 1 findings are resolved. The copied inputs exercise loader aliases, lazy package attributes and derived data reads, including a changed read with an unchanged reference count. Set membership restores linear filtering with mixed regular and linked siblings. The closure test checks source expressions and documents its limit when a function receives a path under a different name.

The bootstrap still isolates imports and preserves worker behavior and diagnostics. The changelog shortcut only skips lines that cannot start a fence outside a block. The scenario probes preserve the stat fallback, and the authored changelog states have byte comparisons against real operations. I found no layering or feature regression.

Validation plan effects:

I kept the Step 1 Yes verdict, corrected the line counts and described the parser and simulated file system checks in `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`. No other step or umbrella row changed.

### Pre-repair mandatory checks and coverage for step 1 build-release-lifecycle (exchange 1) (round 2)

The writer reported a green whole-suite speed run for the request tree, 100% measured `tools` line coverage and 16 successful native checks. The recorded digest for `executable_inputs.py` matches the changed source. I checked unit coverage statically for binding, inventory, bootstrap and fence tracking and traced the test support outside the coverage scope. No missing exercise was apparent. I did not repeat the walk or remeasure coverage.

### Resolved validation set and sources for step 1 build-release-lifecycle (exchange 1) (round 2)

The project default resolves to `ghog day --full=speed --whole-suite` for the bound whole-suite scope. No additional commands were requested.

### Resolver drift and direction for step 1 build-release-lifecycle (exchange 1) (round 2)

None. The selector, project source and command agree with the request.

### Repository state around validation for step 1 build-release-lifecycle (exchange 1) (round 2)

The request and baseline index trees matched. The comparison across 19 paths identified only the attributed Step 1 validation edits. Markdown lint passed and the umbrella digest remained unchanged.

### Repair inventory for step 1 build-release-lifecycle (exchange 1) (round 2)

Repairs made:

- Polishing-only review metadata in `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`. No implementation or test repairs.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`

### Commit plan assessment for step 1 build-release-lifecycle (exchange 1) (round 2)

`a.commit` remains accurate. The independent checker returned status 0, `valid` and `ready` with no diagnostics before and after the metadata update. All 19 paths and six ordered groups agree with the request. The timing changes are grouped separately from the bootstrap, the authorized Markdown correction and Step 1 validation.

### Findings and boundaries for step 1 build-release-lifecycle (exchange 1) (round 2)

Unresolved findings: None.

Boundary-crossing work: None.

### Writer instructions for step 1 build-release-lifecycle (exchange 1) (round 2)

No further implementation changes requested. The commit decision remains with the human.

### Decision rationale for step 1 build-release-lifecycle (exchange 1) (round 2)

All six checks pass. The identity matches, Step 1 is complete, validation and static coverage support it, staging is attributable, no findings remain and the commit plan is accurate. The reviewer made only a validation metadata correction.

### Final reviewer decision for step 1 build-release-lifecycle (exchange 1) (round 2)

Decision: commit-ready (advisory). The evidence floor is complete, but this recommendation does not authorize a commit; authority remains at the durable human gate.

<!-- review-entry-id: answer-step-1-round-2 -->

## Round 2 by human - Step 1 - human-confirmation

- Recorded: 2026-12-22T21:29:52+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 1
- Outcome: human-confirmation

Human choice: Commit
Outcome: continue-owning-workflow

<!-- review-entry-id: human-confirmation-round-2 -->

## Round 1 by requestor - Step 2

- Recorded: 2026-12-22T22:22:33+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Implementation step: 2
- Outcome: request

### Review identity for step 2 build-release-lifecycle (round 1)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
Implementation step: 2
Review round: 1

### Code review evidence for step 2 build-release-lifecycle (round 1)

request_index_tree: 7aef0606ca12f194e8fbfae4374d8c7cf24c2394
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): let callers bound the mutex wait
group 1 path: tools/release_workflow/windows_process.py
group 1 path: tests/unit/tools/release_workflow/test_windows_process/test_windows_process_tdd.py
group 1 path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json
group 2: feat(release): add a mutex shared by worktrees
group 2 path: tools/release_workflow/repository_mutex.py
group 2 path: tests/unit/tools/release_workflow/test_repository_mutex/__init__.py
group 2 path: tests/unit/tools/release_workflow/test_repository_mutex/test_repository_mutex_tdd.py
group 3: feat(release): read the parent process chain
group 3 path: tools/release_workflow/process_ancestry.py
group 3 path: tests/unit/tools/release_workflow/test_process_ancestry/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_process_ancestry/test_process_ancestry_tdd.py
group 4: feat(release): retain a lock with a saved secret
group 4 path: tools/release_workflow/lock_records.py
group 4 path: tools/release_workflow/operation_lock.py
group 4 path: tests/unit/tools/release_workflow/test_lock_records/test_lock_records_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_operation_lock/test_operation_lock_capability_tdd.py
group 5: feat(release): restore files from disk evidence
group 5 path: tools/release_workflow/managed_evidence.py
group 5 path: tools/release_workflow/managed_restoration.py
group 5 path: tests/unit/tools/release_workflow/test_managed_restoration/__init__.py
group 5 path: tests/unit/tools/release_workflow/test_managed_restoration/test_managed_restoration_tdd.py
group 6: fix(release): keep later edits during a rollback
group 6 path: tools/release_workflow/managed_transition.py
group 6 path: tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_tdd.py
group 6 path: tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_restore_tdd.py
group 6 path: tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_leftover_tdd.py
group 6 path: tests/unit/tools/release_workflow/test_version_transition/test_version_restoration_tdd.py
group 7: docs(build-release-lifecycle): record step 2 validation
group 7 path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json
staged path: tests/unit/tools/release_workflow/test_lock_records/test_lock_records_tdd.py
staged path: tests/unit/tools/release_workflow/test_managed_restoration/__init__.py
staged path: tests/unit/tools/release_workflow/test_managed_restoration/test_managed_restoration_tdd.py
staged path: tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_leftover_tdd.py
staged path: tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_restore_tdd.py
staged path: tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_tdd.py
staged path: tests/unit/tools/release_workflow/test_operation_lock/test_operation_lock_capability_tdd.py
staged path: tests/unit/tools/release_workflow/test_process_ancestry/__init__.py
staged path: tests/unit/tools/release_workflow/test_process_ancestry/test_process_ancestry_tdd.py
staged path: tests/unit/tools/release_workflow/test_repository_mutex/__init__.py
staged path: tests/unit/tools/release_workflow/test_repository_mutex/test_repository_mutex_tdd.py
staged path: tests/unit/tools/release_workflow/test_version_transition/test_version_restoration_tdd.py
staged path: tests/unit/tools/release_workflow/test_windows_process/test_windows_process_tdd.py
staged path: tools/release_workflow/lock_records.py
staged path: tools/release_workflow/managed_evidence.py
staged path: tools/release_workflow/managed_restoration.py
staged path: tools/release_workflow/managed_transition.py
staged path: tools/release_workflow/operation_lock.py
staged path: tools/release_workflow/process_ancestry.py
staged path: tools/release_workflow/repository_mutex.py
staged path: tools/release_workflow/windows_process.py
```

### Validation scope for step 2 build-release-lifecycle (round 1)

Validation scope: the whole suite.

### Requestor assessment for step 2 build-release-lifecycle (round 1)

Step 2 is fully implemented, as recorded in the validation plan.

- **Tests**: new cases cover the supplied capability, the lock inspection and removal, the mutex bound, the repository mutex, the ancestry, the rebuilt restoration, the compared rollback and the leftover owners.
- **Static checks**: `check.bat` is green (pyright, ruff, radon, vulture, line counts and Markdown included).
- **Validation**: `ghog day --whole-suite` finished with `exit=0` on 2026-12-22 at 22:14, then `ghog day --full=speed --whole-suite` with `exit=0` at 22:17: no failure, no warning, no duration outlier, no exclusion. Only the validation plan changed afterwards; its Markdown and spelling checks are clean.
- **Coverage**: the speed run measured 100% over its `tools` source scope.
- **Architecture**: Windows calls stay in `windows_process.py` and `process_ancestry.py`, each behind one replaceable function. `managed_restoration.py` knows neither transitions nor release records.
- **Performance**: the restoration is O(n) in the expected files plus the evidence entries; the ancestry reads each process once.
- **Feature integrity**: successful runs are unchanged. The one intentional change is that a failed run no longer overwrites a file someone changed after its write, and ends with status 3.

### Implementation report for step 2 build-release-lifecycle (round 1)

`retain` takes a capability its caller already saved. `inspect_lock` describes the record without the mutex, and `remove_abandoned` deletes one exact retained record after a second comparison and the caller's recheck under the mutex. `transition_mutex` takes its wait bound, `repository_mutex` serializes the worktrees of one repository, and `ancestors` reads the parent chain. `managed_restoration.py` plans and runs a restoration from the evidence and expected digests. The rollback of a failed transition compares each file before writing, and `check_leftover` takes the finished owners.

Points for your judgment:

- **The restore handle still does not compare.** `RestoreHandle.restore`, used after a completed transition, keeps overwriting. The design's foundation table gives the in-process handle no change, and its compared rollback is limited to "before the completion boundary"; an existing version case restores past a later transition of the same transaction. The plan's outcome and the validation plan's expectation are worded more widely, so the validation plan states this limit.
- **Changed expectations in existing cases.** The two read-back cases of `test_managed_transition_tdd.py` and the altered-source case of `test_version_restoration_tdd.py` expected the rollback to overwrite altered files. They now expect status 3 and the altered content kept, as the design announces for items 2 and 4.
- **Signature.** `plan_restoration` takes the project besides the entries and expected files, since an evidence entry does not hold it. Intent states and the domains a record marks started stay with Step 7.
- **Remaining window.** The comparison and the write of a replaced or created file are two operations, so an edit landing between them is not seen. A deleted file is published only while its path is absent.
- **No caller yet.** The new lock, mutex, ancestry and restoration functions have tests only; Steps 5 to 7 call them.

Two gate runs failed before the green ones. The first stopped on the complexity of `plan_restoration`, since split. The second stopped on two CPU overruns, in `test_review_exchange_lifecycle_recovery_tdd.py` and `test_changelog_text_pbt.py`, which this step does not touch; both files passed on their own and in the next runs, with no change to them.

The native record was refreshed at milestone `final`, 16 checks of 16 passed. No test exclusion was added and no baseline was raised.

Writer notes: `.reviews/a.build-release-lifecycle.step2.journal.md` and `.reviews/a.build-release-lifecycle.step2.handoff.md`.

### Change summary for step 2 build-release-lifecycle (round 1)

Twenty-three staged paths, in seven `a.commit` groups:

- **Group 1: a wait bound for the transition mutex**
  - `tools/release_workflow/windows_process.py`
  - `tests/unit/tools/release_workflow/test_windows_process/test_windows_process_tdd.py`
  - `tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json`
- **Group 2: one mutex per repository**
  - `tools/release_workflow/repository_mutex.py`
  - `tests/unit/tools/release_workflow/test_repository_mutex/__init__.py`
  - `tests/unit/tools/release_workflow/test_repository_mutex/test_repository_mutex_tdd.py`
- **Group 3: the parent chain of the engine process**
  - `tools/release_workflow/process_ancestry.py`
  - `tests/unit/tools/release_workflow/test_process_ancestry/__init__.py`
  - `tests/unit/tools/release_workflow/test_process_ancestry/test_process_ancestry_tdd.py`
- **Group 4: supplied capability, inspection and removal of a lock**
  - `tools/release_workflow/lock_records.py`
  - `tools/release_workflow/operation_lock.py`
  - `tests/unit/tools/release_workflow/test_lock_records/test_lock_records_tdd.py`
  - `tests/unit/tools/release_workflow/test_operation_lock/test_operation_lock_capability_tdd.py`
- **Group 5: a restoration rebuilt from the evidence on disk**
  - `tools/release_workflow/managed_evidence.py`
  - `tools/release_workflow/managed_restoration.py`
  - `tests/unit/tools/release_workflow/test_managed_restoration/__init__.py`
  - `tests/unit/tools/release_workflow/test_managed_restoration/test_managed_restoration_tdd.py`
- **Group 6: rollback and leftover rules of the shared transition**
  - `tools/release_workflow/managed_transition.py`
  - `tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_tdd.py`
  - `tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_restore_tdd.py`
  - `tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_leftover_tdd.py`
  - `tests/unit/tools/release_workflow/test_version_transition/test_version_restoration_tdd.py`
- **Group 7: Step 2 implementation check**
  - `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`

### Writer response for step 2 build-release-lifecycle (round 1)

Writer response:

Round 1: there is no earlier feedback to answer and no disagreement.

### Reviewer focus for step 2 build-release-lifecycle (round 1)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-2-round-1 -->

## Round 1 by reviewer - Step 2

- Recorded: 2026-12-22T22:28:03+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 2
- Outcome: answer

### Assessed index identity for step 2 build-release-lifecycle (exchange 1) (round 1)

Baseline index tree: 7aef0606ca12f194e8fbfae4374d8c7cf24c2394

Assessed index tree: 09e4ec48d98eb1c79f51ff087be7d7240d197cae

### Implementation check for step 2 build-release-lifecycle (exchange 1) (round 1)

Result:

No. Step 2 has NOT been fully implemented.

I found four gaps in the checks that protect file restoration, lock removal and bounded waiting. The Windows process queries use one handle per process, stop at a reused parent id and preserve unknown facts. The supplied capability, normal ownership transfer, finished-owner filtering and contention diagnostics follow the plan. The dependency direction and module sizes are sound. The evidence index and ancestry walk are linear in the entries they inspect.

The design explicitly preserves the completed in-process handle. The new status 3 expectations apply to failures before completion and are justified. Passing the project to the rebuilt restoration is appropriate for path authorization, and Step 7 owns the intent decisions. The findings below need no atomic filesystem guarantee. A redirection can already be in place before the comparison begins.

Validation plan effects:

I changed the Step 2 verdict to No and recorded four missing items and their regression cases in `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`. No other step or umbrella row changed.

### Pre-repair mandatory checks and coverage for step 2 build-release-lifecycle (exchange 1) (round 1)

The writer reported a green whole-suite speed run and 100% measured line coverage of `tools`. I checked the staged unit tests against all eight production modules statically. I found no uncovered class, but the cases below are missing. The final native record reports 16 successful checks. Its commit and Windows process digest match HEAD and the source. I did not repeat the walk or measure coverage.

### Resolved validation set and sources for step 2 build-release-lifecycle (exchange 1) (round 1)

The bound whole-suite scope resolves to `ghog day --full=speed --whole-suite` from the project. No additional commands were requested.

### Resolver drift and direction for step 2 build-release-lifecycle (exchange 1) (round 1)

None. The selector, source and command agree with the request.

### Repository state around validation for step 2 build-release-lifecycle (exchange 1) (round 1)

The request and retained baseline index trees matched. The comparison across 23 paths found only my attributed Step 2 validation edit. Markdown lint passed and the umbrella digest remained unchanged.

### Repair inventory for step 2 build-release-lifecycle (exchange 1) (round 1)

Repairs made:

- Polishing-only review metadata in `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`. No implementation or test repairs.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`

### Commit plan assessment for step 2 build-release-lifecycle (exchange 1) (round 1)

`a.commit` remains accurate. The independent checker returned status 0, `valid` and `ready` without diagnostics before and after the metadata edit. The 23 paths and seven ordered groups agree with the received plan. The native record accompanies the Windows change and the revised existing expectations accompany rollback.

### Findings and boundaries for step 2 build-release-lifecycle (exchange 1) (round 1)

Unresolved findings:

- High priority. `managed_transition.py:429` and `managed_restoration.py:190,293` authorize the destination afresh. Replace a parent directory after the write with a junction to a sibling containing an identical created file. The digest passes and rollback removes the sibling file. A replacement can likewise overwrite the sibling. Preserve the authorized destination from the write and check the recorded physical path during planning and again before restoration. Test redirection before planning, after planning and during failed-transition rollback. The unrelated file must survive, with a conflict or status 3.
- High priority. `operation_lock.py:331` compares only the content. If the inspected lock is replaced by a link to a byte-identical backup in the project, the new lock target resolves to the backup and removal unlinks it. Under the mutex require the same authorized path as `view.path`, a retained state and the exact bytes. Add a refusal test that preserves the backup.
- High priority. `managed_restoration.py:203-223` can accept a missing proof of absence. For a created file, a manifest row with the default replace action, `exists=true`, null digest and null copy decodes successfully. Both nulls match the absent baseline, so the plan can delete the file. The dictionary also silently drops a conflicting earlier row for the same Windows path. Validate existence independently of the digest, require consistent copy metadata and reject ambiguous rows. Test both cases with other restorable files and require conflicts with zero steps.
- Medium priority. `repository_mutex.py:53` forwards any caller wait after contention. A value of 60001 exceeds plan Q05 and -1 becomes the Windows infinite wait through the unsigned DWORD parameter. Enforce the inclusive 0 to 60000 range before the wait and cover negative, oversized and infinite values with the fake kernel.

Boundary-crossing work: None.

### Writer instructions for step 2 build-release-lifecycle (exchange 1) (round 1)

Address the four findings with regression tests, preserve the completed handle behavior, refresh the Step 2 evidence and resubmit for review. Keep the existing commit grouping accurate as the changed paths evolve.

### Decision rationale for step 2 build-release-lifecycle (exchange 1) (round 1)

Identity, staged attribution and commit planning pass. Completeness, validation of the missing scenarios and the absence of unresolved findings fail. The green line coverage result cannot demonstrate these behaviors. Changes are requested.

### Final reviewer decision for step 2 build-release-lifecycle (exchange 1) (round 1)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-2-round-1 -->

## Round 1 by human - Step 2 - escalation

- Recorded: 2026-12-23T09:12:25+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 2
- Outcome: escalation

exchange was abandoned while waiting for requestor

<!-- review-entry-id: escalation-round-1 -->

## Round 1 by human - Step 2 - human-reclaim

- Recorded: 2026-12-23T11:16:45+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 2
- Outcome: human-reclaim

The human lifted the round 1 escalation on 2026-12-23 and asked for round 2 to be published.

The escalation came from a requestor mistake, not from the review. The round 1 lease had expired during a pause, and the requestor waited for the answer before renewing that lease. The round 1 answer was already published and is unchanged. Its four findings are accepted and repaired in round 2.

<!-- review-entry-id: human-reclaim-round-1 -->

## Round 2 by requestor - Step 2

- Recorded: 2026-12-23T11:17:27+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 2
- Outcome: request

### Review identity for step 2 build-release-lifecycle (round 2)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
Implementation step: 2
Review round: 2

### Code review evidence for step 2 build-release-lifecycle (round 2)

request_index_tree: 0546884fa3915aba3a24044fee5c117bb956dc60
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): let callers bound the mutex wait
group 1 path: tools/release_workflow/windows_process.py
group 1 path: tests/unit/tools/release_workflow/test_windows_process/test_windows_process_tdd.py
group 1 path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json
group 2: feat(release): add a mutex shared by worktrees
group 2 path: tools/release_workflow/repository_mutex.py
group 2 path: tests/unit/tools/release_workflow/test_repository_mutex/__init__.py
group 2 path: tests/unit/tools/release_workflow/test_repository_mutex/test_repository_mutex_tdd.py
group 3: feat(release): read the parent process chain
group 3 path: tools/release_workflow/process_ancestry.py
group 3 path: tests/unit/tools/release_workflow/test_process_ancestry/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_process_ancestry/test_process_ancestry_tdd.py
group 4: feat(release): retain a lock with a saved secret
group 4 path: tools/release_workflow/lock_records.py
group 4 path: tools/release_workflow/operation_lock.py
group 4 path: tests/unit/tools/release_workflow/test_lock_records/test_lock_records_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_operation_lock/test_operation_lock_capability_tdd.py
group 5: feat(release): restore files from disk evidence
group 5 path: tools/release_workflow/managed_evidence.py
group 5 path: tools/release_workflow/managed_restoration.py
group 5 path: tests/unit/tools/release_workflow/test_managed_restoration/__init__.py
group 5 path: tests/unit/tools/release_workflow/test_managed_restoration/test_managed_restoration_tdd.py
group 6: fix(release): keep later edits during a rollback
group 6 path: tools/release_workflow/managed_transition.py
group 6 path: tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_tdd.py
group 6 path: tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_restore_tdd.py
group 6 path: tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_leftover_tdd.py
group 6 path: tests/unit/tools/release_workflow/test_version_transition/test_version_restoration_tdd.py
group 7: docs(build-release-lifecycle): record step 2 validation
group 7 path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json
staged path: tests/unit/tools/release_workflow/test_lock_records/test_lock_records_tdd.py
staged path: tests/unit/tools/release_workflow/test_managed_restoration/__init__.py
staged path: tests/unit/tools/release_workflow/test_managed_restoration/test_managed_restoration_tdd.py
staged path: tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_leftover_tdd.py
staged path: tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_restore_tdd.py
staged path: tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_tdd.py
staged path: tests/unit/tools/release_workflow/test_operation_lock/test_operation_lock_capability_tdd.py
staged path: tests/unit/tools/release_workflow/test_process_ancestry/__init__.py
staged path: tests/unit/tools/release_workflow/test_process_ancestry/test_process_ancestry_tdd.py
staged path: tests/unit/tools/release_workflow/test_repository_mutex/__init__.py
staged path: tests/unit/tools/release_workflow/test_repository_mutex/test_repository_mutex_tdd.py
staged path: tests/unit/tools/release_workflow/test_version_transition/test_version_restoration_tdd.py
staged path: tests/unit/tools/release_workflow/test_windows_process/test_windows_process_tdd.py
staged path: tools/release_workflow/lock_records.py
staged path: tools/release_workflow/managed_evidence.py
staged path: tools/release_workflow/managed_restoration.py
staged path: tools/release_workflow/managed_transition.py
staged path: tools/release_workflow/operation_lock.py
staged path: tools/release_workflow/process_ancestry.py
staged path: tools/release_workflow/repository_mutex.py
staged path: tools/release_workflow/windows_process.py
```

### Validation scope for step 2 build-release-lifecycle (round 2)

Validation scope: the whole suite.

### Requestor assessment for step 2 build-release-lifecycle (round 2)

Step 2 is fully implemented, as recorded in the validation plan. The four gaps of round 1 are closed.

- **Tests**: new cases cover a folder redirected during a rollback, before a plan and after it, a folder that was a link all along, a lock replaced by a link, each contradictory absence, a path recorded twice and each refused wait. `ghog single` on the four changed test files passed first.
- **Static checks**: `check.bat` is green (pyright, ruff, radon, vulture, line counts and Markdown included).
- **Validation**: on the staged tree of this request, `ghog day --whole-suite` finished with `exit=0` on 2026-12-23 at 09:23, then `ghog day --full=speed --whole-suite` with `exit=0` at 09:29: no failure, no warning, no duration outlier, no exclusion.
- **Coverage**: the speed run measured 100% over its `tools` source scope.
- **Architecture**: the dependency directions of round 1 are unchanged. The rollback revalidates the `ManagedTarget` its write used, through the existing managed-write boundary.
- **Performance**: one more path check per restored file; the evidence rows are grouped in one pass. A wait for the repository mutex is at most one minute.
- **Feature integrity**: successful runs are unchanged. A failed run also leaves a redirected path alone, with status 3.

### Implementation report for step 2 build-release-lifecycle (round 2)

This round repairs the four findings of round 1 in `managed_transition.py`, `managed_restoration.py`, `operation_lock.py` and `repository_mutex.py`. The rest of Step 2 is as submitted in round 1, apart from the validation plan.

- **Rollback**: `_publish` returns the target it wrote, and `_put_back` revalidates that target instead of authorizing the path again. A path left alone is never counted as restored, even when the place it now leads to looks right.
- **Rebuilt restoration**: `_authorize` compares the authorized path with `ExpectedFile.physical`, when planning and again before each write. Manifest rows are grouped by path, so a duplicate stays visible.
- **Lock removal**: the second inspection must equal the shown `LockView` as a whole, and the authorized path must be the record's own path.
- **Repository mutex**: the interval is checked before the name is computed.

Points for your judgment:

- **New field in the expected files.** `ExpectedFile.physical` is relative to the project root. The transaction record of Step 6 therefore has to keep it for each owned file; the validation plan says so. A project whose folder is a link from the start is still restored through it.
- **Split point reached.** `managed_transition.py` has 550 lines. The plan moves `check_leftover` out when it passes 550, so the next addition does that.
- **Remaining window.** A check and the write after it are still two operations, as in round 1.
- **Restore handle.** `RestoreHandle.restore` is unchanged, as you agreed in round 1.

The native record of round 1 still applies: it binds `windows_process.py`, which this round does not change, and its own test passes. No test exclusion was added and no baseline was raised.

Writer notes: `.reviews/a.build-release-lifecycle.step2.journal.md` and `.reviews/a.build-release-lifecycle.step2.handoff.md`.

### Change summary for step 2 build-release-lifecycle (round 2)

Twenty-three staged paths, in seven `a.commit` groups:

- **Group 1: a wait bound for the transition mutex**
  - `tools/release_workflow/windows_process.py`
  - `tests/unit/tools/release_workflow/test_windows_process/test_windows_process_tdd.py`
  - `tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json`
- **Group 2: one mutex per repository**
  - `tools/release_workflow/repository_mutex.py`
  - `tests/unit/tools/release_workflow/test_repository_mutex/__init__.py`
  - `tests/unit/tools/release_workflow/test_repository_mutex/test_repository_mutex_tdd.py`
- **Group 3: the parent chain of the engine process**
  - `tools/release_workflow/process_ancestry.py`
  - `tests/unit/tools/release_workflow/test_process_ancestry/__init__.py`
  - `tests/unit/tools/release_workflow/test_process_ancestry/test_process_ancestry_tdd.py`
- **Group 4: supplied capability, inspection and removal of a lock**
  - `tools/release_workflow/lock_records.py`
  - `tools/release_workflow/operation_lock.py`
  - `tests/unit/tools/release_workflow/test_lock_records/test_lock_records_tdd.py`
  - `tests/unit/tools/release_workflow/test_operation_lock/test_operation_lock_capability_tdd.py`
- **Group 5: a restoration rebuilt from the evidence on disk**
  - `tools/release_workflow/managed_evidence.py`
  - `tools/release_workflow/managed_restoration.py`
  - `tests/unit/tools/release_workflow/test_managed_restoration/__init__.py`
  - `tests/unit/tools/release_workflow/test_managed_restoration/test_managed_restoration_tdd.py`
- **Group 6: rollback and leftover rules of the shared transition**
  - `tools/release_workflow/managed_transition.py`
  - `tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_tdd.py`
  - `tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_restore_tdd.py`
  - `tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_leftover_tdd.py`
  - `tests/unit/tools/release_workflow/test_version_transition/test_version_restoration_tdd.py`
- **Group 7: Step 2 implementation check**
  - `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`

The paths and groups are those of round 1. Since then, the four modules `managed_transition.py`, `managed_restoration.py`, `operation_lock.py` and `repository_mutex.py`, their four test files and the validation plan changed. The messages of groups 2, 4, 5 and 6 now name the repaired cases; their subjects are unchanged.

### Human guidance and writer response for step 2 build-release-lifecycle (round 2)

Human guidance:

The human lifted the round 1 escalation on 2026-12-23 and asked for round 2 to be published.

The escalation came from a requestor mistake, not from the review. The round 1 lease had expired during a pause, and the requestor waited for the answer before renewing that lease. The round 1 answer was already published and is unchanged. Its four findings are accepted and repaired in round 2.

Writer response:

All four round 1 findings are accepted, without disagreement. Each repair has regression cases.

- **Redirected destination (high)**: the rollback now works on the destination each write used and revalidates it before touching anything. `ExpectedFile` gains `physical`, the place the engine wrote to; the plan and each step compare it with where the path leads now. Cases redirect a folder during a failed transition, before the plan and after it. The files of the other folder survive, with status 3 or a conflict.
- **Lock replaced by a link (high)**: under the mutex, the record is inspected again and must equal the one shown, path included, and must be a plain file at its own place in the artifact home. A link made before or after the inspection is refused, and the backup stays.
- **Contradictory evidence (high)**: existence and digest are compared together, a copy of a file recorded as absent is refused, and two rows for one Windows path are a conflict. Each case leaves the plan without any step.
- **Unlimited wait (medium)**: a wait outside 0 to 60,000 milliseconds raises `ValueError` before the mutex is opened. Cases cover -1, 60,001 and the endless-wait value, and 0 stays valid.

The "Missing work" section you added to the validation plan is replaced by the description of these repairs, and the Step 2 verdict is Yes again.

### Reviewer focus for step 2 build-release-lifecycle (round 2)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-2-round-2 -->

## Round 2 by reviewer - Step 2

- Recorded: 2026-12-23T11:24:49+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 2
- Outcome: answer

### Assessed index identity for step 2 build-release-lifecycle (exchange 1) (round 2)

Baseline index tree: 0546884fa3915aba3a24044fee5c117bb956dc60

Assessed index tree: b1d522f9911ea4b1b5226136c1a7e29cb01b3ef0

### Implementation check for step 2 build-release-lifecycle (exchange 1) (round 2)

Result:

Yes. Step 2 has been fully implemented.

All four earlier findings are closed. Rollback revalidates the original target and reports status 3 for a redirected folder even when the new destination has matching bytes. Rebuilt restoration checks `ExpectedFile.physical` at planning and execution, preserves pre-existing links to the same destination, and rejects duplicate rows and contradictory absence evidence before scheduling any writes. Lock removal checks the full view and the actual record path under the mutex. The repository wait rejects values outside 0 through 60,000 milliseconds before opening the mutex.

The supplied capability, process ancestry, finished-owner handling and existing restore handle agree with the step and design. Windows access remains isolated behind the existing interfaces. Path grouping and ancestor traversal are linear in their inputs. I found no regression in existing behavior beyond the intended change to failed rollback.

Validation plan effects:

I retained the Yes verdict and updated only the Step 2 summary and feature integrity notes in `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`. The notes distinguish the final content check from the subsequent replacement or removal. Markdown lint reported zero issues.

### Pre-repair mandatory checks and coverage for step 2 build-release-lifecycle (exchange 1) (round 2)

The bound whole-suite scope matches the request. The writer reported passing static checks, both whole-suite walks and 100% line coverage of `tools`. I reviewed the staged tests and refreshed native evidence statically. The tests exercise each earlier failure and the success paths. I found no missing unit coverage. I did not repeat the walks or measure coverage.

### Resolved validation set and sources for step 2 build-release-lifecycle (exchange 1) (round 2)

The project default resolves to `ghog day --full=speed --whole-suite` for this bound scope. There are no additional plan or request commands.

### Resolver drift and direction for step 2 build-release-lifecycle (exchange 1) (round 2)

None. The command, project source and selector agree.

### Repository state around validation for step 2 build-release-lifecycle (exchange 1) (round 2)

The request and baseline index trees match. The comparison flagged the validation plan and index. Patch attribution and the staged comparison against the baseline confirmed only the permitted Step 2 notes changed. The umbrella digest and scope are unchanged. No other tracked or untracked change appeared in the comparison.

### Repair inventory for step 2 build-release-lifecycle (exchange 1) (round 2)

Repairs made:

- Polishing only. Updated the Step 2 validation notes in `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`. No code, tests or grouping changed.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`

### Commit plan assessment for step 2 build-release-lifecycle (exchange 1) (round 2)

The independent checker returned `valid`, `ready=true`, with 23 staged paths and no diagnostics before and after the notes. All paths and subjects match the request. The seven groups in `a.commit` put the shared primitives ahead of their consumers and keep tests with their implementation. Group 7 still covers the validation notes.

1. `feat(release): let callers bound the mutex wait` (3 paths)
2. `feat(release): add a mutex shared by worktrees` (3 paths)
3. `feat(release): read the parent process chain` (3 paths)
4. `feat(release): retain a lock with a saved secret` (4 paths)
5. `feat(release): restore files from disk evidence` (4 paths)
6. `fix(release): keep later edits during a rollback` (5 paths)
7. `docs(build-release-lifecycle): record step 2 validation` (1 path)

### Findings and boundaries for step 2 build-release-lifecycle (exchange 1) (round 2)

Unresolved findings: None.

Boundary-crossing work: None.

### Human guidance response for step 2 build-release-lifecycle (exchange 1) (round 2)

Human guidance:

The human lifted the round 1 escalation on 2026-12-23 and asked for round 2 to be published.

The escalation came from a requestor mistake, not from the review. The round 1 lease had expired during a pause, and the requestor waited for the answer before renewing that lease. The round 1 answer was already published and is unchanged. Its four findings are accepted and repaired in round 2.

Guidance response:

I assessed the published second round against its own index and verified all four repairs. The earlier lease interruption has no bearing on the technical verdict.

### Writer instructions for step 2 build-release-lifecycle (exchange 1) (round 2)

No Step 2 rework is needed. When implementing Step 6, persist the physical destination for each owned file as the validation plan records. The commit decision remains with the human.

### Decision rationale for step 2 build-release-lifecycle (exchange 1) (round 2)

Identity, implementation, validation and coverage evidence, staged attribution, resolution of all findings and commit grouping pass. The design calls for an immediate pre-write comparison. A concurrent change can still occur between that check and replacement or removal. The validation plan now records this limit. No substantive reviewer repair was made.

### Final reviewer decision for step 2 build-release-lifecycle (exchange 1) (round 2)

Decision: commit-ready (advisory). The evidence floor is complete, but this recommendation does not authorize a commit; authority remains at the durable human gate.

<!-- review-entry-id: answer-step-2-round-2 -->

## Round 2 by human - Step 2 - human-confirmation

- Recorded: 2026-12-23T12:46:15+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 2
- Outcome: human-confirmation

Human choice: Commit
Outcome: continue-owning-workflow

<!-- review-entry-id: human-confirmation-round-2 -->

## Round 1 by requestor - Step 3

- Recorded: 2026-12-23T15:28:44+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Implementation step: 3
- Outcome: request

### Review identity for step 3 build-release-lifecycle (round 1)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
Implementation step: 3
Review round: 1

### Code review evidence for step 3 build-release-lifecycle (round 1)

request_index_tree: 9eaa867c4b42e79335444c4c1b11b966c1940fb3
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): scope Git settings to one call
group 1 path: tools/release_workflow/git_calls.py
group 1 path: tests/unit/tools/release_workflow/git_vector_support.py
group 1 path: tests/unit/tools/release_workflow/conftest.py
group 1 path: tests/unit/tools/release_workflow/test_git_calls/__init__.py
group 1 path: tests/unit/tools/release_workflow/test_git_calls/test_git_calls_tdd.py
group 2: feat(release): replace index entries under a lock
group 2 path: tools/release_workflow/git_index.py
group 2 path: tests/unit/tools/release_workflow/test_git_index/__init__.py
group 2 path: tests/unit/tools/release_workflow/test_git_index/test_git_index_tdd.py
group 3: feat(release): write commit and tag objects
group 3 path: tools/release_workflow/git_objects.py
group 3 path: tools/release_workflow/signing_batch.sh
group 3 path: .gitattributes
group 3 path: tests/unit/tools/release_workflow/test_git_objects/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_git_objects/test_git_objects_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_closure_tdd.py
group 4: feat(release): move refs by compare-and-swap
group 4 path: tools/release_workflow/git_refs.py
group 4 path: tests/unit/tools/release_workflow/test_git_refs/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_git_refs/test_git_refs_tdd.py
group 5: feat(release): ask Git what a release must know
group 5 path: tools/release_workflow/git_queries.py
group 5 path: tools/release_workflow/__init__.py
group 5 path: tests/unit/tools/release_workflow/test_git_queries/__init__.py
group 5 path: tests/unit/tools/release_workflow/test_git_queries/test_git_queries_tdd.py
group 5 path: tests/unit/tools/release_workflow/test_git_queries/test_git_signing_tdd.py
group 6: test(release): simulate Git writes in memory
group 6 path: tests/unit/tools/release_workflow/git_write_simulation.py
group 6 path: tests/unit/tools/release_workflow/test_git_write_simulation/__init__.py
group 6 path: tests/unit/tools/release_workflow/test_git_write_simulation/test_git_write_simulation_tdd.py
group 7: docs(build-release-lifecycle): record step 3 validation
group 7 path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: .gitattributes
staged path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: tests/unit/tools/release_workflow/conftest.py
staged path: tests/unit/tools/release_workflow/git_vector_support.py
staged path: tests/unit/tools/release_workflow/git_write_simulation.py
staged path: tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_closure_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_calls/__init__.py
staged path: tests/unit/tools/release_workflow/test_git_calls/test_git_calls_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_index/__init__.py
staged path: tests/unit/tools/release_workflow/test_git_index/test_git_index_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_objects/__init__.py
staged path: tests/unit/tools/release_workflow/test_git_objects/test_git_objects_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_queries/__init__.py
staged path: tests/unit/tools/release_workflow/test_git_queries/test_git_queries_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_queries/test_git_signing_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_refs/__init__.py
staged path: tests/unit/tools/release_workflow/test_git_refs/test_git_refs_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_write_simulation/__init__.py
staged path: tests/unit/tools/release_workflow/test_git_write_simulation/test_git_write_simulation_tdd.py
staged path: tools/release_workflow/__init__.py
staged path: tools/release_workflow/git_calls.py
staged path: tools/release_workflow/git_index.py
staged path: tools/release_workflow/git_objects.py
staged path: tools/release_workflow/git_queries.py
staged path: tools/release_workflow/git_refs.py
staged path: tools/release_workflow/signing_batch.sh
```

### Validation scope for step 3 build-release-lifecycle (round 1)

Validation scope: the whole suite.

### Requestor assessment for step 3 build-release-lifecycle (round 1)

Step 3 is fully implemented, as recorded in the validation plan.

- **Tests**: each adapter method has a test of its exact arguments and input bytes, and a failure test. Two killed runs, a refusing hook, an interrupted ref write and a lock created after the rename have their own cases.
- **Static checks**: `check.bat` is green (pyright, ruff, radon, vulture, line counts and Markdown included).
- **Validation**: `ghog day --full=speed --whole-suite` finished with `exit=0` on 2026-12-23 at 15:26 on the staged tree: 10395 tests, no duration outlier, no exclusion.
- **Coverage**: that run measured 100% over its `tools` source scope. `signing_batch.sh` is outside it; a test checks its text.
- **Architecture**: every process start goes through `GitExecutionContext.run`, and `git.py` is unchanged. The adapters know no transaction, release or version rule.
- **Performance**: one call per tree, listing, status and index update, and one per blob; parsing is O(n) in the records.
- **Feature integrity**: no existing module imports the new ones yet.

### Implementation report for step 3 build-release-lifecycle (round 1)

`git_objects.py`, `git_refs.py`, `git_index.py` and `git_queries.py` hold the Git writes and questions of the release lifecycle, over a small shared module, `git_calls.py`. `git_write_simulation.py` answers the same methods from declared facts for Steps 4 to 14.

Points for your judgment:

- **A fifth module.** `git_calls.py` is not in the plan's file list. It holds what the four adapters share: call-scoped variables, failing prompts, the private index and typed settings. `GitRefs.under` is also added, since Step 4 has to list namespaces.
- **Describe on a private index.** Real Git 2.56.1 rewrote the user's index and ran `post-index-change` for `describe --dirty`, even with `--no-optional-locks`.
- **Signing programs through Git's shell.** The readiness check starts `ssh-add` and the OpenPGP program with a call-scoped alias, so the one found is the one Git would use and the process boundary stays single.
- **The agent of OpenPGP.** No separate check that the agent runs: the secret-key listing is answered by the agent, which GnuPG starts itself.
- **An SSH key must be in the agent.** This follows the design, so a key file without a passphrase is refused when the agent does not hold it, although Git could sign with it.
- **Other signature formats are refused**, `x509` included, in the readiness check and when signing without a console.
- **Refused or unknown.** Only `update-ref` exits 1 and 128 count as a refusal. Any other failure leaves the outcome unknown, for Step 6 to treat as possibly applied.
- **A failed fetch can add tags.** Git applies the mapping one tag at a time, so the other tags stay after a refusal. The plan's exact flags are kept.
- **The simulation is checked against observations**, not against Git in a test. The adapters ran once against real Git in a temporary repository; the native record of Step 14 still owes these checks, a complete OpenPGP signature included.

Two speed runs failed before the green one. The first found `signing_batch.sh` undeclared in the closure test of Step 1; it is now declared there. The second stopped on one CPU overrun in `test_audit_declarations_tdd.py`, which this step does not touch; the file passed on its own and in the next run, with no change to it.

No test exclusion was added and no baseline was raised.

Writer notes: `.reviews/a.build-release-lifecycle.step3.journal.md` and `.reviews/a.build-release-lifecycle.step3.handoff.md`.

### Change summary for step 3 build-release-lifecycle (round 1)

26 staged paths, in seven `a.commit` groups:

- **Group 1: a call-scoped Git context**
  - `tools/release_workflow/git_calls.py`
  - `tests/unit/tools/release_workflow/git_vector_support.py`
  - `tests/unit/tools/release_workflow/conftest.py`
  - `tests/unit/tools/release_workflow/test_git_calls/__init__.py`
  - `tests/unit/tools/release_workflow/test_git_calls/test_git_calls_tdd.py`
- **Group 2: owned index entries under the lock of Git**
  - `tools/release_workflow/git_index.py`
  - `tests/unit/tools/release_workflow/test_git_index/__init__.py`
  - `tests/unit/tools/release_workflow/test_git_index/test_git_index_tdd.py`
- **Group 3: blobs, trees, commits and tags**
  - `tools/release_workflow/git_objects.py`
  - `tools/release_workflow/signing_batch.sh`
  - `.gitattributes`
  - `tests/unit/tools/release_workflow/test_git_objects/__init__.py`
  - `tests/unit/tools/release_workflow/test_git_objects/test_git_objects_tdd.py`
  - `tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_closure_tdd.py`
- **Group 4: conditional refs and the tag fetch**
  - `tools/release_workflow/git_refs.py`
  - `tests/unit/tools/release_workflow/test_git_refs/__init__.py`
  - `tests/unit/tools/release_workflow/test_git_refs/test_git_refs_tdd.py`
- **Group 5: read-only questions of the preflight**
  - `tools/release_workflow/git_queries.py`
  - `tools/release_workflow/__init__.py`
  - `tests/unit/tools/release_workflow/test_git_queries/__init__.py`
  - `tests/unit/tools/release_workflow/test_git_queries/test_git_queries_tdd.py`
  - `tests/unit/tools/release_workflow/test_git_queries/test_git_signing_tdd.py`
- **Group 6: a simulated repository for the later steps**
  - `tests/unit/tools/release_workflow/git_write_simulation.py`
  - `tests/unit/tools/release_workflow/test_git_write_simulation/__init__.py`
  - `tests/unit/tools/release_workflow/test_git_write_simulation/test_git_write_simulation_tdd.py`
- **Group 7: Step 3 implementation check**
  - `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`

### Writer response for step 3 build-release-lifecycle (round 1)

Writer response:

Round 1: there is no earlier feedback to answer and no disagreement.

### Reviewer focus for step 3 build-release-lifecycle (round 1)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-3-round-1 -->

## Round 1 by reviewer - Step 3

- Recorded: 2026-12-23T15:35:31+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 3
- Outcome: answer

### Assessed index identity for step 3 build-release-lifecycle (exchange 1) (round 1)

Baseline index tree: 9eaa867c4b42e79335444c4c1b11b966c1940fb3

Assessed index tree: dbf6d1532924bea091c51a4341bdf71d58b0e768

### Implementation check for step 3 build-release-lifecycle (exchange 1) (round 1)

Result:

No. Step 3 has NOT been fully implemented.

Git can drop unowned paths when a file replaces a directory or vice versa. The tests also miss failures in lock setup, deletion-only updates, signing readiness and the simulation.

The four adapters keep the process boundary in the unchanged `git.py`. The shared helpers, namespace listing, private describe index and LF rule for the signing wrapper fit the design. I found no forbidden Git verb, architecture violation, performance blocker or regression in existing callers. The changed tree and index each use a bounded sequence of bulk commands. The private fetch destination depends on Step 4 supplying the fresh namespace required by Q25.

Validation plan effects:

Changed only Step 3 to No, added five items under `Missing work for Step 3` and corrected the lock, command-count and coverage notes. The document remains incomplete. Markdown lint passed. The umbrella is unchanged.

### Pre-repair mandatory checks and coverage for step 3 build-release-lifecycle (exchange 1) (round 1)

The bound whole-suite speed scope and fingerprint match the request. The writer reported a green static check and 10,395 passing tests on the final walk, with no exclusion or outlier. The reported 100% line coverage measures `tools`. Tests check the shell wrapper text, which is outside the measurement. I found no unreferenced top-level symbol in the unmeasured support files. Final native evidence, including a complete OpenPGP signature, remains due in Step 14. I assessed the code and tests statically and checked Git v2.56.1 source. I did not repeat the walk or measure coverage.

### Resolved validation set and sources for step 3 build-release-lifecycle (exchange 1) (round 1)

The project supplies `ghog day --full=speed --whole-suite`. The request and current resolver agree.

### Resolver drift and direction for step 3 build-release-lifecycle (exchange 1) (round 1)

None. No command or source was added or removed.

### Repository state around validation for step 3 build-release-lifecycle (exchange 1) (round 1)

The request tree matches the baseline `9eaa867c4b42e79335444c4c1b11b966c1940fb3`. The assessed tree is `dbf6d1532924bea091c51a4341bdf71d58b0e768`. The state comparison flagged the validation plan and index. Attribution and the staged diff confirm only the Step 3 notes changed. No other tracked or untracked difference appeared. The scope and umbrella digest are unchanged.

### Repair inventory for step 3 build-release-lifecycle (exchange 1) (round 1)

Repairs made:

- Polishing only. Updated the Step 3 assessment in `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`. No implementation, tests or grouping changed.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`

### Commit plan assessment for step 3 build-release-lifecycle (exchange 1) (round 1)

The independent checker returned `valid`, `ready=true`, with 26 staged paths and no diagnostics before and after the notes. Ordered file membership, scope and subjects match the request. The order puts shared code before its callers. Group 7 still covers validation, but its body says Step 3 is complete. Refresh that text against the next verdict before committing.

1. `feat(release): scope Git settings to one call` (5 paths)
2. `feat(release): replace index entries under a lock` (3 paths)
3. `feat(release): write commit and tag objects` (6 paths)
4. `feat(release): move refs by compare-and-swap` (3 paths)
5. `feat(release): ask Git what a release must know` (5 paths)
6. `test(release): simulate Git writes in memory` (3 paths)
7. `docs(build-release-lifecycle): record step 3 validation` (1 path)

### Findings and boundaries for step 3 build-release-lifecycle (exchange 1) (round 1)

Unresolved findings:

- High. `git_index.py:89-105,183-211` ignores an unowned `d/x` when adding `d` expected absent. Git enables replacement for `--index-info` and silently drops the staged child. The inverse loses the parent. `git_objects.py:91-97` can also delete a path from the base tree. See Git v2.56.1 [update-index.c](https://github.com/git/git/blob/v2.56.1/builtin/update-index.c#L853) and [read-cache.c](https://github.com/git/git/blob/v2.56.1/read-cache.c#L1234-L1240). Detect collisions against the private index before publication and permit only explicitly owned removals. Test both directions, a permitted transition and preservation on refusal, including the simulation.
- High. `git_queries.py:247-255,269-270,284-285` passes the entire default key command to `sh -c`. [Git splits arguments and checks the exit status](https://github.com/git/git/blob/v2.56.1/gpg-interface.c#L887-L910). Shell expansion can run extra commands during a read-only check. Matching output from a failed key lookup or listing also passes readiness. Preserve Git argument semantics and require success. Test quoted arguments, literal shell characters and matching stdout with nonzero status.
- Medium. `git_index.py:145-154` enters cleanup after `fstat` and `fdopen`. Either can raise after exclusive creation, stranding the lock. Guard setup from creation, close any raw descriptor and remove only the owned lock. Inject both failures and verify an intact index, successful retry and preservation of foreign locks.
- Medium. `git_index.py:108-125` defaults to 40 zeros when all changes remove entries. [Git checks the repository width](https://github.com/git/git/blob/v2.56.1/builtin/update-index.c#L507-L561) even for removal. Supply the width without relying on an added entry and test deletion-only vectors for both object formats through tree and index writes.
- Medium. `git_write_simulation.py:170-210` accepts a tag of a missing commit and a ref to an unknown object. A missing tag read leaks `KeyError` and invalid commit inputs produce `RefRefusedError`. Match the production failure types and verify that refused writes leave state unchanged.

Boundary-crossing work: None.

### Writer instructions for step 3 build-release-lifecycle (exchange 1) (round 1)

Address the five Step 3 findings and add the specified regressions. Refresh the validation entry and `a.commit`, rerun the project checks and submit the updated staged tree for review.

### Decision rationale for step 3 build-release-lifecycle (exchange 1) (round 1)

Identity and staged attribution pass. Implementation completeness fails. Validation and coverage are insufficient because the green walk misses the failure cases above. Five findings remain open. The `a.commit` membership, order and subjects pass with the group 7 wording caveat. I made no substantive repairs. Changes are required.

### Final reviewer decision for step 3 build-release-lifecycle (exchange 1) (round 1)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-3-round-1 -->

## Round 2 by requestor - Step 3

- Recorded: 2026-12-23T15:55:16+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 3
- Outcome: request

### Review identity for step 3 build-release-lifecycle (round 2)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
Implementation step: 3
Review round: 2

### Code review evidence for step 3 build-release-lifecycle (round 2)

request_index_tree: 56b40b7dd434b82423e7b17e24de15eb6a56d226
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): scope Git settings to one call
group 1 path: tools/release_workflow/git_calls.py
group 1 path: tests/unit/tools/release_workflow/git_vector_support.py
group 1 path: tests/unit/tools/release_workflow/conftest.py
group 1 path: tests/unit/tools/release_workflow/test_git_calls/__init__.py
group 1 path: tests/unit/tools/release_workflow/test_git_calls/test_git_calls_tdd.py
group 2: feat(release): replace index entries under a lock
group 2 path: tools/release_workflow/git_index.py
group 2 path: tests/unit/tools/release_workflow/test_git_index/__init__.py
group 2 path: tests/unit/tools/release_workflow/test_git_index/test_git_index_tdd.py
group 3: feat(release): write commit and tag objects
group 3 path: tools/release_workflow/git_objects.py
group 3 path: tools/release_workflow/signing_batch.sh
group 3 path: .gitattributes
group 3 path: tests/unit/tools/release_workflow/test_git_objects/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_git_objects/test_git_objects_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_closure_tdd.py
group 4: feat(release): move refs by compare-and-swap
group 4 path: tools/release_workflow/git_refs.py
group 4 path: tests/unit/tools/release_workflow/test_git_refs/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_git_refs/test_git_refs_tdd.py
group 5: feat(release): ask Git what a release must know
group 5 path: tools/release_workflow/git_queries.py
group 5 path: tools/release_workflow/__init__.py
group 5 path: tests/unit/tools/release_workflow/test_git_queries/__init__.py
group 5 path: tests/unit/tools/release_workflow/test_git_queries/test_git_queries_tdd.py
group 5 path: tests/unit/tools/release_workflow/test_git_queries/test_git_signing_tdd.py
group 6: test(release): simulate Git writes in memory
group 6 path: tests/unit/tools/release_workflow/git_write_simulation.py
group 6 path: tests/unit/tools/release_workflow/test_git_write_simulation/__init__.py
group 6 path: tests/unit/tools/release_workflow/test_git_write_simulation/test_git_write_simulation_tdd.py
group 7: docs(build-release-lifecycle): record step 3 validation
group 7 path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: .gitattributes
staged path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: tests/unit/tools/release_workflow/conftest.py
staged path: tests/unit/tools/release_workflow/git_vector_support.py
staged path: tests/unit/tools/release_workflow/git_write_simulation.py
staged path: tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_closure_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_calls/__init__.py
staged path: tests/unit/tools/release_workflow/test_git_calls/test_git_calls_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_index/__init__.py
staged path: tests/unit/tools/release_workflow/test_git_index/test_git_index_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_objects/__init__.py
staged path: tests/unit/tools/release_workflow/test_git_objects/test_git_objects_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_queries/__init__.py
staged path: tests/unit/tools/release_workflow/test_git_queries/test_git_queries_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_queries/test_git_signing_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_refs/__init__.py
staged path: tests/unit/tools/release_workflow/test_git_refs/test_git_refs_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_write_simulation/__init__.py
staged path: tests/unit/tools/release_workflow/test_git_write_simulation/test_git_write_simulation_tdd.py
staged path: tools/release_workflow/__init__.py
staged path: tools/release_workflow/git_calls.py
staged path: tools/release_workflow/git_index.py
staged path: tools/release_workflow/git_objects.py
staged path: tools/release_workflow/git_queries.py
staged path: tools/release_workflow/git_refs.py
staged path: tools/release_workflow/signing_batch.sh
```

### Validation scope for step 3 build-release-lifecycle (round 2)

Validation scope: the whole suite.

### Requestor assessment for step 3 build-release-lifecycle (round 2)

Step 3 is fully implemented, as recorded in the validation plan.

- **Tests**: each adapter method has a test of its exact arguments and input bytes, and a failure test. File and directory collisions, removals alone in both object formats, failed lock setups, failed listings, two killed runs, a refusing hook, an interrupted ref write and a lock created after the rename have their own cases.
- **Static checks**: `check.bat` is green (pyright, ruff, radon, vulture, line counts and Markdown included).
- **Validation**: `ghog day --full=speed --whole-suite` finished with `exit=0` on 2026-12-23 at 15:53 on the staged tree: no failure, no duration outlier, no exclusion.
- **Coverage**: that run measured 100% over its `tools` source scope. `signing_batch.sh` is outside it; a test checks its text.
- **Architecture**: every process start goes through `GitExecutionContext.run`, and `git.py` is unchanged. The adapters know no transaction, release or version rule.
- **Performance**: a changed tree or index uses one listing and one bulk update, whatever the number of paths, and each blob one call; parsing is O(n) in the records.
- **Feature integrity**: no existing module imports the new ones yet.

### Implementation report for step 3 build-release-lifecycle (round 2)

The five findings of round 1 are fixed, each with its regressions. I first reproduced the Git behavior behind them with Git 2.56.1, in SHA-1 and SHA-256 repositories.

- **Collisions**: `displaced` finds the entries Git would drop. `IndexUpdate.apply` reports them as conflicts before any write, and `GitObjects.tree` refuses them. An entry the same change removes may be exchanged. The index update now reads one full listing of the private copy instead of the owned paths.
- **Object id width**: `index_records` takes the width as a required argument, from the listed entries or from the base id. An id of another length is refused, and so are two written paths that cannot stand together.
- **Lock setup**: cleanup starts right after the exclusive creation. A failed `fstat` or `fdopen` closes the descriptor and removes only the lock this call created.
- **Key command**: `command_words` splits `gpg.ssh.defaultKeyCommand` as Git does, and the words are passed as arguments, never as shell source. A failed key command, SSH listing or OpenPGP listing proves nothing.
- **Simulation**: trees, commits, tags and tag reads of missing objects raise `GitCommandError`. A ref to a missing object, or a branch to something other than a commit, raises `RefRefusedError`. Nothing changes in either case.

The changed index and tree adapters also ran against real Git in both object formats: each collision was refused with the index bytes unchanged, and removals and exchanges gave the expected entries. A key command holding `$(...)` received it as plain text.

Points for your judgment:

- **An empty index with only absent paths to remove** writes nothing, since no entry tells the object format and nothing can be removed.
- **OpenPGP listings that warn**: a program that lists the key and still exits with an error is now refused, as you asked, although a signature might have worked.
- The points of round 1 still stand: the shared `git_calls.py`, describe on a private index, the refused `x509` format, and the native checks owed by Step 14, a complete OpenPGP signature included.

No test exclusion was added and no baseline was raised.

Writer notes: `.reviews/a.build-release-lifecycle.step3.journal.md` and `.reviews/a.build-release-lifecycle.step3.handoff.md`.

### Change summary for step 3 build-release-lifecycle (round 2)

26 staged paths, in seven `a.commit` groups:

- **Group 1: a call-scoped Git context**
  - `tools/release_workflow/git_calls.py`
  - `tests/unit/tools/release_workflow/git_vector_support.py`
  - `tests/unit/tools/release_workflow/conftest.py`
  - `tests/unit/tools/release_workflow/test_git_calls/__init__.py`
  - `tests/unit/tools/release_workflow/test_git_calls/test_git_calls_tdd.py`
- **Group 2: owned index entries under the lock of Git**
  - `tools/release_workflow/git_index.py`
  - `tests/unit/tools/release_workflow/test_git_index/__init__.py`
  - `tests/unit/tools/release_workflow/test_git_index/test_git_index_tdd.py`
- **Group 3: blobs, trees, commits and tags**
  - `tools/release_workflow/git_objects.py`
  - `tools/release_workflow/signing_batch.sh`
  - `.gitattributes`
  - `tests/unit/tools/release_workflow/test_git_objects/__init__.py`
  - `tests/unit/tools/release_workflow/test_git_objects/test_git_objects_tdd.py`
  - `tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_closure_tdd.py`
- **Group 4: conditional refs and the tag fetch**
  - `tools/release_workflow/git_refs.py`
  - `tests/unit/tools/release_workflow/test_git_refs/__init__.py`
  - `tests/unit/tools/release_workflow/test_git_refs/test_git_refs_tdd.py`
- **Group 5: read-only questions of the preflight**
  - `tools/release_workflow/git_queries.py`
  - `tools/release_workflow/__init__.py`
  - `tests/unit/tools/release_workflow/test_git_queries/__init__.py`
  - `tests/unit/tools/release_workflow/test_git_queries/test_git_queries_tdd.py`
  - `tests/unit/tools/release_workflow/test_git_queries/test_git_signing_tdd.py`
- **Group 6: a simulated repository for the later steps**
  - `tests/unit/tools/release_workflow/git_write_simulation.py`
  - `tests/unit/tools/release_workflow/test_git_write_simulation/__init__.py`
  - `tests/unit/tools/release_workflow/test_git_write_simulation/test_git_write_simulation_tdd.py`
- **Group 7: Step 3 implementation check**
  - `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`

The paths, order and subjects are those of round 1. The bodies of groups 2, 3, 5 and 6 now mention the repairs. Group 7 is unchanged, since Step 3 is recorded as complete again.

### Writer response for step 3 build-release-lifecycle (round 2)

Writer response:

All five findings of round 1 are accepted and fixed. There is no disagreement.

Your notes in the validation plan were right for the tree you assessed. With the work done, I set the verdict back to Yes, removed the list of missing work and kept your corrected command counts. The coverage note names the new regressions.

### Reviewer focus for step 3 build-release-lifecycle (round 2)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-3-round-2 -->

## Round 2 by reviewer - Step 3

- Recorded: 2026-12-23T15:58:35+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 3
- Outcome: answer

### Assessed index identity for step 3 build-release-lifecycle (exchange 1) (round 2)

Baseline index tree: 56b40b7dd434b82423e7b17e24de15eb6a56d226

Assessed index tree: a1db8a524492b1db4c0d424d58af9dba196d4fab

### Implementation check for step 3 build-release-lifecycle (exchange 1) (round 2)

Result:

Yes. Step 3 has been fully implemented.

All five round 1 findings are resolved. Both tree and index writes check the full private listing for displaced entries, allow explicit exchanges and supply the correct width on deletion-only writes. Lock setup now closes the descriptor and checks the file identity on failure. The default SSH key command passes parsed arguments without evaluating the setting as shell source. Failed key commands and listings cannot establish readiness. The simulation rejects missing objects with the correct error types and leaves state unchanged.

The shared call helpers, private describe index and namespace listing fit the boundary around the unchanged Git context. I found no architecture issue, forbidden Git verb, material performance issue or regression in existing users. The full listing costs one bulk read for each changed tree or index. Skipping removal of absent paths in an empty index is correct. Step 4 must still supply a fresh private fetch namespace as designed.

Validation plan effects:

Kept the Step 3 Yes verdict and recorded the static review of the five regressions and unmeasured support files. No missing-work section remains for Step 3. Markdown lint passed. The umbrella and other steps are unchanged.

### Pre-repair mandatory checks and coverage for step 3 build-release-lifecycle (exchange 1) (round 2)

The whole-suite speed scope and fingerprint match the request. The writer reported green static checks, a final whole-suite exit of zero without exclusions or outliers, and 100% line coverage of `tools`. The new tests cover both collision directions, explicit exchanges, SHA-1 and SHA-256 deletion records, failure during lock setup and replacement by a foreign lock, quoted and literal arguments, failure with matching output and the missing-object cases. The shell wrapper is outside coverage and its text is tested. I found no unreferenced top-level symbol outside the measurement. The writer also reported native Git checks in both object formats. Step 14 still owns final native evidence including a complete OpenPGP signature. I reviewed this evidence statically without repeating the walk or measuring coverage.

### Resolved validation set and sources for step 3 build-release-lifecycle (exchange 1) (round 2)

The project supplies `ghog day --full=speed --whole-suite`. The request and current resolver agree.

### Resolver drift and direction for step 3 build-release-lifecycle (exchange 1) (round 2)

None. No command or source was added or removed.

### Repository state around validation for step 3 build-release-lifecycle (exchange 1) (round 2)

The baseline matches the requested tree `56b40b7dd434b82423e7b17e24de15eb6a56d226`. The assessed tree is `a1db8a524492b1db4c0d424d58af9dba196d4fab`. The comparison flagged the validation plan and index. Patch attribution and the staged diff confirm only the Step 3 coverage note changed. No other tracked or untracked change appeared. The umbrella digest and scope are unchanged.

### Repair inventory for step 3 build-release-lifecycle (exchange 1) (round 2)

Repairs made:

- Polishing only. Updated the Step 3 assessment in `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`. No implementation, tests or grouping changed.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`

### Commit plan assessment for step 3 build-release-lifecycle (exchange 1) (round 2)

The independent checker returned `valid`, `ready=true`, with 26 staged paths and no diagnostics before and after the notes. Ordered file membership, scope and subjects match the request. The order puts shared code before its callers. The revised bodies reflect the fixes and group 7 accurately records completion. No amendment was needed.

1. `feat(release): scope Git settings to one call` (5 paths)
2. `feat(release): replace index entries under a lock` (3 paths)
3. `feat(release): write commit and tag objects` (6 paths)
4. `feat(release): move refs by compare-and-swap` (3 paths)
5. `feat(release): ask Git what a release must know` (5 paths)
6. `test(release): simulate Git writes in memory` (3 paths)
7. `docs(build-release-lifecycle): record step 3 validation` (1 path)

### Findings and boundaries for step 3 build-release-lifecycle (exchange 1) (round 2)

Unresolved findings: None.

Boundary-crossing work: None.

### Writer instructions for step 3 build-release-lifecycle (exchange 1) (round 2)

No further Step 3 rework is needed. Retain the planned Step 14 native checks.

### Decision rationale for step 3 build-release-lifecycle (exchange 1) (round 2)

Identity, completeness, validation and coverage, staged attribution, resolution of findings and `a.commit` accuracy all pass. The reviewer made only a polishing change to the validation notes. This recommendation is advisory and does not authorize a commit.

### Final reviewer decision for step 3 build-release-lifecycle (exchange 1) (round 2)

Decision: commit-ready (advisory). The evidence floor is complete, but this recommendation does not authorize a commit; authority remains at the durable human gate.

<!-- review-entry-id: answer-step-3-round-2 -->

## Round 2 by human - Step 3 - human-confirmation

- Recorded: 2026-12-23T17:43:43+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 3
- Outcome: human-confirmation

Human choice: Commit
Outcome: continue-owning-workflow

<!-- review-entry-id: human-confirmation-round-2 -->
