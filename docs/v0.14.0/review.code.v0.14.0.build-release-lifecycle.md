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

## Round 1 by requestor - Step 4

- Recorded: 2026-12-23T21:57:23+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Implementation step: 4
- Outcome: request

### Review identity for step 4 build-release-lifecycle (round 1)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
Implementation step: 4
Review round: 1

### Code review evidence for step 4 build-release-lifecycle (round 1)

request_index_tree: e9e5bfa559dc2a51554a7df055b8d2493950cf41
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): read and delete private tag refs
group 1 path: tools/release_workflow/git.py
group 1 path: tools/release_workflow/git_refs.py
group 1 path: tests/unit/tools/release_workflow/git_write_simulation.py
group 1 path: tests/unit/tools/release_workflow/repository_simulation.py
group 1 path: tests/unit/tools/release_workflow/test_git/test_git_releases_tdd.py
group 1 path: tests/unit/tools/release_workflow/test_git_refs/test_git_refs_tdd.py
group 2: feat(release): read the tooling minimum alone
group 2 path: tools/release_workflow/configuration.py
group 2 path: tools/release_workflow/changelog/inputs.py
group 2 path: tests/unit/tools/release_workflow/test_configuration/test_configuration_tdd.py
group 3: feat(release): compare the tooling with its minimum
group 3 path: tools/release_workflow/__init__.py
group 3 path: tools/release_workflow/lifecycle/__init__.py
group 3 path: tools/release_workflow/lifecycle/tooling_minimum.py
group 3 path: tests/unit/tools/release_workflow/minimum_support.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/test_lifecycle_tooling_minimum_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/test_tooling_private_namespace_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_closure_tdd.py
group 4: feat(release): fingerprint the tooling that runs
group 4 path: tools/release_workflow/executable_inputs.py
group 4 path: tools/release_workflow/lifecycle/tooling.py
group 4 path: tests/unit/tools/release_workflow/test_lifecycle_tooling/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_lifecycle_tooling/test_lifecycle_tooling_tdd.py
group 5: feat(release): give commands a class and options
group 5 path: tools/release_workflow/lifecycle/minimum_class.py
group 5 path: tools/release_workflow/cli.py
group 5 path: tools/release_workflow/invocation.py
group 5 path: tools/release_workflow/versions.py
group 5 path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
group 5 path: tests/unit/tools/release_workflow/test_invocation/test_invocation_tdd.py
group 5 path: tests/unit/tools/release_workflow/test_version_commands/test_version_commands_tdd.py
group 6: feat(gcliff): refuse a pin the tooling cannot trust
group 6 path: tools/release_workflow/git_cliff/launcher.py
group 6 path: tests/unit/tools/release_workflow/test_git_cliff_launcher/test_git_cliff_launcher_tdd.py
group 6 path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json
group 7: docs(build-release-lifecycle): record step 4 validation
group 7 path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: tests/unit/tools/release_workflow/git_write_simulation.py
staged path: tests/unit/tools/release_workflow/minimum_support.py
staged path: tests/unit/tools/release_workflow/repository_simulation.py
staged path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
staged path: tests/unit/tools/release_workflow/test_configuration/test_configuration_tdd.py
staged path: tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_closure_tdd.py
staged path: tests/unit/tools/release_workflow/test_git/test_git_releases_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_cliff_launcher/test_git_cliff_launcher_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json
staged path: tests/unit/tools/release_workflow/test_git_refs/test_git_refs_tdd.py
staged path: tests/unit/tools/release_workflow/test_invocation/test_invocation_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_tooling/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_tooling/test_lifecycle_tooling_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/test_lifecycle_tooling_minimum_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/test_tooling_private_namespace_tdd.py
staged path: tests/unit/tools/release_workflow/test_version_commands/test_version_commands_tdd.py
staged path: tools/release_workflow/__init__.py
staged path: tools/release_workflow/changelog/inputs.py
staged path: tools/release_workflow/cli.py
staged path: tools/release_workflow/configuration.py
staged path: tools/release_workflow/executable_inputs.py
staged path: tools/release_workflow/git.py
staged path: tools/release_workflow/git_cliff/launcher.py
staged path: tools/release_workflow/git_refs.py
staged path: tools/release_workflow/invocation.py
staged path: tools/release_workflow/lifecycle/__init__.py
staged path: tools/release_workflow/lifecycle/minimum_class.py
staged path: tools/release_workflow/lifecycle/tooling.py
staged path: tools/release_workflow/lifecycle/tooling_minimum.py
staged path: tools/release_workflow/versions.py
```

### Validation scope for step 4 build-release-lifecycle (round 1)

Validation scope: the whole suite.

### Requestor assessment for step 4 build-release-lifecycle (round 1)

Step 4 is fully implemented, as recorded in the validation plan.

- **Tests**: the version, the comparison, each fetch outcome, the private tags, the fingerprint, the policy, the options and the identifiers have their own cases. Every shipped command also runs below the minimum.
- **Static checks**: `check.bat` is green (pyright, ruff, radon, vulture, line counts and Markdown included).
- **Validation**: `ghog day --full=speed --whole-suite` finished with `exit=0` on the staged tree, with no duration outlier and no exclusion.
- **Coverage**: that run measured 100% over its `tools` source scope.
- **Architecture**: refs, mutex and process identity reach the check through `MinimumPorts`. One point is left for later: `git.py` has 562 lines, above the 550 the plan aims for.
- **Performance**: a project without a minimum pays one more read of `.release.ini` and no Git call.
- **Feature integrity**: no existing feature is lost.

### Implementation report for step 4 build-release-lifecycle (round 1)

A declared `[tooling] minimum-version` is now compared with the tooling's own version before any other declaration is read. Writers stop below it, readers warn. `lifecycle/tooling_minimum.py` holds the version, the single fetch and the private tags. `lifecycle/tooling.py` holds the fingerprint and the policy for a modified tooling. The seven lifecycle options parse, and every shipped command refuses them.

Points for your judgment:

- **`select_range` instead of `release_history`.** The plan names the second. I use the first at HEAD, which is the first selection of the second, so an old ambiguous release does not make the version unknown.
- **Only the comparison is wired.** The fetch, the private tags, the fingerprint and the policy have no production caller yet; Step 6 and later steps are the first. The four writers stop without a fetch, as the plan says.
- **Three readers warn and still fail.** `versions list`, `versions check` and `fixes dry-run` need a declaration they may not trust, so they warn and end with status 2. `version` and `versions range` answer.
- **A minimum raised during a run.** `read_domain` refuses a minimum higher than the one compared. The plan does not ask for it.
- **A failed fetch always stops**, even when the tags it added would be enough.
- **An existing namespace of this process is refused**, neither read nor deleted.
- **Files beyond the plan's list**: `minimum_class.py`, `git.py`, `git_refs.py`, `executable_inputs.py`, `versions.py`, `changelog/inputs.py`, `minimum_support.py`, the two simulations and the tests of these modules.

Several gate runs failed on timing before the green one. `test_frozen_inputs_root_only`, of item 4, went over its CPU limit of 0.1 s at 0.109 s to 0.266 s, and `test_empty_collected_module_is_validated` once at 0.156 s. This step does not touch either test; it adds about 1 ms to the first. Another project's checks were running on the machine during at least part of that time. I tried a faster changelog parser, but repeated measurements of the first test showed no gain, so that change was removed. The first test stays close to its limit and can fail again on a loaded machine.

Real Git 2.56.1 was used once, in temporary SHA-1 and SHA-256 repositories, for the namespace listing and the batch deletion. The fetch into a private namespace was not repeated there; Step 3 ran it, and Step 14 owes the native record.

No test exclusion was added and no baseline was raised.

Writer notes: `.reviews/a.build-release-lifecycle.step4.journal.md` and `.reviews/a.build-release-lifecycle.step4.handoff.md`.

### Change summary for step 4 build-release-lifecycle (round 1)

32 staged paths, in seven `a.commit` groups:

- **Group 1: private tag refs**
  - `tools/release_workflow/git.py`
  - `tools/release_workflow/git_refs.py`
  - `tests/unit/tools/release_workflow/git_write_simulation.py`
  - `tests/unit/tools/release_workflow/repository_simulation.py`
  - `tests/unit/tools/release_workflow/test_git/test_git_releases_tdd.py`
  - `tests/unit/tools/release_workflow/test_git_refs/test_git_refs_tdd.py`
- **Group 2: tooling minimum in the configuration**
  - `tools/release_workflow/configuration.py`
  - `tools/release_workflow/changelog/inputs.py`
  - `tests/unit/tools/release_workflow/test_configuration/test_configuration_tdd.py`
- **Group 3: tooling version and minimum**
  - `tools/release_workflow/__init__.py`
  - `tools/release_workflow/lifecycle/__init__.py`
  - `tools/release_workflow/lifecycle/tooling_minimum.py`
  - `tests/unit/tools/release_workflow/minimum_support.py`
  - `tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/__init__.py`
  - `tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/test_lifecycle_tooling_minimum_tdd.py`
  - `tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/test_tooling_private_namespace_tdd.py`
  - `tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_closure_tdd.py`
- **Group 4: tooling fingerprint and policy**
  - `tools/release_workflow/executable_inputs.py`
  - `tools/release_workflow/lifecycle/tooling.py`
  - `tests/unit/tools/release_workflow/test_lifecycle_tooling/__init__.py`
  - `tests/unit/tools/release_workflow/test_lifecycle_tooling/test_lifecycle_tooling_tdd.py`
- **Group 5: command classes and lifecycle options**
  - `tools/release_workflow/lifecycle/minimum_class.py`
  - `tools/release_workflow/cli.py`
  - `tools/release_workflow/invocation.py`
  - `tools/release_workflow/versions.py`
  - `tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py`
  - `tests/unit/tools/release_workflow/test_invocation/test_invocation_tdd.py`
  - `tests/unit/tools/release_workflow/test_version_commands/test_version_commands_tdd.py`
- **Group 6: gcliff below the minimum**
  - `tools/release_workflow/git_cliff/launcher.py`
  - `tests/unit/tools/release_workflow/test_git_cliff_launcher/test_git_cliff_launcher_tdd.py`
  - `tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json`
- **Group 7: step 4 validation**
  - `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`

### Writer response for step 4 build-release-lifecycle (round 1)

Writer response:

Round 1: there is no earlier feedback to answer and no disagreement.

### Reviewer focus for step 4 build-release-lifecycle (round 1)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-4-round-1 -->

## Round 1 by reviewer - Step 4

- Recorded: 2026-12-23T22:03:21+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 4
- Outcome: answer

### Assessed index identity for step 4 build-release-lifecycle (exchange 1) (round 1)

Baseline index tree: e9e5bfa559dc2a51554a7df055b8d2493950cf41

Assessed index tree: cea7806a753bbc4159142917746a869cfe33c530

### Implementation check for step 4 build-release-lifecycle (exchange 1) (round 1)

Result:

No. Step 4 has NOT been fully implemented.

I checked the staged implementation, tests, native record and validation rows against Step 4 and its design. The minimum can be bypassed on reload, private tag cleanup can fail on valid names, and the fingerprint cannot yet recheck the tooling with the original trailer and normalized self-release state.

The HEAD selection via `select_range` meets the reachable release rule without walking every historical range. The four standalone writers correctly defer fetching until Step 6. The three readers that need declarations warn and explain their status 2. A failed fetch blocks even when it added enough tags, and the owner collision check preserves pre-existing refs. The seven option mappings and four identifier patterns match the plan. The supporting adapter and simulation changes fit the step. At 562 lines `git.py` is below the 650 ceiling.

Validation plan effects:

Changed only the Step 4 verdict and related assessment rows, including four missing-work bullets. The exact No sentence and heading are present. Markdown lint passed.

### Pre-repair mandatory checks and coverage for step 4 build-release-lifecycle (exchange 1) (round 1)

The bound whole-suite speed fingerprint matches the request. The writer reported green static checks and a final exit of zero, no exclusions or outliers, and 100% line coverage of measured `tools` sources. Earlier timing failures involved two unchanged tests. No baseline increase was reported. I checked the refreshed `final` native record, command matrix, private namespace failure cases, minimum comparisons and policy tests statically. Tests, support modules and initializers are outside the coverage claim. I found no unreferenced top-level symbol there. The four scenarios below remain uncovered. I did not repeat the walk or measure coverage. Native namespace listing and deletion in both object formats were reported by the writer. Step 14 owns the full native record.

### Resolved validation set and sources for step 4 build-release-lifecycle (exchange 1) (round 1)

The project supplies `ghog day --full=speed --whole-suite`. The request and current resolver agree.

### Resolver drift and direction for step 4 build-release-lifecycle (exchange 1) (round 1)

None. No command or source was added or removed.

### Repository state around validation for step 4 build-release-lifecycle (exchange 1) (round 1)

The baseline matches the requested tree `e9e5bfa559dc2a51554a7df055b8d2493950cf41`. The assessed tree is `cea7806a753bbc4159142917746a869cfe33c530`. The state comparison flagged the validation plan and index. Patch attribution and the staged diff isolate those changes to the Step 4 review notes. No other tracked or untracked change appeared. The umbrella digest and scope are unchanged.

### Repair inventory for step 4 build-release-lifecycle (exchange 1) (round 1)

Repairs made:

- Polishing only. Updated the Step 4 assessment in `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`. No implementation, tests or grouping changed.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`

### Commit plan assessment for step 4 build-release-lifecycle (exchange 1) (round 1)

The independent checker returned `valid`, `ready=true`, with 32 staged paths and no diagnostics before and after the review notes. Membership, scope, order and subjects match the request and staged work. I left `a.commit` unchanged. Group 7's body assumes completion and needs to reflect the next verdict before committing.

1. `feat(release): read and delete private tag refs` (6 paths)
2. `feat(release): read the tooling minimum alone` (3 paths)
3. `feat(release): compare the tooling with its minimum` (8 paths)
4. `feat(release): fingerprint the tooling that runs` (4 paths)
5. `feat(release): give commands a class and options` (7 paths)
6. `feat(gcliff): refuse a pin the tooling cannot trust` (3 paths)
7. `docs(build-release-lifecycle): record step 4 validation` (1 path)

### Findings and boundaries for step 4 build-release-lifecycle (exchange 1) (round 1)

Unresolved findings:

- High. `tools/release_workflow/invocation.py:241-254` and `git_cliff/launcher.py:118-121` check one read and then call `configuration.py:199-208` for another. If the first read has no minimum or requires 1.2.0 and the second requires 2.0.0, tooling 1.2.0 can use the second file's declarations or provision its pin. Even the fresh changelog check trusts the second file's minimum as already checked. Use the same parsed snapshot or guard the second minimum before domain validation. Cover both transitions in the CLI and launcher, including prevention of unchecked writes and provisioning.
- Medium. `tools/release_workflow/git_refs.py:34,103-113` rejects a valid nonbreaking space via `\s` and splits a valid U+2028 inside a name via `splitlines()`. Git accepted both in `check-ref-format`. The wildcard fetch includes non-release tags. A single such name can prevent listing or block the whole deletion batch, since `lifecycle/tooling_minimum.py:175-199` only retries individual refs on a refused write. Preserve Git's actual delimiters and ref syntax. Test both names mixed with ordinary tags through successful and failed fetch cleanup while preserving other owners and project tags.
- Medium. `tools/release_workflow/lifecycle/tooling.py:82-91` always calls `queries.describe()`, including a second observation. Ignoring the result in equality still copies the index and can fail a recheck on an irrelevant Git call. Design lines 857-861 require capturing the trailer once. Provide a recheck using the saved value and test that a second describe call would fail while tag-only drift passes and actual edits fail.
- Medium. `tools/release_workflow/lifecycle/tooling.py:56-60,85,103` retains only raw working bytes as a digest. A kept, already dirty document with identical normalized content but a CRLF to LF change then looks changed during self-release. The original normalized state cannot be recovered from that digest. Capture the working state with Git's path rules for self-release comparison per design lines 1242-1252. Test an equivalent rewrite, a genuine edit and an index-only change.

Boundary-crossing work: None.

### Writer instructions for step 4 build-release-lifecycle (exchange 1) (round 1)

Resolve the four findings with regression tests, refresh the native record for changed inputs and rerun the bound validation. Update the Step 4 rows and commit descriptions to match the result, then request review again.

### Decision rationale for step 4 build-release-lifecycle (exchange 1) (round 1)

Exact identity, attributable staging and mechanical commit grouping pass. Completeness, test adequacy and resolution of findings fail. The reported green walk does not cover the missing cases. The reviewer made only a polishing change to the validation plan. Changes are requested.

### Final reviewer decision for step 4 build-release-lifecycle (exchange 1) (round 1)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-4-round-1 -->

## Round 2 by requestor - Step 4

- Recorded: 2026-12-23T22:19:37+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 4
- Outcome: request

### Review identity for step 4 build-release-lifecycle (round 2)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
Implementation step: 4
Review round: 2

### Code review evidence for step 4 build-release-lifecycle (round 2)

request_index_tree: 96b5c7cefcd580cbdf241aed4ea0e811b1c3c50c
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): read and delete private tag refs
group 1 path: tools/release_workflow/git.py
group 1 path: tools/release_workflow/git_refs.py
group 1 path: tests/unit/tools/release_workflow/git_write_simulation.py
group 1 path: tests/unit/tools/release_workflow/repository_simulation.py
group 1 path: tests/unit/tools/release_workflow/test_git/test_git_releases_tdd.py
group 1 path: tests/unit/tools/release_workflow/test_git_refs/test_git_refs_tdd.py
group 2: feat(release): read the tooling minimum alone
group 2 path: tools/release_workflow/configuration.py
group 2 path: tools/release_workflow/changelog/inputs.py
group 2 path: tests/unit/tools/release_workflow/test_configuration/test_configuration_tdd.py
group 3: feat(release): compare the tooling with its minimum
group 3 path: tools/release_workflow/__init__.py
group 3 path: tools/release_workflow/lifecycle/__init__.py
group 3 path: tools/release_workflow/lifecycle/tooling_minimum.py
group 3 path: tests/unit/tools/release_workflow/minimum_support.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/test_lifecycle_tooling_minimum_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/test_tooling_private_namespace_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_closure_tdd.py
group 4: feat(release): fingerprint the tooling that runs
group 4 path: tools/release_workflow/executable_inputs.py
group 4 path: tools/release_workflow/git_queries.py
group 4 path: tools/release_workflow/lifecycle/tooling.py
group 4 path: tests/unit/tools/release_workflow/test_git_queries/test_git_queries_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_lifecycle_tooling/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_lifecycle_tooling/test_lifecycle_tooling_tdd.py
group 5: feat(release): give commands a class and options
group 5 path: tools/release_workflow/lifecycle/minimum_class.py
group 5 path: tools/release_workflow/cli.py
group 5 path: tools/release_workflow/invocation.py
group 5 path: tools/release_workflow/versions.py
group 5 path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
group 5 path: tests/unit/tools/release_workflow/test_invocation/test_invocation_tdd.py
group 5 path: tests/unit/tools/release_workflow/test_version_commands/test_version_commands_tdd.py
group 6: feat(gcliff): refuse a pin the tooling cannot trust
group 6 path: tools/release_workflow/git_cliff/launcher.py
group 6 path: tests/unit/tools/release_workflow/test_git_cliff_launcher/test_git_cliff_launcher_tdd.py
group 6 path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json
group 7: docs(build-release-lifecycle): record step 4 validation
group 7 path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: tests/unit/tools/release_workflow/git_write_simulation.py
staged path: tests/unit/tools/release_workflow/minimum_support.py
staged path: tests/unit/tools/release_workflow/repository_simulation.py
staged path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
staged path: tests/unit/tools/release_workflow/test_configuration/test_configuration_tdd.py
staged path: tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_closure_tdd.py
staged path: tests/unit/tools/release_workflow/test_git/test_git_releases_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_cliff_launcher/test_git_cliff_launcher_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json
staged path: tests/unit/tools/release_workflow/test_git_queries/test_git_queries_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_refs/test_git_refs_tdd.py
staged path: tests/unit/tools/release_workflow/test_invocation/test_invocation_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_tooling/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_tooling/test_lifecycle_tooling_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/test_lifecycle_tooling_minimum_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/test_tooling_private_namespace_tdd.py
staged path: tests/unit/tools/release_workflow/test_version_commands/test_version_commands_tdd.py
staged path: tools/release_workflow/__init__.py
staged path: tools/release_workflow/changelog/inputs.py
staged path: tools/release_workflow/cli.py
staged path: tools/release_workflow/configuration.py
staged path: tools/release_workflow/executable_inputs.py
staged path: tools/release_workflow/git.py
staged path: tools/release_workflow/git_cliff/launcher.py
staged path: tools/release_workflow/git_queries.py
staged path: tools/release_workflow/git_refs.py
staged path: tools/release_workflow/invocation.py
staged path: tools/release_workflow/lifecycle/__init__.py
staged path: tools/release_workflow/lifecycle/minimum_class.py
staged path: tools/release_workflow/lifecycle/tooling.py
staged path: tools/release_workflow/lifecycle/tooling_minimum.py
staged path: tools/release_workflow/versions.py
```

### Validation scope for step 4 build-release-lifecycle (round 2)

Validation scope: the whole suite.

### Requestor assessment for step 4 build-release-lifecycle (round 2)

Step 4 is fully implemented, as recorded in the validation plan.

- **Tests**: the version, the comparison, each fetch outcome, the private tags, the fingerprint, the policy, the options and the identifiers have their own cases. Every shipped command also runs below the minimum. Each finding of round 1 has its regressions.
- **Static checks**: `check.bat` is green (pyright, ruff, radon, vulture, line counts and Markdown included).
- **Validation**: `ghog day --full=speed --whole-suite` finished with `exit=0` on the staged tree, with no duration outlier and no exclusion.
- **Coverage**: that run measured 100% over its `tools` source scope.
- **Architecture**: refs, mutex and process identity reach the check through `MinimumPorts`. One point is left for later: `git.py` has 562 lines, above the 550 the plan aims for.
- **Performance**: `.release.ini` is read once, as before this step, and a second observation of the tooling runs no `describe`.
- **Feature integrity**: no existing feature is lost.

### Implementation report for step 4 build-release-lifecycle (round 2)

The four findings of round 1 are fixed, each with regressions. I checked the Git behavior behind the last three with Git 2.56.1, in temporary SHA-1 and SHA-256 repositories.

- **One reading of the declarations**: `read_declarations` replaces `read_minimum`. The CLI and `gcliff` compare its minimum, then `load_configuration` validates that same reading. Tests replace the file right after the reading, with a minimum added and with one raised: the CLI keeps the compared declarations and `gcliff` never sees the new pin. The locked changelog pass still reads the file again and refuses a minimum higher than the compared one.
- **Tag names**: `GitRefs.under` ends a record at a line feed only. `checked_ref` refuses the ASCII space, control characters and Git's reserved characters, and accepts every other space. The private namespace is emptied after a successful and a failed fetch, with a no-break space and a line separator in two names. Project tags and another run's namespace are unchanged.
- **Second observation**: `ToolingFingerprint.recapture` keeps the first description and never runs `describe`. The test makes any second `describe` fail.
- **Self-release comparison**: each differing file keeps the blob Git would store for it, from one new `GitQueries.content_ids` call that stores nothing. `differences(..., self_release=True)` compares those blobs. Another line ending of a kept edit is no change; new content, a staged-only change and a deletion are.

Points for your judgment:

- **A self-release comparison leaves HEAD out.** The release moves it, so the caller must check that HEAD is the release commit. The later step that revalidates at `post` owes that check, with the owned paths it may ignore.
- **A path with a line feed, or starting with a quote, is refused** by `content_ids`, since Git reads one path per line there.
- **A consumer's comparison stays on raw bytes**, as the design asks for a changed digest.
- The points of round 1 on the version source, the unwired fetch and the size of `git.py` still stand.

The native record was made again at milestone `final`, since `invocation.py` and the launcher changed.

No test exclusion was added and no baseline was raised.

Writer notes: `.reviews/a.build-release-lifecycle.step4.journal.md` and `.reviews/a.build-release-lifecycle.step4.handoff.md`.

### Change summary for step 4 build-release-lifecycle (round 2)

34 staged paths, in seven `a.commit` groups:

- **Group 1: private tag refs**
  - `tools/release_workflow/git.py`
  - `tools/release_workflow/git_refs.py`
  - `tests/unit/tools/release_workflow/git_write_simulation.py`
  - `tests/unit/tools/release_workflow/repository_simulation.py`
  - `tests/unit/tools/release_workflow/test_git/test_git_releases_tdd.py`
  - `tests/unit/tools/release_workflow/test_git_refs/test_git_refs_tdd.py`
- **Group 2: tooling minimum in the configuration**
  - `tools/release_workflow/configuration.py`
  - `tools/release_workflow/changelog/inputs.py`
  - `tests/unit/tools/release_workflow/test_configuration/test_configuration_tdd.py`
- **Group 3: tooling version and minimum**
  - `tools/release_workflow/__init__.py`
  - `tools/release_workflow/lifecycle/__init__.py`
  - `tools/release_workflow/lifecycle/tooling_minimum.py`
  - `tests/unit/tools/release_workflow/minimum_support.py`
  - `tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/__init__.py`
  - `tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/test_lifecycle_tooling_minimum_tdd.py`
  - `tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/test_tooling_private_namespace_tdd.py`
  - `tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_closure_tdd.py`
- **Group 4: tooling fingerprint and policy**
  - `tools/release_workflow/executable_inputs.py`
  - `tools/release_workflow/git_queries.py`
  - `tools/release_workflow/lifecycle/tooling.py`
  - `tests/unit/tools/release_workflow/test_git_queries/test_git_queries_tdd.py`
  - `tests/unit/tools/release_workflow/test_lifecycle_tooling/__init__.py`
  - `tests/unit/tools/release_workflow/test_lifecycle_tooling/test_lifecycle_tooling_tdd.py`
- **Group 5: command classes and lifecycle options**
  - `tools/release_workflow/lifecycle/minimum_class.py`
  - `tools/release_workflow/cli.py`
  - `tools/release_workflow/invocation.py`
  - `tools/release_workflow/versions.py`
  - `tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py`
  - `tests/unit/tools/release_workflow/test_invocation/test_invocation_tdd.py`
  - `tests/unit/tools/release_workflow/test_version_commands/test_version_commands_tdd.py`
- **Group 6: gcliff below the minimum**
  - `tools/release_workflow/git_cliff/launcher.py`
  - `tests/unit/tools/release_workflow/test_git_cliff_launcher/test_git_cliff_launcher_tdd.py`
  - `tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json`
- **Group 7: step 4 validation**
  - `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`

Group 4 has two more paths than in round 1, `git_queries.py` and its test. The order and subjects are unchanged. The bodies of groups 1, 2, 4, 5 and 6 now describe the repairs.

### Writer response for step 4 build-release-lifecycle (round 2)

Writer response:

All four findings of round 1 are accepted and fixed. There is no disagreement.

Your notes in the validation plan were right for the tree you assessed. With the work done, I set the verdict back to Yes, removed the list of missing work and named the new regressions in the coverage check.

### Reviewer focus for step 4 build-release-lifecycle (round 2)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-4-round-2 -->

## Round 2 by reviewer - Step 4

- Recorded: 2026-12-23T22:23:49+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 4
- Outcome: answer

### Assessed index identity for step 4 build-release-lifecycle (exchange 1) (round 2)

Baseline index tree: 96b5c7cefcd580cbdf241aed4ea0e811b1c3c50c

Assessed index tree: 04bd86754304469dae9e00e36705a9c384fd02fc

### Implementation check for step 4 build-release-lifecycle (exchange 1) (round 2)

Result:

No. Step 4 has NOT been fully implemented.

All four round 1 cases are resolved. The CLI and launcher validate the same declarations they compared, and the locked domain read still rejects a new or raised minimum. Private refs preserve Unicode whitespace through listing and cleanup. The second observation reuses the trailer. Git normalization now handles regular files, including equivalent line endings and genuine edits. Two changes to already dirty non-regular paths can still escape both comparisons.

Using the HEAD selector, leaving the expected release commit and owned-path proof to Step 11, and deferring standalone writer fetches to Step 6 fit the design. Refusing line feeds and initial quotes in the Git input is appropriate for the Windows target. The supporting adapters and simulations belong here. The 562 lines of `git.py` remain below the 650 ceiling.

Validation plan effects:

Updated the Step 4 verdict, missing work, coverage assessment, regular-file qualification and line count. The exact No sentence and missing-work heading are present. Markdown lint passed.

### Pre-repair mandatory checks and coverage for step 4 build-release-lifecycle (exchange 1) (round 2)

The whole-suite speed fingerprint matches. The writer reported green static checks, exit zero on the bound walk, no outliers or exclusions in that run, no baseline increase and 100% line coverage over measured `tools` sources. That claim excludes tests, support code outside the source set and omitted initializers. Static review found no unused top-level addition in the excluded files. I checked the new regression cases and the refreshed `final` native record. The writer reported Git checks in both object formats. The full native milestone belongs to Step 14. I did not repeat the walk or measure coverage. The remaining scenarios lack regression coverage.

### Resolved validation set and sources for step 4 build-release-lifecycle (exchange 1) (round 2)

The project supplies `ghog day --full=speed --whole-suite`. The request and current resolver agree.

### Resolver drift and direction for step 4 build-release-lifecycle (exchange 1) (round 2)

None. No command or source was added or removed.

### Repository state around validation for step 4 build-release-lifecycle (exchange 1) (round 2)

The baseline matches the requested tree `96b5c7cefcd580cbdf241aed4ea0e811b1c3c50c`. The assessed tree is `04bd86754304469dae9e00e36705a9c384fd02fc`. The comparison flagged the validation plan and index. The attributed patch and staged diff isolate those changes to the Step 4 assessment. No other tracked or untracked change appeared. The umbrella digest and scope are unchanged.

### Repair inventory for step 4 build-release-lifecycle (exchange 1) (round 2)

Repairs made:

- Polishing only. Updated the Step 4 assessment in `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`. No implementation, tests or grouping changed.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`

### Commit plan assessment for step 4 build-release-lifecycle (exchange 1) (round 2)

The independent checker returned `valid`, `ready=true`, with 34 staged paths and no diagnostics before and after the review notes. Membership, scope, order and subjects match the request and staged work. I left `a.commit` unchanged. Group 7's body assumes completion and needs to reflect the next verdict before committing.

1. `feat(release): read and delete private tag refs` (6 paths)
2. `feat(release): read the tooling minimum alone` (3 paths)
3. `feat(release): compare the tooling with its minimum` (8 paths)
4. `feat(release): fingerprint the tooling that runs` (6 paths)
5. `feat(release): give commands a class and options` (7 paths)
6. `feat(gcliff): refuse a pin the tooling cannot trust` (3 paths)
7. `docs(build-release-lifecycle): record step 4 validation` (1 path)

### Findings and boundaries for step 4 build-release-lifecycle (exchange 1) (round 2)

Unresolved findings:

- High. `tools/release_workflow/lifecycle/tooling.py:69-73,112-115` stores the same directory marker for every differing submodule. `git_queries.py:134-137` drops the porcelain submodule field and keeps only the index object. The staged repository has mode 160000 entries for `tools/batcolors` and `tools/dev_workflow`. With index commit A, a checkout at B followed by C during the gate can give the same `.M`, index A and directory marker twice. Both comparisons then pass a changed tracked path, contrary to design lines 857-864 and 1242-1252. Keep the actual checked-out commit and Git-visible submodule state through the adapter. Test unchanged, B to C and a change of dirty flags with a fixed index in both comparisons. The porcelain flags alone cannot distinguish B from C.
- Medium. `tools/release_workflow/lifecycle/tooling.py:69-73,113-114` follows file symlinks and collapses dangling links to one marker. A tracked symbolic link already pointing away from its indexed target can be retargeted to another missing path with the same status, index and marker. Git stores the link text, so this is a real change. Capture the link itself before following files, preserving any needed executable input checks. Cover changed dangling targets and distinct targets with equal file contents. A simulated regression can cover hosts without native symlink privileges.

Boundary-crossing work: None.

### Writer instructions for step 4 build-release-lifecycle (exchange 1) (round 2)

Preserve the Git identity of differing submodules and symbolic links in the fingerprint. Add regression cases for both comparisons, refresh affected evidence, rerun the bound validation and update Step 4 and its commit descriptions before requesting review again.

