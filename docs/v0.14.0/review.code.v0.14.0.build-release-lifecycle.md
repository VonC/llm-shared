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