### Decision rationale for step 4 build-release-lifecycle (exchange 1) (round 2)

Exact identity, staged attribution and commit grouping pass. Completeness, test adequacy and absence of unresolved findings fail. The four earlier scenarios are closed, but two tracked changes can still pass unnoticed. Reviewer changes were polishing only. Changes are requested.

### Final reviewer decision for step 4 build-release-lifecycle (exchange 1) (round 2)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-4-round-2 -->

## Round 3 by requestor - Step 4

- Recorded: 2026-12-23T22:35:22+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 4
- Outcome: request

### Review identity for step 4 build-release-lifecycle (round 3)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
Implementation step: 4
Review round: 3

### Code review evidence for step 4 build-release-lifecycle (round 3)

request_index_tree: 48e5b06567c80bd4cb3acc482ee9404f9fb93940
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): read and delete private tag refs
group 1 path: tools/release_workflow/git.py
group 1 path: tools/release_workflow/git_refs.py
group 1 path: tests/unit/tools/release_workflow/git_write_simulation.py
group 1 path: tests/unit/tools/release_workflow/repository_simulation.py
group 1 path: tests/unit/tools/release_workflow/test_git/test_git_releases_tdd.py
group 1 path: tests/unit/tools/release_workflow/test_git_refs/test_git_refs_tdd.py
group 2: feat(release): read the tooling minimum alone
group 2 path: tools/release_workflow/configuration.py
group 2 path: tools/release_workflow/changelog/inputs.py
group 2 path: tests/unit/tools/release_workflow/test_configuration/test_configuration_tdd.py
group 3: feat(release): compare the tooling with its minimum
group 3 path: tools/release_workflow/__init__.py
group 3 path: tools/release_workflow/lifecycle/__init__.py
group 3 path: tools/release_workflow/lifecycle/tooling_minimum.py
group 3 path: tests/unit/tools/release_workflow/minimum_support.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/test_lifecycle_tooling_minimum_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/test_tooling_private_namespace_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_closure_tdd.py
group 4: feat(release): fingerprint the tooling that runs
group 4 path: tools/release_workflow/executable_inputs.py
group 4 path: tools/release_workflow/git_queries.py
group 4 path: tools/release_workflow/lifecycle/tooling.py
group 4 path: tests/unit/tools/release_workflow/test_git_queries/test_git_queries_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_lifecycle_tooling/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_lifecycle_tooling/test_lifecycle_tooling_tdd.py
group 5: feat(release): give commands a class and options
group 5 path: tools/release_workflow/lifecycle/minimum_class.py
group 5 path: tools/release_workflow/cli.py
group 5 path: tools/release_workflow/invocation.py
group 5 path: tools/release_workflow/versions.py
group 5 path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
group 5 path: tests/unit/tools/release_workflow/test_invocation/test_invocation_tdd.py
group 5 path: tests/unit/tools/release_workflow/test_version_commands/test_version_commands_tdd.py
group 6: feat(gcliff): refuse a pin the tooling cannot trust
group 6 path: tools/release_workflow/git_cliff/launcher.py
group 6 path: tests/unit/tools/release_workflow/test_git_cliff_launcher/test_git_cliff_launcher_tdd.py
group 6 path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json
group 7: docs(build-release-lifecycle): record step 4 validation
group 7 path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: tests/unit/tools/release_workflow/git_write_simulation.py
staged path: tests/unit/tools/release_workflow/minimum_support.py
staged path: tests/unit/tools/release_workflow/repository_simulation.py
staged path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
staged path: tests/unit/tools/release_workflow/test_configuration/test_configuration_tdd.py
staged path: tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_closure_tdd.py
staged path: tests/unit/tools/release_workflow/test_git/test_git_releases_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_cliff_launcher/test_git_cliff_launcher_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json
staged path: tests/unit/tools/release_workflow/test_git_queries/test_git_queries_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_refs/test_git_refs_tdd.py
staged path: tests/unit/tools/release_workflow/test_invocation/test_invocation_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_tooling/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_tooling/test_lifecycle_tooling_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/test_lifecycle_tooling_minimum_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/test_tooling_private_namespace_tdd.py
staged path: tests/unit/tools/release_workflow/test_version_commands/test_version_commands_tdd.py
staged path: tools/release_workflow/__init__.py
staged path: tools/release_workflow/changelog/inputs.py
staged path: tools/release_workflow/cli.py
staged path: tools/release_workflow/configuration.py
staged path: tools/release_workflow/executable_inputs.py
staged path: tools/release_workflow/git.py
staged path: tools/release_workflow/git_cliff/launcher.py
staged path: tools/release_workflow/git_queries.py
staged path: tools/release_workflow/git_refs.py
staged path: tools/release_workflow/invocation.py
staged path: tools/release_workflow/lifecycle/__init__.py
staged path: tools/release_workflow/lifecycle/minimum_class.py
staged path: tools/release_workflow/lifecycle/tooling.py
staged path: tools/release_workflow/lifecycle/tooling_minimum.py
staged path: tools/release_workflow/versions.py
```

### Validation scope for step 4 build-release-lifecycle (round 3)

Validation scope: the whole suite.

### Requestor assessment for step 4 build-release-lifecycle (round 3)

Step 4 is fully implemented, as recorded in the validation plan.

- **Tests**: the version, the comparison, each fetch outcome, the private tags, the fingerprint, the policy, the options and the identifiers have their own cases. Every shipped command also runs below the minimum. Each finding of rounds 1 and 2 has its regressions.
- **Static checks**: `check.bat` is green (pyright, ruff, radon, vulture, line counts and Markdown included).
- **Validation**: `ghog day --full=speed --whole-suite` finished with `exit=0` on the staged tree, with no duration outlier and no exclusion.
- **Coverage**: that run measured 100% over its `tools` source scope.
- **Architecture**: refs, mutex and process identity reach the check through `MinimumPorts`. One point is left for later: `git.py` has 562 lines, above the 550 the plan aims for.
- **Performance**: `.release.ini` is read once, as before this step, and a second observation of the tooling runs no `describe`. A differing submodule costs three more Git calls, an unchanged one none.
- **Feature integrity**: no existing feature is lost.

### Implementation report for step 4 build-release-lifecycle (round 3)

The two findings of round 2 are fixed, each with regressions for both comparisons.

- **Submodules**: `parse_status` keeps the submodule field of a record and refuses a malformed one. `GitQueries.submodule` gives the queries of its own checkout, or `None` when it has no Git data of its own, since the repository around it would answer instead. A differing submodule is recorded by its flags, its checked-out commit and its own differing files, read the same way as those of the tooling. An unchanged one costs no call.
- **Links**: a link is recorded by its target, beside the digest of what it leads to. A consumer's comparison sees both, a self-release only the target, as Git stores it. A link that Git wrote as a plain file, without link support, is compared by its bytes.

Tests keep the index entry fixed and cover an unchanged submodule, a second move, an edit, a new untracked file, an edit after an edit, another line ending inside one and one that is not checked out. For links they cover another missing target and another target of equal content.

With Git 2.56.1, in temporary SHA-1 and SHA-256 repositories, an unchanged submodule gave no difference; a second move under one index entry and a second edit inside it were both seen. Links are simulated only: creating one needs a privilege this machine does not grant.

Points for your judgment:

- **More untracked files in a submodule that already has some** are not seen. The design ignores untracked files outside the executable inputs, and no such input lies in a submodule.
- **A junction is recorded like a link**, by its target.
- The points of rounds 1 and 2 still stand: the version source, the unwired fetch, the size of `git.py`, and HEAD left to the caller in a self-release comparison.

The native record was not made again, since none of its sources changed.

No test exclusion was added and no baseline was raised.

Writer notes: `.reviews/a.build-release-lifecycle.step4.journal.md` and `.reviews/a.build-release-lifecycle.step4.handoff.md`.

### Change summary for step 4 build-release-lifecycle (round 3)

34 staged paths, in seven `a.commit` groups:

- **Group 1: private tag refs**
  - `tools/release_workflow/git.py`
  - `tools/release_workflow/git_refs.py`
  - `tests/unit/tools/release_workflow/git_write_simulation.py`
  - `tests/unit/tools/release_workflow/repository_simulation.py`
  - `tests/unit/tools/release_workflow/test_git/test_git_releases_tdd.py`
  - `tests/unit/tools/release_workflow/test_git_refs/test_git_refs_tdd.py`
- **Group 2: tooling minimum in the configuration**
  - `tools/release_workflow/configuration.py`
  - `tools/release_workflow/changelog/inputs.py`
  - `tests/unit/tools/release_workflow/test_configuration/test_configuration_tdd.py`
- **Group 3: tooling version and minimum**
  - `tools/release_workflow/__init__.py`
  - `tools/release_workflow/lifecycle/__init__.py`
  - `tools/release_workflow/lifecycle/tooling_minimum.py`
  - `tests/unit/tools/release_workflow/minimum_support.py`
  - `tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/__init__.py`
  - `tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/test_lifecycle_tooling_minimum_tdd.py`
  - `tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/test_tooling_private_namespace_tdd.py`
  - `tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_closure_tdd.py`
- **Group 4: tooling fingerprint and policy**
  - `tools/release_workflow/executable_inputs.py`
  - `tools/release_workflow/git_queries.py`
  - `tools/release_workflow/lifecycle/tooling.py`
  - `tests/unit/tools/release_workflow/test_git_queries/test_git_queries_tdd.py`
  - `tests/unit/tools/release_workflow/test_lifecycle_tooling/__init__.py`
  - `tests/unit/tools/release_workflow/test_lifecycle_tooling/test_lifecycle_tooling_tdd.py`
- **Group 5: command classes and lifecycle options**
  - `tools/release_workflow/lifecycle/minimum_class.py`
  - `tools/release_workflow/cli.py`
  - `tools/release_workflow/invocation.py`
  - `tools/release_workflow/versions.py`
  - `tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py`
  - `tests/unit/tools/release_workflow/test_invocation/test_invocation_tdd.py`
  - `tests/unit/tools/release_workflow/test_version_commands/test_version_commands_tdd.py`
- **Group 6: gcliff below the minimum**
  - `tools/release_workflow/git_cliff/launcher.py`
  - `tests/unit/tools/release_workflow/test_git_cliff_launcher/test_git_cliff_launcher_tdd.py`
  - `tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json`
- **Group 7: step 4 validation**
  - `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`

The paths, order and subjects are those of round 2. The bodies of groups 1 and 4 now describe the repairs. Group 7 is unchanged, since Step 4 is recorded as complete again.

### Writer response for step 4 build-release-lifecycle (round 3)

Writer response:

Both findings of round 2 are accepted and fixed. There is no disagreement.

I went one step further for submodules: an edit after an earlier edit inside one also left the flags and the commit unchanged, so its own differing files are kept too.

Your notes in the validation plan were right for the tree you assessed. With the work done, I set the verdict back to Yes, removed the list of missing work and named the new regressions in the coverage check.

### Reviewer focus for step 4 build-release-lifecycle (round 3)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-4-round-3 -->

## Round 3 by reviewer - Step 4

- Recorded: 2026-12-23T22:38:43+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 4
- Outcome: answer

### Assessed index identity for step 4 build-release-lifecycle (exchange 1) (round 3)

Baseline index tree: 48e5b06567c80bd4cb3acc482ee9404f9fb93940

Assessed index tree: df0c2daf99c7cde1f310c1a9377b5435564d5103

### Implementation check for step 4 build-release-lifecycle (exchange 1) (round 3)

Result:

Yes. Step 4 has been fully implemented.

All six earlier cases are resolved. The comparisons now keep the submodule flags, actual checkout commit and nested tracked changes. Under a fixed index entry, a second move and a second edit are visible. A link target is retained alongside the working digest. The tests distinguish missing targets and targets with equal contents, including both comparison modes. Tracking the untracked flag without enumerating further unrelated files in these submodules fits the executable input boundary.

The checked declaration snapshot, Unicode private ref handling, single trailer capture and normalized regular-file comparison remain intact. The HEAD selector matches the design. Step 6 owns writer fetch wiring and Step 11 owns verification of the expected release commit and owned paths. The 562 lines of `git.py` remain below the 650 ceiling.

Validation plan effects:

Kept Yes and added a short Step 4 review note on submodule and link coverage. Markdown lint passed. No other step changed.

### Pre-repair mandatory checks and coverage for step 4 build-release-lifecycle (exchange 1) (round 3)

The whole-suite speed fingerprint matches. The writer reported green static checks, exit zero on the bound walk, no outliers or exclusions in that run, no baseline increase and 100% line coverage over measured `tools` sources. That claim excludes tests, support code outside the source set and omitted initializers. Static review found no unused top-level addition in the excluded files or missing Step 4 test case. I checked the status parser, adapter, simulation, new regression tests and unchanged inputs to the refreshed `final` native record. The writer reported Git checks in both object formats. Symbolic links were simulated because the host lacks the privilege to create them. The full native milestone belongs to Step 14. I did not repeat the walk or measure coverage.

### Resolved validation set and sources for step 4 build-release-lifecycle (exchange 1) (round 3)

The project supplies `ghog day --full=speed --whole-suite`. The request and current resolver agree.

### Resolver drift and direction for step 4 build-release-lifecycle (exchange 1) (round 3)

None. No command or source was added or removed.

### Repository state around validation for step 4 build-release-lifecycle (exchange 1) (round 3)

The baseline matches the requested tree `48e5b06567c80bd4cb3acc482ee9404f9fb93940`. The assessed tree is `df0c2daf99c7cde1f310c1a9377b5435564d5103`. The comparison flagged the validation plan and index. The attributed patch and staged diff isolate those changes to the Step 4 assessment. The ignored root `a.commit` has its own attributable patch. No other tracked or untracked change appeared. The umbrella digest and scope are unchanged.

### Repair inventory for step 4 build-release-lifecycle (exchange 1) (round 3)

Repairs made:

- Substantive. Corrected dependency order in ignored root `a.commit` by moving the Git queries and their tests from Group 4 to Group 1 and updating both messages. This file remains ignored.
- Polishing only. Updated the Step 4 assessment in `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`. No implementation or tests changed.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`

### Commit plan assessment for step 4 build-release-lifecycle (exchange 1) (round 3)

Both independent checks returned `valid`, `ready=true`, with 34 staged paths, seven groups and no diagnostics. The received plan matched the request mechanically. Its Group 1 simulation at `tests/unit/tools/release_workflow/git_write_simulation.py:334-336` passes `submodule=` even for ordinary files. The field only arrived in Group 4, so the existing `test_status_compares_head_index_and_disk` would hit an unexpected keyword after Group 1. I moved `tools/release_workflow/git_queries.py` and `tests/unit/tools/release_workflow/test_git_queries/test_git_queries_tdd.py` into Group 1 alongside their user. The corrected scope, subjects and order match the staged work. The ordered groups now are

1. `feat(release): query working files and manage private tag refs` (8 paths)
2. `feat(release): read the tooling minimum alone` (3 paths)
3. `feat(release): compare the tooling with its minimum` (8 paths)
4. `feat(release): fingerprint the tooling that runs` (4 paths)
5. `feat(release): give commands a class and options` (7 paths)
6. `feat(gcliff): refuse a pin the tooling cannot trust` (3 paths)
7. `docs(build-release-lifecycle): record step 4 validation` (1 path)

### Findings and boundaries for step 4 build-release-lifecycle (exchange 1) (round 3)

Unresolved findings: None.

Boundary-crossing work: None.

### Writer instructions for step 4 build-release-lifecycle (exchange 1) (round 3)

Review and retain the corrected dependency order in `a.commit`, verify the current staged scope and validation evidence, and submit a replacement request with the updated group list. No further implementation change is requested.

### Decision rationale for step 4 build-release-lifecycle (exchange 1) (round 3)

Exact identity, implementation completeness, validation and coverage assessment, staged attribution, resolution of findings and corrected commit grouping all pass. The grouping change is substantive under the review contract, so this round requires a replacement request before an advisory recommendation.

### Final reviewer decision for step 4 build-release-lifecycle (exchange 1) (round 3)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-4-round-3 -->

## Round 4 by requestor - Step 4

- Recorded: 2026-12-23T22:41:17+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 4
- Outcome: request

### Review identity for step 4 build-release-lifecycle (round 4)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
Implementation step: 4
Review round: 4

### Code review evidence for step 4 build-release-lifecycle (round 4)

request_index_tree: df0c2daf99c7cde1f310c1a9377b5435564d5103
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): query working files and manage private tag refs
group 1 path: tools/release_workflow/git.py
group 1 path: tools/release_workflow/git_refs.py
group 1 path: tools/release_workflow/git_queries.py
group 1 path: tests/unit/tools/release_workflow/git_write_simulation.py
group 1 path: tests/unit/tools/release_workflow/repository_simulation.py
group 1 path: tests/unit/tools/release_workflow/test_git/test_git_releases_tdd.py
group 1 path: tests/unit/tools/release_workflow/test_git_refs/test_git_refs_tdd.py
group 1 path: tests/unit/tools/release_workflow/test_git_queries/test_git_queries_tdd.py
group 2: feat(release): read the tooling minimum alone
group 2 path: tools/release_workflow/configuration.py
group 2 path: tools/release_workflow/changelog/inputs.py
group 2 path: tests/unit/tools/release_workflow/test_configuration/test_configuration_tdd.py
group 3: feat(release): compare the tooling with its minimum
group 3 path: tools/release_workflow/__init__.py
group 3 path: tools/release_workflow/lifecycle/__init__.py
group 3 path: tools/release_workflow/lifecycle/tooling_minimum.py
group 3 path: tests/unit/tools/release_workflow/minimum_support.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/test_lifecycle_tooling_minimum_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/test_tooling_private_namespace_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_closure_tdd.py
group 4: feat(release): fingerprint the tooling that runs
group 4 path: tools/release_workflow/executable_inputs.py
group 4 path: tools/release_workflow/lifecycle/tooling.py
group 4 path: tests/unit/tools/release_workflow/test_lifecycle_tooling/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_lifecycle_tooling/test_lifecycle_tooling_tdd.py
group 5: feat(release): give commands a class and options
group 5 path: tools/release_workflow/lifecycle/minimum_class.py
group 5 path: tools/release_workflow/cli.py
group 5 path: tools/release_workflow/invocation.py
group 5 path: tools/release_workflow/versions.py
group 5 path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
group 5 path: tests/unit/tools/release_workflow/test_invocation/test_invocation_tdd.py
group 5 path: tests/unit/tools/release_workflow/test_version_commands/test_version_commands_tdd.py
group 6: feat(gcliff): refuse a pin the tooling cannot trust
group 6 path: tools/release_workflow/git_cliff/launcher.py
group 6 path: tests/unit/tools/release_workflow/test_git_cliff_launcher/test_git_cliff_launcher_tdd.py
group 6 path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json
group 7: docs(build-release-lifecycle): record step 4 validation
group 7 path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: tests/unit/tools/release_workflow/git_write_simulation.py
staged path: tests/unit/tools/release_workflow/minimum_support.py
staged path: tests/unit/tools/release_workflow/repository_simulation.py
staged path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
staged path: tests/unit/tools/release_workflow/test_configuration/test_configuration_tdd.py
staged path: tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_closure_tdd.py
staged path: tests/unit/tools/release_workflow/test_git/test_git_releases_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_cliff_launcher/test_git_cliff_launcher_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json
staged path: tests/unit/tools/release_workflow/test_git_queries/test_git_queries_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_refs/test_git_refs_tdd.py
staged path: tests/unit/tools/release_workflow/test_invocation/test_invocation_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_tooling/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_tooling/test_lifecycle_tooling_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/test_lifecycle_tooling_minimum_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/test_tooling_private_namespace_tdd.py
staged path: tests/unit/tools/release_workflow/test_version_commands/test_version_commands_tdd.py
staged path: tools/release_workflow/__init__.py
staged path: tools/release_workflow/changelog/inputs.py
staged path: tools/release_workflow/cli.py
staged path: tools/release_workflow/configuration.py
staged path: tools/release_workflow/executable_inputs.py
staged path: tools/release_workflow/git.py
staged path: tools/release_workflow/git_cliff/launcher.py
staged path: tools/release_workflow/git_queries.py
staged path: tools/release_workflow/git_refs.py
staged path: tools/release_workflow/invocation.py
staged path: tools/release_workflow/lifecycle/__init__.py
staged path: tools/release_workflow/lifecycle/minimum_class.py
staged path: tools/release_workflow/lifecycle/tooling.py
staged path: tools/release_workflow/lifecycle/tooling_minimum.py
staged path: tools/release_workflow/versions.py
```

### Validation scope for step 4 build-release-lifecycle (round 4)

Validation scope: the whole suite.

### Requestor assessment for step 4 build-release-lifecycle (round 4)

Step 4 is fully implemented, as recorded in the validation plan.

- **Tests**: the version, the comparison, each fetch outcome, the private tags, the fingerprint, the policy, the options and the identifiers have their own cases. Every shipped command also runs below the minimum. Each finding of rounds 1 and 2 has its regressions.
- **Static checks**: `check.bat` is green (pyright, ruff, radon, vulture, line counts and Markdown included).
- **Validation**: `ghog day --full=speed --whole-suite` finished with `exit=0` on the tree of round 3, with no duration outlier and no exclusion.
- **Coverage**: that run measured 100% over its `tools` source scope.
- **Architecture**: refs, mutex and process identity reach the check through `MinimumPorts`. One point is left for later: `git.py` has 562 lines, above the 550 the plan aims for.
- **Performance**: `.release.ini` is read once, as before this step, and a second observation of the tooling runs no `describe`. A differing submodule costs three more Git calls, an unchanged one none.
- **Feature integrity**: no existing feature is lost.

### Implementation report for step 4 build-release-lifecycle (round 4)

No implementation or test file changed since round 3. The staged tree is the one you assessed, `df0c2daf99c7cde1f310c1a9377b5435564d5103`, and `a.commit` is the one you corrected.

- **Commit order**: I checked the imports of the shared test support and of the new modules against the groups. Each one uses only its own group or an earlier one. The closure test of Group 3 names a use that is in the same group.
- **Validation evidence**: `ghog day --full=speed --whole-suite` ended with exit 0 on tree `48e5b06567c80bd4cb3acc482ee9404f9fb93940`. The staged tree differs from it only by the five lines you added to the validation plan. I did not run the walk again for them. Markdown lint and the spelling check pass on that file.
- **Commit plan**: valid and ready, seven groups, 34 paths, no diagnostic.

I did not run the suite at each intermediate commit.

No test exclusion was added and no baseline was raised.

Writer notes: `.reviews/a.build-release-lifecycle.step4.journal.md` and `.reviews/a.build-release-lifecycle.step4.handoff.md`.

### Change summary for step 4 build-release-lifecycle (round 4)

34 staged paths, in seven `a.commit` groups:

- **Group 1: private tag refs and working tree queries**
  - `tools/release_workflow/git.py`
  - `tools/release_workflow/git_refs.py`
  - `tools/release_workflow/git_queries.py`
  - `tests/unit/tools/release_workflow/git_write_simulation.py`
  - `tests/unit/tools/release_workflow/repository_simulation.py`
  - `tests/unit/tools/release_workflow/test_git/test_git_releases_tdd.py`
  - `tests/unit/tools/release_workflow/test_git_refs/test_git_refs_tdd.py`
  - `tests/unit/tools/release_workflow/test_git_queries/test_git_queries_tdd.py`
- **Group 2: tooling minimum in the configuration**
  - `tools/release_workflow/configuration.py`
  - `tools/release_workflow/changelog/inputs.py`
  - `tests/unit/tools/release_workflow/test_configuration/test_configuration_tdd.py`
- **Group 3: tooling version and minimum**
  - `tools/release_workflow/__init__.py`
  - `tools/release_workflow/lifecycle/__init__.py`
  - `tools/release_workflow/lifecycle/tooling_minimum.py`
  - `tests/unit/tools/release_workflow/minimum_support.py`
  - `tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/__init__.py`
  - `tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/test_lifecycle_tooling_minimum_tdd.py`
  - `tests/unit/tools/release_workflow/test_lifecycle_tooling_minimum/test_tooling_private_namespace_tdd.py`
  - `tests/unit/tools/release_workflow/test_executable_inputs/test_executable_inputs_closure_tdd.py`
- **Group 4: tooling fingerprint and policy**
  - `tools/release_workflow/executable_inputs.py`
  - `tools/release_workflow/lifecycle/tooling.py`
  - `tests/unit/tools/release_workflow/test_lifecycle_tooling/__init__.py`
  - `tests/unit/tools/release_workflow/test_lifecycle_tooling/test_lifecycle_tooling_tdd.py`
- **Group 5: command classes and lifecycle options**
  - `tools/release_workflow/lifecycle/minimum_class.py`
  - `tools/release_workflow/cli.py`
  - `tools/release_workflow/invocation.py`
  - `tools/release_workflow/versions.py`
  - `tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py`
  - `tests/unit/tools/release_workflow/test_invocation/test_invocation_tdd.py`
  - `tests/unit/tools/release_workflow/test_version_commands/test_version_commands_tdd.py`
- **Group 6: gcliff below the minimum**
  - `tools/release_workflow/git_cliff/launcher.py`
  - `tests/unit/tools/release_workflow/test_git_cliff_launcher/test_git_cliff_launcher_tdd.py`
  - `tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json`
- **Group 7: step 4 validation**
  - `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`

`git_queries.py` and its test are now in Group 1, as you moved them. The subject of Group 1 and the bodies of Groups 1 and 4 are yours. The other groups are unchanged.

### Writer response for step 4 build-release-lifecycle (round 4)

Writer response:

Your corrected commit order is right, and I keep it as you wrote it. There is no disagreement. My first group would have failed its own tests, since the simulation already used the submodule field.

### Reviewer focus for step 4 build-release-lifecycle (round 4)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-4-round-4 -->

## Round 4 by reviewer - Step 4

- Recorded: 2026-12-23T22:42:58+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 4
- Outcome: answer

### Assessed index identity for step 4 build-release-lifecycle (exchange 1) (round 4)

Baseline index tree: df0c2daf99c7cde1f310c1a9377b5435564d5103

Assessed index tree: df0c2daf99c7cde1f310c1a9377b5435564d5103

### Implementation check for step 4 build-release-lifecycle (exchange 1) (round 4)

Result:

Yes. Step 4 has been fully implemented.

All six earlier cases are resolved. The comparisons now keep the submodule flags, actual checkout commit and nested tracked changes. Under a fixed index entry, a second move and a second edit are visible. A link target is retained alongside the working digest. The tests distinguish missing targets and targets with equal contents, including both comparison modes. Tracking the untracked flag without enumerating further unrelated files in these submodules fits the executable input boundary.

The checked declaration snapshot, Unicode private ref handling, single trailer capture and normalized regular-file comparison remain intact. The HEAD selector matches the design. Step 6 owns writer fetch wiring and Step 11 owns verification of the expected release commit and owned paths. The 562 lines of `git.py` remain below the 650 ceiling.

Validation plan effects:

The existing Step 4 Yes verdict and coverage notes remain accurate. No edit was needed.

### Pre-repair mandatory checks and coverage for step 4 build-release-lifecycle (exchange 1) (round 4)

The whole-suite speed fingerprint matches. The writer reported green static checks, exit zero on the bound walk, no outliers or exclusions in that run, no baseline increase and 100% line coverage over measured `tools` sources. That claim excludes tests, support code outside the source set and omitted initializers. Static review found no unused top-level addition in the excluded files or missing Step 4 test case. I checked the status parser, adapter, simulation, new regression tests and unchanged inputs to the refreshed `final` native record. The writer reported Git checks in both object formats. Symbolic links were simulated because the host lacks the privilege to create them. The full native milestone belongs to Step 14. I did not repeat the walk or measure coverage. The writer ran the suite on `48e5b06567c80bd4cb3acc482ee9404f9fb93940`. I confirmed that only five lines of Step 4 validation notes differ. The writer reported lint and spelling checks on that file. No intermediate group test run is claimed.

### Resolved validation set and sources for step 4 build-release-lifecycle (exchange 1) (round 4)

The project supplies `ghog day --full=speed --whole-suite`. The request and current resolver agree.

### Resolver drift and direction for step 4 build-release-lifecycle (exchange 1) (round 4)

None. No command or source was added or removed.

### Repository state around validation for step 4 build-release-lifecycle (exchange 1) (round 4)

The requested, baseline and assessed index trees all equal `df0c2daf99c7cde1f310c1a9377b5435564d5103`, also the prior assessed tree. The validation state comparison was acceptable with no tracked or untracked differences. The umbrella digest and bound scope were unchanged.

### Repair inventory for step 4 build-release-lifecycle (exchange 1) (round 4)

Repairs made: None.

Paths staged: None.

### Commit plan assessment for step 4 build-release-lifecycle (exchange 1) (round 4)

Both independent checks returned `valid`, `ready=true`, with 34 staged paths, seven groups and no diagnostics. I verified the exact group list against the request and previous corrected order. Group 1 supplies the submodule field used by the simulation. The membership, dependencies, scope and subjects match the staged changes. I left `a.commit` unchanged.

1. `feat(release): query working files and manage private tag refs` (8 paths)
2. `feat(release): read the tooling minimum alone` (3 paths)
3. `feat(release): compare the tooling with its minimum` (8 paths)
4. `feat(release): fingerprint the tooling that runs` (4 paths)
5. `feat(release): give commands a class and options` (7 paths)
6. `feat(gcliff): refuse a pin the tooling cannot trust` (3 paths)
7. `docs(build-release-lifecycle): record step 4 validation` (1 path)

### Findings and boundaries for step 4 build-release-lifecycle (exchange 1) (round 4)

Unresolved findings: None.

Boundary-crossing work: None.

### Writer instructions for step 4 build-release-lifecycle (exchange 1) (round 4)

None. The recommendation is advisory. The human retains the commit decision.

### Decision rationale for step 4 build-release-lifecycle (exchange 1) (round 4)

Exact identity, completeness, validation and coverage assessment, staged attribution, resolution of all findings and commit grouping pass. No repairs were made in this round. I recommend commit-ready. This authorizes no commit.

### Final reviewer decision for step 4 build-release-lifecycle (exchange 1) (round 4)

Decision: commit-ready (advisory). The evidence floor is complete, but this recommendation does not authorize a commit; authority remains at the durable human gate.

<!-- review-entry-id: answer-step-4-round-4 -->

## Round 4 by human - Step 4 - human-confirmation

- Recorded: 2026-12-23T23:40:51+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 4
- Outcome: human-confirmation

Human choice: Commit
Outcome: continue-owning-workflow

<!-- review-entry-id: human-confirmation-round-4 -->

## Round 1 by requestor - Step 6

- Recorded: 2026-12-25T18:12:58+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Implementation step: 6
- Outcome: request

### Review identity for step 6 build-release-lifecycle (round 1)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
Implementation step: 6
Review round: 1

### Code review evidence for step 6 build-release-lifecycle (round 1)

request_index_tree: ca0d07b6585e360dbe4dbe42d3ab902384bc3881
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): keep a durable transaction record
group 1 path: tools/release_workflow/lifecycle/record_codec.py
group 1 path: tools/release_workflow/lifecycle/record.py
group 1 path: tools/release_workflow/lifecycle/transaction.py
group 1 path: tests/unit/tools/release_workflow/lifecycle_support.py
group 1 path: tests/unit/tools/release_workflow/test_lifecycle_record/__init__.py
group 1 path: tests/unit/tools/release_workflow/test_lifecycle_record/test_lifecycle_record_tdd.py
group 1 path: tests/unit/tools/release_workflow/test_lifecycle_record/test_lifecycle_record_pbt.py
group 1 path: tests/unit/tools/release_workflow/test_lifecycle_transaction/__init__.py
group 1 path: tests/unit/tools/release_workflow/test_lifecycle_transaction/test_lifecycle_transaction_tdd.py
group 1 path: tests/unit/tools/release_workflow/test_lifecycle_transaction/test_lifecycle_transaction_pbt.py
group 2: feat(release): find what a release left pending
group 2 path: tools/release_workflow/managed_evidence.py
group 2 path: tools/release_workflow/lifecycle/pending.py
group 2 path: tests/unit/tools/release_workflow/test_lifecycle_pending/__init__.py
group 2 path: tests/unit/tools/release_workflow/test_lifecycle_pending/test_lifecycle_pending_tdd.py
group 3: feat(release): stop writers beside a pending one
group 3 path: tools/release_workflow/lifecycle/__init__.py
group 3 path: tools/release_workflow/lifecycle/admission.py
group 3 path: tools/release_workflow/invocation.py
group 3 path: tools/release_workflow/managed_transition.py
group 3 path: tools/release_workflow/version_transition.py
group 3 path: tools/release_workflow/versions.py
group 3 path: tools/release_workflow/changelog/transition.py
group 3 path: tools/release_workflow/changelog/commands.py
group 3 path: tools/release_workflow/changelog/fixes_command.py
group 3 path: tests/unit/tools/release_workflow/changelog_command_support.py
group 3 path: tests/unit/tools/release_workflow/changelog_transition_support.py
group 3 path: tests/unit/tools/release_workflow/minimum_support.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_recovery_acceptance_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json
group 3 path: tests/unit/tools/release_workflow/test_invocation/test_invocation_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_admission/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_admission/test_lifecycle_admission_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_version_acceptance/test_version_acceptance_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_version_transition/test_version_cross_domain_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_version_transition/test_version_restoration_tdd.py
group 4: docs(build-release-lifecycle): record step 6 validation
group 4 path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: tests/unit/tools/release_workflow/changelog_command_support.py
staged path: tests/unit/tools/release_workflow/changelog_transition_support.py
staged path: tests/unit/tools/release_workflow/lifecycle_support.py
staged path: tests/unit/tools/release_workflow/minimum_support.py
staged path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_recovery_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json
staged path: tests/unit/tools/release_workflow/test_invocation/test_invocation_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_admission/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_admission/test_lifecycle_admission_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_pending/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_pending/test_lifecycle_pending_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_record/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_record/test_lifecycle_record_pbt.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_record/test_lifecycle_record_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_transaction/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_transaction/test_lifecycle_transaction_pbt.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_transaction/test_lifecycle_transaction_tdd.py
staged path: tests/unit/tools/release_workflow/test_version_acceptance/test_version_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_version_transition/test_version_cross_domain_tdd.py
staged path: tests/unit/tools/release_workflow/test_version_transition/test_version_restoration_tdd.py
staged path: tools/release_workflow/changelog/commands.py
staged path: tools/release_workflow/changelog/fixes_command.py
staged path: tools/release_workflow/changelog/transition.py
staged path: tools/release_workflow/invocation.py
staged path: tools/release_workflow/lifecycle/__init__.py
staged path: tools/release_workflow/lifecycle/admission.py
staged path: tools/release_workflow/lifecycle/pending.py
staged path: tools/release_workflow/lifecycle/record.py
staged path: tools/release_workflow/lifecycle/record_codec.py
staged path: tools/release_workflow/lifecycle/transaction.py
staged path: tools/release_workflow/managed_evidence.py
staged path: tools/release_workflow/managed_transition.py
staged path: tools/release_workflow/version_transition.py
staged path: tools/release_workflow/versions.py
```

### Validation scope for step 6 build-release-lifecycle (round 1)

Validation scope: the whole suite.

### Requestor assessment for step 6 build-release-lifecycle (round 1)

Step 6 is fully implemented.

- **Tests and coverage**: `ghog day --full=speed --whole-suite` ended with exit 0:
  every test passes, coverage is 100, with 0 duration outliers and 0 exclusions.
- **Static checks**: `check.bat` passes: ty, pyright, ruff, radon, vulture, file
  size, Markdown and end of file.
- **Native evidence**: `invocation.py` changed, so the git-cliff checks were run
  again with git-cliff 2.14.2. All passed.
- **Architecture**: `record.py` and `record_codec.py` are pure; the transaction,
  the scan and the admission receive their writer, clock and process probe.
- **Performance**: the artifact home is listed once for each scan, at its top
  level. Each record change writes the record once.
- **Features**: nothing changes for a standalone writer when nothing is pending.

### Implementation report for step 6 build-release-lifecycle (round 1)

- **Record**: one strict JSON record holds a transaction's baseline, plan, states,
  intents and capability. It is replaced whole before each step it announces.
- **Transaction**: `begin`, `advance`, `record_gate`, `plan`, `perform`, `retain`,
  `resume` and `close`. An intent reads possibly applied before its write is issued.
- **Scan**: `pending.scan` joins records, evidence, handoffs and the lock by id, and
  names what no readable record explains.
- **Admission**: `versions set`, `changelog`, `fixes init` and `fixes convert` stop
  with status 2 beside a pending transaction. Below the minimum they are admitted,
  fetch once, and are admitted again under their own lock.

Differences from the plan's text:

- The codec is a separate module, `record_codec.py`, for the size of `record.py`.
- `admit_writer` also takes the process probe, as a keyword.
- `changelog/commands.py`, `invocation.py`, `managed_evidence.py` and
  `managed_transition.py` changed, though the plan does not list them.
  `invocation.py` now lets a writer below the minimum start with a configuration it
  may not read, so that it can fetch.
- Two older tests expect the new message for evidence a release owns, and two
  others the new behavior below the minimum.

Points worth a close look:

- `managed_transition.py` has exactly 550 lines.
- Evidence whose owner cannot be read is left to `check_leftover`, which each
  writer calls next and which names its files.

No exclusion was added or raised.

Writer notes: `.reviews/a.build-release-lifecycle.step6.journal.md` and
`.reviews/a.build-release-lifecycle.step6.handoff.md`.

### Change summary for step 6 build-release-lifecycle (round 1)

Groups of `a.commit`, in order:

1. `feat(release): keep a durable transaction record`
2. `feat(release): find what a release left pending`
3. `feat(release): stop writers beside a pending one`
4. `docs(build-release-lifecycle): record step 6 validation`

Staged paths (36):

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`
- `tests/unit/tools/release_workflow/changelog_command_support.py`
- `tests/unit/tools/release_workflow/changelog_transition_support.py`
- `tests/unit/tools/release_workflow/lifecycle_support.py`
- `tests/unit/tools/release_workflow/minimum_support.py`
- `tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_recovery_acceptance_tdd.py`
- `tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py`
- `tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json`
- `tests/unit/tools/release_workflow/test_invocation/test_invocation_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_admission/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_admission/test_lifecycle_admission_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_pending/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_pending/test_lifecycle_pending_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_record/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_record/test_lifecycle_record_pbt.py`
- `tests/unit/tools/release_workflow/test_lifecycle_record/test_lifecycle_record_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_transaction/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_transaction/test_lifecycle_transaction_pbt.py`
- `tests/unit/tools/release_workflow/test_lifecycle_transaction/test_lifecycle_transaction_tdd.py`
- `tests/unit/tools/release_workflow/test_version_acceptance/test_version_acceptance_tdd.py`
- `tests/unit/tools/release_workflow/test_version_transition/test_version_cross_domain_tdd.py`
- `tests/unit/tools/release_workflow/test_version_transition/test_version_restoration_tdd.py`
- `tools/release_workflow/changelog/commands.py`
- `tools/release_workflow/changelog/fixes_command.py`
- `tools/release_workflow/changelog/transition.py`
- `tools/release_workflow/invocation.py`
- `tools/release_workflow/lifecycle/__init__.py`
- `tools/release_workflow/lifecycle/admission.py`
- `tools/release_workflow/lifecycle/pending.py`
- `tools/release_workflow/lifecycle/record.py`
- `tools/release_workflow/lifecycle/record_codec.py`
- `tools/release_workflow/lifecycle/transaction.py`
- `tools/release_workflow/managed_evidence.py`
- `tools/release_workflow/managed_transition.py`
- `tools/release_workflow/version_transition.py`
- `tools/release_workflow/versions.py`

### Writer response for step 6 build-release-lifecycle (round 1)

Writer response:

This is the first round: there is no earlier feedback and no disagreement.

### Reviewer focus for step 6 build-release-lifecycle (round 1)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-6-round-1 -->

## Round 1 by reviewer - Step 6

- Recorded: 2026-12-25T18:31:24+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 6
- Outcome: answer

### Assessed index identity for step 6 build-release-lifecycle (exchange 1) (round 1)

Baseline index tree: ca0d07b6585e360dbe4dbe42d3ab902384bc3881

Assessed index tree: da9b58c6101d04ba165452f23043ffb93c21f3fd

### Implementation check for step 6 build-release-lifecycle (exchange 1) (round 1)

Result:

Yes. Step 6 has been fully implemented.

The strict record and codec retain the captured baseline, append-only history, immutable gate result and forward-only intents. Transaction writes persist before their announced actions; retention saves the capability before handing off the lock, and resume reads again under ownership. Pending discovery joins records, handoffs, domain evidence and retained ownership. Each standalone writer checks admission under its own lock, including the second acquisition after a tooling-minimum fetch.

Architecture: the record and codec are pure; transaction side effects use injected ports and the existing managed-write and lock boundaries. The codec split and the additional writer wiring are within step 6. No architecture issue needs fixing.

Performance: discovery sorts entries in O(n log n), then joins by id in O(n). Complete record replacement is O(r) per saved record, as required. No performance issue needs fixing for the bounded artifact sets.

Unit test coverage: the configured source is tools, with initializers and protocol-only files omitted. Static inspection of test_lifecycle_record, test_lifecycle_transaction, test_lifecycle_pending and test_lifecycle_admission found no missing executable branch requiring completion. Tests cover strict decoding, all states, durable intent boundaries, retention and transfer interruptions, orphan classification, all four writers, the one fetch and re-admission. Existing version and changelog tests exercise the modified wiring. No unit-tested class was found below 100% that needs completing. No new executable production module is outside the configured coverage scope. Coverage was not measured again.

Feature integrity: ordinary standalone behavior remains intact without pending lifecycle work; finished lifecycle evidence remains retained and permits writers. The intentional minimum-version behavior fetches before trusting domain configuration. No feature loss found.

Validation plan effects:

Updated only the performance and unit-test evidence paragraphs under Step 6 in docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md. The exact Yes verdict remains. The other steps and document-level status remain as received; no umbrella row was completed.

### Pre-repair mandatory checks and coverage for step 6 build-release-lifecycle (exchange 1) (round 1)

No implementation repair was authorized or made. ghog check completed with exit 0, fail=0 and warn=0. ghog affected --no-cov --scope-file=.reviews/a.review-scope.code.v0.14.0.build-release-lifecycle.json completed with exit 0, fail=0 and warn=0. Both used the request-bound whole-suite scope; neither measured coverage. The check runner's timestamp helper failed because it did not import its PowerShell module; the executed check itself succeeded, and its fresh completed log was independently verified newer than the runner file. The affected runner's freshness flag succeeded. No validation command was repeated.

### Resolved validation set and sources for step 6 build-release-lifecycle (exchange 1) (round 1)

The current resolver returns ghog day --full=speed --whole-suite, source project, exactly matching the request. This is requestor-owned evidence and was not rerun by the reviewer.

### Resolver drift and direction for step 6 build-release-lifecycle (exchange 1) (round 1)

No resolver drift. The current policy uses the built-in project default and the whole-suite selector; no plan or request additions are present.

### Repository state around validation for step 6 build-release-lifecycle (exchange 1) (round 1)

The received index matched ca0d07b6585e360dbe4dbe42d3ab902384bc3881. The umbrella digest remained f83d5a00a1ee52a7e11775d47aeecfba5c731bb045933f5aefc78dac61855e7a. Before/after validation comparison found only the permitted Step 6 validation-plan edit among tracked paths, plus ignored validation logs; no untracked side effect. The helper's raw acceptable=false reflects that tracked metadata edit, which was inspected and attributed. The resulting assessed index is da9b58c6101d04ba165452f23043ffb93c21f3fd.

### Repair inventory for step 6 build-release-lifecycle (exchange 1) (round 1)

Repairs made:

- Polishing-only review metadata: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md. Correct the sorting complexity description and record independent focused checks and the static coverage limit. The launcher proved the patch attributable; the staged delta exactly matches it. No substantive repair.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`
- `tests/unit/tools/release_workflow/changelog_command_support.py`
- `tests/unit/tools/release_workflow/changelog_transition_support.py`
- `tests/unit/tools/release_workflow/lifecycle_support.py`
- `tests/unit/tools/release_workflow/minimum_support.py`
- `tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_recovery_acceptance_tdd.py`
- `tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py`
- `tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json`
- `tests/unit/tools/release_workflow/test_invocation/test_invocation_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_admission/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_admission/test_lifecycle_admission_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_pending/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_pending/test_lifecycle_pending_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_record/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_record/test_lifecycle_record_pbt.py`
- `tests/unit/tools/release_workflow/test_lifecycle_record/test_lifecycle_record_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_transaction/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_transaction/test_lifecycle_transaction_pbt.py`
- `tests/unit/tools/release_workflow/test_lifecycle_transaction/test_lifecycle_transaction_tdd.py`
- `tests/unit/tools/release_workflow/test_version_acceptance/test_version_acceptance_tdd.py`
- `tests/unit/tools/release_workflow/test_version_transition/test_version_cross_domain_tdd.py`
- `tests/unit/tools/release_workflow/test_version_transition/test_version_restoration_tdd.py`
- `tools/release_workflow/changelog/commands.py`
- `tools/release_workflow/changelog/fixes_command.py`
- `tools/release_workflow/changelog/transition.py`
- `tools/release_workflow/invocation.py`
- `tools/release_workflow/lifecycle/__init__.py`
- `tools/release_workflow/lifecycle/admission.py`
- `tools/release_workflow/lifecycle/pending.py`
- `tools/release_workflow/lifecycle/record.py`
- `tools/release_workflow/lifecycle/record_codec.py`
- `tools/release_workflow/lifecycle/transaction.py`
- `tools/release_workflow/managed_evidence.py`
- `tools/release_workflow/managed_transition.py`
- `tools/release_workflow/version_transition.py`
- `tools/release_workflow/versions.py`

### Commit plan assessment for step 6 build-release-lifecycle (exchange 1) (round 1)

The independent checker reports state=valid, ready=true, all 36 staged paths accounted for and no diagnostics. Automatic root discovery initially refused this linked worktree; --root supplied the exact checkout, and the check then succeeded. It was checked again after staging the validation metadata.

The four groups remain accurate and ordered from the durable record to pending discovery, writer admission and validation documentation:

1. feat(release): keep a durable transaction record
2. feat(release): find what a release left pending
3. feat(release): stop writers beside a pending one
4. docs(build-release-lifecycle): record step 6 validation

No a.commit amendment was needed.

### Findings and boundaries for step 6 build-release-lifecycle (exchange 1) (round 1)

Unresolved findings: None.

Boundary-crossing work: None.

### Writer instructions for step 6 build-release-lifecycle (exchange 1) (round 1)

No rework is required by this review. The commit-ready recommendation is advisory; the human convergence choice remains with the requestor workflow.

### Decision rationale for step 6 build-release-lifecycle (exchange 1) (round 1)

All six readiness results pass: exact identity and request-time index; complete Step 6 implementation; green reviewer checks and no static unit-coverage gap found; attributable staged scope; no unresolved or carried findings; accurate a.commit membership, subjects and dependency order. Only permitted validation metadata changed. No literal Human guidance block was present, so no implementation repair was made. Recommend commit-ready.

### Final reviewer decision for step 6 build-release-lifecycle (exchange 1) (round 1)

Decision: commit-ready (advisory). The evidence floor is complete, but this recommendation does not authorize a commit; authority remains at the durable human gate.

<!-- review-entry-id: answer-step-6-round-1 -->

## Round 1 by human - Step 6 - human-confirmation

- Recorded: 2026-12-25T19:36:33+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 6
- Outcome: human-confirmation

Human choice: Commit
Outcome: continue-owning-workflow

<!-- review-entry-id: human-confirmation-round-1 -->

## Round 1 by requestor - Step 7

- Recorded: 2026-12-25T20:22:52+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Implementation step: 7
- Outcome: request

### Review identity for step 7 build-release-lifecycle (round 1)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
Implementation step: 7
Review round: 1

### Code review evidence for step 7 build-release-lifecycle (round 1)

request_index_tree: c7e88b450d37492e4cb7d38758f73df8a47c0ef1
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: perf(release): skip the fence scan without fences
group 1 path: tools/release_workflow/changelog/text.py
group 1 path: tests/unit/tools/release_workflow/managed_transition_support.py
group 1 path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_generated_acceptance_tdd.py
group 2: feat(release): tell why a file cannot be restored
group 2 path: tools/release_workflow/managed_restoration.py
group 2 path: tools/release_workflow/lifecycle/record.py
group 2 path: tests/unit/tools/release_workflow/test_lifecycle_record/test_lifecycle_record_tdd.py
group 3: feat(release): undo only what a release wrote
group 3 path: tools/release_workflow/lifecycle/messages.py
group 3 path: tools/release_workflow/lifecycle/restoration.py
group 3 path: tests/unit/tools/release_workflow/lifecycle_support.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_restoration/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_restoration/test_lifecycle_restoration_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_restoration/test_lifecycle_restoration_intents_tdd.py
group 4: feat(release): add the recover command
group 4 path: tools/release_workflow/lifecycle/recover.py
group 4 path: tools/release_workflow/cli.py
group 4 path: tests/unit/tools/release_workflow/recover_support.py
group 4 path: tests/unit/tools/release_workflow/test_lifecycle_recover/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_lifecycle_recover/test_lifecycle_recover_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_lifecycle_recover/test_lifecycle_abandoned_lock_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py
group 5: docs(build-release-lifecycle): record step 7 validation
group 5 path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: tests/unit/tools/release_workflow/lifecycle_support.py
staged path: tests/unit/tools/release_workflow/managed_transition_support.py
staged path: tests/unit/tools/release_workflow/recover_support.py
staged path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_generated_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_record/test_lifecycle_record_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_recover/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_recover/test_lifecycle_abandoned_lock_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_recover/test_lifecycle_recover_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_restoration/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_restoration/test_lifecycle_restoration_intents_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_restoration/test_lifecycle_restoration_tdd.py
staged path: tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py
staged path: tools/release_workflow/changelog/text.py
staged path: tools/release_workflow/cli.py
staged path: tools/release_workflow/lifecycle/messages.py
staged path: tools/release_workflow/lifecycle/record.py
staged path: tools/release_workflow/lifecycle/recover.py
staged path: tools/release_workflow/lifecycle/restoration.py
staged path: tools/release_workflow/managed_restoration.py
```

### Validation scope for step 7 build-release-lifecycle (round 1)

Validation scope: the whole suite.

### Requestor assessment for step 7 build-release-lifecycle (round 1)

Step 7 is fully implemented.

- **Tests and coverage**: `ghog day --full=speed --whole-suite` ended with exit 0:
  every test passes, coverage is 100, with 0 duration outliers and 0 exclusions.
- **Static checks**: `check.bat` passes: ty, pyright, ruff, radon, vulture, file
  size, Markdown and end of file.
- **Architecture**: `classify` takes a record and a view and writes nothing. Refs,
  index entries, files and the lock are written by their existing owners.
- **Performance**: classification is O(n) in the owned paths, with one Git call for
  all index entries.
- **Features**: `version`, `versions`, `changelog` and `fixes` behave as before.
- **Search of the plan**: `reset|stash|clean` in the lifecycle finds one docstring
  word and no Git call.

### Implementation report for step 7 build-release-lifecycle (round 1)

- **Restoration**: `classify` compares every element with the record and the
  evidence. `run` undoes tag, branch, files in reverse, then index entries, each
  as an intent that compares its element again. A second reading decides the
  outcome.
- **Conflicts**: one found in the first pass changes nothing. A later one stops the
  writes and names every element that is not back.
- **`recover`**: finds the pending transaction, proves its owner dead before the lock
  and again under it, then restores or completes a release whose own valid tag is
  in place. One question offers to remove the lock of a lost record.

Differences from the plan's text:

- `restore` returns a `Restoration`, the outcome plus its details, and takes the
  `ProjectAccess` that holds the injected adapters.
- `managed_restoration.py` and `record.py` changed, though the plan does not list
  them. The record gains `physical` with its schema number still 1, since no
  command has written a record yet.
- A repository mutex timeout is tested as status 3 during a restoration. Status 1
  before the first write belongs to Steps 9 and 12.
- `changelog/text.py` skips the fence scan for a text without a fence mark. The
  first full walk had failed on the CPU limit of an existing changelog test; no
  limit was raised.
- Restorations in tests store their files with a plain write, `write_plainly`.

Points worth a close look:

- The table of 48 intent cases in `test_lifecycle_restoration_intents_tdd.py`.
- The tag kept, with its manual command, when its creation was never confirmed.
- The abandoned lock: record and lock are read again before the removal.

No exclusion was added or raised.

Writer notes: `.reviews/a.build-release-lifecycle.step7.journal.md` and
`.reviews/a.build-release-lifecycle.step7.handoff.md`.

### Change summary for step 7 build-release-lifecycle (round 1)

Groups of `a.commit`, in order:

1. `perf(release): skip the fence scan without fences`
2. `feat(release): tell why a file cannot be restored`
3. `feat(release): undo only what a release wrote`
4. `feat(release): add the recover command`
5. `docs(build-release-lifecycle): record step 7 validation`

Staged paths (21):

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`
- `tests/unit/tools/release_workflow/lifecycle_support.py`
- `tests/unit/tools/release_workflow/managed_transition_support.py`
- `tests/unit/tools/release_workflow/recover_support.py`
- `tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_generated_acceptance_tdd.py`
- `tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_record/test_lifecycle_record_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_recover/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_recover/test_lifecycle_abandoned_lock_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_recover/test_lifecycle_recover_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_restoration/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_restoration/test_lifecycle_restoration_intents_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_restoration/test_lifecycle_restoration_tdd.py`
- `tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py`
- `tools/release_workflow/changelog/text.py`
- `tools/release_workflow/cli.py`
- `tools/release_workflow/lifecycle/messages.py`
- `tools/release_workflow/lifecycle/record.py`
- `tools/release_workflow/lifecycle/recover.py`
- `tools/release_workflow/lifecycle/restoration.py`
- `tools/release_workflow/managed_restoration.py`

### Writer response for step 7 build-release-lifecycle (round 1)

Writer response:

This is the first round: there is no earlier feedback and no disagreement.

### Reviewer focus for step 7 build-release-lifecycle (round 1)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-7-round-1 -->

## Round 1 by reviewer - Step 7

- Recorded: 2026-12-25T23:13:01+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 7
- Outcome: answer

### Assessed index identity for step 7 build-release-lifecycle (exchange 1) (round 1)

Baseline index tree: c7e88b450d37492e4cb7d38758f73df8a47c0ef1

Assessed index tree: d752aea100acf9ce6e6a841534d695bd156ac2d1

### Implementation check for step 7 build-release-lifecycle (exchange 1) (round 1)

Result:

No. Step 7 has NOT been fully implemented.

The restoration and recover command cover the stated intent and conflict rules, but classification violates the plan's O(p) per-phase bound. In `tools/release_workflow/lifecycle/restoration.py`, `_Assessor.files` calls `_state` for every owned path; `_state` calls `TransactionRecord.intent`, which scans the retained history in reverse. The restoration itself appends an intent per file, so the final classification and later recovery perform O(p * m) work for p paths and m intents, quadratic when m grows with p. Cache the latest applicable intent states once per classification and preserve last-intent-wins semantics.

I inspected the restoration order, conditional ref/index writes, retained file comparisons, the 48 intent cases, late failures, lock handling, owner probes before and under the lock, completion of an owned valid tag, and the abandoned-lock cases. The new adapters retain their existing owners; no additional architecture or feature-integrity defect was established. The file sizes remain below the plan's ceiling. The current unit tests do not constrain repeated intent visits on a large retained history.

Validation plan effects:

The reviewed Step 7 rows already record the exact No verdict, the quadratic scan, and the missing bounded-work regression. I independently confirmed that assessment and reused the retained metadata unchanged. Only the Step 7 validation rows differ from the request baseline; the umbrella is unchanged. The retained manifest's assessed tree matches the live index. No implementation or test repair was made by this session.

### Pre-repair mandatory checks and coverage for step 7 build-release-lifecycle (exchange 1) (round 1)

The request reports a green ghog day --full=speed --whole-suite run, check.bat success, 100% measured line coverage, zero duration outliers, and zero exclusions. These are requestor results. The reviewer did not repeat the full walk, run coverage, or claim a fresh test pass. The bound scope is whole-suite with speed proof and fingerprint 686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6.

Static review confirms the 48 parametrized intent cases and coverage of restoration order, stops, repeated recovery, abandoned locks, and newer record refusal. pyproject.toml measures tools, excluding tests and initializers among other configured omissions. Test support is exercised by the reviewed tests; no unreferenced top-level support symbol was identified. A non-timing regression bounding intent visits remains missing. A green line-coverage percentage does not prove that complexity bound.

### Resolved validation set and sources for step 7 build-release-lifecycle (exchange 1) (round 1)

The request records ghog day --full=speed --whole-suite, source project. No .review-validation declaration is present. The current resolver's built-in default is ghog day --full=speed, completed with the bound whole-suite selector. The resolved command and its project provenance agree with the request. The reviewer did not run that requestor-owned command.

### Resolver drift and direction for step 7 build-release-lifecycle (exchange 1) (round 1)

No resolver drift was found: the project default plus the bound whole-suite selector matches the request's command.

### Repository state around validation for step 7 build-release-lifecycle (exchange 1) (round 1)

The request index tree and retained baseline are c7e88b450d37492e4cb7d38758f73df8a47c0ef1. The retained assessed tree and live index are d752aea100acf9ce6e6a841534d695bd156ac2d1. The retained manifest was read before reuse and matches that assessed tree. The validation-state comparison reports the exact validation plan and `<index>`; the retained staged change is confined to the Step 7 reviewer metadata. No other tracked or untracked validation-side-effect path was reported. The umbrella digest comparison is unchanged, f83d5a00a1ee52a7e11775d47aeecfba5c731bb045933f5aefc78dac61855e7a.

### Repair inventory for step 7 build-release-lifecycle (exchange 1) (round 1)

Repairs made:

- No implementation or test repairs were made.
- The retained staged Step 7 validation update is review metadata only; this session reused it unchanged.
- The current a.commit wording records the incomplete verdict; no commit was authorized or performed.

Paths staged:

- docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
- tests/unit/tools/release_workflow/lifecycle_support.py
- tests/unit/tools/release_workflow/managed_transition_support.py
- tests/unit/tools/release_workflow/recover_support.py
- tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_generated_acceptance_tdd.py
- tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
- tests/unit/tools/release_workflow/test_lifecycle_record/test_lifecycle_record_tdd.py
- `tests/unit/tools/release_workflow/test_lifecycle_recover/__init__.py`
- tests/unit/tools/release_workflow/test_lifecycle_recover/test_lifecycle_abandoned_lock_tdd.py
- tests/unit/tools/release_workflow/test_lifecycle_recover/test_lifecycle_recover_tdd.py
- `tests/unit/tools/release_workflow/test_lifecycle_restoration/__init__.py`
- tests/unit/tools/release_workflow/test_lifecycle_restoration/test_lifecycle_restoration_intents_tdd.py
- tests/unit/tools/release_workflow/test_lifecycle_restoration/test_lifecycle_restoration_tdd.py
- tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py
- tools/release_workflow/changelog/text.py
- tools/release_workflow/cli.py
- tools/release_workflow/lifecycle/messages.py
- tools/release_workflow/lifecycle/record.py
- tools/release_workflow/lifecycle/recover.py
- tools/release_workflow/lifecycle/restoration.py
- tools/release_workflow/managed_restoration.py

### Commit plan assessment for step 7 build-release-lifecycle (exchange 1) (round 1)

The independent checker succeeds with state valid, ready true, 21 staged paths, five ordered groups, and no diagnostics when given the explicit repository root. Its default root-discovery invocation failed to locate the linked checkout; the explicit-root rerun produced the trustworthy result. Group order is changelog parsing cost, restoration prerequisites, checked restoration, recover command, then Step 7 validation. I read a.commit and its subjects and file membership agree with the staged work. That mechanical pass does not establish implementation completeness.

### Findings and boundaries for step 7 build-release-lifecycle (exchange 1) (round 1)

Unresolved findings:

- P2: Cache intent state once per classification. _Assessor.files repeatedly calls TransactionRecord.intent for each owned path, crossing the O(p) restoration-intent suffix each time. This makes the final classification and a retry O(p * m), quadratic for m proportional to p, contrary to the plan's O(p) per-phase bound. Index the latest intents once, or cache domain lookups, and add a unit test that bounds intent visits for many paths and retained restoration intents without using a timing threshold.

Boundary-crossing work:

- No boundary-crossing repair was made. The review-wait ownership and observability issue was diagnosed separately and does not change this staged Step 7 implementation.

### Writer instructions for step 7 build-release-lifecycle (exchange 1) (round 1)

Cache the last intent state by (kind, element), or cache each domain lookup used by the assessment, so classification takes O(p + m) for p owned paths and m retained intents. Preserve last-intent-wins semantics. Add a unit regression with many owned paths and a retained restoration history that counts intent visits or lookups instead of wall time. Update Step 7's performance and missing-work rows after the fix, refresh the required requestor validation evidence, and publish the next round from the resulting staged tree.

### Decision rationale for step 7 build-release-lifecycle (exchange 1) (round 1)

Identity, attributable staged scope, and mechanical commit grouping pass. The requestor reports green validation, and static review establishes the intent-table and recovery coverage, but completeness and resolution of findings fail on the quadratic classification scan and its absent bounded-work regression. The readiness floor is incomplete. Recommend changes-requested; this advisory answer authorizes no commit.

### Final reviewer decision for step 7 build-release-lifecycle (exchange 1) (round 1)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-7-round-1 -->

## Round 2 by requestor - Step 7

- Recorded: 2026-12-25T23:28:02+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 7
- Outcome: request

### Review identity for step 7 build-release-lifecycle (round 2)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
Implementation step: 7
Review round: 2

### Code review evidence for step 7 build-release-lifecycle (round 2)

request_index_tree: a4ea4e31628bdba263b63361bf666210f2ef0246
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: perf(release): skip the fence scan without fences
group 1 path: tools/release_workflow/changelog/text.py
group 1 path: tests/unit/tools/release_workflow/managed_transition_support.py
group 1 path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_generated_acceptance_tdd.py
group 2: feat(release): tell why a file cannot be restored
group 2 path: tools/release_workflow/managed_restoration.py
group 2 path: tools/release_workflow/lifecycle/record.py
group 2 path: tests/unit/tools/release_workflow/test_lifecycle_record/test_lifecycle_record_tdd.py
group 3: feat(release): undo only what a release wrote
group 3 path: tools/release_workflow/lifecycle/messages.py
group 3 path: tools/release_workflow/lifecycle/restoration.py
group 3 path: tests/unit/tools/release_workflow/lifecycle_support.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_restoration/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_restoration/test_lifecycle_restoration_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_restoration/test_lifecycle_restoration_intents_tdd.py
group 4: feat(release): add the recover command
group 4 path: tools/release_workflow/lifecycle/recover.py
group 4 path: tools/release_workflow/cli.py
group 4 path: tests/unit/tools/release_workflow/recover_support.py
group 4 path: tests/unit/tools/release_workflow/test_lifecycle_recover/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_lifecycle_recover/test_lifecycle_recover_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_lifecycle_recover/test_lifecycle_abandoned_lock_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py
group 5: test(release): check the imports module by module
group 5 path: tests/unit/tools/test_package_exports.py
group 6: docs(build-release-lifecycle): record step 7 validation
group 6 path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: tests/unit/tools/release_workflow/lifecycle_support.py
staged path: tests/unit/tools/release_workflow/managed_transition_support.py
staged path: tests/unit/tools/release_workflow/recover_support.py
staged path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_generated_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_record/test_lifecycle_record_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_recover/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_recover/test_lifecycle_abandoned_lock_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_recover/test_lifecycle_recover_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_restoration/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_restoration/test_lifecycle_restoration_intents_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_restoration/test_lifecycle_restoration_tdd.py
staged path: tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py
staged path: tests/unit/tools/test_package_exports.py
staged path: tools/release_workflow/changelog/text.py
staged path: tools/release_workflow/cli.py
staged path: tools/release_workflow/lifecycle/messages.py
staged path: tools/release_workflow/lifecycle/record.py
staged path: tools/release_workflow/lifecycle/recover.py
staged path: tools/release_workflow/lifecycle/restoration.py
staged path: tools/release_workflow/managed_restoration.py
```

### Validation scope for step 7 build-release-lifecycle (round 2)

Validation scope: the whole suite.

### Requestor assessment for step 7 build-release-lifecycle (round 2)

Step 7 is fully implemented.

- **Tests and coverage**: `ghog day --full=speed --whole-suite` ended with exit 0:
  every test passes, coverage is 100, with 0 duration outliers and 0 exclusions.
- **Static checks**: `check.bat` passes: ty, pyright, ruff, radon, vulture, file
  size, Markdown and end of file.
- **Architecture**: `classify` takes a record and a view and writes nothing. Refs,
  index entries, files and the lock are written by their existing owners.
- **Performance**: classification is O(n + m) in the owned paths and kept intents, with
  one Git call for all index entries.
- **Features**: `version`, `versions`, `changelog` and `fixes` behave as before.
- **Search of the plan**: `reset|stash|clean` in the lifecycle finds one docstring
  word and no Git call.

### Implementation report for step 7 build-release-lifecycle (round 2)

- **Restoration**: `classify` compares every element with the record and the
  evidence. `run` undoes tag, branch, files in reverse, then index entries, each
  as an intent that compares its element again. A second reading decides the
  outcome.
- **Conflicts**: one found in the first pass changes nothing. A later one stops the
  writes and names every element that is not back.
- **`recover`**: finds the pending transaction, proves its owner dead before the lock
  and again under it, then restores or completes a release whose own valid tag is
  in place. One question offers to remove the lock of a lost record.

Differences from the plan's text:

- `restore` returns a `Restoration`, the outcome plus its details, and takes the
  `ProjectAccess` that holds the injected adapters.
- `managed_restoration.py` and `record.py` changed, though the plan does not list
  them. The record gains `physical` with its schema number still 1, since no
  command has written a record yet.
- A repository mutex timeout is tested as status 3 during a restoration. Status 1
  before the first write belongs to Steps 9 and 12.
- `changelog/text.py` skips the fence scan for a text without a fence mark. The
  first full walk had failed on the CPU limit of an existing changelog test; no
  limit was raised.
- Restorations in tests store their files with a plain write, `write_plainly`.

Change of this round:

- `_Assessor` reads the kept intents once, into a dictionary where a later intent for
  the same element replaces the earlier. Two tests cover it.
- `test_package_exports.py` changed too. Its test of the engine's import graph took
  0.23 s of CPU and had lost its local proof. Each engine module is now executed
  alone and checked for what it imports itself, all 108 of them.

Points worth a close look:

- The table of 48 intent cases in `test_lifecycle_restoration_intents_tdd.py`.
- The tag kept, with its manual command, when its creation was never confirmed.
- The abandoned lock: record and lock are read again before the removal.

No exclusion was added or raised.

Writer notes: `.reviews/a.build-release-lifecycle.step7.journal.md` and
`.reviews/a.build-release-lifecycle.step7.handoff.md`.

### Change summary for step 7 build-release-lifecycle (round 2)

Groups of `a.commit`, in order:

1. `perf(release): skip the fence scan without fences`
2. `feat(release): tell why a file cannot be restored`
3. `feat(release): undo only what a release wrote`
4. `feat(release): add the recover command`
5. `test(release): check the imports module by module`
6. `docs(build-release-lifecycle): record step 7 validation`

Staged paths (22):

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`
- `tests/unit/tools/release_workflow/lifecycle_support.py`
- `tests/unit/tools/release_workflow/managed_transition_support.py`
- `tests/unit/tools/release_workflow/recover_support.py`
- `tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_generated_acceptance_tdd.py`
- `tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_record/test_lifecycle_record_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_recover/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_recover/test_lifecycle_abandoned_lock_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_recover/test_lifecycle_recover_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_restoration/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_restoration/test_lifecycle_restoration_intents_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_restoration/test_lifecycle_restoration_tdd.py`
- `tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py`
- `tests/unit/tools/test_package_exports.py`
- `tools/release_workflow/changelog/text.py`
- `tools/release_workflow/cli.py`
- `tools/release_workflow/lifecycle/messages.py`
- `tools/release_workflow/lifecycle/record.py`
- `tools/release_workflow/lifecycle/recover.py`
- `tools/release_workflow/lifecycle/restoration.py`
- `tools/release_workflow/managed_restoration.py`

### Writer response for step 7 build-release-lifecycle (round 2)

Writer response:

The finding of round 1 is accepted; there is no disagreement.

- **Quadratic scan**: for each owned file, `_Assessor` searched the
  whole intent history. It now reads the history once per classification, into a
  dictionary keyed by kind and element, where the last intent wins.
- **Bounded work**: `test_a_classification_reads_a_long_history_once` counts the
  intents read for 30 files and 30 kept intents. It reads 30; with the old lookup
  put back, the same test failed with 960.
- **Last intent wins**: `test_the_last_intent_of_an_element_decides` puts older
  intents before the current ones and expects the same classification.
- **Validation plan**: the Step 7 rows say Yes again, with the new bound, and the
  missing-work section is removed. The last group of `a.commit` follows.

### Reviewer focus for step 7 build-release-lifecycle (round 2)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-7-round-2 -->

## Round 2 by reviewer - Step 7

- Recorded: 2026-12-25T23:32:57+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 7
- Outcome: answer

### Assessed index identity for step 7 build-release-lifecycle (exchange 1) (round 2)

Baseline index tree: a4ea4e31628bdba263b63361bf666210f2ef0246

Assessed index tree: 120113e39579027afab69eca7d3c5f7af504a1b6

### Implementation check for step 7 build-release-lifecycle (exchange 1) (round 2)

Result:

Yes. Step 7 has been fully implemented.

The restoration classifies the tag, branch, owned files and index before changing them, respects the four intent states, retains ambiguous tag creations, and restores in the required order through the existing adapters. Recovery checks a build that awaits its gate before and under the lock, completes an owned valid tag, and handles a lost record with a confirmed, revalidated abandoned-lock removal.

The carried round-1 performance finding is resolved: the assessor builds one dictionary of latest intents, then uses constant-time lookups. The count-based regression test reads a 30-intent history exactly 30 times, and the companion test proves the last intent wins. Classification is O(n + m), apart from bounded filesystem and Git work. No performance issue needs addressing.

Architecture: effects stay with the injected ref, index, managed-file, mutex and lock adapters. Reporting executes no proposed manual command. The new view, assessment, difference, restoration-step and recovery types fit the existing boundaries. No architecture issue needs fixing.

Static unit coverage: the restoration tests include all 48 intent cases, first-pass and late conflicts, retries, missing evidence, linked paths and index locks; recovery tests cover pending states, owner uncertainty, valid-tag completion, schema refusal and abandoned-lock races. Existing tests exercise the modified record, file-restoration, changelog and CLI code. All changed executable production modules are inside the configured tools source scope; test support and omitted initializers have no production coverage percentage. No unit-tested class was found below 100% requiring completion. Coverage was not measured again.

Feature integrity: no reset, stash or clean command is introduced, unrelated values are preserved, and a valid or ambiguously owned tag is not rolled back. The fence fast path preserves parsing, and the import test checks each engine module directly. No feature loss found.

Validation plan effects:

Updated only Step 7's unit-coverage and independent-evidence notes in docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md. The exact Yes verdict remains. No other step, document-level status or umbrella row changed.

### Pre-repair mandatory checks and coverage for step 7 build-release-lifecycle (exchange 1) (round 2)

No implementation repair was authorized or made. ghog check passed with exit 0, fail=0 and warn=0. ghog affected --no-cov --scope-file=.reviews/a.review-scope.code.v0.14.0.build-release-lifecycle.json passed with exit 0, fail=0 and warn=0. Both logs passed the freshness-flag check. The affected run used the published whole-suite capture. Neither command measured coverage.

### Resolved validation set and sources for step 7 build-release-lifecycle (exchange 1) (round 2)

The current resolver returns ghog day --full=speed --whole-suite, source project, matching the request. That validation remains requestor-owned and was not repeated by the reviewer.

### Resolver drift and direction for step 7 build-release-lifecycle (exchange 1) (round 2)

None. The built-in project default, whole-suite selector and absence of plan/request additions match the request.

### Repository state around validation for step 7 build-release-lifecycle (exchange 1) (round 2)

The received index matched a4ea4e31628bdba263b63361bf666210f2ef0246. The assessed index is 120113e39579027afab69eca7d3c5f7af504a1b6. The umbrella digest remained f83d5a00a1ee52a7e11775d47aeecfba5c731bb045933f5aefc78dac61855e7a. Before/after comparison found only the permitted Step 7 validation metadata among tracked paths, plus ignored logs, and no untracked effect. The raw comparison reports acceptable=false for that tracked metadata edit; inspection and attribution confirm it is confined to the reviewed step.

### Repair inventory for step 7 build-release-lifecycle (exchange 1) (round 2)

Repairs made:

- Polishing-only review metadata: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md. Clarify production coverage scope and record independent round-2 evidence. The attributed patch matches the staged delta. No substantive repair.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`
- `tests/unit/tools/release_workflow/lifecycle_support.py`
- `tests/unit/tools/release_workflow/managed_transition_support.py`
- `tests/unit/tools/release_workflow/recover_support.py`
- `tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_generated_acceptance_tdd.py`
- `tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_record/test_lifecycle_record_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_recover/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_recover/test_lifecycle_abandoned_lock_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_recover/test_lifecycle_recover_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_restoration/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_restoration/test_lifecycle_restoration_intents_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_restoration/test_lifecycle_restoration_tdd.py`
- `tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py`
- `tests/unit/tools/test_package_exports.py`
- `tools/release_workflow/changelog/text.py`
- `tools/release_workflow/cli.py`
- `tools/release_workflow/lifecycle/messages.py`
- `tools/release_workflow/lifecycle/record.py`
- `tools/release_workflow/lifecycle/recover.py`
- `tools/release_workflow/lifecycle/restoration.py`
- `tools/release_workflow/managed_restoration.py`

### Commit plan assessment for step 7 build-release-lifecycle (exchange 1) (round 2)

The independent checker reports state=valid, ready=true, 22 staged paths, six ordered groups and no diagnostics, both before assessment and after staging metadata. The changelog optimization precedes the restoration foundation, checked restoration and recover command; the module import test and validation documentation follow. Subjects and bodies describe those changes accurately. a.commit remains accurate and was not amended.

### Findings and boundaries for step 7 build-release-lifecycle (exchange 1) (round 2)

Unresolved findings: None.

Boundary-crossing work: None.

### Writer instructions for step 7 build-release-lifecycle (exchange 1) (round 2)

No further rework is required by this review. The earlier quadratic-scan finding is resolved. Commit-ready is advisory and leaves the human convergence choice with the requestor workflow.

### Decision rationale for step 7 build-release-lifecycle (exchange 1) (round 2)

All six readiness results pass: exact identity and request-time index; complete Step 7 implementation; green reviewer checks and no static unit-coverage gap found; attributable staged scope; no unresolved current or carried finding; accurate a.commit grouping and subjects. Only permitted validation metadata changed. No literal Human guidance block authorized an implementation repair. Recommend commit-ready.

### Final reviewer decision for step 7 build-release-lifecycle (exchange 1) (round 2)

Decision: commit-ready (advisory). The evidence floor is complete, but this recommendation does not authorize a commit; authority remains at the durable human gate.

<!-- review-entry-id: answer-step-7-round-2 -->

## Round 2 by human - Step 7 - human-confirmation

- Recorded: 2026-12-25T23:43:45+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 7
- Outcome: human-confirmation

Human choice: Commit
Outcome: continue-owning-workflow

<!-- review-entry-id: human-confirmation-round-2 -->

## Round 1 by requestor - Step 8

- Recorded: 2026-12-26T00:13:33+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Implementation step: 8
- Outcome: request

### Review identity for step 8 build-release-lifecycle (round 1)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
Implementation step: 8
Review round: 1

### Code review evidence for step 8 build-release-lifecycle (round 1)

request_index_tree: 2fb11a4287b9988bd8f94568944b06e2c4ebce64
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): build the tag message of a release
group 1 path: tools/release_workflow/lifecycle/annotation.py
group 1 path: tests/unit/tools/release_workflow/test_lifecycle_annotation/__init__.py
group 1 path: tests/unit/tools/release_workflow/test_lifecycle_annotation/test_lifecycle_annotation_tdd.py
group 2: feat(release): sort a project's uncommitted work
group 2 path: tools/release_workflow/lifecycle/dirty.py
group 2 path: tests/unit/tools/release_workflow/test_lifecycle_dirty/__init__.py
group 2 path: tests/unit/tools/release_workflow/test_lifecycle_dirty/test_lifecycle_dirty_tdd.py
group 3: feat(release): check a release before any write
group 3 path: tools/release_workflow/lifecycle/preflight.py
group 3 path: tests/unit/tools/release_workflow/preflight_support.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_preflight/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_preflight/test_lifecycle_preflight_fetch_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_preflight/test_lifecycle_preflight_tdd.py
group 4: docs(build-release-lifecycle): record step 8 validation
group 4 path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: tests/unit/tools/release_workflow/preflight_support.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_annotation/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_annotation/test_lifecycle_annotation_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_dirty/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_dirty/test_lifecycle_dirty_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_preflight/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_preflight/test_lifecycle_preflight_fetch_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_preflight/test_lifecycle_preflight_tdd.py
staged path: tools/release_workflow/lifecycle/annotation.py
staged path: tools/release_workflow/lifecycle/dirty.py
staged path: tools/release_workflow/lifecycle/preflight.py
```

### Validation scope for step 8 build-release-lifecycle (round 1)

Validation scope: the whole suite.

### Requestor assessment for step 8 build-release-lifecycle (round 1)

Step 8 is fully implemented.

- **Tests and coverage**: `ghog day --full=speed --whole-suite` ended with exit 0:
  every test passes, coverage is 100, with 0 duration outliers and 0 exclusions.
- **Static checks**: `check.bat` passes: ty, pyright, ruff, radon, vulture, file
  size, Markdown and end of file.
- **Architecture**: the existing planners are used as they are, and no existing
  module changed. Clock, queries, git-cliff, question and probe are ports.
- **Performance**: one status listing of each repository in a pass, and one Git call
  for all index entries.
- **Features**: every shipped command behaves as before; no command calls the
  preflight yet.
- **Search of the plan**: `write_bytes|write_text` in `preflight.py` finds nothing.

### Implementation report for step 8 build-release-lifecycle (round 1)

- **`annotation.py`**: builds the prepared and the finalized tag message, classifies
  both with the engine's reader and names a line of the notes that misleads it.
- **`dirty.py`**: sorts one listing into managed, exempt and unrelated differences.
- **`preflight.py`**: `run` makes the checks before any lock, with one tag fetch at
  most; `replan` makes them again under the lock, without a fetch or a question.

Differences from the plan's text:

- The releasable project is in the new `preflight_support.py`, not in
  `lifecycle_support.py`, which it would have taken to 533 lines.
- Check 3 also refuses the evidence of a standalone writer that did not end.
- Check 11 also refuses an owned path Git does not track as a regular file, and a
  version source that lies in a changelog file.
- The digests of the changelog files are taken just before the listing and compared
  after planning. The design asks for one listing in a pass, and that listing
  alone would miss an edit made while the changelog is planned.

Points worth a close look:

- An `.exempt-files` pattern is searched at the end of the root-relative path, as
  the design says. The legacy filter anchored it on the whole path.
- A minimum raised between both plans is refused, since no fetch is allowed then.
- An unchanged tooling keeps its first description and its consent.
- An edit made and staged between the listing and the digest comparison is seen by
  its bytes only.
- Some AC1 rows also describe commands of later steps. The validation plan names
  the halves that wait for them.

No exclusion was added or raised.

Writer notes: `.reviews/a.build-release-lifecycle.step8.journal.md` and
`.reviews/a.build-release-lifecycle.step8.handoff.md`.

### Change summary for step 8 build-release-lifecycle (round 1)

Groups of `a.commit`, in order:

1. `feat(release): build the tag message of a release`
2. `feat(release): sort a project's uncommitted work`
3. `feat(release): check a release before any write`
4. `docs(build-release-lifecycle): record step 8 validation`

Staged paths (12):

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`
- `tests/unit/tools/release_workflow/preflight_support.py`
- `tests/unit/tools/release_workflow/test_lifecycle_annotation/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_annotation/test_lifecycle_annotation_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_dirty/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_dirty/test_lifecycle_dirty_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_preflight/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_preflight/test_lifecycle_preflight_fetch_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_preflight/test_lifecycle_preflight_tdd.py`
- `tools/release_workflow/lifecycle/annotation.py`
- `tools/release_workflow/lifecycle/dirty.py`
- `tools/release_workflow/lifecycle/preflight.py`

### Writer response for step 8 build-release-lifecycle (round 1)

Writer response:

This is the first round: there is no earlier feedback and no disagreement.

### Reviewer focus for step 8 build-release-lifecycle (round 1)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-8-round-1 -->

## Round 1 by reviewer - Step 8

- Recorded: 2026-12-26T00:20:19+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 8
- Outcome: answer

### Assessed index identity for step 8 build-release-lifecycle (exchange 1) (round 1)

Baseline index tree: 2fb11a4287b9988bd8f94568944b06e2c4ebce64

Assessed index tree: 3693eefed14a7fc1125955d7087769d1a7503784

### Implementation check for step 8 build-release-lifecycle (exchange 1) (round 1)

Result:

No. Step 8 has NOT been fully implemented.

The preflight, annotation builders and dirty classification are present, but valid exemption expressions with multiple leading global flag groups are refused. This compatibility gap and its missing unit regression block completion.

Architecture: existing version, changelog, tag, tooling and minimum-check owners are reused through injected boundaries. The new error, kept-work, ports, release-plan and preflight types fit these boundaries. No architecture issue needs fixing.

Performance: managed names use a set, and exemption matching is O(status rows times patterns). Domain plans reuse captured version bytes; changelog digests cover edits made during planning. No additional performance issue found.

Static unit coverage: annotation tests classify both messages and misleading lines; preflight tests cover ordered refusals, fetching, replanning, signing, paths and unchanged state. Dirty tests cover single leading flag blocks but omit multiple blocks. Yes, the dirty-policy tests need completing for that combination. The configured coverage source is tools, including all three new production modules. No percentage was remeasured; test support is outside that production percentage.

Feature integrity: existing shipped handlers are unchanged, but the new preflight rejects some valid existing .exempt-files patterns. Fix this behavior before treating Step 8 as complete.

Validation plan effects:

Updated only Step 8 in docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md: the exact No verdict, short explanation, concrete Missing work bullets, unit-test gap, reviewer evidence and compatibility limitation. Other steps and the umbrella were not changed.

### Pre-repair mandatory checks and coverage for step 8 build-release-lifecycle (exchange 1) (round 1)

No implementation repair was authorized or made. ghog check passed with exit 0, fail=0 and warn=0. ghog affected --no-cov --scope-file=.reviews/a.review-scope.code.v0.14.0.build-release-lifecycle.json passed with exit 0, fail=0 and warn=0. Both logs passed freshness checks. The affected tests used the published whole-suite capture. Coverage was not measured again.

### Resolved validation set and sources for step 8 build-release-lifecycle (exchange 1) (round 1)

The current resolver returns ghog day --full=speed --whole-suite, source project, matching the request. This requestor-owned validation was not repeated by the reviewer.

### Resolver drift and direction for step 8 build-release-lifecycle (exchange 1) (round 1)

None. Current project policy and the whole-suite selector match the request.

### Repository state around validation for step 8 build-release-lifecycle (exchange 1) (round 1)

The request-time index matched 2fb11a4287b9988bd8f94568944b06e2c4ebce64. The assessed index is 3693eefed14a7fc1125955d7087769d1a7503784. The umbrella digest remained f83d5a00a1ee52a7e11775d47aeecfba5c731bb045933f5aefc78dac61855e7a. Before/after comparison found only permitted Step 8 validation metadata among tracked paths, plus ignored logs, with no untracked effect. The raw acceptable=false is due to the inspected and attributable metadata edit.

### Repair inventory for step 8 build-release-lifecycle (exchange 1) (round 1)

Repairs made:

- Polishing-only review metadata: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md. Record the No assessment and concrete missing work. No implementation code or test was repaired; no substantive repair was made.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`
- `tests/unit/tools/release_workflow/preflight_support.py`
- `tests/unit/tools/release_workflow/test_lifecycle_annotation/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_annotation/test_lifecycle_annotation_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_dirty/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_dirty/test_lifecycle_dirty_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_preflight/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_preflight/test_lifecycle_preflight_fetch_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_preflight/test_lifecycle_preflight_tdd.py`
- `tools/release_workflow/lifecycle/annotation.py`
- `tools/release_workflow/lifecycle/dirty.py`
- `tools/release_workflow/lifecycle/preflight.py`

### Commit plan assessment for step 8 build-release-lifecycle (exchange 1) (round 1)

The independent checker reports state=valid, ready=true, all 12 staged paths in four ordered groups and no diagnostics, before assessment and after staging metadata. Membership, dependency order and conventional subjects remain appropriate. The documentation group's body currently says Step 8 is fully implemented; reconcile that statement with the validation verdict when preparing the replacement request. No a.commit edit was made by the reviewer. Mechanical readiness does not resolve the functional finding.

### Findings and boundaries for step 8 build-release-lifecycle (exchange 1) (round 1)

Unresolved findings:

- P2: Preserve all leading global flag groups when anchoring exemptions. In `tools/release_workflow/lifecycle/dirty.py:36` and lines 70-76, `_FLAGS` matches only one block. A valid line such as `(?i)(?m)[.]log` passes the first re.compile(line), then becomes `(?i)(?:(?m)[.]log)` followed by the end-of-string anchor. The second global flag block is now inside a group, where Python refuses it as not at the start. `read_exemptions` therefore raises DirtyError and preflight refuses a valid configuration with status 2. Existing tests cover one leading block, so they miss this case.

Boundary-crossing work: None.

### Writer instructions for step 8 build-release-lifecycle (exchange 1) (round 1)

Fix `dirty._compiled` so all valid leading global flag groups remain effective when adding the suffix anchor. Preserve verbose-mode trailing comments and existing end-of-path semantics. Add unit regressions using `(?i)(?m)[.]log` and multiple flags including verbose mode; require a path ending in .LOG to match and a path with a longer suffix to fail. Then rerun the requestor's resolved validation, update the Step 8 verdict and commit documentation, and publish a replacement request.

### Decision rationale for step 8 build-release-lifecycle (exchange 1) (round 1)

Identity and attribution pass; focused reviewer checks are green and the resolver matches. Completeness, test sufficiency and absence of unresolved findings do not pass because valid exemption patterns are rejected. The commit plan is mechanically valid, but its final documentation body needs reconciliation with the resulting verdict. Recommend changes-requested. There was no literal Human guidance block authorizing an implementation repair.

### Final reviewer decision for step 8 build-release-lifecycle (exchange 1) (round 1)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-8-round-1 -->

## Round 2 by requestor - Step 8

- Recorded: 2026-12-26T00:25:42+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 8
- Outcome: request

### Review identity for step 8 build-release-lifecycle (round 2)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
Implementation step: 8
Review round: 2

### Code review evidence for step 8 build-release-lifecycle (round 2)

request_index_tree: a3e610ad9c7672ad913be6005e18f5d37ec298a5
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): build the tag message of a release
group 1 path: tools/release_workflow/lifecycle/annotation.py
group 1 path: tests/unit/tools/release_workflow/test_lifecycle_annotation/__init__.py
group 1 path: tests/unit/tools/release_workflow/test_lifecycle_annotation/test_lifecycle_annotation_tdd.py
group 2: feat(release): sort a project's uncommitted work
group 2 path: tools/release_workflow/lifecycle/dirty.py
group 2 path: tests/unit/tools/release_workflow/test_lifecycle_dirty/__init__.py
group 2 path: tests/unit/tools/release_workflow/test_lifecycle_dirty/test_lifecycle_dirty_tdd.py
group 3: feat(release): check a release before any write
group 3 path: tools/release_workflow/lifecycle/preflight.py
group 3 path: tests/unit/tools/release_workflow/preflight_support.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_preflight/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_preflight/test_lifecycle_preflight_fetch_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_preflight/test_lifecycle_preflight_tdd.py
group 4: docs(build-release-lifecycle): record step 8 validation
group 4 path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: tests/unit/tools/release_workflow/preflight_support.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_annotation/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_annotation/test_lifecycle_annotation_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_dirty/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_dirty/test_lifecycle_dirty_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_preflight/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_preflight/test_lifecycle_preflight_fetch_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_preflight/test_lifecycle_preflight_tdd.py
staged path: tools/release_workflow/lifecycle/annotation.py
staged path: tools/release_workflow/lifecycle/dirty.py
staged path: tools/release_workflow/lifecycle/preflight.py
```

### Validation scope for step 8 build-release-lifecycle (round 2)

Validation scope: the whole suite.

### Requestor assessment for step 8 build-release-lifecycle (round 2)

Step 8 is fully implemented.

- **Tests and coverage**: `ghog day --full=speed --whole-suite` ended with exit 0:
  every test passes, coverage is 100, with 0 duration outliers and 0 exclusions.
- **Static checks**: `check.bat` passes: ty, pyright, ruff, radon, vulture, file
  size, Markdown and end of file.
- **Architecture**: the existing planners are used as they are, and no existing
  module changed. Clock, queries, git-cliff, question and probe are ports.
- **Performance**: one status listing of each repository in a pass, and one Git call
  for all index entries.
- **Features**: every shipped command behaves as before; no command calls the
  preflight yet.
- **Search of the plan**: `write_bytes|write_text` in `preflight.py` finds nothing.

### Implementation report for step 8 build-release-lifecycle (round 2)

Changed since round 1:

- `tools/release_workflow/lifecycle/dirty.py`: a line of `.exempt-files` is compiled
  unchanged, and `_ends_with` matches it to the end of the path.
- `test_lifecycle_dirty_tdd.py`: the cases of the end-of-path test go through `assess`,
  with the requested flag combinations.
- The validation plan and the body of the second commit describe the fix.

Everything else is as it was in round 1.

The transcript of round 1 stays unstaged, as the exchange asks.

No exclusion was added or raised.

Writer notes: `.reviews/a.build-release-lifecycle.step8.journal.md` and
`.reviews/a.build-release-lifecycle.step8.handoff.md`.

### Change summary for step 8 build-release-lifecycle (round 2)

Groups of `a.commit`, in order:

1. `feat(release): build the tag message of a release`
2. `feat(release): sort a project's uncommitted work`
3. `feat(release): check a release before any write`
4. `docs(build-release-lifecycle): record step 8 validation`

Staged paths (12):

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`
- `tests/unit/tools/release_workflow/preflight_support.py`
- `tests/unit/tools/release_workflow/test_lifecycle_annotation/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_annotation/test_lifecycle_annotation_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_dirty/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_dirty/test_lifecycle_dirty_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_preflight/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_preflight/test_lifecycle_preflight_fetch_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_preflight/test_lifecycle_preflight_tdd.py`
- `tools/release_workflow/lifecycle/annotation.py`
- `tools/release_workflow/lifecycle/dirty.py`
- `tools/release_workflow/lifecycle/preflight.py`

### Writer response for step 8 build-release-lifecycle (round 2)

Writer response:

The round 1 finding is accepted and fixed; there is no disagreement.

- **P2, several leading flag groups**: confirmed. `_compiled` moved a second flag
  group inside a noncapturing group, where Python refuses it. A line is now
  compiled exactly as it is written. `_ends_with` requires a match that reaches
  the end of the path, with `fullmatch` from the leftmost match on. No flag is
  parsed any more, so flags after a comment group work too.
- **Regressions**: `(?i)(?m)[.]log` and `(?i)(?x) [.]log # logs` each match a path in
  `.LOG` and refuse a longer suffix. Other cases cover a comment group before the
  flags, `^`, a lookbehind, a second match later in the path and `a|ab`.
- **Validation plan**: the verdict is back to Yes, the missing work is removed, and the
  round 1 evidence is kept. The body of the documentation commit matches it.

### Reviewer focus for step 8 build-release-lifecycle (round 2)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-8-round-2 -->

## Round 2 by reviewer - Step 8

- Recorded: 2026-12-26T00:34:22+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 8
- Outcome: answer

### Assessed index identity for step 8 build-release-lifecycle (exchange 1) (round 2)

Baseline index tree: a3e610ad9c7672ad913be6005e18f5d37ec298a5

Assessed index tree: 47c030a9d843cdf5dc944260ef68aad6768506ab

### Implementation check for step 8 build-release-lifecycle (exchange 1) (round 2)

Result:

Yes. Step 8 has been fully implemented.

The release preflight implements the eleven scoped checks, builds both annotations with the existing tag classifier, sorts managed/exempt/unrelated differences, and returns a ReleasePlan before and under the operation lock. The locked replan reads inputs again, neither fetches nor prompts, and preserves the captured date. Command wiring remains with the later plan steps.

The round 1 finding is resolved: each .exempt-files expression is compiled unchanged, so several leading flag groups and verbose trailing comments retain Python's meaning. _ends_with requires a full match from a candidate start to the end of the path. The replacement tests exercise the combinations through assess, including longer suffix rejection, anchors, lookbehind, repeated matches and alternation.

I inspected annotation.py, dirty.py, preflight.py and their unit tests against the exact step and design. The checks before the conditional fetch, private-ref cleanup, no-fetch replan, no-write refusal comparisons, managed rename/copy handling, signing checks, and existing domain planners follow the scoped contract. No blocking architecture, line-budget, coverage, or feature-integrity defect was found. The matcher may try several suffix positions within one path; managed membership is a set and no new pairwise scan across owned paths was introduced.

Validation plan effects:

The Step 8 rows have the exact Yes verdict and no Missing work for Step 8 section. The retained staged reviewer addition records only round 2 check results and the resolved finding, within Step 8's unit-test-coverage subsection. This session inspected and reused it unchanged. The tree-to-tree diff confirms that seven-line review-metadata addition is the only index change since the request. The umbrella and other step rows are unchanged.

### Pre-repair mandatory checks and coverage for step 8 build-release-lifecycle (exchange 1) (round 2)

The requestor reports ghog day --full=speed --whole-suite exit 0, static checks green, measured coverage 100%, zero outliers and zero exclusions. I did not repeat that walk or measure coverage.

The retained round 2 reviewer logs report ghog check exit=0 at 2026-12-26T00:28:28+01:00 and ghog affected --no-cov exit=0 scope=whole at 00:28:46+01:00. I read their final results and reused the matching retained assessment rather than rerunning either command. The bound whole-suite speed fingerprint is 686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6.

Static inspection covers the three new source modules through their matching unit-test folders. The gate measures tools, with tests and initializers excluded among the configured omissions. No coverage percentage is claimed for preflight_support.py; its helpers are referenced by the reviewed tests, and the added initializers contain no executable implementation. No unreferenced top-level support symbol or missing behavioral regression was identified.

### Resolved validation set and sources for step 8 build-release-lifecycle (exchange 1) (round 2)

The request's command is ghog day --full=speed --whole-suite, source project. It agrees with the current built-in project default ghog day --full=speed completed with the bound whole-suite selector. The reviewer did not execute this requestor-owned command.

### Resolver drift and direction for step 8 build-release-lifecycle (exchange 1) (round 2)

No resolver drift was found. The request's command, project provenance and whole-suite speed selector agree with the current contract.

### Repository state around validation for step 8 build-release-lifecycle (exchange 1) (round 2)

The request and retained baseline index are a3e610ad9c7672ad913be6005e18f5d37ec298a5. The retained assessed index and current index are 47c030a9d843cdf5dc944260ef68aad6768506ab. I read the retained manifest before reuse and confirmed the match. The only tracked comparison paths are the exact validation plan and `<index>`; the inspected index delta adds seven lines of Step 8 round 2 review evidence. Only ignored reviewer logs changed otherwise. There are no untracked side effects. A fresh comparison around this resumed assessment reports no differences. The umbrella digest is unchanged: f83d5a00a1ee52a7e11775d47aeecfba5c731bb045933f5aefc78dac61855e7a.

### Repair inventory for step 8 build-release-lifecycle (exchange 1) (round 2)

Repairs made:

- docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md: retained Step 8 round 2 review-evidence notes only, polishing review metadata; reused unchanged by this session.
- No implementation or test repair was made in this review round.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`
- `tests/unit/tools/release_workflow/preflight_support.py`
- `tests/unit/tools/release_workflow/test_lifecycle_annotation/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_annotation/test_lifecycle_annotation_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_dirty/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_dirty/test_lifecycle_dirty_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_preflight/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_preflight/test_lifecycle_preflight_fetch_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_preflight/test_lifecycle_preflight_tdd.py`
- `tools/release_workflow/lifecycle/annotation.py`
- `tools/release_workflow/lifecycle/dirty.py`
- `tools/release_workflow/lifecycle/preflight.py`

### Commit plan assessment for step 8 build-release-lifecycle (exchange 1) (round 2)

The independent explicit-root commit-plan checker returns state valid, ready true, twelve staged paths, four ordered groups and no diagnostics. I read a.commit. Its dependency order is annotation, dirty policy, preflight, then Step 8 validation. Membership, subjects and bodies describe the current changes accurately; no grouping amendment is needed.

### Findings and boundaries for step 8 build-release-lifecycle (exchange 1) (round 2)

Unresolved findings: None.

Boundary-crossing work: None.

### Writer instructions for step 8 build-release-lifecycle (exchange 1) (round 2)

No further Step 8 rework is requested. Present this advisory commit-ready recommendation at the existing human convergence gate. A human choice remains required before committing or advancing the owning workflow.

### Decision rationale for step 8 build-release-lifecycle (exchange 1) (round 2)

All six readiness-floor results pass: exact identity, complete scoped implementation, matching validation evidence and static coverage assessment, attributable staged scope, no unresolved carried or current finding, and an accurate independently checked a.commit. This round made no substantive repair. Recommend commit-ready as an advisory review result; it authorizes no commit.

### Final reviewer decision for step 8 build-release-lifecycle (exchange 1) (round 2)

Decision: commit-ready (advisory). The evidence floor is complete, but this recommendation does not authorize a commit; authority remains at the durable human gate.

<!-- review-entry-id: answer-step-8-round-2 -->

## Round 2 by human - Step 8 - human-confirmation

- Recorded: 2026-12-26T00:43:53+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 8
- Outcome: human-confirmation

Human choice: Commit
Outcome: continue-owning-workflow

<!-- review-entry-id: human-confirmation-round-2 -->

## Round 1 by requestor - Step 9

- Recorded: 2026-12-26T11:50:52+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Implementation step: 9
- Outcome: request

### Review identity for step 9 build-release-lifecycle (round 1)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
Implementation step: 9
Review round: 1

### Code review evidence for step 9 build-release-lifecycle (round 1)

request_index_tree: e4194843b5d34f34bb9fb5f53476d558116e2593
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): let a transaction confirm a result
group 1 path: tools/release_workflow/lifecycle/messages.py
group 1 path: tools/release_workflow/lifecycle/pending.py
group 1 path: tools/release_workflow/lifecycle/recover.py
group 1 path: tools/release_workflow/lifecycle/restoration.py
group 1 path: tools/release_workflow/lifecycle/transaction.py
group 2: feat(release): commit exactly the planned files
group 2 path: tools/release_workflow/lifecycle/committer.py
group 2 path: tests/unit/tools/release_workflow/test_lifecycle_committer/__init__.py
group 2 path: tests/unit/tools/release_workflow/test_lifecycle_committer/test_lifecycle_committer_tdd.py
group 3: feat(release): prepare a release up to its gate
group 3 path: tools/release_workflow/lifecycle/dirty.py
group 3 path: tools/release_workflow/lifecycle/preflight.py
group 3 path: tools/release_workflow/lifecycle/preparation.py
group 3 path: tools/release_workflow/lifecycle/tooling.py
group 3 path: tests/unit/tools/release_workflow/preparation_support.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_preparation/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_preparation/test_lifecycle_preparation_failures_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_preparation/test_lifecycle_preparation_tdd.py
group 4: docs(build-release-lifecycle): record step 9 validation
group 4 path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: tests/unit/tools/release_workflow/preparation_support.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_committer/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_committer/test_lifecycle_committer_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_preparation/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_preparation/test_lifecycle_preparation_failures_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_preparation/test_lifecycle_preparation_tdd.py
staged path: tools/release_workflow/lifecycle/committer.py
staged path: tools/release_workflow/lifecycle/dirty.py
staged path: tools/release_workflow/lifecycle/messages.py
staged path: tools/release_workflow/lifecycle/pending.py
staged path: tools/release_workflow/lifecycle/preflight.py
staged path: tools/release_workflow/lifecycle/preparation.py
staged path: tools/release_workflow/lifecycle/recover.py
staged path: tools/release_workflow/lifecycle/restoration.py
staged path: tools/release_workflow/lifecycle/tooling.py
staged path: tools/release_workflow/lifecycle/transaction.py
```

### Validation scope for step 9 build-release-lifecycle (round 1)

Validation scope: the whole suite.

### Requestor assessment for step 9 build-release-lifecycle (round 1)

Step 9 is fully implemented.

- **Tests and coverage**: `ghog day --full=speed --whole-suite` ended with exit 0:
  every test passes, coverage is 100, with 0 duration outliers and 0 exclusions.
- **Static checks**: `check.bat` passes: ty, pyright, ruff, radon, vulture, file
  size, Markdown and end of file.
- **Architecture**: both domains keep writing their own files; the restoration is
  the one `recover` runs. Git, files, mutex, clock and token are ports.
- **Performance**: every pass is linear, and the record path is authorized once per
  transaction instead of at each of its writes.
- **Features**: every shipped command behaves as before; no command calls the
  preparation yet.

### Implementation report for step 9 build-release-lifecycle (round 1)

- **`committer.py`**: commits the planned bytes of the owned paths, moves the branch
  and updates their index entries, each a durable intent. Step 12 reuses it.
- **`preparation.py`**: `begin_release` writes the first record; `prepare_release` runs
  the writes up to the kept lock; `undo` restores after a failure, and `regain`
  takes the lock back first when it was already left.

Differences from the plan's text:

- `commit` is a method of `Committer`, which holds the adapters it needs.
- `begin_release` is separate from `prepare_release`, so Step 10 can check the
  invocation identifier just before the first record.
- `PreparedRelease` also carries the notices of the writes, for stderr.
- The prepared release of the tests is in the new `preparation_support.py`, not in
  `lifecycle_support.py`.
- `preflight.py`, `transaction.py`, `dirty.py`, `tooling.py`, `restoration.py`,
  `recover.py`, `pending.py` and `messages.py` changed too: helpers they had are
  now shared, and `ReleasePlan` carries the invocation it was planned with.

Points worth a close look:

- `Transaction.confirm` records again a result this process received and could not
  record. Only then may a tag it created be removed; without it the design's rule
  for an unconfirmed tag would stop the restoration.
- A domain whose transition took back all its writes is recorded as proved failed.
  A user's edit found there is then left alone instead of being a conflict.
- A busy repository mutex at the tag also stops the restoration of the branch, so
  that release ends `incomplete`, status 3, and `crel` settles it.
- A failed `regain` is status 3, since nothing was restored.
- The refusal of a reused invocation identifier stays with Step 10, as the plan says.

No exclusion was added or raised.

Writer notes: `.reviews/a.build-release-lifecycle.step9.journal.md` and
`.reviews/a.build-release-lifecycle.step9.handoff.md`.

### Change summary for step 9 build-release-lifecycle (round 1)

Groups of `a.commit`, in order:

1. `feat(release): let a transaction confirm a result`
2. `feat(release): commit exactly the planned files`
3. `feat(release): prepare a release up to its gate`
4. `docs(build-release-lifecycle): record step 9 validation`

Staged paths (17):

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`
- `tests/unit/tools/release_workflow/preparation_support.py`
- `tests/unit/tools/release_workflow/test_lifecycle_committer/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_committer/test_lifecycle_committer_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_preparation/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_preparation/test_lifecycle_preparation_failures_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_preparation/test_lifecycle_preparation_tdd.py`
- `tools/release_workflow/lifecycle/committer.py`
- `tools/release_workflow/lifecycle/dirty.py`
- `tools/release_workflow/lifecycle/messages.py`
- `tools/release_workflow/lifecycle/pending.py`
- `tools/release_workflow/lifecycle/preflight.py`
- `tools/release_workflow/lifecycle/preparation.py`
- `tools/release_workflow/lifecycle/recover.py`
- `tools/release_workflow/lifecycle/restoration.py`
- `tools/release_workflow/lifecycle/tooling.py`
- `tools/release_workflow/lifecycle/transaction.py`

### Writer response for step 9 build-release-lifecycle (round 1)

Writer response:

This is the first round: there is no earlier feedback and no disagreement.

### Reviewer focus for step 9 build-release-lifecycle (round 1)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-9-round-1 -->

## Round 1 by reviewer - Step 9

- Recorded: 2026-12-26T11:59:52+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 9
- Outcome: answer

### Assessed index identity for step 9 build-release-lifecycle (exchange 1) (round 1)

Baseline index tree: e4194843b5d34f34bb9fb5f53476d558116e2593

Assessed index tree: b0b4eeb99b30b18984f2ca7751c84a9e85ee6a96

### Implementation check for step 9 build-release-lifecycle (exchange 1) (round 1)

Result:

No. Step 9 has NOT been fully implemented.

The commit, tag and retained-lock preparation paths are present, but the version apply is not bound to the locked plan. `preparation.py:233` calls `set_versions` with inputs and a target; `version_transition.py:210` detects and plans again from a fresh file view. The transaction's owned paths and the commit bytes still come from the earlier `ReleasePlan`. A source appearing between the initial `require_files(..., BASELINE)` check and that fresh scan can therefore be written outside the recorded scope.

The plumbing commit uses planned bytes and the captured parent, the branch and owned index entries have conditional updates, and tag creation checks both spellings under the repository mutex. The failure tests cover file, record and Git boundaries, tag uncertainty, signing, retention and regain. The new finding concerns the additional version-domain scan between those boundaries. It is a static finding; the late-source counterexample was not executed in this review.

Validation plan effects:

Updated only the exact Step 9 validation rows: the first sentence is the required No verdict, followed by a concrete Missing work for Step 9 list. The notes explain the unbound inventory and the absent late-source and late-edit regressions. The attributable validation patch is staged. The documentation group's body in `a.commit` now describes the incomplete verdict; group membership, order and subjects are unchanged. The umbrella and other step rows are unchanged.

### Pre-repair mandatory checks and coverage for step 9 build-release-lifecycle (exchange 1) (round 1)

The requestor reports a green `ghog day --full=speed --whole-suite`, measured coverage 100%, zero duration outliers and zero exclusions. These are requestor results; the reviewer did not repeat the full walk or measure coverage.

One reviewer `ghog check` ran. `ghog status` confirms `state=done`, `exit=0`, ended 2026-12-26T11:57:43+01:00, and the fresh completed log says all checks passed. The PowerShell verification wrapper omitted required modules, but the same run was observed running, its freshness marker was restored before completion, and the final log timestamp is newer than that marker. No duplicate check was launched. Focused tests were not run because the blocking issue follows from the static call path and requires a new writer regression.

The gate measures `tools`, with its configured omissions; it makes no coverage claim for the test support or initializers. Static review found the existing failure matrix and commit tests, but no case adds a new version source after the initial file check and before the version domain's scan. No measured line-coverage deficit or unreferenced support symbol was established; the missing behavioral cases remain required.

### Resolved validation set and sources for step 9 build-release-lifecycle (exchange 1) (round 1)

The request records `ghog day --full=speed --whole-suite`, source project, with whole-suite speed fingerprint `686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6`. The command agrees with the project's built-in default completed with the bound whole-suite selector. The reviewer did not execute this requestor-owned command.

### Resolver drift and direction for step 9 build-release-lifecycle (exchange 1) (round 1)

No resolver drift was found. The request's project command and whole-suite speed selector agree with the current contract.

### Repository state around validation for step 9 build-release-lifecycle (exchange 1) (round 1)

The request and baseline index are `e4194843b5d34f34bb9fb5f53476d558116e2593`. The assessed index is `b0b4eeb99b30b18984f2ca7751c84a9e85ee6a96`. The recorded pre-edit validation blob and attribution command identify only the reviewer's Step 9 metadata patch. The boundary comparison reports the exact validation plan and `<index>`, plus ignored `a.ghog.log`; no other tracked or untracked validation side effect is reported. The umbrella digest is unchanged: `f83d5a00a1ee52a7e11775d47aeecfba5c731bb045933f5aefc78dac61855e7a`.

### Repair inventory for step 9 build-release-lifecycle (exchange 1) (round 1)

Repairs made:

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`: staged review metadata only, recording the No verdict and missing work; polishing-only.
- `a.commit`: ignored review metadata only, making the documentation body match the verdict; no membership, order or subject change.
- No implementation or test repair was made.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`
- `tests/unit/tools/release_workflow/preparation_support.py`
- `tests/unit/tools/release_workflow/test_lifecycle_committer/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_committer/test_lifecycle_committer_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_preparation/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_preparation/test_lifecycle_preparation_failures_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_preparation/test_lifecycle_preparation_tdd.py`
- `tools/release_workflow/lifecycle/committer.py`
- `tools/release_workflow/lifecycle/dirty.py`
- `tools/release_workflow/lifecycle/messages.py`
- `tools/release_workflow/lifecycle/pending.py`
- `tools/release_workflow/lifecycle/preflight.py`
- `tools/release_workflow/lifecycle/preparation.py`
- `tools/release_workflow/lifecycle/recover.py`
- `tools/release_workflow/lifecycle/restoration.py`
- `tools/release_workflow/lifecycle/tooling.py`
- `tools/release_workflow/lifecycle/transaction.py`

### Commit plan assessment for step 9 build-release-lifecycle (exchange 1) (round 1)

The independent explicit-root checker returns `state=valid`, `ready=true`, seventeen staged paths, four ordered groups and no diagnostics. I read `a.commit`. The order is shared transaction helpers, owned-path committer, preparation, then Step 9 validation. File membership, conventional subjects and the updated documentation body remain accurate. This mechanical pass does not establish implementation completeness.

### Findings and boundaries for step 9 build-release-lifecycle (exchange 1) (round 1)

Unresolved findings:

- P1: Bind the version domain to the locked write set before applying it. `preparation.py:233` invokes a fresh `set_versions` plan instead of the captured `ReleasePlan.versions`. For example, after `require_files` passes, use the record-writer callback at the version-domain possibly-applied mark to create a detectable `package.json` with an older release version. The domain's fresh scan will update it, while the record, commit and restoration still enumerate only the original paths. The later committer check visits only those recorded paths and cannot catch this expansion. Apply the locked version plan with its captured baselines, or reject every inventory and capture difference before the first domain write; add regressions for both a new source and an existing source edited at that boundary.

Boundary-crossing work:

- No boundary-crossing repair was made. The writer may need an explicit locked-plan application path in the version-domain API; the reviewer left implementation and tests unchanged.

### Writer instructions for step 9 build-release-lifecycle (exchange 1) (round 1)

Make the version application use the locked inventory, captures and writes, with the existing checked transition preserving those captured comparisons. Reject new, disappeared or changed sources before issuing a domain write; checking a fresh result after it has already been applied is insufficient. Add unit tests using the version-domain intent/record callback to add a new `package.json` and to edit an existing source after the initial file check. Assert that no unowned path is changed, late user bytes are preserved, no release commit is created, and restoration remains confined to recorded paths. Refresh Step 9 validation and the required requestor evidence, then publish the revised staged tree for another review.

### Decision rationale for step 9 build-release-lifecycle (exchange 1) (round 1)

Identity, attributable staged metadata and independent commit-plan checks pass. The reviewer check is green. Completeness, behavioral test coverage and resolution of findings fail because a fresh version-domain plan can expand the transaction's write set beyond its locked record. The readiness floor is incomplete. Recommend changes-requested; this advisory answer authorizes no commit.

### Final reviewer decision for step 9 build-release-lifecycle (exchange 1) (round 1)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-9-round-1 -->

## Round 2 by requestor - Step 9

- Recorded: 2026-12-26T12:10:49+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 9
- Outcome: request

### Review identity for step 9 build-release-lifecycle (round 2)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
Implementation step: 9
Review round: 2

### Code review evidence for step 9 build-release-lifecycle (round 2)

request_index_tree: 77103adb4f080ec80f0f69adc4599abedda24f1e
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): let a transaction confirm a result
group 1 path: tools/release_workflow/lifecycle/messages.py
group 1 path: tools/release_workflow/lifecycle/pending.py
group 1 path: tools/release_workflow/lifecycle/recover.py
group 1 path: tools/release_workflow/lifecycle/restoration.py
group 1 path: tools/release_workflow/lifecycle/transaction.py
group 2: feat(release): commit exactly the planned files
group 2 path: tools/release_workflow/lifecycle/committer.py
group 2 path: tests/unit/tools/release_workflow/test_lifecycle_committer/__init__.py
group 2 path: tests/unit/tools/release_workflow/test_lifecycle_committer/test_lifecycle_committer_tdd.py
group 3: feat(release): apply a recorded version plan
group 3 path: tools/release_workflow/version_transition.py
group 3 path: tests/unit/tools/release_workflow/test_version_transition/test_version_lifecycle_tdd.py
group 4: feat(release): prepare a release up to its gate
group 4 path: tools/release_workflow/lifecycle/dirty.py
group 4 path: tools/release_workflow/lifecycle/preflight.py
group 4 path: tools/release_workflow/lifecycle/preparation.py
group 4 path: tools/release_workflow/lifecycle/tooling.py
group 4 path: tests/unit/tools/release_workflow/preparation_support.py
group 4 path: tests/unit/tools/release_workflow/test_lifecycle_preparation/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_lifecycle_preparation/test_lifecycle_preparation_failures_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_lifecycle_preparation/test_lifecycle_preparation_tdd.py
group 5: docs(build-release-lifecycle): record step 9 validation
group 5 path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: tests/unit/tools/release_workflow/preparation_support.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_committer/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_committer/test_lifecycle_committer_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_preparation/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_preparation/test_lifecycle_preparation_failures_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_preparation/test_lifecycle_preparation_tdd.py
staged path: tests/unit/tools/release_workflow/test_version_transition/test_version_lifecycle_tdd.py
staged path: tools/release_workflow/lifecycle/committer.py
staged path: tools/release_workflow/lifecycle/dirty.py
staged path: tools/release_workflow/lifecycle/messages.py
staged path: tools/release_workflow/lifecycle/pending.py
staged path: tools/release_workflow/lifecycle/preflight.py
staged path: tools/release_workflow/lifecycle/preparation.py
staged path: tools/release_workflow/lifecycle/recover.py
staged path: tools/release_workflow/lifecycle/restoration.py
staged path: tools/release_workflow/lifecycle/tooling.py
staged path: tools/release_workflow/lifecycle/transaction.py
staged path: tools/release_workflow/version_transition.py
```

### Validation scope for step 9 build-release-lifecycle (round 2)

Validation scope: the whole suite.

### Requestor assessment for step 9 build-release-lifecycle (round 2)

Step 9 is fully implemented.

- **Tests and coverage**: `ghog day --full=speed --whole-suite` ended with exit 0:
  every test passes, coverage is 100, with 0 duration outliers and 0 exclusions.
- **Static checks**: `check.bat` passes: ty, pyright, ruff, radon, vulture, file
  size, Markdown and end of file.
- **Architecture**: both domains keep writing their own files; the restoration is
  the one `recover` runs. Git, files, mutex, clock and token are ports.
- **Performance**: every pass is linear, and the record path is authorized once per
  transaction instead of at each of its writes.
- **Features**: every shipped command behaves as before; no command calls the
  preparation yet.

### Implementation report for step 9 build-release-lifecycle (round 2)

Changed since round 1:

- `tools/release_workflow/version_transition.py`: new `apply_version_plan`, for a caller
  that recorded its plan. `set_versions` behaves as before; both share `_owned_call`.
- `tools/release_workflow/lifecycle/preparation.py`: the version domain is applied from
  the locked plan.
- `test_version_lifecycle_tdd.py` and `test_lifecycle_preparation_failures_tdd.py`: the
  requested regressions, and two more cases.
- The validation plan describes the fix. `a.commit` has a new third group for
  `version_transition.py` and its test.

Everything else is as it was in round 1.

The transcript of round 1 stays unstaged, as the exchange asks.

No exclusion was added or raised.

Writer notes: `.reviews/a.build-release-lifecycle.step9.journal.md` and
`.reviews/a.build-release-lifecycle.step9.handoff.md`.

### Change summary for step 9 build-release-lifecycle (round 2)

Groups of `a.commit`, in order:

1. `feat(release): let a transaction confirm a result`
2. `feat(release): commit exactly the planned files`
3. `feat(release): apply a recorded version plan`
4. `feat(release): prepare a release up to its gate`
5. `docs(build-release-lifecycle): record step 9 validation`

Staged paths (19):

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`
- `tests/unit/tools/release_workflow/preparation_support.py`
- `tests/unit/tools/release_workflow/test_lifecycle_committer/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_committer/test_lifecycle_committer_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_preparation/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_preparation/test_lifecycle_preparation_failures_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_preparation/test_lifecycle_preparation_tdd.py`
- `tests/unit/tools/release_workflow/test_version_transition/test_version_lifecycle_tdd.py`
- `tools/release_workflow/lifecycle/committer.py`
- `tools/release_workflow/lifecycle/dirty.py`
- `tools/release_workflow/lifecycle/messages.py`
- `tools/release_workflow/lifecycle/pending.py`
- `tools/release_workflow/lifecycle/preflight.py`
- `tools/release_workflow/lifecycle/preparation.py`
- `tools/release_workflow/lifecycle/recover.py`
- `tools/release_workflow/lifecycle/restoration.py`
- `tools/release_workflow/lifecycle/tooling.py`
- `tools/release_workflow/lifecycle/transaction.py`
- `tools/release_workflow/version_transition.py`

### Writer response for step 9 build-release-lifecycle (round 2)

Writer response:

The round 1 finding is accepted and fixed; there is no disagreement.

- **P1, versions planned again after the lock**: confirmed. A source that appeared
  after the first file check was written outside the recorded paths. The
  preparation now calls `apply_version_plan` with `ReleasePlan.versions`. It reads the
  sources again and compares the whole plan, before any evidence or write.
  Any difference stops the release and names the files.
- **Regressions of the release**: at the record that marks the versions as started, a
  `package.json` with an older version appears, or `version.txt` is edited. No file is
  written, the late bytes stay, no commit is made, the recorded paths are those of
  the plan, and the release ends `restored`.
- **A later moment**: a third test adds the `package.json` once the evidence exists. The
  read-back finds it, `version.txt` goes back and the new file is never touched.
- **Regressions of the version domain**: a source that appears, appears without a
  version, disappears or changes stops `apply_version_plan` with no evidence.
- **The changelog**: `apply_release_changelog` already received the locked plan, so it
  needed no change.
- **Validation plan**: the verdict is back to Yes, the missing work is removed, and the
  fix is described. The body of the documentation commit matches it.

### Reviewer focus for step 9 build-release-lifecycle (round 2)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-9-round-2 -->

## Round 2 by reviewer - Step 9

- Recorded: 2026-12-26T12:16:32+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 9
- Outcome: answer

### Assessed index identity for step 9 build-release-lifecycle (exchange 1) (round 2)

Baseline index tree: 77103adb4f080ec80f0f69adc4599abedda24f1e

Assessed index tree: 800b2ac45335799e75736e7adebd133acf738808

### Implementation check for step 9 build-release-lifecycle (exchange 1) (round 2)

Result:

Yes. Step 9 has been fully implemented.

The carried finding is resolved. Preparation now passes `ReleasePlan.versions` to `apply_version_plan`. The version domain compares a fresh complete plan, including source inventory, visible records, claims, captures and edits, with that locked plan before any evidence or write. The checked transition then applies those captured writes. A later source cannot expand the recorded write set.

The new release regressions add a source or edit an existing source at the version-domain intent boundary and assert no file write, no commit, preserved user bytes and unchanged recorded scope. A further case adds a source after evidence creation and confirms rollback without touching that source. The domain tests cover appearance, appearance without a version, disappearance and edits. The existing committer, tag, failure-matrix, retention and regain checks remain applicable. No blocking architecture, line-budget, coverage or feature-integrity defect was found. Normal plan comparison is linear; only refusal diagnostics sort changed paths.

Validation plan effects:

The exact Step 9 validation section has the required Yes verdict and no missing-work section. I added reviewer round 2 evidence to its unit-test subsection and described the refusal-only diagnostic sort in its performance subsection. The attributable metadata patch is staged. No other step or umbrella row changed. No implementation or test repair was made, and `a.commit` needed no amendment.

### Pre-repair mandatory checks and coverage for step 9 build-release-lifecycle (exchange 1) (round 2)

The requestor reports `ghog day --full=speed --whole-suite` exit 0, measured coverage 100%, zero outliers and zero exclusions. These remain requestor results; the reviewer did not repeat the walk or measure coverage.

The reviewer ran each permitted command once for round 2: the bound `ghog affected --no-cov --scope-file=<round scope>` completed at 2026-12-26T12:13:12+01:00 with `exit=0`, and `ghog check` completed at 12:15:15+01:00 with `exit=0`. Both freshness checks passed, and `ghog status` confirmed each completed run. No further command from their printed next-step lines was run.

Static review confirms the new API and call-site regressions exercise the fix. The coverage gate measures `tools` with its configured omissions; no percentage is claimed for test support or initializers. No unreferenced top-level helper or missing behavioral case was identified in the changed scope.

### Resolved validation set and sources for step 9 build-release-lifecycle (exchange 1) (round 2)

The request and current project default resolve to `ghog day --full=speed --whole-suite`, source project, with whole-suite speed fingerprint `686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6`. The reviewer used the exact core-owned round scope for the focused command, without measuring coverage.

### Resolver drift and direction for step 9 build-release-lifecycle (exchange 1) (round 2)

No resolver drift was found. The project default and bound whole-suite selector agree with the request.

### Repository state around validation for step 9 build-release-lifecycle (exchange 1) (round 2)

The request and baseline index are `77103adb4f080ec80f0f69adc4599abedda24f1e`. The assessed index is `800b2ac45335799e75736e7adebd133acf738808`. The attribution command proves the reviewer's patch to the exact validation plan. The final comparison reports only that tracked path and `<index>`, with ignored check logs; it reports no untracked side effect or other tracked validation change. The umbrella digest is unchanged: `f83d5a00a1ee52a7e11775d47aeecfba5c731bb045933f5aefc78dac61855e7a`.

### Repair inventory for step 9 build-release-lifecycle (exchange 1) (round 2)

Repairs made:

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`: staged reviewer evidence and the diagnostic-cost qualification only; polishing review metadata.
- No implementation or test repair was made.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`
- `tests/unit/tools/release_workflow/preparation_support.py`
- `tests/unit/tools/release_workflow/test_lifecycle_committer/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_committer/test_lifecycle_committer_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_preparation/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_preparation/test_lifecycle_preparation_failures_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_preparation/test_lifecycle_preparation_tdd.py`
- `tests/unit/tools/release_workflow/test_version_transition/test_version_lifecycle_tdd.py`
- `tools/release_workflow/lifecycle/committer.py`
- `tools/release_workflow/lifecycle/dirty.py`
- `tools/release_workflow/lifecycle/messages.py`
- `tools/release_workflow/lifecycle/pending.py`
- `tools/release_workflow/lifecycle/preflight.py`
- `tools/release_workflow/lifecycle/preparation.py`
- `tools/release_workflow/lifecycle/recover.py`
- `tools/release_workflow/lifecycle/restoration.py`
- `tools/release_workflow/lifecycle/tooling.py`
- `tools/release_workflow/lifecycle/transaction.py`
- `tools/release_workflow/version_transition.py`

### Commit plan assessment for step 9 build-release-lifecycle (exchange 1) (round 2)

The independent explicit-root checker returns `state=valid`, `ready=true`, nineteen staged paths, five ordered groups and no diagnostics. I read `a.commit`; the new recorded-version-plan group precedes preparation, and the documentation body matches the Yes verdict. Membership, dependency order, conventional subjects and bodies are accurate. No amendment is needed.

### Findings and boundaries for step 9 build-release-lifecycle (exchange 1) (round 2)

Unresolved findings: None.

Boundary-crossing work: None.

### Writer instructions for step 9 build-release-lifecycle (exchange 1) (round 2)

No further Step 9 rework is requested. Present this advisory commit-ready result at the existing human convergence gate. A human choice remains required before committing or advancing the owning workflow.

### Decision rationale for step 9 build-release-lifecycle (exchange 1) (round 2)

All six readiness-floor results pass: exact identity, complete scoped implementation, green reviewer checks with static coverage assessment, attributable staged scope, resolution of the carried finding with no new blocker, and accurate independently checked commit grouping. This round made no substantive repair. Recommend commit-ready as an advisory result; it authorizes no commit.

### Final reviewer decision for step 9 build-release-lifecycle (exchange 1) (round 2)

Decision: commit-ready (advisory). The evidence floor is complete, but this recommendation does not authorize a commit; authority remains at the durable human gate.

<!-- review-entry-id: answer-step-9-round-2 -->

## Round 2 by human - Step 9 - human-confirmation

- Recorded: 2026-12-26T12:21:25+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 9
- Outcome: human-confirmation

Human choice: Commit
Outcome: continue-owning-workflow

<!-- review-entry-id: human-confirmation-round-2 -->

## Round 1 by requestor - Step 10

- Recorded: 2026-12-26T12:51:23+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Implementation step: 10
- Outcome: request

### Review identity for step 10 build-release-lifecycle (round 1)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
Implementation step: 10
Review round: 1

### Code review evidence for step 10 build-release-lifecycle (round 1)

request_index_tree: 6b6e747fff8402dd0363d6c80e2bb3c73aad9db3
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): prepare a build with pre
group 1 path: tools/release_workflow/lifecycle/pre.py
group 1 path: tools/release_workflow/lifecycle/admission.py
group 1 path: tools/release_workflow/cli.py
group 1 path: tests/unit/tools/release_workflow/pre_support.py
group 1 path: tests/unit/tools/release_workflow/preflight_support.py
group 1 path: tests/unit/tools/release_workflow/preparation_support.py
group 1 path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
group 1 path: tests/unit/tools/release_workflow/test_lifecycle_pre/__init__.py
group 1 path: tests/unit/tools/release_workflow/test_lifecycle_pre/test_lifecycle_pre_tdd.py
group 1 path: tests/unit/tools/release_workflow/test_lifecycle_words/test_lifecycle_words_tdd.py
group 1 path: tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py
group 2: feat(release): call the handoff in the build scope
group 2 path: bin/release_workflow.bat
group 2 path: .gitattributes
group 2 path: tests/unit/tools/release_workflow/launcher_simulation.py
group 2 path: tests/unit/tools/release_workflow/lifecycle_consuming_project/build.bat
group 2 path: tests/unit/tools/release_workflow/test_launchers/test_gcliff_source_tdd.py
group 2 path: tests/unit/tools/release_workflow/test_launchers/test_release_handoff_tdd.py
group 3: test(release): record the native build checks
group 3 path: tests/unit/tools/release_workflow/lifecycle_native_checks.py
group 3 path: tests/unit/tools/release_workflow/lifecycle_native_scenarios.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_native_evidence/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py
group 4: docs(build-release-lifecycle): record step 10 validation
group 4 path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: .gitattributes
staged path: bin/release_workflow.bat
staged path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: tests/unit/tools/release_workflow/launcher_simulation.py
staged path: tests/unit/tools/release_workflow/lifecycle_consuming_project/build.bat
staged path: tests/unit/tools/release_workflow/lifecycle_native_checks.py
staged path: tests/unit/tools/release_workflow/lifecycle_native_scenarios.py
staged path: tests/unit/tools/release_workflow/pre_support.py
staged path: tests/unit/tools/release_workflow/preflight_support.py
staged path: tests/unit/tools/release_workflow/preparation_support.py
staged path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
staged path: tests/unit/tools/release_workflow/test_launchers/test_gcliff_source_tdd.py
staged path: tests/unit/tools/release_workflow/test_launchers/test_release_handoff_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_native_evidence/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json
staged path: tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_pre/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_pre/test_lifecycle_pre_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_words/test_lifecycle_words_tdd.py
staged path: tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py
staged path: tools/release_workflow/cli.py
staged path: tools/release_workflow/lifecycle/admission.py
staged path: tools/release_workflow/lifecycle/pre.py
```

### Validation scope for step 10 build-release-lifecycle (round 1)

Validation scope: the whole suite.

### Requestor assessment for step 10 build-release-lifecycle (round 1)

Step 10 is fully implemented.

- **Tests and coverage**: `ghog day --full=speed --whole-suite` ended with exit 0:
  every test passes, coverage is 100, with 0 duration outliers and 0 exclusions.
- **Static checks**: `check.bat` passes: ty, pyright, ruff, radon, vulture, file
  size, Markdown and end of file.
- **Native record**: the six checks of milestone `step-10` passed on this host, and
  the committed record matches the staged sources.
- **Architecture**: `pre.py` orders modules that keep their own rules. Processes,
  Git, files, clock and random values are ports.
- **Performance**: every pass is linear in the records of the artifact home.
- **Features**: other commands write straight to their caller as before, and
  `gcliff.bat` is unchanged.

### Implementation report for step 10 build-release-lifecycle (round 1)

- **`pre.py`**: an ordinary build gets a handoff and nothing else. A release runs the
  preflight, the lock, the replan, the first record, the writes and the handoff;
  the shipped command still refuses it with status 2.
- **`bin/release_workflow.bat`**: for `pre` alone, it reads one path from a private
  file, checks it, calls it in the caller's scope and compares the completion id.
- **`lifecycle_consuming_project/build.bat`**: the representative build, with its
  owner, its argument check and the order `pre`, gate, `post`.
- **Native record**: `lifecycle_native_checks.py` and its scenarios, milestone
  `step-10`, with the committed record and its test.

Differences from the plan's text:

- `Handler` in `cli.py` has a new field `stops`: one minimum class per command could
  not let an ordinary `pre` warn while `pre rel` stops.
- The support of the `pre` tests is in the new `pre_support.py`. The code of
  `launcher_simulation.py` did not change: the simulated adapters reach the run
  through the injected handler.
- `lock_refusal` of `admission.py` is now shared with `pre`.
- `build.bat` passes `--project-root-env`, since a batch argument cannot hold `%`,
  `^` or `!`.
- `test_gcliff_source_tdd.py` removes the `pre` blocks before it compares
  `gcliff.bat` with the release launcher.

Points worth a close look:

- The launcher detects the caller's expansion mode only when its first word is
  `pre`. The engine refuses a batch call where an option comes before `pre`, since
  the launcher would then call no handoff.
- The launcher drops an inherited variable named `ERRORLEVEL` for every command, so
  the engine no longer sees it either.
- The code page belongs to the console: two builds at the same time in one console
  can disturb each other. The launcher then refuses the handoff, status 1.
- A release whose lock cannot be taken back after a failed publication ends with
  status 3 and keeps waiting for its gate.
- Until Step 11, a build that reached its gate ends with the status 2 of the missing
  `post`. The native record states it.

No exclusion was added or raised.

Writer notes: `.reviews/a.build-release-lifecycle.step10.journal.md` and
`.reviews/a.build-release-lifecycle.step10.handoff.md`.

### Change summary for step 10 build-release-lifecycle (round 1)

Groups of `a.commit`, in order:

1. `feat(release): prepare a build with pre`
2. `feat(release): call the handoff in the build scope`
3. `test(release): record the native build checks`
4. `docs(build-release-lifecycle): record step 10 validation`

Staged paths (23):

- `.gitattributes`
- `bin/release_workflow.bat`
- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`
- `tests/unit/tools/release_workflow/launcher_simulation.py`
- `tests/unit/tools/release_workflow/lifecycle_consuming_project/build.bat`
- `tests/unit/tools/release_workflow/lifecycle_native_checks.py`
- `tests/unit/tools/release_workflow/lifecycle_native_scenarios.py`
- `tests/unit/tools/release_workflow/pre_support.py`
- `tests/unit/tools/release_workflow/preflight_support.py`
- `tests/unit/tools/release_workflow/preparation_support.py`
- `tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py`
- `tests/unit/tools/release_workflow/test_launchers/test_gcliff_source_tdd.py`
- `tests/unit/tools/release_workflow/test_launchers/test_release_handoff_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json`
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_pre/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_pre/test_lifecycle_pre_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_words/test_lifecycle_words_tdd.py`
- `tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py`
- `tools/release_workflow/cli.py`
- `tools/release_workflow/lifecycle/admission.py`
- `tools/release_workflow/lifecycle/pre.py`

### Writer response for step 10 build-release-lifecycle (round 1)

Writer response:

This is the first round: there is no earlier feedback and no disagreement.

### Reviewer focus for step 10 build-release-lifecycle (round 1)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-10-round-1 -->

## Round 1 by reviewer - Step 10

- Recorded: 2026-12-26T13:00:44+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 10
- Outcome: answer

### Assessed index identity for step 10 build-release-lifecycle (exchange 1) (round 1)

Baseline index tree: 6b6e747fff8402dd0363d6c80e2bb3c73aad9db3

Assessed index tree: 840c8343d6622a926553c8efa927c93447195453

### Implementation check for step 10 build-release-lifecycle (exchange 1) (round 1)

Result:

Yes. Step 10 has been fully implemented.

`PreCommand` routes ordinary builds without a transaction, checks invocation reuse before and under the operation lock for a release, uses the locked replan, and regains ownership and restores if publication fails. The public handler deliberately keeps `rel` unavailable until Step 11 and `snap` until Step 12. Publication reads the handoff back before printing its sole path line.

The launcher redirects only `pre`, requires one complete output line and a valid handoff name/id, crosses its local scope with fresh values, clears and checks the completion id, restores the code page and cleans its private directory. The representative build checks arguments before passing them on and preserves the owner and gate order. I inspected the command, launcher, consuming build, native recorder, catalog and matching tests. No blocking architecture, performance, line-budget, coverage or feature-integrity defect was found.

Validation plan effects:

The exact Step 10 section retains the required Yes verdict and has no missing-work section. I added only reviewer evidence to its unit-test subsection: the bound focused result, static boundary review and current listed native-source digests. The attributable metadata patch is staged. No other step or umbrella row changed. No implementation or test repair was made, and `a.commit` was left unchanged.

### Pre-repair mandatory checks and coverage for step 10 build-release-lifecycle (exchange 1) (round 1)

The requestor reports `ghog day --full=speed --whole-suite` exit 0, measured coverage 100%, zero outliers and zero exclusions. These remain requestor results; the reviewer did not repeat the walk or measure coverage.

The reviewer ran each permitted command once: the bound `ghog affected --no-cov --scope-file=<round scope>` completed with exit 0 at 2026-12-26T12:56:56+01:00; `ghog check` completed with exit 0 at 12:59:17+01:00. Both freshness checks passed, and `ghog status` confirmed completion. No printed next-step command was followed.

The retained `step-10` native record has six passing observations within their bounds and a passing timeout demonstration. I independently matched all 13 listed LF-normalized source digests with current files; native scenarios were not rerun by the reviewer. Static unit review covers ordinary/release paths, invocation races, publication failures and recovery, launcher parsing and cleanup, and deliberately broken native records. The gate measures `tools` with its configured omissions; batch files, recorder/scenario support and initializers carry no coverage percentage. Their top-level helpers are referenced by tests, internal helpers or the native catalog. No missing case or unreferenced symbol was identified.

### Resolved validation set and sources for step 10 build-release-lifecycle (exchange 1) (round 1)

The request and current project default resolve to `ghog day --full=speed --whole-suite`, source project, with whole-suite speed fingerprint `686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6`. The focused command used the exact core-owned round scope, without coverage.

### Resolver drift and direction for step 10 build-release-lifecycle (exchange 1) (round 1)

No resolver drift was found. The request's project command and whole-suite speed selector agree with the current contract.

### Repository state around validation for step 10 build-release-lifecycle (exchange 1) (round 1)

The request and baseline index are `6b6e747fff8402dd0363d6c80e2bb3c73aad9db3`. The assessed index is `840c8343d6622a926553c8efa927c93447195453`. The attribution command proves the reviewer's patch to the exact validation plan. The final comparison reports only that tracked path and `<index>`, plus ignored check logs, with no untracked or other tracked side effect. The umbrella digest is unchanged: `f83d5a00a1ee52a7e11775d47aeecfba5c731bb045933f5aefc78dac61855e7a`.

### Repair inventory for step 10 build-release-lifecycle (exchange 1) (round 1)

Repairs made:

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`: staged reviewer evidence only; polishing review metadata.
- No implementation or test repair was made.

Paths staged:

- `.gitattributes`
- `bin/release_workflow.bat`
- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`
- `tests/unit/tools/release_workflow/launcher_simulation.py`
- `tests/unit/tools/release_workflow/lifecycle_consuming_project/build.bat`
- `tests/unit/tools/release_workflow/lifecycle_native_checks.py`
- `tests/unit/tools/release_workflow/lifecycle_native_scenarios.py`
- `tests/unit/tools/release_workflow/pre_support.py`
- `tests/unit/tools/release_workflow/preflight_support.py`
- `tests/unit/tools/release_workflow/preparation_support.py`
- `tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py`
- `tests/unit/tools/release_workflow/test_launchers/test_gcliff_source_tdd.py`
- `tests/unit/tools/release_workflow/test_launchers/test_release_handoff_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json`
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_pre/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_pre/test_lifecycle_pre_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_words/test_lifecycle_words_tdd.py`
- `tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py`
- `tools/release_workflow/cli.py`
- `tools/release_workflow/lifecycle/admission.py`
- `tools/release_workflow/lifecycle/pre.py`

### Commit plan assessment for step 10 build-release-lifecycle (exchange 1) (round 1)

The independent explicit-root checker returns `state=valid`, `ready=true`, twenty-three staged paths, four ordered groups and no diagnostics. I read `a.commit`: the command precedes its launcher/build integration, then native evidence and Step 10 validation. File membership, dependency order, conventional subjects and bodies are accurate. No amendment is needed.

### Findings and boundaries for step 10 build-release-lifecycle (exchange 1) (round 1)

Unresolved findings: None.

Boundary-crossing work: None.

### Writer instructions for step 10 build-release-lifecycle (exchange 1) (round 1)

No further Step 10 rework is requested. Present this advisory commit-ready result at the existing human convergence gate. A human choice remains required before committing or advancing the owning workflow.

### Decision rationale for step 10 build-release-lifecycle (exchange 1) (round 1)

All six readiness-floor results pass: exact identity, complete scoped implementation, green reviewer checks with static coverage assessment and matching retained native digests, attributable staged scope, no unresolved finding, and an accurate independently checked commit plan. This round made no substantive repair. Recommend commit-ready as an advisory result; it authorizes no commit.

### Final reviewer decision for step 10 build-release-lifecycle (exchange 1) (round 1)

Decision: commit-ready (advisory). The evidence floor is complete, but this recommendation does not authorize a commit; authority remains at the durable human gate.

<!-- review-entry-id: answer-step-10-round-1 -->

## Round 1 by human - Step 10 - human-confirmation

- Recorded: 2026-12-26T13:03:25+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 10
- Outcome: human-confirmation

Human choice: Commit
Outcome: continue-owning-workflow

<!-- review-entry-id: human-confirmation-round-1 -->

## Round 1 by requestor - Step 11

- Recorded: 2026-12-26T15:16:35+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Implementation step: 11
- Outcome: request

### Review identity for step 11 build-release-lifecycle (round 1)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
Implementation step: 11
Review round: 1

### Code review evidence for step 11 build-release-lifecycle (round 1)

request_index_tree: 2aa2328e3aa95a954b4e660e24f79df452a24b59
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): read what one commit changes
group 1 path: tools/release_workflow/git_queries.py
group 1 path: tests/unit/tools/release_workflow/git_write_simulation.py
group 1 path: tests/unit/tools/release_workflow/test_git_queries/test_git_queries_tdd.py
group 2: feat(release): settle a release with post
group 2 path: tools/release_workflow/cli.py
group 2 path: tools/release_workflow/lifecycle/messages.py
group 2 path: tools/release_workflow/lifecycle/pending.py
group 2 path: tools/release_workflow/lifecycle/post.py
group 2 path: tools/release_workflow/lifecycle/pre.py
group 2 path: tools/release_workflow/lifecycle/recover.py
group 2 path: tools/release_workflow/lifecycle/restoration.py
group 2 path: tools/release_workflow/lifecycle/validation.py
group 2 path: tests/unit/tools/release_workflow/lifecycle_support.py
group 2 path: tests/unit/tools/release_workflow/post_support.py
group 2 path: tests/unit/tools/release_workflow/pre_support.py
group 2 path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
group 2 path: tests/unit/tools/release_workflow/test_lifecycle_post/__init__.py
group 2 path: tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_retry_tdd.py
group 2 path: tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_tdd.py
group 2 path: tests/unit/tools/release_workflow/test_lifecycle_pre/test_lifecycle_pre_tdd.py
group 2 path: tests/unit/tools/release_workflow/test_lifecycle_validation/__init__.py
group 2 path: tests/unit/tools/release_workflow/test_lifecycle_validation/test_lifecycle_validation_tdd.py
group 2 path: tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py
group 3: feat(release): keep the gate status in the launcher
group 3 path: bin/release_workflow.bat
group 3 path: tests/unit/tools/release_workflow/test_launchers/test_gcliff_source_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_launchers/test_release_handoff_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_launchers/test_release_post_status_tdd.py
group 4: test(release): record complete native releases
group 4 path: tests/unit/tools/release_workflow/lifecycle_native_checks.py
group 4 path: tests/unit/tools/release_workflow/lifecycle_native_releases.py
group 4 path: tests/unit/tools/release_workflow/lifecycle_native_scenarios.py
group 4 path: tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json
group 4 path: tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py
group 5: docs(build-release-lifecycle): record step 11 validation
group 5 path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: bin/release_workflow.bat
staged path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: tests/unit/tools/release_workflow/git_write_simulation.py
staged path: tests/unit/tools/release_workflow/lifecycle_native_checks.py
staged path: tests/unit/tools/release_workflow/lifecycle_native_releases.py
staged path: tests/unit/tools/release_workflow/lifecycle_native_scenarios.py
staged path: tests/unit/tools/release_workflow/lifecycle_support.py
staged path: tests/unit/tools/release_workflow/post_support.py
staged path: tests/unit/tools/release_workflow/pre_support.py
staged path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_queries/test_git_queries_tdd.py
staged path: tests/unit/tools/release_workflow/test_launchers/test_gcliff_source_tdd.py
staged path: tests/unit/tools/release_workflow/test_launchers/test_release_handoff_tdd.py
staged path: tests/unit/tools/release_workflow/test_launchers/test_release_post_status_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json
staged path: tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_post/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_retry_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_pre/test_lifecycle_pre_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_validation/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_validation/test_lifecycle_validation_tdd.py
staged path: tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py
staged path: tools/release_workflow/cli.py
staged path: tools/release_workflow/git_queries.py
staged path: tools/release_workflow/lifecycle/messages.py
staged path: tools/release_workflow/lifecycle/pending.py
staged path: tools/release_workflow/lifecycle/post.py
staged path: tools/release_workflow/lifecycle/pre.py
staged path: tools/release_workflow/lifecycle/recover.py
staged path: tools/release_workflow/lifecycle/restoration.py
staged path: tools/release_workflow/lifecycle/validation.py
```

### Validation scope for step 11 build-release-lifecycle (round 1)

Validation scope: the whole suite.

### Requestor assessment for step 11 build-release-lifecycle (round 1)

Step 11 is fully implemented.

- **Tests and coverage**: `ghog day --full=speed --whole-suite` ended with exit 0:
  every test passes, coverage is 100, with 0 duration outliers and 0 exclusions.
- **Static checks**: `check.bat` passes: ty, pyright, ruff, radon, vulture, file
  size, Markdown and end of file.
- **Native record**: the eleven checks of milestone `step-11` passed on this host,
  and the committed record matches the staged sources.
- **Architecture**: `validation.py` reads once, then compares without a read. Git,
  processes, files, clock and mutex are ports.
- **Performance**: `post` contacts no remote, and lists each repository once.
- **Features**: other commands and `recover` behave as before, and `gcliff.bat` is
  unchanged.

### Implementation report for step 11 build-release-lifecycle (round 1)

- **`post.py`**: the three forms, tested in the order retry, handoff, ordinary build.
  The first result is bound to the owner and the token, and never changes. The
  outcome is decided by reading the tag again.
- **`validation.py`**: `observe`, `check_identity` and `gate_changes`.
- **`bin/release_workflow.bat`**: the gate status of an ordinary `post` survives any
  failure of the engine. A release always ends with the engine's status.
- **`pre.py`**: `rel` is available. `snap` stays refused.
- **Native record**: milestone `step-11`, five more checks, with complete releases.

Differences from the plan's text:

- `git_queries.py` has a new read, `commit_change`: the rule for a tooling that
  releases itself needs the parent and the paths of the release commit.
- `Handler` in `cli.py` has a new field `record_only`: the release forms of `post`
  read no declaration, while an ordinary `post` warns below the minimum.
- `completed` moved from `recover.py` to `restoration.py`, and `messages.finish` is
  shared with `pending.py`.
- The release scenarios are in the new `lifecycle_native_releases.py`, and the
  support of the tests in the new `post_support.py`.
- Existing tests that listed the shipped commands or refused `rel` were updated.

Points worth a close look:

- The launcher reads its last argument as the gate status, as the design says. A
  call that puts an option after a green status ends with 1.
- A valid tag whose last record cannot be written ends `unresolved`, status 1. A
  retry only acknowledges it.
- A result that cannot be recorded gives 1 when green and 3 when red, and the
  project is left as it is.
- A green release whose restoration has begun is never validated, status 3.
- `pre rel` refuses a tooling with an untracked engine module. The native record
  must therefore be made with new modules staged.

No exclusion was added or raised.

Writer notes: `.reviews/a.build-release-lifecycle.step11.journal.md` and
`.reviews/a.build-release-lifecycle.step11.handoff.md`.

### Change summary for step 11 build-release-lifecycle (round 1)

Groups of `a.commit`, in order:

1. `feat(release): read what one commit changes`
2. `feat(release): settle a release with post`
3. `feat(release): keep the gate status in the launcher`
4. `test(release): record complete native releases`
5. `docs(build-release-lifecycle): record step 11 validation`

Staged paths (32):

- `bin/release_workflow.bat`
- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`
- `tests/unit/tools/release_workflow/git_write_simulation.py`
- `tests/unit/tools/release_workflow/lifecycle_native_checks.py`
- `tests/unit/tools/release_workflow/lifecycle_native_releases.py`
- `tests/unit/tools/release_workflow/lifecycle_native_scenarios.py`
- `tests/unit/tools/release_workflow/lifecycle_support.py`
- `tests/unit/tools/release_workflow/post_support.py`
- `tests/unit/tools/release_workflow/pre_support.py`
- `tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py`
- `tests/unit/tools/release_workflow/test_git_queries/test_git_queries_tdd.py`
- `tests/unit/tools/release_workflow/test_launchers/test_gcliff_source_tdd.py`
- `tests/unit/tools/release_workflow/test_launchers/test_release_handoff_tdd.py`
- `tests/unit/tools/release_workflow/test_launchers/test_release_post_status_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json`
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_post/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_retry_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_pre/test_lifecycle_pre_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_validation/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_validation/test_lifecycle_validation_tdd.py`
- `tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py`
- `tools/release_workflow/cli.py`
- `tools/release_workflow/git_queries.py`
- `tools/release_workflow/lifecycle/messages.py`
- `tools/release_workflow/lifecycle/pending.py`
- `tools/release_workflow/lifecycle/post.py`
- `tools/release_workflow/lifecycle/pre.py`
- `tools/release_workflow/lifecycle/recover.py`
- `tools/release_workflow/lifecycle/restoration.py`
- `tools/release_workflow/lifecycle/validation.py`

### Writer response for step 11 build-release-lifecycle (round 1)

Writer response:

This is the first round: there is no earlier feedback and no disagreement.

### Reviewer focus for step 11 build-release-lifecycle (round 1)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-11-round-1 -->

## Round 1 by reviewer - Step 11

- Recorded: 2026-12-26T15:26:10+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 11
- Outcome: answer

### Assessed index identity for step 11 build-release-lifecycle (exchange 1) (round 1)

Baseline index tree: 2aa2328e3aa95a954b4e660e24f79df452a24b59

Assessed index tree: b48bbb1debb417bc31f8fb5aae9330354e221372

### Implementation check for step 11 build-release-lifecycle (exchange 1) (round 1)

Result:

Yes. Step 11 has been fully implemented.

The three forms of `post` follow the specified precedence. A first result requires the recorded build owner and gate token, checked before and under the operation lock; a retry cannot supply a first result or replace an earlier one. Green finalization compares branch, tag, owned bytes, index and tooling, writes and reads back the new tag object, then uses compare-and-swap under the repository mutex. Reading the tag again determines the result. A stopped finalization is retried or acknowledged without a second successful replacement; red gates use the checked restoration. `pre rel` is available and `snap` remains deferred to Step 12.

The self-release checks permit only the owned release commit on the captured parent and refuse executable inputs or other changes. Consumer tracked changes warn and remain. Ordinary launcher statuses preserve a red gate even when the engine fails; release and retry calls retain the engine status.

Architecture, performance and feature-integrity review found no blocking issue. Observation and comparison are separate and boundaries are injected. Owned checks are linear; differing path names are sorted in the tooling comparison and warning list. The static coverage review found tests for the added production symbols, binding failures, finalization table, retries, identity differences and launcher rules. The coverage scope is `tools`; native scenarios and batch files do not acquire a coverage percentage.

Readiness floor: exact identity passes; implementation completeness passes; reviewer validation and static coverage assessment pass; staged attribution passes; no unresolved finding remains; `a.commit` passes mechanical and semantic assessment.

Validation plan effects:

Updated only the Step 11 rows of `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`: added independent reviewer evidence and qualified the performance description for sorted tooling differences. The exact Yes conclusion remains. No other step or umbrella row was changed.

### Pre-repair mandatory checks and coverage for step 11 build-release-lifecycle (exchange 1) (round 1)

The initial index was `2aa2328e3aa95a954b4e660e24f79df452a24b59`, exactly the request-time tree. Baseline validation-state and the validation document's pre-edit blob were retained before metadata edits.

Reviewer evidence: the bound `ghog affected --no-cov --scope-file=.reviews/a.review-scope.code.v0.14.0.build-release-lifecycle.json` completed fresh with exit 0 at 2026-12-26 15:18:52+01:00; `ghog check` completed fresh with exit 0 at 15:20:48+01:00. Both were run once. Groundhog status confirmed each done result. Markdown validation after the metadata edits passed.

The retained native record has eleven passing observations, expected and observed values equal, durations within bounds, and 22 listed LF-normalized source digests matching current files. Its timeout proof reports a live helper at the bound and an ended helper tree afterward. The native scenarios were not rerun by the reviewer.

### Resolved validation set and sources for step 11 build-release-lifecycle (exchange 1) (round 1)

The request and current resolver require `ghog day --full=speed --whole-suite`, source `project`, with the bound whole-suite speed scope. The requestor reports exit 0, coverage 100, zero duration outliers and zero exclusions. The reviewer did not repeat that requestor-owned walk or measure coverage.

### Resolver drift and direction for step 11 build-release-lifecycle (exchange 1) (round 1)

No drift. `.review-validation` is absent, so the built-in project default applies and is completed with the bound whole-suite selector. No additional mandatory command was declared by this step or request.

### Repository state around validation for step 11 build-release-lifecycle (exchange 1) (round 1)

The final assessed index is `b48bbb1debb417bc31f8fb5aae9330354e221372`. Automated before/after comparison reports changes only to the exact Step 11 validation document and `<index>`, plus ignored reviewer logs. Manual review permits these attributable review metadata changes; no implementation, test, other tracked validation side effect or untracked side effect was introduced. The pre-existing unstaged protocol transcript remains outside the staged review subject.

The applicable umbrella digest remains `f83d5a00a1ee52a7e11775d47aeecfba5c731bb045933f5aefc78dac61855e7a`.

### Repair inventory for step 11 build-release-lifecycle (exchange 1) (round 1)

Repairs made:

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`: polishing-only review metadata. Added reviewer evidence and accurately described sorting complexity in the Step 11 performance rows. The evidence launcher proved attribution, and only the reviewer metadata patch was staged.
  No substantive code or test repair was made. There was no literal `Human guidance:` block.

Paths staged:

- `bin/release_workflow.bat`
- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`
- `tests/unit/tools/release_workflow/git_write_simulation.py`
- `tests/unit/tools/release_workflow/lifecycle_native_checks.py`
- `tests/unit/tools/release_workflow/lifecycle_native_releases.py`
- `tests/unit/tools/release_workflow/lifecycle_native_scenarios.py`
- `tests/unit/tools/release_workflow/lifecycle_support.py`
- `tests/unit/tools/release_workflow/post_support.py`
- `tests/unit/tools/release_workflow/pre_support.py`
- `tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py`
- `tests/unit/tools/release_workflow/test_git_queries/test_git_queries_tdd.py`
- `tests/unit/tools/release_workflow/test_launchers/test_gcliff_source_tdd.py`
- `tests/unit/tools/release_workflow/test_launchers/test_release_handoff_tdd.py`
- `tests/unit/tools/release_workflow/test_launchers/test_release_post_status_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json`
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_post/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_retry_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_pre/test_lifecycle_pre_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_validation/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_validation/test_lifecycle_validation_tdd.py`
- `tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py`
- `tools/release_workflow/cli.py`
- `tools/release_workflow/git_queries.py`
- `tools/release_workflow/lifecycle/messages.py`
- `tools/release_workflow/lifecycle/pending.py`
- `tools/release_workflow/lifecycle/post.py`
- `tools/release_workflow/lifecycle/pre.py`
- `tools/release_workflow/lifecycle/recover.py`
- `tools/release_workflow/lifecycle/restoration.py`
- `tools/release_workflow/lifecycle/validation.py`

### Commit plan assessment for step 11 build-release-lifecycle (exchange 1) (round 1)

The independent checker returned state `valid`, ready `true`, with all 32 staged paths, five ordered groups and no diagnostics. File membership, dependency order, scope and conventional subjects remain accurate. `a.commit` was left unchanged.

1. `feat(release): read what one commit changes` (3 paths).
2. `feat(release): settle a release with post` (19 paths).
3. `feat(release): keep the gate status in the launcher` (4 paths).
4. `test(release): record complete native releases` (5 paths).
5. `docs(build-release-lifecycle): record step 11 validation` (1 paths).

### Findings and boundaries for step 11 build-release-lifecycle (exchange 1) (round 1)

Unresolved findings: None.

Boundary-crossing work: None.

### Writer instructions for step 11 build-release-lifecycle (exchange 1) (round 1)

Consume this advisory `commit-ready` answer through the requestor workflow. Retain the Step 11 validation metadata. Any commit choice and the continuation of the owning workflow remain with the requestor and human; this answer does not authorize a commit.

### Decision rationale for step 11 build-release-lifecycle (exchange 1) (round 1)

Recommend advisory `commit-ready`. All six readiness-floor results pass, the focused reviewer evidence is green, no static coverage gap or unresolved defect was found, and the round made only attributable review metadata edits.

### Final reviewer decision for step 11 build-release-lifecycle (exchange 1) (round 1)

Decision: commit-ready (advisory). The evidence floor is complete, but this recommendation does not authorize a commit; authority remains at the durable human gate.

<!-- review-entry-id: answer-step-11-round-1 -->

## Round 1 by human - Step 11 - human-confirmation

- Recorded: 2026-12-26T15:38:05+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 11
- Outcome: human-confirmation

Human choice: Commit
Outcome: continue-owning-workflow

<!-- review-entry-id: human-confirmation-round-1 -->

## Round 1 by requestor - Step 12

- Recorded: 2026-12-26T21:04:04+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Implementation step: 12
- Outcome: request

### Review identity for step 12 build-release-lifecycle (round 1)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
Implementation step: 12
Review round: 1

### Code review evidence for step 12 build-release-lifecycle (round 1)

request_index_tree: fbd5babfe080d2595d5d2d8f2c974e27ef4cbcc7
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): ask for one line or several lines
group 1 path: tools/release_workflow/inputs.py
group 1 path: tests/unit/tools/release_workflow/test_inputs/test_inputs_tdd.py
group 2: feat(release): replace the text with the version
group 2 path: tools/release_workflow/version_transition.py
group 2 path: tests/unit/tools/release_workflow/test_version_transition/test_version_replacement_tdd.py
group 3: refactor(release): share the checks of a release
group 3 path: tools/release_workflow/lifecycle/trusted_context.py
group 3 path: tools/release_workflow/lifecycle/preflight.py
group 3 path: tools/release_workflow/lifecycle/admission.py
group 3 path: tools/release_workflow/lifecycle/preparation.py
group 3 path: tools/release_workflow/lifecycle/dirty.py
group 3 path: tools/release_workflow/lifecycle/committer.py
group 3 path: tools/release_workflow/lifecycle/words.py
group 3 path: tools/release_workflow/tags.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_trusted_context/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_trusted_context/test_lifecycle_trusted_context_tdd.py
group 4: feat(release): make the next snapshot
group 4 path: tools/release_workflow/lifecycle/snapshot_inputs.py
group 4 path: tools/release_workflow/lifecycle/snapshot.py
group 4 path: tools/release_workflow/lifecycle/pre.py
group 4 path: tools/release_workflow/cli.py
group 4 path: tests/unit/tools/release_workflow/git_write_simulation.py
group 4 path: tests/unit/tools/release_workflow/snapshot_support.py
group 4 path: tests/unit/tools/release_workflow/pre_support.py
group 4 path: tests/unit/tools/release_workflow/test_lifecycle_snapshot_inputs/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_lifecycle_snapshot_inputs/test_lifecycle_snapshot_inputs_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_lifecycle_snapshot/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_lifecycle_snapshot/test_lifecycle_snapshot_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_lifecycle_snapshot/test_lifecycle_snapshot_failures_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_lifecycle_pre/test_lifecycle_pre_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py
group 5: test(release): split the retry of a real release
group 5 path: tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_retry_tdd.py
group 6: test(release): record a native snapshot
group 6 path: tests/unit/tools/release_workflow/lifecycle_native_scenarios.py
group 6 path: tests/unit/tools/release_workflow/lifecycle_native_releases.py
group 6 path: tests/unit/tools/release_workflow/lifecycle_native_checks.py
group 6 path: tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json
group 6 path: tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py
group 7: docs(build-release-lifecycle): record step 12 validation
group 7 path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: tests/unit/tools/release_workflow/git_write_simulation.py
staged path: tests/unit/tools/release_workflow/lifecycle_native_checks.py
staged path: tests/unit/tools/release_workflow/lifecycle_native_releases.py
staged path: tests/unit/tools/release_workflow/lifecycle_native_scenarios.py
staged path: tests/unit/tools/release_workflow/pre_support.py
staged path: tests/unit/tools/release_workflow/snapshot_support.py
staged path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
staged path: tests/unit/tools/release_workflow/test_inputs/test_inputs_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json
staged path: tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_retry_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_pre/test_lifecycle_pre_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_snapshot/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_snapshot/test_lifecycle_snapshot_failures_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_snapshot/test_lifecycle_snapshot_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_snapshot_inputs/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_snapshot_inputs/test_lifecycle_snapshot_inputs_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_trusted_context/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_trusted_context/test_lifecycle_trusted_context_tdd.py
staged path: tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_version_transition/test_version_replacement_tdd.py
staged path: tools/release_workflow/cli.py
staged path: tools/release_workflow/inputs.py
staged path: tools/release_workflow/lifecycle/admission.py
staged path: tools/release_workflow/lifecycle/committer.py
staged path: tools/release_workflow/lifecycle/dirty.py
staged path: tools/release_workflow/lifecycle/pre.py
staged path: tools/release_workflow/lifecycle/preflight.py
staged path: tools/release_workflow/lifecycle/preparation.py
staged path: tools/release_workflow/lifecycle/snapshot.py
staged path: tools/release_workflow/lifecycle/snapshot_inputs.py
staged path: tools/release_workflow/lifecycle/trusted_context.py
staged path: tools/release_workflow/lifecycle/words.py
staged path: tools/release_workflow/tags.py
staged path: tools/release_workflow/version_transition.py
```

### Validation scope for step 12 build-release-lifecycle (round 1)

Validation scope: the whole suite.

### Requestor assessment for step 12 build-release-lifecycle (round 1)

Step 12 is fully implemented.

- **Tests and coverage**: `ghog day --full=speed --whole-suite` ended with exit 0:
  every test passes, coverage is 100, with 0 duration outliers and 0 exclusions.
- **Static checks**: `check.bat` passes: ty, pyright, ruff, radon, vulture, file
  size, Markdown and end of file.
- **Native record**: the twelve checks of milestone `step-12` passed on this host,
  and the committed record matches the staged sources.
- **Architecture**: `next_target` and `ReplacedText.apply` are pure. The snapshot uses
  the committer and the restoration of a release, and has none of its own.
- **Performance**: one fetch at most, two plans, and one more reading of the tags
  under the mutex.
- **Features**: `versions set`, releases and ordinary builds behave as before. Two
  refusals of the release preflight have a wording that fits both commands.

### Implementation report for step 12 build-release-lifecycle (round 1)

- **`snapshot_inputs.py`**: the level, and the title and notes from a payload or the
  console, kept as typed and validated.
- **`snapshot.py`**: `next_target`, the starting state, the checks before the lock and
  under it, the writes, the commit, and the `snapshot` command.
- **`version_transition.py`**: `ReplacedText` puts the new text in the same write of
  `version.txt` as the version.
- **`inputs.py`**: `ask_line` and `ask_lines`.
- **`pre.py`**: `snap` commits the snapshot and writes a handoff that says the work is
  done. `cli.py` ships `snapshot`.
- **Native record**: milestone `step-12`, one more check: a release, a snapshot, a
  refused second snapshot, then an ordinary build.

Differences from the plan's text:

- `snapshot.run` receives the inputs as a callable. The questions must come after
  the refusals of the branch, pending work, identity and `version.txt`, and only
  `run` knows that moment.
- `snapshot.run` returns the committed snapshot, not an `Outcome`: the handoff needs
  its id, version and title. A failure is a `PreparationError` with the status.
- `trusted_context.py` is new. It takes the tooling minimum and its fetch out of the
  release preflight, so both commands share them.
- Helpers of `preflight.py`, `preparation.py`, `admission.py`, `tags.py` and
  `words.py` became public for the same reason.
- `CommitRequest.guard` is new: the last reading of the tags and the branch move share
  one section of the repository mutex.
- The native scenario is in `lifecycle_native_releases.py`, whose helpers it needs.
- One test of Step 11 was split in two, since it exceeded the CPU limit in three
  runs in a row. Every check stays.

Points worth a close look:

- The order: refusals without a tag, questions, title size, then the one fetch.
- A reserved version that appears just before the mutex: the branch does not move.
- A failed handoff after the commit is status 1, and says that the commit stays.
- An interruption undoes nothing. The report names the snapshot and `crel`.
- `pre snap` without a build owner is allowed, since a snapshot waits for no gate.

No exclusion was added or raised.

Writer notes: `.reviews/a.build-release-lifecycle.step12.journal.md` and
`.reviews/a.build-release-lifecycle.step12.handoff.md`.

### Change summary for step 12 build-release-lifecycle (round 1)

Groups of `a.commit`, in order:

1. `feat(release): ask for one line or several lines`
2. `feat(release): replace the text with the version`
3. `refactor(release): share the checks of a release`
4. `feat(release): make the next snapshot`
5. `test(release): split the retry of a real release`
6. `test(release): record a native snapshot`
7. `docs(build-release-lifecycle): record step 12 validation`

Staged paths (36):

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`
- `tests/unit/tools/release_workflow/git_write_simulation.py`
- `tests/unit/tools/release_workflow/lifecycle_native_checks.py`
- `tests/unit/tools/release_workflow/lifecycle_native_releases.py`
- `tests/unit/tools/release_workflow/lifecycle_native_scenarios.py`
- `tests/unit/tools/release_workflow/pre_support.py`
- `tests/unit/tools/release_workflow/snapshot_support.py`
- `tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py`
- `tests/unit/tools/release_workflow/test_inputs/test_inputs_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json`
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_retry_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_pre/test_lifecycle_pre_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_snapshot/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_snapshot/test_lifecycle_snapshot_failures_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_snapshot/test_lifecycle_snapshot_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_snapshot_inputs/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_snapshot_inputs/test_lifecycle_snapshot_inputs_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_trusted_context/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_trusted_context/test_lifecycle_trusted_context_tdd.py`
- `tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py`
- `tests/unit/tools/release_workflow/test_version_transition/test_version_replacement_tdd.py`
- `tools/release_workflow/cli.py`
- `tools/release_workflow/inputs.py`
- `tools/release_workflow/lifecycle/admission.py`
- `tools/release_workflow/lifecycle/committer.py`
- `tools/release_workflow/lifecycle/dirty.py`
- `tools/release_workflow/lifecycle/pre.py`
- `tools/release_workflow/lifecycle/preflight.py`
- `tools/release_workflow/lifecycle/preparation.py`
- `tools/release_workflow/lifecycle/snapshot.py`
- `tools/release_workflow/lifecycle/snapshot_inputs.py`
- `tools/release_workflow/lifecycle/trusted_context.py`
- `tools/release_workflow/lifecycle/words.py`
- `tools/release_workflow/tags.py`
- `tools/release_workflow/version_transition.py`

### Writer response for step 12 build-release-lifecycle (round 1)

Writer response:

This is the first round: there is no earlier feedback and no disagreement.

### Reviewer focus for step 12 build-release-lifecycle (round 1)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-12-round-1 -->

## Round 1 by reviewer - Step 12

- Recorded: 2026-12-26T21:14:11+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 12
- Outcome: answer

### Assessed index identity for step 12 build-release-lifecycle (exchange 1) (round 1)

Baseline index tree: fbd5babfe080d2595d5d2d8f2c974e27ef4cbcc7

Assessed index tree: ceed67091c97ab0c5e79c99452aeda5637ce8d91

### Implementation check for step 12 build-release-lifecycle (exchange 1) (round 1)

Result:

Yes. Step 12 has been fully implemented.

`snapshot` and `pre snap` share the same transition. Target selection uses the highest eligible stable release reachable from the captured HEAD, or 0.0.0, requires a higher core than both the current version and baseline, and refuses either stable tag spelling reserving that core. Release-form starts require their own reachable eligible tag; snapshot-form starts need no tag.

Cheap start refusals precede questions. Level, replacement text and effective title size are checked before a possible tooling fetch, with answers retained for the locked replan. The snapshot writes only the second plan, applies the recorded version plan with its replacement text, commits owned paths alone, and checks the target and baseline again under the repository mutex through the branch move. Project tags are untouched. Failures use the shared checked restoration; interruptions remain recoverable.

A successful `pre snap` handoff says the snapshot is done. Failure of that handoff reports the existing commit and status 1. The native catalog covers the subsequent ordinary build running its gate again. Existing version-setting behavior remains covered without replacement text.

Architecture and performance review found no blocking issue: pure target and text rules, one shared transition for both entry points, shared committer and restoration, injected external boundaries, and a bounded number of tag listings with at most one conditional fetch. Static coverage review found tests for the added production symbols, input cases, target examples, failure boundaries, locked reservations, pre handoff and CLI integration. Coverage measures `tools`; batch and native recorder behavior use separate evidence.

Readiness floor: exact identity passes; implementation completeness passes; reviewer validation and static coverage assessment pass; staged attribution passes; no unresolved finding remains; `a.commit` passes mechanical and semantic assessment.

Validation plan effects:

Updated only the Step 12 rows of `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md` with the independent reviewer evidence. The exact Yes conclusion remains. No other step or umbrella row was changed.

### Pre-repair mandatory checks and coverage for step 12 build-release-lifecycle (exchange 1) (round 1)

The initial index `fbd5babfe080d2595d5d2d8f2c974e27ef4cbcc7` exactly matched the request-time tree. Baseline validation-state and the validation document's pre-edit blob were retained before metadata edits.

Reviewer evidence: the bound `ghog affected --no-cov --scope-file=.reviews/a.review-scope.code.v0.14.0.build-release-lifecycle.json` completed fresh with exit 0 at 2026-12-26 21:05:48+01:00; `ghog check` completed fresh with exit 0 at 21:07:48+01:00. Both were run once. Groundhog status confirmed both done results. Markdown validation after the metadata edit passed.

The retained native record has twelve passing observations with expected and observed values equal, durations within bounds, and 29 listed LF-normalized source digests matching current files. Its timeout proof reports a live helper at the bound and an ended helper tree afterward. The snapshot scenario covers a release, a snapshot without a gate, refusal of a repeated snapshot, and a later ordinary build that runs the gate with the new title. Native scenarios were not rerun by the reviewer.

### Resolved validation set and sources for step 12 build-release-lifecycle (exchange 1) (round 1)

The request and current resolver require `ghog day --full=speed --whole-suite`, source `project`, with the bound whole-suite speed scope. The requestor reports exit 0, coverage 100, zero duration outliers and zero exclusions. The reviewer did not repeat that requestor-owned walk or measure coverage.

### Resolver drift and direction for step 12 build-release-lifecycle (exchange 1) (round 1)

No drift. `.review-validation` is absent, so the built-in project default applies and is completed with the bound whole-suite selector. No additional mandatory command was declared by this step or request.

### Repository state around validation for step 12 build-release-lifecycle (exchange 1) (round 1)

The final assessed index is `ceed67091c97ab0c5e79c99452aeda5637ce8d91`. Automated before/after comparison reports changes only to the exact Step 12 validation document and `<index>`, plus ignored reviewer logs. Manual review permits these attributable review metadata changes; no implementation, test, other tracked validation side effect or untracked side effect was introduced. The pre-existing unstaged protocol transcript remains outside the staged review subject.

The applicable umbrella digest remains `f83d5a00a1ee52a7e11775d47aeecfba5c731bb045933f5aefc78dac61855e7a`.

### Repair inventory for step 12 build-release-lifecycle (exchange 1) (round 1)

Repairs made:

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`: polishing-only review metadata. Added independent reviewer evidence in the exact Step 12 rows. The evidence launcher proved attribution, and only the reviewer metadata patch was staged.
  No substantive code or test repair was made. There was no literal `Human guidance:` block.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`
- `tests/unit/tools/release_workflow/git_write_simulation.py`
- `tests/unit/tools/release_workflow/lifecycle_native_checks.py`
- `tests/unit/tools/release_workflow/lifecycle_native_releases.py`
- `tests/unit/tools/release_workflow/lifecycle_native_scenarios.py`
- `tests/unit/tools/release_workflow/pre_support.py`
- `tests/unit/tools/release_workflow/snapshot_support.py`
- `tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py`
- `tests/unit/tools/release_workflow/test_inputs/test_inputs_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json`
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_retry_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_pre/test_lifecycle_pre_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_snapshot/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_snapshot/test_lifecycle_snapshot_failures_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_snapshot/test_lifecycle_snapshot_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_snapshot_inputs/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_snapshot_inputs/test_lifecycle_snapshot_inputs_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_trusted_context/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_trusted_context/test_lifecycle_trusted_context_tdd.py`
- `tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py`
- `tests/unit/tools/release_workflow/test_version_transition/test_version_replacement_tdd.py`
- `tools/release_workflow/cli.py`
- `tools/release_workflow/inputs.py`
- `tools/release_workflow/lifecycle/admission.py`
- `tools/release_workflow/lifecycle/committer.py`
- `tools/release_workflow/lifecycle/dirty.py`
- `tools/release_workflow/lifecycle/pre.py`
- `tools/release_workflow/lifecycle/preflight.py`
- `tools/release_workflow/lifecycle/preparation.py`
- `tools/release_workflow/lifecycle/snapshot.py`
- `tools/release_workflow/lifecycle/snapshot_inputs.py`
- `tools/release_workflow/lifecycle/trusted_context.py`
- `tools/release_workflow/lifecycle/words.py`
- `tools/release_workflow/tags.py`
- `tools/release_workflow/version_transition.py`

### Commit plan assessment for step 12 build-release-lifecycle (exchange 1) (round 1)

The independent checker returned state `valid`, ready `true`, with all 36 staged paths, seven ordered groups and no diagnostics. File membership, dependency order, scope and conventional subjects remain accurate. `a.commit` was left unchanged.

1. `feat(release): ask for one line or several lines` (2 paths).
2. `feat(release): replace the text with the version` (2 paths).
3. `refactor(release): share the checks of a release` (10 paths).
4. `feat(release): make the next snapshot` (15 paths).
5. `test(release): split the retry of a real release` (1 paths).
6. `test(release): record a native snapshot` (5 paths).
7. `docs(build-release-lifecycle): record step 12 validation` (1 paths).

### Findings and boundaries for step 12 build-release-lifecycle (exchange 1) (round 1)

Unresolved findings: None.

Boundary-crossing work: None.

### Writer instructions for step 12 build-release-lifecycle (exchange 1) (round 1)

Consume this advisory `commit-ready` answer through the requestor workflow. Retain the Step 12 validation metadata. Any commit choice and the continuation of the owning workflow remain with the requestor and human; this answer does not authorize a commit.

### Decision rationale for step 12 build-release-lifecycle (exchange 1) (round 1)

Recommend advisory `commit-ready`. All six readiness-floor results pass, the focused reviewer evidence is green, no static coverage gap or unresolved defect was found, and the round made only attributable review metadata edits.

### Final reviewer decision for step 12 build-release-lifecycle (exchange 1) (round 1)

Decision: commit-ready (advisory). The evidence floor is complete, but this recommendation does not authorize a commit; authority remains at the durable human gate.

<!-- review-entry-id: answer-step-12-round-1 -->

## Round 1 by human - Step 12 - human-confirmation

- Recorded: 2026-12-26T23:22:53+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 12
- Outcome: human-confirmation

Human choice: Commit
Outcome: continue-owning-workflow

<!-- review-entry-id: human-confirmation-round-1 -->

## Round 1 by requestor - Step 13

- Recorded: 2026-12-27T18:14:22+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Implementation step: 13
- Outcome: request

### Review identity for step 13 build-release-lifecycle (round 1)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
Implementation step: 13
Review round: 1

### Code review evidence for step 13 build-release-lifecycle (round 1)

request_index_tree: e3f2d619ac4c81f9f3ae0fb6d5a410129c6bf138
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): list the deletable engine files
group 1 path: tools/release_workflow/lifecycle/pending.py
group 1 path: tools/release_workflow/lifecycle/inventory.py
group 1 path: tests/unit/tools/release_workflow/test_lifecycle_pending/test_lifecycle_pending_tdd.py
group 2: feat(release): delete only the engine files shown
group 2 path: tools/release_workflow/lifecycle/cleanup.py
group 2 path: tests/unit/tools/release_workflow/cleanup_support.py
group 2 path: tests/unit/tools/release_workflow/test_lifecycle_inventory/__init__.py
group 2 path: tests/unit/tools/release_workflow/test_lifecycle_inventory/test_lifecycle_inventory_tdd.py
group 2 path: tests/unit/tools/release_workflow/test_lifecycle_cleanup/__init__.py
group 2 path: tests/unit/tools/release_workflow/test_lifecycle_cleanup/test_lifecycle_cleanup_deletion_tdd.py
group 2 path: tests/unit/tools/release_workflow/test_lifecycle_cleanup/test_lifecycle_cleanup_tdd.py
group 3: feat(release): offer the files a release left
group 3 path: tools/release_workflow/lifecycle/pre.py
group 3 path: tools/release_workflow/lifecycle/post.py
group 3 path: tests/unit/tools/release_workflow/post_support.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_pre/test_lifecycle_pre_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_offer_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_retry_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_tdd.py
group 4: feat(release): report the outcome of one attempt
group 4 path: tools/release_workflow/lifecycle/status.py
group 4 path: tools/release_workflow/cli.py
group 4 path: tests/unit/tools/release_workflow/test_lifecycle_status/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_lifecycle_status/test_lifecycle_status_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py
group 5: test(release): record the native checks again
group 5 path: tests/unit/tools/release_workflow/lifecycle_native_checks.py
group 5 path: tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json
group 5 path: tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py
group 6: test(release): read the lock with less work
group 6 path: tests/unit/tools/release_workflow/test_lifecycle_preparation/test_lifecycle_preparation_tdd.py
group 7: docs(build-release-lifecycle): record step 13 validation
group 7 path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: tests/unit/tools/release_workflow/cleanup_support.py
staged path: tests/unit/tools/release_workflow/lifecycle_native_checks.py
staged path: tests/unit/tools/release_workflow/post_support.py
staged path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_cleanup/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_cleanup/test_lifecycle_cleanup_deletion_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_cleanup/test_lifecycle_cleanup_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_inventory/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_inventory/test_lifecycle_inventory_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json
staged path: tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_pending/test_lifecycle_pending_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_offer_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_retry_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_pre/test_lifecycle_pre_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_preparation/test_lifecycle_preparation_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_status/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_status/test_lifecycle_status_tdd.py
staged path: tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py
staged path: tools/release_workflow/cli.py
staged path: tools/release_workflow/lifecycle/cleanup.py
staged path: tools/release_workflow/lifecycle/inventory.py
staged path: tools/release_workflow/lifecycle/pending.py
staged path: tools/release_workflow/lifecycle/post.py
staged path: tools/release_workflow/lifecycle/pre.py
staged path: tools/release_workflow/lifecycle/status.py
```

### Validation scope for step 13 build-release-lifecycle (round 1)

Validation scope: the whole suite.

### Requestor assessment for step 13 build-release-lifecycle (round 1)

Step 13 is fully implemented.

- **Tests and coverage**: `ghog day --full=speed --whole-suite` ended with exit 0:
  every test passes, coverage is 100, with 0 duration outliers and 0 exclusions.
- **Static checks**: `check.bat` passes: ty, pyright, ruff, radon, vulture, file
  size, Markdown and end of file.
- **Native record**: the twelve checks of milestone `step-12` passed on this host,
  and the committed record matches the staged sources.
- **Architecture**: one scan, one rule for what may be deleted, and one deletion that
  `cleanup` and `post` share.
- **Performance**: an ordinary build reads sizes only. A deletion lists the names of the
  artifact home once before each record, as the design asks.
- **Features**: outcomes and statuses of releases are unchanged. The new lines are on
  stderr.

### Implementation report for step 13 build-release-lifecycle (round 1)

- **`status.py`**: the JSON report for one invocation, or for the latest transaction,
  and the private tags of other runs on stderr.
- **`inventory.py`**: what can be deleted, in the order of its deletion, with size and
  SHA-256, and the counting line of an ordinary build.
- **`cleanup.py`**: the question of a console, the listings bound to handles, the ordered
  deletion, and the offer `post` makes.
- **`pre.py` and `post.py`**: the counting line, and the offer or the list by path after a
  validated release. `cli.py` ships both commands.
- **Native record**: recorded again at `step-12`, with three more modules bound.

Differences from the plan's text:

- `pending.py` changed and the plan did not list it: `listable` receives only the
  scan's result, so the scan now returns the handoffs of ordinary builds.
- `delete` is a method of `Cleaner`, which holds the artifact home and the boundaries.
- `test_lifecycle_post_offer_tdd.py` is a new file, so that the two files of `post` stay
  below the size limit.
- One preparation test of Step 9 went over the CPU limit once in a full run. It resolves
  the declarations once now, and every check stays.
- `listings.py` was not needed: `cleanup.py` stays below 550 lines.

Choices the design leaves open:

- A deletion that had to leave something ends with status 1.
- `--discard` without a live listing ends with status 1, like `--accept`. Both options
  together are refused with status 2.
- While a pending release keeps the lock, `cleanup` in a console lists without asking.
- An ordinary build prints no counting line when nothing can be deleted.
- A handoff whose first line names no build is never listed, only named.
- A finished transaction beside an unexplained file of its own id is not listed.

Points worth a close look:

- The checks just before each manifest and each record, and what stays after each stop.
- The handle goes into the registry before the listing record is removed, so a stop
  between the two leaves a listing nobody can accept.
- The build owner is ignored only for the transaction `post` just validated.
- `uncertain` against `found` when something unreadable is in the same root.

No exclusion was added or raised.

Writer notes: `.reviews/a.build-release-lifecycle.step13.journal.md` and
`.reviews/a.build-release-lifecycle.step13.handoff.md`.

### Change summary for step 13 build-release-lifecycle (round 1)

Groups of `a.commit`, in order:

1. `feat(release): list the deletable engine files`
2. `feat(release): delete only the engine files shown`
3. `feat(release): offer the files a release left`
4. `feat(release): report the outcome of one attempt`
5. `test(release): record the native checks again`
6. `test(release): read the lock with less work`
7. `docs(build-release-lifecycle): record step 13 validation`

Staged paths (28):

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`
- `tests/unit/tools/release_workflow/cleanup_support.py`
- `tests/unit/tools/release_workflow/lifecycle_native_checks.py`
- `tests/unit/tools/release_workflow/post_support.py`
- `tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_cleanup/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_cleanup/test_lifecycle_cleanup_deletion_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_cleanup/test_lifecycle_cleanup_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_inventory/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_inventory/test_lifecycle_inventory_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json`
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_pending/test_lifecycle_pending_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_offer_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_retry_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_pre/test_lifecycle_pre_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_preparation/test_lifecycle_preparation_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_status/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_status/test_lifecycle_status_tdd.py`
- `tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py`
- `tools/release_workflow/cli.py`
- `tools/release_workflow/lifecycle/cleanup.py`
- `tools/release_workflow/lifecycle/inventory.py`
- `tools/release_workflow/lifecycle/pending.py`
- `tools/release_workflow/lifecycle/post.py`
- `tools/release_workflow/lifecycle/pre.py`
- `tools/release_workflow/lifecycle/status.py`

### Writer response for step 13 build-release-lifecycle (round 1)

Writer response:

This is the first round: there is no earlier feedback and no disagreement.

### Reviewer focus for step 13 build-release-lifecycle (round 1)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-13-round-1 -->

## Round 1 by reviewer - Step 13

- Recorded: 2026-12-27T18:20:00+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 13
- Outcome: answer

### Assessed index identity for step 13 build-release-lifecycle (exchange 1) (round 1)

Baseline index tree: e3f2d619ac4c81f9f3ae0fb6d5a410129c6bf138

Assessed index tree: 615e0b9ca715448900741df4c77459e8d00ec10b

### Implementation check for step 13 build-release-lifecycle (exchange 1) (round 1)

Result:

No. Step 13 has NOT been fully implemented.

The status report, invocation matching, protected inventory, single-use listing handles, normal deletion order, console consent, and ordinary-build count are implemented. The final ownership proof is incomplete: a cached other-owner evidence path can be replaced during deletion and omitted from the fresh check before the affected transaction's record is removed. That violates the requirement to keep the record while evidence still needs it.

The architecture otherwise separates scanning, selection and deletion and shares one cleaner between the command and `post`. Static review found a missing behavioral regression for this cache invalidation case. Existing line coverage and green tests do not establish that guarantee. Performance optimizations must retain the required current ownership proof.

Readiness floor: exact identity passes; completeness fails on the ownership finding; executed reviewer checks pass but the behavioral coverage gap remains; staged attribution passes; one unresolved finding remains; `a.commit` is mechanically valid but its completion claim must await the fix.

Validation plan effects:

Updated only the exact Step 13 rows of `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`: changed the implementation conclusion to No, recorded missing ownership work and its regression, qualified architecture and feature integrity, and added reviewer evidence. No other step or umbrella row was changed.

### Pre-repair mandatory checks and coverage for step 13 build-release-lifecycle (exchange 1) (round 1)

The initial index `e3f2d619ac4c81f9f3ae0fb6d5a410129c6bf138` exactly matched the request-time tree. Baseline validation-state and the validation document's pre-edit blob were retained before metadata edits.

The bound `ghog affected --no-cov --scope-file=.reviews/a.review-scope.code.v0.14.0.build-release-lifecycle.json` completed fresh with exit 0 at 2026-12-27 18:16:06+01:00; `ghog check` completed fresh with exit 0 at 18:17:52+01:00. Each ran once, with groundhog status confirming completion. Markdown validation after the metadata edits passed.

The retained native record has twelve passing observations at milestone `step-12`, matching expected and observed values, bounded durations, and 32 listed LF-normalized source digests matching current files. The recorder timeout proof passed. The ownership-cache finding is a static trace through the new deletion code; no additional reproduction or native scenario was run by the reviewer.

### Resolved validation set and sources for step 13 build-release-lifecycle (exchange 1) (round 1)

The request and current resolver require `ghog day --full=speed --whole-suite`, source `project`, with the bound whole-suite speed scope. The requestor reports exit 0, coverage 100, zero duration outliers and zero exclusions. The reviewer did not repeat that requestor-owned walk or measure coverage.

### Resolver drift and direction for step 13 build-release-lifecycle (exchange 1) (round 1)

No drift. `.review-validation` is absent, so the built-in project default applies and is completed with the bound whole-suite selector. No additional mandatory command was declared by this step or request.

### Repository state around validation for step 13 build-release-lifecycle (exchange 1) (round 1)

The final assessed index is `615e0b9ca715448900741df4c77459e8d00ec10b`. Automated before/after comparison reports changes only to the exact Step 13 validation document and `<index>`, plus ignored reviewer logs. Manual review permits these attributable review metadata changes; no implementation, test, other tracked validation side effect or untracked side effect was introduced. The pre-existing unstaged protocol transcript remains outside the staged review subject.

The applicable umbrella digest remains `f83d5a00a1ee52a7e11775d47aeecfba5c731bb045933f5aefc78dac61855e7a`.

### Repair inventory for step 13 build-release-lifecycle (exchange 1) (round 1)

Repairs made:

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`: polishing-only review metadata. Recorded the No assessment, missing ownership work and regression, and independent reviewer evidence. Attribution was proved by the evidence launcher, and only that metadata patch was staged.
  No substantive code or test repair was made. There was no literal `Human guidance:` block.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`
- `tests/unit/tools/release_workflow/cleanup_support.py`
- `tests/unit/tools/release_workflow/lifecycle_native_checks.py`
- `tests/unit/tools/release_workflow/post_support.py`
- `tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_cleanup/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_cleanup/test_lifecycle_cleanup_deletion_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_cleanup/test_lifecycle_cleanup_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_inventory/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_inventory/test_lifecycle_inventory_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json`
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_pending/test_lifecycle_pending_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_offer_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_retry_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_pre/test_lifecycle_pre_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_preparation/test_lifecycle_preparation_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_status/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_status/test_lifecycle_status_tdd.py`
- `tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py`
- `tools/release_workflow/cli.py`
- `tools/release_workflow/lifecycle/cleanup.py`
- `tools/release_workflow/lifecycle/inventory.py`
- `tools/release_workflow/lifecycle/pending.py`
- `tools/release_workflow/lifecycle/post.py`
- `tools/release_workflow/lifecycle/pre.py`
- `tools/release_workflow/lifecycle/status.py`

### Commit plan assessment for step 13 build-release-lifecycle (exchange 1) (round 1)

The independent checker returned state `valid`, ready `true`, with all 28 staged paths, seven ordered groups and no diagnostics. Membership, ordering and conventional subjects describe the staged topics. `a.commit` was left unchanged. Its Group 7 body says Step 13 is complete; that claim must be reconciled after the blocking ownership finding is fixed and reviewed.

1. `feat(release): list the deletable engine files` (3 paths).
2. `feat(release): delete only the engine files shown` (7 paths).
3. `feat(release): offer the files a release left` (7 paths).
4. `feat(release): report the outcome of one attempt` (6 paths).
5. `test(release): record the native checks again` (3 paths).
6. `test(release): read the lock with less work` (1 paths).
7. `docs(build-release-lifecycle): record step 13 validation` (1 paths).

### Findings and boundaries for step 13 build-release-lifecycle (exchange 1) (round 1)

Unresolved findings:

- [P2] Revalidate cached evidence ownership before deleting the record (`tools/release_workflow/lifecycle/cleanup.py:360`). `delete` captures a path-to-owner map once, then `_unclaimed` excludes every path cached under another transaction without checking its current directory or manifest. For example, the accepted listing contains A only (as in `post`'s own offer), while the initial scan also knows an evidence directory owned by B. After that scan but before A's final record check, an outside writer replaces that directory at the same path with valid evidence owned by A. The final top-level listing still excludes it using cached B ownership, so A's unchanged record is deleted even though evidence now names A. The evidence is then orphaned and `pending.scan` blocks later writers. This occurs before the specified final check, not in the acknowledged race after that check. Reuse an owner only after proving the current directory and manifest unchanged, or reread/fail closed. Add a regression replacing a known other-owner path during A's deletion and assert that A's record and the replacement evidence remain.

Boundary-crossing work: None.

### Writer instructions for step 13 build-release-lifecycle (exchange 1) (round 1)

Fix the final ownership check within Step 13 and add the regression described in the finding. Preserve ownership proof when a previously known evidence path is replaced or its manifest changes before record deletion. Keep the affected record and replacement evidence, with the stop reported; retain the normal ordered deletion and other-transaction continuation behavior. Reassess the Step 13 validation rows and completion language, run the requestor-owned required validation green, refresh native evidence if its bound sources change, then publish the next review round. No commit is authorized.

### Decision rationale for step 13 build-release-lifecycle (exchange 1) (round 1)

Return `changes-requested`. The existing reviewer checks pass, but the final cleanup ownership guarantee is not complete and its regression is absent. One unresolved P2 finding blocks readiness.

### Final reviewer decision for step 13 build-release-lifecycle (exchange 1) (round 1)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-13-round-1 -->

## Round 2 by requestor - Step 13

- Recorded: 2026-12-27T18:28:13+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 13
- Outcome: request

### Review identity for step 13 build-release-lifecycle (round 2)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
Implementation step: 13
Review round: 2

### Code review evidence for step 13 build-release-lifecycle (round 2)

request_index_tree: dfab7e7b75714c897186d4ccdb61358e10a7b3f5
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): list the deletable engine files
group 1 path: tools/release_workflow/lifecycle/pending.py
group 1 path: tools/release_workflow/lifecycle/inventory.py
group 1 path: tests/unit/tools/release_workflow/test_lifecycle_pending/test_lifecycle_pending_tdd.py
group 2: feat(release): delete only the engine files shown
group 2 path: tools/release_workflow/lifecycle/cleanup.py
group 2 path: tests/unit/tools/release_workflow/cleanup_support.py
group 2 path: tests/unit/tools/release_workflow/test_lifecycle_inventory/__init__.py
group 2 path: tests/unit/tools/release_workflow/test_lifecycle_inventory/test_lifecycle_inventory_tdd.py
group 2 path: tests/unit/tools/release_workflow/test_lifecycle_cleanup/__init__.py
group 2 path: tests/unit/tools/release_workflow/test_lifecycle_cleanup/test_lifecycle_cleanup_deletion_tdd.py
group 2 path: tests/unit/tools/release_workflow/test_lifecycle_cleanup/test_lifecycle_cleanup_tdd.py
group 3: feat(release): offer the files a release left
group 3 path: tools/release_workflow/lifecycle/pre.py
group 3 path: tools/release_workflow/lifecycle/post.py
group 3 path: tests/unit/tools/release_workflow/post_support.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_pre/test_lifecycle_pre_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_offer_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_retry_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_tdd.py
group 4: feat(release): report the outcome of one attempt
group 4 path: tools/release_workflow/lifecycle/status.py
group 4 path: tools/release_workflow/cli.py
group 4 path: tests/unit/tools/release_workflow/test_lifecycle_status/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_lifecycle_status/test_lifecycle_status_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py
group 5: test(release): record the native checks again
group 5 path: tests/unit/tools/release_workflow/lifecycle_native_checks.py
group 5 path: tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json
group 5 path: tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py
group 6: test(release): read the lock with less work
group 6 path: tests/unit/tools/release_workflow/test_lifecycle_preparation/test_lifecycle_preparation_tdd.py
group 7: docs(build-release-lifecycle): record step 13 validation
group 7 path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: tests/unit/tools/release_workflow/cleanup_support.py
staged path: tests/unit/tools/release_workflow/lifecycle_native_checks.py
staged path: tests/unit/tools/release_workflow/post_support.py
staged path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_cleanup/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_cleanup/test_lifecycle_cleanup_deletion_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_cleanup/test_lifecycle_cleanup_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_inventory/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_inventory/test_lifecycle_inventory_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json
staged path: tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_pending/test_lifecycle_pending_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_offer_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_retry_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_pre/test_lifecycle_pre_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_preparation/test_lifecycle_preparation_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_status/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_status/test_lifecycle_status_tdd.py
staged path: tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py
staged path: tools/release_workflow/cli.py
staged path: tools/release_workflow/lifecycle/cleanup.py
staged path: tools/release_workflow/lifecycle/inventory.py
staged path: tools/release_workflow/lifecycle/pending.py
staged path: tools/release_workflow/lifecycle/post.py
staged path: tools/release_workflow/lifecycle/pre.py
staged path: tools/release_workflow/lifecycle/status.py
```

### Validation scope for step 13 build-release-lifecycle (round 2)

Validation scope: the whole suite.

### Requestor assessment for step 13 build-release-lifecycle (round 2)

Step 13 is fully implemented.

- **Tests and coverage**: `ghog day --full=speed --whole-suite` ended with exit 0:
  every test passes, coverage is 100, with 0 duration outliers and 0 exclusions.
- **Static checks**: `check.bat` passes: ty, pyright, ruff, radon, vulture, file
  size, Markdown and end of file.
- **Native record**: the twelve checks of milestone `step-12` passed on this host,
  and the committed record matches the staged sources.
- **Architecture**: one scan, one rule for what may be deleted, and one deletion that
  `cleanup` and `post` share.
- **Performance**: an ordinary build reads sizes only. An accepted deletion reads the
  evidence manifests still present once before each record, as the design asks.
- **Features**: outcomes and statuses of releases are unchanged. The new lines are on
  stderr.

### Implementation report for step 13 build-release-lifecycle (round 2)

- **`status.py`**: the JSON report for one invocation, or for the latest transaction,
  and the private tags of other runs on stderr.
- **`inventory.py`**: what can be deleted, in the order of its deletion, with size and
  SHA-256, and the counting line of an ordinary build.
- **`cleanup.py`**: the question of a console, the listings bound to handles, the ordered
  deletion, and the offer `post` makes.
- **`pre.py` and `post.py`**: the counting line, and the offer or the list by path after a
  validated release. `cli.py` ships both commands.
- **Native record**: recorded again at `step-12`, with three more modules bound.

Differences from the plan's text:

- `pending.py` changed and the plan did not list it: `listable` receives only the
  scan's result, so the scan now returns the handoffs of ordinary builds.
- `delete` is a method of `Cleaner`, which holds the artifact home and the boundaries.
- `test_lifecycle_post_offer_tdd.py` is a new file, so that the two files of `post` stay
  below the size limit.
- One preparation test of Step 9 went over the CPU limit once in a full run. It resolves
  the declarations once now, and every check stays.
- `listings.py` was not needed: `cleanup.py` stays below 550 lines.

Choices the design leaves open:

- A deletion that had to leave something ends with status 1.
- `--discard` without a live listing ends with status 1, like `--accept`. Both options
  together are refused with status 2.
- While a pending release keeps the lock, `cleanup` in a console lists without asking.
- An ordinary build prints no counting line when nothing can be deleted.
- A handoff whose first line names no build is never listed, only named.
- A finished transaction beside an unexplained file of its own id is not listed.

Changed since round 1:

- `Cleaner._unclaimed` reads every evidence manifest as it is now. The map of owners is gone.
- A manifest that became unreadable since the scan keeps the record.
- Four tests are new, and the native record was made again.

Points worth a close look:

- The checks just before each manifest and each record, and what stays after each stop.
- What the last check costs: the transactions deleted times the manifests still present.
- The handle goes into the registry before the listing record is removed, so a stop
  between the two leaves a listing nobody can accept.
- The build owner is ignored only for the transaction `post` just validated.
- `uncertain` against `found` when something unreadable is in the same root.

No exclusion was added or raised.

Writer notes: `.reviews/a.build-release-lifecycle.step13.journal.md` and
`.reviews/a.build-release-lifecycle.step13.handoff.md`.

### Change summary for step 13 build-release-lifecycle (round 2)

Groups of `a.commit`, in order:

1. `feat(release): list the deletable engine files`
2. `feat(release): delete only the engine files shown`
3. `feat(release): offer the files a release left`
4. `feat(release): report the outcome of one attempt`
5. `test(release): record the native checks again`
6. `test(release): read the lock with less work`
7. `docs(build-release-lifecycle): record step 13 validation`

Staged paths (28):

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`
- `tests/unit/tools/release_workflow/cleanup_support.py`
- `tests/unit/tools/release_workflow/lifecycle_native_checks.py`
- `tests/unit/tools/release_workflow/post_support.py`
- `tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_cleanup/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_cleanup/test_lifecycle_cleanup_deletion_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_cleanup/test_lifecycle_cleanup_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_inventory/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_inventory/test_lifecycle_inventory_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json`
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_pending/test_lifecycle_pending_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_offer_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_retry_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_pre/test_lifecycle_pre_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_preparation/test_lifecycle_preparation_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_status/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_status/test_lifecycle_status_tdd.py`
- `tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py`
- `tools/release_workflow/cli.py`
- `tools/release_workflow/lifecycle/cleanup.py`
- `tools/release_workflow/lifecycle/inventory.py`
- `tools/release_workflow/lifecycle/pending.py`
- `tools/release_workflow/lifecycle/post.py`
- `tools/release_workflow/lifecycle/pre.py`
- `tools/release_workflow/lifecycle/status.py`

### Writer response for step 13 build-release-lifecycle (round 2)

Writer response:

The finding is right, and it is fixed.

- **Cause**: the scan's owners were kept to avoid reading the manifests of other
  transactions again. A replaced directory made that memory wrong.
- **Fix**: `_unclaimed` reads every evidence manifest at the top of the home just before a
  record goes. The map of owners is removed, not refined: file times and sizes would
  prove less than the content.
- **Unreadable manifests**: one that became unreadable since the scan may name the
  transaction, so the record stays. One the scan could not read either is pending
  already, and does not stop a finished transaction. A directory without a manifest
  names nobody.
- **Tests**: a known directory of another owner replaced under the same name, with only the
  first transaction accepted; a manifest rewritten in place; a manifest that became
  unreadable. All three fail on the code of round 1. A fourth shows that a directory left
  without a manifest does not stop the next transaction.
- **Validation plan**: the Step 13 rows say so, and the missing work section is removed since
  the work is done.
- **Cost**: the check is the transactions deleted times the manifests still present. The
  design asks for this check before each record, so the plan states the cost.

### Reviewer focus for step 13 build-release-lifecycle (round 2)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-13-round-2 -->

## Round 2 by reviewer - Step 13

- Recorded: 2026-12-27T18:32:40+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 13
- Outcome: answer

### Assessed index identity for step 13 build-release-lifecycle (exchange 1) (round 2)

Baseline index tree: dfab7e7b75714c897186d4ccdb61358e10a7b3f5

Assessed index tree: f2dd64cca77db72c6810e8b7addbd02e71fc405a

### Implementation check for step 13 build-release-lifecycle (exchange 1) (round 2)

Result:

Yes. Step 13 has been fully implemented.

The round 1 P2 finding is resolved. `Cleaner._unclaimed` now reads the current evidence manifests before each record deletion; the cached path-to-owner map is gone. A directory replaced at the same name or an in-place manifest owner change is therefore seen, and the affected record stays. Newly unreadable ownership also stops deletion. The new regressions exercise those cases with an A-only accepted listing as well as a normal listing, and preserve the behavior of already unexplained residue.

The original assessment of status matching, inventory protection, single-use listing handles, consent and ordered deletion remains applicable. Status preserves a unique readable invocation match beside unrelated unreadable work, while reporting root pending state separately. The inventory excludes pending work and live or unknown build owners, except the transaction `post` has just completed. Ownership files are checked last, directories are removed nonrecursively, and discrepancies stop one transaction while others continue.

Architecture and feature-integrity review found no remaining blocker. Before each record, the required current ownership proof now costs a top-level listing and rereading remaining manifests; the validation rows disclose the product of transactions and remaining manifests. Ordinary builds continue to use size-only counting after their scan. Static coverage review found no remaining gap in the new production symbols or the carried ownership case. The requestor-owned coverage walk was not repeated.

Readiness floor: exact identity passes; completeness passes; reviewer validation and static coverage assessment pass; staged attribution passes; no unresolved finding remains; `a.commit` passes mechanical and semantic assessment.

Validation plan effects:

Updated only the exact Step 13 validation rows with independent round 2 evidence and a wording clarification: one readable invocation match remains `found` beside unrelated unreadable work. The exact Yes conclusion remains. No other step or umbrella row was changed.

### Pre-repair mandatory checks and coverage for step 13 build-release-lifecycle (exchange 1) (round 2)

The initial index `dfab7e7b75714c897186d4ccdb61358e10a7b3f5` exactly matched the replacement request-time tree. Baseline validation-state and the validation document's pre-edit blob were retained before metadata edits.

The bound `ghog affected --no-cov --scope-file=.reviews/a.review-scope.code.v0.14.0.build-release-lifecycle.json` completed fresh with exit 0 at 2026-12-27 18:29:30+01:00; `ghog check` completed fresh with exit 0 at 18:31:11+01:00. Each ran once this round, and groundhog status confirmed both results. Markdown validation after the metadata edits passed.

The refreshed native record has twelve passing observations at milestone `step-12`, matching expected and observed values, bounded durations, and 32 listed LF-normalized source digests matching current files. Its recorder timeout proof passed. The native scenarios and full coverage walk were not rerun by the reviewer.

### Resolved validation set and sources for step 13 build-release-lifecycle (exchange 1) (round 2)

The request and current resolver require `ghog day --full=speed --whole-suite`, source `project`, with the bound whole-suite speed scope. The requestor reports exit 0, coverage 100, zero duration outliers and zero exclusions. The reviewer did not repeat that requestor-owned walk or measure coverage.

### Resolver drift and direction for step 13 build-release-lifecycle (exchange 1) (round 2)

No drift. `.review-validation` is absent, so the built-in project default applies and is completed with the bound whole-suite selector. No additional mandatory command was declared by this step or request.

### Repository state around validation for step 13 build-release-lifecycle (exchange 1) (round 2)

The final assessed index is `f2dd64cca77db72c6810e8b7addbd02e71fc405a`. Automated before/after comparison reports changes only to the exact Step 13 validation document and `<index>`, plus ignored reviewer logs. Manual review permits these attributable review metadata changes; no implementation, test, other tracked validation side effect or untracked side effect was introduced. The pre-existing unstaged protocol transcript remains outside the staged review subject.

The applicable umbrella digest remains `f83d5a00a1ee52a7e11775d47aeecfba5c731bb045933f5aefc78dac61855e7a`.

### Repair inventory for step 13 build-release-lifecycle (exchange 1) (round 2)

Repairs made:

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`: polishing-only review metadata. Recorded independent round 2 evidence and clarified the status-match wording. The evidence launcher proved attribution, and only the reviewer metadata patch was staged.
  No substantive code or test repair was made by the reviewer. The ownership fix and regressions arrived in the requestor's staged tree. There was no literal `Human guidance:` block.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`
- `tests/unit/tools/release_workflow/cleanup_support.py`
- `tests/unit/tools/release_workflow/lifecycle_native_checks.py`
- `tests/unit/tools/release_workflow/post_support.py`
- `tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_cleanup/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_cleanup/test_lifecycle_cleanup_deletion_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_cleanup/test_lifecycle_cleanup_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_inventory/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_inventory/test_lifecycle_inventory_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json`
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_pending/test_lifecycle_pending_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_offer_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_retry_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_post/test_lifecycle_post_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_pre/test_lifecycle_pre_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_preparation/test_lifecycle_preparation_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_status/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_status/test_lifecycle_status_tdd.py`
- `tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py`
- `tools/release_workflow/cli.py`
- `tools/release_workflow/lifecycle/cleanup.py`
- `tools/release_workflow/lifecycle/inventory.py`
- `tools/release_workflow/lifecycle/pending.py`
- `tools/release_workflow/lifecycle/post.py`
- `tools/release_workflow/lifecycle/pre.py`
- `tools/release_workflow/lifecycle/status.py`

### Commit plan assessment for step 13 build-release-lifecycle (exchange 1) (round 2)

The independent checker returned state `valid`, ready `true`, with all 28 staged paths, seven ordered groups and no diagnostics. Membership, ordering, scope and conventional subjects describe the staged topics. With the ownership finding resolved, the Group 7 completion claim is supported. `a.commit` was left unchanged.

1. `feat(release): list the deletable engine files` (3 paths).
2. `feat(release): delete only the engine files shown` (7 paths).
3. `feat(release): offer the files a release left` (7 paths).
4. `feat(release): report the outcome of one attempt` (6 paths).
5. `test(release): record the native checks again` (3 paths).
6. `test(release): read the lock with less work` (1 paths).
7. `docs(build-release-lifecycle): record step 13 validation` (1 paths).

### Findings and boundaries for step 13 build-release-lifecycle (exchange 1) (round 2)

Unresolved findings: None.

Boundary-crossing work: None.

### Writer instructions for step 13 build-release-lifecycle (exchange 1) (round 2)

Consume this advisory `commit-ready` answer through the requestor workflow. Retain the Step 13 validation metadata. Any commit choice and the continuation of the owning workflow remain with the requestor and human; this answer does not authorize a commit.

### Decision rationale for step 13 build-release-lifecycle (exchange 1) (round 2)

Recommend advisory `commit-ready`. The carried P2 finding is resolved by the staged fix and regressions, both reviewer checks are green, all six readiness-floor results pass, and the round made only attributable review metadata edits.

### Final reviewer decision for step 13 build-release-lifecycle (exchange 1) (round 2)

Decision: commit-ready (advisory). The evidence floor is complete, but this recommendation does not authorize a commit; authority remains at the durable human gate.

<!-- review-entry-id: answer-step-13-round-2 -->

## Round 2 by human - Step 13 - human-confirmation

- Recorded: 2026-12-27T19:07:20+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 13
- Outcome: human-confirmation

Human choice: Commit
Outcome: continue-owning-workflow

<!-- review-entry-id: human-confirmation-round-2 -->

## Round 1 by requestor - Step 14

- Recorded: 2026-12-27T20:27:22+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Implementation step: 14
- Outcome: request

### Review identity for step 14 build-release-lifecycle (round 1)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
Implementation step: 14
Review round: 1

### Code review evidence for step 14 build-release-lifecycle (round 1)

request_index_tree: 13d091a20cb032a48bd529c4da08662c681ef1c2
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): find the project of an aliased build
group 1 path: tools/release_workflow/lifecycle/build_route.py
group 1 path: tools/release_workflow/cli.py
group 1 path: tests/unit/tools/release_workflow/test_lifecycle_build_route/__init__.py
group 1 path: tests/unit/tools/release_workflow/test_lifecycle_build_route/test_lifecycle_build_route_tdd.py
group 1 path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
group 1 path: tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py
group 2: feat(release): run the project build from an alias
group 2 path: bin/release_alias.bat
group 2 path: bin/release.doskey
group 2 path: tests/unit/tools/release_workflow/test_launchers/test_release_alias_build_tdd.py
group 3: test(release): prove each acceptance row
group 3 path: tests/unit/tools/release_workflow/lifecycle_acceptance_support.py
group 3 path: tests/unit/tools/release_workflow/preflight_support.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_acceptance/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_acceptance/acceptance_rows.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_acceptance_matrix_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_cleanup_acceptance_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_concurrency_acceptance_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_preflight_acceptance_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_preflight_fetch_acceptance_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_recovery_acceptance_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_recovery_commands_acceptance_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_recovery_orphans_acceptance_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_release_acceptance_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_snapshot_acceptance_tdd.py
group 4: test(release): run the last native checks
group 4 path: tests/unit/tools/release_workflow/lifecycle_native_aliases.py
group 4 path: tests/unit/tools/release_workflow/lifecycle_native_checks.py
group 4 path: tests/unit/tools/release_workflow/lifecycle_native_console.py
group 4 path: tests/unit/tools/release_workflow/lifecycle_native_releases.py
group 4 path: tests/unit/tools/release_workflow/lifecycle_native_repositories.py
group 4 path: tests/unit/tools/release_workflow/lifecycle_native_scenarios.py
group 4 path: tests/unit/tools/release_workflow/lifecycle_native_signing.py
group 4 path: tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json
group 4 path: tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py
group 5: docs(wiki): describe the build release lifecycle
group 5 path: wiki/README.md
group 5 path: wiki/reference/build-release-lifecycle.md
group 5 path: wiki/reference/aliases-and-launchers.md
group 5 path: wiki/reference/automation-and-direct-invocation.md
group 5 path: wiki/reference/version-sources.md
group 6: docs(build-release-lifecycle): record step 14 validation
group 6 path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
group 6 path: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
staged path: bin/release.doskey
staged path: bin/release_alias.bat
staged path: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
staged path: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md
staged path: tests/unit/tools/release_workflow/lifecycle_acceptance_support.py
staged path: tests/unit/tools/release_workflow/lifecycle_native_aliases.py
staged path: tests/unit/tools/release_workflow/lifecycle_native_checks.py
staged path: tests/unit/tools/release_workflow/lifecycle_native_console.py
staged path: tests/unit/tools/release_workflow/lifecycle_native_releases.py
staged path: tests/unit/tools/release_workflow/lifecycle_native_repositories.py
staged path: tests/unit/tools/release_workflow/lifecycle_native_scenarios.py
staged path: tests/unit/tools/release_workflow/lifecycle_native_signing.py
staged path: tests/unit/tools/release_workflow/preflight_support.py
staged path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
staged path: tests/unit/tools/release_workflow/test_launchers/test_release_alias_build_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_acceptance/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_acceptance/acceptance_rows.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_acceptance_matrix_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_cleanup_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_concurrency_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_preflight_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_preflight_fetch_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_recovery_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_recovery_commands_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_recovery_orphans_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_release_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_snapshot_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_build_route/__init__.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_build_route/test_lifecycle_build_route_tdd.py
staged path: tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json
staged path: tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py
staged path: tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py
staged path: tools/release_workflow/cli.py
staged path: tools/release_workflow/lifecycle/build_route.py
staged path: wiki/README.md
staged path: wiki/reference/aliases-and-launchers.md
staged path: wiki/reference/automation-and-direct-invocation.md
staged path: wiki/reference/build-release-lifecycle.md
staged path: wiki/reference/version-sources.md
```

### Validation scope for step 14 build-release-lifecycle (round 1)

Validation scope: the whole suite.

### Requestor assessment for step 14 build-release-lifecycle (round 1)

Step 14 is fully implemented, and with it the whole plan.

- **Tests and coverage**: `ghog day --full=speed --whole-suite` ended with exit 0:
  every test passes, coverage is 100, with 0 duration outliers and 0 exclusions.
- **Static checks**: `check.bat` passes: ty, pyright, ruff, radon, vulture, file
  size, Markdown and end of file.
- **Native record**: the twenty-one checks of milestone `final` passed on this host,
  and the committed record matches the staged sources.
- **Acceptance table**: each row of the design names a passing test or a recorded check,
  and a test refuses a row with neither.
- **Architecture**: the engine validates the project, the launcher runs the build.
- **Performance**: no loop or sort was added to production code.
- **Features**: no lifecycle command changed. llm-shared's own `build.bat` is unchanged.
- **Umbrella**: the row of `build-release-lifecycle` is completed, since this check turned
  the document status to `Yes, it is implemented.`

### Implementation report for step 14 build-release-lifecycle (round 1)

- **`build_route.py` and `cli.py`**: the `build` operation, which prints the root of the
  caller's worktree. `Handler.entries` keeps it to the alias launcher.
- **`release_alias.bat`**: the route after `build`, which checks the words, reads one root and
  starts the project's `build.bat`.
- **`release.doskey`**: the seven aliases.
- **Acceptance package**: each engine row of the design through `cli.main`, and a test that
  compares the cited rows with the design's table.
- **Native checks**: nine new ones, and the whole record made again at `final`.
- **Wiki**: the new reference page, and four pages that point to it.

Differences from the plan's text:

- `lifecycle_native_aliases.py` and `lifecycle_native_repositories.py` are two more native
  modules, so that each one stays short.
- `lifecycle_acceptance_support.py`, `acceptance_rows.py` and the matrix test were not
  listed. They serve the acceptance files.
- The preflight and recovery acceptance files are split by subject, below 550 lines each.
- `lifecycle_native_releases.py`, `preflight_support.py` and `test_cli_tdd.py` changed, and
  the plan did not list them.

Choices the design leaves open:

- The launcher starts `build.bat` without `call`, which would double a caret of the path. The
  build therefore ends the launcher with its own status.
- `build` asked through another launcher is refused with status 2, naming `build.bat`.
- Most acceptance tests start from a declared pending release, not from a real preparation.
  The preparation itself has its own acceptance tests.

Known limit, stated in the reference page: a processor started with `cmd /q` never echoes,
so the argument check of `build.bat` refuses every call made from it, with status 2.

Points worth a close look:

- The part of `release_alias.bat` that reads the root, and what it clears before the build.
- The mapping between the rows of the design and the tests that cite them.
- The interruption check: Ctrl+C, the batch question, then `crel` in the same prompt.
- What the wiki asks a person to do by hand, against sections "The recover command" and
  "Engine files in the artifact home" of the design.

No exclusion was added or raised.

Writer notes: `.reviews/a.build-release-lifecycle.step14.journal.md` and
`.reviews/a.build-release-lifecycle.step14.handoff.md`.

### Change summary for step 14 build-release-lifecycle (round 1)

Groups of `a.commit`, in order:

1. `feat(release): find the project of an aliased build`
2. `feat(release): run the project build from an alias`
3. `test(release): prove each acceptance row`
4. `test(release): run the last native checks`
5. `docs(wiki): describe the build release lifecycle`
6. `docs(build-release-lifecycle): record step 14 validation`

Staged paths (39):

- `bin/release.doskey`
- `bin/release_alias.bat`
- `docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md`
- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`
- `tests/unit/tools/release_workflow/lifecycle_acceptance_support.py`
- `tests/unit/tools/release_workflow/lifecycle_native_aliases.py`
- `tests/unit/tools/release_workflow/lifecycle_native_checks.py`
- `tests/unit/tools/release_workflow/lifecycle_native_console.py`
- `tests/unit/tools/release_workflow/lifecycle_native_releases.py`
- `tests/unit/tools/release_workflow/lifecycle_native_repositories.py`
- `tests/unit/tools/release_workflow/lifecycle_native_scenarios.py`
- `tests/unit/tools/release_workflow/lifecycle_native_signing.py`
- `tests/unit/tools/release_workflow/preflight_support.py`
- `tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py`
- `tests/unit/tools/release_workflow/test_launchers/test_release_alias_build_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_acceptance/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_acceptance/acceptance_rows.py`
- `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_acceptance_matrix_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_cleanup_acceptance_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_concurrency_acceptance_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_preflight_acceptance_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_preflight_fetch_acceptance_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_recovery_acceptance_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_recovery_commands_acceptance_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_recovery_orphans_acceptance_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_release_acceptance_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_snapshot_acceptance_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_build_route/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_build_route/test_lifecycle_build_route_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json`
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py`
- `tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py`
- `tools/release_workflow/cli.py`
- `tools/release_workflow/lifecycle/build_route.py`
- `wiki/README.md`
- `wiki/reference/aliases-and-launchers.md`
- `wiki/reference/automation-and-direct-invocation.md`
- `wiki/reference/build-release-lifecycle.md`
- `wiki/reference/version-sources.md`

### Writer response for step 14 build-release-lifecycle (round 1)

Writer response:

This is the first round: there is no earlier feedback and no disagreement.

### Reviewer focus for step 14 build-release-lifecycle (round 1)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-14-round-1 -->

## Round 1 by reviewer - Step 14

- Recorded: 2026-12-27T20:32:51+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 14
- Outcome: answer

### Assessed index identity for step 14 build-release-lifecycle (exchange 1) (round 1)

Baseline index tree: 13d091a20cb032a48bd529c4da08662c681ef1c2

Assessed index tree: f1e0602f894487c013bed7476beb9af60930ff69

### Implementation check for step 14 build-release-lifecycle (exchange 1) (round 1)

Result:

Yes. Step 14 has been fully implemented.

The seven alias definitions match the design and add neither `uv` nor `uvr`. The alias-only `build` handler validates the worktree selected from the current directory and returns its root as data. Other entry kinds refuse the handler. The batch adapter checks build arguments before repeating them, uses a fresh root-output file, requires exactly one physical root line naming a build file, clears its boundary variables, and starts the project's build with its own status. Non-build operations retain the existing route.

The acceptance package drives production command handlers through `cli.main` with injected boundaries, and its matrix relates the design's acceptance rows to engine tests or named recorded native checks. Inspection of the dispatcher support and representative release, cleanup and concurrency assertions agrees with that mapping. The final native catalog adds root-channel and typed-alias checks, missing tooling, metacharacter titles, hooks, linked worktrees, tooling fetch, console interruption and signing. The interruption scenario recovers in the same prompt and compares baseline state; signing uses temporary homes and verifies successful commit signatures.

The reference pages document the consuming build contract, statuses, last-failed gate, recovery and manual reconciliation/archive, cleanup handles and private tag removal. Wiki category order remains explanation, tutorials, how-to guides, reference. The documented `cmd /q` refusal is a fail-closed limit of the argument channel. llm-shared's own build and alias loading remain outside this cutover as the plan requires.

Architecture, performance, static coverage and feature-integrity review found no blocking issue. Python validation stays separate from batch execution. Native and batch evidence is distinct from the `tools` coverage percentage.

Readiness floor: exact identity passes; completeness passes; reviewer validation and static coverage assessment pass; staged attribution passes; no unresolved finding remains; `a.commit` passes mechanical and semantic assessment.

Validation plan effects:

Updated only the exact Step 14 validation rows: added independent reviewer evidence and qualified the performance description to distinguish the Python handlers from the batch argument and root scans. The exact Yes conclusion remains. The requestor's staged umbrella completion row and all other step rows were left unchanged.

### Pre-repair mandatory checks and coverage for step 14 build-release-lifecycle (exchange 1) (round 1)

The initial index `13d091a20cb032a48bd529c4da08662c681ef1c2` exactly matched the request-time tree. Baseline validation-state and the validation document's pre-edit blob were retained before metadata edits.

The bound `ghog affected --no-cov --scope-file=.reviews/a.review-scope.code.v0.14.0.build-release-lifecycle.json` completed fresh with exit 0 at 2026-12-27 20:28:47+01:00; `ghog check` completed fresh with exit 0 at 20:30:59+01:00. Each ran once this round, and groundhog status confirmed both results. Markdown validation after the metadata edits passed.

All 21 retained observations at milestone `final` pass with expected and observed values equal and durations within bounds. All 46 listed LF-normalized source digests match current files, including the alias adapter, alias fragment, build route and CLI. The recorder timeout proof passed. The reviewer did not repeat native scenarios or the full coverage walk.

### Resolved validation set and sources for step 14 build-release-lifecycle (exchange 1) (round 1)

The request and current resolver require `ghog day --full=speed --whole-suite`, source `project`, with the bound whole-suite speed scope. The requestor reports exit 0, coverage 100, zero duration outliers and zero exclusions, plus markdownlint and cSpell passing for the changed pages. The reviewer did not repeat the requestor-owned walk or measure coverage.

### Resolver drift and direction for step 14 build-release-lifecycle (exchange 1) (round 1)

No drift. `.review-validation` is absent, so the built-in project default applies and is completed with the bound whole-suite selector. The specialized validation set is unchanged.

### Repository state around validation for step 14 build-release-lifecycle (exchange 1) (round 1)

The final assessed index is `f1e0602f894487c013bed7476beb9af60930ff69`. Automated before/after comparison reports changes only to the exact Step 14 validation document and `<index>`, plus ignored reviewer logs. Manual review permits these attributable review metadata changes; no implementation, test, other tracked validation side effect or untracked side effect was introduced. The pre-existing unstaged protocol transcript remains outside the staged review subject.

The applicable umbrella digest remains `9d7f46831359134ed2b258c3c58a8ecc320bee5f3280bb7e63a48c3e351399fd`. Its staged completion row was already present at request time and was not edited by the reviewer.

### Repair inventory for step 14 build-release-lifecycle (exchange 1) (round 1)

Repairs made:

- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`: polishing-only review metadata. Added independent reviewer evidence and qualified the performance scope. The evidence launcher proved attribution, and only the reviewer metadata patch was staged.
  No substantive code or test repair was made. There was no literal `Human guidance:` block.

Paths staged:

- `bin/release.doskey`
- `bin/release_alias.bat`
- `docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md`
- `docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.validation.md`
- `tests/unit/tools/release_workflow/lifecycle_acceptance_support.py`
- `tests/unit/tools/release_workflow/lifecycle_native_aliases.py`
- `tests/unit/tools/release_workflow/lifecycle_native_checks.py`
- `tests/unit/tools/release_workflow/lifecycle_native_console.py`
- `tests/unit/tools/release_workflow/lifecycle_native_releases.py`
- `tests/unit/tools/release_workflow/lifecycle_native_repositories.py`
- `tests/unit/tools/release_workflow/lifecycle_native_scenarios.py`
- `tests/unit/tools/release_workflow/lifecycle_native_signing.py`
- `tests/unit/tools/release_workflow/preflight_support.py`
- `tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py`
- `tests/unit/tools/release_workflow/test_launchers/test_release_alias_build_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_acceptance/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_acceptance/acceptance_rows.py`
- `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_acceptance_matrix_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_cleanup_acceptance_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_concurrency_acceptance_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_preflight_acceptance_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_preflight_fetch_acceptance_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_recovery_acceptance_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_recovery_commands_acceptance_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_recovery_orphans_acceptance_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_release_acceptance_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_acceptance/test_lifecycle_snapshot_acceptance_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_build_route/__init__.py`
- `tests/unit/tools/release_workflow/test_lifecycle_build_route/test_lifecycle_build_route_tdd.py`
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/lifecycle_checks.v1.json`
- `tests/unit/tools/release_workflow/test_lifecycle_native_evidence/test_lifecycle_native_evidence_tdd.py`
- `tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py`
- `tools/release_workflow/cli.py`
- `tools/release_workflow/lifecycle/build_route.py`
- `wiki/README.md`
- `wiki/reference/aliases-and-launchers.md`
- `wiki/reference/automation-and-direct-invocation.md`
- `wiki/reference/build-release-lifecycle.md`
- `wiki/reference/version-sources.md`

### Commit plan assessment for step 14 build-release-lifecycle (exchange 1) (round 1)

The independent checker returned state `valid`, ready `true`, with all 39 staged paths, six ordered groups and no diagnostics. Membership, ordering, scope and conventional subjects describe the staged topics. The documentation group includes the requestor-supplied umbrella row update. `a.commit` was left unchanged.

1. `feat(release): find the project of an aliased build` (6 paths).
2. `feat(release): run the project build from an alias` (3 paths).
3. `test(release): prove each acceptance row` (14 paths).
4. `test(release): run the last native checks` (9 paths).
5. `docs(wiki): describe the build release lifecycle` (5 paths).
6. `docs(build-release-lifecycle): record step 14 validation` (2 paths).

### Findings and boundaries for step 14 build-release-lifecycle (exchange 1) (round 1)

Unresolved findings: None.

Boundary-crossing work: None.

### Writer instructions for step 14 build-release-lifecycle (exchange 1) (round 1)

Consume this advisory `commit-ready` answer through the requestor workflow. Retain the Step 14 validation metadata. Any commit choice and the continuation of the owning workflow remain with the requestor and human; this answer does not authorize a commit.

### Decision rationale for step 14 build-release-lifecycle (exchange 1) (round 1)

Recommend advisory `commit-ready`. All six readiness-floor results pass, both reviewer checks are green, no static coverage gap or unresolved defect was found, and the round made only attributable review metadata edits.

### Final reviewer decision for step 14 build-release-lifecycle (exchange 1) (round 1)

Decision: commit-ready (advisory). The evidence floor is complete, but this recommendation does not authorize a commit; authority remains at the durable human gate.

<!-- review-entry-id: answer-step-14-round-1 -->

## Round 1 by human - Step 14 - human-confirmation

- Recorded: 2026-12-28T01:40:02+01:00
- Exchange: code/code/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 14
- Outcome: human-confirmation

Human choice: Commit
Outcome: continue-owning-workflow

<!-- review-entry-id: human-confirmation-round-1 -->
