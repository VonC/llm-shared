# Code review transcript for v0.14.0

- Exchange: code/code/v0.14.0/changelog-management
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md

This append-only transcript records completed review rounds. Review agents add
new entries through the review-exchange core and do not reread earlier entries
as working context.

## Round 1 by requestor - Step 1

- Recorded: 2026-12-05T17:51:07+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Implementation step: 1
- Outcome: request

### Review identity for step 1 changelog-management (round 1)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 1
Review round: 1

### Code review evidence for step 1 changelog-management (round 1)

request_index_tree: f1e2162a23425bdb3c836cc042e1b70862e7ac04
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: docs(changelog-management): unpad two code spans
group 1 path: docs/v0.14.0/design.v0.14.0.changelog-management.md
group 2: feat(release): ask a yes or no confirmation
group 2 path: tools/release_workflow/inputs.py
group 2 path: tests/unit/tools/release_workflow/test_inputs/test_inputs_tdd.py
group 3: test(release): name the changelog lock caller
group 3 path: tools/release_workflow/git_cliff/provisioning.py
group 3 path: tests/unit/tools/release_workflow/test_git_cliff_provisioning/test_git_cliff_provisioning_tdd.py
group 4: feat(release): observe tag dates, status and graph
group 4 path: tools/release_workflow/git.py
group 4 path: tests/unit/tools/release_workflow/repository_simulation.py
group 4 path: tests/unit/tools/release_workflow/git_cliff_harness_fake.py
group 4 path: tests/unit/tools/release_workflow/test_git/test_git_releases_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_git/test_git_status_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_git/test_git_commit_graph_tdd.py
group 5: test(release): refresh the native check record
group 5 path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json
group 6: feat(release): list the history and reservations
group 6 path: tools/release_workflow/tags.py
group 6 path: tests/unit/tools/release_workflow/test_release_tags/test_release_history_tdd.py
group 6 path: tests/unit/tools/release_workflow/test_release_tags/test_release_history_pbt.py
group 7: feat(release): validate the changelog settings
group 7 path: tools/release_workflow/schemas.py
group 7 path: tools/release_workflow/__init__.py
group 7 path: tools/release_workflow/changelog/__init__.py
group 7 path: tools/release_workflow/changelog/settings.py
group 7 path: tests/unit/tools/release_workflow/test_schemas/test_schemas_tdd.py
group 7 path: tests/unit/tools/release_workflow/test_changelog_settings/__init__.py
group 7 path: tests/unit/tools/release_workflow/test_changelog_settings/test_changelog_settings_tdd.py
group 7 path: tests/unit/tools/release_workflow/test_changelog_settings/test_changelog_settings_pbt.py
group 8: feat(release): read one configuration domain again
group 8 path: tools/release_workflow/configuration.py
group 8 path: tests/unit/tools/release_workflow/test_configuration/test_configuration_tdd.py
group 9: docs(changelog-management): record step 1 validation
group 9 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/design.v0.14.0.changelog-management.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/git_cliff_harness_fake.py
staged path: tests/unit/tools/release_workflow/repository_simulation.py
staged path: tests/unit/tools/release_workflow/test_changelog_settings/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_settings/test_changelog_settings_pbt.py
staged path: tests/unit/tools/release_workflow/test_changelog_settings/test_changelog_settings_tdd.py
staged path: tests/unit/tools/release_workflow/test_configuration/test_configuration_tdd.py
staged path: tests/unit/tools/release_workflow/test_git/test_git_commit_graph_tdd.py
staged path: tests/unit/tools/release_workflow/test_git/test_git_releases_tdd.py
staged path: tests/unit/tools/release_workflow/test_git/test_git_status_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json
staged path: tests/unit/tools/release_workflow/test_git_cliff_provisioning/test_git_cliff_provisioning_tdd.py
staged path: tests/unit/tools/release_workflow/test_inputs/test_inputs_tdd.py
staged path: tests/unit/tools/release_workflow/test_release_tags/test_release_history_pbt.py
staged path: tests/unit/tools/release_workflow/test_release_tags/test_release_history_tdd.py
staged path: tests/unit/tools/release_workflow/test_schemas/test_schemas_tdd.py
staged path: tools/release_workflow/__init__.py
staged path: tools/release_workflow/changelog/__init__.py
staged path: tools/release_workflow/changelog/settings.py
staged path: tools/release_workflow/configuration.py
staged path: tools/release_workflow/git.py
staged path: tools/release_workflow/git_cliff/provisioning.py
staged path: tools/release_workflow/inputs.py
staged path: tools/release_workflow/schemas.py
staged path: tools/release_workflow/tags.py
```

### Validation scope for step 1 changelog-management (round 1)

Validation scope: the whole suite.

### Requestor assessment for step 1 changelog-management (round 1)

Step 1 is fully implemented: every deliverable the plan lists for it is in
the staged work, and the validation plan's Step 1 section says so with its
evidence.

- Tests: `ghog day --full=speed --whole-suite`, the command `pw scope day`
  resolves for this effort, reports 8379 tests passing, coverage 100 over
  `tools`, no duration outlier and no exclusion (`exit=0`, `proof=speed`).
  Two tests sit in the CPU band and pass there, among them the 99-commit
  history fixture
  (`test_every_linear_selector_fixture_agrees_with_select_range[99-declared24]`,
  about 0.13 s CPU against a 0.25 s band top); the other is an existing
  lifecycle test outside this step.
- Static checks: `ghog check` (ruff, pyright strict, ty, radon, vulture, the
  big-file gate, the Markdown check and end-of-file) passes as part of that
  walk; `markdown-check` and cSpell report nothing on the two changed
  Markdown files.
- Coverage: 100 percent line coverage of `tools`, the new
  `changelog/settings.py` included, with no pragma added.
- Architecture: Git stays behind `GitExecutionContext` in `git.py`;
  `GraphObservations` is an in-memory adapter of the selector's own
  `RangeObservations` protocol, so the history uses the selector's ancestry
  and refusals rather than a second rule; the changelog settings are a pure
  domain module that imports neither Git nor git-cliff.
- Performance: `release_history` makes three Git calls whatever the tag count
  (two with an unborn HEAD); each of its R+1 selector runs walks the in-memory
  graph at most three times, and the adapter keeps the last three walks.
  `version_reservation` makes one call when no tag names the version.
- Feature integrity: `select_range` and `check_release_version` keep their
  names, parameters and behavior; existing `TagRecord(...)` calls still
  construct; `load_configuration` behaves as before; the committed native
  record was refreshed because two of its pinned sources changed, and every
  native check passed.
- Line counts: every Python file stays under 550 lines (`git.py` 549,
  `tags.py` 545); the estimates exceeded are recorded as variance.

### Implementation report for step 1 changelog-management (round 1)

Step 1 lays the foundation of the changelog item: what the engine reads from
Git, the release history and the version reservation over the shared
selector, the changelog domain of `.release.ini`, a fresh read of one
configuration domain, the yes or no confirmation and the `changelog`
provisioning caller.

- `tools/release_workflow/git.py`: the tag listing reads
  `%(taggerdate:raw)`; an annotated tag keeps `TaggerDate(instant, offset)`
  and its own `tag_object`, both `None` by default so the four-argument
  `TagRecord(...)` still constructs. `path_status(paths, *, cwd)` makes one
  `status --porcelain=v1 -z --untracked-files=all --ignored=traditional
  --no-renames --` call (none for no path); `parse_path_status` classifies a
  candidate from its own record, from a covering directory record such as
  `docs/`, or as clean tracked. `commit_graph(revision)` reads one
  `rev-list --parents`; `parse_commit_graph` refuses an empty line, a repeated
  commit and a parent without its own line. `head_commit()` reads
  `rev-parse --verify --quiet HEAD^{commit}`; exit 1 with no output (an
  unborn HEAD) is `GitRevisionNotFoundError` for `HEAD`. `missing_revision`
  builds that failure for an in-memory observer, so `subprocess` stays in
  `git.py`.
- `tools/release_workflow/tags.py`: `RangeObservations` is the protocol of
  the selector's four observations; `select_range`, `check_release_version`,
  `_boundaries` and `_baseline` take it, with names, parameters and behavior
  unchanged. `GraphObservations(records, graph, head)` answers those
  observations from memory: `HEAD` and listed `refs/tags/<name>` resolve
  through an index built once; any other revision is missing as Git reports
  it; a commit outside the graph is untrusted; the last three ancestor walks
  are kept. `release_history` reads the tag listing, HEAD and the commit graph
  (two calls when HEAD is unborn), runs `select_range` for HEAD first, then
  once per eligible release HEAD reaches, newest first, and returns
  `ReleaseHistoryResult(head, entries, excluded, warnings)`; the first refusal
  is the selector's own. `version_reservation(git, *, cwd, version)` returns a
  `Reservation(tag, boundary_class, reachable, on_head)` per stable tag naming
  the version, from the listing alone when none does.
- `tools/release_workflow/schemas.py` and
  `tools/release_workflow/changelog/settings.py`: `CHANGELOG_SCHEMA` ships last
  with `[changelog]` (`mode`, default `generated`, and `recent-from`) and the
  `changelog-archive:` family (`from`, `to`, managed `file`, all required).
  Its validator imports `changelog.settings` only for a declared value or
  archive. `settings_from` returns `ChangelogSettings(mode, recent_from,
  archives)` with archives sorted, and refuses each disagreement naming the
  section and key: plain `X.Y.Z` versions, section name and file matching the
  bounds, `from` not above `to`, no overlap, a required `recent-from` above
  every `to`. A gap is accepted.
- `tools/release_workflow/configuration.py`: `read_domain(identity, schema)`
  shares the read, parsing, minimum gate and rule application with
  `load_configuration` through `_declarations` and `_validated`, runs only the
  given domain's rules and validator and skips other sections.
- `tools/release_workflow/inputs.py`: `confirm(question)` writes the question
  and a `[y/N]` hint on stderr and reads one stdin line; `y` or `yes` in any
  case is yes; end of input or an unreadable line raises `ConfirmationError`
  (status 1). No interaction parameter.
- `tools/release_workflow/git_cliff/provisioning.py`: docstrings name the
  `changelog` caller kind.
- Test support: `repository_simulation.py` declares tagger dates, tag
  objects, path states, the commit graph and HEAD, and answers
  `independent_commits` with one ancestor walk;
  `git_cliff_harness_fake.tag_listing` writes the seven-field records.
- `tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json`:
  the committed native record pins `git.py` (two final launcher checks) and
  `git_cliff/provisioning.py` (four Step 5 service checks and the two final
  ones), so its test refused six stale digests. The recorder
  `git_cliff_native_checks.py --milestone final` ran again on this Windows
  11 host: the first run had one check fail
  (`guard-held-by-git-cliff-run-after-caller-killed` observed `after_child:
  refused`, a single rename attempt right after the job emptied, which no
  Step 1 file touches); the second run passed all 16 checks and the timeout
  probe. Only those two digests, the commit and the durations differ from the
  previous record.
- `docs/v0.14.0/design.v0.14.0.changelog-management.md`: two code spans with
  outer spaces (MD038, left by the design consolidation) are reworded.
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: Step 1
  recorded as implemented, with line counts and checks.

Recorded placement choices: `CHANGELOG_SCHEMA` lives in `schemas.py` beside
`VERSION_SCHEMA` with a deferred validator (the plan named
`changelog/settings.py`), which avoids an import cycle and keeps defaults from
loading the package; `GraphObservations` takes the HEAD commit as a third
field so `HEAD` resolves without a Git call.

Writer notes: `.reviews/a.changelog-management.step1.journal.md` and
`.reviews/a.changelog-management.step1.handoff.md`.

### Change summary for step 1 changelog-management (round 1)

Staged paths (26), grouped in the root `a.commit` from least to most
dependent:

1. `docs(changelog-management): unpad two code spans`:
   `docs/v0.14.0/design.v0.14.0.changelog-management.md`
2. `feat(release): ask a yes or no confirmation`:
   `tools/release_workflow/inputs.py`,
   `tests/unit/tools/release_workflow/test_inputs/test_inputs_tdd.py`
3. `test(release): name the changelog lock caller`:
   `tools/release_workflow/git_cliff/provisioning.py`,
   `tests/unit/tools/release_workflow/test_git_cliff_provisioning/test_git_cliff_provisioning_tdd.py`
4. `feat(release): observe tag dates, status and graph`:
   `tools/release_workflow/git.py`,
   `tests/unit/tools/release_workflow/repository_simulation.py`,
   `tests/unit/tools/release_workflow/git_cliff_harness_fake.py`,
   `tests/unit/tools/release_workflow/test_git/test_git_releases_tdd.py`,
   `tests/unit/tools/release_workflow/test_git/test_git_status_tdd.py`,
   `tests/unit/tools/release_workflow/test_git/test_git_commit_graph_tdd.py`
5. `test(release): refresh the native check record`:
   `tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json`
6. `feat(release): list the history and reservations`:
   `tools/release_workflow/tags.py`,
   `tests/unit/tools/release_workflow/test_release_tags/test_release_history_tdd.py`,
   `tests/unit/tools/release_workflow/test_release_tags/test_release_history_pbt.py`
7. `feat(release): validate the changelog settings`:
   `tools/release_workflow/schemas.py`, `tools/release_workflow/__init__.py`,
   `tools/release_workflow/changelog/__init__.py`,
   `tools/release_workflow/changelog/settings.py`,
   `tests/unit/tools/release_workflow/test_schemas/test_schemas_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_settings/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_settings/test_changelog_settings_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_settings/test_changelog_settings_pbt.py`
8. `feat(release): read one configuration domain again`:
   `tools/release_workflow/configuration.py`,
   `tests/unit/tools/release_workflow/test_configuration/test_configuration_tdd.py`
9. `docs(changelog-management): record step 1 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

`commit-plan-check.bat --format json` reports the plan ready (exit 0).

### Writer response for step 1 changelog-management (round 1)

Writer response:

First round of this exchange: no earlier feedback to accept or dispute.

### Reviewer focus for step 1 changelog-management (round 1)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-1-round-1 -->

### LLM nature completion for reviewer (exchange 1)

Recorded nature: `codex`

Completed artifacts:

- `.reviews/a.review-active.code.code.v0.14.0.changelog-management.md`
- `.reviews/a.review-requested.code.v0.14.0.changelog-management.md`

<!-- review-entry-id: llm-nature-completion-reviewer-exchange-1 -->

## Round 1 by reviewer - Step 1

- Recorded: 2026-12-05T17:56:40+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 1
- Outcome: answer

### Assessed index identity for step 1 changelog-management (exchange 1) (round 1)

Baseline index tree: f1e2162a23425bdb3c836cc042e1b70862e7ac04

Assessed index tree: 21bac2579c23c01ed3b6546ef93302f7be12b419

### Implementation check for step 1 changelog-management (exchange 1) (round 1)

Result:

No. Step 1 has NOT been fully implemented.

The Git observations, release selector adapter, schema and confirmation are present. Three input cases still produce an incorrect observation or let a malformed configuration pass.

Validation plan effects:

Updated the step 1 verdict, missing work, test coverage discussion and feature integrity in `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`. The attribution check passed and only the reviewer’s validation patch was staged.

### Pre-repair mandatory checks and coverage for step 1 changelog-management (exchange 1) (round 1)

The writer reports 8,379 passing tests and 100% measured line coverage of `tools` in the whole-suite speed walk. I inspected the implementation and regression tests statically. Each finding follows from the staged branches and their inputs.

### Resolved validation set and sources for step 1 changelog-management (exchange 1) (round 1)

`ghog day --full=speed --whole-suite` (project). The request binds the whole suite and speed proof.

### Resolver drift and direction for step 1 changelog-management (exchange 1) (round 1)

The current scope command returns the same project default. No plan or request additions were declared.

### Repository state around validation for step 1 changelog-management (exchange 1) (round 1)

The request tree matched `f1e2162a23425bdb3c836cc042e1b70862e7ac04`. The assessed tree is `21bac2579c23c01ed3b6546ef93302f7be12b419`. The validation-state comparison reports only the assessed step's validation document and its index update. The umbrella digest matched.

### Repair inventory for step 1 changelog-management (exchange 1) (round 1)

Repairs made:

- Polishing-only review metadata. Updated the step 1 validation verdict and evidence.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

### Commit plan assessment for step 1 changelog-management (exchange 1) (round 1)

Independent checker exit 0, state `valid`, ready true, 26 staged paths in nine groups and zero diagnostics. The groups in checker order were:

1. `docs(changelog-management): unpad two code spans` covers `docs/v0.14.0/design.v0.14.0.changelog-management.md`.
2. `feat(release): ask a yes or no confirmation` covers `tools/release_workflow/inputs.py`, `tests/unit/tools/release_workflow/test_inputs/test_inputs_tdd.py`.
3. `test(release): name the changelog lock caller` covers `tools/release_workflow/git_cliff/provisioning.py`, `tests/unit/tools/release_workflow/test_git_cliff_provisioning/test_git_cliff_provisioning_tdd.py`.
4. `feat(release): observe tag dates, status and graph` covers `tools/release_workflow/git.py`, `tests/unit/tools/release_workflow/repository_simulation.py`, `tests/unit/tools/release_workflow/git_cliff_harness_fake.py`, `tests/unit/tools/release_workflow/test_git/test_git_releases_tdd.py`, `tests/unit/tools/release_workflow/test_git/test_git_status_tdd.py`, `tests/unit/tools/release_workflow/test_git/test_git_commit_graph_tdd.py`.
5. `test(release): refresh the native check record` covers `tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json`.
6. `feat(release): list the history and reservations` covers `tools/release_workflow/tags.py`, `tests/unit/tools/release_workflow/test_release_tags/test_release_history_tdd.py`, `tests/unit/tools/release_workflow/test_release_tags/test_release_history_pbt.py`.
7. `feat(release): validate the changelog settings` covers `tools/release_workflow/schemas.py`, `tools/release_workflow/__init__.py`, `tools/release_workflow/changelog/__init__.py`, `tools/release_workflow/changelog/settings.py`, `tests/unit/tools/release_workflow/test_schemas/test_schemas_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_settings/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_settings/test_changelog_settings_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_settings/test_changelog_settings_pbt.py`.
8. `feat(release): read one configuration domain again` covers `tools/release_workflow/configuration.py`, `tests/unit/tools/release_workflow/test_configuration/test_configuration_tdd.py`.
9. `docs(changelog-management): record step 1 validation` covers `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`.

Membership and dependency order fit the received index. Reconcile group 9's message with the validation verdict before the next request.

### Findings and boundaries for step 1 changelog-management (exchange 1) (round 1)

Unresolved findings:

- `configuration.py:152` silently skips `[changelog-archive:]` on a fresh domain read. The registry returns no owner for a family prefix without an instance. A valid archive renamed to that header between preview and lock disappears from the replan, while the initial full loader would reject it. Reject the empty instance for a family declared by the selected schema and cover the changed-file case.
- `git.py:280` keeps only the last status code per pathname. Removing a tracked archive from the index while keeping its file can produce an index deletion followed by an untracked or ignored record for that same name. The second record clears the staged flag. Combine the two observations, or explicitly refuse the composite state, and test both replacement cases.
- `git.py:513` treats exit 1 with empty stdout as unborn HEAD even when Git wrote a diagnostic to stderr. The history then reports a missing target and reservation can report all matching tags unreachable. Require both streams to be empty and test that diagnostic output survives in the original command error.

Boundary-crossing work: None.

### Writer instructions for step 1 changelog-management (exchange 1) (round 1)

Correct the three cases and add process-free regression tests. Refresh the native evidence that pins `git.py`, run the project validation, and reconcile the validation document and grouped commit messages before republishing.

### Decision rationale for step 1 changelog-management (exchange 1) (round 1)

Identity and staged attribution pass. The independent commit-plan check passed on the received index. Implementation completeness, behavioral test evidence and the unresolved-findings check block a commit-ready recommendation.

### Final reviewer decision for step 1 changelog-management (exchange 1) (round 1)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-1-round-1 -->

## Round 2 by requestor - Step 1

- Recorded: 2026-12-05T18:15:22+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 1
- Outcome: request

### Review identity for step 1 changelog-management (round 2)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 1
Review round: 2

### Code review evidence for step 1 changelog-management (round 2)

request_index_tree: 09137a3072c96be277e97a51a79adc6c465e997e
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: docs(changelog-management): unpad two code spans
group 1 path: docs/v0.14.0/design.v0.14.0.changelog-management.md
group 2: feat(release): ask a yes or no confirmation
group 2 path: tools/release_workflow/inputs.py
group 2 path: tests/unit/tools/release_workflow/test_inputs/test_inputs_tdd.py
group 3: test(release): name the changelog lock caller
group 3 path: tools/release_workflow/git_cliff/provisioning.py
group 3 path: tests/unit/tools/release_workflow/test_git_cliff_provisioning/test_git_cliff_provisioning_tdd.py
group 4: feat(release): observe tag dates, status and graph
group 4 path: tools/release_workflow/git.py
group 4 path: tests/unit/tools/release_workflow/repository_simulation.py
group 4 path: tests/unit/tools/release_workflow/git_cliff_harness_fake.py
group 4 path: tests/unit/tools/release_workflow/test_git/test_git_releases_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_git/test_git_status_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_git/test_git_commit_graph_tdd.py
group 5: test(release): refresh the native check record
group 5 path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json
group 6: feat(release): list the history and reservations
group 6 path: tools/release_workflow/tags.py
group 6 path: tests/unit/tools/release_workflow/test_release_tags/test_release_history_tdd.py
group 6 path: tests/unit/tools/release_workflow/test_release_tags/test_release_history_pbt.py
group 7: feat(release): validate the changelog settings
group 7 path: tools/release_workflow/schemas.py
group 7 path: tools/release_workflow/__init__.py
group 7 path: tools/release_workflow/changelog/__init__.py
group 7 path: tools/release_workflow/changelog/settings.py
group 7 path: tests/unit/tools/release_workflow/test_schemas/test_schemas_tdd.py
group 7 path: tests/unit/tools/release_workflow/test_changelog_settings/__init__.py
group 7 path: tests/unit/tools/release_workflow/test_changelog_settings/test_changelog_settings_tdd.py
group 7 path: tests/unit/tools/release_workflow/test_changelog_settings/test_changelog_settings_pbt.py
group 8: feat(release): read one configuration domain again
group 8 path: tools/release_workflow/configuration.py
group 8 path: tests/unit/tools/release_workflow/test_configuration/test_configuration_tdd.py
group 9: docs(changelog-management): record step 1 validation
group 9 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/design.v0.14.0.changelog-management.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/git_cliff_harness_fake.py
staged path: tests/unit/tools/release_workflow/repository_simulation.py
staged path: tests/unit/tools/release_workflow/test_changelog_settings/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_settings/test_changelog_settings_pbt.py
staged path: tests/unit/tools/release_workflow/test_changelog_settings/test_changelog_settings_tdd.py
staged path: tests/unit/tools/release_workflow/test_configuration/test_configuration_tdd.py
staged path: tests/unit/tools/release_workflow/test_git/test_git_commit_graph_tdd.py
staged path: tests/unit/tools/release_workflow/test_git/test_git_releases_tdd.py
staged path: tests/unit/tools/release_workflow/test_git/test_git_status_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json
staged path: tests/unit/tools/release_workflow/test_git_cliff_provisioning/test_git_cliff_provisioning_tdd.py
staged path: tests/unit/tools/release_workflow/test_inputs/test_inputs_tdd.py
staged path: tests/unit/tools/release_workflow/test_release_tags/test_release_history_pbt.py
staged path: tests/unit/tools/release_workflow/test_release_tags/test_release_history_tdd.py
staged path: tests/unit/tools/release_workflow/test_schemas/test_schemas_tdd.py
staged path: tools/release_workflow/__init__.py
staged path: tools/release_workflow/changelog/__init__.py
staged path: tools/release_workflow/changelog/settings.py
staged path: tools/release_workflow/configuration.py
staged path: tools/release_workflow/git.py
staged path: tools/release_workflow/git_cliff/provisioning.py
staged path: tools/release_workflow/inputs.py
staged path: tools/release_workflow/schemas.py
staged path: tools/release_workflow/tags.py
```

### Validation scope for step 1 changelog-management (round 2)

Validation scope: the whole suite.

### Requestor assessment for step 1 changelog-management (round 2)

Step 1 is fully implemented: every deliverable the plan lists for it is in
the staged work, and the validation plan's Step 1 section says so with its
evidence.

- Tests: `ghog day --full=speed --whole-suite`, the command `pw scope day`
  resolves for this effort, reports 8386 tests passing, coverage 100 over
  `tools`, no duration outlier and no exclusion (`exit=0`, `proof=speed`).
- Static checks: `ghog check` (ruff, pyright strict, ty, radon, vulture, the
  big-file gate, the Markdown check and end-of-file) passes as part of that
  walk; `markdown-check` and cSpell report nothing on the two changed
  Markdown files.
- Coverage: 100 percent line coverage of `tools`, the new
  `changelog/settings.py` included, with no pragma added.
- Architecture: Git stays behind `GitExecutionContext` in `git.py`;
  `GraphObservations` is an in-memory adapter of the selector's own
  `RangeObservations` protocol, so the history uses the selector's ancestry
  and refusals rather than a second rule; the changelog settings are a pure
  domain module that imports neither Git nor git-cliff.
- Performance: `release_history` makes three Git calls whatever the tag count
  (two with an unborn HEAD); each of its R+1 selector runs walks the in-memory
  graph at most three times, and the adapter keeps the last three walks.
  `version_reservation` makes one call when no tag names the version.
- Feature integrity: `select_range` and `check_release_version` keep their
  names, parameters and behavior; existing `TagRecord(...)` calls still
  construct; `load_configuration` behaves as before; the committed native
  record was refreshed because two of its pinned sources changed, and every
  native check passed.
- Round 1 corrections: the bare `[changelog-archive:]` header fails a fresh
  read with status 2, a staged deletion survives a kept untracked or ignored
  file's second record, and exit 1 with a diagnostic keeps the command error;
  each has a process-free regression test, and the three files passed
  `ghog single` (106 tests) before the walk.
- Line counts: `git.py` 556 (6 past the 550 split line, under the 650
  ceiling) and `tags.py` 545; the estimates exceeded are recorded as
  variance.

### Implementation report for step 1 changelog-management (round 2)

Step 1 lays the foundation of the changelog item: what the engine reads from
Git, the release history and the version reservation over the shared
selector, the changelog domain of `.release.ini`, a fresh read of one
configuration domain, the yes or no confirmation and the `changelog`
provisioning caller.

- `tools/release_workflow/git.py`: the tag listing reads
  `%(taggerdate:raw)`; an annotated tag keeps `TaggerDate(instant, offset)`
  and its own `tag_object`, both `None` by default so the four-argument
  `TagRecord(...)` still constructs. `path_status(paths, *, cwd)` makes one
  `status --porcelain=v1 -z --untracked-files=all --ignored=traditional
  --no-renames --` call (none for no path); `parse_path_status` classifies a
  candidate from its own record, from a covering directory record such as
  `docs/`, or as clean tracked. Since round 1, a staged deletion followed by
  `??` or `!!` for the same path (a file removed from the index but kept on
  disk) is one untracked or ignored state that keeps the staged change, and
  any other repeated path is refused. `commit_graph(revision)` reads one
  `rev-list --parents`; `parse_commit_graph` refuses an empty line, a repeated
  commit and a parent without its own line. `head_commit()` reads
  `rev-parse --verify --quiet HEAD^{commit}`; exit 1 with nothing on either
  stream (an unborn HEAD) is `GitRevisionNotFoundError` for `HEAD`, and since
  round 1 exit 1 with a diagnostic stays a `GitCommandError` keeping it. `missing_revision`
  builds that failure for an in-memory observer, so `subprocess` stays in
  `git.py`.
- `tools/release_workflow/tags.py`: `RangeObservations` is the protocol of
  the selector's four observations; `select_range`, `check_release_version`,
  `_boundaries` and `_baseline` take it, with names, parameters and behavior
  unchanged. `GraphObservations(records, graph, head)` answers those
  observations from memory: `HEAD` and listed `refs/tags/<name>` resolve
  through an index built once; any other revision is missing as Git reports
  it; a commit outside the graph is untrusted; the last three ancestor walks
  are kept. `release_history` reads the tag listing, HEAD and the commit graph
  (two calls when HEAD is unborn), runs `select_range` for HEAD first, then
  once per eligible release HEAD reaches, newest first, and returns
  `ReleaseHistoryResult(head, entries, excluded, warnings)`; the first refusal
  is the selector's own. `version_reservation(git, *, cwd, version)` returns a
  `Reservation(tag, boundary_class, reachable, on_head)` per stable tag naming
  the version, from the listing alone when none does.
- `tools/release_workflow/schemas.py` and
  `tools/release_workflow/changelog/settings.py`: `CHANGELOG_SCHEMA` ships last
  with `[changelog]` (`mode`, default `generated`, and `recent-from`) and the
  `changelog-archive:` family (`from`, `to`, managed `file`, all required).
  Its validator imports `changelog.settings` only for a declared value or
  archive. `settings_from` returns `ChangelogSettings(mode, recent_from,
  archives)` with archives sorted, and refuses each disagreement naming the
  section and key: plain `X.Y.Z` versions, section name and file matching the
  bounds, `from` not above `to`, no overlap, a required `recent-from` above
  every `to`. A gap is accepted.
- `tools/release_workflow/configuration.py`: `read_domain(identity, schema)`
  shares the read, parsing, minimum gate and rule application with
  `load_configuration` through `_declarations` and `_validated`, runs only the
  given domain's rules and validator and skips other sections; since round
  1, the bare header of one of its families, such as `[changelog-archive:]`,
  fails with the loader's unknown-section message and status 2.
- `tools/release_workflow/inputs.py`: `confirm(question)` writes the question
  and a `[y/N]` hint on stderr and reads one stdin line; `y` or `yes` in any
  case is yes; end of input or an unreadable line raises `ConfirmationError`
  (status 1). No interaction parameter.
- `tools/release_workflow/git_cliff/provisioning.py`: docstrings name the
  `changelog` caller kind.
- Test support: `repository_simulation.py` declares tagger dates, tag
  objects, path states, the commit graph and HEAD, and answers
  `independent_commits` with one ancestor walk;
  `git_cliff_harness_fake.tag_listing` writes the seven-field records.
- `tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json`:
  the committed native record pins `git.py` (two final launcher checks) and
  `git_cliff/provisioning.py` (four Step 5 service checks and the two final
  ones), so its test refused six stale digests. The recorder
  `git_cliff_native_checks.py --milestone final` ran again on this Windows
  11 host: the first run had one check fail
  (`guard-held-by-git-cliff-run-after-caller-killed` observed `after_child:
  refused`, a single rename attempt right after the job emptied, which no
  Step 1 file touches); the second run passed all 16 checks and the timeout
  probe. Only those two digests, the commit and the durations differ from the
  previous record. After the round 1 corrections changed `git.py` again, a
  third run passed all 16 checks at once, and only the `git.py` digest moved.
- `docs/v0.14.0/design.v0.14.0.changelog-management.md`: two code spans with
  outer spaces (MD038, left by the design consolidation) are reworded.
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: Step 1
  recorded as implemented, with line counts and checks; the reviewer's
  round 1 verdict and missing-work list are reconciled with the corrections.
- Line counts: `git.py` is 556 lines after the corrections, 6 past the 550
  split line and under the 650 ceiling, recorded as variance; every other
  file stays under 550.

Recorded placement choices: `CHANGELOG_SCHEMA` lives in `schemas.py` beside
`VERSION_SCHEMA` with a deferred validator (the plan named
`changelog/settings.py`), which avoids an import cycle and keeps defaults from
loading the package; `GraphObservations` takes the HEAD commit as a third
field so `HEAD` resolves without a Git call.

Writer notes: `.reviews/a.changelog-management.step1.journal.md` and
`.reviews/a.changelog-management.step1.handoff.md`.

### Change summary for step 1 changelog-management (round 2)

Staged paths (26), grouped in the root `a.commit` from least to most
dependent:

1. `docs(changelog-management): unpad two code spans`:
   `docs/v0.14.0/design.v0.14.0.changelog-management.md`
2. `feat(release): ask a yes or no confirmation`:
   `tools/release_workflow/inputs.py`,
   `tests/unit/tools/release_workflow/test_inputs/test_inputs_tdd.py`
3. `test(release): name the changelog lock caller`:
   `tools/release_workflow/git_cliff/provisioning.py`,
   `tests/unit/tools/release_workflow/test_git_cliff_provisioning/test_git_cliff_provisioning_tdd.py`
4. `feat(release): observe tag dates, status and graph`:
   `tools/release_workflow/git.py`,
   `tests/unit/tools/release_workflow/repository_simulation.py`,
   `tests/unit/tools/release_workflow/git_cliff_harness_fake.py`,
   `tests/unit/tools/release_workflow/test_git/test_git_releases_tdd.py`,
   `tests/unit/tools/release_workflow/test_git/test_git_status_tdd.py`,
   `tests/unit/tools/release_workflow/test_git/test_git_commit_graph_tdd.py`
5. `test(release): refresh the native check record`:
   `tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json`
6. `feat(release): list the history and reservations`:
   `tools/release_workflow/tags.py`,
   `tests/unit/tools/release_workflow/test_release_tags/test_release_history_tdd.py`,
   `tests/unit/tools/release_workflow/test_release_tags/test_release_history_pbt.py`
7. `feat(release): validate the changelog settings`:
   `tools/release_workflow/schemas.py`, `tools/release_workflow/__init__.py`,
   `tools/release_workflow/changelog/__init__.py`,
   `tools/release_workflow/changelog/settings.py`,
   `tests/unit/tools/release_workflow/test_schemas/test_schemas_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_settings/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_settings/test_changelog_settings_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_settings/test_changelog_settings_pbt.py`
8. `feat(release): read one configuration domain again`:
   `tools/release_workflow/configuration.py`,
   `tests/unit/tools/release_workflow/test_configuration/test_configuration_tdd.py`
9. `docs(changelog-management): record step 1 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

`commit-plan-check.bat --format json` reports the plan ready (exit 0).

### Writer response for step 1 changelog-management (round 2)

Writer response:

All three round 1 findings are accepted and corrected; no disagreement.

- Bare family header on a fresh read (`configuration.py`): `_owners`,
  extracted from `_validated` to keep its complexity rank, now refuses an
  unowned section that is exactly the name of one of the registry's
  families, such as `[changelog-archive:]`, even when other
  unowned sections are skipped, with the loader's own
  `Unknown configuration section: <file> [changelog-archive:]` message and
  status 2. A section no domain owns, such as `[future]`, stays skipped on a
  fresh read, as the existing test states. The new test writes a valid
  archive, loads, renames the header to `[changelog-archive:]`, and shows
  `read_domain` and `load_configuration` both failing with status 2.
- Repeated status path (`git.py`): `_status_states` replaces
  `_status_codes` and classifies each record as it reads it. A tracked
  record followed by `??` or `!!` for the same path (Git prints
  `D  docs/a.md` then `?? docs/a.md` after `git rm --cached`, observed with
  real Git in a scratch repository) becomes one state:
  `tracked=False`, the earlier `staged` and `unstaged`, and `ignored` from
  the second record. Any other repeat (two tracked records, `??` then `!!`,
  untracked then tracked) is `GitPolicyError` "Git reported status path ...
  twice". Covering directory records now map to states as well.
- Exit 1 with a diagnostic (`git.py`): `head_commit` reads exit 1 as an
  unborn HEAD only when stdout and stderr are both empty; otherwise the
  `GitCommandError` keeps the result and its message names Git's
  diagnostic. The new test checks the message, the kept `result.stderr` and
  that the error is not `GitRevisionNotFoundError`.

Follow-ups the answer asked for: the native record was taken again at
milestone `final` because `git.py` changed (all 16 checks passed, only the
`git.py` digest moved), the project validation ran again, the validation
plan's Step 1 section is reconciled (verdict, corrections, line counts,
coverage and integrity conclusions; the missing-work list is resolved and
removed), and the `a.commit` bodies of groups 4 and 8 name the new
behavior. Group subjects, membership and order are unchanged.

### Reviewer focus for step 1 changelog-management (round 2)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-1-round-2 -->

## Round 2 by reviewer - Step 1

- Recorded: 2026-12-05T18:18:20+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 1
- Outcome: answer

### Assessed index identity for step 1 changelog-management (exchange 1) (round 2)

Baseline index tree: 09137a3072c96be277e97a51a79adc6c465e997e

Assessed index tree: 09137a3072c96be277e97a51a79adc6c465e997e

### Implementation check for step 1 changelog-management (exchange 1) (round 2)

Result:

Yes. Step 1 has been fully implemented. The public domain reader rejects an empty archive name. Git status preserves the staged deletion when the same path returns as untracked or ignored. HEAD resolution preserves the diagnostic on exit 1 and recognizes an unborn HEAD when both streams are empty. The staged regression tests exercise all three cases.

Validation plan effects:

The writer updated the step 1 verdict and reconciled the three round 1 findings. The recorded evidence supports the Yes verdict.

### Pre-repair mandatory checks and coverage for step 1 changelog-management (exchange 1) (round 2)

The writer reports 8,386 tests passed and 100% measured line coverage of tools. The reviewer independently inspected the staged implementation, tests, and validation entries. The test results are from the writer’s run.

### Resolved validation set and sources for step 1 changelog-management (exchange 1) (round 2)

The independent resolver returned `ghog day --full=speed --whole-suite` for `pw scope day --full=speed`.

### Resolver drift and direction for step 1 changelog-management (exchange 1) (round 2)

The independently resolved command matches the request.

### Repository state around validation for step 1 changelog-management (exchange 1) (round 2)

The request, baseline and assessed index trees all match `09137a3072c96be277e97a51a79adc6c465e997e`. The tracked, untracked and ignored path comparisons found no changes across the 26 captured paths. The umbrella digest also matches.

### Repair inventory for step 1 changelog-management (exchange 1) (round 2)

Repairs made: None.

Paths staged: None.

### Commit plan assessment for step 1 changelog-management (exchange 1) (round 2)

The independent checker accepted all 26 staged paths in nine ordered groups and returned ready with no diagnostics.

1. docs(changelog-management): unpad two code spans
   - `docs/v0.14.0/design.v0.14.0.changelog-management.md`
2. feat(release): ask a yes or no confirmation
   - `tools/release_workflow/inputs.py`
   - `tests/unit/tools/release_workflow/test_inputs/test_inputs_tdd.py`
3. test(release): name the changelog lock caller
   - `tools/release_workflow/git_cliff/provisioning.py`
   - `tests/unit/tools/release_workflow/test_git_cliff_provisioning/test_git_cliff_provisioning_tdd.py`
4. feat(release): observe tag dates, status and graph
   - `tools/release_workflow/git.py`
   - `tests/unit/tools/release_workflow/repository_simulation.py`
   - `tests/unit/tools/release_workflow/git_cliff_harness_fake.py`
   - `tests/unit/tools/release_workflow/test_git/test_git_releases_tdd.py`
   - `tests/unit/tools/release_workflow/test_git/test_git_status_tdd.py`
   - `tests/unit/tools/release_workflow/test_git/test_git_commit_graph_tdd.py`
5. test(release): refresh the native check record
   - `tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json`
6. feat(release): list the history and reservations
   - `tools/release_workflow/tags.py`
   - `tests/unit/tools/release_workflow/test_release_tags/test_release_history_tdd.py`
   - `tests/unit/tools/release_workflow/test_release_tags/test_release_history_pbt.py`
7. feat(release): validate the changelog settings
   - `tools/release_workflow/schemas.py`
   - `tools/release_workflow/__init__.py`
   - `tools/release_workflow/changelog/__init__.py`
   - `tools/release_workflow/changelog/settings.py`
   - `tests/unit/tools/release_workflow/test_schemas/test_schemas_tdd.py`
   - `tests/unit/tools/release_workflow/test_changelog_settings/__init__.py`
   - `tests/unit/tools/release_workflow/test_changelog_settings/test_changelog_settings_tdd.py`
   - `tests/unit/tools/release_workflow/test_changelog_settings/test_changelog_settings_pbt.py`
8. feat(release): read one configuration domain again
   - `tools/release_workflow/configuration.py`
   - `tests/unit/tools/release_workflow/test_configuration/test_configuration_tdd.py`
9. docs(changelog-management): record step 1 validation
   - `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

### Findings and boundaries for step 1 changelog-management (exchange 1) (round 2)

Unresolved findings: None.

Boundary-crossing work: None.

### Writer instructions for step 1 changelog-management (exchange 1) (round 2)

Present the commit decision to the user at the convergence gate.

### Decision rationale for step 1 changelog-management (exchange 1) (round 2)

All three round 1 findings have regression coverage. The refreshed native evidence, step 1 validation verdict and commit plan match the staged implementation. The user owns the decision to commit.

### Final reviewer decision for step 1 changelog-management (exchange 1) (round 2)

Decision: commit-ready (advisory). The evidence floor is complete, but this recommendation does not authorize a commit; authority remains at the durable human gate.

<!-- review-entry-id: answer-step-1-round-2 -->

## Round 2 by human - Step 1 - human-confirmation

- Recorded: 2026-12-05T22:03:00+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 1
- Outcome: human-confirmation

Human choice: Commit
Outcome: continue-owning-workflow

<!-- review-entry-id: human-confirmation-round-2 -->

## Round 1 by requestor - Step 2

- Recorded: 2026-12-06T18:59:20+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Implementation step: 2
- Outcome: request

### Review identity for step 2 changelog-management (round 1)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 2
Review round: 1

### Code review evidence for step 2 changelog-management (round 1)

request_index_tree: 5797c4c96aed9249d3f768a7d33ab99bd8de1162
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): share evidence across two prefixes
group 1 path: tools/release_workflow/managed_evidence.py
group 1 path: tools/release_workflow/version_evidence.py
group 2: feat(release): share the managed-file transition
group 2 path: tools/release_workflow/managed_transition.py
group 2 path: tools/release_workflow/version_transition.py
group 2 path: tools/release_workflow/versions.py
group 2 path: tools/release_workflow/__init__.py
group 3: test(release): cover the shared transition
group 3 path: tests/unit/tools/release_workflow/managed_transition_support.py
group 3 path: tests/unit/tools/release_workflow/test_managed_transition/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_managed_transition/test_managed_evidence_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_restore_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_version_transition/test_version_cross_domain_tdd.py
group 4: docs(changelog-management): record step 2 validation
group 4 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/managed_transition_support.py
staged path: tests/unit/tools/release_workflow/test_managed_transition/__init__.py
staged path: tests/unit/tools/release_workflow/test_managed_transition/test_managed_evidence_tdd.py
staged path: tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_restore_tdd.py
staged path: tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_tdd.py
staged path: tests/unit/tools/release_workflow/test_version_transition/test_version_cross_domain_tdd.py
staged path: tools/release_workflow/__init__.py
staged path: tools/release_workflow/managed_evidence.py
staged path: tools/release_workflow/managed_transition.py
staged path: tools/release_workflow/version_evidence.py
staged path: tools/release_workflow/version_transition.py
staged path: tools/release_workflow/versions.py
```

### Validation scope for step 2 changelog-management (round 1)

Validation scope: the whole suite.

### Requestor assessment for step 2 changelog-management (round 1)

Step 2 is fully implemented: every deliverable the plan lists for it is in
the staged work, and the validation plan's Step 2 section says so with its
evidence.

- Tests: `ghog day --full=speed --whole-suite`, the command
  `pw scope day --full=speed` resolves for this effort, reports 8472 tests
  passing, coverage 100 over `tools`, no duration outlier and no exclusion
  (`exit=0`, `proof=speed`). Before it, `ghog single` on
  `test_managed_transition`, every `test_version_*` leaf and the Maven and npm
  source leaves passed 632 tests, and the red run stopped at collection on the
  missing `managed_evidence` module.
- Static checks: `ghog check` (ruff, pyright strict, ty, radon, vulture, the
  big-file gate, the Markdown check and end-of-file) passes in that walk;
  `markdown-check` and cSpell report nothing on the changed validation plan.
- Coverage: 100 percent line coverage of `tools`, with no pragma added. The
  `test_managed_transition/` folder alone reaches every line of
  `managed_evidence.py` and `managed_transition.py`; the version modules keep
  their own suites, and the new cross-domain file reaches the version source
  check that fails after a successful read-back.
- Architecture: the shared modules import no domain code: `managed_evidence`
  imports `managed_files` only, `managed_transition` adds the production
  defaults of its ports and `FileView` from the standard-library-only shared
  model `sources.model`. Order, messages, target text and verification come
  from the caller.
- Performance: one pass each for evidence, writes, read-back and restoration,
  dictionary lookups for actions and copies, one listing of the artifact home
  tested against two prefixes; no new sort, an unreadable directory's names
  are kept in listing order.
- Feature integrity: every existing `test_version_*` file is unchanged and
  passes; two manifests the version encoder wrote before the extraction are
  fixed bytes that the new decoder reads and the version layer writes back
  unchanged; version messages keep their words.
- Line counts: every file stays under 550 lines (`managed_evidence.py` 450,
  `managed_transition.py` 457); the estimates exceeded are recorded as
  variance.

### Implementation report for step 2 changelog-management (round 1)

Step 2 extracts item 2's evidence and restoration into two shared modules,
extends them from replacement to creation and deletion, and keeps the version
domain on top of them with its names, bytes and messages unchanged.

- `tools/release_workflow/managed_evidence.py` (new): `EvidenceDomain(name,
  prefix)` with `VERSION_DOMAIN` and `CHANGELOG_DOMAIN`, the only place the
  two prefixes are spelled. `FileAction` (`create`, `replace`, `delete`);
  `EvidenceFile.action` defaults to `replace` and its JSON entry carries
  `action` after the four item 2 members only for a create or a delete.
  Decoding keeps item 2's refusals and refuses an unknown action, an explicit
  `replace`, a create recorded as existing or with a copy, and a delete without
  an existing original and its copy. `evidence_files(root, captures, actions)`
  takes any capture with a path and its bytes (`Captured` protocol, `Capture`
  record). `allocate(..., domain, attempts)`. `find_all_evidence(declaration,
  *, domains)` lists the home once for both prefixes; each `EvidenceEntry`
  names its `domain`, and an unreadable one keeps `held`, the names its
  directory holds in listing order, or `None` when it cannot be listed.
- `tools/release_workflow/managed_transition.py` (new): `PlannedWrite(path,
  action, captured, new)` refuses bytes contradicting its action.
  `TransitionCall(prepared, domain, owner, target, ports)`, `ManagedDomain(
  evidence, restored, applied)`. `apply_writes(call, writes, *, verify,
  captures=None)`: evidence first; each path compared with its captured bytes
  or absence just before it is created, replaced or deleted through the
  managed-write boundary; one fresh read-back view requiring planned bytes or
  absence, handed to the domain's `verify`; then `complete`. Standalone
  evidence is deleted; lifecycle evidence is kept with a `RestoreHandle`.
  Restoration runs in reverse, removing created files and writing back
  replaced and deleted ones, verifies in a fresh view, and returns status 1 or
  3, naming each unrestored path with its retained copy or as a file the
  transition created. `check_leftover(declaration, owner, ports)` (design
  decision Q31) removes completed standalone residue of either domain with a
  notice and stops with status 2 on any other evidence its owner does not
  hold, naming the directory, owner, state and write set, the paths still
  unrestored for `restoration-incomplete`, or the files an unreadable
  directory holds. The ports, outcomes, error, lifecycle ownership and lock
  protocols moved here from `version_transition.py`.
- `tools/release_workflow/version_evidence.py`: keeps `EVIDENCE_PREFIX` and
  `ATTEMPT_LIMIT`, re-exports every shared name, and wraps `allocate(prepared,
  now, pid, *, attempts)` and `find_evidence(declaration)` (version entries
  only).
- `tools/release_workflow/version_transition.py`: keeps the plan, the order
  (path order, `version.txt` last), `TransitionResult`, the lifecycle checks
  and the lock handling; calls `check_leftover`, then `apply_writes` with the
  version domain, its messages, its source check over the read-back view, and
  `captures` set to every participating file captured, so the manifest lists
  the same files as before.
- `tools/release_workflow/versions.py`: read commands warn about evidence of
  both prefixes, naming its domain.
- `tools/release_workflow/__init__.py`: docstring names the shared modules.
- Tests: `managed_transition_support.py` (recording ports, design-order write
  set, changelog manifest builder); `test_managed_transition/` with
  `test_managed_evidence_tdd.py`, `test_managed_transition_tdd.py` and
  `test_managed_transition_restore_tdd.py`;
  `test_version_transition/test_version_cross_domain_tdd.py`.
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: Step 2
  recorded as implemented, with line counts and checks.

Recorded choices beside the plan's text: `apply_writes` takes one
`TransitionCall` instead of the plan's flat parameter list (the project allows
five arguments per function), with `captures` for the version domain's
manifest; `ManagedDomain` carries each domain's restored and applied messages;
the shared read-back view is the one the domain check receives, so the version
tests keep one file view per phase; and the read-back failure starts with
`verification failed`, so item 2's tampered-write test passes unchanged while
the version source check keeps its own test in the new cross-domain file. The
test support module is an addition to the plan's file list.

Writer notes: `.reviews/a.changelog-management.step2.journal.md` and
`.reviews/a.changelog-management.step2.handoff.md`.

### Change summary for step 2 changelog-management (round 1)

Staged paths (13), grouped in the root `a.commit` from least to most
dependent:

1. `feat(release): share evidence across two prefixes`:
   `tools/release_workflow/managed_evidence.py`,
   `tools/release_workflow/version_evidence.py`
2. `feat(release): share the managed-file transition`:
   `tools/release_workflow/managed_transition.py`,
   `tools/release_workflow/version_transition.py`,
   `tools/release_workflow/versions.py`, `tools/release_workflow/__init__.py`
3. `test(release): cover the shared transition`:
   `tests/unit/tools/release_workflow/managed_transition_support.py`,
   `tests/unit/tools/release_workflow/test_managed_transition/__init__.py`,
   `tests/unit/tools/release_workflow/test_managed_transition/test_managed_evidence_tdd.py`,
   `tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_tdd.py`,
   `tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_restore_tdd.py`,
   `tests/unit/tools/release_workflow/test_version_transition/test_version_cross_domain_tdd.py`
4. `docs(changelog-management): record step 2 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Group 1 leaves the former `version_transition.py` working over the re-exported
names, so each commit imports cleanly. `commit-plan-check.bat --format json`
reports the plan ready (exit 0).

### Writer response for step 2 changelog-management (round 1)

Writer response:

First round of this exchange: no earlier feedback to accept or dispute.

### Reviewer focus for step 2 changelog-management (round 1)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-2-round-1 -->

## Round 1 by human - Step 2 - escalation

- Recorded: 2026-12-06T21:59:39+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Implementation step: 2
- Outcome: escalation

exchange was abandoned while waiting for reviewer

<!-- review-entry-id: escalation-round-1 -->

## Round 1 by human - Step 2 - human-reclaim

- Recorded: 2026-12-06T23:05:34+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Implementation step: 2
- Outcome: human-reclaim

Human decision (2026-12-06, after the round 1 wait stopped): the escalation is
a stopped handoff, not a failure. The round 1 request was published at
18:59 and the reviewer never picked it up; the three-hour wait ended without
an answer. The request, the staged work and the transcript are unchanged.
Round 1 goes back to the reviewer as published, and the requestor waits again.

<!-- review-entry-id: human-reclaim-round-1 -->

## Round 1 by reviewer - Step 2

- Recorded: 2026-12-06T23:11:33+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 2
- Outcome: answer

### Assessed index identity for step 2 changelog-management (exchange 1) (round 1)

Baseline index tree: 5797c4c96aed9249d3f768a7d33ab99bd8de1162

Assessed index tree: 8a073aaee1a731d30781267e16abed83f83604f9

### Implementation check for step 2 changelog-management (exchange 1) (round 1)

Result:

No. Step 2 has NOT been fully implemented.

The shared transition records both domains, runs verification before completion, and restores in reverse. The staged code leaves two recovery gaps and two version API regressions.

Validation plan effects:

Updated and staged only the Step 2 verdict, missing work, test assessment and compatibility notes.

### Pre-repair mandatory checks and coverage for step 2 changelog-management (exchange 1) (round 1)

The requestor reports 8,472 passing tests and 100% line coverage over `tools`. Static review of the affected tests established the gaps below. The reviewer did not repeat the walk.

### Resolved validation set and sources for step 2 changelog-management (exchange 1) (round 1)

`ghog day --full=speed --whole-suite` from the project default and the whole-suite scope bound to this round.

### Resolver drift and direction for step 2 changelog-management (exchange 1) (round 1)

The current scope command returns the same command as the request. There are no added or removed commands.

### Repository state around validation for step 2 changelog-management (exchange 1) (round 1)

The request and baseline index trees matched. The comparison lists only the Step 2 validation document and its index change. The umbrella digest matched before and after.

### Repair inventory for step 2 changelog-management (exchange 1) (round 1)

Repairs made:

- Review metadata only. Updated the Step 2 assessment and missing work.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

### Commit plan assessment for step 2 changelog-management (exchange 1) (round 1)

The independent checker returned `state=valid`, `ready=true`, exit 0 and zero diagnostics on receipt. Its four groups covered all 13 staged paths in this order.

1. `feat(release): share evidence across two prefixes` covers `tools/release_workflow/managed_evidence.py`, `tools/release_workflow/version_evidence.py`.
2. `feat(release): share the managed-file transition` covers `tools/release_workflow/managed_transition.py`, `tools/release_workflow/version_transition.py`, `tools/release_workflow/versions.py`, `tools/release_workflow/__init__.py`.
3. `test(release): cover the shared transition` covers `tests/unit/tools/release_workflow/managed_transition_support.py`, `tests/unit/tools/release_workflow/test_managed_transition/__init__.py`, `tests/unit/tools/release_workflow/test_managed_transition/test_managed_evidence_tdd.py`, `tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_tdd.py`, `tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_restore_tdd.py`, `tests/unit/tools/release_workflow/test_version_transition/test_version_cross_domain_tdd.py`.
4. `docs(changelog-management): record step 2 validation` covers `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`.

The documentation message should be refreshed when the fixes are staged, since its body describes a passing assessment.

### Findings and boundaries for step 2 changelog-management (exchange 1) (round 1)

Unresolved findings:

- `managed_transition._write` publishes CREATE through `replace_bytes`. Between the absence check and publication, another process can create the destination. `os.replace` overwrites those bytes and rollback can then remove the file. Use create-if-absent publication and cover a collision at publication time. The existing test changes the destination before the absence check.
- `apply_writes` accepts `captures` as a replacement for the write-derived originals. A missing capture allows a replacement or deletion without a retained copy. If restoration fails, `_unrestored` indexes the missing copy and raises `KeyError` instead of returning status 3. Validate complete, unique coverage of writes and matching original bytes before allocating evidence, retaining the version inventory order and unchanged entries.
- The version lifecycle handle now returns `ManagedResult` from `restore()`. A caller reading the formerly documented `TransitionResult.changes` gets an `AttributeError`. Preserve the version result at the version boundary and assert its type and empty change set on restoration.
- `version_evidence.EvidenceEntry` now requires `domain` before `manifest` and drops `empty`. Existing construction with `(path, manifest)` fails, and readers of `find_evidence` lose `.empty`. Preserve both interfaces in the version layer and cover direct construction and scanned empty residue.

Boundary-crossing work: None.

### Writer instructions for step 2 changelog-management (exchange 1) (round 1)

Correct the four items in the Step 2 missing-work list, add focused regression coverage, refresh the validation record and commit messages, then publish the revised step for review.

### Decision rationale for step 2 changelog-management (exchange 1) (round 1)

Identity and staged attribution pass. The received commit plan passes its mechanical check. Implementation completeness, behavioral test coverage and the unresolved-findings check block the recommendation.

### Final reviewer decision for step 2 changelog-management (exchange 1) (round 1)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-2-round-1 -->

## Round 2 by requestor - Step 2

- Recorded: 2026-12-06T23:39:13+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 2
- Outcome: request

### Review identity for step 2 changelog-management (round 2)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 2
Review round: 2

### Code review evidence for step 2 changelog-management (round 2)

request_index_tree: 2f9215bc19aab255b572ed06098a9f722e41f9cf
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): share evidence across two prefixes
group 1 path: tools/release_workflow/managed_evidence.py
group 1 path: tools/release_workflow/version_evidence.py
group 2: feat(release): share the managed-file transition
group 2 path: tools/release_workflow/managed_files.py
group 2 path: tools/release_workflow/managed_transition.py
group 2 path: tools/release_workflow/version_transition.py
group 2 path: tools/release_workflow/versions.py
group 2 path: tools/release_workflow/__init__.py
group 3: test(release): cover the shared transition
group 3 path: tests/unit/tools/release_workflow/managed_transition_support.py
group 3 path: tests/unit/tools/release_workflow/test_managed_transition/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_managed_transition/test_managed_evidence_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_restore_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_version_transition/test_version_cross_domain_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_managed_files/test_managed_files_tdd.py
group 4: docs(changelog-management): record step 2 validation
group 4 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/managed_transition_support.py
staged path: tests/unit/tools/release_workflow/test_managed_files/test_managed_files_tdd.py
staged path: tests/unit/tools/release_workflow/test_managed_transition/__init__.py
staged path: tests/unit/tools/release_workflow/test_managed_transition/test_managed_evidence_tdd.py
staged path: tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_restore_tdd.py
staged path: tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_tdd.py
staged path: tests/unit/tools/release_workflow/test_version_transition/test_version_cross_domain_tdd.py
staged path: tools/release_workflow/__init__.py
staged path: tools/release_workflow/managed_evidence.py
staged path: tools/release_workflow/managed_files.py
staged path: tools/release_workflow/managed_transition.py
staged path: tools/release_workflow/version_evidence.py
staged path: tools/release_workflow/version_transition.py
staged path: tools/release_workflow/versions.py
```

### Validation scope for step 2 changelog-management (round 2)

Validation scope: the whole suite.

### Requestor assessment for step 2 changelog-management (round 2)

Step 2 is fully implemented: every deliverable the plan lists for it is in
the staged work, the four round 1 findings are repaired with regression
tests, and the validation plan's Step 2 section says so with its evidence.

- Tests: `ghog day --full=speed --whole-suite`, the command
  `pw scope day --full=speed` resolves for this effort, reports 8481 tests
  passing, coverage 100 over `tools`, no duration outlier and no exclusion
  (`exit=0`, `proof=speed`, ended 2026-12-06T23:33:47+01:00). Before it,
  `ghog single` on `test_managed_transition`, `test_managed_files` and the
  `test_version_transition`, `test_version_evidence` and
  `test_version_commands` leaves passed 253 tests.
- Static checks: `ghog check` (ruff, pyright strict, ty, radon, vulture, the
  big-file gate, the Markdown check and end-of-file) passes in that walk;
  `markdown-check` and cSpell report nothing on the changed validation plan.
- Coverage: 100 percent line coverage of `tools`, with no pragma added. The
  new lines (`create_bytes`, `_recorded`, `_collision`, `_publish`, the
  version `RestoreHandle` and `EvidenceEntry`) are reached by the round 1
  regression tests.
- Architecture: the create-only publication lives in `managed_files`, item
  1's write boundary, beside `replace_bytes`, and reaches the transition
  through the `create` port. The shared modules still import no domain code.
- Performance: the capture check is one dictionary of originals and one set
  of written paths; no new sort, every pass stays O(n).
- Feature integrity: every existing `test_version_*` file is unchanged and
  passes; the version restore handle again returns a `TransitionResult`, and
  `find_evidence` again returns `EvidenceEntry(path, manifest, empty)`.
- Line counts: every file stays under 550 lines (`managed_transition.py`
  499, `managed_evidence.py` 450).

### Implementation report for step 2 changelog-management (round 2)

Step 2 extracts item 2's evidence and restoration into two shared modules,
extends them from replacement to creation and deletion, and keeps the version
domain on top of them with its names, bytes and messages unchanged.

- `tools/release_workflow/managed_evidence.py` (new): `EvidenceDomain(name,
  prefix)` with `VERSION_DOMAIN` and `CHANGELOG_DOMAIN`, the only place the
  two prefixes are spelled. `FileAction` (`create`, `replace`, `delete`);
  `EvidenceFile.action` defaults to `replace` and its JSON entry carries
  `action` after the four item 2 members only for a create or a delete.
  Decoding keeps item 2's refusals and refuses an unknown action, an explicit
  `replace`, a create recorded as existing or with a copy, and a delete without
  an existing original and its copy. `evidence_files(root, captures, actions)`
  takes any capture with a path and its bytes (`Captured` protocol, `Capture`
  record). `allocate(..., domain, attempts)`. `find_all_evidence(declaration,
  *, domains)` lists the home once for both prefixes; each `EvidenceEntry`
  names its `domain`, and an unreadable one keeps `held`, the names its
  directory holds in listing order, or `None` when it cannot be listed.
- `tools/release_workflow/managed_transition.py` (new): `PlannedWrite(path,
  action, captured, new)` refuses bytes contradicting its action.
  `TransitionCall(prepared, domain, owner, target, ports)`, `ManagedDomain(
  evidence, restored, applied)`. `apply_writes(call, writes, *, verify,
  captures=None)`: evidence first; each path compared with its captured bytes
  or absence just before it is created, replaced or deleted through the
  managed-write boundary; one fresh read-back view requiring planned bytes or
  absence, handed to the domain's `verify`; then `complete`. Standalone
  evidence is deleted; lifecycle evidence is kept with a `RestoreHandle`.
  Restoration runs in reverse, removing created files and writing back
  replaced and deleted ones, verifies in a fresh view, and returns status 1 or
  3, naming each unrestored path with its retained copy or as a file the
  transition created. `check_leftover(declaration, owner, ports)` (design
  decision Q31) removes completed standalone residue of either domain with a
  notice and stops with status 2 on any other evidence its owner does not
  hold, naming the directory, owner, state and write set, the paths still
  unrestored for `restoration-incomplete`, or the files an unreadable
  directory holds. The ports, outcomes, error, lifecycle ownership and lock
  protocols moved here from `version_transition.py`.
- `tools/release_workflow/version_evidence.py`: keeps `EVIDENCE_PREFIX` and
  `ATTEMPT_LIMIT`, re-exports every shared name, and wraps `allocate(prepared,
  now, pid, *, attempts)` and `find_evidence(declaration)` (version entries
  only).
- `tools/release_workflow/version_transition.py`: keeps the plan, the order
  (path order, `version.txt` last), `TransitionResult`, the lifecycle checks
  and the lock handling; calls `check_leftover`, then `apply_writes` with the
  version domain, its messages, its source check over the read-back view, and
  `captures` set to every participating file captured, so the manifest lists
  the same files as before.
- `tools/release_workflow/versions.py`: read commands warn about evidence of
  both prefixes, naming its domain.
- `tools/release_workflow/__init__.py`: docstring names the shared modules.
- Tests: `managed_transition_support.py` (recording ports, design-order write
  set, changelog manifest builder); `test_managed_transition/` with
  `test_managed_evidence_tdd.py`, `test_managed_transition_tdd.py` and
  `test_managed_transition_restore_tdd.py`;
  `test_version_transition/test_version_cross_domain_tdd.py`.
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: Step 2
  recorded as implemented, with line counts and checks.

Round 1 repairs:

- `tools/release_workflow/managed_files.py`: `create_bytes(target, content)`
  publishes a new file only while its path is absent (non-replacing
  `os.rename`, as the operation lock does) and raises
  `DestinationExistsError`, leaving the existing file and no temporary.
- `tools/release_workflow/managed_transition.py`: `TransitionPorts.create`
  (default `create_bytes`); `_publish` sends a creation through it, and a
  collision at publication gives the `appeared since it was captured as
  absent` message without adding the path to the written list. `_recorded`
  runs before any evidence: one capture per write with the bytes or absence
  it was planned from, and no repeated path, else `ValueError`.
- `tools/release_workflow/version_transition.py`: `RestoreHandle` wraps the
  shared handle; `restore()` returns a `TransitionResult` with no change.
- `tools/release_workflow/version_evidence.py`: `EvidenceEntry(path,
  manifest, empty=False)` in item 2's shape over the shared entry;
  `find_evidence` returns it.
- Tests: a file appearing at publication, the capture check, the default
  `create` port, the version handle result and the version entry shape, plus
  `test_managed_files/test_managed_files_tdd.py` for `create_bytes`.

Recorded choices beside the plan's text: `apply_writes` takes one
`TransitionCall` instead of the plan's flat parameter list (the project allows
five arguments per function), with `captures` for the version domain's
manifest; `ManagedDomain` carries each domain's restored and applied messages;
the shared read-back view is the one the domain check receives, so the version
tests keep one file view per phase; and the read-back failure starts with
`verification failed`, so item 2's tampered-write test passes unchanged while
the version source check keeps its own test in the new cross-domain file. The
test support module and the `managed_files.py` addition are beside the plan's
file list.

Writer notes: `.reviews/a.changelog-management.step2.journal.md` and
`.reviews/a.changelog-management.step2.handoff.md`.

### Change summary for step 2 changelog-management (round 2)

Staged paths (15), grouped in the root `a.commit` from least to most
dependent:

1. `feat(release): share evidence across two prefixes`:
   `tools/release_workflow/managed_evidence.py`,
   `tools/release_workflow/version_evidence.py`
2. `feat(release): share the managed-file transition`:
   `tools/release_workflow/managed_files.py`,
   `tools/release_workflow/managed_transition.py`,
   `tools/release_workflow/version_transition.py`,
   `tools/release_workflow/versions.py`, `tools/release_workflow/__init__.py`
3. `test(release): cover the shared transition`:
   `tests/unit/tools/release_workflow/managed_transition_support.py`,
   `tests/unit/tools/release_workflow/test_managed_transition/__init__.py`,
   `tests/unit/tools/release_workflow/test_managed_transition/test_managed_evidence_tdd.py`,
   `tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_tdd.py`,
   `tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_restore_tdd.py`,
   `tests/unit/tools/release_workflow/test_version_transition/test_version_cross_domain_tdd.py`,
   `tests/unit/tools/release_workflow/test_managed_files/test_managed_files_tdd.py`
4. `docs(changelog-management): record step 2 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Group 1 leaves the former `version_transition.py` working over the re-exported
names and item 2's `EvidenceEntry`, so each commit imports cleanly; the
create-only publication is in group 2 with the transition that uses it. Since
round 1, the documentation message names the round 1 repairs. `commit-plan-check.bat --format json`
reports the plan ready (exit 0).

### Human guidance and writer response for step 2 changelog-management (round 2)

Human guidance:

Human decision (2026-12-06, after the round 1 wait stopped): the escalation is
a stopped handoff, not a failure. The round 1 request was published at
18:59 and the reviewer never picked it up; the three-hour wait ended without
an answer. The request, the staged work and the transcript are unchanged.
Round 1 goes back to the reviewer as published, and the requestor waits again.

Writer response:

All four round 1 findings are accepted and repaired, each with a regression
test. Nothing is disputed.

1. Creation could overwrite a file appearing after the absence check.
   `managed_files.create_bytes` now publishes a new file only while its path
   is absent, through the same non-replacing `os.rename` the operation lock
   uses, and raises `DestinationExistsError` otherwise, leaving the existing
   file and no temporary. `TransitionPorts.create` defaults to it and
   `_publish` sends every creation through it. A collision at publication is
   reported as `<path> appeared since it was captured as absent; it keeps the
   other writer's content`; the path is not added to the written list, so the
   restoration never removes it. Tests:
   `test_a_file_appearing_at_publication_keeps_its_content` (the other writer
   runs after the comparison, just before the publication; its bytes survive,
   the earlier root write is restored, no temporary remains) and
   `test_creation_publishes_only_while_the_destination_is_absent` in
   `test_managed_files_tdd.py`.
2. Captures could omit or contradict a write's original. `apply_writes` now
   calls `_recorded` before allocating evidence: each write needs exactly one
   capture holding the bytes or absence it was planned from, and no path may
   repeat in the writes or in the captures; otherwise `ValueError` is raised
   with no evidence and no project write. The given captures keep their
   order, so the version manifest still lists every participating file,
   unchanged ones included. `_unrestored` can therefore always find the copy.
   Test: `test_each_write_needs_one_capture_of_its_original` (omitted,
   conflicting bytes, a capture with bytes for a create, a repeated capture, a
   repeated write).
3. The version restore handle returned `ManagedResult`.
   `version_transition.RestoreHandle` now wraps the shared handle: `restore()`
   returns a `TransitionResult` with an empty `changes` and no handle,
   `discard()` and `evidence` stay. Test:
   `test_the_lifecycle_handle_still_returns_a_version_result` runs
   `set_versions` with lifecycle ownership and checks both types, the empty
   change set, the restored message, the restored bytes and `discard`.
4. `version_evidence.EvidenceEntry` lost its `(path, manifest, empty=False)`
   shape. The version layer has its own `EvidenceEntry` again, with `owner`,
   `kind` and `delete` computed by the shared entry and a `domain` property;
   `find_evidence` returns it and sets `empty` for an empty directory. Test:
   `test_version_entries_keep_their_former_shape` (scan of an empty, an
   unreadable and a complete directory; direct construction with two
   arguments; `delete`).

The validation plan's Step 2 section is back to `Yes` with these repairs, and
the `a.commit` messages are refreshed (the documentation group now names the
round 1 repairs).

### Reviewer focus for step 2 changelog-management (round 2)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-2-round-2 -->

## Round 2 by reviewer - Step 2

- Recorded: 2026-12-06T23:44:26+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 2
- Outcome: answer

### Assessed index identity for step 2 changelog-management (exchange 1) (round 2)

Baseline index tree: 2f9215bc19aab255b572ed06098a9f722e41f9cf

Assessed index tree: e47bf717e0073037cc2d26bb0b2c3b63a7277b3f

### Implementation check for step 2 changelog-management (exchange 1) (round 2)

Result:

No. On Windows, capture validation and retained-copy lookup use different path comparisons. An accepted write can lose its status 3 recovery result. The atomic create and version compatibility regressions from round 1 are covered.

Validation plan effects:

The Step 2 assessment now records No and lists the remaining recovery case. The umbrella digest matched.

### Pre-repair mandatory checks and coverage for step 2 changelog-management (exchange 1) (round 2)

Static review of the staged implementation and regression tests. The requestor reports 8,481 passing tests and 100% line coverage over tools. The reviewer did not repeat that walk.

### Resolved validation set and sources for step 2 changelog-management (exchange 1) (round 2)

`ghog day --full=speed --whole-suite`

### Resolver drift and direction for step 2 changelog-management (exchange 1) (round 2)

None.

### Repository state around validation for step 2 changelog-management (exchange 1) (round 2)

The request and retained baseline matched. The comparison identified only the attributable Step 2 validation document and its staged index change. There were no other tracked or untracked effects. The umbrella digest matched.

### Repair inventory for step 2 changelog-management (exchange 1) (round 2)

Repairs made:

- Review metadata only. Updated the Step 2 assessment and missing work.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

### Commit plan assessment for step 2 changelog-management (exchange 1) (round 2)

The independent commit-plan check returned valid and ready, with four groups covering all 15 staged paths and zero diagnostics. The groups cover evidence, transition implementation, tests, and step validation.

### Findings and boundaries for step 2 changelog-management (exchange 1) (round 2)

Unresolved findings:

- `tools/release_workflow/managed_transition.py:419` looks up the retained copy using the spelling of the write. `_recorded` at line 335 accepts Windows `Path` equality, while `evidence_files` stores the spelling of the capture. A capture named `CHANGELOG.md` therefore passes validation for a write named `changelog.md`, but the two relative strings differ. If restoration of that existing file fails, `_unrestored` raises `KeyError` before status 3 and the `restoration-incomplete` marker. On a lifecycle restore, this can leave the manifest marked `complete`.

Boundary-crossing work: None.

### Human guidance response for step 2 changelog-management (exchange 1) (round 2)

Human guidance:

Human decision (2026-12-06, after the round 1 wait stopped): the escalation is a stopped handoff, not a failure. The round 1 request was published at 18:59 and the reviewer never picked it up; the three-hour wait ended without an answer. The request, the staged work and the transcript are unchanged. Round 1 goes back to the reviewer as published, and the requestor waits again.

Guidance response:

The stopped round 1 handoff was resumed and answered. This assessment applies to the subsequent live round 2 request, occurrence 1, and its verified staged tree.

### Writer instructions for step 2 changelog-management (exchange 1) (round 2)

Use consistent path identity through capture validation and retained-copy lookup. Exercise differently capitalized capture and write names on Windows, force restoration of that file to fail, and assert status 3, the retained-copy diagnostic and the durable incomplete marker. Revalidate and resubmit Step 2.

### Decision rationale for step 2 changelog-management (exchange 1) (round 2)

The 15-path staged plan passes the commit-plan check and the original four examples have regression coverage. The remaining recovery defect prevents the required incomplete-restoration outcome.

### Final reviewer decision for step 2 changelog-management (exchange 1) (round 2)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-2-round-2 -->

## Round 3 by requestor - Step 2

- Recorded: 2026-12-07T00:04:40+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 2
- Outcome: request

### Review identity for step 2 changelog-management (round 3)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 2
Review round: 3

### Code review evidence for step 2 changelog-management (round 3)

request_index_tree: 98a6dd8fb43769ae2a620960f3cd8faaebad4f09
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): share evidence across two prefixes
group 1 path: tools/release_workflow/managed_evidence.py
group 1 path: tools/release_workflow/version_evidence.py
group 2: feat(release): share the managed-file transition
group 2 path: tools/release_workflow/managed_files.py
group 2 path: tools/release_workflow/managed_transition.py
group 2 path: tools/release_workflow/version_transition.py
group 2 path: tools/release_workflow/versions.py
group 2 path: tools/release_workflow/__init__.py
group 3: test(release): cover the shared transition
group 3 path: tests/unit/tools/release_workflow/managed_transition_support.py
group 3 path: tests/unit/tools/release_workflow/test_managed_transition/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_managed_transition/test_managed_evidence_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_restore_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_version_transition/test_version_cross_domain_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_managed_files/test_managed_files_tdd.py
group 4: docs(changelog-management): record step 2 validation
group 4 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/managed_transition_support.py
staged path: tests/unit/tools/release_workflow/test_managed_files/test_managed_files_tdd.py
staged path: tests/unit/tools/release_workflow/test_managed_transition/__init__.py
staged path: tests/unit/tools/release_workflow/test_managed_transition/test_managed_evidence_tdd.py
staged path: tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_restore_tdd.py
staged path: tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_tdd.py
staged path: tests/unit/tools/release_workflow/test_version_transition/test_version_cross_domain_tdd.py
staged path: tools/release_workflow/__init__.py
staged path: tools/release_workflow/managed_evidence.py
staged path: tools/release_workflow/managed_files.py
staged path: tools/release_workflow/managed_transition.py
staged path: tools/release_workflow/version_evidence.py
staged path: tools/release_workflow/version_transition.py
staged path: tools/release_workflow/versions.py
```

### Validation scope for step 2 changelog-management (round 3)

Validation scope: the whole suite.

### Requestor assessment for step 2 changelog-management (round 3)

Step 2 is fully implemented: every deliverable the plan lists for it is in
the staged work, the four round 1 findings and the round 2 finding are
repaired with regression tests, and the validation plan's Step 2 section says so with its evidence.

- Tests: `ghog day --full=speed --whole-suite`, the command
  `pw scope day --full=speed` resolves for this effort, reports 8483 tests
  passing, coverage 100 over `tools`, no duration outlier and no exclusion
  (`exit=0`, `proof=speed`, ended 2026-12-07T00:02:09+01:00). Before it,
  `ghog single` on `test_managed_transition` and the
  `test_version_transition` and `test_version_evidence` leaves passed 198
  tests.
- Static checks: `ghog check` (ruff, pyright strict, ty, radon, vulture, the
  big-file gate, the Markdown check and end-of-file) passes in that walk;
  `markdown-check` and cSpell report nothing on the changed validation plan.
- Coverage: 100 percent line coverage of `tools`, with no pragma added. The
  new lines (`create_bytes`, `_recorded`, `_collision`, `_publish`, the
  version `RestoreHandle` and `EvidenceEntry`, the path-keyed copy lookup)
  are reached by the round 1 and round 2 regression tests.
- Architecture: the create-only publication lives in `managed_files`, item
  1's write boundary, beside `replace_bytes`, and reaches the transition
  through the `create` port. The shared modules still import no domain code.
- Performance: the capture check is one dictionary of originals and one set
  of written paths; no new sort, every pass stays O(n).
- Feature integrity: every existing `test_version_*` file is unchanged and
  passes; the version restore handle again returns a `TransitionResult`, and
  `find_evidence` again returns `EvidenceEntry(path, manifest, empty)`.
- Line counts: every file stays under 550 lines (`managed_transition.py`
  502, `managed_evidence.py` 450).

### Implementation report for step 2 changelog-management (round 3)

Step 2 extracts item 2's evidence and restoration into two shared modules,
extends them from replacement to creation and deletion, and keeps the version
domain on top of them with its names, bytes and messages unchanged.

- `tools/release_workflow/managed_evidence.py` (new): `EvidenceDomain(name,
  prefix)` with `VERSION_DOMAIN` and `CHANGELOG_DOMAIN`, the only place the
  two prefixes are spelled. `FileAction` (`create`, `replace`, `delete`);
  `EvidenceFile.action` defaults to `replace` and its JSON entry carries
  `action` after the four item 2 members only for a create or a delete.
  Decoding keeps item 2's refusals and refuses an unknown action, an explicit
  `replace`, a create recorded as existing or with a copy, and a delete without
  an existing original and its copy. `evidence_files(root, captures, actions)`
  takes any capture with a path and its bytes (`Captured` protocol, `Capture`
  record). `allocate(..., domain, attempts)`. `find_all_evidence(declaration,
  *, domains)` lists the home once for both prefixes; each `EvidenceEntry`
  names its `domain`, and an unreadable one keeps `held`, the names its
  directory holds in listing order, or `None` when it cannot be listed.
- `tools/release_workflow/managed_transition.py` (new): `PlannedWrite(path,
  action, captured, new)` refuses bytes contradicting its action.
  `TransitionCall(prepared, domain, owner, target, ports)`, `ManagedDomain(
  evidence, restored, applied)`. `apply_writes(call, writes, *, verify,
  captures=None)`: evidence first; each path compared with its captured bytes
  or absence just before it is created, replaced or deleted through the
  managed-write boundary; one fresh read-back view requiring planned bytes or
  absence, handed to the domain's `verify`; then `complete`. Standalone
  evidence is deleted; lifecycle evidence is kept with a `RestoreHandle`.
  Restoration runs in reverse, removing created files and writing back
  replaced and deleted ones, verifies in a fresh view, and returns status 1 or
  3, naming each unrestored path with its retained copy or as a file the
  transition created. `check_leftover(declaration, owner, ports)` (design
  decision Q31) removes completed standalone residue of either domain with a
  notice and stops with status 2 on any other evidence its owner does not
  hold, naming the directory, owner, state and write set, the paths still
  unrestored for `restoration-incomplete`, or the files an unreadable
  directory holds. The ports, outcomes, error, lifecycle ownership and lock
  protocols moved here from `version_transition.py`.
- `tools/release_workflow/version_evidence.py`: keeps `EVIDENCE_PREFIX` and
  `ATTEMPT_LIMIT`, re-exports every shared name, and wraps `allocate(prepared,
  now, pid, *, attempts)` and `find_evidence(declaration)` (version entries
  only).
- `tools/release_workflow/version_transition.py`: keeps the plan, the order
  (path order, `version.txt` last), `TransitionResult`, the lifecycle checks
  and the lock handling; calls `check_leftover`, then `apply_writes` with the
  version domain, its messages, its source check over the read-back view, and
  `captures` set to every participating file captured, so the manifest lists
  the same files as before.
- `tools/release_workflow/versions.py`: read commands warn about evidence of
  both prefixes, naming its domain.
- `tools/release_workflow/__init__.py`: docstring names the shared modules.
- Tests: `managed_transition_support.py` (recording ports, design-order write
  set, changelog manifest builder); `test_managed_transition/` with
  `test_managed_evidence_tdd.py`, `test_managed_transition_tdd.py` and
  `test_managed_transition_restore_tdd.py`;
  `test_version_transition/test_version_cross_domain_tdd.py`.
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: Step 2
  recorded as implemented, with line counts and checks.

Round 1 repairs:

- `tools/release_workflow/managed_files.py`: `create_bytes(target, content)`
  publishes a new file only while its path is absent (non-replacing
  `os.rename`, as the operation lock does) and raises
  `DestinationExistsError`, leaving the existing file and no temporary.
- `tools/release_workflow/managed_transition.py`: `TransitionPorts.create`
  (default `create_bytes`); `_publish` sends a creation through it, and a
  collision at publication gives the `appeared since it was captured as
  absent` message without adding the path to the written list. `_recorded`
  runs before any evidence: one capture per write with the bytes or absence
  it was planned from, and no repeated path, else `ValueError`.
- `tools/release_workflow/version_transition.py`: `RestoreHandle` wraps the
  shared handle; `restore()` returns a `TransitionResult` with no change.
- `tools/release_workflow/version_evidence.py`: `EvidenceEntry(path,
  manifest, empty=False)` in item 2's shape over the shared entry;
  `find_evidence` returns it.
- Tests: a file appearing at publication, the capture check, the default
  `create` port, the version handle result and the version entry shape, plus
  `test_managed_files/test_managed_files_tdd.py` for `create_bytes`.

Round 2 repair:

- `tools/release_workflow/managed_transition.py`: `_unrestored` keys the
  retained copies by path (`root / <recorded path>`), the identity
  `_recorded` uses, so a Windows capture and its write spelled with other
  capitals still give status 3 with the copy named and the manifest marked
  `restoration-incomplete`.
- Test: `test_a_capture_spelled_with_other_capitals_still_names_its_retained_copy`
  in `test_managed_transition_restore_tdd.py`, standalone and lifecycle.

Recorded choices beside the plan's text: `apply_writes` takes one
`TransitionCall` instead of the plan's flat parameter list (the project allows
five arguments per function), with `captures` for the version domain's
manifest; `ManagedDomain` carries each domain's restored and applied messages;
the shared read-back view is the one the domain check receives, so the version
tests keep one file view per phase; and the read-back failure starts with
`verification failed`, so item 2's tampered-write test passes unchanged while
the version source check keeps its own test in the new cross-domain file. The
test support module and the `managed_files.py` addition are beside the plan's
file list.

Writer notes: `.reviews/a.changelog-management.step2.journal.md` and
`.reviews/a.changelog-management.step2.handoff.md`.

### Change summary for step 2 changelog-management (round 3)

Staged paths (15), grouped in the root `a.commit` from least to most
dependent:

1. `feat(release): share evidence across two prefixes`:
   `tools/release_workflow/managed_evidence.py`,
   `tools/release_workflow/version_evidence.py`
2. `feat(release): share the managed-file transition`:
   `tools/release_workflow/managed_files.py`,
   `tools/release_workflow/managed_transition.py`,
   `tools/release_workflow/version_transition.py`,
   `tools/release_workflow/versions.py`, `tools/release_workflow/__init__.py`
3. `test(release): cover the shared transition`:
   `tests/unit/tools/release_workflow/managed_transition_support.py`,
   `tests/unit/tools/release_workflow/test_managed_transition/__init__.py`,
   `tests/unit/tools/release_workflow/test_managed_transition/test_managed_evidence_tdd.py`,
   `tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_tdd.py`,
   `tests/unit/tools/release_workflow/test_managed_transition/test_managed_transition_restore_tdd.py`,
   `tests/unit/tools/release_workflow/test_version_transition/test_version_cross_domain_tdd.py`,
   `tests/unit/tools/release_workflow/test_managed_files/test_managed_files_tdd.py`
4. `docs(changelog-management): record step 2 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Group 1 leaves the former `version_transition.py` working over the re-exported
names and item 2's `EvidenceEntry`, so each commit imports cleanly; the
create-only publication is in group 2 with the transition that uses it. Since
round 1, the documentation message names the round 1 and round 2 repairs,
and the transition message names the path-keyed copy lookup. `commit-plan-check.bat --format json`
reports the plan ready (exit 0).

### Human guidance and writer response for step 2 changelog-management (round 3)

Human guidance:

Human decision (2026-12-06, after the round 1 wait stopped): the escalation is
a stopped handoff, not a failure. The round 1 request was published at
18:59 and the reviewer never picked it up; the three-hour wait ended without
an answer. The request, the staged work and the transcript are unchanged.
Round 1 goes back to the reviewer as published, and the requestor waits again.

Writer response:

The round 2 finding is accepted and repaired with a regression test. Nothing
is disputed.

- Capture validation and the retained-copy lookup used different path
  identities. `_recorded` matches a write with its capture by `Path`
  equality, which on Windows ignores capitals, while `_unrestored` looked the
  copy up by the write's relative text. `_unrestored` now keys the copies by
  path, `root / <recorded path>`, the same identity `_recorded` uses, so a
  capture spelled `CHANGELOG.md` covering a write spelled `changelog.md`
  still names its copy. Test:
  `test_a_capture_spelled_with_other_capitals_still_names_its_retained_copy`
  in `test_managed_transition_restore_tdd.py`, for a standalone run (domain
  check forced to fail, then the put-back of that file forced to fail) and
  for a lifecycle restore handle (put-back forced to fail). Both assert
  status 3, the diagnostic `<write path> was not restored; its original is
  retained at <evidence>/original.1`, the copy's bytes, and a manifest on
  disk marked `restoration-incomplete` that records the capture's spelling.

The validation plan's Step 2 section is back to `Yes` with this repair, and
the `a.commit` messages name it.

Two full walks before the green one stopped on CPU-budget overruns of tests
this step does not touch (`test_release_history_tdd.py`, Step 1, 0.156s
against 0.100s, and
`test_audit_declarations_tdd.py::test_an_inherited_class_permission_is_invalid`,
0.109s against 0.100s, which ghog reports as passing in focus and failing
only under the full suite's load). Each passed its focused rerun, and the
third walk passed with no outlier.

### Reviewer focus for step 2 changelog-management (round 3)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-2-round-3 -->

## Round 3 by reviewer - Step 2

- Recorded: 2026-12-07T00:06:40+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 2
- Outcome: answer

### Assessed index identity for step 2 changelog-management (exchange 1) (round 3)

Baseline index tree: 98a6dd8fb43769ae2a620960f3cd8faaebad4f09

Assessed index tree: 98a6dd8fb43769ae2a620960f3cd8faaebad4f09

### Implementation check for step 2 changelog-management (exchange 1) (round 3)

Result:

Yes. Step 2 implements the shared evidence and ordered write, verification, and restoration behavior. The version layer preserves its public contracts. The round 3 change uses Windows Path equality for both capture validation and retained-copy lookup. The standalone and lifecycle regression cases check status 3, the exact retained-copy diagnostic, original bytes and the on-disk incomplete marker.

Validation plan effects:

The staged Step 2 validation already records Yes, the repair and its evidence. The umbrella digest matched.

### Pre-repair mandatory checks and coverage for step 2 changelog-management (exchange 1) (round 3)

The reviewer inspected the staged patch and both new recovery cases. The requestor reports 8,483 passing tests and 100% line coverage over tools in the final whole-suite speed run, plus 198 passing focused tests. Two earlier suite timings exceeded their budgets and passed in focus and in the final walk. The reviewer did not repeat the test runs.

### Resolved validation set and sources for step 2 changelog-management (exchange 1) (round 3)

`ghog day --full=speed --whole-suite`

### Resolver drift and direction for step 2 changelog-management (exchange 1) (round 3)

None.

### Repository state around validation for step 2 changelog-management (exchange 1) (round 3)

The request, baseline and assessed tree matched at `98a6dd8fb43769ae2a620960f3cd8faaebad4f09`. The validation-state comparison was acceptable with empty tracked, untracked and ignored change lists. The umbrella digest matched.

### Repair inventory for step 2 changelog-management (exchange 1) (round 3)

Repairs made: None.

Paths staged: None.

### Commit plan assessment for step 2 changelog-management (exchange 1) (round 3)

The independent commit-plan check returned valid and ready, with zero diagnostics. The four groups account for all 15 staged paths and order evidence, transition implementation, tests, and step validation by dependency.

### Findings and boundaries for step 2 changelog-management (exchange 1) (round 3)

Unresolved findings: None.

Boundary-crossing work: None.

### Human guidance response for step 2 changelog-management (exchange 1) (round 3)

Human guidance:

Human decision (2026-12-06, after the round 1 wait stopped): the escalation is a stopped handoff, not a failure. The round 1 request was published at 18:59 and the reviewer never picked it up; the three-hour wait ended without an answer. The request, the staged work and the transcript are unchanged. Round 1 goes back to the reviewer as published, and the requestor waits again.

Guidance response:

Round 1 was resumed and answered. This review assessed the verified round 3 request, occurrence 1, including the response to round 2.

### Writer instructions for step 2 changelog-management (exchange 1) (round 3)

No further implementation work is required for Step 2.

### Decision rationale for step 2 changelog-management (exchange 1) (round 3)

The exact request identity and index matched, the implementation satisfies Step 2, the reported validation is green, and the staged grouping is accurate. The tests cover the four round 1 findings and the Windows recovery finding from round 2. Commit-ready is advisory.

### Final reviewer decision for step 2 changelog-management (exchange 1) (round 3)

Decision: commit-ready (advisory). The evidence floor is complete, but this recommendation does not authorize a commit; authority remains at the durable human gate.

<!-- review-entry-id: answer-step-2-round-3 -->

## Round 3 by human - Step 2 - human-confirmation

- Recorded: 2026-12-07T00:40:44+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 2
- Outcome: human-confirmation

Human choice: Commit
Outcome: continue-owning-workflow

<!-- review-entry-id: human-confirmation-round-3 -->

## Round 1 by requestor - Step 3

- Recorded: 2026-12-07T09:35:52+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Implementation step: 3
- Outcome: request

### Review identity for step 3 changelog-management (round 1)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 3
Review round: 1

### Code review evidence for step 3 changelog-management (round 1)

request_index_tree: 17625811a5c3fe1ad7b25a91005aefae29afd1ed
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): read changelog lines and fences
group 1 path: tools/release_workflow/changelog/text.py
group 2: feat(release): parse generated and curated headings
group 2 path: tools/release_workflow/changelog/headings.py
group 3: feat(release): model changelog files as byte spans
group 3 path: tools/release_workflow/changelog/document.py
group 3 path: tools/release_workflow/changelog/__init__.py
group 4: test(release): cover the changelog document model
group 4 path: tests/unit/tools/release_workflow/changelog_support.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_text/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_pbt.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_headings/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_headings/test_changelog_headings_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_headings/test_changelog_headings_pbt.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_document/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_document/test_changelog_preamble_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_pbt.py
group 5: docs(changelog-management): record step 3 validation
group 5 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/changelog_support.py
staged path: tests/unit/tools/release_workflow/test_changelog_document/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_pbt.py
staged path: tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_document/test_changelog_preamble_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_headings/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_headings/test_changelog_headings_pbt.py
staged path: tests/unit/tools/release_workflow/test_changelog_headings/test_changelog_headings_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_text/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_pbt.py
staged path: tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_tdd.py
staged path: tools/release_workflow/changelog/__init__.py
staged path: tools/release_workflow/changelog/document.py
staged path: tools/release_workflow/changelog/headings.py
staged path: tools/release_workflow/changelog/text.py
```

### Validation scope for step 3 changelog-management (round 1)

Validation scope: the whole suite.

### Requestor assessment for step 3 changelog-management (round 1)

Step 3 is fully implemented: every deliverable the plan lists for it is in
the staged work, except the settings builders and planning factory of
`changelog_support.py`, which Steps 7 and 10 add when they first use them; the
validation plan's Step 3 section says so with its evidence.

- Tests: `ghog day --full=speed --whole-suite`, the command
  `pw scope day --full=speed` resolves for this effort, reports 8655 tests
  passing, coverage 100 over `tools`, no duration outlier and no exclusion
  (`exit=0`, `proof=speed`, ended 2026-12-07T09:33:50+01:00). Before it,
  `ghog single` on the three new leaves and `test_changelog_settings` passed,
  and the red run stopped at collection on the missing `changelog.text`
  module (7 files).
- Static checks: `ghog check` (ruff, pyright strict, ty, radon, vulture, the
  big-file gate, the Markdown check and end-of-file) passes in that walk,
  after the first walk's 9 ruff findings in the new tests were fixed
  (keyword-only boolean parameters, a named status constant, import layout);
  `markdown-check` and cSpell report nothing on the changed validation plan.
- Coverage: 100 percent line coverage of `tools`, with no pragma added; the
  three new test folders reach every line of `text.py`, `headings.py` and
  `document.py`.
- Architecture: the three modules take bytes and return bytes, values or
  failures, with no file access, process or port. `text.py` and `headings.py`
  import only the standard library; `document.py` adds `headings`, `text`,
  `settings.ArchiveRange`, `sources.model.VersionToken` and `difflib`.
- Performance: parsing is one split, one ending pass and one fence pass, the
  heading grammar only on level-two lines and one slice per section; the
  preambles are linear in their lines, the only sort orders the archives; the
  arrangement is one pass and one join.
- Feature integrity: no existing module changes besides the package
  docstring; nothing calls the new modules before Step 4. Every level-two
  heading of llm-shared's `CHANGELOG.md` (13) fits a released generated form.
- Line counts: every file stays under 550 lines (`document.py` 374); the
  estimates exceeded (`text.py` 186 against 170) are recorded as variance.

### Implementation report for step 3 changelog-management (round 1)

Step 3 adds the changelog document model: three pure modules of the
`changelog` package that read, check and arrange changelog files as bytes, with
no file access, no process and no port.

- `tools/release_workflow/changelog/text.py` (new): `split_lines` cuts after
  each line feed, so each line keeps its terminator and the lines join back to
  the same bytes (a lone carriage return stays inside its line).
  `line_ending(path, lines, expected=None)` returns the file's one ending,
  `LineEnding.LF` or `LineEnding.CRLF`, and fails at the first line that ends
  otherwise; given the root's ending, an archive that differs fails naming the
  set's ending. A file without a terminated line takes the expected ending, or
  LF. `FenceTracker(path, lines).inside(index)` follows CommonMark fences
  (three or more backticks or tildes, at most three spaces of indent, closed
  by the same character at least as long with only spaces or tabs after); a
  backtick fence whose info string holds a backtick is an inline code span;
  fence lines count as inside; a block open at the end fails naming its line
  and the closing fence. `ChangelogError(message, *, exit_code=2)`,
  `located(path, number, detail)`, `line_text` (strict UTF-8, failing with
  the byte position) and `shown` (escaped text for messages).
- `tools/release_workflow/changelog/headings.py` (new): `is_level_two` (at
  most three spaces, `##`, then a space, a tab or the end of the line).
  `parse_generated(line)` returns a `GeneratedHeading(kind, key, prefixed,
  snapshot, title, hash, date)` for `## [vX.Y.Z] - YYYY-MM-DD - <title>`,
  `## [vX.Y.Z] - <title>`, `## [vX.Y.Z-SNAPSHOT unreleased] <title>` and
  `## [vX.Y.Z unreleased] <title>`, each also without `v`, the unreleased ones
  optionally ending with a hyphen between spaces and a 40-character lowercase
  hash; the title may be empty, its leading space then optional. Any other
  heading raises
  `HeadingError` listing the forms. `parse_curated(line)` returns a
  `CuratedHeading(key)` for `## X.Y.Z`, `## vX.Y.Z`, `## [X.Y.Z]`,
  `## [vX.Y.Z]` (spaces or tabs after `##`, free text after whitespace), a
  `None` key when `looks_versioned` finds no `N.N.N` sequence, and refuses a
  versioned-looking heading outside the four forms. Version numbers have no
  leading zero. `SectionKind` has `released`, `unreleased`, `curated` and
  `no version`.
- `tools/release_workflow/changelog/document.py` (new):
  `parse_generated_file(path, content, ending=None)` and
  `parse_curated_file(path, content)` return a `ParsedFile(path, ending,
  preamble, sections)`; each `Section(path, line, kind, key, span)` holds the
  exact bytes from its heading to the next heading or the end, trailing blank
  lines included, so the preamble and spans join back to the content. Fenced
  headings are skipped; a refused or undecodable heading fails naming its file
  and line. A curated file takes its first line's ending and may mix endings.
  `root_preamble(header, archives, ending)` writes the header lines without
  their trailing blank lines and one empty line, then, when an archive is
  linked, `Older releases:`, an empty line, one link per archive, newest range
  first, and an empty line;
  `archive_preamble(archive, ending)` writes the title line, an empty line,
  the `Newer releases:` link and an empty line. `check_root_preamble(parsed,
  header)` reads that grammar and returns the linked ranges in file order, or
  fails at the first line that differs with the found and expected text, the
  ownership explanation and the expected header. `check_archive_preamble(
  parsed, archive)` fails listing the lines to insert, remove or replace
  (aligned by `difflib.SequenceMatcher`) and the two lines ready to type.
  `arrange(preamble, sections, ending)` takes an ordered sequence of existing
  `Section` spans and `Generated(content)` pieces: existing spans are copied
  verbatim, and one without a final line ending that another piece must follow
  fails naming its last line; generated pieces lose their trailing blank lines
  and are followed by one empty line when another piece follows, their last
  line terminated at the end of the file. `same_as_generated(span, content)`
  compares both without trailing blank lines.
- `tools/release_workflow/changelog/__init__.py`: docstring names the three
  modules; still no import at load time.
- Tests: `changelog_support.py` (LF or CRLF encoding, llm-shared-shaped
  sections, root and archive builders); `test_changelog_text/`,
  `test_changelog_headings/` and `test_changelog_document/`, each with
  example tests and Hypothesis properties.
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: Step 3
  recorded as implemented, with line counts, evidence and checks.

Recorded choices beside the plan's text: `arrange` takes one ordered sequence
of `Section` and `Generated` pieces and the set's ending instead of the plan's
`arrange(preamble, sections, generated)`, because a first render and a
revision place generated material anywhere in a file and the separator needs
the ending; `GeneratedHeading` adds `date`; `SectionKind` has four members,
`curated` covering a curated heading that names a version (released or not is
decided from the history in Step 4); `parse_generated_file` takes the root's
ending for an archive; `check_root_preamble` returns the links it read, for
the archive checks of later steps. The settings builders and the planning
factory the plan places in `changelog_support.py` come with Steps 7 and 10,
which first use them.

Writer notes: `.reviews/a.changelog-management.step3.journal.md` and
`.reviews/a.changelog-management.step3.handoff.md`.

### Change summary for step 3 changelog-management (round 1)

Staged paths (16), grouped in the root `a.commit` from least to most
dependent:

1. `feat(release): read changelog lines and fences`:
   `tools/release_workflow/changelog/text.py`
2. `feat(release): parse generated and curated headings`:
   `tools/release_workflow/changelog/headings.py`
3. `feat(release): model changelog files as byte spans`:
   `tools/release_workflow/changelog/document.py`,
   `tools/release_workflow/changelog/__init__.py`
4. `test(release): cover the changelog document model`:
   `tests/unit/tools/release_workflow/changelog_support.py`,
   `tests/unit/tools/release_workflow/test_changelog_text/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_pbt.py`,
   `tests/unit/tools/release_workflow/test_changelog_headings/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_headings/test_changelog_headings_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_headings/test_changelog_headings_pbt.py`,
   `tests/unit/tools/release_workflow/test_changelog_document/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_document/test_changelog_preamble_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_pbt.py`
5. `docs(changelog-management): record step 3 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Each feature commit imports only the modules of earlier groups, so every
commit imports cleanly. `commit-plan-check.bat --format json` reports the plan
ready (exit 0).

### Writer response for step 3 changelog-management (round 1)

Writer response:

First round of this exchange: no earlier feedback to accept or dispute.

### Reviewer focus for step 3 changelog-management (round 1)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-3-round-1 -->

## Round 1 by reviewer - Step 3

- Recorded: 2026-12-07T09:41:49+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 3
- Outcome: answer

### Assessed index identity for step 3 changelog-management (exchange 1) (round 1)

Baseline index tree: 17625811a5c3fe1ad7b25a91005aefae29afd1ed

Assessed index tree: db329660f902d8459f3501e6e8b36ab63075ccab

### Implementation check for step 3 changelog-management (exchange 1) (round 1)

Result:

No. Step 3 has NOT been fully implemented.

The byte spans, fence handling and separation of parsing from I/O match the plan. Four gaps remain in the document and heading grammars.

Validation plan effects:

Updated the step 3 assessment, missing work, performance and unit coverage sections. The attributable metadata patch is staged. Markdownlint completed with zero findings.

### Pre-repair mandatory checks and coverage for step 3 changelog-management (exchange 1) (round 1)

The requestor recorded 8,655 passing tests, 100% measured line coverage of `tools` and a successful whole-suite speed walk. Reviewer assessment used the staged code and its tests. The archive ordering test explicitly accepts the reverse of the specified order.

### Resolved validation set and sources for step 3 changelog-management (exchange 1) (round 1)

`ghog day --full=speed --whole-suite` (project). The bound scope is the whole suite.

### Resolver drift and direction for step 3 changelog-management (exchange 1) (round 1)

The current resolver returned the same command and source as the request.

### Repository state around validation for step 3 changelog-management (exchange 1) (round 1)

The received index matched the request tree. The umbrella digest matched before and after the review. The only difference across the validation paths was the attributable step 3 validation-plan edit.

### Repair inventory for step 3 changelog-management (exchange 1) (round 1)

Repairs made:

- Review metadata only. Updated the step 3 validation verdict and missing-work list.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

### Commit plan assessment for step 3 changelog-management (exchange 1) (round 1)

Independent checker exited 0 with state `valid`, ready true and zero diagnostics. The 16 staged paths were grouped in dependency order.

- `feat(release): read changelog lines and fences` covers `tools/release_workflow/changelog/text.py`.
- `feat(release): parse generated and curated headings` covers `tools/release_workflow/changelog/headings.py`.
- `feat(release): model changelog files as byte spans` covers `tools/release_workflow/changelog/document.py`, `tools/release_workflow/changelog/__init__.py`.
- `test(release): cover the changelog document model` covers `tests/unit/tools/release_workflow/changelog_support.py`, `tests/unit/tools/release_workflow/test_changelog_text/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_pbt.py`, `tests/unit/tools/release_workflow/test_changelog_headings/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_headings/test_changelog_headings_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_headings/test_changelog_headings_pbt.py`, `tests/unit/tools/release_workflow/test_changelog_document/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_document/test_changelog_preamble_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_pbt.py`.
- `docs(changelog-management): record step 3 validation` covers `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`.

Refresh the validation group's body after rework so it reflects the verified verdict.

### Findings and boundaries for step 3 changelog-management (exchange 1) (round 1)

Unresolved findings:

- Make `check_root_preamble` reject an archive link that breaks newest-first order, name the offending line and preserve the file. Replace the test that accepts oldest-first links with a rejection test and retain the valid two-range round trip.
- In `parse_generated`, recognize A through F as hexadecimal digits in the 40-character suffix of an unreleased heading. Test a mixed-case suffix and check both the title and hash fields.
- Handle version components that exceed the interpreter's decimal conversion limit in both heading grammars and archive links. Exercise each document entry point and assert a `ChangelogError` with status 2, the file and the line.
- Keep `looks_versioned` linear in the length of a curated heading. Its unanchored digit pattern retries from every digit of a run when the triple is absent. Cover a long non-version number and a version appearing later in the same heading.

Boundary-crossing work: None.

### Writer instructions for step 3 changelog-management (exchange 1) (round 1)

Address the four items recorded under missing work for step 3, add the regression cases, and rerun the resolved project validation before publishing a replacement request.

### Decision rationale for step 3 changelog-management (exchange 1) (round 1)

Identity and staged attribution passed. The commit plan passed its mechanical check. The implementation and behavioral tests leave four unresolved findings, so the disposition is changes-requested.

### Final reviewer decision for step 3 changelog-management (exchange 1) (round 1)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-3-round-1 -->

## Round 2 by requestor - Step 3

- Recorded: 2026-12-07T10:08:04+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 3
- Outcome: request

### Review identity for step 3 changelog-management (round 2)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 3
Review round: 2

### Code review evidence for step 3 changelog-management (round 2)

request_index_tree: 8cc603cdeb52bf6858852279abbef93da4b57acb
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): read changelog lines and fences
group 1 path: tools/release_workflow/changelog/text.py
group 2: feat(release): parse generated and curated headings
group 2 path: tools/release_workflow/changelog/headings.py
group 3: feat(release): model changelog files as byte spans
group 3 path: tools/release_workflow/changelog/document.py
group 3 path: tools/release_workflow/changelog/__init__.py
group 4: test(release): cover the changelog document model
group 4 path: tests/unit/tools/release_workflow/changelog_support.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_text/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_pbt.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_headings/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_headings/test_changelog_headings_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_headings/test_changelog_headings_pbt.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_document/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_document/test_changelog_preamble_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_pbt.py
group 5: docs(changelog-management): record step 3 validation
group 5 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/changelog_support.py
staged path: tests/unit/tools/release_workflow/test_changelog_document/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_pbt.py
staged path: tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_document/test_changelog_preamble_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_headings/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_headings/test_changelog_headings_pbt.py
staged path: tests/unit/tools/release_workflow/test_changelog_headings/test_changelog_headings_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_text/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_pbt.py
staged path: tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_tdd.py
staged path: tools/release_workflow/changelog/__init__.py
staged path: tools/release_workflow/changelog/document.py
staged path: tools/release_workflow/changelog/headings.py
staged path: tools/release_workflow/changelog/text.py
```

### Validation scope for step 3 changelog-management (round 2)

Validation scope: the whole suite.

### Requestor assessment for step 3 changelog-management (round 2)

Step 3 is fully implemented: every deliverable the plan lists for it is in
the staged work, except the settings builders and planning factory of
`changelog_support.py`, which Steps 7 and 10 add when they first use them.
The four round 1 findings are repaired with regression tests, and the
validation plan's Step 3 section says "Yes" with the repairs recorded.

- Tests: `ghog day --full=speed --whole-suite`, the command
  `pw scope day --full=speed` resolves for this effort, reports 8676 tests
  passing, coverage 100 over `tools`, no duration outlier and no exclusion
  (`exit=0`, `proof=speed`, ended 2026-12-07T10:06:39+01:00). Before it,
  `ghog single` on the three changelog leaves passed 193 tests. One earlier
  walk stopped on `test_changelog_settings_pbt.py::test_any_overlap_is_refused`
  (Step 1, unchanged) at 0.109 s of CPU against 0.100 s under full-suite
  load, one 15.6 ms Windows clock tick over; groundhog's printed restart
  passed it in focus, and the walk it then printed is the green one above,
  with no exclusion added.
- Static checks: `ghog check` (ruff, pyright strict, ty, radon, vulture, the
  big-file gate, the Markdown check and end-of-file) passes; the first walk
  after the repairs had two findings, fixed: the `version_number` message is
  assigned before raising (ruff EM102, TRY003), and `digit_limit` returns
  `Generator[str]` (pyright reports `contextmanager` over an `Iterator`
  return as deprecated). `markdown-check` and cSpell report nothing on the
  changed validation plan.
- Coverage: 100 percent line coverage of `tools`, with no pragma added; the
  new `version_number` refusal and `_link_at` order and number branches are
  reached by the new tests.
- Architecture: unchanged; `headings.py` adds the standard library's `sys`
  to name the digit limit. The three modules stay pure, bytes in and bytes
  or values out.
- Performance: `looks_versioned` is now linear (no retry from inside a digit
  run, no digit given back); the link order check compares each link with
  the one above it only. The only sort is the declared archives' newest-first
  order in `root_preamble`, which the plan allows.
- Feature integrity: no existing module changes besides the package
  docstring; nothing calls the new modules before Step 4. Every level-two
  heading of llm-shared's `CHANGELOG.md` (13) still fits a released form.
- Line counts: every file stays under 550 lines (`document.py` 392); the
  estimates exceeded (`text.py` 186 against 170,
  `test_changelog_preamble_tdd.py` 226 against 220) are recorded as variance.

### Implementation report for step 3 changelog-management (round 2)

Step 3 adds the changelog document model: three pure modules of the
`changelog` package that read, check and arrange changelog files as bytes, with
no file access, no process and no port.

- `tools/release_workflow/changelog/text.py` (new): `split_lines` cuts after
  each line feed, so each line keeps its terminator and the lines join back to
  the same bytes (a lone carriage return stays inside its line).
  `line_ending(path, lines, expected=None)` returns the file's one ending,
  `LineEnding.LF` or `LineEnding.CRLF`, and fails at the first line that ends
  otherwise; given the root's ending, an archive that differs fails naming the
  set's ending. A file without a terminated line takes the expected ending, or
  LF. `FenceTracker(path, lines).inside(index)` follows CommonMark fences
  (three or more backticks or tildes, at most three spaces of indent, closed
  by the same character at least as long with only spaces or tabs after); a
  backtick fence whose info string holds a backtick is an inline code span;
  fence lines count as inside; a block open at the end fails naming its line
  and the closing fence. `ChangelogError(message, *, exit_code=2)`,
  `located(path, number, detail)`, `line_text` (strict UTF-8, failing with
  the byte position) and `shown` (escaped text for messages).
- `tools/release_workflow/changelog/headings.py` (new): `is_level_two` (at
  most three spaces, `##`, then a space, a tab or the end of the line).
  `parse_generated(line)` returns a `GeneratedHeading(kind, key, prefixed,
  snapshot, title, hash, date)` for `## [vX.Y.Z] - YYYY-MM-DD - <title>`,
  `## [vX.Y.Z] - <title>`, `## [vX.Y.Z-SNAPSHOT unreleased] <title>` and
  `## [vX.Y.Z unreleased] <title>`, each also without `v`, the unreleased ones
  optionally ending with a hyphen between spaces and a 40-character
  hexadecimal hash, letters in either case; the title may be empty, its
  leading space then optional. Any other heading raises `HeadingError`
  listing the forms. `parse_curated(line)` returns a `CuratedHeading(key)`
  for `## X.Y.Z`, `## vX.Y.Z`, `## [X.Y.Z]`, `## [vX.Y.Z]` (spaces or tabs
  after `##`, free text after whitespace), a `None` key when
  `looks_versioned` finds no `N.N.N` sequence, and refuses a versioned-looking
  heading outside the four forms. `looks_versioned` searches
  `(?<![0-9])[0-9]++\.[0-9]++\.[0-9]`: it starts only where a digit run starts
  and never gives digits back, so it is linear in the heading. Version
  numbers have no leading zero; `version_number(digits)` reads each of them
  and refuses one with more digits than `sys.get_int_max_str_digits()` with a
  `HeadingError` instead of the interpreter's `ValueError`. `SectionKind` has
  `released`, `unreleased`, `curated` and `no version`.
- `tools/release_workflow/changelog/document.py` (new):
  `parse_generated_file(path, content, ending=None)` and
  `parse_curated_file(path, content)` return a `ParsedFile(path, ending,
  preamble, sections)`; each `Section(path, line, kind, key, span)` holds the
  exact bytes from its heading to the next heading or the end, trailing blank
  lines included, so the preamble and spans join back to the content. Fenced
  headings are skipped; a refused or undecodable heading fails naming its file
  and line. A curated file takes its first line's ending and may mix endings.
  `root_preamble(header, archives, ending)` writes the header lines without
  their trailing blank lines and one empty line, then, when an archive is
  linked, `Older releases:`, an empty line, one link per archive, newest range
  first, and an empty line;
  `archive_preamble(archive, ending)` writes the title line, an empty line,
  the `Newer releases:` link and an empty line. `check_root_preamble(parsed,
  header)` reads that grammar and returns the linked ranges in file order, or
  fails at the first line that differs with the found and expected text, the
  ownership explanation and the expected header. Each link must name a range
  wholly older than the link above it (its last version below the other's
  first), so an oldest-first, repeated or overlapping link fails at its line,
  expecting `a link to a range older than vA.B.C to vD.E.F, the one above it,
  since the links go newest range first`; a link whose version number is too
  long to read fails at its line too. `check_archive_preamble(
  parsed, archive)` fails listing the lines to insert, remove or replace
  (aligned by `difflib.SequenceMatcher`) and the two lines ready to type.
  `arrange(preamble, sections, ending)` takes an ordered sequence of existing
  `Section` spans and `Generated(content)` pieces: existing spans are copied
  verbatim, and one without a final line ending that another piece must follow
  fails naming its last line; generated pieces lose their trailing blank lines
  and are followed by one empty line when another piece follows, their last
  line terminated at the end of the file. `same_as_generated(span, content)`
  compares both without trailing blank lines.
- `tools/release_workflow/changelog/__init__.py`: docstring names the three
  modules; still no import at load time.
- Tests: `changelog_support.py` (LF or CRLF encoding, llm-shared-shaped
  sections, root and archive builders, and `digit_limit`, which pins the
  integer digit limit to 640 and restores it); `test_changelog_text/`,
  `test_changelog_headings/` and `test_changelog_document/`, each with
  example tests and Hypothesis properties.
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: Step 3
  recorded as implemented, with the round 1 repairs, line counts, evidence
  and checks.

Round 1 repairs, one per finding:

1. Newest-first links: `_link_at` checks each link against the one above
   it. The test that accepted oldest-first links now reads `[_NEW, _OLD]`;
   the refusal table adds oldest-first, repeated, overlapping
   (`v0.9.0 to v0.10.0` under `v0.10.0 to v0.13.9`) and a third link out of
   order, each naming its line; the two-range round trip through
   `root_preamble` is kept.
2. Hash letters: `[0-9a-fA-F]{40}`; a mixed-case and an upper-case example
   check both `title` and `hash`, and the hash property draws upper-case
   letters too. Before, a mixed-case suffix was read as part of the title.
3. Too-long numbers: `version_number` replaces every `int` of the two
   grammars and of the link versions. Under a 640-digit limit, a 641-digit
   number is refused in four heading forms (`HeadingError`, status 2), through
   `parse_generated_file` and `parse_curated_file` (file and line 3), and in a
   link through `check_root_preamble` (file and line 9, the whole message
   compared).
4. Linear scan: the pattern above; `looks_versioned` and `parse_curated` run
   on 20,000-digit runs, with and without a later `1.2.3`, inside the per-test
   time budget. The round 1 pattern took 0.375 s of CPU on one such run.

Recorded choices beside the plan's text: `arrange` takes one ordered sequence
of `Section` and `Generated` pieces and the set's ending instead of the plan's
`arrange(preamble, sections, generated)`, because a first render and a
revision place generated material anywhere in a file and the separator needs
the ending; `GeneratedHeading` adds `date`; `SectionKind` has four members,
`curated` covering a curated heading that names a version (released or not is
decided from the history in Step 4); `parse_generated_file` takes the root's
ending for an archive; `check_root_preamble` returns the links it read, for
the archive checks of later steps. The settings builders and the planning
factory the plan places in `changelog_support.py` come with Steps 7 and 10,
which first use them.

Writer notes: `.reviews/a.changelog-management.step3.journal.md` and
`.reviews/a.changelog-management.step3.handoff.md`.

### Change summary for step 3 changelog-management (round 2)

Staged paths (16), grouped in the root `a.commit` from least to most
dependent:

1. `feat(release): read changelog lines and fences`:
   `tools/release_workflow/changelog/text.py`
2. `feat(release): parse generated and curated headings`:
   `tools/release_workflow/changelog/headings.py`
3. `feat(release): model changelog files as byte spans`:
   `tools/release_workflow/changelog/document.py`,
   `tools/release_workflow/changelog/__init__.py`
4. `test(release): cover the changelog document model`:
   `tests/unit/tools/release_workflow/changelog_support.py`,
   `tests/unit/tools/release_workflow/test_changelog_text/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_pbt.py`,
   `tests/unit/tools/release_workflow/test_changelog_headings/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_headings/test_changelog_headings_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_headings/test_changelog_headings_pbt.py`,
   `tests/unit/tools/release_workflow/test_changelog_document/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_document/test_changelog_preamble_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_pbt.py`
5. `docs(changelog-management): record step 3 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Each feature commit imports only the modules of earlier groups, so every
commit imports cleanly. The membership and order are unchanged since round 1;
the bodies of groups 2 to 5 now describe the repaired behavior (hash letters
in either case, `version_number`, the linear scan, newest-first links,
`digit_limit`, and the round 1 repairs in the validation record).
`commit-plan-check.bat --format json` reports the plan ready (exit 0).

### Writer response for step 3 changelog-management (round 2)

Writer response:

All four round 1 findings are accepted and repaired, after checking them
against the design: its root preamble grammar puts the link block "newest
range first", and its unreleased heading form ends with a "40-character
hexadecimal hash", which does not restrict the letters to lower case.

- Newest-first links: accepted. A link must name a range wholly older than
  the one above it, so a repeated or overlapping link is refused as well as
  an oldest-first one.
- Upper-case hash letters: accepted. A mixed-case suffix used to be read as
  part of the title with no hash.
- Version numbers past the interpreter's digit limit: accepted, in both
  grammars and in the link versions, each located by the document entry
  points. The tests pin the limit to 640 and restore it, so they hold
  whatever `PYTHONINTMAXSTRDIGITS` says.
- Linear `looks_versioned`: accepted.

The reviewer's staged validation-plan edit set the Step 3 verdict to "No"
with a missing-work list. After the repairs the writer's implementation
check sets it back to "Yes. Step 3 has been fully implemented.", records
the four repairs under "Code review round 1 repairs" in place of the
missing-work list, and updates the performance and coverage verdicts. This
follows the repairs; it does not dispute the findings.

Outside this step: the same unbounded `int` conversion of a version number
remains in modules committed before Step 3 (`changelog/settings.py`,
`sources/model.py`, `tags.py`). They are left unchanged here and reported to
the human, since the review bound Step 3's modules.

### Reviewer focus for step 3 changelog-management (round 2)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-3-round-2 -->

## Round 2 by reviewer - Step 3

- Recorded: 2026-12-07T10:13:07+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 3
- Outcome: answer

### Assessed index identity for step 3 changelog-management (exchange 1) (round 2)

Baseline index tree: 8cc603cdeb52bf6858852279abbef93da4b57acb

Assessed index tree: ebe66bc46d75fbdece918fdcb8fe3e8c560a3cfd

### Implementation check for step 3 changelog-management (exchange 1) (round 2)

Result:

No. Step 3 has NOT been fully implemented.

The round 2 changes fix newest-first ordering across archive links, mixed-case hexadecimal hashes, oversized version diagnostics and repeated scanning of curated headings. Each fix has regression coverage. The parser still accepts a reversed range within an individual link.

Validation plan effects:

Updated the step 3 verdict and missing-work section. Markdownlint completed with zero findings.

### Pre-repair mandatory checks and coverage for step 3 changelog-management (exchange 1) (round 2)

The requestor reports 8,676 passing tests and 100% measured line coverage of `tools` in the whole-suite speed walk, with zero exclusions or duration outliers. The staged tests cover ordering between links. They leave reversed endpoints within one link untested.

### Resolved validation set and sources for step 3 changelog-management (exchange 1) (round 2)

`ghog day --full=speed --whole-suite` (project). The bound test scope is the whole suite.

### Resolver drift and direction for step 3 changelog-management (exchange 1) (round 2)

The current resolver returned the submitted command and project source.

### Repository state around validation for step 3 changelog-management (exchange 1) (round 2)

The received index matched the request tree. The umbrella digest matched before and after assessment. The step 3 validation edit was the sole difference across the captured paths.

### Repair inventory for step 3 changelog-management (exchange 1) (round 2)

Repairs made:

- Review metadata only. Recorded the step 3 verdict and the outstanding archive-range check.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

### Commit plan assessment for step 3 changelog-management (exchange 1) (round 2)

The independent checker exited 0 with state `valid`, ready true, 16 staged paths and zero diagnostics. The five groups follow dependency order.

- `feat(release): read changelog lines and fences` covers `tools/release_workflow/changelog/text.py`.
- `feat(release): parse generated and curated headings` covers `tools/release_workflow/changelog/headings.py`.
- `feat(release): model changelog files as byte spans` covers `tools/release_workflow/changelog/document.py`, `tools/release_workflow/changelog/__init__.py`.
- `test(release): cover the changelog document model` covers `tests/unit/tools/release_workflow/changelog_support.py`, `tests/unit/tools/release_workflow/test_changelog_text/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_pbt.py`, `tests/unit/tools/release_workflow/test_changelog_headings/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_headings/test_changelog_headings_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_headings/test_changelog_headings_pbt.py`, `tests/unit/tools/release_workflow/test_changelog_document/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_document/test_changelog_preamble_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_pbt.py`.
- `docs(changelog-management): record step 3 validation` covers `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`.

Refresh the validation group's body after rework to reflect the verified verdict.

### Findings and boundaries for step 3 changelog-management (exchange 1) (round 2)

Unresolved findings:

- Reject a link whose first version exceeds its last before comparing it with the preceding archive. A root containing only `v2.0.0 to v1.0.0`, with the same endpoints in the filename, currently passes `check_root_preamble`. As a later link, its low end version can also make it pass the adjacent-link check. Add tests for first and later positions that assert status 2 and the offending line, and keep a single-version range valid.

Boundary-crossing work: None.

### Writer instructions for step 3 changelog-management (exchange 1) (round 2)

Check the endpoints in `_link_at` before comparing neighboring links. Cover rejection in both positions and acceptance of equal endpoints, update the step 3 validation evidence, and run the resolved whole-suite speed walk.

### Decision rationale for step 3 changelog-management (exchange 1) (round 2)

Identity, staged attribution and the mechanical commit plan passed. The submitted validation passed, but the uncovered reversed-range case leaves the completeness and findings checks open. Changes are requested.

### Final reviewer decision for step 3 changelog-management (exchange 1) (round 2)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-3-round-2 -->

## Round 3 by requestor - Step 3

- Recorded: 2026-12-07T10:28:22+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 3
- Outcome: request

### Review identity for step 3 changelog-management (round 3)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 3
Review round: 3

### Code review evidence for step 3 changelog-management (round 3)

request_index_tree: 39280cbda75c8bed79cc757f240b3f744e344c86
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): read changelog lines and fences
group 1 path: tools/release_workflow/changelog/text.py
group 2: feat(release): parse generated and curated headings
group 2 path: tools/release_workflow/changelog/headings.py
group 3: feat(release): model changelog files as byte spans
group 3 path: tools/release_workflow/changelog/document.py
group 3 path: tools/release_workflow/changelog/__init__.py
group 4: test(release): cover the changelog document model
group 4 path: tests/unit/tools/release_workflow/changelog_support.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_text/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_pbt.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_headings/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_headings/test_changelog_headings_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_headings/test_changelog_headings_pbt.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_document/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_document/test_changelog_preamble_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_pbt.py
group 5: docs(changelog-management): record step 3 validation
group 5 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/changelog_support.py
staged path: tests/unit/tools/release_workflow/test_changelog_document/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_pbt.py
staged path: tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_document/test_changelog_preamble_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_headings/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_headings/test_changelog_headings_pbt.py
staged path: tests/unit/tools/release_workflow/test_changelog_headings/test_changelog_headings_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_text/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_pbt.py
staged path: tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_tdd.py
staged path: tools/release_workflow/changelog/__init__.py
staged path: tools/release_workflow/changelog/document.py
staged path: tools/release_workflow/changelog/headings.py
staged path: tools/release_workflow/changelog/text.py
```

### Validation scope for step 3 changelog-management (round 3)

Validation scope: the whole suite.

### Requestor assessment for step 3 changelog-management (round 3)

Step 3 is fully implemented: every deliverable the plan lists for it is in
the staged work, except the settings builders and planning factory of
`changelog_support.py`, which Steps 7 and 10 add when they first use them.
The round 1 findings and the round 2 finding are repaired with regression
tests, and the validation plan's Step 3 section says "Yes" with both rounds'
repairs recorded.

- Tests: `ghog day --full=speed --whole-suite`, the command
  `pw scope day --full=speed` resolves for this effort, reports 8680 tests
  passing, coverage 100 over `tools`, no duration outlier and no exclusion
  (`exit=0`, `proof=speed`, ended 2026-12-07T10:27:27+01:00). Before it,
  `ghog single` on `test_changelog_document/` passed 74 tests. One earlier
  walk stopped on two tests outside Step 3 over the 0.100 s lifecycle CPU
  budget after a walk in which each had used up its band allowance:
  `test_release_history_tdd.py::test_every_linear_selector_fixture_agrees_with_select_range[99-declared24]`
  (Step 1, 0.125 s, 0.109 s in focus) and
  `test_audit_declarations_tdd.py::test_malformed_test_permission_prevents_setup`
  (0.141 s). Groundhog's printed restart passed both in focus on its second
  run, and the walk it then printed is the green one above, with no exclusion
  added. The Step 1 selector fixture runs at or just over the budget in every
  walk; it is reported to the human, not changed here.
- Static checks: `ghog check` (ruff, pyright strict, ty, radon, vulture, the
  big-file gate, the Markdown check and end-of-file) passes in that walk;
  `markdown-check` and cSpell report nothing on the changed validation plan.
- Coverage: 100 percent line coverage of `tools`, with no pragma added; the
  new backwards-link branch of `_link_at` is reached by its two refusal
  cases.
- Architecture: unchanged by round 2; the check reuses the settings' rule
  that a range's first version is not higher than its last.
- Performance: one key comparison per link; the link block stays linear in
  its lines.
- Feature integrity: no existing module changes besides the package
  docstring; nothing calls the new modules before Step 4.
- Line counts: every file stays under 550 lines (`document.py` 396); the
  estimates exceeded (`text.py` 186 against 170,
  `test_changelog_preamble_tdd.py` 241 against 220) are recorded as variance.

### Implementation report for step 3 changelog-management (round 3)

Step 3 adds the changelog document model: three pure modules of the
`changelog` package that read, check and arrange changelog files as bytes, with
no file access, no process and no port.

- `tools/release_workflow/changelog/text.py` (new): `split_lines` cuts after
  each line feed, so each line keeps its terminator and the lines join back to
  the same bytes (a lone carriage return stays inside its line).
  `line_ending(path, lines, expected=None)` returns the file's one ending,
  `LineEnding.LF` or `LineEnding.CRLF`, and fails at the first line that ends
  otherwise; given the root's ending, an archive that differs fails naming the
  set's ending. A file without a terminated line takes the expected ending, or
  LF. `FenceTracker(path, lines).inside(index)` follows CommonMark fences
  (three or more backticks or tildes, at most three spaces of indent, closed
  by the same character at least as long with only spaces or tabs after); a
  backtick fence whose info string holds a backtick is an inline code span;
  fence lines count as inside; a block open at the end fails naming its line
  and the closing fence. `ChangelogError(message, *, exit_code=2)`,
  `located(path, number, detail)`, `line_text` (strict UTF-8, failing with
  the byte position) and `shown` (escaped text for messages).
- `tools/release_workflow/changelog/headings.py` (new): `is_level_two` (at
  most three spaces, `##`, then a space, a tab or the end of the line).
  `parse_generated(line)` returns a `GeneratedHeading(kind, key, prefixed,
  snapshot, title, hash, date)` for `## [vX.Y.Z] - YYYY-MM-DD - <title>`,
  `## [vX.Y.Z] - <title>`, `## [vX.Y.Z-SNAPSHOT unreleased] <title>` and
  `## [vX.Y.Z unreleased] <title>`, each also without `v`, the unreleased ones
  optionally ending with a hyphen between spaces and a 40-character
  hexadecimal hash, letters in either case; the title may be empty, its
  leading space then optional. Any other heading raises `HeadingError`
  listing the forms. `parse_curated(line)` returns a `CuratedHeading(key)`
  for `## X.Y.Z`, `## vX.Y.Z`, `## [X.Y.Z]`, `## [vX.Y.Z]` (spaces or tabs
  after `##`, free text after whitespace), a `None` key when
  `looks_versioned` finds no `N.N.N` sequence, and refuses a versioned-looking
  heading outside the four forms. `looks_versioned` searches
  `(?<![0-9])[0-9]++\.[0-9]++\.[0-9]`: it starts only where a digit run starts
  and never gives digits back, so it is linear in the heading. Version
  numbers have no leading zero; `version_number(digits)` reads each of them
  and refuses one with more digits than `sys.get_int_max_str_digits()` with a
  `HeadingError` instead of the interpreter's `ValueError`. `SectionKind` has
  `released`, `unreleased`, `curated` and `no version`.
- `tools/release_workflow/changelog/document.py` (new):
  `parse_generated_file(path, content, ending=None)` and
  `parse_curated_file(path, content)` return a `ParsedFile(path, ending,
  preamble, sections)`; each `Section(path, line, kind, key, span)` holds the
  exact bytes from its heading to the next heading or the end, trailing blank
  lines included, so the preamble and spans join back to the content. Fenced
  headings are skipped; a refused or undecodable heading fails naming its file
  and line. A curated file takes its first line's ending and may mix endings.
  `root_preamble(header, archives, ending)` writes the header lines without
  their trailing blank lines and one empty line, then, when an archive is
  linked, `Older releases:`, an empty line, one link per archive, newest range
  first, and an empty line;
  `archive_preamble(archive, ending)` writes the title line, an empty line,
  the `Newer releases:` link and an empty line. `check_root_preamble(parsed,
  header)` reads that grammar and returns the linked ranges in file order, or
  fails at the first line that differs with the found and expected text, the
  ownership explanation and the expected header. Each link must name a
  forward range (first version not higher than last, a one-version range
  included), checked first, then a range wholly older than the link above it
  (its last version below the other's first), so a backwards link fails at
  its line expecting `a link to a range whose first version is not higher
  than its last, as a declared archive range`, and an oldest-first, repeated
  or overlapping link fails at its line,
  expecting `a link to a range older than vA.B.C to vD.E.F, the one above it,
  since the links go newest range first`; a link whose version number is too
  long to read fails at its line too. `check_archive_preamble(
  parsed, archive)` fails listing the lines to insert, remove or replace
  (aligned by `difflib.SequenceMatcher`) and the two lines ready to type.
  `arrange(preamble, sections, ending)` takes an ordered sequence of existing
  `Section` spans and `Generated(content)` pieces: existing spans are copied
  verbatim, and one without a final line ending that another piece must follow
  fails naming its last line; generated pieces lose their trailing blank lines
  and are followed by one empty line when another piece follows, their last
  line terminated at the end of the file. `same_as_generated(span, content)`
  compares both without trailing blank lines.
- `tools/release_workflow/changelog/__init__.py`: docstring names the three
  modules; still no import at load time.
- Tests: `changelog_support.py` (LF or CRLF encoding, llm-shared-shaped
  sections, root and archive builders, and `digit_limit`, which pins the
  integer digit limit to 640 and restores it); `test_changelog_text/`,
  `test_changelog_headings/` and `test_changelog_document/`, each with
  example tests and Hypothesis properties.
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: Step 3
  recorded as implemented, with the round 1 and 2 repairs, line counts,
  evidence and checks.

Round 2 repair: reading an existing root skipped the settings check that a
range's `from` is not higher than its `to`, so a link
`- [v2.0.0 to v1.0.0](docs/CHANGELOG.v2.0.0-v1.0.0.md)` passed, and a later
backwards link could pass the order check through its low end. `_link_at` now
refuses a backwards link before comparing it with the link above it. The
refusal table adds `v2.0.0 to v1.0.0` as the only link (line 9) and
`v0.9.9 to v0.1.0` under `v0.10.0 to v0.13.9` (line 10), each with status 2;
`test_a_one_version_range_is_a_valid_link` reads `v0.9.9 to v0.9.9` alone and
below `v0.10.0 to v0.13.9`.

Round 1 repairs, one per finding:

1. Newest-first links: `_link_at` checks each link against the one above
   it. The test that accepted oldest-first links now reads `[_NEW, _OLD]`;
   the refusal table adds oldest-first, repeated, overlapping
   (`v0.9.0 to v0.10.0` under `v0.10.0 to v0.13.9`) and a third link out of
   order, each naming its line; the two-range round trip through
   `root_preamble` is kept.
2. Hash letters: `[0-9a-fA-F]{40}`; a mixed-case and an upper-case example
   check both `title` and `hash`, and the hash property draws upper-case
   letters too. Before, a mixed-case suffix was read as part of the title.
3. Too-long numbers: `version_number` replaces every `int` of the two
   grammars and of the link versions. Under a 640-digit limit, a 641-digit
   number is refused in four heading forms (`HeadingError`, status 2), through
   `parse_generated_file` and `parse_curated_file` (file and line 3), and in a
   link through `check_root_preamble` (file and line 9, the whole message
   compared).
4. Linear scan: the pattern above; `looks_versioned` and `parse_curated` run
   on 20,000-digit runs, with and without a later `1.2.3`, inside the per-test
   time budget. The round 1 pattern took 0.375 s of CPU on one such run.

Recorded choices beside the plan's text: `arrange` takes one ordered sequence
of `Section` and `Generated` pieces and the set's ending instead of the plan's
`arrange(preamble, sections, generated)`, because a first render and a
revision place generated material anywhere in a file and the separator needs
the ending; `GeneratedHeading` adds `date`; `SectionKind` has four members,
`curated` covering a curated heading that names a version (released or not is
decided from the history in Step 4); `parse_generated_file` takes the root's
ending for an archive; `check_root_preamble` returns the links it read, for
the archive checks of later steps. The settings builders and the planning
factory the plan places in `changelog_support.py` come with Steps 7 and 10,
which first use them.

Writer notes: `.reviews/a.changelog-management.step3.journal.md` and
`.reviews/a.changelog-management.step3.handoff.md`.

### Change summary for step 3 changelog-management (round 3)

Staged paths (16), grouped in the root `a.commit` from least to most
dependent:

1. `feat(release): read changelog lines and fences`:
   `tools/release_workflow/changelog/text.py`
2. `feat(release): parse generated and curated headings`:
   `tools/release_workflow/changelog/headings.py`
3. `feat(release): model changelog files as byte spans`:
   `tools/release_workflow/changelog/document.py`,
   `tools/release_workflow/changelog/__init__.py`
4. `test(release): cover the changelog document model`:
   `tests/unit/tools/release_workflow/changelog_support.py`,
   `tests/unit/tools/release_workflow/test_changelog_text/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_pbt.py`,
   `tests/unit/tools/release_workflow/test_changelog_headings/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_headings/test_changelog_headings_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_headings/test_changelog_headings_pbt.py`,
   `tests/unit/tools/release_workflow/test_changelog_document/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_document/test_changelog_preamble_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_pbt.py`
5. `docs(changelog-management): record step 3 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Each feature commit imports only the modules of earlier groups, so every
commit imports cleanly. The membership and order are unchanged since round 1;
the bodies of groups 2 to 5 describe the repaired behavior (hash letters in
either case, `version_number`, the linear scan, newest-first and forward
links, `digit_limit`, and the round 1 and 2 repairs in the validation
record). Round 2 changed `document.py` and `test_changelog_preamble_tdd.py`
(groups 3 and 4) and the validation plan (group 5).
`commit-plan-check.bat --format json` reports the plan ready (exit 0).

### Writer response for step 3 changelog-management (round 3)

Writer response:

The round 2 finding is accepted and repaired. The settings refuse a declared
archive range whose `from` is higher than its `to` (`changelog/settings.py`),
and a link read from an existing root skipped that check; `_link_at` now
applies it first, so a backwards link is refused whether it comes first or
below a newer link, and a one-version range stays valid.

The reviewer's staged validation-plan edit set the Step 3 verdict to "No"
with the missing-work item. After the repair the writer's implementation
check sets it back to "Yes. Step 3 has been fully implemented.", records the
repair under "Code review round 2 repair" in place of the missing-work list,
and updates the coverage list. This follows the repair; it does not dispute
the finding.

The round 1 responses stand, including the note on the unbounded `int`
conversion left in modules committed before Step 3.

### Reviewer focus for step 3 changelog-management (round 3)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-3-round-3 -->

## Round 3 by reviewer - Step 3

- Recorded: 2026-12-07T10:32:00+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 3
- Outcome: answer

### Assessed index identity for step 3 changelog-management (exchange 1) (round 3)

Baseline index tree: 39280cbda75c8bed79cc757f240b3f744e344c86

Assessed index tree: 39280cbda75c8bed79cc757f240b3f744e344c86

### Implementation check for step 3 changelog-management (exchange 1) (round 3)

Result:

Yes. Step 3 has been fully implemented.

`_link_at` checks the numeric endpoints of every root archive link before it compares neighboring links. The tests exercise reversed bounds at lines 9 and 10, check the file, line and status 2, and accept equal endpoints in both positions. The four round 1 fixes and their regression tests are present in the assessed tree.

Validation plan effects:

The writer updated the step 3 validation record with the repaired behavior and regression cases. Its Yes verdict matches the staged implementation.

### Pre-repair mandatory checks and coverage for step 3 changelog-management (exchange 1) (round 3)

The requestor reports 74 passing tests in the document test directory, followed by 8,680 passing tests and 100% measured line coverage of `tools` in the whole-suite speed walk. The walk exited 0 with no exclusions or duration outliers. The reviewer verified the assertions against the staged implementation.

### Resolved validation set and sources for step 3 changelog-management (exchange 1) (round 3)

`ghog day --full=speed --whole-suite` (project), with the whole-suite scope bound to this exchange.

### Resolver drift and direction for step 3 changelog-management (exchange 1) (round 3)

The current resolver returned the same command and source as the request.

### Repository state around validation for step 3 changelog-management (exchange 1) (round 3)

The request and assessed index trees match. The umbrella digest and all 16 captured paths matched before and after the review.

### Repair inventory for step 3 changelog-management (exchange 1) (round 3)

Repairs made: None.

Paths staged: None.

### Commit plan assessment for step 3 changelog-management (exchange 1) (round 3)

The independent checker exited 0 with state `valid`, ready true, 16 staged paths and zero diagnostics. The groups follow dependency order, and the proposed messages describe the final behavior and validation.

- `feat(release): read changelog lines and fences` covers `tools/release_workflow/changelog/text.py`.
- `feat(release): parse generated and curated headings` covers `tools/release_workflow/changelog/headings.py`.
- `feat(release): model changelog files as byte spans` covers `tools/release_workflow/changelog/document.py`, `tools/release_workflow/changelog/__init__.py`.
- `test(release): cover the changelog document model` covers `tests/unit/tools/release_workflow/changelog_support.py`, `tests/unit/tools/release_workflow/test_changelog_text/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_pbt.py`, `tests/unit/tools/release_workflow/test_changelog_headings/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_headings/test_changelog_headings_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_headings/test_changelog_headings_pbt.py`, `tests/unit/tools/release_workflow/test_changelog_document/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_document/test_changelog_preamble_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_pbt.py`.
- `docs(changelog-management): record step 3 validation` covers `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`.

### Findings and boundaries for step 3 changelog-management (exchange 1) (round 3)

Unresolved findings: None.

Boundary-crossing work: None.

### Writer instructions for step 3 changelog-management (exchange 1) (round 3)

The staged step is ready for the human commit decision.

### Decision rationale for step 3 changelog-management (exchange 1) (round 3)

All six readiness checks pass. The exchange identifies the assessed tree and step, the implementation meets the step criteria, and the submitted validation and static coverage review support it. All staged paths belong to the step, all five findings are resolved, and the commit plan covers the staged changes. The reviewer made no repairs this round.

### Final reviewer decision for step 3 changelog-management (exchange 1) (round 3)

Decision: commit-ready (advisory). The evidence floor is complete, but this recommendation does not authorize a commit; authority remains at the durable human gate.

<!-- review-entry-id: answer-step-3-round-3 -->

## Round 3 by human - Step 3 - human-confirmation

- Recorded: 2026-12-07T17:36:52+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 3
- Outcome: human-confirmation

Human choice: Commit
Outcome: continue-owning-workflow

<!-- review-entry-id: human-confirmation-round-3 -->

## Round 1 by requestor - Step 4

- Recorded: 2026-12-08T08:10:58+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Implementation step: 4
- Outcome: request

### Review identity for step 4 changelog-management (round 1)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 4
Review round: 1

### Code review evidence for step 4 changelog-management (round 1)

request_index_tree: 0bf28ba1b4af30c5df9f7c97733563f93eb6edbb
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: test(release): lower the overlap property examples
group 1 path: tests/unit/tools/release_workflow/test_changelog_settings/test_changelog_settings_pbt.py
group 2: feat(release): classify the version.txt version
group 2 path: tools/release_workflow/changelog/classification.py
group 2 path: tools/release_workflow/changelog/__init__.py
group 3: test(release): cover version classification
group 3 path: tests/unit/tools/release_workflow/changelog_history_support.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_classification/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_classification/test_changelog_classification_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_classification/test_changelog_agreement_tdd.py
group 4: docs(changelog-management): record step 4 validation
group 4 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/changelog_history_support.py
staged path: tests/unit/tools/release_workflow/test_changelog_classification/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_classification/test_changelog_agreement_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_classification/test_changelog_classification_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_settings/test_changelog_settings_pbt.py
staged path: tools/release_workflow/changelog/__init__.py
staged path: tools/release_workflow/changelog/classification.py
```

### Validation scope for step 4 changelog-management (round 1)

Validation scope: the whole suite.

### Requestor assessment for step 4 changelog-management (round 1)

Step 4 is fully implemented: every deliverable the plan lists for it is in the
staged work, and the validation plan's Step 4 section records it with its
evidence and the call shapes chosen beside the plan's names.

- Tests: `ghog day --full=speed --whole-suite`, the command
  `pw scope day --full=speed` resolves for this effort, reports 8712 tests
  passing, coverage 100 over `tools`, no duration outlier and no exclusion
  (`exit=0`, `proof=speed`) on the staged tree. Before it, the red
  `ghog single` stopped at collection on the missing `changelog.classification`
  module, then the 32 new tests passed (20 classification, 12 agreement).
- Static checks: `ghog check` (ruff, pyright strict, ty, radon, vulture, the
  big-file gate, the Markdown check and end-of-file) passes in that walk, after
  the first walk's findings were fixed: a test with six parameters (its class,
  reachability and HEAD position now one tuple parameter) and a radon grade C
  for `check_agreement` (split into `_released`, `_without_section` and
  `_without_release`). `markdown-check` and cSpell report nothing on the
  changed validation plan.
- Grep check: `rg -n 'git\.' tools/release_workflow/changelog/classification.py`
  finds no match; the module works on the history and tags it is given.
- Coverage: 100 percent line coverage of `tools`, with no pragma added; the
  `test_changelog_classification/` folder reaches every line of
  `classification.py`.
- Architecture: `classification.py` imports only domain modules (`headings`,
  `settings.Mode`, `text`, `sources.model.VersionToken`,
  `tags.BoundaryClass`; the other `tags` and `document` types for annotations
  only); it reads no file, starts no process and calls no port.
- Performance: classification is one pass over one release's aliases; the
  agreement check builds sets of version keys and makes one pass over the
  releases and one over the sections, O(S + R); duplicates use one dictionary;
  nothing is sorted except one release's alias names in a message.
- Feature integrity: no existing module changes besides the package docstring
  and one Step 1 property test given CPU margin (25 to 12 examples, the reason
  in its docstring); nothing calls the new module before the planning steps.
- Line counts: every file stays under 550 lines (`classification.py` 286); the
  estimates exceeded (`changelog_history_support.py` 114 against 90) are
  recorded as variance.

### Implementation report for step 4 changelog-management (round 1)

Step 4 adds the version classification and the release agreement checks: one
pure module of the `changelog` package that works on the release history and
the version reservation Step 1's selector functions return, and on the
sections Step 3's document model parses. It reads no file, starts no process
and makes no Git call.

- `tools/release_workflow/changelog/classification.py` (new):
  - `Case` (`ON_HEAD`, `BELOW_HEAD`, `RESERVED`, `TARGET`) and the frozen
    `Classification(case, version, token, reserving, baseline)`, where
    `version` is the core `X.Y.Z`, `token` the `version.txt` token as written,
    `reserving` the `tags.Reservation` values naming the version and
    `baseline` the HEAD selection's eligible release.
    `Classification.heading(title)` writes the target's unreleased heading in
    the token's spelling, `## [v0.15.0-SNAPSHOT unreleased] <title>` or
    `## [v0.15.0 unreleased] <title>`, the title after one space when given.
  - `classify(token, reservations, history)`: a reserving tag of an ambiguous
    release fails with status 2 in every case; no reserving tag gives
    `TARGET`; every reserving tag eligible and reachable from HEAD gives
    `ON_HEAD` when one is on HEAD, else `BELOW_HEAD`; anything else
    (unvalidated engine release, or a tag HEAD does not reach) gives
    `RESERVED`. A reachable ambiguous tag never reaches `classify`: Step 1's
    `release_history` refuses it first with the selector's own status 2
    message.
  - `refusal(classification, mode)`: case 2 refuses a generated refresh only;
    case 3 refuses both modes, naming the tags and their state (`an
    unvalidated engine release`, `an unvalidated engine release HEAD does not
    reach`, `which HEAD does not reach`) and the way out (`crel` for an
    unvalidated release HEAD reaches, `uver` for a version taken elsewhere).
    Cases 1 and 4 are never refused.
  - `notice(classification, mode, sections)`: curated validation's two notices
    from the design's table, case 2 pointing to `uver` and a target without
    its curated section ("the section for 0.0.25 is still to write"); a
    generated changelog has none.
  - `check_agreement(sections, history, *, target, mode, at_release)`: one
    `ChangelogError` listing every eligible release HEAD reaches without a
    released section, then every released section no such release names, at
    its file and line, saying when only an unvalidated engine release (from
    the history's `excluded`) names it. Released sections are the generated
    released form, or each curated heading naming a version; unreleased
    sections and headings naming no version are left out. The target is
    exempt from the missing-tag direction; with `at_release` its own section
    is required, reported once when the target already has its tag.
  - `check_duplicates(sections)`: every version with several released
    sections, in one file or several, named with every place, even with equal
    bytes.
  - `check_target_heading(sections, classification)`: for a `TARGET` version,
    each released-form heading of that version fails at its file and line,
    naming both causes (an interrupted release, a hand edit) and both ways out
    (restore `version.txt` and `CHANGELOG.md` from the last commit, or the
    unreleased heading ready to type with the existing title).
- `tools/release_workflow/changelog/__init__.py`: the docstring names
  `classification`; still no import at load time.
- Tests: `changelog_history_support.py` (declared linear histories with side
  commits HEAD does not reach, the four annotations, tagger dates, aliases
  sharing one tag object or not, workspace-halo's tags, and
  `Repository.observe` reading `release_history` and `version_reservation`);
  `test_changelog_classification/` with `test_changelog_classification_tdd.py`
  (20 tests) and `test_changelog_agreement_tdd.py` (12 tests), asserting every
  refusal, notice and listed mismatch word for word.
- `tests/unit/tools/release_workflow/test_changelog_settings/test_changelog_settings_pbt.py`
  (Step 1 test, outside this step's plan list): `test_any_overlap_is_refused`
  draws 12 examples instead of 25, with the reason in the module docstring. It
  passes alone (0.078 s of CPU recorded) but stopped the speed walk under the
  full suite's load at 0.140 s against the 0.1 s lifecycle budget, as it did at
  0.109 s during Step 3; lowering its examples gives it margin instead of
  re-measuring it.
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: Step 4
  recorded as implemented, with call shapes, line counts, evidence and checks;
  the opening theme sentence names Steps 1 to 4.

Recorded choices beside the plan's text: `notice` is added for the curated
column of the design's case table, which Step 9 reports;
`Classification.heading` gives case 4's heading; `check_agreement`'s `target`
is a `VersionToken` or `None`, exempt always and required only with
`at_release`; the case is read from the reservations (the boundary class,
reachability and HEAD position item 2 computes) and the history supplies the
baseline. No property test: the case table is covered exhaustively by
parametrization over class, reachability and HEAD position, and the checks are
set comparisons.

Writer notes: `.reviews/a.changelog-management.step4.journal.md` and
`.reviews/a.changelog-management.step4.handoff.md`.

### Change summary for step 4 changelog-management (round 1)

Staged paths (8), grouped in the root `a.commit` from least to most
dependent:

1. `test(release): lower the overlap property examples`:
   `tests/unit/tools/release_workflow/test_changelog_settings/test_changelog_settings_pbt.py`
2. `feat(release): classify the version.txt version`:
   `tools/release_workflow/changelog/classification.py`,
   `tools/release_workflow/changelog/__init__.py`
3. `test(release): cover version classification`:
   `tests/unit/tools/release_workflow/changelog_history_support.py`,
   `tests/unit/tools/release_workflow/test_changelog_classification/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_classification/test_changelog_classification_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_classification/test_changelog_agreement_tdd.py`
4. `docs(changelog-management): record step 4 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Group 1 changes only a Step 1 property test; the feature commit imports only
modules already committed (Steps 1 and 3), so every commit imports cleanly.
`commit-plan-check.bat --format json` reports the plan ready (exit 0).

### Writer response for step 4 changelog-management (round 1)

Writer response:

First round of this exchange: no earlier feedback to accept or dispute.

### Reviewer focus for step 4 changelog-management (round 1)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-4-round-1 -->

## Round 1 by reviewer - Step 4

- Recorded: 2026-12-08T08:54:07+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 4
- Outcome: answer

### Assessed index identity for step 4 changelog-management (exchange 1) (round 1)

Baseline index tree: 0bf28ba1b4af30c5df9f7c97733563f93eb6edbb

Assessed index tree: d0211462ed861136fe073b1f7086767152f241e8

### Implementation check for step 4 changelog-management (exchange 1) (round 1)

Result:

No. Step 4 has NOT been fully implemented.

The four classification cases and the agreement and duplicate checks follow the plan. The Q08 safeguard detects the interrupted release. Its diagnostic escapes valid title text in the suggested replacement heading.

Validation plan effects:

Updated and staged only the step 4 assessment, missing work, test coverage discussion and feature integrity conclusion in the validation plan.

### Pre-repair mandatory checks and coverage for step 4 changelog-management (exchange 1) (round 1)

The writer reports 8,712 tests passed and 100% measured line coverage of tools. The reviewer ran the bound affected check with coverage disabled. It exited 0 and testmon selected zero tests. The existing safeguard cases use plain titles or empty titles.

### Resolved validation set and sources for step 4 changelog-management (exchange 1) (round 1)

`ghog day --full=speed --whole-suite` from the project default with whole-suite scope.

### Resolver drift and direction for step 4 changelog-management (exchange 1) (round 1)

No drift. The built-in project command and whole-suite selector match the request. There are no additional plan or request commands in the resolved set.

### Repository state around validation for step 4 changelog-management (exchange 1) (round 1)

The request and baseline index trees matched. The umbrella digest matched before and after review. The only tracked difference during assessment was the attributable step 4 validation-plan edit. The affected check refreshed the ignored log.

### Repair inventory for step 4 changelog-management (exchange 1) (round 1)

Repairs made:

- Review metadata only. Updated the step 4 validation verdict and recorded the missing regression case.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

### Commit plan assessment for step 4 changelog-management (exchange 1) (round 1)

The independent checker returned exit 0, state valid, ready true, with eight staged paths and no diagnostics. The ordered subjects were `test(release): lower the overlap property examples`, `feat(release): classify the version.txt version`, `test(release): cover version classification`, `docs(changelog-management): record step 4 validation`. Group membership and order matched the staged work. Refresh the documentation group body after correcting the safeguard and updating the verdict.

### Findings and boundaries for step 4 changelog-management (exchange 1) (round 1)

Unresolved findings:

- `classification.py`, `_released_target`: using `unreleased!r` displays a Python string literal. For a released heading titled `C:\SDK`, the replacement contains `C:\\SDK`. Copying the suggested Markdown changes the title.

Boundary-crossing work: None.

### Writer instructions for step 4 changelog-management (exchange 1) (round 1)

Print the replacement heading on a line that can be copied verbatim. Cover a title containing a literal backslash, check that the replacement preserves it, and retain the current cause and recovery information. Refresh the validation record and commit plan before resubmission.

### Decision rationale for step 4 changelog-management (exchange 1) (round 1)

Identity and staging attribution passed. The staged code implements the four case decisions and checks agreement in linear passes. The literal-heading regression leaves implementation completeness, behavioral test coverage and the unresolved-findings check open. The mechanical commit plan passed.

### Final reviewer decision for step 4 changelog-management (exchange 1) (round 1)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-4-round-1 -->

## Round 2 by requestor - Step 4

- Recorded: 2026-12-08T09:10:05+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 4
- Outcome: request

### Review identity for step 4 changelog-management (round 2)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 4
Review round: 2

### Code review evidence for step 4 changelog-management (round 2)

request_index_tree: 2873f761a122489f63929eabe155379c340bdc60
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: test(release): lower the overlap property examples
group 1 path: tests/unit/tools/release_workflow/test_changelog_settings/test_changelog_settings_pbt.py
group 2: feat(release): classify the version.txt version
group 2 path: tools/release_workflow/changelog/classification.py
group 2 path: tools/release_workflow/changelog/__init__.py
group 3: test(release): cover version classification
group 3 path: tests/unit/tools/release_workflow/changelog_history_support.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_classification/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_classification/test_changelog_classification_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_classification/test_changelog_agreement_tdd.py
group 4: docs(changelog-management): record step 4 validation
group 4 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/changelog_history_support.py
staged path: tests/unit/tools/release_workflow/test_changelog_classification/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_classification/test_changelog_agreement_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_classification/test_changelog_classification_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_settings/test_changelog_settings_pbt.py
staged path: tools/release_workflow/changelog/__init__.py
staged path: tools/release_workflow/changelog/classification.py
```

### Validation scope for step 4 changelog-management (round 2)

Validation scope: the whole suite.

### Requestor assessment for step 4 changelog-management (round 2)

Step 4 is fully implemented: every deliverable the plan lists for it is in the
staged work, and the validation plan's Step 4 section records it with its
evidence and the call shapes chosen beside the plan's names. Round 1's finding
is repaired: the safeguard shows both headings as written, the unreleased one
alone on the message's last line, and a title `C:\SDK` keeps its one
backslash.

- Tests: `ghog day --full=speed --whole-suite`, the command
  `pw scope day --full=speed` resolves for this effort, reports 8712 tests
  passing, coverage 100 over `tools`, no duration outlier and no exclusion
  (`exit=0`, `proof=speed`) on the staged tree. Before it, the red
  `ghog single` stopped at collection on the missing `changelog.classification`
  module, then the 32 new tests passed (20 classification, 12 agreement);
  after the round 1 repair, `ghog single` on `test_changelog_classification`
  passes the 32 again. The first speed walk on the repaired tree stopped on
  three CPU overruns under the full suite's load, all outside this step
  (Step 1's `[99-declared24]` selector fixture and two
  `test_audit_declarations_tdd.py` tests), each passing in focus at 0.078 s,
  0.031 s and 0.016 s; the rerun on the same tree passes with no exclusion.
- Static checks: `ghog check` (ruff, pyright strict, ty, radon, vulture, the
  big-file gate, the Markdown check and end-of-file) passes in that walk, after
  the first walk's findings were fixed: a test with six parameters (its class,
  reachability and HEAD position now one tuple parameter) and a radon grade C
  for `check_agreement` (split into `_released`, `_without_section` and
  `_without_release`). `markdown-check` and cSpell report nothing on the
  changed validation plan.
- Grep check: `rg -n 'git\.' tools/release_workflow/changelog/classification.py`
  finds no match; the module works on the history and tags it is given.
- Coverage: 100 percent line coverage of `tools`, with no pragma added; the
  `test_changelog_classification/` folder reaches every line of
  `classification.py`.
- Architecture: `classification.py` imports only domain modules (`headings`,
  `settings.Mode`, `text`, `sources.model.VersionToken`,
  `tags.BoundaryClass`; the other `tags` and `document` types for annotations
  only); it reads no file, starts no process and calls no port.
- Performance: classification is one pass over one release's aliases; the
  agreement check builds sets of version keys and makes one pass over the
  releases and one over the sections, O(S + R); duplicates use one dictionary;
  nothing is sorted except one release's alias names in a message.
- Feature integrity: no existing module changes besides the package docstring
  and one Step 1 property test given CPU margin (25 to 12 examples, the reason
  in its docstring); nothing calls the new module before the planning steps.
- Line counts: every file stays under 550 lines (`classification.py` 289); the
  estimates exceeded (`changelog_history_support.py` 114 against 90) are
  recorded as variance.

### Implementation report for step 4 changelog-management (round 2)

Step 4 adds the version classification and the release agreement checks: one
pure module of the `changelog` package that works on the release history and
the version reservation Step 1's selector functions return, and on the
sections Step 3's document model parses. It reads no file, starts no process
and makes no Git call.

- `tools/release_workflow/changelog/classification.py` (new):
  - `Case` (`ON_HEAD`, `BELOW_HEAD`, `RESERVED`, `TARGET`) and the frozen
    `Classification(case, version, token, reserving, baseline)`, where
    `version` is the core `X.Y.Z`, `token` the `version.txt` token as written,
    `reserving` the `tags.Reservation` values naming the version and
    `baseline` the HEAD selection's eligible release.
    `Classification.heading(title)` writes the target's unreleased heading in
    the token's spelling, `## [v0.15.0-SNAPSHOT unreleased] <title>` or
    `## [v0.15.0 unreleased] <title>`, the title after one space when given.
  - `classify(token, reservations, history)`: a reserving tag of an ambiguous
    release fails with status 2 in every case; no reserving tag gives
    `TARGET`; every reserving tag eligible and reachable from HEAD gives
    `ON_HEAD` when one is on HEAD, else `BELOW_HEAD`; anything else
    (unvalidated engine release, or a tag HEAD does not reach) gives
    `RESERVED`. A reachable ambiguous tag never reaches `classify`: Step 1's
    `release_history` refuses it first with the selector's own status 2
    message.
  - `refusal(classification, mode)`: case 2 refuses a generated refresh only;
    case 3 refuses both modes, naming the tags and their state (`an
    unvalidated engine release`, `an unvalidated engine release HEAD does not
    reach`, `which HEAD does not reach`) and the way out (`crel` for an
    unvalidated release HEAD reaches, `uver` for a version taken elsewhere).
    Cases 1 and 4 are never refused.
  - `notice(classification, mode, sections)`: curated validation's two notices
    from the design's table, case 2 pointing to `uver` and a target without
    its curated section ("the section for 0.0.25 is still to write"); a
    generated changelog has none.
  - `check_agreement(sections, history, *, target, mode, at_release)`: one
    `ChangelogError` listing every eligible release HEAD reaches without a
    released section, then every released section no such release names, at
    its file and line, saying when only an unvalidated engine release (from
    the history's `excluded`) names it. Released sections are the generated
    released form, or each curated heading naming a version; unreleased
    sections and headings naming no version are left out. The target is
    exempt from the missing-tag direction; with `at_release` its own section
    is required, reported once when the target already has its tag.
  - `check_duplicates(sections)`: every version with several released
    sections, in one file or several, named with every place, even with equal
    bytes.
  - `check_target_heading(sections, classification)`: for a `TARGET` version,
    each released-form heading of that version fails at its file and line,
    naming both causes (an interrupted release, a hand edit) and both ways out
    (restore `version.txt` and `CHANGELOG.md` from the last commit, or the
    unreleased heading with the existing title). The found heading is quoted
    as written, and the unreleased heading stands alone on the message's last
    line, as written, so it can be copied as is: a title `C:\SDK` keeps its
    one backslash (round 1 printed both as Python string literals).
- `tools/release_workflow/changelog/__init__.py`: the docstring names
  `classification`; still no import at load time.
- Tests: `changelog_history_support.py` (declared linear histories with side
  commits HEAD does not reach, the four annotations, tagger dates, aliases
  sharing one tag object or not, workspace-halo's tags, and
  `Repository.observe` reading `release_history` and `version_reservation`);
  `test_changelog_classification/` with `test_changelog_classification_tdd.py`
  (20 tests) and `test_changelog_agreement_tdd.py` (12 tests), asserting every
  refusal, notice and listed mismatch word for word; the safeguard test uses
  the title `Stopwatch Two in C:\SDK`, checks the whole message and one
  backslash on its last line, and the date-less test checks that last line is
  exactly `## [v0.15.0 unreleased]`.
- `tests/unit/tools/release_workflow/test_changelog_settings/test_changelog_settings_pbt.py`
  (Step 1 test, outside this step's plan list): `test_any_overlap_is_refused`
  draws 12 examples instead of 25, with the reason in the module docstring. It
  passes alone (0.078 s of CPU recorded) but stopped the speed walk under the
  full suite's load at 0.140 s against the 0.1 s lifecycle budget, as it did at
  0.109 s during Step 3; lowering its examples gives it margin instead of
  re-measuring it.
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: Step 4
  recorded as implemented, with call shapes, line counts, evidence and checks;
  the opening theme sentence names Steps 1 to 4.

Recorded choices beside the plan's text: `notice` is added for the curated
column of the design's case table, which Step 9 reports;
`Classification.heading` gives case 4's heading; `check_agreement`'s `target`
is a `VersionToken` or `None`, exempt always and required only with
`at_release`; the case is read from the reservations (the boundary class,
reachability and HEAD position item 2 computes) and the history supplies the
baseline. No property test: the case table is covered exhaustively by
parametrization over class, reachability and HEAD position, and the checks are
set comparisons.

Writer notes: `.reviews/a.changelog-management.step4.journal.md` and
`.reviews/a.changelog-management.step4.handoff.md`.

### Change summary for step 4 changelog-management (round 2)

Staged paths (8), grouped in the root `a.commit` from least to most
dependent:

1. `test(release): lower the overlap property examples`:
   `tests/unit/tools/release_workflow/test_changelog_settings/test_changelog_settings_pbt.py`
2. `feat(release): classify the version.txt version`:
   `tools/release_workflow/changelog/classification.py`,
   `tools/release_workflow/changelog/__init__.py`
3. `test(release): cover version classification`:
   `tests/unit/tools/release_workflow/changelog_history_support.py`,
   `tests/unit/tools/release_workflow/test_changelog_classification/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_classification/test_changelog_classification_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_classification/test_changelog_agreement_tdd.py`
4. `docs(changelog-management): record step 4 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Group 1 changes only a Step 1 property test; the feature commit imports only
modules already committed (Steps 1 and 3), so every commit imports cleanly.
`commit-plan-check.bat --format json` reports the plan ready (exit 0).

### Writer response for step 4 changelog-management (round 2)

Writer response:

Round 1 asked for one repair; it is accepted and done.

- Finding: `_released_target` printed the suggested heading with `!r`, so a
  released heading titled `C:\SDK` suggested `C:\\SDK`, and copying it changed
  the title. Accepted. The found heading also used `!r` and showed the same
  doubling, so both changed:
  - the found heading is quoted as written: `'## [v0.15.0] - 2026-12-08 -
    Stopwatch Two in C:\SDK' is a released heading for 0.15.0, ...`;
  - the message keeps both causes and both ways out, and ends with `or change
    the heading back to this line:` followed, on its own last line, by the
    unreleased heading as written, such as
    `## [v0.15.0-SNAPSHOT unreleased] Stopwatch Two in C:\SDK`, which can be
    copied verbatim; several such headings are still listed one after another;
  - the function's docstring is raw and says the headings are never Python
    literals.
- Test: `test_a_released_heading_for_the_untagged_target_names_both_causes`
  now uses the title `Stopwatch Two in C:\SDK`, asserts the whole message and
  status 2, and asserts the last line holds exactly one backslash; the
  date-less test asserts that last line is exactly `## [v0.15.0 unreleased]`.
  `ghog single` on `test_changelog_classification` passes the 32 tests.
- Validation record: the reviewer's staged verdict "No" and its missing-work
  note are replaced by "Yes" with the round 1 repair; the safeguard bullet,
  the coverage and feature-integrity text and the line counts
  (`classification.py` 289, `test_changelog_agreement_tdd.py` 249) follow the
  repair.
- Commit plan: groups 2 to 4 describe the copied heading and the backslash
  test; group 4 names the round 1 repair. `commit-plan-check` reports the
  plan ready with the same 8 paths and 4 groups.

### Reviewer focus for step 4 changelog-management (round 2)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-4-round-2 -->

## Round 2 by reviewer - Step 4

- Recorded: 2026-12-08T09:12:03+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 4
- Outcome: answer

### Assessed index identity for step 4 changelog-management (exchange 1) (round 2)

Baseline index tree: 2873f761a122489f63929eabe155379c340bdc60

Assessed index tree: 2873f761a122489f63929eabe155379c340bdc60

### Implementation check for step 4 changelog-management (exchange 1) (round 2)

Result:

Yes. Step 4 has been fully implemented.

The classification, agreement and duplicate checks meet the step criteria. The revised safeguard prints the replacement heading on its own line with the original title. Its regression test checks the complete diagnostic, status 2 and a single literal backslash. The empty-title test also checks the exact replacement line.

Validation plan effects:

The writer updated the step 4 record to document the repaired behavior and regression test. The recorded verdict agrees with this assessment.

### Pre-repair mandatory checks and coverage for step 4 changelog-management (exchange 1) (round 2)

The writer reports 32 focused tests passed on the repair and 8,712 tests passed in the full speed run, with 100% measured line coverage of tools and no exclusions. This round independently inspected the staged implementation and tests. The full-suite results are writer evidence.

### Resolved validation set and sources for step 4 changelog-management (exchange 1) (round 2)

`ghog day --full=speed --whole-suite`, from the project default and the bound whole-suite scope.

### Resolver drift and direction for step 4 changelog-management (exchange 1) (round 2)

No drift. The default command, whole-suite selector and project provenance agree with the request.

### Repository state around validation for step 4 changelog-management (exchange 1) (round 2)

The request and assessed index trees matched. The umbrella digest and all monitored validation paths remained unchanged through this round.

### Repair inventory for step 4 changelog-management (exchange 1) (round 2)

Repairs made: None.

Paths staged: None.

### Commit plan assessment for step 4 changelog-management (exchange 1) (round 2)

Independent checker exit 0, state valid, ready true, eight staged files and no diagnostics. The ordered groups are `test(release): lower the overlap property examples` (1 file), `feat(release): classify the version.txt version` (2 files), `test(release): cover version classification` (4 files), `docs(changelog-management): record step 4 validation` (1 file). Groups 2 through 4 describe the revised safeguard, test and validation. The separate timing change retains the Step 1 property assertions.

### Findings and boundaries for step 4 changelog-management (exchange 1) (round 2)

Unresolved findings: None.

Boundary-crossing work: None.

### Writer instructions for step 4 changelog-management (exchange 1) (round 2)

Present the advisory commit-ready recommendation at the human decision gate.

### Decision rationale for step 4 changelog-management (exchange 1) (round 2)

Identity, implementation completeness, validation evidence, staged scope, resolution of the carried finding and commit grouping all pass. The writer supplied the repair before this round. Commit-ready is advisory.

### Final reviewer decision for step 4 changelog-management (exchange 1) (round 2)

Decision: commit-ready (advisory). The evidence floor is complete, but this recommendation does not authorize a commit; authority remains at the durable human gate.

<!-- review-entry-id: answer-step-4-round-2 -->

## Round 2 by human - Step 4 - human-confirmation

- Recorded: 2026-12-08T10:11:47+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 4
- Outcome: human-confirmation

Human choice: Commit
Outcome: continue-owning-workflow

<!-- review-entry-id: human-confirmation-round-2 -->

## Round 1 by requestor - Step 5

- Recorded: 2026-12-08T11:38:46+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Implementation step: 5
- Outcome: request

### Review identity for step 5 changelog-management (round 1)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 5
Review round: 1

### Code review evidence for step 5 changelog-management (round 1)

request_index_tree: aa5b8e1bb68b040f85b5619180a3bdf2d5664df0
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): run changelog fix rules on bytes
group 1 path: tools/release_workflow/changelog/rules.py
group 1 path: templates/changelog-fixes.template.toml
group 2: feat(release): convert legacy changelog fix files
group 2 path: tools/release_workflow/changelog/legacy_rules.py
group 2 path: tools/release_workflow/changelog/__init__.py
group 3: test(release): cover fix rules and the Perl corpus
group 3 path: tests/unit/tools/release_workflow/changelog_support.py
group 3 path: tests/unit/tools/release_workflow/changelog_perl_corpus.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_rules/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_rules/perl_corpus.v1.json
group 3 path: tests/unit/tools/release_workflow/test_changelog_rules/test_changelog_rules_corpus_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_rules/test_changelog_rules_pbt.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_rules/test_changelog_rules_tdd.py
group 4: test(release): cover the legacy fix conversion
group 4 path: tests/unit/tools/release_workflow/test_changelog_legacy_rules/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_consumer_constructs_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_conversion_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_legacy_rules_pbt.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_legacy_rules_tdd.py
group 5: docs(changelog-management): record step 5 validation
group 5 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: templates/changelog-fixes.template.toml
staged path: tests/unit/tools/release_workflow/changelog_perl_corpus.py
staged path: tests/unit/tools/release_workflow/changelog_support.py
staged path: tests/unit/tools/release_workflow/test_changelog_legacy_rules/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_consumer_constructs_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_conversion_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_legacy_rules_pbt.py
staged path: tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_legacy_rules_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_rules/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_rules/perl_corpus.v1.json
staged path: tests/unit/tools/release_workflow/test_changelog_rules/test_changelog_rules_corpus_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_rules/test_changelog_rules_pbt.py
staged path: tests/unit/tools/release_workflow/test_changelog_rules/test_changelog_rules_tdd.py
staged path: tools/release_workflow/changelog/__init__.py
staged path: tools/release_workflow/changelog/legacy_rules.py
staged path: tools/release_workflow/changelog/rules.py
```

### Validation scope for step 5 changelog-management (round 1)

Validation scope: the whole suite.

### Requestor assessment for step 5 changelog-management (round 1)

Step 5 is fully implemented: every deliverable the plan lists for it is in the
staged work, and the validation plan's Step 5 section records it with its
evidence.

- Tests: `ghog day --full=speed --whole-suite`, the command
  `pw scope day --full=speed` resolves for this effort, reports 8929 tests
  passing, coverage 100 over `tools`, no duration outlier and no exclusion
  (`exit=0`, `proof=speed`) on the staged tree. Before it, `ghog single` on
  the two new test folders passed 217 tests, and `ghog day --whole-suite`
  reported `exit=0` twice.
- Perl corpus: each recording with Perl v5.42.3 shows all 49 equivalence
  cases and the built-ins giving Perl's bytes, and the `\1` case differing as
  intended; the record carries the digests of the current `rules.py` and
  `legacy_rules.py`, which the replay test checks.
- Static checks: ruff, pyright strict and radon (grade B or better, after
  splitting `_token_construct` out of `_byte_construct` and `_digit_problem`
  out of `_escape_problem`) are clean, as is the walk's `ghog check`;
  `markdown-check` and cSpell report nothing on the changed validation plan.
- Completion greps: `rg -n 're\.compile\(' tools/release_workflow/changelog/rules.py`
  shows four bytes patterns only; `rg -n 'subprocess|perl'
  tools/release_workflow/changelog` finds nothing.
- Coverage: every line of `rules.py` and `legacy_rules.py` is covered by its
  own test folder, with no pragma.
- Architecture: `rules.py` imports `re`, `tomllib`, `warnings` and the
  package's `text`; `legacy_rules.py` imports `rules`, `text` and `tomllib`.
  Only `release_rules` reads files (two read-only reads at the root); nothing
  writes a file or starts a process. The Perl runs live in the test-side
  recorder, which no test imports.
- Performance: one substitution pass per rule; the dry run adds a forward-only
  line numbering pass; the conversion is one pass over the lines and one
  tokenizer pass per pattern and replacement. Nothing is O(n^2) or
  O(n log n).
- Feature integrity: no existing module changes besides the package
  docstring and test support; the dev_workflow Perl pipeline is untouched and
  no command reaches the new modules yet.
- Private conversion run: on the consumer checkout available here (25 active
  rule pairs, where the requirement counted 32), 25 of 25 rules convert with
  no notice, and the legacy runner and the converted rules give identical
  bytes on 91 changelog texts; only that outcome is recorded.
- Line counts: every file stays under 550 lines (`rules.py` 475,
  `legacy_rules.py` 514); the estimates exceeded are recorded as variance.

### Implementation report for step 5 changelog-management (round 1)

Step 5 adds the fix rules that replace the Perl runner: a declarative
`.changelog-fixes.toml` matched on bytes, the three built-in cleanups, a dry
run, and the conversion of a legacy `.changelog.fixes`, with a Perl
differential corpus recorded by hand and replayed by the tests. No production
module starts a process or calls Perl.

- `tools/release_workflow/changelog/rules.py` (new):
  - `read_rules(content, *, path)`: UTF-8 TOML holding only `[[rule]]` tables
    with exactly `pattern` and `replace`; any other key, shape, encoding or
    invalid rule fails with status 2 naming the file or
    `rule N of .changelog-fixes.toml`.
  - `compile_pattern(text, *, rule)`: a bytes pattern on the UTF-8 text,
    compiled with warnings as errors; refuses an empty pattern, a pattern
    Python rejects or warns about, a quantifier after a non-ASCII character
    (`é+`, `x\é{2}`, verbose spacing and scoped `(?x:...)` included) and a
    non-ASCII character in a class (`[é]`). The construct check tokenizes the
    UTF-8 bytes, a non-ASCII character as one token, so its digits and spaces
    are the ASCII ones the bytes pattern reads.
  - `parse_replacement(text, groups, *, rule)` and `Replacement.expand`:
    literal text, `\1` to `\99`, `\g<N>`, `\n`, `\t`, `\\`, read as bytes;
    group 0, a group the pattern lacks, any other escape (a non-ASCII digit
    included) and a lone backslash fail when the file is read, even when the
    rule would match nothing. An unmatched group gives nothing, as in Perl.
  - `BUILT_IN_RULES` (the Perl template's three rules, `m` written inline)
    and `run_order`; `apply` runs each rule with `subn` over the whole content
    and fails naming the rule whose result is not UTF-8.
  - `dry_run(files, rules)` and `DryRunReport.lines()`: per rule and per
    file, the match count and each changed line before and after with its
    number as the earlier rules left the file; matches on one line make one
    change, a match across a newline shows its lines, a change set that
    cancels out is left out; `_Lines` numbers lines in one forward pass.
- `tools/release_workflow/changelog/legacy_rules.py` (new):
  - `parse_legacy(content, *, path)`: the `# PERL_CODE` form (only blank and
    comment lines before the marker, `push` pairs paired by position,
    trailing `#` comments dropped, unequal counts and any other statement
    refused at their line) or the `=>` form (split at the first `=>`, trimmed,
    a line without one refused).
  - `convert_pattern(source, flags, *, line, path)`: the design's closed
    subset, the flags as one `(?imsx)` prefix; every other construct refused
    naming the line and the construct, then the runner's own
    `compile_pattern`. Under `m`, a `^` is refused when the converted pattern
    can match an empty string after a lone newline, or holds a lookbehind:
    Perl's `^` never matches after the text's final newline, Python's does.
  - `convert_replacement(source, *, line, path)`: `$N`, `${N}` and `\1` to
    `\7` become `\g<N>`, each `\N` with a behavior-change notice (Perl wrote
    U+000N). Refused at their line, after Perl probes: `\8`, `\9`, `\0`,
    longer digit runs and other escapes, `$0`, a leading 0, `$N` before `[`,
    `{`, `->[` or `->{` (an element lookup; `${N}` suggested), every other
    `$` (`$)`, `$|`, a final `$`), `@` before a name, `'`, `+` or `-`, and an
    unescaped `"`. `@'` is refused in patterns too.
  - `write_toml(rules)`: one `[[rule]]` table per rule under the comments
    directly above its pattern line, copied literally; literal strings unless
    a value holds `'` or a control character; read back with `tomllib` and
    required to give the same rules. `convert(content, *, path)` returns the
    rules, the TOML bytes and every notice.
  - `rules_source(toml, legacy)` and `release_rules(root)`: the transition
    reader, which never writes.
- `tools/release_workflow/changelog/__init__.py`: the docstring names the two
  modules; still no import at load time.
- `templates/changelog-fixes.template.toml` (new): a commented starter with no
  active rule and one commented example.
- `tests/unit/tools/release_workflow/changelog_perl_corpus.py` (new, run by
  hand, imported by no test) and `test_changelog_rules/perl_corpus.v1.json`:
  51 cases recorded with Perl v5.42.3 (49 equivalence cases, the built-ins,
  the `\1` case), the local recording time and the CRLF-as-LF SHA-256 of
  `rules.py` and `legacy_rules.py`. `changelog_support.py` gains
  `CORPUS_SOURCES` and `source_digest`.
- Tests: `test_changelog_rules/` (tdd, pbt, corpus replay with the digest
  checks) and `test_changelog_legacy_rules/` (parser and subset, conversion
  and transition reader, consumer constructs with the intended `\1`
  difference, TOML round-trip property); 217 tests.
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: Step 5
  recorded as fully implemented, with the evidence and the private conversion
  run's non-identifying outcome (25 of 25 rules converted, output identical to
  the legacy runner on 91 changelog texts; the checkout available holds 25
  active rule pairs where the requirement counted 32).

Writer notes: `.reviews/a.changelog-management.step5.journal.md` and
`.reviews/a.changelog-management.step5.handoff.md`.

### Change summary for step 5 changelog-management (round 1)

Staged paths (17), grouped in the root `a.commit` from least to most
dependent:

1. `feat(release): run changelog fix rules on bytes`:
   `tools/release_workflow/changelog/rules.py`,
   `templates/changelog-fixes.template.toml`
2. `feat(release): convert legacy changelog fix files`:
   `tools/release_workflow/changelog/legacy_rules.py`,
   `tools/release_workflow/changelog/__init__.py`
3. `test(release): cover fix rules and the Perl corpus`:
   `tests/unit/tools/release_workflow/changelog_support.py`,
   `tests/unit/tools/release_workflow/changelog_perl_corpus.py`,
   `tests/unit/tools/release_workflow/test_changelog_rules/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_rules/perl_corpus.v1.json`,
   `tests/unit/tools/release_workflow/test_changelog_rules/test_changelog_rules_corpus_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_rules/test_changelog_rules_pbt.py`,
   `tests/unit/tools/release_workflow/test_changelog_rules/test_changelog_rules_tdd.py`
4. `test(release): cover the legacy fix conversion`:
   `tests/unit/tools/release_workflow/test_changelog_legacy_rules/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_consumer_constructs_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_conversion_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_legacy_rules_pbt.py`,
   `tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_legacy_rules_tdd.py`
5. `docs(changelog-management): record step 5 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Group 1 imports only Step 3's `text` module; group 2 imports group 1; the
test groups import both, so every commit imports cleanly.
`commit-plan-check.bat --format json` reports the plan ready (exit 0).

### Writer response for step 5 changelog-management (round 1)

Writer response:

First round of this exchange: no earlier feedback to accept or dispute.

### Reviewer focus for step 5 changelog-management (round 1)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-5-round-1 -->

## Round 1 by reviewer - Step 5

- Recorded: 2026-12-08T11:44:02+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 5
- Outcome: answer

### Assessed index identity for step 5 changelog-management (exchange 1) (round 1)

Baseline index tree: aa5b8e1bb68b040f85b5619180a3bdf2d5664df0

Assessed index tree: ee6874a9e9bfcfb48c426d5b3ac2e1f0577f9eb1

### Implementation check for step 5 changelog-management (exchange 1) (round 1)

Result:

No. Step 5 still permits conversions that change Perl output and dry runs that hide a line join.

Validation plan effects:

Updated the step 5 verdict and added six missing-work entries. The writer reported the whole-suite and private comparison results.

### Pre-repair mandatory checks and coverage for step 5 changelog-management (exchange 1) (round 1)

The writer reports 217 focused tests and 8,929 whole-suite tests passed, with 100% measured line coverage of tools. The reviewer assessed the staged sources, tests, corpus and validation record statically. The corpus omits the conversion edge cases below.

### Resolved validation set and sources for step 5 changelog-management (exchange 1) (round 1)

`ghog day --full=speed --whole-suite`, project source.

### Resolver drift and direction for step 5 changelog-management (exchange 1) (round 1)

No drift. The built-in project speed proof and bound whole-suite selector match the request.

### Repository state around validation for step 5 changelog-management (exchange 1) (round 1)

The index matched the request before assessment. Post-assessment comparison flagged only the attributable step 5 validation edit. The umbrella digest matched. Staged membership remained at 17 paths.

### Repair inventory for step 5 changelog-management (exchange 1) (round 1)

Repairs made:

- Review metadata only. Recorded the step 5 verdict and missing work.

Paths staged:

- docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md

### Commit plan assessment for step 5 changelog-management (exchange 1) (round 1)

Independent checker exit 0, state valid, ready true, 17 staged paths and no diagnostics. The ordered groups cover the bytes runner and template (2 paths), legacy conversion and package description (2), runner and corpus tests (7), conversion tests (5), and validation (1). Membership, ordering and conventional subjects describe the submitted changes.

### Findings and boundaries for step 5 changelog-management (exchange 1) (round 1)

Unresolved findings:

- In legacy_rules.py, _caret_diverges tests only a search starting after the newline. With qr/\n^/m on the two bytes a and LF, the match starts before that offset. Python replaces the LF, while Perl leaves it in place. Preserve Perl's anchor semantics or reject that form at its source line. Cover internal and terminal newlines.
- In legacy_rules.py, convert_pattern collapses repeated flags. Perl qr/[ a]/xx ignores the space inside the class. The converted Python (?x)[ a] also matches a space. Refuse or faithfully translate /xx and cover the case.
- In rules.py, _TOKEN consumes a literal # and everything until LF even outside verbose mode, so #[é] passes the required class check. The verbose flag also stays set after a scoped group, so (?x:a)é + wrongly rejects a quantifier on a literal space. Track the active flags and cover comments, scope exit and (?-x:...). Include the valid Python bytes quantifier é{,2}, which currently bypasses the byte check.
- In rules.py, _region stops at end - 1. Removing the first LF from a\nb leaves ab, but _change renders a on both sides and omits b. Include the following line when the replacement joins lines and assert the rendered before-and-after text.
- In rules.py, compile_pattern catches re.error and warnings, but re.compile raises OverflowError on a{4294967296}. Convert that error into the rule-numbered status-2 diagnostic and cover it through read_rules.
- The writer obtained byte-identical results on 91 texts with all 25 active rule pairs. Reconcile that count with the planned 32-rule input using private evidence. If the planned input is unavailable, retain the observed 25-rule result and mark the outstanding comparison pending. Record only the non-identifying outcome.

Boundary-crossing work: None.

### Writer instructions for step 5 changelog-management (exchange 1) (round 1)

Correct the five implementation findings and add focused regressions. Re-record the differential corpus for the revised source digests, rerun the bound speed proof, reconcile the private evidence and update step 5 before resubmission.

### Decision rationale for step 5 changelog-management (exchange 1) (round 1)

Identity, staged attribution and commit grouping pass. The conversion and reporting defects prevent implementation acceptance. The suite misses those cases and the private count remains unreconciled. Changes requested.

### Final reviewer decision for step 5 changelog-management (exchange 1) (round 1)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-5-round-1 -->

## Round 2 by requestor - Step 5

- Recorded: 2026-12-08T12:09:48+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 5
- Outcome: request

### Review identity for step 5 changelog-management (round 2)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 5
Review round: 2

### Code review evidence for step 5 changelog-management (round 2)

request_index_tree: 09d557335bee24710d9364899ed4328dae1dd097
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): run changelog fix rules on bytes
group 1 path: tools/release_workflow/changelog/rules.py
group 1 path: templates/changelog-fixes.template.toml
group 2: feat(release): convert legacy changelog fix files
group 2 path: tools/release_workflow/changelog/legacy_rules.py
group 2 path: tools/release_workflow/changelog/__init__.py
group 3: test(release): cover fix rules and the Perl corpus
group 3 path: tests/unit/tools/release_workflow/changelog_support.py
group 3 path: tests/unit/tools/release_workflow/changelog_perl_corpus.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_rules/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_rules/perl_corpus.v1.json
group 3 path: tests/unit/tools/release_workflow/test_changelog_rules/test_changelog_rules_corpus_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_rules/test_changelog_rules_pbt.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_rules/test_changelog_rules_tdd.py
group 4: test(release): cover the legacy fix conversion
group 4 path: tests/unit/tools/release_workflow/test_changelog_legacy_rules/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_consumer_constructs_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_conversion_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_legacy_rules_pbt.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_legacy_rules_tdd.py
group 5: docs(changelog-management): record step 5 validation
group 5 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: templates/changelog-fixes.template.toml
staged path: tests/unit/tools/release_workflow/changelog_perl_corpus.py
staged path: tests/unit/tools/release_workflow/changelog_support.py
staged path: tests/unit/tools/release_workflow/test_changelog_legacy_rules/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_consumer_constructs_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_conversion_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_legacy_rules_pbt.py
staged path: tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_legacy_rules_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_rules/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_rules/perl_corpus.v1.json
staged path: tests/unit/tools/release_workflow/test_changelog_rules/test_changelog_rules_corpus_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_rules/test_changelog_rules_pbt.py
staged path: tests/unit/tools/release_workflow/test_changelog_rules/test_changelog_rules_tdd.py
staged path: tools/release_workflow/changelog/__init__.py
staged path: tools/release_workflow/changelog/legacy_rules.py
staged path: tools/release_workflow/changelog/rules.py
```

### Validation scope for step 5 changelog-management (round 2)

Validation scope: the whole suite.

### Requestor assessment for step 5 changelog-management (round 2)

Step 5 is fully implemented: every deliverable the plan lists for it is in the
staged work, the six round 1 findings are repaired with regressions, and the
validation plan's Step 5 section records it with its evidence after the
repairs.

- Tests: `ghog day --full=speed --whole-suite`, the command
  `pw scope day --full=speed` resolves for this effort, reports 8946 tests
  passing, coverage 100 over `tools`, no duration outlier and no exclusion
  (`exit=0`, `proof=speed`, nothing reused) on the repaired staged tree.
  Before it, `ghog single` on the two test folders passed 234 tests, and a
  focused coverage run showed 100% of `rules.py` and `legacy_rules.py`.
- Perl corpus: the recording after the repairs, with Perl v5.42.3, shows all
  52 equivalence cases (three new ones for `^` under `m`) and the built-ins
  giving Perl's bytes, and the `\1` case differing as
  intended; the record carries the digests of the current `rules.py` and
  `legacy_rules.py`, which the replay test checks.
- Static checks: ruff, pyright strict and radon (grade B or better, after
  splitting `_token_construct` out of `_byte_construct` and `_digit_problem`
  out of `_escape_problem`; the new `_tokens`, `_scope` and `_join` grade
  B or A) are clean, as is the walk's `ghog check`;
  `markdown-check` and cSpell report nothing on the changed validation plan.
- Completion greps: `rg -n 're\.compile\(' tools/release_workflow/changelog/rules.py`
  shows four bytes patterns only; `rg -n 'subprocess|perl'
  tools/release_workflow/changelog` finds nothing.
- Coverage: every line of `rules.py` and `legacy_rules.py` is covered by its
  own test folder, with no pragma.
- Architecture: `rules.py` imports `re`, `tomllib`, `warnings` and the
  package's `text`; `legacy_rules.py` imports `rules`, `text` and `tomllib`.
  Only `release_rules` reads files (two read-only reads at the root); nothing
  writes a file or starts a process. The Perl runs live in the test-side
  recorder, which no test imports.
- Performance: one substitution pass per rule; the dry run adds a forward-only
  line numbering pass and builds the result in one growing buffer; the
  conversion is one pass over the lines and one tokenizer pass per pattern
  and replacement, plus one for the `^` rewrite under `m`; the construct
  check is one tokenizer pass with a stack of verbose flags. Nothing is O(n^2) or
  O(n log n).
- Feature integrity: no existing module changes besides the package
  docstring and test support; the dev_workflow Perl pipeline is untouched and
  no command reaches the new modules yet.
- Private conversion run, repeated after the repairs: 25 of 25 rules convert
  with no notice, and the legacy runner and the converted rules give
  identical bytes on 91 changelog texts. Reconciliation: no version of the
  consumer's fix file holds 32 rules; its 10 committed revisions hold 17 to
  25 and all convert with no refusal or notice, and every local checkout
  holds the same 25-pair file. The validation plan keeps the 25-rule result
  and marks a 32-rule comparison pending; only non-identifying outcomes are
  recorded.
- Line counts: every file stays under 550 lines (`rules.py` 532,
  `legacy_rules.py` 511); the estimates exceeded are recorded as variance.

### Implementation report for step 5 changelog-management (round 2)

Step 5 adds the fix rules that replace the Perl runner: a declarative
`.changelog-fixes.toml` matched on bytes, the three built-in cleanups, a dry
run, and the conversion of a legacy `.changelog.fixes`, with a Perl
differential corpus recorded by hand and replayed by the tests. No production
module starts a process or calls Perl.

- `tools/release_workflow/changelog/rules.py` (new):
  - `read_rules(content, *, path)`: UTF-8 TOML holding only `[[rule]]` tables
    with exactly `pattern` and `replace`; any other key, shape, encoding or
    invalid rule fails with status 2 naming the file or
    `rule N of .changelog-fixes.toml`.
  - `compile_pattern(text, *, rule)`: a bytes pattern on the UTF-8 text,
    compiled with warnings as errors; refuses an empty pattern, a pattern
    Python rejects or warns about (an `OverflowError` repeat count and a
    `RecursionError` nesting included, since round 2), a quantifier after a
    non-ASCII character (`é+`, `x\é{2}`, `é{,2}`) and a non-ASCII character
    in a class (`[é]`). The construct check steps through the UTF-8 bytes, a
    non-ASCII character as one token, with a stack of the enclosing groups'
    verbose flag: `(?#...)` counts as nothing, whitespace and `#` comments
    only where verbose holds, up to the end of a scoped `(?x:...)`, and
    `(?-x:...)` clears it.
  - `parse_replacement(text, groups, *, rule)` and `Replacement.expand`:
    literal text, `\1` to `\99`, `\g<N>`, `\n`, `\t`, `\\`, read as bytes;
    group 0, a group the pattern lacks, any other escape (a non-ASCII digit
    included) and a lone backslash fail when the file is read, even when the
    rule would match nothing. An unmatched group gives nothing, as in Perl.
  - `BUILT_IN_RULES` (the Perl template's three rules, `m` written inline)
    and `run_order`; `apply` runs each rule with `subn` over the whole content
    and fails naming the rule whose result is not UTF-8.
  - `dry_run(files, rules)` and `DryRunReport.lines()`: per rule and per
    file, the match count and each changed line before and after with its
    number as the earlier rules left the file; matches on one line make one
    change, a match across a newline shows its lines, a match that removes a
    line's newline takes the joined line on both sides (`_join`), a change
    set that cancels out is left out; `_Lines` numbers lines in one forward
    pass.
- `tools/release_workflow/changelog/legacy_rules.py` (new):
  - `parse_legacy(content, *, path)`: the `# PERL_CODE` form (only blank and
    comment lines before the marker, `push` pairs paired by position,
    trailing `#` comments dropped, unequal counts and any other statement
    refused at their line) or the `=>` form (split at the first `=>`, trimmed,
    a line without one refused).
  - `convert_pattern(source, flags, *, line, path)`: the design's closed
    subset, the flags as one `(?imsx)` prefix, `xx` refused (Perl's `xx`
    ignores spaces in classes); every other construct refused naming the
    line and the construct, then the runner's own `compile_pattern`. Under
    `m`, each `^` outside classes and escapes becomes `(?:\A|^(?!\Z))`
    (`_anchored`), Perl's `^` there: Perl's never matches after the text's
    final newline, Python's does.
  - `convert_replacement(source, *, line, path)`: `$N`, `${N}` and `\1` to
    `\7` become `\g<N>`, each `\N` with a behavior-change notice (Perl wrote
    U+000N). Refused at their line, after Perl probes: `\8`, `\9`, `\0`,
    longer digit runs and other escapes, `$0`, a leading 0, `$N` before `[`,
    `{`, `->[` or `->{` (an element lookup; `${N}` suggested), every other
    `$` (`$)`, `$|`, a final `$`), `@` before a name, `'`, `+` or `-`, and an
    unescaped `"`. `@'` is refused in patterns too.
  - `write_toml(rules)`: one `[[rule]]` table per rule under the comments
    directly above its pattern line, copied literally; literal strings unless
    a value holds `'` or a control character; read back with `tomllib` and
    required to give the same rules. `convert(content, *, path)` returns the
    rules, the TOML bytes and every notice.
  - `rules_source(toml, legacy)` and `release_rules(root)`: the transition
    reader, which never writes.
- `tools/release_workflow/changelog/__init__.py`: the docstring names the two
  modules; still no import at load time.
- `templates/changelog-fixes.template.toml` (new): a commented starter with no
  active rule and one commented example.
- `tests/unit/tools/release_workflow/changelog_perl_corpus.py` (new, run by
  hand, imported by no test) and `test_changelog_rules/perl_corpus.v1.json`:
  54 cases recorded with Perl v5.42.3 (52 equivalence cases, three of them
  `^` under `m`, the built-ins, the `\1` case), the local recording time and the CRLF-as-LF SHA-256 of
  `rules.py` and `legacy_rules.py`. `changelog_support.py` gains
  `CORPUS_SOURCES` and `source_digest`.
- Tests: `test_changelog_rules/` (tdd, pbt, corpus replay with the digest
  checks) and `test_changelog_legacy_rules/` (parser and subset, conversion
  and transition reader, consumer constructs with the intended `\1`
  difference, TOML round-trip property); 234 tests.
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: Step 5
  recorded as fully implemented after the round 1 repairs, with the evidence
  and the private conversion run's non-identifying outcome (25 of 25 rules
  converted, output identical to the legacy runner on 91 changelog texts; no
  version of the file holds the 32 rules the requirement counted, its 10
  committed revisions holding 17 to 25 and all converting, so a 32-rule
  comparison stays pending).

Writer notes: `.reviews/a.changelog-management.step5.journal.md` and
`.reviews/a.changelog-management.step5.handoff.md`.

### Change summary for step 5 changelog-management (round 2)

Staged paths (17), grouped in the root `a.commit` from least to most
dependent:

1. `feat(release): run changelog fix rules on bytes`:
   `tools/release_workflow/changelog/rules.py`,
   `templates/changelog-fixes.template.toml`
2. `feat(release): convert legacy changelog fix files`:
   `tools/release_workflow/changelog/legacy_rules.py`,
   `tools/release_workflow/changelog/__init__.py`
3. `test(release): cover fix rules and the Perl corpus`:
   `tests/unit/tools/release_workflow/changelog_support.py`,
   `tests/unit/tools/release_workflow/changelog_perl_corpus.py`,
   `tests/unit/tools/release_workflow/test_changelog_rules/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_rules/perl_corpus.v1.json`,
   `tests/unit/tools/release_workflow/test_changelog_rules/test_changelog_rules_corpus_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_rules/test_changelog_rules_pbt.py`,
   `tests/unit/tools/release_workflow/test_changelog_rules/test_changelog_rules_tdd.py`
4. `test(release): cover the legacy fix conversion`:
   `tests/unit/tools/release_workflow/test_changelog_legacy_rules/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_consumer_constructs_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_conversion_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_legacy_rules_pbt.py`,
   `tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_legacy_rules_tdd.py`
5. `docs(changelog-management): record step 5 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Group 1 imports only Step 3's `text` module; group 2 imports group 1; the
test groups import both, so every commit imports cleanly.
`commit-plan-check.bat --format json` reports the plan ready (exit 0).

Round 2 repairs change `rules.py`, `legacy_rules.py`, the corpus recorder
and its record, both TDD files and the validation plan, all already in their
groups; membership, order and subjects are unchanged.

### Writer response for step 5 changelog-management (round 2)

Writer response:

All six round 1 findings are accepted and repaired, each with focused
regressions. The reviewer's metadata edit to the validation plan is kept as
the record of round 1 and then superseded by the implementation check after
the repairs; no repair was reversed.

- Multiline caret (accepted, translated rather than refused). With the `m`
  flag, each `^` outside classes and escapes now converts to
  `(?:\A|^(?!\Z))`, which is Perl's own `^` under `m`: the start of the
  text, or after a newline that does not end the text. This replaces the
  divergence guess and its lookbehind refusal, so `qr/\n^/m` converts and
  matches an internal newline but never the terminal one. Tests cover
  `a` LF, `a` LF `b` and `a` LF LF; three new corpus cases (`^` alone, `\n^`,
  and `\n^` after a lookbehind) agree with Perl's bytes.
- `/xx` (accepted, refused). Perl probes show `ii`, `mm` and `ss` mean the
  single flag, while `qr/[ a]/xx` does not match a space. A doubled `x`
  now fails at its line with the reason; a repeated `i`, `m` or `s` still
  converts to the single flag.
- Bytes-pattern validation (accepted). The construct check now walks the
  pattern with one tokenizer step at a time and a stack of the enclosing
  groups' verbose flag: `#` starts a comment only where verbose holds,
  `(?#...)` is ignored everywhere, a scoped `(?x:...)` ends at its group and
  `(?-x:...)` clears the flag, and `{,n}` is a quantifier. Refused now:
  `#[é]`, `(?x)(?-x:#[é])`, `é{,2}`, `é(?#note)+`, `(?x:é +)`. Accepted:
  `(?x:a)é +`, `(?x)(?-x:é +)`, a verbose comment holding `[é] é+`, and every
  group opening (`(?P<n>`, `(?P=n)`, `(?(1)`, `(?<=`, `(?>`).
- Dry-run line joins (accepted). When a match ends a region's last line and
  leaves it without its newline, the region takes the next line on both
  sides: removing the first LF of `a` LF `b` reports `a`, `b` before and
  `ab` after. The test asserts the rendered lines; a deleted line still
  shows nothing after it.
- Rule-file diagnostics (accepted). `compile_pattern` also turns
  `OverflowError` (`a{4294967296}`, covered through `read_rules`) and
  `RecursionError` (a pattern nested 5000 deep) into the rule-numbered
  status-2 message.
- Private comparison (accepted, reconciled with private evidence). No
  version of the consumer's fix file holds 32 rules: its 10 committed
  revisions on every branch, remote and tag hold 17 to 25 active pairs, and
  every local checkout holds the same 25-pair file. All 10 revisions convert
  with no refusal and no notice; the comparison, run again after the
  repairs, gives 25 of 25 converted and identical bytes on 91 texts. The
  validation plan keeps that result and marks a 32-rule comparison pending
  until such an input exists.

### Reviewer focus for step 5 changelog-management (round 2)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-5-round-2 -->

## Round 2 by reviewer - Step 5

- Recorded: 2026-12-08T12:12:48+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 5
- Outcome: answer

### Assessed index identity for step 5 changelog-management (exchange 1) (round 2)

Baseline index tree: 09d557335bee24710d9364899ed4328dae1dd097

Assessed index tree: 3cad8d7f6ea7fdda2bd5aa79a3ab56c793f5027b

### Implementation check for step 5 changelog-management (exchange 1) (round 2)

Result:

No. The first-round examples are covered. Two remaining cases affect native rule validation and the accuracy of the rendered dry run.

Validation plan effects:

Updated the verdict and two missing-work entries for step 5. The private evidence now records that the 32-rule input is unavailable across the ten inspected revisions. The writer compared all 25 current rules on 91 texts.

### Pre-repair mandatory checks and coverage for step 5 changelog-management (exchange 1) (round 2)

The writer reports 234 focused and 8,946 whole-suite tests passed, with 100% measured line coverage of tools. The reviewer compared the round 1 and round 2 index trees, the new regressions and the new scanner against Python 3.13 comment handling.

### Resolved validation set and sources for step 5 changelog-management (exchange 1) (round 2)

`ghog day --full=speed --whole-suite`, project source.

### Resolver drift and direction for step 5 changelog-management (exchange 1) (round 2)

The built-in speed command and whole-suite selector match the request.

### Repository state around validation for step 5 changelog-management (exchange 1) (round 2)

The index matched the request before assessment. Comparison flagged only the attributable step 5 validation edit. The umbrella digest matched.

### Repair inventory for step 5 changelog-management (exchange 1) (round 2)

Repairs made:

- Review metadata only. Recorded the step 5 verdict and missing work.

Paths staged:

- docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md

### Commit plan assessment for step 5 changelog-management (exchange 1) (round 2)

Independent checker exit 0, state valid, ready true, 17 staged paths, no diagnostics. The ordered groups cover the runner and template (2 paths), legacy conversion (2), runner and corpus tests (7), conversion tests (5), and validation (1). Membership, ordering and conventional subjects still match the changes.

### Findings and boundaries for step 5 changelog-management (exchange 1) (round 2)

Unresolved findings:

- In rules.py, _TOKEN ends an inline comment at an escaped closing parenthesis. The valid pattern (?#x\))a then raises IndexError in _scope. Verbose comments likewise end at the first literal LF even when Python consumes it as part of an escape.
- In rules.py, _region opens a second region on the same unterminated final line for a zero-width match at EOF. Replacing a|$ with x on input a lists line 1 twice, first as x and then as xx. The correct report has two matches and one change from a to xx.

Boundary-crossing work: None.

### Writer instructions for step 5 changelog-management (exchange 1) (round 2)

Address both examples with rule-reader and dry-run regressions. Re-record the corpus against the updated source, rerun the bound proof, and resubmit.

### Decision rationale for step 5 changelog-management (exchange 1) (round 2)

Identity, staging, and grouping pass. The original cases and private evidence reconciliation are addressed. Incomplete pattern handling and duplicate changed-line output block readiness.

### Final reviewer decision for step 5 changelog-management (exchange 1) (round 2)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-5-round-2 -->

## Round 3 by requestor - Step 5

- Recorded: 2026-12-08T12:21:08+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 5
- Outcome: request

### Review identity for step 5 changelog-management (round 3)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 5
Review round: 3

### Code review evidence for step 5 changelog-management (round 3)

request_index_tree: e5e458f5b50dc07789214aa4383422871866caf8
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): run changelog fix rules on bytes
group 1 path: tools/release_workflow/changelog/rules.py
group 1 path: templates/changelog-fixes.template.toml
group 2: feat(release): convert legacy changelog fix files
group 2 path: tools/release_workflow/changelog/legacy_rules.py
group 2 path: tools/release_workflow/changelog/__init__.py
group 3: test(release): cover fix rules and the Perl corpus
group 3 path: tests/unit/tools/release_workflow/changelog_support.py
group 3 path: tests/unit/tools/release_workflow/changelog_perl_corpus.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_rules/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_rules/perl_corpus.v1.json
group 3 path: tests/unit/tools/release_workflow/test_changelog_rules/test_changelog_rules_corpus_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_rules/test_changelog_rules_pbt.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_rules/test_changelog_rules_tdd.py
group 4: test(release): cover the legacy fix conversion
group 4 path: tests/unit/tools/release_workflow/test_changelog_legacy_rules/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_consumer_constructs_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_conversion_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_legacy_rules_pbt.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_legacy_rules_tdd.py
group 5: docs(changelog-management): record step 5 validation
group 5 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: templates/changelog-fixes.template.toml
staged path: tests/unit/tools/release_workflow/changelog_perl_corpus.py
staged path: tests/unit/tools/release_workflow/changelog_support.py
staged path: tests/unit/tools/release_workflow/test_changelog_legacy_rules/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_consumer_constructs_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_conversion_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_legacy_rules_pbt.py
staged path: tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_legacy_rules_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_rules/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_rules/perl_corpus.v1.json
staged path: tests/unit/tools/release_workflow/test_changelog_rules/test_changelog_rules_corpus_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_rules/test_changelog_rules_pbt.py
staged path: tests/unit/tools/release_workflow/test_changelog_rules/test_changelog_rules_tdd.py
staged path: tools/release_workflow/changelog/__init__.py
staged path: tools/release_workflow/changelog/legacy_rules.py
staged path: tools/release_workflow/changelog/rules.py
```

### Validation scope for step 5 changelog-management (round 3)

Validation scope: the whole suite.

### Requestor assessment for step 5 changelog-management (round 3)

Step 5 is fully implemented: every deliverable the plan lists for it is in the
staged work, the six round 1 and two round 2 findings are repaired with
regressions, and the validation plan's Step 5 section records it with its
evidence after the repairs.

- Tests: `ghog day --full=speed --whole-suite`, the command
  `pw scope day --full=speed` resolves for this effort, reports 8950 tests
  passing, coverage 100 over `tools`, no duration outlier and no exclusion
  (`exit=0`, `proof=speed`, nothing reused) on the repaired staged tree.
  Before it, the two test folders passed 238 tests in a focused coverage run
  showing 100% of `rules.py` and `legacy_rules.py`.
- Perl corpus: the recording after the round 2 repairs, with Perl v5.42.3, shows all
  52 equivalence cases (three new ones for `^` under `m`) and the built-ins
  giving Perl's bytes, and the `\1` case differing as
  intended; the record carries the digests of the current `rules.py` and
  `legacy_rules.py`, which the replay test checks.
- Static checks: ruff, pyright strict and radon (grade B or better, after
  splitting `_token_construct` out of `_byte_construct` and `_digit_problem`
  out of `_escape_problem`; the new `_tokens`, `_scope`, `_join` and
  `_Lines.reaches` grade B or A) are clean, as is the walk's `ghog check`;
  `markdown-check` and cSpell report nothing on the changed validation plan.
- Completion greps: `rg -n 're\.compile\(' tools/release_workflow/changelog/rules.py`
  shows five bytes patterns only (the verbose comment's is new); `rg -n 'subprocess|perl'
  tools/release_workflow/changelog` finds nothing.
- Coverage: every line of `rules.py` and `legacy_rules.py` is covered by its
  own test folder, with no pragma.
- Architecture: `rules.py` imports `re`, `tomllib`, `warnings` and the
  package's `text`; `legacy_rules.py` imports `rules`, `text` and `tomllib`.
  Only `release_rules` reads files (two read-only reads at the root); nothing
  writes a file or starts a process. The Perl runs live in the test-side
  recorder, which no test imports.
- Performance: one substitution pass per rule; the dry run adds a forward-only
  line numbering pass and builds the result in one growing buffer; the
  conversion is one pass over the lines and one tokenizer pass per pattern
  and replacement, plus one for the `^` rewrite under `m`; the construct
  check is one tokenizer pass with a stack of verbose flags. Nothing is O(n^2) or
  O(n log n).
- Feature integrity: no existing module changes besides the package
  docstring and test support; the dev_workflow Perl pipeline is untouched and
  no command reaches the new modules yet.
- Private conversion run, repeated after the repairs: 25 of 25 rules convert
  with no notice, and the legacy runner and the converted rules give
  identical bytes on 91 changelog texts. Reconciliation: no version of the
  consumer's fix file holds 32 rules; its 10 committed revisions hold 17 to
  25 and all convert with no refusal or notice, and every local checkout
  holds the same 25-pair file. The validation plan keeps the 25-rule result
  and marks a 32-rule comparison pending; only non-identifying outcomes are
  recorded.
- Line counts: every file stays under 550 lines (`rules.py` 543,
  `legacy_rules.py` 511); the estimates exceeded are recorded as variance.

### Implementation report for step 5 changelog-management (round 3)

Step 5 adds the fix rules that replace the Perl runner: a declarative
`.changelog-fixes.toml` matched on bytes, the three built-in cleanups, a dry
run, and the conversion of a legacy `.changelog.fixes`, with a Perl
differential corpus recorded by hand and replayed by the tests. No production
module starts a process or calls Perl.

- `tools/release_workflow/changelog/rules.py` (new):
  - `read_rules(content, *, path)`: UTF-8 TOML holding only `[[rule]]` tables
    with exactly `pattern` and `replace`; any other key, shape, encoding or
    invalid rule fails with status 2 naming the file or
    `rule N of .changelog-fixes.toml`.
  - `compile_pattern(text, *, rule)`: a bytes pattern on the UTF-8 text,
    compiled with warnings as errors; refuses an empty pattern, a pattern
    Python rejects or warns about (an `OverflowError` repeat count and a
    `RecursionError` nesting included, since round 2), a quantifier after a
    non-ASCII character (`é+`, `x\é{2}`, `é{,2}`) and a non-ASCII character
    in a class (`[é]`). The construct check steps through the UTF-8 bytes, a
    non-ASCII character as one token, with a stack of the enclosing groups'
    verbose flag: `(?#...)` counts as nothing, whitespace and `#` comments
    only where verbose holds, up to the end of a scoped `(?x:...)`, and
    `(?-x:...)` clears it. Since round 3, a backslash and the byte after it
    stay one unit inside both comments, as in Python, so `(?#x\))` ends at
    its second `)` and a verbose comment runs past an escaped newline.
  - `parse_replacement(text, groups, *, rule)` and `Replacement.expand`:
    literal text, `\1` to `\99`, `\g<N>`, `\n`, `\t`, `\\`, read as bytes;
    group 0, a group the pattern lacks, any other escape (a non-ASCII digit
    included) and a lone backslash fail when the file is read, even when the
    rule would match nothing. An unmatched group gives nothing, as in Perl.
  - `BUILT_IN_RULES` (the Perl template's three rules, `m` written inline)
    and `run_order`; `apply` runs each rule with `subn` over the whole content
    and fails naming the rule whose result is not UTF-8.
  - `dry_run(files, rules)` and `DryRunReport.lines()`: per rule and per
    file, the match count and each changed line before and after with its
    number as the earlier rules left the file; matches on one line make one
    change, a match across a newline shows its lines, a match that removes a
    line's newline takes the joined line on both sides (`_join`), an empty
    match at the end of a last line without a newline stays in that line's
    region (`_Lines.reaches`), a change set that cancels out is left out; `_Lines` numbers lines in one forward
    pass.
- `tools/release_workflow/changelog/legacy_rules.py` (new):
  - `parse_legacy(content, *, path)`: the `# PERL_CODE` form (only blank and
    comment lines before the marker, `push` pairs paired by position,
    trailing `#` comments dropped, unequal counts and any other statement
    refused at their line) or the `=>` form (split at the first `=>`, trimmed,
    a line without one refused).
  - `convert_pattern(source, flags, *, line, path)`: the design's closed
    subset, the flags as one `(?imsx)` prefix, `xx` refused (Perl's `xx`
    ignores spaces in classes); every other construct refused naming the
    line and the construct, then the runner's own `compile_pattern`. Under
    `m`, each `^` outside classes and escapes becomes `(?:\A|^(?!\Z))`
    (`_anchored`), Perl's `^` there: Perl's never matches after the text's
    final newline, Python's does.
  - `convert_replacement(source, *, line, path)`: `$N`, `${N}` and `\1` to
    `\7` become `\g<N>`, each `\N` with a behavior-change notice (Perl wrote
    U+000N). Refused at their line, after Perl probes: `\8`, `\9`, `\0`,
    longer digit runs and other escapes, `$0`, a leading 0, `$N` before `[`,
    `{`, `->[` or `->{` (an element lookup; `${N}` suggested), every other
    `$` (`$)`, `$|`, a final `$`), `@` before a name, `'`, `+` or `-`, and an
    unescaped `"`. `@'` is refused in patterns too.
  - `write_toml(rules)`: one `[[rule]]` table per rule under the comments
    directly above its pattern line, copied literally; literal strings unless
    a value holds `'` or a control character; read back with `tomllib` and
    required to give the same rules. `convert(content, *, path)` returns the
    rules, the TOML bytes and every notice.
  - `rules_source(toml, legacy)` and `release_rules(root)`: the transition
    reader, which never writes.
- `tools/release_workflow/changelog/__init__.py`: the docstring names the two
  modules; still no import at load time.
- `templates/changelog-fixes.template.toml` (new): a commented starter with no
  active rule and one commented example.
- `tests/unit/tools/release_workflow/changelog_perl_corpus.py` (new, run by
  hand, imported by no test) and `test_changelog_rules/perl_corpus.v1.json`:
  54 cases recorded with Perl v5.42.3 (52 equivalence cases, three of them
  `^` under `m`, the built-ins, the `\1` case), the local recording time and the CRLF-as-LF SHA-256 of
  `rules.py` and `legacy_rules.py`. `changelog_support.py` gains
  `CORPUS_SOURCES` and `source_digest`.
- Tests: `test_changelog_rules/` (tdd, pbt, corpus replay with the digest
  checks) and `test_changelog_legacy_rules/` (parser and subset, conversion
  and transition reader, consumer constructs with the intended `\1`
  difference, TOML round-trip property); 238 tests.
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: Step 5
  recorded as fully implemented after the round 1 and round 2 repairs, with the evidence
  and the private conversion run's non-identifying outcome (25 of 25 rules
  converted, output identical to the legacy runner on 91 changelog texts; no
  version of the file holds the 32 rules the requirement counted, its 10
  committed revisions holding 17 to 25 and all converting, so a 32-rule
  comparison stays pending).

Writer notes: `.reviews/a.changelog-management.step5.journal.md` and
`.reviews/a.changelog-management.step5.handoff.md`.

### Change summary for step 5 changelog-management (round 3)

Staged paths (17), grouped in the root `a.commit` from least to most
dependent:

1. `feat(release): run changelog fix rules on bytes`:
   `tools/release_workflow/changelog/rules.py`,
   `templates/changelog-fixes.template.toml`
2. `feat(release): convert legacy changelog fix files`:
   `tools/release_workflow/changelog/legacy_rules.py`,
   `tools/release_workflow/changelog/__init__.py`
3. `test(release): cover fix rules and the Perl corpus`:
   `tests/unit/tools/release_workflow/changelog_support.py`,
   `tests/unit/tools/release_workflow/changelog_perl_corpus.py`,
   `tests/unit/tools/release_workflow/test_changelog_rules/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_rules/perl_corpus.v1.json`,
   `tests/unit/tools/release_workflow/test_changelog_rules/test_changelog_rules_corpus_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_rules/test_changelog_rules_pbt.py`,
   `tests/unit/tools/release_workflow/test_changelog_rules/test_changelog_rules_tdd.py`
4. `test(release): cover the legacy fix conversion`:
   `tests/unit/tools/release_workflow/test_changelog_legacy_rules/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_consumer_constructs_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_conversion_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_legacy_rules_pbt.py`,
   `tests/unit/tools/release_workflow/test_changelog_legacy_rules/test_changelog_legacy_rules_tdd.py`
5. `docs(changelog-management): record step 5 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Group 1 imports only Step 3's `text` module; group 2 imports group 1; the
test groups import both, so every commit imports cleanly.
`commit-plan-check.bat --format json` reports the plan ready (exit 0).

Round 3 repairs change `rules.py`, the corpus record, the rules TDD file and
the validation plan, all already in their groups; membership, order and
subjects are unchanged.

### Writer response for step 5 changelog-management (round 3)

Writer response:

Both round 2 findings are accepted and repaired with regressions. The
reviewer's metadata edit to the validation plan is kept as the record of
round 2 and then superseded by the implementation check after the repairs;
no repair was reversed.

- Comment terminators (accepted). A Python probe confirmed the reviewer's
  reading: `(?#x\))a` keeps `\)` inside the comment and matches `a`, and a
  verbose `#` comment continues past a backslash before a newline. The
  `(?#...)` token now takes a backslash and the byte after it as one unit,
  and a verbose `#` comment ends through a dedicated bytes pattern with the
  same rule, so no `)` reaches the scope stack early. Regressions:
  `(?#x\))a` and a verbose comment continued by an escaped newline over
  `é+` both compile, and `é(?#\))+` is refused as `é+`.
- Zero-width match at the end of an unterminated line (accepted). A change
  that starts where the previous region stops now joins it when that offset
  is the end of a last line without a newline (`_Lines.reaches`). For `a`,
  `a|$` and `x`, the dry run reports two matches and one change from `a` to
  `xx`, rendered lines asserted; with a trailing LF, the third match stays a
  separate insertion on line 2.

### Reviewer focus for step 5 changelog-management (round 3)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-5-round-3 -->

## Round 3 by reviewer - Step 5

- Recorded: 2026-12-08T12:22:52+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 5
- Outcome: answer

### Assessed index identity for step 5 changelog-management (exchange 1) (round 3)

Baseline index tree: e5e458f5b50dc07789214aa4383422871866caf8

Assessed index tree: e5e458f5b50dc07789214aa4383422871866caf8

### Implementation check for step 5 changelog-management (exchange 1) (round 3)

Result:

Yes. The comment scanner respects escaped terminators, and an end-of-file insertion joins the previous change on an unterminated line. The staged tests cover both forms of comment, the guarded non-ASCII quantifier, and dry-run output with and without a final newline.

Validation plan effects:

The writer recorded the corrected behavior, regression tests and suite results. The validation record explicitly retains the unavailable 32-rule comparison as pending. The intended consumer was exercised with all 25 available rules.

### Pre-repair mandatory checks and coverage for step 5 changelog-management (exchange 1) (round 3)

The writer reports 238 focused tests and 8,950 whole-suite tests passed, with 100% measured line coverage of tools. The reviewer independently inspected the staged changes, the exact output assertions and the updated corpus record.

### Resolved validation set and sources for step 5 changelog-management (exchange 1) (round 3)

`ghog day --full=speed --whole-suite`, project source.

### Resolver drift and direction for step 5 changelog-management (exchange 1) (round 3)

The default project speed proof and the whole-suite selector match the request.

### Repository state around validation for step 5 changelog-management (exchange 1) (round 3)

The request and assessed trees match. The umbrella and monitored validation paths remained unchanged during assessment.

### Repair inventory for step 5 changelog-management (exchange 1) (round 3)

Repairs made: None.

Paths staged: None.

### Commit plan assessment for step 5 changelog-management (exchange 1) (round 3)

Independent checker exit 0, state valid, ready true, 17 staged paths and no diagnostics. The ordered groups cover runner and template (2 paths), legacy conversion (2), runner and corpus tests (7), conversion tests (5), and validation (1). Membership, ordering and conventional subjects describe the staged work.

### Findings and boundaries for step 5 changelog-management (exchange 1) (round 3)

Unresolved findings: None.

Boundary-crossing work: None.

### Writer instructions for step 5 changelog-management (exchange 1) (round 3)

Present the advisory commit-ready recommendation at the human decision gate. Retain the recorded limitation on the unavailable 32-rule input.

### Decision rationale for step 5 changelog-management (exchange 1) (round 3)

Identity, implementation, validation evidence for the available inputs, staging, carried findings and commit grouping pass. The writer supplied the repairs before assessment; the 32-rule comparison remains explicitly pending as the plan directs.

### Final reviewer decision for step 5 changelog-management (exchange 1) (round 3)

Decision: commit-ready (advisory). The evidence floor is complete, but this recommendation does not authorize a commit; authority remains at the durable human gate.

<!-- review-entry-id: answer-step-5-round-3 -->

## Round 3 by human - Step 5 - human-confirmation

- Recorded: 2026-12-08T14:51:38+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 5
- Outcome: human-confirmation

Human choice: Commit
Outcome: continue-owning-workflow

<!-- review-entry-id: human-confirmation-round-3 -->

## Round 1 by requestor - Step 6

- Recorded: 2026-12-08T17:18:37+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Implementation step: 6
- Outcome: request

### Review identity for step 6 changelog-management (round 1)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 6
Review round: 1

### Code review evidence for step 6 changelog-management (round 1)

request_index_tree: c559d84ee44e881136dac7c5e86fd3fe009f78bf
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): record the cliff.toml keys accepted per git-cliff pin
group 1 path: tools/release_workflow/git_cliff/config_keys.py
group 1 path: tools/release_workflow/git_cliff/__init__.py
group 2: feat(release): choose and check the changelog git-cliff configuration
group 2 path: tools/release_workflow/changelog/cliff_config.py
group 2 path: tools/release_workflow/changelog/cliff.toml
group 3: feat(release): render a changelog range with git-cliff
group 3 path: tools/release_workflow/changelog/render.py
group 4: feat(release): compose a generated changelog section
group 4 path: tools/release_workflow/changelog/compose.py
group 4 path: tools/release_workflow/changelog/__init__.py
group 5: test(release): cover the git-cliff configuration and render
group 5 path: tests/unit/tools/release_workflow/changelog_cliff_fake.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_cliff_config/__init__.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_cliff_config/test_changelog_cliff_config_tdd.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_render/__init__.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_render/test_changelog_render_tdd.py
group 6: test(release): cover changelog section composition
group 6 path: tests/unit/tools/release_workflow/test_changelog_compose/__init__.py
group 6 path: tests/unit/tools/release_workflow/test_changelog_compose/test_changelog_compose_tdd.py
group 7: docs(changelog-management): record step 6 validation
group 7 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/changelog_cliff_fake.py
staged path: tests/unit/tools/release_workflow/test_changelog_cliff_config/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_cliff_config/test_changelog_cliff_config_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_compose/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_compose/test_changelog_compose_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_render/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_render/test_changelog_render_tdd.py
staged path: tools/release_workflow/changelog/__init__.py
staged path: tools/release_workflow/changelog/cliff.toml
staged path: tools/release_workflow/changelog/cliff_config.py
staged path: tools/release_workflow/changelog/compose.py
staged path: tools/release_workflow/changelog/render.py
staged path: tools/release_workflow/git_cliff/__init__.py
staged path: tools/release_workflow/git_cliff/config_keys.py
```

### Validation scope for step 6 changelog-management (round 1)

Validation scope: the whole suite.

### Requestor assessment for step 6 changelog-management (round 1)

Step 6 is fully implemented: every deliverable the plan lists for it is in the
staged work, and the validation plan's Step 6 section records it with its
evidence.

- Tests: `ghog day --full=speed --whole-suite`, the command
  `pw scope day --full=speed` resolves for this effort, reports 9026 tests
  passing, coverage 100 over `tools`, no duration outlier and no exclusion
  (`exit=0`, `proof=speed`) on the staged tree. Before it, `ghog single` on
  the three new folders and `test_git_cliff_invocation` passed 86 tests, and
  `ghog day --whole-suite` reported `exit=0` with 77 affected tests after
  the shipped-default test, which radon first graded C, was split in two.
- Plan-named tests: `test_first_child_reads_captured_copy` edits the project
  `cliff.toml` inside the fake child's start hook and shows git-cliff reading
  the validated bytes; `test_render_through_real_invocation` renders through
  item 3's real `GitCliffInvocation` over `git_cliff_children_fake.py`,
  checking the arguments, `cwd`, `deadline=120`, closed standard input, the
  engine environment, and a timeout failing with status 1.
- Static checks: ruff, pyright strict and radon (grade B or better, after
  splitting `_refuse_headings` out of `_commit_list`) are clean, as is the
  walk's `ghog check`; `markdown-check` and cSpell report nothing on the
  changed validation plan.
- Completion greps: `rg -n '"-c"|"--strip"|"--tag-pattern"'
  tools/release_workflow/changelog` matches only `render.py`;
  `rg -n 'shell=True|join\(' tools/release_workflow/changelog/render.py`
  finds nothing.
- Coverage: every line of `config_keys.py`, `cliff_config.py`, `render.py`
  and `compose.py` is covered by the step's own test folders, with no pragma.
- Architecture: `compose.py` reads no file and starts no process;
  `cliff_config.py` reads the chosen file and the discovery candidates and
  writes only the private copy; `render.py` starts git-cliff only through the
  starter seam and item 3's invocation; `config_keys.py` imports nothing from
  its package.
- Performance: one parse and one check pass per configuration; one git-cliff
  run per uncached range and one pass over its output; composition costs one
  substitution over the section and one over the list, plus one fence pass,
  per rule. Nothing is O(n^2) in the size of a section.
- Feature integrity: only two package docstrings change among existing
  modules; dev_workflow's `cliff.toml` and the 2.14.2 bundle copy are
  untouched, and no command reaches the new modules yet.
- Line counts: every file stays under 550 lines (largest: the configuration
  test file, 303); `cliff_config.py`, `render.py` and `compose.py` stay below
  their estimates.

### Implementation report for step 6 changelog-management (round 1)

Step 6 adds the git-cliff configuration check, the render of one selector
range into a commit list, and the composition of a generated section. No
production module joins a command line or starts git-cliff except through
item 3's `GitCliffInvocation`, and every test but one uses a fake starter.

- `tools/release_workflow/git_cliff/config_keys.py` (new): `KeySet`
  (`tables`, `refused`, `entries`) and `ACCEPTED_KEYS`, which maps pin
  `2.14.2` to its key set. `[git]`: 17 accepted keys and 6 refused ones
  (`limit_commits`, `limit_tags`, `use_branch_tags`, `include_paths`,
  `exclude_paths`, `recurse_submodules`), each with its reason and the
  remedy "express such a policy as commit parsers". `[changelog]`: six
  accepted keys, `output` refused. Entry keys for the four lists;
  `replace_command` refused wherever it appears. It imports nothing from its
  package.
- `tools/release_workflow/git_cliff/__init__.py`: the docstring names
  `config_keys`.
- `tools/release_workflow/changelog/cliff_config.py` (new):
  - `select_and_validate(root, *, pin)`: reads the root `cliff.toml` once, or
    the default beside the module; notices for `.cliff.toml`,
    `.config/cliff.toml`, and the git-cliff tables of `pyproject.toml` and
    `Cargo.toml` (`package` and `workspace` metadata), only when present; a
    manifest that is not UTF-8 TOML gives none.
  - The check refuses, with status 2 and in document order, an unknown table
    or top-level key, an unknown or refused key, `replace_command` (in an
    entry or as a key), an entry list that is not an array of tables, an
    unknown entry key, bytes that are not UTF-8 or not TOML, and a pin
    without a key set, each as `<file>: <subject>: refused: <why>`.
  - `ValidatedConfig(source, content, notices)` with `sha256`;
    `private_copy(config)` writes the bytes to a new temporary directory and
    removes it at the end of the block, also on failure.
- `tools/release_workflow/changelog/cliff.toml` (new): dev_workflow's file,
  unchanged below a six-line header note, plus
  `{ message = "^build", group = "<!-- 99 -->🔨 Build" }` after the `^test`
  parser.
- `tools/release_workflow/changelog/render.py` (new):
  - `arguments(config_path, root, key)`: `-c`, `-w`, `--strip all`, the four
    `^$` tag patterns, `--`, then `<baseline>..<target>` or the target alone,
    as separate values.
  - `RenderRequest(range, baseline, target, commits)`, `RenderKey(baseline,
    target, config_sha256, pin)`, `RenderedList(key, content, commits)`,
    the `GitCliffStarter` protocol and `changelog_starter`, which binds
    `provision(..., caller="changelog")`.
  - `Renderer(starter, preflight_invocation, config_path, cache, *, root,
    config)`: a cached key returns the earlier list without provisioning;
    otherwise the preflight's invocation runs first, then one provisioning
    per render; each run is `Policy.ENGINE`, `cwd=root`, captured output,
    `deadline=RENDER_SECONDS` (120). `close()` releases an unused preflight.
  - Output: CRLF read as LF; the first non-blank line discarded when it is a
    level-two heading; the rest trimmed of blank lines at both ends, each
    line ending with LF; empty output is `""`. Another level-two line is
    status 2 naming the configuration, the output line and the range; a
    non-zero status, a timeout and non-UTF-8 output are status 1 with the
    range, the configuration and the decoded stderr.
- `tools/release_workflow/changelog/compose.py` (new):
  - `released_heading(version, date, title)`; the unreleased heading stays
    `Classification.heading`.
  - `compose(heading, notes, commit_list, *, version, rules, ending,
    notes_source="version.txt")`: heading, notes in the set's ending without
    trailing blank lines, one blank line, the list trimmed at both ends; an
    empty part adds nothing.
  - A level-two heading or an open fence in the notes or the list fails
    naming its source and line (notes numbered from line 2 of their file).
  - Labels on level-three heading lines outside fences without a `(vX.Y.Z)` label, with
    the core version before the line ending, the heading excluded.
  - `run_order(rules)` applied one rule at a time with `rules.apply`; after
    each, the first line must still be the heading line, every fence must
    close and no other level-two heading may appear outside fences, or the
    run fails with status 2 naming the rule.
  - Released sections only: the commit list is followed through the same
    rules run on the list alone; while the section ends with it at a line
    start, `commit_list_offset` (lines from the heading) and
    `commit_list_lines` give its position; otherwise the offset is `None`.
- `tools/release_workflow/changelog/__init__.py`: the docstring names the
  three modules; still no import at load time.
- Tests: `changelog_cliff_fake.py` (`Run`, `FakeStarter`, `output`);
  `test_changelog_cliff_config/` (35 tests), `test_changelog_render/`
  (22 tests, `test_first_child_reads_captured_copy` and
  `test_render_through_real_invocation` among them),
  `test_changelog_compose/` (19 tests).
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: Step 6
  recorded as fully implemented with its evidence.

Three choices the plan leaves open, made here:

- A rule matching across the start of a released section's commit list
  leaves `commit_list_offset` at `None` instead of failing: the version then
  has no baseline, the case Step 8 already handles for sections
  dev_workflow wrote, with `--commit-list-lines`.
- The renderer's request type is `RenderRequest`; the renderer also takes
  `root` and the `ValidatedConfig` (its name for messages, its digest for the
  key); the render bound is 120 s, the value of item 3's comparison runs.
- `compose` takes `notes_source`, so a first render can name a tag message.

Writer notes: `.reviews/a.changelog-management.step6.journal.md` and
`.reviews/a.changelog-management.step6.handoff.md`.

### Change summary for step 6 changelog-management (round 1)

Staged paths (15), grouped in the root `a.commit` from least to most
dependent:

1. `feat(release): record the cliff.toml keys accepted per git-cliff pin`:
   `tools/release_workflow/git_cliff/config_keys.py`,
   `tools/release_workflow/git_cliff/__init__.py`
2. `feat(release): choose and check the changelog git-cliff configuration`:
   `tools/release_workflow/changelog/cliff_config.py`,
   `tools/release_workflow/changelog/cliff.toml`
3. `feat(release): render a changelog range with git-cliff`:
   `tools/release_workflow/changelog/render.py`
4. `feat(release): compose a generated changelog section`:
   `tools/release_workflow/changelog/compose.py`,
   `tools/release_workflow/changelog/__init__.py`
5. `test(release): cover the git-cliff configuration and render`:
   `tests/unit/tools/release_workflow/changelog_cliff_fake.py`,
   `tests/unit/tools/release_workflow/test_changelog_cliff_config/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_cliff_config/test_changelog_cliff_config_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_render/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_render/test_changelog_render_tdd.py`
6. `test(release): cover changelog section composition`:
   `tests/unit/tools/release_workflow/test_changelog_compose/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_compose/test_changelog_compose_tdd.py`
7. `docs(changelog-management): record step 6 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Group 2 imports group 1 and Step 3's `text`; group 3 imports Step 3's
`headings` and `text` and item 3's `invocation` and `provisioning`, with
`cliff_config` for annotations only; group 4 imports Step 3's modules and
Step 5's `rules`; the test groups import their modules, so every commit
imports cleanly. `commit-plan-check.bat --format json` reports the plan ready
(exit 0).

### Writer response for step 6 changelog-management (round 1)

Writer response:

First round of this exchange: no earlier feedback to accept or dispute.

### Reviewer focus for step 6 changelog-management (round 1)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-6-round-1 -->

## Round 1 by reviewer - Step 6

- Recorded: 2026-12-08T17:23:41+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 6
- Outcome: answer

### Assessed index identity for step 6 changelog-management (exchange 1) (round 1)

Baseline index tree: c559d84ee44e881136dac7c5e86fd3fe009f78bf

Assessed index tree: 3ec9b0400276d6219c578385861025ad82a2a3bc

### Implementation check for step 6 changelog-management (exchange 1) (round 1)

Result:

No. The step 6 review found four gaps in the configuration, rendering and composition contracts. The render argument vector matches the design and its recorded git-cliff 2.14.2 evidence. The 120-second limit and notes-source argument are consistent with the design.

Validation plan effects:

Changed only the step 6 verdict and missing-work entries in docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md.

### Pre-repair mandatory checks and coverage for step 6 changelog-management (exchange 1) (round 1)

The writer reports 86 focused tests and 9,026 whole-suite tests passing, with 100% measured line coverage of tools. Static assessment of the staged tests identified the missing behavioral cases below.

### Resolved validation set and sources for step 6 changelog-management (exchange 1) (round 1)

`ghog day --full=speed --whole-suite`, project source. The bound scope is whole-suite with speed proof.

### Resolver drift and direction for step 6 changelog-management (exchange 1) (round 1)

No drift found between the project default completed with the effort selector and the request. No additive commands were recorded.

### Repository state around validation for step 6 changelog-management (exchange 1) (round 1)

The initial index matched request tree c559d84ee44e881136dac7c5e86fd3fe009f78bf. Validation-state comparison reported only the attributed validation-plan edit and the corresponding index change. The umbrella digest matched. Assessed tree 3ec9b0400276d6219c578385861025ad82a2a3bc.

### Repair inventory for step 6 changelog-management (exchange 1) (round 1)

Repairs made:

- Review metadata only. The validation-plan edit was attributed before staging. No substantive or polishing implementation repairs.

Paths staged:

- docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md

### Commit plan assessment for step 6 changelog-management (exchange 1) (round 1)

Independent checker exit 0, state valid, ready true, 15 staged paths and no diagnostics. The ordered groups cover the pin key set, configuration selection, rendering, composition, configuration/render tests, composition tests and validation. Their conventional subjects and membership still match this tree.

### Findings and boundaries for step 6 changelog-management (exchange 1) (round 1)

Unresolved findings:

- Track the released commit list through substitutions on the full section. `_follow` runs each rule a second time on the list alone. A first-line replacement conditioned on the preceding blank line therefore loses an identifiable offset. Test that case and the empty-list insertion point. When a rule erases the boundary and no line range can represent the result, report the rule before the engine writes a released section without the required baseline.
- Make the render output scan respect fenced code blocks. `_refuse_headings` rejects a literal `##` line inside a closed fence as a second release heading. Cover a fenced heading that survives byte-for-byte and a real second heading after the closing fence that still fails.
- Enforce the pin's closed key set throughout the parsed configuration. `_table` and `_entries` stop at accepted key names, so nested tables can carry unknown or refused keys to the private copy. Check nested values before provisioning and cover unknown keys and `replace_command` at depth with the status 2 diagnostic.
- Report a manifest discovery notice only when the complete dotted path denotes a table. `_holds` checks membership at its last component, so a scalar `tool.git-cliff` currently produces a notice directing the user to move settings from a nonexistent table. Cover scalar and real table values.

Boundary-crossing work:

- None. Each finding concerns the current step.

### Writer instructions for step 6 changelog-management (exchange 1) (round 1)

Address the four step 6 findings, add the indicated regression tests, update the validation evidence and submit the revised staged tree for review.

### Decision rationale for step 6 changelog-management (exchange 1) (round 1)

Identity, validation evidence, reviewer attribution and commit grouping pass. The implementation and unresolved-findings checks block readiness.

### Final reviewer decision for step 6 changelog-management (exchange 1) (round 1)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-6-round-1 -->

## Round 2 by requestor - Step 6

- Recorded: 2026-12-08T19:22:13+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 6
- Outcome: request

### Review identity for step 6 changelog-management (round 2)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 6
Review round: 2

### Code review evidence for step 6 changelog-management (round 2)

request_index_tree: 9c716bc91b29fa9f55cd821fb009f660bdfd438a
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): record the cliff.toml keys accepted per git-cliff pin
group 1 path: tools/release_workflow/git_cliff/config_keys.py
group 1 path: tools/release_workflow/git_cliff/__init__.py
group 2: feat(release): choose and check the changelog git-cliff configuration
group 2 path: tools/release_workflow/changelog/cliff_config.py
group 2 path: tools/release_workflow/changelog/cliff.toml
group 3: feat(release): render a changelog range with git-cliff
group 3 path: tools/release_workflow/changelog/render.py
group 4: feat(release): compose a generated changelog section
group 4 path: tools/release_workflow/changelog/compose.py
group 4 path: tools/release_workflow/changelog/__init__.py
group 5: test(release): cover the git-cliff configuration and render
group 5 path: tests/unit/tools/release_workflow/changelog_cliff_fake.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_cliff_config/__init__.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_cliff_config/test_changelog_cliff_config_tdd.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_render/__init__.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_render/test_changelog_render_tdd.py
group 6: test(release): cover changelog section composition
group 6 path: tests/unit/tools/release_workflow/test_changelog_compose/__init__.py
group 6 path: tests/unit/tools/release_workflow/test_changelog_compose/test_changelog_compose_tdd.py
group 7: docs(changelog-management): record step 6 validation
group 7 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/changelog_cliff_fake.py
staged path: tests/unit/tools/release_workflow/test_changelog_cliff_config/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_cliff_config/test_changelog_cliff_config_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_compose/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_compose/test_changelog_compose_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_render/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_render/test_changelog_render_tdd.py
staged path: tools/release_workflow/changelog/__init__.py
staged path: tools/release_workflow/changelog/cliff.toml
staged path: tools/release_workflow/changelog/cliff_config.py
staged path: tools/release_workflow/changelog/compose.py
staged path: tools/release_workflow/changelog/render.py
staged path: tools/release_workflow/git_cliff/__init__.py
staged path: tools/release_workflow/git_cliff/config_keys.py
```

### Validation scope for step 6 changelog-management (round 2)

Validation scope: the whole suite.

### Requestor assessment for step 6 changelog-management (round 2)

Step 6 is fully implemented after the round 1 repairs: every deliverable the
plan lists for it is in the staged work, the four findings are repaired with
regression tests, and the validation plan's Step 6 section reads Yes again
with its evidence.

- Tests: `ghog day --full=speed --whole-suite`, the command
  `pw scope day --full=speed` resolves for this effort, ran its check,
  affected and full stages afresh on the repaired tree (nothing reused) and
  reports 9040 tests passing, coverage 100 over `tools`, no duration
  outlier and no exclusion (`exit=0`, `proof=speed`). Before it,
  `ghog single` on the three new folders and `test_git_cliff_invocation` passed
  101 tests; the three folders hold 90 (43, 24 and 23), 14 of them added
  for the findings.
- Static checks: ruff, pyright strict and radon (grade B or better, after
  moving the rule loop into `_run_rules`) are clean, as is the walk's
  `ghog check`; `markdown-check.bat` exits 0 and cSpell reports nothing on
  the changed validation plan.
- Completion greps: `rg -n '"-c"|"--strip"|"--tag-pattern"'
  tools/release_workflow/changelog` matches only `render.py`;
  `rg -n 'shell=True|join\(' tools/release_workflow/changelog/render.py`
  finds nothing.
- Coverage: every line of `config_keys.py`, `cliff_config.py`, `render.py`
  and `compose.py` is covered by the step's own test folders, with no pragma.
- Architecture: unchanged by the repairs; `compose.py` still reads no file
  and starts no process, and `render.py` starts git-cliff only through the
  starter seam.
- Performance: a released section's rule costs one more scan of the
  matches before the list's start, stopped at the first match past it;
  composition stays linear in the section per rule.
- Feature integrity: no existing module beyond the two package docstrings
  changes; no command reaches the new modules yet.
- Line counts: every file stays under 550 lines (largest: the configuration
  test file, 333); `compose.py` reaches its estimate of 230.

### Implementation report for step 6 changelog-management (round 2)

Step 6 adds the git-cliff configuration check, the render of one selector
range into a commit list, and the composition of a generated section. No
production module joins a command line or starts git-cliff except through
item 3's `GitCliffInvocation`, and every test but one uses a fake starter.

- `tools/release_workflow/git_cliff/config_keys.py` (new): `KeySet`
  (`tables`, `refused`, `entries`) and `ACCEPTED_KEYS`, which maps pin
  `2.14.2` to its key set. `[git]`: 17 accepted keys and 6 refused ones
  (`limit_commits`, `limit_tags`, `use_branch_tags`, `include_paths`,
  `exclude_paths`, `recurse_submodules`), each with its reason and the
  remedy "express such a policy as commit parsers". `[changelog]`: six
  accepted keys, `output` refused. Entry keys for the four lists;
  `replace_command` refused wherever it appears. It imports nothing from its
  package.
- `tools/release_workflow/git_cliff/__init__.py`: the docstring names
  `config_keys`.
- `tools/release_workflow/changelog/cliff_config.py` (new):
  - `select_and_validate(root, *, pin)`: reads the root `cliff.toml` once, or
    the default beside the module; notices for `.cliff.toml`,
    `.config/cliff.toml`, and the git-cliff tables of `pyproject.toml` and
    `Cargo.toml` (`package` and `workspace` metadata), only when the whole
    dotted path names a table; a scalar or an array there, or a manifest
    that is not UTF-8 TOML, gives none.
  - The check refuses, with status 2 and in document order, an unknown table
    or top-level key, an unknown or refused key, `replace_command` (in an
    entry, as a key or nested), an entry list that is not an array of
    tables, an unknown entry key, a table at any depth in the value of an
    accepted key or entry key (named by its dotted key), bytes that are not
    UTF-8 or not TOML, and a pin without a key set, each as
    `<file>: <subject>: refused: <why>`.
  - `ValidatedConfig(source, content, notices)` with `sha256`;
    `private_copy(config)` writes the bytes to a new temporary directory and
    removes it at the end of the block, also on failure.
- `tools/release_workflow/changelog/cliff.toml` (new): dev_workflow's file,
  unchanged below a six-line header note, plus
  `{ message = "^build", group = "<!-- 99 -->🔨 Build" }` after the `^test`
  parser.
- `tools/release_workflow/changelog/render.py` (new):
  - `arguments(config_path, root, key)`: `-c`, `-w`, `--strip all`, the four
    `^$` tag patterns, `--`, then `<baseline>..<target>` or the target alone,
    as separate values.
  - `RenderRequest(range, baseline, target, commits)`, `RenderKey(baseline,
    target, config_sha256, pin)`, `RenderedList(key, content, commits)`,
    the `GitCliffStarter` protocol and `changelog_starter`, which binds
    `provision(..., caller="changelog")`.
  - `Renderer(starter, preflight_invocation, config_path, cache, *, root,
    config)`: a cached key returns the earlier list without provisioning;
    otherwise the preflight's invocation runs first, then one provisioning
    per render; each run is `Policy.ENGINE`, `cwd=root`, captured output,
    `deadline=RENDER_SECONDS` (120). `close()` releases an unused preflight.
  - Output: CRLF read as LF; the first non-blank line discarded when it is a
    level-two heading; the rest trimmed of blank lines at both ends, each
    line ending with LF; empty output is `""`. Another level-two line
    outside fenced blocks is status 2 naming the configuration, the output
    line and the range, while a `##` line inside a closed block is kept; an
    output block left open is status 2 naming its line; a non-zero status, a
    timeout and non-UTF-8 output are status 1 with the range, the
    configuration and the decoded stderr.
- `tools/release_workflow/changelog/compose.py` (new):
  - `released_heading(version, date, title)`; the unreleased heading stays
    `Classification.heading`.
  - `compose(heading, notes, commit_list, *, version, rules, ending,
    notes_source="version.txt")`: heading, notes in the set's ending without
    trailing blank lines, one blank line, the list trimmed at both ends; an
    empty part adds nothing.
  - A level-two heading or an open fence in the notes or the list fails
    naming its source and line (notes numbered from line 2 of their file).
  - Labels on level-three heading lines outside fences without a
    `(vX.Y.Z)` label, with the core version before the line ending, the
    heading excluded.
  - `run_order(rules)` applied one rule at a time with `rules.apply`
    (`_run_rules`); after each, the first line must still be the heading
    line, every fence must close and no other level-two heading may appear
    outside fences, or the run fails with status 2 naming the rule.
  - Released sections only: the list's start is followed through each
    rule's matches on the whole section (`_moved`): a match before it moves
    it, a match at or after it belongs to the list, a match across it keeps
    it when the replacement keeps the text before the start, or the list's
    part, unchanged at its end. `commit_list_offset` (lines from the heading)
    and `commit_list_lines` (from there to the end) give its position; a
    rule erasing the start or leaving it inside a line fails with status 2
    naming the rule (`_list_start`).
- `tools/release_workflow/changelog/__init__.py`: the docstring names the
  three modules; still no import at load time.
- Tests: `changelog_cliff_fake.py` (`Run`, `FakeStarter`, `output`);
  `test_changelog_cliff_config/` (43 tests), `test_changelog_render/`
  (24 tests, `test_first_child_reads_captured_copy` and
  `test_render_through_real_invocation` among them),
  `test_changelog_compose/` (23 tests).
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: Step 6
  recorded as fully implemented with its evidence.

Three choices the plan leaves open, made here:

- A rule whose match erases the start of a released section's commit list
  fails with status 2 naming the rule (round 1 left the offset at `None`).
- The renderer's request type is `RenderRequest`; the renderer also takes
  `root` and the `ValidatedConfig` (its name for messages, its digest for the
  key); the render bound is 120 s, the value of item 3's comparison runs.
- `compose` takes `notes_source`, so a first render can name a tag message.

Writer notes: `.reviews/a.changelog-management.step6.journal.md` and
`.reviews/a.changelog-management.step6.handoff.md`.

### Change summary for step 6 changelog-management (round 2)

Staged paths (15), unchanged since round 1, grouped in the root `a.commit`
from least to most dependent; the round 1 repairs touch `cliff_config.py`,
`render.py`, `compose.py`, the three test files and the validation plan,
all inside their existing groups:

1. `feat(release): record the cliff.toml keys accepted per git-cliff pin`:
   `tools/release_workflow/git_cliff/config_keys.py`,
   `tools/release_workflow/git_cliff/__init__.py`
2. `feat(release): choose and check the changelog git-cliff configuration`:
   `tools/release_workflow/changelog/cliff_config.py`,
   `tools/release_workflow/changelog/cliff.toml`
3. `feat(release): render a changelog range with git-cliff`:
   `tools/release_workflow/changelog/render.py`
4. `feat(release): compose a generated changelog section`:
   `tools/release_workflow/changelog/compose.py`,
   `tools/release_workflow/changelog/__init__.py`
5. `test(release): cover the git-cliff configuration and render`:
   `tests/unit/tools/release_workflow/changelog_cliff_fake.py`,
   `tests/unit/tools/release_workflow/test_changelog_cliff_config/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_cliff_config/test_changelog_cliff_config_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_render/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_render/test_changelog_render_tdd.py`
6. `test(release): cover changelog section composition`:
   `tests/unit/tools/release_workflow/test_changelog_compose/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_compose/test_changelog_compose_tdd.py`
7. `docs(changelog-management): record step 6 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Group 2 imports group 1 and Step 3's `text`; group 3 imports Step 3's
`headings` and `text` and item 3's `invocation` and `provisioning`, with
`cliff_config` for annotations only; group 4 imports Step 3's modules and
Step 5's `rules`; the test groups import their modules, so every commit
imports cleanly. `commit-plan-check.bat --format json` reports the plan ready
(exit 0).

### Writer response for step 6 changelog-management (round 2)

Writer response:

All four round 1 findings are accepted and repaired in the staged tree; none
is disputed.

- Commit-list tracking on the whole section: `compose.py` drops `_follow`.
  `_moved` walks the rule's own matches on the section before the change: a
  match ending at or before the list's start shifts it, a match at or after
  it belongs to the list (an insertion at the start of an empty list
  included), and a match across it keeps the start when the replacement
  keeps the text before the start, or the list's part of the match,
  unchanged at its end. `_list_start` fails with status 2 naming the rule
  when a match erases the start or leaves it inside a line, so no released
  section is written without the line range Step 7 records. This replaces
  the round 1 choice of a `None` offset. `_run_rules` holds the loop, which
  keeps `compose` at grade B. Tests: a lookbehind and a `\n\n`-anchored
  first-line rule keep the position (3, 5); an empty list keeps its
  insertion point for text added there (2, 1) and above it (3, 0); two
  erasing rules fail naming rule 1, and the same rules leave an unreleased
  section alone.
- Fenced render output: `_refuse_headings` runs a `FenceTracker` over the
  output, so a `##` line inside a closed block is kept byte for byte, and a
  real level-two line after the closing fence still fails at its line. An
  output block left open fails with status 2 naming the configuration, the
  range and its line.
- Nested configuration values: `_plain` checks the value of every accepted
  key and entry key at any depth; a table there fails with status 2 naming
  its dotted key, with `replace_command`'s own reason when that is the key,
  and an empty table fails as a table. Six cases cover a key, an array, an
  empty table, an entry and an array-of-tables entry.
- Discovery notices: `_holds` follows every component of the dotted path
  and needs a table at its end; a scalar or an array at
  `tool.git-cliff`, `package.metadata.git-cliff` or
  `workspace.metadata.git-cliff`, or above it, gives no notice, while the
  existing tests keep the notices for real tables.

The validation plan's Step 6 reads Yes again, the reviewer's missing-work
list removed and the evidence, coverage list, line counts and performance
note updated.

One change outside the staged tree: my round 1 implementation report put a
code span ending in a space into the tracked transcript (MD038 at its line
5019). With the user's authorization I reworded that line by hand to "level-three
heading lines"; `markdown-check.bat` now exits 0. The transcript stays out
of the `a.commit` groups.

### Reviewer focus for step 6 changelog-management (round 2)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-6-round-2 -->

## Round 2 by reviewer - Step 6

- Recorded: 2026-12-08T19:25:44+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 6
- Outcome: answer

### Assessed index identity for step 6 changelog-management (exchange 1) (round 2)

Baseline index tree: 9c716bc91b29fa9f55cd821fb009f660bdfd438a

Assessed index tree: eacfc1979fe44252ea43c8bb0508bbf76adbd515

### Implementation check for step 6 changelog-management (exchange 1) (round 2)

Result:

No. All four round 1 findings have corresponding staged repairs and regression tests. The final section can still mix LF and CRLF after a project rule.

Validation plan effects:

Recorded the round 2 verdict and missing work in the step 6 rows of docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md.

### Pre-repair mandatory checks and coverage for step 6 changelog-management (exchange 1) (round 2)

The writer reports 101 focused tests and 9,040 whole-suite tests passing on the revised tree, with 100% measured line coverage of tools. Static inspection covered the changed functions, regression tests and the assembly of generated section bytes.

### Resolved validation set and sources for step 6 changelog-management (exchange 1) (round 2)

`ghog day --full=speed --whole-suite`, project source. Bound scope whole-suite, speed proof.

### Resolver drift and direction for step 6 changelog-management (exchange 1) (round 2)

The built-in project command completed with the current effort scope matches the request. No additive commands.

### Repository state around validation for step 6 changelog-management (exchange 1) (round 2)

The initial index matched request tree 9c716bc91b29fa9f55cd821fb009f660bdfd438a. Validation-state comparison reported only the attributed step 6 metadata edit and its index change. The umbrella digest matched. Assessed tree eacfc1979fe44252ea43c8bb0508bbf76adbd515.

### Repair inventory for step 6 changelog-management (exchange 1) (round 2)

Repairs made:

- Review metadata only. The validation-plan edit was attributed before staging. No substantive or polishing implementation repairs.

Paths staged:

- docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md

### Commit plan assessment for step 6 changelog-management (exchange 1) (round 2)

Independent checker exit 0, state valid, ready true, 15 staged paths and no diagnostics. The ordered groups cover the pin key set, configuration selection, rendering, composition, configuration/render tests, composition tests and validation. Their conventional subjects and membership still match.

### Findings and boundaries for step 6 changelog-management (exchange 1) (round 2)

Unresolved findings:

- Check the line endings of the final rule-transformed section against the requested `ending`. A CRLF section whose notes contain `Alpha Beta` and whose project rule replaces that text with `Alpha\nBeta` returns `Alpha\nBeta\r\n` beneath a CRLF heading. `rules.apply` expands `\n` to LF, `_check_rule` accepts the result, and `document._canonical` preserves the interior LF. Enforce Q05 before handing the composed bytes to placement. Cover this case with the offending rule and first differing line in the status 2 diagnostic, and cover a multiline replacement that already uses the set's ending.

Boundary-crossing work:

- None. The finding concerns the bytes returned by step 6. The writer reported a separately authorized transcript wording correction outside the staged tree.

### Writer instructions for step 6 changelog-management (exchange 1) (round 2)

Enforce the generated set's line-ending contract for composed output after project rules, add the CRLF regression cases, refresh the validation evidence and submit the revised staged tree.

### Decision rationale for step 6 changelog-management (exchange 1) (round 2)

Identity, the writer's validation evidence, reviewer attribution and commit grouping pass. The mixed-ending output leaves implementation completeness and unresolved findings below the readiness floor.

### Final reviewer decision for step 6 changelog-management (exchange 1) (round 2)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-6-round-2 -->

## Round 3 by requestor - Step 6

- Recorded: 2026-12-08T19:38:33+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 6
- Outcome: request

### Review identity for step 6 changelog-management (round 3)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 6
Review round: 3

### Code review evidence for step 6 changelog-management (round 3)

request_index_tree: 67c5d7fb2269c1db125cf76d58577a1294a4888b
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): record the cliff.toml keys accepted per git-cliff pin
group 1 path: tools/release_workflow/git_cliff/config_keys.py
group 1 path: tools/release_workflow/git_cliff/__init__.py
group 2: feat(release): choose and check the changelog git-cliff configuration
group 2 path: tools/release_workflow/changelog/cliff_config.py
group 2 path: tools/release_workflow/changelog/cliff.toml
group 3: feat(release): render a changelog range with git-cliff
group 3 path: tools/release_workflow/changelog/render.py
group 4: feat(release): compose a generated changelog section
group 4 path: tools/release_workflow/changelog/compose.py
group 4 path: tools/release_workflow/changelog/__init__.py
group 5: test(release): cover the git-cliff configuration and render
group 5 path: tests/unit/tools/release_workflow/changelog_cliff_fake.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_cliff_config/__init__.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_cliff_config/test_changelog_cliff_config_tdd.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_render/__init__.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_render/test_changelog_render_tdd.py
group 6: test(release): cover changelog section composition
group 6 path: tests/unit/tools/release_workflow/test_changelog_compose/__init__.py
group 6 path: tests/unit/tools/release_workflow/test_changelog_compose/test_changelog_compose_tdd.py
group 7: docs(changelog-management): record step 6 validation
group 7 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/changelog_cliff_fake.py
staged path: tests/unit/tools/release_workflow/test_changelog_cliff_config/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_cliff_config/test_changelog_cliff_config_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_compose/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_compose/test_changelog_compose_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_render/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_render/test_changelog_render_tdd.py
staged path: tools/release_workflow/changelog/__init__.py
staged path: tools/release_workflow/changelog/cliff.toml
staged path: tools/release_workflow/changelog/cliff_config.py
staged path: tools/release_workflow/changelog/compose.py
staged path: tools/release_workflow/changelog/render.py
staged path: tools/release_workflow/git_cliff/__init__.py
staged path: tools/release_workflow/git_cliff/config_keys.py
```

### Validation scope for step 6 changelog-management (round 3)

Validation scope: the whole suite.

### Requestor assessment for step 6 changelog-management (round 3)

Step 6 is fully implemented after the round 2 repair: every deliverable the
plan lists for it is in the staged work, the line-ending finding is
repaired with regression tests, and the validation plan's Step 6 section
reads Yes again with its evidence.

- Tests: `ghog day --full=speed --whole-suite`, the command
  `pw scope day --full=speed` resolves for this effort, reports 9044 tests
  passing, coverage 100 over `tools`, no duration outlier and no exclusion
  (`exit=0`, `proof=speed`); its check and affected stages, run on this
  tree by the walk just before, were reused from that walk's snapshot.
  That earlier walk had every test passing but failed on one duration
  outlier outside Step 6:
  `test_codex_plugin_package_tdd.py::test_repository_package_is_valid_with_a_plain_version`
  at 1.03 s against the 1.00 s floor. Run alone three times it took 0.01 s
  of call time, and its files are untouched since 2026-11-10, so I read it
  as host load and reran the walk unchanged; the rerun's slowest call is
  0.31 s. Before both, `ghog single` on the three new folders and
  `test_git_cliff_invocation` passed 105 tests; the three folders hold 94
  (43, 24 and 27).
- Static checks: ruff, pyright strict and radon (grade B or better) are
  clean, as is the walk's `ghog check`; `markdown-check.bat` exits 0 and
  cSpell reports nothing on the changed validation plan.
- Completion greps: unchanged since round 2; the git-cliff arguments appear
  only in `render.py`, and `render.py` holds no `shell=True` or `join(`.
- Coverage: every line of `config_keys.py`, `cliff_config.py`, `render.py`
  and `compose.py` is covered by the step's own test folders, with no pragma.
- Architecture: unchanged; the check reuses Step 3's `line_ending` rather
  than a new scan.
- Performance: one more line-ending pass over the section per rule, linear
  in its size.
- Feature integrity: unchanged since round 2.
- Line counts: every file stays under 550 lines (largest: the configuration
  test file, 333); `compose.py` is 240 lines, 10 over its advisory estimate
  of 230.

### Implementation report for step 6 changelog-management (round 3)

Step 6 adds the git-cliff configuration check, the render of one selector
range into a commit list, and the composition of a generated section. No
production module joins a command line or starts git-cliff except through
item 3's `GitCliffInvocation`, and every test but one uses a fake starter.

- `tools/release_workflow/git_cliff/config_keys.py` (new): `KeySet`
  (`tables`, `refused`, `entries`) and `ACCEPTED_KEYS`, which maps pin
  `2.14.2` to its key set. `[git]`: 17 accepted keys and 6 refused ones
  (`limit_commits`, `limit_tags`, `use_branch_tags`, `include_paths`,
  `exclude_paths`, `recurse_submodules`), each with its reason and the
  remedy "express such a policy as commit parsers". `[changelog]`: six
  accepted keys, `output` refused. Entry keys for the four lists;
  `replace_command` refused wherever it appears. It imports nothing from its
  package.
- `tools/release_workflow/git_cliff/__init__.py`: the docstring names
  `config_keys`.
- `tools/release_workflow/changelog/cliff_config.py` (new):
  - `select_and_validate(root, *, pin)`: reads the root `cliff.toml` once, or
    the default beside the module; notices for `.cliff.toml`,
    `.config/cliff.toml`, and the git-cliff tables of `pyproject.toml` and
    `Cargo.toml` (`package` and `workspace` metadata), only when the whole
    dotted path names a table; a scalar or an array there, or a manifest
    that is not UTF-8 TOML, gives none.
  - The check refuses, with status 2 and in document order, an unknown table
    or top-level key, an unknown or refused key, `replace_command` (in an
    entry, as a key or nested), an entry list that is not an array of
    tables, an unknown entry key, a table at any depth in the value of an
    accepted key or entry key (named by its dotted key), bytes that are not
    UTF-8 or not TOML, and a pin without a key set, each as
    `<file>: <subject>: refused: <why>`.
  - `ValidatedConfig(source, content, notices)` with `sha256`;
    `private_copy(config)` writes the bytes to a new temporary directory and
    removes it at the end of the block, also on failure.
- `tools/release_workflow/changelog/cliff.toml` (new): dev_workflow's file,
  unchanged below a six-line header note, plus
  `{ message = "^build", group = "<!-- 99 -->🔨 Build" }` after the `^test`
  parser.
- `tools/release_workflow/changelog/render.py` (new):
  - `arguments(config_path, root, key)`: `-c`, `-w`, `--strip all`, the four
    `^$` tag patterns, `--`, then `<baseline>..<target>` or the target alone,
    as separate values.
  - `RenderRequest(range, baseline, target, commits)`, `RenderKey(baseline,
    target, config_sha256, pin)`, `RenderedList(key, content, commits)`,
    the `GitCliffStarter` protocol and `changelog_starter`, which binds
    `provision(..., caller="changelog")`.
  - `Renderer(starter, preflight_invocation, config_path, cache, *, root,
    config)`: a cached key returns the earlier list without provisioning;
    otherwise the preflight's invocation runs first, then one provisioning
    per render; each run is `Policy.ENGINE`, `cwd=root`, captured output,
    `deadline=RENDER_SECONDS` (120). `close()` releases an unused preflight.
  - Output: CRLF read as LF; the first non-blank line discarded when it is a
    level-two heading; the rest trimmed of blank lines at both ends, each
    line ending with LF; empty output is `""`. Another level-two line
    outside fenced blocks is status 2 naming the configuration, the output
    line and the range, while a `##` line inside a closed block is kept; an
    output block left open is status 2 naming its line; a non-zero status, a
    timeout and non-UTF-8 output are status 1 with the range, the
    configuration and the decoded stderr.
- `tools/release_workflow/changelog/compose.py` (new):
  - `released_heading(version, date, title)`; the unreleased heading stays
    `Classification.heading`.
  - `compose(heading, notes, commit_list, *, version, rules, ending,
    notes_source="version.txt")`: heading, notes in the set's ending without
    trailing blank lines, one blank line, the list trimmed at both ends; an
    empty part adds nothing.
  - A level-two heading or an open fence in the notes or the list fails
    naming its source and line (notes numbered from line 2 of their file).
  - Labels on level-three heading lines outside fences without a
    `(vX.Y.Z)` label, with the core version before the line ending, the
    heading excluded.
  - `run_order(rules)` applied one rule at a time with `rules.apply`
    (`_run_rules`); after each, the first line must still be the heading
    line, every line must end with the set's line ending (decision Q05, the
    first differing line named), every fence must close and no other
    level-two heading may appear outside fences, or the run fails with
    status 2 naming the rule.
  - Released sections only: the list's start is followed through each
    rule's matches on the whole section (`_moved`): a match before it moves
    it, a match at or after it belongs to the list, a match across it keeps
    it when the replacement keeps the text before the start, or the list's
    part, unchanged at its end. `commit_list_offset` (lines from the heading)
    and `commit_list_lines` (from there to the end) give its position; a
    rule erasing the start or leaving it inside a line fails with status 2
    naming the rule (`_list_start`).
- `tools/release_workflow/changelog/__init__.py`: the docstring names the
  three modules; still no import at load time.
- Tests: `changelog_cliff_fake.py` (`Run`, `FakeStarter`, `output`);
  `test_changelog_cliff_config/` (43 tests), `test_changelog_render/`
  (24 tests, `test_first_child_reads_captured_copy` and
  `test_render_through_real_invocation` among them),
  `test_changelog_compose/` (27 tests).
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: Step 6
  recorded as fully implemented with its evidence.

Three choices the plan leaves open, made here:

- A rule whose match erases the start of a released section's commit list
  fails with status 2 naming the rule (round 1 left the offset at `None`).
- The renderer's request type is `RenderRequest`; the renderer also takes
  `root` and the `ValidatedConfig` (its name for messages, its digest for the
  key); the render bound is 120 s, the value of item 3's comparison runs.
- `compose` takes `notes_source`, so a first render can name a tag message.

Writer notes: `.reviews/a.changelog-management.step6.journal.md` and
`.reviews/a.changelog-management.step6.handoff.md`.

### Change summary for step 6 changelog-management (round 3)

Staged paths (15), unchanged since round 1, grouped in the root `a.commit`
from least to most dependent; the round 2 repair touches `compose.py`, its
test file and the validation plan, all inside their existing groups:

1. `feat(release): record the cliff.toml keys accepted per git-cliff pin`:
   `tools/release_workflow/git_cliff/config_keys.py`,
   `tools/release_workflow/git_cliff/__init__.py`
2. `feat(release): choose and check the changelog git-cliff configuration`:
   `tools/release_workflow/changelog/cliff_config.py`,
   `tools/release_workflow/changelog/cliff.toml`
3. `feat(release): render a changelog range with git-cliff`:
   `tools/release_workflow/changelog/render.py`
4. `feat(release): compose a generated changelog section`:
   `tools/release_workflow/changelog/compose.py`,
   `tools/release_workflow/changelog/__init__.py`
5. `test(release): cover the git-cliff configuration and render`:
   `tests/unit/tools/release_workflow/changelog_cliff_fake.py`,
   `tests/unit/tools/release_workflow/test_changelog_cliff_config/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_cliff_config/test_changelog_cliff_config_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_render/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_render/test_changelog_render_tdd.py`
6. `test(release): cover changelog section composition`:
   `tests/unit/tools/release_workflow/test_changelog_compose/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_compose/test_changelog_compose_tdd.py`
7. `docs(changelog-management): record step 6 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Group 2 imports group 1 and Step 3's `text`; group 3 imports Step 3's
`headings` and `text` and item 3's `invocation` and `provisioning`, with
`cliff_config` for annotations only; group 4 imports Step 3's modules and
Step 5's `rules`; the test groups import their modules, so every commit
imports cleanly. `commit-plan-check.bat --format json` reports the plan ready
(exit 0).

### Writer response for step 6 changelog-management (round 3)

Writer response:

The round 2 finding is accepted and repaired in the staged tree; nothing is
disputed.

- Line endings after each rule (decision Q05): `compose._check_rule` now
  runs Step 3's `line_ending` over the section with the heading's ending as
  the expected one, right after the heading check and before the fence
  check. A rule that writes an LF line in a CRLF set, or a CRLF line in an
  LF set, fails with status 2 naming the rule and the first differing line
  of the section, so no mixed bytes reach placement. Your CRLF case now
  reads: `rule 1 of .changelog-fixes.toml writes a line ending other than
  the set's in the section '## [v0.15.0] - 2026-12-08 - T'; section:2: ends
  with LF, but the set uses CRLF, ...; make the replacement reuse the line
  ending its pattern matched, such as \1 for a captured (\r?\n)`. A last
  line left without a terminator stays allowed, as `_canonical` adds the
  set's ending there.
- The built-in rules need no exemption: none matches or writes a line
  ending.
- Tests in `test_changelog_compose_tdd.py`: the CRLF set with
  `Alpha Beta` replaced by `Alpha\nBeta`, and an LF set where a captured
  lone carriage return followed by `\n` writes a CRLF line, both failing
  with status 2 at line 2 naming rule 1; and a multiline replacement
  reusing the matched ending (`Alpha\1Beta\1` for `Alpha Beta(\r?\n)`)
  passing in both sets, with the released position still (5, 5).

The validation plan's Step 6 reads Yes again, the missing-work entry
removed and the composition description, coverage list, test counts and line
counts updated (`compose.py` now 240 lines, 10 over its advisory estimate).

### Reviewer focus for step 6 changelog-management (round 3)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-6-round-3 -->

## Round 3 by reviewer - Step 6

- Recorded: 2026-12-08T19:40:41+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 6
- Outcome: answer

### Assessed index identity for step 6 changelog-management (exchange 1) (round 3)

Baseline index tree: 67c5d7fb2269c1db125cf76d58577a1294a4888b

Assessed index tree: 67c5d7fb2269c1db125cf76d58577a1294a4888b

### Implementation check for step 6 changelog-management (exchange 1) (round 3)

Result:

Yes. The composer checks the entire section against the heading's line ending after each rule. The new tests assert the rule name, line 2 and status 2 in both mismatch directions. Valid LF and CRLF replacements preserve the rendered bytes and the released list position (5, 5). The four round 1 repairs remain present.

Validation plan effects:

The writer updated the step 6 verdict, coverage inventory and validation results. No reviewer edit was necessary.

### Pre-repair mandatory checks and coverage for step 6 changelog-management (exchange 1) (round 3)

The writer reports 105 focused tests and a successful 9,044-test whole-suite speed walk with 100% measured line coverage of tools. An earlier run flagged an unrelated 1.03-second outlier. The rerun on identical code passed, with its slowest call at 0.31 seconds. The reviewer assessed the staged delta and tests statically.

### Resolved validation set and sources for step 6 changelog-management (exchange 1) (round 3)

`ghog day --full=speed --whole-suite`, project source. Bound scope whole-suite, speed proof.

### Resolver drift and direction for step 6 changelog-management (exchange 1) (round 3)

The project default completed with the current effort scope matches the request. No additive commands.

### Repository state around validation for step 6 changelog-management (exchange 1) (round 3)

The request, baseline and assessed index trees all match 67c5d7fb2269c1db125cf76d58577a1294a4888b. Validation-state comparison was acceptable with empty change lists. The umbrella digest matched.

### Repair inventory for step 6 changelog-management (exchange 1) (round 3)

Repairs made: None.

Paths staged: None.

### Commit plan assessment for step 6 changelog-management (exchange 1) (round 3)

Independent checker exit 0, state valid, ready true, 15 staged paths and no diagnostics. Seven groups cover the pin key set, configuration selection, rendering, composition, configuration/render tests, composition tests and validation, in dependency order. Subjects and membership remain accurate.

### Findings and boundaries for step 6 changelog-management (exchange 1) (round 3)

Unresolved findings: None.

Boundary-crossing work: None.

### Writer instructions for step 6 changelog-management (exchange 1) (round 3)

Present the advisory commit-ready result at the human convergence gate.

### Decision rationale for step 6 changelog-management (exchange 1) (round 3)

All six readiness checks pass. The staged code implements the step and covers all five findings across the prior rounds. The human retains the commit decision.

### Final reviewer decision for step 6 changelog-management (exchange 1) (round 3)

Decision: commit-ready (advisory). The evidence floor is complete, but this recommendation does not authorize a commit; authority remains at the durable human gate.

<!-- review-entry-id: answer-step-6-round-3 -->

## Round 3 by human - Step 6 - human-confirmation

- Recorded: 2026-12-08T19:49:52+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 6
- Outcome: human-confirmation

Human choice: Commit
Outcome: continue-owning-workflow

<!-- review-entry-id: human-confirmation-round-3 -->

## Round 1 by requestor - Step 7

- Recorded: 2026-12-08T20:46:30+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Implementation step: 7
- Outcome: request

### Review identity for step 7 changelog-management (round 1)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 7
Review round: 1

### Code review evidence for step 7 changelog-management (round 1)

request_index_tree: c25ba164733b7b7813c5df8260bed670c048232d
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: test(release): declare several status records for one path
group 1 path: tests/unit/tools/release_workflow/repository_simulation.py
group 2: feat(release): record changelog provenance and archive ownership
group 2 path: tools/release_workflow/changelog/provenance.py
group 3: test(release): cover the provenance record and archive ownership
group 3 path: tests/unit/tools/release_workflow/test_changelog_provenance/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_provenance/test_changelog_provenance_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_provenance/test_changelog_ownership_tdd.py
group 4: feat(release): place changelog sections and check the assembled set
group 4 path: tools/release_workflow/changelog/placement.py
group 5: test(release): cover placement, repartition and the assembled set
group 5 path: tests/unit/tools/release_workflow/changelog_support.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_placement/__init__.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_placement_tdd.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_assembled_tdd.py
group 6: docs(changelog-management): record step 7 validation
group 6 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/changelog_support.py
staged path: tests/unit/tools/release_workflow/repository_simulation.py
staged path: tests/unit/tools/release_workflow/test_changelog_placement/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_assembled_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_placement_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_provenance/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_provenance/test_changelog_ownership_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_provenance/test_changelog_provenance_tdd.py
staged path: tools/release_workflow/changelog/placement.py
staged path: tools/release_workflow/changelog/provenance.py
```

### Validation scope for step 7 changelog-management (round 1)

Validation scope: the whole suite.

### Requestor assessment for step 7 changelog-management (round 1)

Step 7 is fully implemented: every deliverable the plan lists for it is in the
staged work, and the validation plan's Step 7 section records it with its
evidence.

- Tests: `ghog day --full=speed --whole-suite`, the command
  `pw scope day --full=speed` resolves for this effort, reports 9132 tests
  passing, coverage 100 over `tools`, no duration outlier and no exclusion
  (`exit=0`, `proof=speed`, check and affected reused from the walk just
  before) on the staged tree; the slowest call is 0.31 s, outside this
  step. Before it, `ghog single` on the two new folders and `test_git`
  passed, and `ghog day --whole-suite` reported `exit=0`, run again after
  the implementation check's linear-time edits, also `exit=0`.
- Plan-named tests: `test_ignored_recreation_is_kept` declares the `D` and
  `!!` records of an archive removed from the index and recreated with the
  recorded bytes, with `status.showuntrackedfiles=no` configured, and sees a
  status 2 stop naming it untracked and ignored, its bytes kept;
  `test_ignored_parent_directory_is_kept` does the same under an ignored
  `docs/`, once with the file's own record and once with the `docs/`
  directory record.
- Static checks: ruff, pyright strict and radon (grade B or better, after
  splitting five functions of `placement.py`) are clean, as is the walk's
  `ghog check`; `markdown-check` and cSpell report nothing on the changed
  validation plan.
- Completion grep: `rg -n 'rglob|os\.walk|glob\(' tools/release_workflow/changelog`
  matches only the `docs/` listing in `provenance.py`.
- Coverage: every line of `placement.py` and `provenance.py` is covered by
  the step's own test folders, with no pragma.
- Architecture: `placement.py` reads no file and writes nothing;
  `provenance.py` reads the `docs/` listing and the candidates only, and
  asks Git through the `StatusReader` port; neither imports the other, an
  adapter or a process module.
- Performance: one record parse, one listing, one read per candidate and at
  most one status call; one destination scan of the declared ranges per
  section and one sort per file; the checks parse each file once and group
  sections in one dictionary pass. The implementation check replaced a
  quadratic repeat count in `read_record` with one `Counter` pass and turned
  the remaining membership tests into set lookups. Nothing is O(n^2).
- Feature integrity: no existing production module changes; the repository
  simulation keeps its one-record declarations, and the release-workflow
  suite (3286 tests) passes.
- Line counts: `placement.py` 486 and `provenance.py` 447, above their
  advisory estimates (360 and 300) and below the 550-line safe line; every
  test file stays at or below its estimate.

### Implementation report for step 7 changelog-management (round 1)

Step 7 adds placement and provenance: where each section goes, when a run
needs confirmation, the checks on the assembled set, the provenance record,
and the ownership of obsolete archives. `placement.py` reads no file and
writes nothing; `provenance.py` reads only the `docs/` listing and the
candidate files and reaches Git only through a `StatusReader` port. No
command reaches either module yet.

- `tools/release_workflow/changelog/provenance.py` (new):
  - `RECORD` is `docs/CHANGELOG.provenance.json`, `SCHEMA` is 1.
    `ArchiveEntry(file, sha256)`, `SectionBaseline(version, section_sha256,
    commit_list_offset, commit_list_lines, commit_list_sha256)` and
    `ProvenanceRecord(archives, sections)` with the `archive(file)` and
    `baseline(version)` lookups.
  - `encode(record)` writes schema 1 with LF lines, one entry per line,
    archives sorted by path and sections by numeric version.
  - `read_record(content)`: `None` reads as an empty record. It refuses with
    status 2, naming the record, the entry and how to recover, bytes that are
    not UTF-8 (with the byte) or not JSON, a key repeated in one object,
    another schema (a boolean or a string `"1"` included), a missing or extra
    key, a value of another type (a boolean is not a line count), a path
    outside `docs/CHANGELOG.vX.Y.Z-vX.Y.Z.md`, a version that is not a plain
    `X.Y.Z` or too long to read, and one path or version listed twice. No
    message shows a digest.
  - `normalized_sha256(content)` hashes with CRLF read as LF.
    `section_digest(span)` hashes the section's LF lines as `arrange` writes
    it: trailing blank lines dropped, last line ended. `baseline_of(version,
    section)` takes Step 6's `ComposedSection`, computes those lines, clamps
    the list's offset and count to them, and hashes the list; a section
    without a list position raises `ValueError`.
  - `list_candidates(root, declared)` lists `docs/CHANGELOG.v*-v*.md` once and
    keeps the files that match the naming rule and are not declared.
    `classify_candidates(root, record, git, *, declared)` reads their states
    with one `path_status` call (none without a candidate) and returns one
    `Candidate(file, content, ownership, detail)` each: `SOURCE` (listed,
    tracked, no staged and no unstaged change, normalized bytes matching),
    `LOCAL_CHANGES` (untracked, ignored or not, or staged, unstaged or both,
    read before the bytes), `CHANGED_BY_COMMIT` (tracked and clean, bytes
    differing by more than line endings) or `UNOWNED` (not listed).
  - `check_candidates(candidates)` raises one status 2 failure listing every
    listed archive with local changes or changed by a commit, with the way
    out for each. `unowned_notices(files, placed, releases)` returns one
    notice per unowned file, kept, and fails instead, naming file and line,
    when one of its released sections is also placed or it holds the only
    copy of an eligible release.
- `tools/release_workflow/changelog/placement.py` (new):
  - `ROOT` is `CHANGELOG.md`. `destination(key, settings)` returns the
    archive whose inclusive range holds the version, else the root when the
    version is at least `recent-from` or no archive is declared; a version
    in a gap raises status 2. `check_gaps(history, settings)` stops on the
    oldest eligible release in a gap, naming its tag, the archive section
    below (with its `to`), the archive section or `[changelog] recent-from`
    above, and the remedy.
  - `NewSection(key, content, kind, origin)` is a section the run writes;
    `origin` is the file a revision was read from. `place(sections,
    settings, owned_sources)` groups sections naming a version by file (a
    curated section naming no version takes no part), refuses an unreleased
    section read from an archive, and returns `Placement(files, links,
    created, deleted, kept, notices)`: files in root then range order, the
    unreleased section first and released ones newest first; the links
    newest first; the planned files that do not exist yet; the owned sources
    neither root nor declared; the existing files of empty declared ranges,
    kept; one notice per empty range. `Placement.moves` lists each section
    placed in another file than its source or origin.
  - `is_repartition(current, planned)` is true for a move, a deletion, or a
    link that goes or appears to a file the run does not create.
    `preview_lines(current, planned)` writes `create`, `replace` and
    `delete` rows between `preview: confirmation needed` and
    `end of preview`, the path column four spaces wider than the longest
    path.
  - `assemble(placement, before, *, header, ending)` builds each planned
    file with Step 3's `root_preamble`, `archive_preamble` and `arrange`, and
    keeps each kept file's bytes.
  - `check_assembled(before, after, *, created, revised, context)` parses
    both sets (the root first, its line ending required of every archive)
    and lists, in one status 2 failure: a released section repeated, outside
    its destination, new but not created, changed but not revised, or
    missing; an unreleased section the run does not replace that is missing
    or changed; released sections not newest first; an unreleased section
    anywhere but first in the root; a file neither the root nor declared.
    Then Step 4's `check_agreement` runs on the result, then the root's
    preamble is compared with the header and the links of the archives that
    hold sections, and each written archive goes through
    `check_archive_preamble`. It returns `AssembledChanges(created, revised,
    moved)`.
- `tests/unit/tools/release_workflow/repository_simulation.py`:
  `history.status(path, code, *more)` keeps every record a path prints, in
  Git's order, so a test declares the `D` record then `!!` of a file removed
  from the index; `porcelain` writes them all, through `_covers`.
- `tests/unit/tools/release_workflow/changelog_support.py`:
  `changelog_settings`, `parsed`, `released_sections` and `release_history`.
- Tests: `test_changelog_provenance/` (51 tests:
  `test_ignored_recreation_is_kept` and `test_ignored_parent_directory_is_kept`
  among them), `test_changelog_placement/` (37 tests).
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: Step 7
  recorded as fully implemented with its evidence.

Choices the plan leaves open, made here:

- Three signatures differ from the plan's sketch. `check_assembled` takes an
  `Assembly(settings, header, history, target, at_release)` context, since
  its history and preamble checks need them, and returns the created,
  revised and moved sections the plan says are listed apart, instead of
  `None`. `preview_lines` takes the root's current links beside the
  placement, which the link block row needs. `classify_candidates` takes the
  declared archive files, which are never candidates.
- An empty declared range is judged from the placed sections. Placement runs
  after the source agreement check, so a released section there always has a
  release; a file at an empty range holding an untagged section is placed in
  its own range and then fails the agreement check on the result, as the
  design's "checked like any other" requires.
- The section digest hashes the span without its trailing blank lines,
  so a byte-preserving move that drops or adds the separator keeps it, and
  matches the design's rule that a present span equals generated content
  without its trailing blank lines.
- `check_gaps` reports the oldest release in a gap, the first in version
  order.

Writer notes: `.reviews/a.changelog-management.step7.journal.md` and
`.reviews/a.changelog-management.step7.handoff.md`.

### Change summary for step 7 changelog-management (round 1)

Staged paths (11), grouped in the root `a.commit` from least to most
dependent:

1. `test(release): declare several status records for one path`:
   `tests/unit/tools/release_workflow/repository_simulation.py`
2. `feat(release): record changelog provenance and archive ownership`:
   `tools/release_workflow/changelog/provenance.py`
3. `test(release): cover the provenance record and archive ownership`:
   `tests/unit/tools/release_workflow/test_changelog_provenance/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_provenance/test_changelog_provenance_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_provenance/test_changelog_ownership_tdd.py`
4. `feat(release): place changelog sections and check the assembled set`:
   `tools/release_workflow/changelog/placement.py`
5. `test(release): cover placement, repartition and the assembled set`:
   `tests/unit/tools/release_workflow/changelog_support.py`,
   `tests/unit/tools/release_workflow/test_changelog_placement/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_placement_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_assembled_tdd.py`
6. `docs(changelog-management): record step 7 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Group 2 imports Step 3's `headings` and `text` and `VersionToken`, with
`compose`, `document` and `git` types for annotations only; group 3 imports
group 2, the existing builders and group 1's declarations; group 4 imports
Step 3's `document`, `headings` and `text` and Step 4's `classification`;
group 5 imports group 4 and adds the builders it uses. Every commit imports
cleanly. `commit-plan-check.bat --format json` reports the plan ready
(exit 0).

### Writer response for step 7 changelog-management (round 1)

Writer response:

First round of this exchange: no earlier feedback to accept or dispute.

### Reviewer focus for step 7 changelog-management (round 1)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-7-round-1 -->

## Round 1 by reviewer - Step 7

- Recorded: 2026-12-08T20:49:30+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 7
- Outcome: answer

### Assessed index identity for step 7 changelog-management (exchange 1) (round 1)

Baseline index tree: c25ba164733b7b7813c5df8260bed670c048232d

Assessed index tree: 1eb5999a9b2551093d5b6ea3e8fa420bfafbaf34

### Implementation check for step 7 changelog-management (exchange 1) (round 1)

Result:

No. The staged code covers release destinations and gaps, ownership classification and assembly checks. The revision baseline and two ordinary placement cases fail their documented contracts.

Validation plan effects:

Recorded the verdict and three missing-work entries under step 7 in docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md.

### Pre-repair mandatory checks and coverage for step 7 changelog-management (exchange 1) (round 1)

The writer reports 9,132 passing tests, 100% measured line coverage of tools and a green speed walk. Reviewer static assessment included the two required ignored-recreation tests, archive classification, the generated span assembler and the tests of provenance, completeness and previews.

### Resolved validation set and sources for step 7 changelog-management (exchange 1) (round 1)

`ghog day --full=speed --whole-suite`, project source. Bound scope whole-suite, speed proof.

### Resolver drift and direction for step 7 changelog-management (exchange 1) (round 1)

The built-in project command completed with the current effort scope matches the request. No additive commands.

### Repository state around validation for step 7 changelog-management (exchange 1) (round 1)

The initial index matched request tree c25ba164733b7b7813c5df8260bed670c048232d. The evidence comparison reported only the attributed step 7 metadata edit and its index change. The umbrella digest matched. Assessed tree 1eb5999a9b2551093d5b6ea3e8fa420bfafbaf34.

### Repair inventory for step 7 changelog-management (exchange 1) (round 1)

Repairs made:

- Review metadata only. The validation-plan edit was attributed before staging. No substantive or polishing implementation repairs.

Paths staged:

- docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md

### Commit plan assessment for step 7 changelog-management (exchange 1) (round 1)

Independent checker exit 0, state valid, ready true, 11 staged paths, no diagnostics. Ordered subjects:

- test(release): declare several status records for one path
- feat(release): record changelog provenance and archive ownership
- test(release): cover the provenance record and archive ownership
- feat(release): place changelog sections and check the assembled set
- test(release): cover placement, repartition and the assembled set
- docs(changelog-management): record step 7 validation

Membership and dependency order remain accurate.

### Findings and boundaries for step 7 changelog-management (exchange 1) (round 1)

Unresolved findings:

- Hash the exact released section span as written, normalizing only CRLF to LF. `_section_lines` currently removes trailing blank and space-only lines and supplies a missing final newline. Distinct editorial edits therefore share `section_sha256`, making the later revision check treat changed text as unchanged. Bind the baseline to the final assembled span, including its separator, while keeping the commit-list digest limited to its recorded range. Test a trailing-line edit, final-newline removal, LF/CRLF equivalence and a byte-preserving move.
- Allow the ordinary target rebuild to discard an older engine-owned unreleased version. `_unreleased_problems` currently requires that old span to survive unless its key appears in `created`. Replacing an old snapshot with a different target therefore fails assembly even when every released span is intact. Check the planned target transition explicitly and cover the old snapshot being dropped and the new target appearing first in the root. Keep the existing guard for an unexpectedly lost current target.
- Report actual link changes in the repartition preview independently of the creation-only exemption. `_link_change` suppresses links to newly created archives even when existing sections are moving. Moving releases from the root to a new archive therefore reports only the root's lost sections and omits its link change. A move from an existing archive to a newly declared archive can omit the root row altogether when its prior links remain. Test the displayed changes for a move and retain the confirmation exemption for a creation-only first render.

Boundary-crossing work:

- None. Each finding concerns the contracts of the staged step 7 modules.

### Writer instructions for step 7 changelog-management (exchange 1) (round 1)

Correct the three findings, cover the specified cases, refresh the step 7 evidence and submit the revised staged tree.

### Decision rationale for step 7 changelog-management (exchange 1) (round 1)

Identity, the writer's validation evidence, reviewer attribution and commit grouping pass. The three unresolved behaviors block implementation completeness and readiness.

### Final reviewer decision for step 7 changelog-management (exchange 1) (round 1)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-7-round-1 -->

## Round 2 by requestor - Step 7

- Recorded: 2026-12-08T21:15:13+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 7
- Outcome: request

### Review identity for step 7 changelog-management (round 2)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 7
Review round: 2

### Code review evidence for step 7 changelog-management (round 2)

request_index_tree: 4baf5e49e133d172b4156221fb7a2fbe6e4416c2
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: test(release): declare several status records for one path
group 1 path: tests/unit/tools/release_workflow/repository_simulation.py
group 2: feat(release): record changelog provenance and archive ownership
group 2 path: tools/release_workflow/changelog/provenance.py
group 3: test(release): cover the provenance record and archive ownership
group 3 path: tests/unit/tools/release_workflow/test_changelog_provenance/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_provenance/test_changelog_provenance_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_provenance/test_changelog_ownership_tdd.py
group 4: feat(release): place changelog sections and check the assembled set
group 4 path: tools/release_workflow/changelog/placement.py
group 5: test(release): cover placement, repartition and the assembled set
group 5 path: tests/unit/tools/release_workflow/changelog_support.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_placement/__init__.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_placement_tdd.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_assembled_tdd.py
group 6: docs(changelog-management): record step 7 validation
group 6 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/changelog_support.py
staged path: tests/unit/tools/release_workflow/repository_simulation.py
staged path: tests/unit/tools/release_workflow/test_changelog_placement/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_assembled_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_placement_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_provenance/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_provenance/test_changelog_ownership_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_provenance/test_changelog_provenance_tdd.py
staged path: tools/release_workflow/changelog/placement.py
staged path: tools/release_workflow/changelog/provenance.py
```

### Validation scope for step 7 changelog-management (round 2)

Validation scope: the whole suite.

### Requestor assessment for step 7 changelog-management (round 2)

Step 7 is fully implemented: the three round 1 findings are repaired with
their tests, and the validation plan's Step 7 section reads Yes again with
updated evidence.

- Tests: `ghog day --full=speed --whole-suite --force`, the command
  `pw scope day --full=speed` resolves for this effort, forced so nothing is
  reused from a walk that started before the last test edit, reports 9149
  tests passing (17 more than round 1), coverage 100 over `tools`, no
  duration outlier and no exclusion (`exit=0`, `proof=speed`,
  `reused=none`) on the staged tree; the slowest call is 0.31 s, outside
  this step.
- Focused: the two step folders pass 105 tests (56 provenance, 49
  placement) with every line of `placement.py` and `provenance.py` covered,
  no pragma.
- Static checks: ruff, pyright strict and radon (grade B or better; the new
  `_target_problem` keeps `_unreleased_problems` there) are clean;
  `markdown-check` and cSpell report nothing on the changed validation plan.
- Completion grep: `rg -n 'rglob|os\.walk|glob\(' tools/release_workflow/changelog`
  still matches only the `docs/` listing in `provenance.py`.
- Architecture: `provenance.py` now imports Step 3's
  `document.same_as_generated` at run time, a domain module; neither new
  module imports the other, an adapter or a process module.
- Commit order: the byte-preserving move test lives in the assembled-set
  tests, so the provenance test commit imports only modules and builders
  that exist at its position; `commit-plan-check.bat --format json` reports
  the plan ready.
- Performance: the digest is one hash over the span; the transition check
  is one grouping of unreleased sections and one pass for the target; the
  link comparison is two sets. Nothing is O(n^2).
- Line counts: `placement.py` 514 and `provenance.py` 449, above their
  advisory estimates (360 and 300) and below the 550-line safe line;
  `test_changelog_placement_tdd.py` 287 and `test_changelog_provenance_tdd.py`
  234 pass their advisory estimates (280 and 220), also below the safe line.

### Implementation report for step 7 changelog-management (round 2)

Step 7 adds placement and provenance: where each section goes, when a run
needs confirmation, the checks on the assembled set, the provenance record,
and the ownership of obsolete archives. `placement.py` reads no file and
writes nothing; `provenance.py` reads only the `docs/` listing and the
candidate files and reaches Git only through a `StatusReader` port. No
command reaches either module yet.

- `tools/release_workflow/changelog/provenance.py` (new):
  - `RECORD` is `docs/CHANGELOG.provenance.json`, `SCHEMA` is 1.
    `ArchiveEntry(file, sha256)`, `SectionBaseline(version, section_sha256,
    commit_list_offset, commit_list_lines, commit_list_sha256)` and
    `ProvenanceRecord(archives, sections)` with the `archive(file)` and
    `baseline(version)` lookups.
  - `encode(record)` writes schema 1 with LF lines, one entry per line,
    archives sorted by path and sections by numeric version.
  - `read_record(content)`: `None` reads as an empty record. It refuses with
    status 2, naming the record, the entry and how to recover, bytes that are
    not UTF-8 (with the byte) or not JSON, a key repeated in one object,
    another schema (a boolean or a string `"1"` included), a missing or extra
    key, a value of another type (a boolean is not a line count), a path
    outside `docs/CHANGELOG.vX.Y.Z-vX.Y.Z.md`, a version that is not a plain
    `X.Y.Z` or too long to read, and one path or version listed twice. No
    message shows a digest.
  - `normalized_sha256(content)` hashes with CRLF read as LF and nothing
    else changed: it is the section digest, over the exact span.
    `baseline_of(version, section, span)` takes Step 6's `ComposedSection`
    and the span `arrange` wrote for it, separator included; it raises
    `ValueError` for a section without a list position or a span that is not
    that section (compared without trailing blank lines). It records the
    span's digest, then the list's offset and count clamped to the span's
    lines before its separator, and the list's digest over those lines.
  - `list_candidates(root, declared)` lists `docs/CHANGELOG.v*-v*.md` once and
    keeps the files that match the naming rule and are not declared.
    `classify_candidates(root, record, git, *, declared)` reads their states
    with one `path_status` call (none without a candidate) and returns one
    `Candidate(file, content, ownership, detail)` each: `SOURCE` (listed,
    tracked, no staged and no unstaged change, normalized bytes matching),
    `LOCAL_CHANGES` (untracked, ignored or not, or staged, unstaged or both,
    read before the bytes), `CHANGED_BY_COMMIT` (tracked and clean, bytes
    differing by more than line endings) or `UNOWNED` (not listed).
  - `check_candidates(candidates)` raises one status 2 failure listing every
    listed archive with local changes or changed by a commit, with the way
    out for each. `unowned_notices(files, placed, releases)` returns one
    notice per unowned file, kept, and fails instead, naming file and line,
    when one of its released sections is also placed or it holds the only
    copy of an eligible release.
- `tools/release_workflow/changelog/placement.py` (new):
  - `ROOT` is `CHANGELOG.md`. `destination(key, settings)` returns the
    archive whose inclusive range holds the version, else the root when the
    version is at least `recent-from` or no archive is declared; a version
    in a gap raises status 2. `check_gaps(history, settings)` stops on the
    oldest eligible release in a gap, naming its tag, the archive section
    below (with its `to`), the archive section or `[changelog] recent-from`
    above, and the remedy.
  - `NewSection(key, content, kind, origin)` is a section the run writes;
    `origin` is the file a revision was read from. `place(sections,
    settings, owned_sources)` groups sections naming a version by file (a
    curated section naming no version takes no part), refuses an unreleased
    section read from an archive, and returns `Placement(files, links,
    created, deleted, kept, notices)`: files in root then range order, the
    unreleased section first and released ones newest first; the links
    newest first; the planned files that do not exist yet; the owned sources
    neither root nor declared; the existing files of empty declared ranges,
    kept; one notice per empty range. `Placement.moves` lists each section
    placed in another file than its source or origin.
  - `is_repartition(current, planned)` is true for a move, a deletion, or a
    link that goes or appears to a file the run does not create.
    `preview_lines(current, planned)` writes `create`, `replace` and
    `delete` rows between `preview: confirmation needed` and
    `end of preview`, the path column four spaces wider than the longest
    path. The root's row reports every change of the link block, a link to
    a created archive included; only `is_repartition` exempts those links.
  - `assemble(placement, before, *, header, ending)` builds each planned
    file with Step 3's `root_preamble`, `archive_preamble` and `arrange`, and
    keeps each kept file's bytes.
  - `check_assembled(before, after, *, created, revised, context)` parses
    both sets (the root first, its line ending required of every archive)
    and lists, in one status 2 failure: a released section repeated, outside
    its destination, new but not created, changed but not revised, or
    missing; an unreleased section other than the target's left in the set;
    the target's unreleased section missing or changed when the run does not
    rebuild it, or present though neither a source nor created; a rebuilt
    target missing; released sections not newest first; an unreleased section
    anywhere but first in the root; a file neither the root nor declared.
    Then Step 4's `check_agreement` runs on the result, then the root's
    preamble is compared with the header and the links of the archives that
    hold sections, and each written archive goes through
    `check_archive_preamble`. It returns `AssembledChanges(created, revised,
    moved)`.
- `tests/unit/tools/release_workflow/repository_simulation.py`:
  `history.status(path, code, *more)` keeps every record a path prints, in
  Git's order, so a test declares the `D` record then `!!` of a file removed
  from the index; `porcelain` writes them all, through `_covers`.
- `tests/unit/tools/release_workflow/changelog_support.py`:
  `changelog_settings`, `parsed`, `released_sections` and `release_history`.
- Tests: `test_changelog_provenance/` (56 tests:
  `test_ignored_recreation_is_kept` and `test_ignored_parent_directory_is_kept`
  among them), `test_changelog_placement/` (49 tests).
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: Step 7
  recorded as fully implemented with its evidence.

Choices the plan leaves open, made here:

- Four signatures differ from the plan's sketch. `check_assembled` takes an
  `Assembly(settings, header, history, target, at_release)` context, since
  its history and preamble checks need them, and returns the created,
  revised and moved sections the plan says are listed apart, instead of
  `None`. `preview_lines` takes the root's current links beside the
  placement, which the link block row needs. `classify_candidates` takes the
  declared archive files, which are never candidates. `baseline_of` takes the
  span as assembled, which the section digest covers.
- An empty declared range is judged from the placed sections. Placement runs
  after the source agreement check, so a released section there always has a
  release; a file at an empty range holding an untagged section is placed in
  its own range and then fails the agreement check on the result, as the
  design's "checked like any other" requires.
- `check_gaps` reports the oldest release in a gap, the first in version
  order.

Writer notes: `.reviews/a.changelog-management.step7.journal.md` and
`.reviews/a.changelog-management.step7.handoff.md`.

### Change summary for step 7 changelog-management (round 2)

Staged paths (11), grouped in the root `a.commit` from least to most
dependent:

1. `test(release): declare several status records for one path`:
   `tests/unit/tools/release_workflow/repository_simulation.py`
2. `feat(release): record changelog provenance and archive ownership`:
   `tools/release_workflow/changelog/provenance.py`
3. `test(release): cover the provenance record and archive ownership`:
   `tests/unit/tools/release_workflow/test_changelog_provenance/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_provenance/test_changelog_provenance_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_provenance/test_changelog_ownership_tdd.py`
4. `feat(release): place changelog sections and check the assembled set`:
   `tools/release_workflow/changelog/placement.py`
5. `test(release): cover placement, repartition and the assembled set`:
   `tests/unit/tools/release_workflow/changelog_support.py`,
   `tests/unit/tools/release_workflow/test_changelog_placement/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_placement_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_assembled_tdd.py`
6. `docs(changelog-management): record step 7 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Group 2 imports Step 3's `document.same_as_generated`, `headings` and `text`
and `VersionToken`, with `compose`, `document` and `git` types for
annotations only; group 3 imports group 2, Step 6's `compose`, the builders
that existed before this step and group 1's declarations; group 4 imports
Step 3's `document`, `headings` and `text` and Step 4's `classification`;
group 5 imports groups 2 and 4 and adds the builders it uses. Every commit
imports cleanly. The groups and their membership are unchanged since round
1; the group 2 to 5 messages now describe the repaired behavior. `commit-plan-check.bat --format json` reports the plan ready
(exit 0).

### Writer response for step 7 changelog-management (round 2)

Writer response:

All three round 1 findings are accepted and repaired in the staged tree; none
is disputed.

- Exact section digest: `section_digest` and the line trimming are gone. The
  section digest is `normalized_sha256` of the exact span, CRLF read as LF
  and nothing else changed. `baseline_of(version, section, span)` takes the
  span `arrange` wrote, separator included, refuses one that is not the
  composed section (compared without trailing blank lines), and records the
  span's digest; the list's offset and count are clamped to the span's lines
  before its separator, so the list digest stays on its recorded range.
  Tests: a space-only trailing line, an extra blank line, a dropped
  separator and a dropped final line ending each change the digest; LF and
  CRLF agree; a followed and a last section give their own span digests; a
  foreign span is refused; and a section recorded in the root, then moved by
  `place` and `assemble` to the end of an archive, keeps its span and its
  digest (in the assembled-set tests, so the provenance test commit needs no
  placement module).
- Target transition: `_unreleased_problems` now takes the target. An
  unreleased section of another version may go, in either heading form; one
  left in the assembled set is refused, with or without a target. For the
  target, `_target_problem` refuses a kept target that is missing or changed,
  one present though neither a source nor created, and a rebuilt one
  missing after the run. Tests: an older hash-bearing snapshot replaced by
  the rebuilt target first in the root, an older form of the target replaced,
  a snapshot dropped with no target section, a kept target unchanged, four
  wrong transitions and a snapshot refused without a target.
- Preview link changes: `_link_change` compares the link sets as they are,
  links to created archives included, and only `is_repartition` keeps the
  creation exemption. Tests: releases leaving the root for a created archive
  show `link block: 0 links, now 1` beside the lost sections, and an
  unlinked obsolete archive moving to a created one shows the root row
  `link block: 1 link, now 2`; the creation-only first render is still no
  repartition.

The validation plan's Step 7 reads Yes again, the reviewer's missing-work
list removed, and the implementation, coverage, architecture and line-count
entries updated; `baseline_of` joins the signatures that differ from the
plan's sketch.

One more correction: `placement.py`, `provenance.py` and the validation plan
had CRLF line endings in the index, unlike the rest of the repository. All
three are LF again, so the staged diff of the validation plan shows only its
edits.

### Reviewer focus for step 7 changelog-management (round 2)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-7-round-2 -->

## Round 2 by reviewer - Step 7

- Recorded: 2026-12-08T21:18:37+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 7
- Outcome: answer

### Assessed index identity for step 7 changelog-management (exchange 1) (round 2)

Baseline index tree: 4baf5e49e133d172b4156221fb7a2fbe6e4416c2

Assessed index tree: e70640650963f1cea47f6687f1a3e70c0de1cfcc

### Implementation check for step 7 changelog-management (exchange 1) (round 2)

Result:

No. The exact-span digest, byte-preserving move, older-snapshot replacement and preview link changes have regression coverage. The rebuilt target can still have the wrong heading form or survive in both forms.

Validation plan effects:

Updated the Step 7 verdict and missing-work section in docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md.

### Pre-repair mandatory checks and coverage for step 7 changelog-management (exchange 1) (round 2)

The writer reports 9,149 passing tests and 100% measured line coverage of tools. Static review traced the assembly checks through target detection, release agreement and root ordering. The tests cover the expected transitions but omit both invalid heading combinations described below.

### Resolved validation set and sources for step 7 changelog-management (exchange 1) (round 2)

`ghog day --full=speed --whole-suite`, project source. Bound scope is whole-suite.

### Resolver drift and direction for step 7 changelog-management (exchange 1) (round 2)

The current scope command matches the request. No resolver drift.

### Repository state around validation for step 7 changelog-management (exchange 1) (round 2)

The initial index matched 4baf5e49e133d172b4156221fb7a2fbe6e4416c2. The evidence comparison identified only the attributed Step 7 validation-plan edit and the index change. The umbrella digest matched. Assessed tree e70640650963f1cea47f6687f1a3e70c0de1cfcc.

### Repair inventory for step 7 changelog-management (exchange 1) (round 2)

Repairs made:

- Review metadata only. The validation-plan edit was attributed before staging. No substantive or polishing implementation repairs.

Paths staged:

- docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md

### Commit plan assessment for step 7 changelog-management (exchange 1) (round 2)

Independent checker exit 0. Six valid groups cover all 11 staged paths with no diagnostics. Membership, order, scope and subjects fit.

- test(release): declare several status records for one path
- feat(release): record changelog provenance and archive ownership
- test(release): cover the provenance record and archive ownership
- feat(release): place changelog sections and check the assembled set
- test(release): cover placement, repartition and the assembled set
- docs(changelog-management): record step 7 validation

Refresh the final group body after rework. It still says three signature differences while the validation plan records four.

### Findings and boundaries for step 7 changelog-management (exchange 1) (round 2)

Unresolved findings:

- `_unreleased_problems` treats any section with the target key as present. When the key is in `created`, `_target_problem` accepts that result without checking the heading kind. In an ordinary refresh, a released-only section for the untagged target passes because history exempts that target. At release, an unreleased target first in the root followed by a released copy also passes because order and history inspect the two kinds separately. Check the expected target kind and uniqueness for the operation, and cover both status 2 refusals while preserving tagged first render.

Boundary-crossing work: None.

### Writer instructions for step 7 changelog-management (exchange 1) (round 2)

Enforce the expected target heading form and uniqueness in the assembled result. Add regression cases for the released-only untagged refresh and the release retaining both forms. Update the Step 7 evidence and final commit-plan body before resubmission.

### Decision rationale for step 7 changelog-management (exchange 1) (round 2)

Identity, bound validation evidence, staging attribution and commit grouping were verified. The missing target-transition guard and its absent regression cases block readiness.

### Final reviewer decision for step 7 changelog-management (exchange 1) (round 2)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-7-round-2 -->

## Round 3 by requestor - Step 7

- Recorded: 2026-12-08T21:28:42+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 7
- Outcome: request

### Review identity for step 7 changelog-management (round 3)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 7
Review round: 3

### Code review evidence for step 7 changelog-management (round 3)

request_index_tree: 0a9f28499ae12903dca815671f7143bbac3cd5e8
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: test(release): declare several status records for one path
group 1 path: tests/unit/tools/release_workflow/repository_simulation.py
group 2: feat(release): record changelog provenance and archive ownership
group 2 path: tools/release_workflow/changelog/provenance.py
group 3: test(release): cover the provenance record and archive ownership
group 3 path: tests/unit/tools/release_workflow/test_changelog_provenance/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_provenance/test_changelog_provenance_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_provenance/test_changelog_ownership_tdd.py
group 4: feat(release): place changelog sections and check the assembled set
group 4 path: tools/release_workflow/changelog/placement.py
group 5: test(release): cover placement, repartition and the assembled set
group 5 path: tests/unit/tools/release_workflow/changelog_support.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_placement/__init__.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_placement_tdd.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_assembled_tdd.py
group 6: docs(changelog-management): record step 7 validation
group 6 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/changelog_support.py
staged path: tests/unit/tools/release_workflow/repository_simulation.py
staged path: tests/unit/tools/release_workflow/test_changelog_placement/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_assembled_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_placement_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_provenance/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_provenance/test_changelog_ownership_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_provenance/test_changelog_provenance_tdd.py
staged path: tools/release_workflow/changelog/placement.py
staged path: tools/release_workflow/changelog/provenance.py
```

### Validation scope for step 7 changelog-management (round 3)

Validation scope: the whole suite.

### Requestor assessment for step 7 changelog-management (round 3)

Step 7 is fully implemented: the round 2 finding is repaired with its tests,
and the validation plan's Step 7 section reads Yes again with updated
evidence.

- Tests: `ghog day --full=speed --whole-suite --force`, the command
  `pw scope day --full=speed` resolves for this effort, forced so the proof
  covers this tree alone, reports 9153 tests passing (4 more than round 2),
  coverage 100 over `tools`, no duration outlier and no exclusion
  (`exit=0`, `proof=speed`, `reused=none`) on the staged tree, which no
  edit touched while it ran; the slowest call is 0.31 s, outside this step.
- Focused: the two step folders pass 109 tests (56 provenance, 53
  placement) with every line of `placement.py` and `provenance.py` covered,
  no pragma.
- Static checks: ruff, pyright strict and radon (grade B or better after
  splitting `_kept_problem` out of `_target_problem`) are clean;
  `markdown-check` and cSpell report nothing on the changed validation plan.
- Completion grep: `rg -n 'rglob|os\.walk|glob\(' tools/release_workflow/changelog`
  still matches only the `docs/` listing in `provenance.py`.
- Architecture: the target rule reads only the parsed result and the
  `Assembly` context already passed in; no import changes.
- Commit plan: `commit-plan-check.bat --format json` reports the six groups
  ready; the final group's body counts four signature differences.
- Performance: one pass over the result's sections collects the target's,
  and one pass over the history entries tells a tagged target. Nothing is
  O(n^2).
- Line counts: `placement.py` 539 and `provenance.py` 449, above their
  advisory estimates (360 and 300) and below the 550-line safe line;
  `test_changelog_assembled_tdd.py` 281, `test_changelog_placement_tdd.py`
  287 and `test_changelog_provenance_tdd.py` 234 pass their advisory
  estimates (280, 280 and 220), all below the safe line.

### Implementation report for step 7 changelog-management (round 3)

Step 7 adds placement and provenance: where each section goes, when a run
needs confirmation, the checks on the assembled set, the provenance record,
and the ownership of obsolete archives. `placement.py` reads no file and
writes nothing; `provenance.py` reads only the `docs/` listing and the
candidate files and reaches Git only through a `StatusReader` port. No
command reaches either module yet.

- `tools/release_workflow/changelog/provenance.py` (new):
  - `RECORD` is `docs/CHANGELOG.provenance.json`, `SCHEMA` is 1.
    `ArchiveEntry(file, sha256)`, `SectionBaseline(version, section_sha256,
    commit_list_offset, commit_list_lines, commit_list_sha256)` and
    `ProvenanceRecord(archives, sections)` with the `archive(file)` and
    `baseline(version)` lookups.
  - `encode(record)` writes schema 1 with LF lines, one entry per line,
    archives sorted by path and sections by numeric version.
  - `read_record(content)`: `None` reads as an empty record. It refuses with
    status 2, naming the record, the entry and how to recover, bytes that are
    not UTF-8 (with the byte) or not JSON, a key repeated in one object,
    another schema (a boolean or a string `"1"` included), a missing or extra
    key, a value of another type (a boolean is not a line count), a path
    outside `docs/CHANGELOG.vX.Y.Z-vX.Y.Z.md`, a version that is not a plain
    `X.Y.Z` or too long to read, and one path or version listed twice. No
    message shows a digest.
  - `normalized_sha256(content)` hashes with CRLF read as LF and nothing
    else changed: it is the section digest, over the exact span.
    `baseline_of(version, section, span)` takes Step 6's `ComposedSection`
    and the span `arrange` wrote for it, separator included; it raises
    `ValueError` for a section without a list position or a span that is not
    that section (compared without trailing blank lines). It records the
    span's digest, then the list's offset and count clamped to the span's
    lines before its separator, and the list's digest over those lines.
  - `list_candidates(root, declared)` lists `docs/CHANGELOG.v*-v*.md` once and
    keeps the files that match the naming rule and are not declared.
    `classify_candidates(root, record, git, *, declared)` reads their states
    with one `path_status` call (none without a candidate) and returns one
    `Candidate(file, content, ownership, detail)` each: `SOURCE` (listed,
    tracked, no staged and no unstaged change, normalized bytes matching),
    `LOCAL_CHANGES` (untracked, ignored or not, or staged, unstaged or both,
    read before the bytes), `CHANGED_BY_COMMIT` (tracked and clean, bytes
    differing by more than line endings) or `UNOWNED` (not listed).
  - `check_candidates(candidates)` raises one status 2 failure listing every
    listed archive with local changes or changed by a commit, with the way
    out for each. `unowned_notices(files, placed, releases)` returns one
    notice per unowned file, kept, and fails instead, naming file and line,
    when one of its released sections is also placed or it holds the only
    copy of an eligible release.
- `tools/release_workflow/changelog/placement.py` (new):
  - `ROOT` is `CHANGELOG.md`. `destination(key, settings)` returns the
    archive whose inclusive range holds the version, else the root when the
    version is at least `recent-from` or no archive is declared; a version
    in a gap raises status 2. `check_gaps(history, settings)` stops on the
    oldest eligible release in a gap, naming its tag, the archive section
    below (with its `to`), the archive section or `[changelog] recent-from`
    above, and the remedy.
  - `NewSection(key, content, kind, origin)` is a section the run writes;
    `origin` is the file a revision was read from. `place(sections,
    settings, owned_sources)` groups sections naming a version by file (a
    curated section naming no version takes no part), refuses an unreleased
    section read from an archive, and returns `Placement(files, links,
    created, deleted, kept, notices)`: files in root then range order, the
    unreleased section first and released ones newest first; the links
    newest first; the planned files that do not exist yet; the owned sources
    neither root nor declared; the existing files of empty declared ranges,
    kept; one notice per empty range. `Placement.moves` lists each section
    placed in another file than its source or origin.
  - `is_repartition(current, planned)` is true for a move, a deletion, or a
    link that goes or appears to a file the run does not create.
    `preview_lines(current, planned)` writes `create`, `replace` and
    `delete` rows between `preview: confirmation needed` and
    `end of preview`, the path column four spaces wider than the longest
    path. The root's row reports every change of the link block, a link to
    a created archive included; only `is_repartition` exempts those links.
  - `assemble(placement, before, *, header, ending)` builds each planned
    file with Step 3's `root_preamble`, `archive_preamble` and `arrange`, and
    keeps each kept file's bytes.
  - `check_assembled(before, after, *, created, revised, context)` parses
    both sets (the root first, its line ending required of every archive)
    and lists, in one status 2 failure: a released section repeated, outside
    its destination, new but not created, changed but not revised, or
    missing; an unreleased section other than the target's left in the set;
    the target's unreleased section missing or changed when the run does not
    rebuild it, or present though neither a source nor created; a rebuilt
    target missing; the target in two forms; a created target in another form
    than the run writes, released at release or once a release names it,
    unreleased otherwise; released sections not newest first; an unreleased section
    anywhere but first in the root; a file neither the root nor declared.
    Then Step 4's `check_agreement` runs on the result, then the root's
    preamble is compared with the header and the links of the archives that
    hold sections, and each written archive goes through
    `check_archive_preamble`. It returns `AssembledChanges(created, revised,
    moved)`.
- `tests/unit/tools/release_workflow/repository_simulation.py`:
  `history.status(path, code, *more)` keeps every record a path prints, in
  Git's order, so a test declares the `D` record then `!!` of a file removed
  from the index; `porcelain` writes them all, through `_covers`.
- `tests/unit/tools/release_workflow/changelog_support.py`:
  `changelog_settings`, `parsed`, `released_sections` and `release_history`.
- Tests: `test_changelog_provenance/` (56 tests:
  `test_ignored_recreation_is_kept` and `test_ignored_parent_directory_is_kept`
  among them), `test_changelog_placement/` (53 tests).
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: Step 7
  recorded as fully implemented with its evidence.

Choices the plan leaves open, made here:

- Four signatures differ from the plan's sketch. `check_assembled` takes an
  `Assembly(settings, header, history, target, at_release)` context, since
  its history and preamble checks need them, and returns the created,
  revised and moved sections the plan says are listed apart, instead of
  `None`. `preview_lines` takes the root's current links beside the
  placement, which the link block row needs. `classify_candidates` takes the
  declared archive files, which are never candidates. `baseline_of` takes the
  span as assembled, which the section digest covers.
- An empty declared range is judged from the placed sections. Placement runs
  after the source agreement check, so a released section there always has a
  release; a file at an empty range holding an untagged section is placed in
  its own range and then fails the agreement check on the result, as the
  design's "checked like any other" requires.
- `check_gaps` reports the oldest release in a gap, the first in version
  order.

Writer notes: `.reviews/a.changelog-management.step7.journal.md` and
`.reviews/a.changelog-management.step7.handoff.md`.

### Change summary for step 7 changelog-management (round 3)

Staged paths (11), grouped in the root `a.commit` from least to most
dependent:

1. `test(release): declare several status records for one path`:
   `tests/unit/tools/release_workflow/repository_simulation.py`
2. `feat(release): record changelog provenance and archive ownership`:
   `tools/release_workflow/changelog/provenance.py`
3. `test(release): cover the provenance record and archive ownership`:
   `tests/unit/tools/release_workflow/test_changelog_provenance/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_provenance/test_changelog_provenance_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_provenance/test_changelog_ownership_tdd.py`
4. `feat(release): place changelog sections and check the assembled set`:
   `tools/release_workflow/changelog/placement.py`
5. `test(release): cover placement, repartition and the assembled set`:
   `tests/unit/tools/release_workflow/changelog_support.py`,
   `tests/unit/tools/release_workflow/test_changelog_placement/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_placement_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_assembled_tdd.py`
6. `docs(changelog-management): record step 7 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Group 2 imports Step 3's `document.same_as_generated`, `headings` and `text`
and `VersionToken`, with `compose`, `document` and `git` types for
annotations only; group 3 imports group 2, Step 6's `compose`, the builders
that existed before this step and group 1's declarations; group 4 imports
Step 3's `document`, `headings` and `text` and Step 4's `classification`;
group 5 imports groups 2 and 4 and adds the builders it uses. Every commit
imports cleanly. The groups and their membership are unchanged since round
1; the group 4 to 6 messages now describe the round 2 repair, and group 6
counts four signature differences. `commit-plan-check.bat --format json` reports the plan ready
(exit 0).

### Writer response for step 7 changelog-management (round 3)

Writer response:

The round 2 finding is accepted and repaired in the staged tree; it is not
disputed.

- Target form and uniqueness: `_unreleased_problems` now takes the whole
  `Assembly` context and collects every section of the target, whatever its
  kind. `_target_problem` refuses the target in two forms, such as a release
  keeping its snapshot beside the released section, with every place named.
  For a target the run creates, `_created_problem` requires it present and
  in the form `_written_kind` gives: released at release or once a release
  in the history names the target, unreleased otherwise. A target the run
  keeps goes through `_kept_problem`, the round 1 checks unchanged. The split
  keeps every function at radon grade B or better.
- Tests: an ordinary refresh writing the untagged target released stops
  with status 2 naming the line and both forms; at release, the snapshot
  kept beside the released target stops naming both lines, and a target
  left unreleased stops too; a tagged target's first render outside a
  release run writes it released and passes, returning it as created. The
  release test of round 1, which replaces the snapshot with the released
  target, still passes.

The validation plan's Step 7 reads Yes again, the reviewer's missing-work
entry removed and the assembled-set rule, coverage list, evidence and line
counts updated. The final `a.commit` group now counts four signature
differences, and groups 4 and 5 describe the new rule and its tests.

### Reviewer focus for step 7 changelog-management (round 3)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-7-round-3 -->

## Round 3 by reviewer - Step 7

- Recorded: 2026-12-08T21:30:30+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 7
- Outcome: answer

### Assessed index identity for step 7 changelog-management (exchange 1) (round 3)

Baseline index tree: 0a9f28499ae12903dca815671f7143bbac3cd5e8

Assessed index tree: 0a9f28499ae12903dca815671f7143bbac3cd5e8

### Implementation check for step 7 changelog-management (exchange 1) (round 3)

Result:

Yes. The ordinary refresh requires an unreleased heading for a rebuilt untagged target. Release requires a released heading, and mixed copies are refused with both locations. A tagged first render still accepts the released form. The earlier exact-span digest, byte-preserving move, older-snapshot replacement and preview cases retain their regression coverage.

Validation plan effects:

The writer recorded the corrected Step 7 verdict and coverage. Reviewer edits were unnecessary. The umbrella digest matched.

### Pre-repair mandatory checks and coverage for step 7 changelog-management (exchange 1) (round 3)

The writer reports 9,153 passing tests, including 109 focused placement and provenance tests. The recorded whole-suite walk ended with exit 0, 100% measured coverage, zero outliers and zero exclusions. Static assessment of the staged diff and its regression cases found no remaining coverage gap for this step.

### Resolved validation set and sources for step 7 changelog-management (exchange 1) (round 3)

`ghog day --full=speed --whole-suite`, project source. Bound scope is whole-suite.

### Resolver drift and direction for step 7 changelog-management (exchange 1) (round 3)

The current scope command matches the request. No resolver drift.

### Repository state around validation for step 7 changelog-management (exchange 1) (round 3)

The captured and assessed index both match the request tree 0a9f28499ae12903dca815671f7143bbac3cd5e8. Validation-state comparison was acceptable with empty changed-path lists.

### Repair inventory for step 7 changelog-management (exchange 1) (round 3)

Repairs made: None.

Paths staged: None.

### Commit plan assessment for step 7 changelog-management (exchange 1) (round 3)

Independent checker exit 0. Six valid groups cover all 11 staged paths with no diagnostics. The subjects and dependency order fit the staged work, and the final group describes the four signature differences.

- test(release): declare several status records for one path
- feat(release): record changelog provenance and archive ownership
- test(release): cover the provenance record and archive ownership
- feat(release): place changelog sections and check the assembled set
- test(release): cover placement, repartition and the assembled set
- docs(changelog-management): record step 7 validation

### Findings and boundaries for step 7 changelog-management (exchange 1) (round 3)

Unresolved findings: None.

Boundary-crossing work: None.

### Writer instructions for step 7 changelog-management (exchange 1) (round 3)

The staged Step 7 changes are ready for the human commit decision.

### Decision rationale for step 7 changelog-management (exchange 1) (round 3)

Round identity, implementation completeness, validation and coverage evidence, staged attribution, resolution of findings and commit grouping all pass. Advisory commit-ready.

### Final reviewer decision for step 7 changelog-management (exchange 1) (round 3)

Decision: commit-ready (advisory). The evidence floor is complete, but this recommendation does not authorize a commit; authority remains at the durable human gate.

<!-- review-entry-id: answer-step-7-round-3 -->

## Round 3 by human - Step 7 - human-confirmation

- Recorded: 2026-12-09T00:14:26+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 7
- Outcome: human-confirmation

Human choice: Commit
Outcome: continue-owning-workflow

<!-- review-entry-id: human-confirmation-round-3 -->

## Round 1 by requestor - Step 8

- Recorded: 2026-12-09T10:06:13+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Implementation step: 8
- Outcome: request

### Review identity for step 8 changelog-management (round 1)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 8
Review round: 1

### Code review evidence for step 8 changelog-management (round 1)

request_index_tree: 7a9c5e565a11d5bb2fcdabdb73b125822dcf02b5
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: test(release): add tag alias builders
group 1 path: tests/unit/tools/release_workflow/changelog_history_support.py
group 2: feat(release): render missing releases from tags
group 2 path: tools/release_workflow/changelog/first_render.py
group 3: test(release): cover the first render from tags
group 3 path: tests/unit/tools/release_workflow/test_changelog_first_render/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_first_render/test_changelog_first_render_tdd.py
group 4: feat(release): revise a section's commit list
group 4 path: tools/release_workflow/changelog/revision.py
group 5: test(release): cover revisions and suggested ranges
group 5 path: tests/unit/tools/release_workflow/test_changelog_revision/__init__.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_revision/test_changelog_revision_tdd.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_revision/test_changelog_revision_candidates_tdd.py
group 6: docs(changelog-management): record step 8 validation
group 6 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/changelog_history_support.py
staged path: tests/unit/tools/release_workflow/test_changelog_first_render/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_first_render/test_changelog_first_render_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_revision/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_revision/test_changelog_revision_candidates_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_revision/test_changelog_revision_tdd.py
staged path: tools/release_workflow/changelog/first_render.py
staged path: tools/release_workflow/changelog/revision.py
```

### Validation scope for step 8 changelog-management (round 1)

Validation scope: the whole suite.

### Requestor assessment for step 8 changelog-management (round 1)

Step 8 is fully implemented: every deliverable the plan lists for it is in the
staged work, and the validation plan's Step 8 section records it with its
evidence and the differences from the plan's sketch.

- Tests: `ghog day --full=speed --whole-suite`, the speed level of the
  command `pw scope day` resolves for this effort, reports 9239 tests
  passing, coverage 100 over `tools`, no duration outlier and no exclusion
  (`exit=0`, `proof=speed`, check and affected reused from the walk just
  before) on the staged tree; the slowest call is 0.31 s, outside this step.
  Before it, `ghog single` on the two new folders passed 86 tests, and
  `ghog day --whole-suite` reported `exit=0` with 147 affected tests.
- Plan-named test: `test_notice_dates_are_local_and_labelled` passes the
  fixed `-05:00` zone; the older of two distinct tag objects, tagged
  2026-10-06 00:30 +02:00, shows as 2026-10-05 17:30:00 -05:00 labelled
  with its alias, the title and notes are labelled with the naming alias,
  and the heading keeps 2026-10-06. `test_notices_without_dates_gain_none`
  covers one instant, a lightweight alias and a shared tag object.
- Completion grep: `rg -n 'sha256' tools/release_workflow/changelog/revision.py`
  shows every digest taken through `provenance.normalized_sha256`, the
  other matches being the baseline's field names.
- Static checks: ruff, pyright strict and radon (grade B or better) are
  clean on the new modules and tests, as is the walk's `ghog check`;
  `markdown-check` and cSpell report nothing on the changed validation
  plan.
- Coverage: every line of `first_render.py` and `revision.py` is covered by
  the step's own test folders, with no pragma.
- Architecture: neither module reads a file, starts a process or writes;
  `first_render.py` builds Step 6's `RenderRequest` value, and `revision.py`
  uses Step 7's `is_repartition`, `baseline_of` and `normalized_sha256`;
  neither imports an adapter, the Git port or the other.
- Performance: the first render is linear in sections and releases, with at
  most two aliases per release; locating a matching section hashes it and
  its list once; line differences trim the common start and end in one
  pass each. The candidate search of a changed section scans it once per
  recorded list length, O(n x k), the bound the plan's complexity section
  states for it, and runs only on a refused revision.
- Feature integrity: no existing production module changes; the history
  support only gains builders.
- Line counts: `first_render.py` 230 and `revision.py` 332, at and slightly
  above their advisory estimates (230 and 320) and below the 550-line safe
  line; every test file and the history support (+36 against +40) stay
  below their estimates.

### Implementation report for step 8 changelog-management (round 1)

Step 8 adds the first render of missing history (`first_render.py`) and the
explicit revision of a released section's commit list (`revision.py`). Both
modules read no file, start no process and write nothing; they take the
release history, parsed sections, provenance baselines and bytes. No command
reaches either module yet: Steps 10, 11 and 13 wire them in.

- `tools/release_workflow/changelog/first_render.py` (new):
  - `missing_releases(history, sections)` keeps each eligible release HEAD
    reaches that no source file holds as a released section, newest first.
    `render_requests(history, releases)` gives one Step 6 `RenderRequest`
    per release over its selector range, the baseline release's commit and
    the target's commit as peeled ids, `None` for the oldest release.
  - `release_metadata(entry, *, local_zone=None)` returns
    `ReleaseMetadata(title, date, notes, notices, source)`. The date is the
    calendar day, in its own recorded offset, of the annotated alias with
    the oldest tagger instant, the naming alias on a tie (design Q27). The
    title is the whole first line of the naming alias's message when that
    alias is annotated, otherwise of the annotated alias (design Q32); the
    notes are that message below its first line. `source` is
    `tag <name>`, so `compose(..., notes_source=metadata.source)` numbers
    the notes as lines of that tag's message. `ReleaseMetadata.heading`
    goes through Step 6's `released_heading`, always with `v`.
  - `trim_terminal_metadata(body)` removes a `Release tooling:` trailer that
    is the last nonempty line, or the last but one before a final `[valid]`
    line, with that line and the lines after it (design Q14). Lines are read
    with `str.splitlines`, as the tag classifier reads annotations, and the
    trailer test is the classifier's: the prefix and a nonempty value.
  - Alias notices: a lightweight alias beside an annotated one gives a
    notice that the release mixes the annotated tag with the lightweight
    one, which has no date or message, and that its date, title and notes
    come from the annotated tag. Two annotated aliases with equal message and tagger date,
    two refs to one tag object included, give none. Otherwise the notice
    names both and says where the date and where the title and notes come
    from; it shows dates only when the two instants differ, each formatted
    `%Y-%m-%d %H:%M:%S %:z` after `astimezone(local_zone)`, so `None` uses
    the running computer's zone with the offset in effect at that instant
    (plan decision Q11). Equal instants say `tagged at the same instant`;
    an annotated alias whose tagger date Git reports empty gives no date.
  - Stops, status 2: every alias lightweight, or no annotated alias with a
    tagger date, each naming the tags and the way out.
- `tools/release_workflow/changelog/revision.py` (new):
  - `CommitListRegion(path, start, end)`: lines of the file holding the
    section, start included, end excluded.
  - `locate(section, baseline, fresh, *, lines=None)`: the author's region
    when `lines` is given, checked to lie below the heading within the
    section; otherwise, while `normalized_sha256(section.span)` equals the
    baseline's section digest and the recorded run's digest equals the list
    digest, the recorded run. Any other case raises
    `RevisionNeedsRegionError` (a `ChangelogError`, status 2) with
    `RegionCandidate(region, reason, differences)` values: for a changed
    section or a stale list digest, the recorded position clamped to the
    section's content, then each run of the recorded length matching the
    list digest, merged by range; a recorded empty list is not searched
    for. For a section without a baseline, the run from the first
    level-three heading outside fenced blocks whose text a group heading of
    the fresh list also has, to the end of the content. The message names
    the file and heading line, the reason, the option, and each range with
    its line differences, and shows no digest.
  - `parse_lines_option(text)`: `([1-9][0-9]{0,8}):([1-9][0-9]{0,8})` with
    the start not after the end, else status 2 with the expected form.
  - `fresh_list(composed)` cuts the commit list of a section composed from
    the fresh rendering; `replace_region(section, region, fresh)` keeps
    every other byte and ends a last unterminated line before an insertion;
    `line_differences(old, new, *, first)` trims the common first and last
    lines and numbers the rest as lines of the file.
  - `new_baseline(section, region, fresh, span)` builds a `ComposedSection`
    of the revised bytes with the region's offset and the fresh line count
    and calls Step 7's `baseline_of(version, composed, span)`, which refuses
    a span that is not the revised section as assembled.
  - `check_no_repartition(current, planned, version)` refuses with status 2
    when Step 7's `is_repartition` is true (design Q16).
- `tests/unit/tools/release_workflow/changelog_history_support.py`: adds
  `annotated`, `lightweight`, `message` and `release_entry`.
- New tests: `test_changelog_first_render/test_changelog_first_render_tdd.py`
  (the plan-named `test_notice_dates_are_local_and_labelled` included),
  `test_changelog_revision/test_changelog_revision_tdd.py` and
  `test_changelog_revision/test_changelog_revision_candidates_tdd.py`.
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: Step 8
  reads Yes, with the differences from the plan's sketch and their reasons.

Differences from the plan's sketch, each recorded in the validation plan:
`trim_terminal_metadata` works on text, since the annotation and the notes
`compose` takes are text; `ReleaseMetadata` adds `source`; `locate` takes the
author's region as a keyword; the exception is `RevisionNeedsRegionError`
because ruff's N818 asks for the `Error` suffix and no module of the project
suppresses it; `render_requests`, `fresh_list` and `check_no_repartition`
name the helpers the plan's tests imply.

Writer notes: `.reviews/a.changelog-management.step8.journal.md` and
`.reviews/a.changelog-management.step8.handoff.md`.

### Change summary for step 8 changelog-management (round 1)

Staged paths (9), grouped in the root `a.commit` from least to most
dependent:

1. `test(release): add tag alias builders`:
   `tests/unit/tools/release_workflow/changelog_history_support.py`
2. `feat(release): render missing releases from tags`:
   `tools/release_workflow/changelog/first_render.py`
3. `test(release): cover the first render from tags`:
   `tests/unit/tools/release_workflow/test_changelog_first_render/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_first_render/test_changelog_first_render_tdd.py`
4. `feat(release): revise a section's commit list`:
   `tools/release_workflow/changelog/revision.py`
5. `test(release): cover revisions and suggested ranges`:
   `tests/unit/tools/release_workflow/test_changelog_revision/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_revision/test_changelog_revision_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_revision/test_changelog_revision_candidates_tdd.py`
6. `docs(changelog-management): record step 8 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Group 1 imports only existing modules; group 2 imports Step 6's `compose`
and `render` and Step 3's `headings` and `text`; group 3 imports group 1,
group 2, and Step 3, 6 and 7 modules; group 4 imports Step 6's `compose`,
Step 7's `placement` and `provenance`, and Step 3's `text`; group 5 imports
group 4 and Step 3, 6 and 7 modules, but neither group 1 nor group 2. Every
commit imports cleanly. Every staged path is LF in the index.
`commit-plan-check.bat --format json` reports the plan ready (exit 0).

### Writer response for step 8 changelog-management (round 1)

Writer response:

First round of this exchange: no earlier feedback to accept or dispute.

### Reviewer focus for step 8 changelog-management (round 1)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-8-round-1 -->

## Round 1 by reviewer - Step 8

- Recorded: 2026-12-09T10:12:10+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 8
- Outcome: answer

### Assessed index identity for step 8 changelog-management (exchange 1) (round 1)

Baseline index tree: 7a9c5e565a11d5bb2fcdabdb73b125822dcf02b5

Assessed index tree: efc6763e1bbe07107330972cd425cd68727e7453

### Implementation check for step 8 changelog-management (exchange 1) (round 1)

Result:

No. Step 8 has NOT been fully implemented.

First render follows the planned alias, date and history rules. Four revision cases remain open. The staged tests cover the ordinary LF and CRLF cases, while the missing tests concern how two revisions compose and where a generated line ends.

Validation plan effects:

Updated and staged only the step 8 assessment, missing-work list and coverage discussion in the validation plan.

### Pre-repair mandatory checks and coverage for step 8 changelog-management (exchange 1) (round 1)

The requestor reports 9,239 tests passed under the whole-suite speed walk with full line coverage of tools. The reviewer assessed the staged code and tests statically.

### Resolved validation set and sources for step 8 changelog-management (exchange 1) (round 1)

`ghog day --full=speed --whole-suite` (project). The checkout uses the built-in speed default and `pw scope day` selects the whole suite.

### Resolver drift and direction for step 8 changelog-management (exchange 1) (round 1)

No drift.

### Repository state around validation for step 8 changelog-management (exchange 1) (round 1)

The request and baseline index trees matched. The comparison flagged the validation plan and index after staging the attributable step 8 review metadata. All other assessed paths and the umbrella digest matched.

### Repair inventory for step 8 changelog-management (exchange 1) (round 1)

Repairs made:

- Polishing-only review metadata. Recorded the step 8 assessment and missing work.

Paths staged:

- docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md

### Commit plan assessment for step 8 changelog-management (exchange 1) (round 1)

Independent checker on receipt returned exit 0, state valid, ready true, with all nine staged paths and no diagnostics. Ordered groups:

1. test(release): add tag alias builders (tests/unit/tools/release_workflow/changelog_history_support.py)
2. feat(release): render missing releases from tags (tools/release_workflow/changelog/first_render.py)
3. test(release): cover the first render from tags (`tests/unit/tools/release_workflow/test_changelog_first_render/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_first_render/test_changelog_first_render_tdd.py`)
4. feat(release): revise a section's commit list (tools/release_workflow/changelog/revision.py)
5. test(release): cover revisions and suggested ranges (`tests/unit/tools/release_workflow/test_changelog_revision/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_revision/test_changelog_revision_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_revision/test_changelog_revision_candidates_tdd.py`)
6. docs(changelog-management): record step 8 validation (docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md)

Refresh the validation group's body after rework because the current step verdict is No.

### Findings and boundaries for step 8 changelog-management (exchange 1) (round 1)

Unresolved findings:

- `revision.py`, `new_baseline`. Removing the final list leaves its preceding blank line intact. `baseline_of` trims that blank line before bounding the recorded offset, so the next revision reinserts before the blank line. Preserve the insertion point across removal and reinsertion.
- `revision.py`, `replace_region`. A valid project fix can strip the fresh list's final line ending. With editorial text after the selected region, direct concatenation merges the last bullet and that text. A later baseline then owns the editorial text. Delimit the list at the suffix boundary and verify the next revision preserves that paragraph.
- `revision.py`, `replace_region`. A heading-only final section can have no terminator in a CRLF file. The LF fallback introduces mixed endings on insertion. Use the actual file ending and verify the assembled file reparses.
- `revision.py`, `locate`. The provenance reader accepts nonnegative offsets and counts. Slicing silently truncates a recorded run extending past EOF. A correct digest of the final list still matches when its recorded count is inflated. Check the range is below the heading and entirely in the section before accepting the digest, and keep suggested ranges valid on refusal.

Boundary-crossing work: None.

### Writer instructions for step 8 changelog-management (exchange 1) (round 1)

Fix each case in the step 8 validation plan. Add round-trip tests for deletion and reinsertion and for replacement before editorial text, a CRLF heading-only insertion test, and invalid recorded-range tests. Refresh the validation plan, group description and validation evidence for the replacement round.

### Decision rationale for step 8 changelog-management (exchange 1) (round 1)

Recommend changes requested. Request identity and staged scope passed. The index matched the request and all planned paths appear in the six groups. Revision completeness and behavioral coverage remain open because of the four findings. No implementation or test repair was made.

### Final reviewer decision for step 8 changelog-management (exchange 1) (round 1)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-8-round-1 -->

## Round 2 by requestor - Step 8

- Recorded: 2026-12-09T10:52:10+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 8
- Outcome: request

### Review identity for step 8 changelog-management (round 2)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 8
Review round: 2

### Code review evidence for step 8 changelog-management (round 2)

request_index_tree: 68ddb7fabc080b35e6264871eb6bcd81b35b22e3
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: test(release): add tag alias builders
group 1 path: tests/unit/tools/release_workflow/changelog_history_support.py
group 2: feat(release): render missing releases from tags
group 2 path: tools/release_workflow/changelog/first_render.py
group 3: test(release): cover the first render from tags
group 3 path: tests/unit/tools/release_workflow/test_changelog_first_render/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_first_render/test_changelog_first_render_tdd.py
group 4: feat(release): revise a section's commit list
group 4 path: tools/release_workflow/changelog/revision.py
group 5: test(release): cover revisions and suggested ranges
group 5 path: tests/unit/tools/release_workflow/test_changelog_revision/__init__.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_revision/test_changelog_revision_tdd.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_revision/test_changelog_revision_candidates_tdd.py
group 6: docs(changelog-management): record step 8 validation
group 6 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/changelog_history_support.py
staged path: tests/unit/tools/release_workflow/test_changelog_first_render/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_first_render/test_changelog_first_render_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_revision/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_revision/test_changelog_revision_candidates_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_revision/test_changelog_revision_tdd.py
staged path: tools/release_workflow/changelog/first_render.py
staged path: tools/release_workflow/changelog/revision.py
```

### Validation scope for step 8 changelog-management (round 2)

Validation scope: the whole suite.

### Requestor assessment for step 8 changelog-management (round 2)

Step 8 is fully implemented: every deliverable the plan lists for it is in the
staged work, the four round 1 findings are repaired with tests, and the
validation plan's Step 8 section reads Yes again with the repairs recorded and
its missing-work list removed.

- Tests: `ghog day --full=speed --whole-suite`, the speed level of the
  command `pw scope day` resolves for this effort, reports 9250 tests
  passing, coverage 100 over `tools`, no duration outlier and no exclusion
  (`exit=0`, `proof=speed`, nothing reused) on the staged tree; the slowest
  call is 0.31 s, outside this step. Before it, `ghog single` on the two new
  folders passed 97 tests, 11 of them added for the repairs. An earlier walk
  stopped at the check gate on the two MD050 transcript lines the writer
  response describes; it ran no test.
- Repairs: `new_baseline` counts the list's offset over every line of the
  revised span, so a removed list keeps its insertion point;
  `replace_region` and `new_baseline` take the file's line ending and end
  an unended fresh list before the lines after it; `locate` checks that the
  recorded run lies below the heading within the section before trusting
  its digest, with suggested ranges inside the section on refusal.
- Plan-named test: `test_notice_dates_are_local_and_labelled` passes the
  fixed `-05:00` zone, as in round 1.
- Completion grep: `rg -n 'sha256' tools/release_workflow/changelog/revision.py`
  shows every digest taken through `provenance.normalized_sha256`, the
  other matches being the baseline's field names.
- Static checks: ruff, pyright strict and radon (grade B or better) are
  clean, as is the walk's `ghog check`; `markdown-check` and cSpell report
  nothing on the changed validation plan, and `markdown-check` passes over
  the repository, transcript included.
- Coverage: every line of `first_render.py` and `revision.py` is covered by
  the step's own test folders, with no pragma.
- Architecture: neither module reads a file, starts a process or writes;
  `revision.py` now imports Step 3's `same_as_generated` and Step 7's
  `SectionBaseline` instead of `baseline_of`, and no adapter, Git port or
  each other.
- Performance: unchanged from round 1; the new run check is constant time
  and the candidate search scans every line of the section, still once per
  recorded list length, O(n x k) as the plan states.
- Feature integrity: no existing production module changes.
- Line counts: `first_render.py` 230 and `revision.py` 370, against advisory
  estimates of 230 and 320, below the 550-line safe line; the revision tests
  are 320 and 224 lines.

### Implementation report for step 8 changelog-management (round 2)

Step 8 adds the first render of missing history (`first_render.py`) and the
explicit revision of a released section's commit list (`revision.py`). Both
modules read no file, start no process and write nothing; they take the
release history, parsed sections, provenance baselines and bytes. No command
reaches either module yet: Steps 10, 11 and 13 wire them in.

- `tools/release_workflow/changelog/first_render.py` (new):
  - `missing_releases(history, sections)` keeps each eligible release HEAD
    reaches that no source file holds as a released section, newest first.
    `render_requests(history, releases)` gives one Step 6 `RenderRequest`
    per release over its selector range, the baseline release's commit and
    the target's commit as peeled ids, `None` for the oldest release.
  - `release_metadata(entry, *, local_zone=None)` returns
    `ReleaseMetadata(title, date, notes, notices, source)`. The date is the
    calendar day, in its own recorded offset, of the annotated alias with
    the oldest tagger instant, the naming alias on a tie (design Q27). The
    title is the whole first line of the naming alias's message when that
    alias is annotated, otherwise of the annotated alias (design Q32); the
    notes are that message below its first line. `source` is
    `tag <name>`, so `compose(..., notes_source=metadata.source)` numbers
    the notes as lines of that tag's message. `ReleaseMetadata.heading`
    goes through Step 6's `released_heading`, always with `v`.
  - `trim_terminal_metadata(body)` removes a `Release tooling:` trailer that
    is the last nonempty line, or the last but one before a final `[valid]`
    line, with that line and the lines after it (design Q14). Lines are read
    with `str.splitlines`, as the tag classifier reads annotations, and the
    trailer test is the classifier's: the prefix and a nonempty value.
  - Alias notices: a lightweight alias beside an annotated one gives a
    notice that the release mixes the annotated tag with the lightweight
    one, which has no date or message, and that its date, title and notes
    come from the annotated tag. Two annotated aliases with equal message and tagger date,
    two refs to one tag object included, give none. Otherwise the notice
    names both and says where the date and where the title and notes come
    from; it shows dates only when the two instants differ, each formatted
    `%Y-%m-%d %H:%M:%S %:z` after `astimezone(local_zone)`, so `None` uses
    the running computer's zone with the offset in effect at that instant
    (plan decision Q11). Equal instants say `tagged at the same instant`;
    an annotated alias whose tagger date Git reports empty gives no date.
  - Stops, status 2: every alias lightweight, or no annotated alias with a
    tagger date, each naming the tags and the way out.
- `tools/release_workflow/changelog/revision.py` (new):
  - `CommitListRegion(path, start, end)`: lines of the file holding the
    section, start included, end excluded.
  - `locate(section, baseline, fresh, *, lines=None)`: the author's region
    when `lines` is given, checked to lie below the heading within the
    section; otherwise, while `normalized_sha256(section.span)` equals the
    baseline's section digest, the recorded run starts at 1 or later and
    ends within the section's lines, and its digest equals the list digest,
    the recorded run. Any other case raises `RevisionNeedsRegionError` (a
    `ChangelogError`, status 2) with `RegionCandidate` values (region,
    reason, differences): for a changed section, a recorded run outside an
    unchanged section or a stale list digest, the recorded position brought
    below the heading within the section, then each run of the recorded
    length matching the list digest over every line of the section, merged
    by range; a recorded empty list is not searched for. For a section
    without a baseline, the run from the first
    level-three heading outside fenced blocks whose text a group heading of
    the fresh list also has, to the end of the content. The message names
    the file and heading line, the reason, the option, and each range with
    its line differences, and shows no digest.
  - `parse_lines_option(text)`: `([1-9][0-9]{0,8}):([1-9][0-9]{0,8})` with
    the start not after the end, else status 2 with the expected form.
  - `fresh_list(composed)` cuts the commit list of a section composed from
    the fresh rendering;
    `replace_region(section, region, fresh, *, ending)` keeps every other
    byte, ends a last unterminated line before an insertion in the file's
    line ending, and ends an unended fresh list before the lines after it,
    or whenever the section ends with a line ending;
    `line_differences(old, new, *, first)` trims the common first and last
    lines and numbers the rest as lines of the file.
  - `new_baseline(section, region, fresh, span, *, ending)` refuses a span
    that is not the revised section as assembled (`same_as_generated`), then
    records the span's digest, the region's offset and the fresh line count,
    both counted over every line of the span, trailing blank lines included,
    and the digest of those lines, every digest through
    `normalized_sha256`.
  - `check_no_repartition(current, planned, version)` refuses with status 2
    when Step 7's `is_repartition` is true (design Q16).
- `tests/unit/tools/release_workflow/changelog_history_support.py`: adds
  `annotated`, `lightweight`, `message` and `release_entry`.
- New tests: `test_changelog_first_render/test_changelog_first_render_tdd.py`
  (the plan-named `test_notice_dates_are_local_and_labelled` included),
  `test_changelog_revision/test_changelog_revision_tdd.py` and
  `test_changelog_revision/test_changelog_revision_candidates_tdd.py`.
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: Step 8
  reads Yes, with the differences from the plan's sketch and their reasons.

Differences from the plan's sketch, each recorded in the validation plan:
`trim_terminal_metadata` works on text, since the annotation and the notes
`compose` takes are text; `ReleaseMetadata` adds `source`; `locate` takes the
author's region as a keyword; the exception is `RevisionNeedsRegionError`
because ruff's N818 asks for the `Error` suffix and no module of the project
suppresses it; `replace_region` and `new_baseline` take the file's line
ending; `new_baseline` counts over every line of the span rather than
through `baseline_of`; `render_requests`, `fresh_list` and
`check_no_repartition` name the helpers the plan's tests imply.

Writer notes: `.reviews/a.changelog-management.step8.journal.md` and
`.reviews/a.changelog-management.step8.handoff.md`.

### Change summary for step 8 changelog-management (round 2)

Staged paths (9), grouped in the root `a.commit` from least to most
dependent:

1. `test(release): add tag alias builders`:
   `tests/unit/tools/release_workflow/changelog_history_support.py`
2. `feat(release): render missing releases from tags`:
   `tools/release_workflow/changelog/first_render.py`
3. `test(release): cover the first render from tags`:
   `tests/unit/tools/release_workflow/test_changelog_first_render/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_first_render/test_changelog_first_render_tdd.py`
4. `feat(release): revise a section's commit list`:
   `tools/release_workflow/changelog/revision.py`
5. `test(release): cover revisions and suggested ranges`:
   `tests/unit/tools/release_workflow/test_changelog_revision/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_revision/test_changelog_revision_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_revision/test_changelog_revision_candidates_tdd.py`
6. `docs(changelog-management): record step 8 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Group 1 imports only existing modules; group 2 imports Step 6's `compose`
and `render` and Step 3's `headings` and `text`; group 3 imports group 1,
group 2, and Step 3, 6 and 7 modules; group 4 imports Step 6's `compose`,
Step 7's `placement` and `provenance`, and Step 3's `text`; group 5 imports
group 4 and Step 3, 6 and 7 modules, but neither group 1 nor group 2. Every
commit imports cleanly. Every staged path is LF in the index.
`commit-plan-check.bat --format json` reports the plan ready (exit 0).

### Writer response for step 8 changelog-management (round 2)

Writer response:

All four round 1 findings are accepted and repaired in `revision.py`, each
with tests in both line endings where the case has a line ending to choose:

- Insertion point of a removed list: `new_baseline` no longer goes through
  Step 7's `baseline_of`, which counts the offset over the lines before the
  separator. It records the offset and line count over every line of the
  revised span, trailing blank lines included, after checking the span is
  the revised section. `test_a_removed_list_goes_back_where_it_was` removes
  the list after its blank line, as the last section and before another
  section, records the result, renders the list again through that
  baseline, and gets the original bytes back; the recorded offset is 4 with
  0 lines.
- A fresh list left without a final line ending: `replace_region` ends it in
  the file's line ending before any line after the region, or whenever the
  section itself ends with a line ending, and leaves it unended only when it
  becomes the end of a section that had no final line ending.
  `test_a_list_left_unended_by_a_rule_stays_off_the_paragraph_after_it`
  composes the fresh list with a real project rule that removes the
  section's final line ending, replaces the list before an editorial
  paragraph, records the baseline, locates the list again without the
  paragraph, and revises it again with the paragraph kept.
- Line ending after a heading alone: `replace_region` and `new_baseline` now
  take the file's line ending as a keyword, `ending`, used wherever the
  revision ends a line; the section alone cannot tell it when its only line
  has none. `test_an_insertion_after_a_heading_alone_keeps_the_file_line_ending`
  inserts after an unended heading in LF and CRLF files and parses the whole
  file again.
- Recorded run outside the section: `locate` checks that the recorded run
  starts below the heading and ends within the section's lines before it
  compares the list digest; otherwise it refuses with status 2 and a new
  reason, the recorded position not lying below the heading within the
  section. Suggested ranges are brought within the section, below the
  heading, for every refusal. `test_a_recorded_run_outside_the_section_is_refused_with_ranges_inside_it`
  covers a count stretched past the last list, an empty list past the end
  and an offset on the heading, each with the digest a cut-short slice would
  match.

One note on the transcript: the round 1 answer's commit plan assessment
listed the test paths without code spans, so the two `__init__.py` paths read
as strong emphasis and `markdown-check` reported MD050 at those two
transcript lines, which stopped the walk's check gate. With the human's
authorization, those two lines now hold their paths in code spans, and no
other byte of the transcript changed. Please keep file paths inside code
spans in later answers.

### Reviewer focus for step 8 changelog-management (round 2)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-8-round-2 -->

## Round 2 by reviewer - Step 8

- Recorded: 2026-12-09T10:55:08+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 8
- Outcome: answer

### Assessed index identity for step 8 changelog-management (exchange 1) (round 2)

Baseline index tree: 68ddb7fabc080b35e6264871eb6bcd81b35b22e3

Assessed index tree: 68ddb7fabc080b35e6264871eb6bcd81b35b22e3

### Implementation check for step 8 changelog-management (exchange 1) (round 2)

Result:

Yes. Step 8 has been fully implemented.

The first render resolves missing releases and tag metadata as specified. The revised list operations preserve the insertion point across removal and reinsertion in LF and CRLF, including when another section follows. The tests exercise an unterminated fresh list produced by a project rule, a second revision beside editorial text, and insertion after an unterminated heading. The range checks reject all three invalid stored positions before accepting their slice digests. These changes close the four findings from round 1.

Validation plan effects:

The staged step 8 assessment already records the repairs, the eleven regression cases, the Yes verdict and the removal of the earlier missing-work list. The reviewer made no edits this round.

### Pre-repair mandatory checks and coverage for step 8 changelog-management (exchange 1) (round 2)

The requestor reports a fresh whole-suite speed walk on the staged tree with 9,250 tests passing, 100% measured line coverage of `tools` and no duration exclusions. The two step-specific folders passed 97 cases. The reviewer checked the assertions and the production control flow statically.

### Resolved validation set and sources for step 8 changelog-management (exchange 1) (round 2)

`ghog day --full=speed --whole-suite` (project). The built-in speed default and the whole-suite selector from `pw scope day` agree with the request.

### Resolver drift and direction for step 8 changelog-management (exchange 1) (round 2)

No drift.

### Repository state around validation for step 8 changelog-management (exchange 1) (round 2)

The request tree, baseline and assessed tree all match. The validation-state comparison passed with zero changed paths, and the umbrella digest matched.

### Repair inventory for step 8 changelog-management (exchange 1) (round 2)

Repairs made: None.

Paths staged: None.

### Commit plan assessment for step 8 changelog-management (exchange 1) (round 2)

The independent checker returned exit 0, state `valid`, ready `true`, and zero diagnostics. The nine staged paths have one group each. The order follows the dependencies in the code and tests.

1. `test(release): add tag alias builders` covers `tests/unit/tools/release_workflow/changelog_history_support.py`.
2. `feat(release): render missing releases from tags` covers `tools/release_workflow/changelog/first_render.py`.
3. `test(release): cover the first render from tags` covers `tests/unit/tools/release_workflow/test_changelog_first_render/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_first_render/test_changelog_first_render_tdd.py`.
4. `feat(release): revise a section's commit list` covers `tools/release_workflow/changelog/revision.py`.
5. `test(release): cover revisions and suggested ranges` covers `tests/unit/tools/release_workflow/test_changelog_revision/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_revision/test_changelog_revision_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_revision/test_changelog_revision_candidates_tdd.py`.
6. `docs(changelog-management): record step 8 validation` covers `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`.

### Findings and boundaries for step 8 changelog-management (exchange 1) (round 2)

Unresolved findings: None.

Boundary-crossing work: None.

### Writer instructions for step 8 changelog-management (exchange 1) (round 2)

The staged step is ready for the human commit decision.

### Decision rationale for step 8 changelog-management (exchange 1) (round 2)

Recommend commit-ready. The document, step and round match the request. The implementation and tests address the plan and all four carried findings. The requestor provided green validation evidence, the staged changes match the planned scope, and the commit plan passed its independent check.

### Final reviewer decision for step 8 changelog-management (exchange 1) (round 2)

Decision: commit-ready (advisory). The evidence floor is complete, but this recommendation does not authorize a commit; authority remains at the durable human gate.

<!-- review-entry-id: answer-step-8-round-2 -->

## Round 2 by human - Step 8 - human-confirmation

- Recorded: 2026-12-09T11:33:40+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 8
- Outcome: human-confirmation

Human choice: Commit
Outcome: continue-owning-workflow

<!-- review-entry-id: human-confirmation-round-2 -->

## Round 1 by requestor - Step 9

- Recorded: 2026-12-09T13:28:42+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Implementation step: 9
- Outcome: request

### Review identity for step 9 changelog-management (round 1)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 9
Review round: 1

### Code review evidence for step 9 changelog-management (round 1)

request_index_tree: 8a28830c2bc90c9b5779c0a40d4ca11a1bf3b789
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): name every malformed curated heading
group 1 path: tools/release_workflow/changelog/document.py
group 1 path: tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_tdd.py
group 2: feat(release): validate a curated changelog
group 2 path: tools/release_workflow/changelog/curated.py
group 2 path: tools/release_workflow/changelog/__init__.py
group 3: test(release): cover curated checks, links, lookup
group 3 path: tests/unit/tools/release_workflow/changelog_support.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_curated/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_links_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_links_pbt.py
group 4: docs(changelog-management): record step 9 validation
group 4 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/changelog_support.py
staged path: tests/unit/tools/release_workflow/test_changelog_curated/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_links_pbt.py
staged path: tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_links_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_tdd.py
staged path: tools/release_workflow/changelog/__init__.py
staged path: tools/release_workflow/changelog/curated.py
staged path: tools/release_workflow/changelog/document.py
```

### Validation scope for step 9 changelog-management (round 1)

Validation scope: the whole suite.

### Requestor assessment for step 9 changelog-management (round 1)

Step 9 is fully implemented: every deliverable the plan lists for it is in the
staged work, and the validation plan's Step 9 section records it with its
evidence and the differences from the plan's sketch.

- Tests: `ghog day --full=speed --whole-suite`, the speed level of the
  command `pw scope day` resolves for this effort, reports 9361 tests
  passing, coverage 100 over `tools`, no duration outlier and no exclusion
  (`exit=0`, `proof=speed`, check and affected reused from the walk just
  before) on the staged tree. Before it, `ghog single` on
  `test_changelog_curated` and `test_changelog_document` passed 185 tests,
  and `ghog day --whole-suite`, the command `pw scope day` prints, reported
  `exit=0` with check and the affected tests green.
- Plan-named tests: a fenced `## 0.0.25` beside the real one;
  `## [0.0.25 notes` named and satisfying no release check; an empty `## Unreleased`
  kept and not counted; the `0.0.25-SNAPSHOT` target without its section as
  a status 0 notice; duplicates and misplaced sections with their expected
  file; newest-first order; every failure in the design's order; release
  validation requiring the release section from a snapshot `version.txt`;
  an archive linked only inside inline code, only by an unused definition,
  and by `[archive][old]` with its definition; absolute URL, `/`, backslash
  and `C:` destinations refused; a fragment and `%20` resolved; a file kept
  at an empty declared range checked both ways; the CRLF lookup printed with
  LF, every other byte kept; a missing section naming the files searched;
  and the isolation test, which records every open and finds the sentinel
  `changelog-header.md`, rules files and `cliff.toml` never opened and no
  file or folder created.
- Completion grep: `rg -n 'import' tools/release_workflow/changelog/curated.py`
  shows no import of `render`, `rules`, `legacy_rules`, `cliff_config` or a
  git-cliff module, and none comes through `placement`, `classification` or
  `document`.
- Static checks: ruff, pyright strict and radon (grade B or better) are
  clean on the changed modules and tests; `markdownlint-cli2` and cSpell
  report nothing on the changed validation plan.
- Coverage: pytest-cov on the two test folders measures 100% of the lines
  and branches of `curated.py` and `document.py`, with no pragma.
- Architecture: `validate`, `working_links`, `resolve` and `lookup` take
  values and return values or raise; only `read_files` and `read_inputs`
  read, through `FileView` and the Git context passed in, and nothing
  writes. `curated.py` imports no adapter, renderer, rules or git-cliff
  module.
- Performance: each file is read and parsed once; the link scan tokenizes
  each block once, pairs code spans with one pointer per backtick run
  length, pushes and pops each bracket once and skips forward over the
  tokens a link consumes; possessive patterns and the 999-character label
  bound keep it linear, and 5000 nested brackets stay linear in a test.
  Placement is O(S x A), as in Step 7.
- Feature integrity: `parse_curated_file` keeps its behavior; the test
  support only gains builders; no command reaches `curated.py` before Steps
  11 and 13.
- Line counts: `curated.py` 549, above its advisory estimate of 420 for the
  link parser and the helpers that keep every function at radon B or better,
  and below the 550 split point; the test files are 341, 213 and 45 lines.

### Implementation report for step 9 changelog-management (round 1)

Step 9 adds curated validation, its archive links and the read-only lookup
(`curated.py`), with a lenient curated reader in `document.py`. Validation and
lookup read no file and start no process; only the two reading functions read,
and nothing writes. No command reaches the module yet: Step 11's release entry
point and Step 13's commands wire it in.

- `tools/release_workflow/changelog/curated.py` (new):
  - `read_inputs(root, settings, git)` returns
    `CuratedInputs(files, token, history, reservations)`: `version.txt`
    through version-sources' `read_document`, the changelog files through
    `read_files`, then `tags.release_history` and `tags.version_reservation`
    for the version.txt version. `read_files(root, settings, view)` returns
    `CuratedFiles(settings, contents)`: the root and each declared archive
    that exists, read through one `FileView`, and nothing else.
  - `validate(inputs, *, release_version=None)` parses each file once with
    `document.read_curated_file` and builds one block per failed check, in
    the design's order: the headings outside the four forms, each with file,
    line and the forms; the versions named in several sections, each with
    every place and its expected file or gap; Step 4's `check_agreement` in
    curated mode, the classified target exempt from the missing-tag
    direction; sections outside their destination or in a gap, through Step
    7's `placement.destination`; a version section after an older one in its
    file; the missing links; then Step 4's `classify` and `refusal` for the
    version.txt version, a reserved or ambiguous version failing. The blocks
    are joined into one status 2 `ChangelogError`. A missing root or a fenced
    block left open stops after the first check, still naming every refused
    heading, since the other checks need every section. At release,
    `release_version` replaces the classification and is the version
    `check_agreement` requires (`at_release=True`), even from a snapshot.
    Success returns `CuratedReport(checked, notices)`, the notice being Step
    4's `notice`: a release below HEAD, or the target's section still to
    write.
  - `working_links(path, content)` returns `Link(line, destination)` values
    in file order. Lines outside fenced blocks are grouped into paragraphs
    ending at blank lines, one-line definitions, fences and ATX headings; the
    first definition of a label wins, labels compared with whitespace
    collapsed and case folded. Each paragraph is tokenized once (escapes,
    backtick runs, `[`, `![`, `]`); backtick runs pair into code spans by
    length; a closing bracket tries an inline link, then a full or collapsed
    reference, then a shortcut, and a link found clears the brackets still
    open, so a link's text holds no link. Images and undefined labels render
    no link. Labels over 999 characters match nothing and are never copied.
  - `resolve(path, destination)` refuses a scheme (an absolute URL or a
    drive), a leading `/` or a backslash, removes the `#` fragment,
    percent-decodes and normalizes the rest from the linking file's folder.
  - Links required: the root to each declared archive that exists or whose
    range holds a release or a version section, and each existing archive
    back to the root; each missing link is named with one to add, the link
    back written relative to the archive's folder.
  - `lookup(files, version)` searches the root, then the version's
    destination archive (the root alone for a version in a gap), and returns
    the first matching section with CRLF replaced by LF; a missing section
    raises status 2 naming the files searched and each absent one.
- `tools/release_workflow/changelog/document.py`:
  `read_curated_file(path, content)` parses as `parse_curated_file` does, reads each refused heading
  as a boundary naming no version, and returns the parsed file with every
  refusal; a fenced block left open still raises. Both readers share the new
  `_first_ending`.
- `tools/release_workflow/changelog/__init__.py`: the package docstring
  lists the modules of Steps 7 to 9 (CRLF kept, as in the index).
- `tests/unit/tools/release_workflow/changelog_support.py`: adds
  `curated_settings`, `write_project`, `CuratedProject` and `curated_inputs`,
  which writes a project into the Git sandbox with its tags and reads it
  through `read_inputs`.
- New tests: `test_changelog_curated/test_changelog_curated_tdd.py` (the
  checks, release validation, lookup and isolation),
  `test_changelog_curated/test_changelog_curated_links_tdd.py` (links,
  destinations, the archive links) and
  `test_changelog_curated/test_changelog_curated_links_pbt.py` (two
  properties of the link scan); `test_changelog_document_tdd.py` gains two
  tests of `read_curated_file`.
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: Step 9
  reads Yes, with the differences from the plan's sketch and their reasons.

Differences from the plan's sketch, each recorded in the validation plan:
`lookup` takes `CuratedFiles` rather than the inputs, so a lookup reads no
Git; the inputs come from `read_inputs` and the files from `read_files`;
`resolve` is public beside `working_links`; `document.read_curated_file` is
added; duplicates are reported once, in the first check's place, with the
expected file the design's third check asks for; a missing root or an open
fence stops after the first check; and a property-based test file is added.

Writer notes: `.reviews/a.changelog-management.step9.journal.md` and
`.reviews/a.changelog-management.step9.handoff.md`.

### Change summary for step 9 changelog-management (round 1)

Staged paths (10), grouped in the root `a.commit` from least to most
dependent:

1. `feat(release): name every malformed curated heading`:
   `tools/release_workflow/changelog/document.py`,
   `tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_tdd.py`
2. `feat(release): validate a curated changelog`:
   `tools/release_workflow/changelog/curated.py`,
   `tools/release_workflow/changelog/__init__.py`
3. `test(release): cover curated checks, links, lookup`:
   `tests/unit/tools/release_workflow/changelog_support.py`,
   `tests/unit/tools/release_workflow/test_changelog_curated/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_links_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_links_pbt.py`
4. `docs(changelog-management): record step 9 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Group 1 imports only existing modules, its test included; group 2 imports
group 1's `read_curated_file` and existing Step 1, 3, 4 and 7 modules, the
shared `tags` selector and version-sources; group 3 imports group 2's
`curated` and existing test support. Every commit imports cleanly. Every
staged path is LF in the index except the package `__init__.py`, which was
CRLF before this step and stays so. `commit-plan-check.bat --format json`
reports the plan ready (exit 0).

### Writer response for step 9 changelog-management (round 1)

Writer response:

First round of this exchange: no earlier feedback to accept or dispute.

### Reviewer focus for step 9 changelog-management (round 1)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-9-round-1 -->

## Round 1 by reviewer - Step 9

- Recorded: 2026-12-09T13:36:29+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 9
- Outcome: answer

### Assessed index identity for step 9 changelog-management (exchange 1) (round 1)

Baseline index tree: 8a28830c2bc90c9b5779c0a40d4ca11a1bf3b789

Assessed index tree: 50be83d9b469f849aeb0464afdb7b6b3fe0860de

### Implementation check for step 9 changelog-management (exchange 1) (round 1)

Result:

No. Step 9 has NOT been fully implemented.

The staged code preserves section bytes through lookup and reads the intended inputs. The validation and link findings below affect whether a user sees all failures and whether a reader can reach the archive.

Validation plan effects:

The reviewer staged only the Step 9 verdict, assessment summary and missing-work entries in `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`.

### Pre-repair mandatory checks and coverage for step 9 changelog-management (exchange 1) (round 1)

The writer reports 185 focused tests and a whole-suite speed run with 9,361 passing tests and full measured line coverage of `tools`. The reviewer assessed the staged tests statically. Existing cases miss the combinations listed below.

### Resolved validation set and sources for step 9 changelog-management (exchange 1) (round 1)

`ghog day --full=speed --whole-suite` (project). The built-in speed command takes the whole-suite selector returned by `pw scope day`.

### Resolver drift and direction for step 9 changelog-management (exchange 1) (round 1)

No drift.

### Repository state around validation for step 9 changelog-management (exchange 1) (round 1)

The request tree matched `8a28830c2bc90c9b5779c0a40d4ca11a1bf3b789`. The assessed tree is `50be83d9b469f849aeb0464afdb7b6b3fe0860de`. The validation-state comparison flagged the validation plan and index. The attributed patch and tree comparison account for both through the Step 9 metadata edit alone. The umbrella digest matched.

### Repair inventory for step 9 changelog-management (exchange 1) (round 1)

Repairs made:

- Polishing-only review metadata. Recorded the Step 9 verdict and four missing-work entries.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

### Commit plan assessment for step 9 changelog-management (exchange 1) (round 1)

Independent `commit-plan-check.bat --format json` returned exit 0, `valid`, `ready: true`, with ten paths and no diagnostics. The ordered subjects are `feat(release): name every malformed curated heading`, `feat(release): validate a curated changelog`, `test(release): cover curated checks, links, lookup`, `docs(changelog-management): record step 9 validation`. The file membership and dependency order fit the staged work.

### Findings and boundaries for step 9 changelog-management (exchange 1) (round 1)

Unresolved findings:

- Keep all independently knowable failures when a file is unreadable. In `curated.py`, `validate` exits at `if stopping` before checking even the classification of `version.txt` or the order of a readable root. `FenceTracker` also raises before `read_curated_file` can report malformed headings above the opening fence. Cover a malformed heading followed by an open fence in one archive, a readable root with reversed versions, and a reserved target in one run. Report each in design order and suppress conclusions that require the hidden sections.
- Respect Markdown block boundaries in `working_links`. A four-space-indented link after a blank line and a link inside an HTML comment currently satisfy the archive check. `_place` also takes a definition-looking line in a continuing prose paragraph or multiline code span as a global definition. Cover each as the only purported route to the archive and require the missing-link diagnostic. Cover two separate list items with unmatched backticks so the scanner keeps a real link in the first item.
- Respect rendered inline content in `working_links`. The inner link in `![[old](docs/a.md)](cover.png)` contributes only image alternative text, but `_bracket` emits it immediately and clears the image opener. Cover this case and a linked image whose outer link genuinely reaches the archive.
- Decode Markdown character references in inline and reference destinations before URI fragment handling. For example, `[older](docs/a&#46;md)` renders a link to `docs/a.md`, but `resolve` discards everything from the `#` in the entity. Cover both forms with a declared archive filename and a real trailing fragment.

Boundary-crossing work: None.

### Writer instructions for step 9 changelog-management (exchange 1) (round 1)

Address the four missing-work entries under Step 9, add the regression cases to the curated tests, and rerun the focused checks and resolved whole-suite validation. Update the validation plan and the affected commit descriptions with the results.

### Decision rationale for step 9 changelog-management (exchange 1) (round 1)

Exact identity, staged attribution and the mechanical commit plan passed. The writer supplied green validation evidence. Completeness, behavioral test coverage and the unresolved-findings check fail for the cases above.

### Final reviewer decision for step 9 changelog-management (exchange 1) (round 1)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-9-round-1 -->

## Round 2 by requestor - Step 9

- Recorded: 2026-12-09T14:11:28+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 9
- Outcome: request

### Review identity for step 9 changelog-management (round 2)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 9
Review round: 2

### Code review evidence for step 9 changelog-management (round 2)

request_index_tree: fbfff1fd73c3ed472efc54d60cf353c19c749481
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): read curated headings above a fence
group 1 path: tools/release_workflow/changelog/text.py
group 1 path: tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_tdd.py
group 1 path: tools/release_workflow/changelog/document.py
group 1 path: tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_tdd.py
group 2: feat(release): validate a curated changelog
group 2 path: tools/release_workflow/changelog/curated.py
group 2 path: tools/release_workflow/changelog/curated_links.py
group 2 path: tools/release_workflow/changelog/__init__.py
group 3: test(release): cover curated checks, links, lookup
group 3 path: tests/unit/tools/release_workflow/changelog_support.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_curated/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_links_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_links_pbt.py
group 4: docs(changelog-management): record step 9 validation
group 4 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/changelog_support.py
staged path: tests/unit/tools/release_workflow/test_changelog_curated/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_links_pbt.py
staged path: tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_links_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_tdd.py
staged path: tools/release_workflow/changelog/__init__.py
staged path: tools/release_workflow/changelog/curated.py
staged path: tools/release_workflow/changelog/curated_links.py
staged path: tools/release_workflow/changelog/document.py
staged path: tools/release_workflow/changelog/text.py
```

### Validation scope for step 9 changelog-management (round 2)

Validation scope: the whole suite.

### Requestor assessment for step 9 changelog-management (round 2)

Step 9 is fully implemented: every deliverable the plan lists for it is in the
staged work, the four round 1 findings are repaired with their regression
cases, and the validation plan's Step 9 section reads Yes again with the
repairs and their evidence.

- Tests: `ghog day --full=speed --whole-suite`, the speed level of the
  command `pw scope day` resolves for this effort, reports 9473 tests
  passing, coverage 100 over `tools`, no duration outlier and no exclusion
  (`exit=0`, `proof=speed`, check and affected reused from the walk just
  before) on the staged tree. The walk just before had check and the 703
  affected tests green, and its full stage stopped on one CPU overrun in an
  untouched test, `test_release_history_tdd.py`, at 0.14 s against its 0.10 s
  ceiling. Run alone with `ghog single --full=speed --whole-suite`, as ghog
  advised, that test passed, and the rerun walk above passed whole. Before
  that, `ghog single` on `test_changelog_curated`, `test_changelog_document`
  and `test_changelog_text` passed 337 tests.
- Round 1 regression cases: a refused heading above an archive's open
  fence, a reversed readable root and a reserved target reported in one
  failure in design order; a missing root with the classification still run;
  a root cut short by a fence, only the archive's link back checked; the
  lookup failing on an open fence; an indented link after a blank line, a
  comment block, an inline comment, an HTML block, a definition continuing a
  paragraph and one inside a multiline code span, each as the only route,
  each failing the archive check; two list items with unmatched backticks
  keeping the first item's link; `![[old](docs/a.md)](cover.png)` failing
  and a linked image passing; `&#46;` inline and `&#x2E;` in a definition,
  each with a real trailing fragment, reaching the archive.
- Plan-named tests, kept from round 1: a fenced `## 0.0.25` beside the real
  one; `## [0.0.25 notes` named and satisfying no release check; an empty
  `## Unreleased` kept and not counted; the target without its section as a
  status 0 notice; duplicates and misplaced sections with their expected
  file; newest-first order; every failure in the design's order; release
  validation from a snapshot `version.txt`; links inside inline code, by an
  unused definition and by `[archive][old]`; absolute destinations refused;
  the CRLF lookup with LF; a missing section naming the files searched; and
  the isolation test.
- Completion grep:
  `rg -n 'import' tools/release_workflow/changelog/curated.py tools/release_workflow/changelog/curated_links.py`
  shows no import of `render`, `rules`, `legacy_rules`, `cliff_config` or a
  git-cliff module, and none comes through `placement`, `classification`,
  `document` or `text`.
- Static checks: ruff, pyright strict and radon (grade B or better) are
  clean on the changed modules and tests; `markdownlint-cli2` and cSpell
  report nothing on the changed validation plan.
- Coverage: pytest-cov on the three test folders measures 100% of the lines
  and branches of `curated.py`, `curated_links.py`, `document.py` and
  `text.py`, with no pragma.
- Architecture: `validate`, `working_links`, `resolve`, `lookup`,
  `read_curated_file` and `unclosed_fence` take values and return values or
  raise; only `read_files` and `read_inputs` read, through `FileView` and the
  Git context passed in, and nothing writes. `curated_links.py` imports Step
  3's `text` and the standard library alone.
- Performance: each file is read and parsed once, up to an open fence; each
  line is classified once against a container stack at most 32 items deep;
  each paragraph is tokenized once, code spans and comments pair through
  forward pointers, each bracket is pushed and popped once, and the links in
  image descriptions are handed down as nested lists and flattened once
  without recursion. 5000 nested brackets and 40 nested list markers stay
  linear in tests. Placement is O(S x A), as in Step 7.
- Feature integrity: `parse_curated_file` and `FenceTracker` keep their
  behavior and tests; no command reaches the curated modules before Steps 11
  and 13.
- Line counts: `curated.py` 350 and `curated_links.py` 520, both below 550,
  the split done as the plan's guidance asks; `document.py` 444, `text.py`
  205; the test files 374, 308, 46, 284 and 204 lines.

### Implementation report for step 9 changelog-management (round 2)

Step 9 adds curated validation and the read-only lookup (`curated.py`), the
links a curated file renders (`curated_links.py`), a lenient curated reader
in `document.py` that reads up to an open fence, and the open fence given
without raising in `text.py`. Validation and lookup read no file and start
no process; only the two reading functions read, and nothing writes. No
command reaches the modules yet: Step 11's release entry point and Step 13's
commands wire them in.

- `tools/release_workflow/changelog/curated.py` (new, 350 lines):
  - `read_inputs(root, settings, git)` returns
    `CuratedInputs(files, token, history, reservations)`: `version.txt`
    through version-sources' `read_document`, the changelog files through
    `read_files`, then `tags.release_history` and `tags.version_reservation`
    for the version.txt version. `read_files(root, settings, view)` returns
    `CuratedFiles(settings, contents)`: the root and each declared archive
    that exists, read through one `FileView`, and nothing else.
  - `validate(inputs, *, release_version=None)` reads each file once with
    `document.read_curated_file` into a private `_Read` (parsed files,
    refused headings, what stops a full reading, the files cut short) and
    builds one block per failed check, in the design's order: a missing root
    and each fenced block left open, under the lead "the curated changelog
    cannot be read whole, so the history check did not run and the other
    checks cover only the lines read"; the headings outside the four forms;
    the versions named in several sections; Step 4's `check_agreement` in
    curated mode, run only when every file was read whole; sections outside
    their destination or in a gap; a version section after an older one in
    its file; the missing links, none required from a file missing or cut
    short; then Step 4's `classify` and `refusal` for the version.txt
    version. The blocks are joined into one status 2 `ChangelogError`. At
    release, `release_version` replaces the classification and is the
    version `check_agreement` requires, even from a snapshot. Success
    returns `CuratedReport(checked, notices)`.
  - Links required: the root to each declared archive that exists or whose
    range holds a release or a version section, and each existing archive
    back to the root, through `curated_links`; `_reached` gives no targets
    for a file missing or cut short, so that direction is not checked.
  - `lookup(files, version)` searches the root, then the version's
    destination archive, and returns the first matching section with CRLF
    replaced by LF; a missing section raises status 2 naming the files
    searched, and an open fence in a file searched raises its failure.
- `tools/release_workflow/changelog/curated_links.py` (new, 520 lines),
  split from `curated.py` as the plan's split guidance asks:
  - `working_links(path, content)` returns `Link(line, destination)` values
    in file order. `_Blocks` reads each line once: block quotes and lazy
    paragraph lines; list items, the column their content starts at and
    which ones interrupt a paragraph, at most 32 deep; fenced blocks inside
    their container; the seven kinds of HTML block; ATX and setext headings;
    thematic breaks; indented code; one-line definitions, which never
    interrupt a paragraph, the first definition of a label winning. `_Inline`
    then reads each paragraph or heading once: escapes, code spans paired by
    backtick run length, HTML comments, then brackets. A link closed inside
    an image description goes to that image's pending list, dropped when the
    image forms and handed down when it never closes; `_flat` flattens the
    nested lists without recursion. Destinations decode backslash escapes
    and character references in one pass (`html5` names, decimal and
    hexadecimal, U+FFFD for an invalid code point).
  - `resolve(path, destination)` refuses a scheme, a leading `/` or a
    backslash, removes the `#` fragment, percent-decodes and normalizes the
    rest from the linking file's folder.
- `tools/release_workflow/changelog/document.py`:
  `CuratedRead(parsed, refused, unclosed)` and
  `read_curated_file(path, content)`, which parses the lines above an open
  fence as the whole file and returns the fence's failure beside them. Both
  readers share `_first_ending`.
- `tools/release_workflow/changelog/text.py`: `unclosed_fence(path, lines)`
  gives the 0-based line of a fence still open at the end and the failure
  `FenceTracker` raises, or `None`; `FenceTracker` shares the scan through
  `_follow` and `_never_closes` and keeps its behavior.
- `tools/release_workflow/changelog/__init__.py`: the package docstring
  lists the modules of Steps 7 to 9, `curated_links` included (CRLF kept).
- `tests/unit/tools/release_workflow/changelog_support.py`: adds
  `curated_settings`, `write_project`, `CuratedProject` and `curated_inputs`.
- Tests: `test_changelog_curated_tdd.py` (the checks, partial reading,
  release validation, lookup and isolation),
  `test_changelog_curated_links_tdd.py` (24 link cases, 44 block cases, 7
  character references, destinations, 22 archive-link cases),
  `test_changelog_curated_links_pbt.py` (two properties over a wider
  alphabet); `test_changelog_document_tdd.py` and
  `test_changelog_text_tdd.py` cover the reading above an open fence.
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: Step 9
  reads Yes again, with the repairs, the split and the evidence.

Differences from the plan's sketch, each recorded in the validation plan:
`lookup` takes `CuratedFiles` rather than the inputs, so a lookup reads no
Git; the inputs come from `read_inputs` and the files from `read_files`; the
link parser and resolver sit in `curated_links.py`, the plan's own split;
`document.read_curated_file`, `document.CuratedRead` and
`text.unclosed_fence` are added; duplicates are reported once, in the first
check's place, with the expected file the design's third check asks for; a
missing root or an open fence leaves out only the history check; and a
property-based test file is added.

Writer notes: `.reviews/a.changelog-management.step9.journal.md` and
`.reviews/a.changelog-management.step9.handoff.md`.

### Change summary for step 9 changelog-management (round 2)

Staged paths (13), grouped in the root `a.commit` from least to most
dependent:

1. `feat(release): read curated headings above a fence`:
   `tools/release_workflow/changelog/text.py`,
   `tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_tdd.py`,
   `tools/release_workflow/changelog/document.py`,
   `tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_tdd.py`
2. `feat(release): validate a curated changelog`:
   `tools/release_workflow/changelog/curated.py`,
   `tools/release_workflow/changelog/curated_links.py`,
   `tools/release_workflow/changelog/__init__.py`
3. `test(release): cover curated checks, links, lookup`:
   `tests/unit/tools/release_workflow/changelog_support.py`,
   `tests/unit/tools/release_workflow/test_changelog_curated/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_links_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_links_pbt.py`
4. `docs(changelog-management): record step 9 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Since round 1: `text.py`, its test and `curated_links.py` are new in the
staged set; group 1 gains them and the open-fence reading; group 2 gains
the link module; groups 3 and 4 carry the regression cases and the restored
Yes entry. Group 1 imports only existing modules, its tests included; group
2 imports group 1's `read_curated_file` and `unclosed_fence` through
`document` and `text`, and existing Step 1, 3, 4 and 7 modules, the shared
`tags` selector and version-sources; group 3 imports group 2's `curated` and
`curated_links` and existing test support. Every commit imports cleanly.
Every staged path is LF in the index except the package `__init__.py`,
which was CRLF before this step and stays so.
`commit-plan-check.bat --format json` reports the plan ready (exit 0).

### Writer response for step 9 changelog-management (round 2)

Writer response:

All four round 1 findings are accepted and repaired; none is disputed.

1. Failures hidden by an unreadable file. Accepted.
   `text.unclosed_fence` now gives the line and failure of a fence still
   open at the end without raising, and `document.read_curated_file` returns
   a `CuratedRead`: it parses the lines above such a fence as the whole file,
   so the headings there are named, and returns the fence's failure beside
   them. `validate` no longer stops: a missing root and each open fence come
   first under a lead saying the history check did not run and the other
   checks cover only the lines read. The history check, which needs every
   section, is the only one left out; duplicates, placement, order and the
   classification run on the lines read, and no link is required from a
   file missing or cut short, the other direction still checked. The lookup
   fails on an open fence in a file searched. Covered by
   `test_an_open_fence_hides_only_what_follows_it` (your scenario: a refused
   heading above an archive's open fence, a reversed readable root and a
   reserved target, reported in design order in one failure),
   `test_a_missing_root_still_runs_the_checks_it_does_not_hide`,
   `test_no_link_is_checked_from_a_root_cut_short`,
   `test_the_lookup_fails_on_an_open_fence_in_a_file_searched`, the
   document test of the lines above an open fence in both line endings, and
   the text test of `unclosed_fence`.
2. Markdown block boundaries. Accepted. The link reading moved to
   `curated_links.py`, as the plan's split guidance asks once `curated.py`
   would pass 550 lines, and reads blocks as CommonMark does, one line at a
   time: block quotes with lazy lines, list items with their content column
   (nesting bounded at 32), indented code, fenced blocks inside their
   container, the seven kinds of HTML block, ATX and setext headings,
   thematic breaks, and one-line definitions that never interrupt a
   paragraph. HTML comments are also paired inline. Each of your routes is
   now the only route in a root and gets the missing-link diagnostic: an
   indented link after a blank line, a comment block, an inline comment, an
   HTML block, a definition continuing a paragraph and one inside a
   multiline code span. The two list items with unmatched backticks keep the
   first item's link (`item-ends-code-span`), with 42 other block cases.
3. Rendered inline content. Accepted. An image opener now collects the
   links closed inside its description and drops them when the image forms;
   when it never closes, they are handed to the enclosing opener. Your
   `![[old](docs/a.md)](cover.png)` fails the archive check, and
   `[![badge](cover.png)](docs/CHANGELOG.v0.0.1-v0.0.21.md)` passes it; an
   unclosed image keeps its link.
4. Character references. Accepted. Destinations decode backslash escapes
   and decimal, hexadecimal and HTML5 named references in one pass before
   `resolve` removes the fragment; an unknown name stays as written and an
   invalid code point becomes U+FFFD. The archive check passes for
   `docs/CHANGELOG&#46;v0.0.1-v0.0.21.md#v0.0.21` inline and for
   `docs/CHANGELOG&#x2E;v0.0.1-v0.0.21.md#top` in a definition, and seven
   destinations pin the decoding.

The validation plan's Step 9 section reads Yes again, without the missing
work entries, and records the repairs, the split, the line counts and the
evidence; the affected commit descriptions in `a.commit` were rewritten.

### Reviewer focus for step 9 changelog-management (round 2)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-9-round-2 -->

## Round 2 by reviewer - Step 9

- Recorded: 2026-12-09T14:16:06+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 9
- Outcome: answer

### Assessed index identity for step 9 changelog-management (exchange 1) (round 2)

Baseline index tree: fbfff1fd73c3ed472efc54d60cf353c19c749481

Assessed index tree: 830b176850939a158353ec2555643a62701929a2

### Implementation check for step 9 changelog-management (exchange 1) (round 2)

Result:

No. Step 9 has NOT been fully implemented.

The original regression examples now have corresponding code and tests. The remaining cases concern a knowable history failure during a partial read and whether Markdown actually renders a link to the archive.

Validation plan effects:

The reviewer staged the Step 9 verdict, assessment and five missing-work entries in `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`.

### Pre-repair mandatory checks and coverage for step 9 changelog-management (exchange 1) (round 2)

The writer reports 337 focused tests and a completed whole-suite speed walk with 9,473 passing tests and 100% measured coverage of `tools`. Static review of the staged tests identified the missing behavioral cases below.

### Resolved validation set and sources for step 9 changelog-management (exchange 1) (round 2)

`ghog day --full=speed --whole-suite` (project). The built-in speed command takes the whole-suite selector returned by `pw scope day`.

### Resolver drift and direction for step 9 changelog-management (exchange 1) (round 2)

No drift.

### Repository state around validation for step 9 changelog-management (exchange 1) (round 2)

The request tree matched `fbfff1fd73c3ed472efc54d60cf353c19c749481`. The assessed tree is `830b176850939a158353ec2555643a62701929a2`. The validation-state comparison flagged the validation plan and index. The attributed patch and tree comparison account for both through the Step 9 metadata edit alone. The umbrella digest matched.

### Repair inventory for step 9 changelog-management (exchange 1) (round 2)

Repairs made:

- Polishing-only review metadata. Recorded the Step 9 assessment and missing work.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

### Commit plan assessment for step 9 changelog-management (exchange 1) (round 2)

Independent `commit-plan-check.bat --format json` returned exit 0, `valid`, `ready: true`, with thirteen paths and no diagnostics. The ordered subjects are `feat(release): read curated headings above a fence`, `feat(release): validate a curated changelog`, `test(release): cover curated checks, links, lookup`, `docs(changelog-management): record step 9 validation`. The grouping and dependency order fit the staged changes.

### Findings and boundaries for step 9 changelog-management (exchange 1) (round 2)

Unresolved findings:

- In `curated.py`, `_checks` skips both directions of history agreement whenever a file is missing or cut short. The complete Git history still proves that a visible, non-target version has no eligible release. With an open fence in an archive and an untagged `0.0.19` in the readable root, report the fence and the untagged section in order. Withhold only absence claims that require unseen sections. Cover the target exemption as well.
- Use consistent fence boundaries for the curated document and link readers. For a list item whose first line is `- ~~~`, a body line indented two spaces, and a closing `~~~` indented two spaces, `_Blocks` recognizes the pair but `unclosed_fence` and the preliminary `FenceTracker` read the closing line as a new opener. Validate a complete root with this list, a dummy link inside the fence and the real archive link after it. Keep the existing status 2 case for a genuinely unclosed fence.
- In `curated_links.py`, `_block_links` discards every escaped backtick before `_Inline` pairs code spans. A backslash is literal inside a code span and the following backtick can close it. Cover a single-backtick span containing the only apparent archive link, with a literal backslash immediately before its closing delimiter. Reject that route and recognize a real link immediately after the span.
- Skip inline HTML tag syntax when scanning a paragraph. For example, `See <span title="[older](docs/a.md)">archive</span>` currently yields a link from an attribute. Verify that an attribute containing the sole archive destination fails the archive check and that an actual Markdown link in the surrounding text still works.
- Read valid reference definitions whose destination starts on the following indented line. With `[older][old]` in one paragraph, a blank line, then `[old]:` and the archive path on the next line indented two spaces, `_definition` never registers the label. Cover both the used multiline definition and the unused form.

Boundary-crossing work: None.

### Writer instructions for step 9 changelog-management (exchange 1) (round 2)

Address the five cases listed in the validation plan. Add regressions through curated validation, update the affected commit descriptions and rerun the resolved checks before the next review.

### Decision rationale for step 9 changelog-management (exchange 1) (round 2)

Exact identity, staged attribution and the mechanical commit-plan check passed. The writer supplied green validation evidence. Completeness, behavioral test coverage and the unresolved-findings check remain open.

### Final reviewer decision for step 9 changelog-management (exchange 1) (round 2)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-9-round-2 -->

## Round 3 by requestor - Step 9

- Recorded: 2026-12-09T14:49:04+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 9
- Outcome: request

### Review identity for step 9 changelog-management (round 3)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 9
Review round: 3

### Code review evidence for step 9 changelog-management (round 3)

request_index_tree: a4f363a3d1743d4c614e38a4d445813f3c2915aa
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): check sections against releases
group 1 path: tools/release_workflow/changelog/classification.py
group 1 path: tests/unit/tools/release_workflow/test_changelog_classification/test_changelog_agreement_tdd.py
group 2: feat(release): read curated blocks and headings
group 2 path: tools/release_workflow/changelog/text.py
group 2 path: tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_tdd.py
group 2 path: tools/release_workflow/changelog/curated_blocks.py
group 2 path: tools/release_workflow/changelog/document.py
group 2 path: tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_tdd.py
group 3: feat(release): validate a curated changelog
group 3 path: tools/release_workflow/changelog/curated.py
group 3 path: tools/release_workflow/changelog/curated_links.py
group 3 path: tools/release_workflow/changelog/__init__.py
group 4: test(release): cover curated checks, links, lookup
group 4 path: tests/unit/tools/release_workflow/changelog_support.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_curated/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_links_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_links_pbt.py
group 5: docs(changelog-management): record step 9 validation
group 5 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/changelog_support.py
staged path: tests/unit/tools/release_workflow/test_changelog_classification/test_changelog_agreement_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_curated/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_links_pbt.py
staged path: tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_links_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_tdd.py
staged path: tools/release_workflow/changelog/__init__.py
staged path: tools/release_workflow/changelog/classification.py
staged path: tools/release_workflow/changelog/curated.py
staged path: tools/release_workflow/changelog/curated_blocks.py
staged path: tools/release_workflow/changelog/curated_links.py
staged path: tools/release_workflow/changelog/document.py
staged path: tools/release_workflow/changelog/text.py
```

### Validation scope for step 9 changelog-management (round 3)

Validation scope: the whole suite.

### Requestor assessment for step 9 changelog-management (round 3)

Step 9 is fully implemented: every deliverable the plan lists for it is in the
staged work, the five round 2 findings are repaired with their regression
cases, as are the four of round 1, and the validation plan's Step 9 section
reads Yes again with the repairs and their evidence.

- Tests: `ghog day --full=speed --whole-suite`, the speed level of the
  command `pw scope day` resolves for this effort, reports 9552 tests
  passing, coverage 100 over `tools`, no duration outlier and no exclusion
  (`exit=0`, `proof=speed`, check and affected reused from the walk just
  before) on the staged tree. The walk just before had check and the 703
  affected tests green, and its full stage stopped on two CPU overruns in an
  untouched file, `test_audit_declarations_tdd.py`, at 0.125 s and 0.109 s
  against their 0.10 s ceiling, not yet proven. Run alone with
  `ghog single --full=speed --whole-suite`, as ghog advised, both passed,
  and the rerun walk above passed whole. Before that, `ghog single` on
  `test_changelog_curated`, `test_changelog_document`, `test_changelog_text`
  and `test_changelog_classification` passed 448 tests.
- Round 2 regression cases: an archive's open fence beside the root's
  untagged `0.0.19`, named with its placement, the target's `0.0.25` exempt
  and no release said to lack a section; `check_released_sections` with the
  target exemption; a complete root holding a list item's fence with a dummy
  link inside and the archive link after it, passing, and the same root
  without the real link failing; an indented heading inside a list item's
  fence naming no section, and a list item's fence left open failing with
  status 2; a code span closed after a backslash as the only route failing,
  and the link right after it passing; an HTML attribute as the only route
  failing, and the link between two tags passing; a definition whose
  destination sits on the next line, used and passing, unused and failing.
- Round 1 regression cases, kept: a refused heading above an archive's open
  fence, a reversed readable root and a reserved target in one failure; a
  missing root with the classification still run; a root cut short, only
  the archive's link back checked; the lookup failing on an open fence;
  indented code, comments, HTML blocks, definitions continuing a paragraph
  or inside a code span, links in image text, and character references.
- Plan-named tests, kept: a fenced `## 0.0.25` beside the real one;
  `## [0.0.25 notes` named and satisfying no release check; an empty
  `## Unreleased` kept and not counted; the target without its section as a
  status 0 notice; duplicates and misplaced sections with their expected
  file; newest-first order; every failure in the design's order; release
  validation from a snapshot `version.txt`; links inside inline code, by an
  unused definition and by `[archive][old]`; absolute destinations refused;
  the CRLF lookup with LF; a missing section naming the files searched; and
  the isolation test.
- Completion grep: `rg -n 'import'` on `curated.py`, `curated_blocks.py` and
  `curated_links.py` shows no import of `render`, `rules`, `legacy_rules`,
  `cliff_config` or a git-cliff module, and none comes through `placement`,
  `classification`, `document` or `text`.
- Static checks: ruff, pyright strict and radon (grade B or better) are
  clean on the changed modules and tests; `markdownlint-cli2` and cSpell
  report nothing on the changed validation plan.
- Coverage: pytest-cov on the four test folders measures 100% of the lines
  and branches of `curated.py`, `curated_blocks.py`, `curated_links.py`,
  `document.py`, `classification.py` and `text.py`, with no pragma.
- Architecture: the new functions take values and return values or raise;
  only `read_files` and `read_inputs` read, through `FileView` and the Git
  context passed in, and nothing writes. `curated_blocks.py` imports Step
  3's `text` and the standard library alone; `curated_links.py` adds
  `curated_blocks`; the imports form no cycle.
- Performance: each file is read and parsed once, up to an open fence; each
  line is classified once against a container stack at most 32 items deep;
  each paragraph's definitions are matched once from its start; each
  paragraph is tokenized once, code spans pair through forward pointers, raw
  HTML ends are searched forward per marker from where the last search
  ended, and the tokens a link or raw HTML consumes are skipped. Nested
  brackets, nested list markers and thousands of unclosed raw HTML
  constructs stay linear in tests. Placement is O(S x A), as in Step 7.
- Feature integrity: `parse_curated_file`, `FenceTracker` and
  `check_agreement` keep their behavior and tests; no command reaches the
  curated modules before Steps 11 and 13.
- Line counts: `curated.py` 356, `curated_blocks.py` 329 and
  `curated_links.py` 321, all below 550, the split done as the plan's
  guidance asks; `document.py` 457, `classification.py` 308, `text.py` 191;
  the test files 387, 391, 46, 301, 202 and 265 lines.

### Implementation report for step 9 changelog-management (round 3)

Step 9 adds curated validation and the read-only lookup (`curated.py`), the
blocks of a curated file as CommonMark reads them (`curated_blocks.py`), the
links those blocks render (`curated_links.py`), a lenient curated reader in
`document.py` that takes its fences from those blocks and reads up to an
open fence, the agreement direction the sections shown establish alone in
`classification.py`, and the open-fence wording `text.py` shares. Validation
and lookup read no file and start no process; only the two reading
functions read, and nothing writes. No command reaches the modules yet:
Step 11's release entry point and Step 13's commands wire them in.

- `tools/release_workflow/changelog/curated.py` (new, 356 lines):
  - `read_inputs(root, settings, git)` and `read_files(root, settings, view)`
    read `version.txt`, the root and each existing declared archive through
    one `FileView`, then the release history and the reservation.
  - `validate(inputs, *, release_version=None)` reads each file once with
    `document.read_curated_file` into a private `_Read` (parsed files,
    refused headings, what stops a full reading, the blocks of each file
    read whole) and builds one block per failed check, in the design's
    order: a missing root and each fenced block left open, under the lead
    "the curated changelog cannot be read whole, so no release is said to
    lack a section and the other checks cover only the lines read"; the
    headings outside the four forms; the versions named in several sections;
    Step 4's `check_agreement` in curated mode when every file was read
    whole, `check_released_sections` otherwise; sections outside their
    destination or in a gap; a version section after an older one in its
    file; the missing links, none required from a file missing or cut short;
    then Step 4's `classify` and `refusal` for the version.txt version. At
    release, `release_version` replaces the classification. Success returns
    `CuratedReport(checked, notices)`.
  - `lookup(files, version)` searches the root, then the version's
    destination archive, and returns the first matching section with CRLF
    replaced by LF; a missing section or an open fence in a file searched
    fails with status 2.
- `tools/release_workflow/changelog/curated_blocks.py` (new, 329 lines):
  `read_blocks(path, lines)` returns
  `Blocks(paragraphs, definitions, fenced, unclosed)`. `_Blocks` reads each
  line once: block quotes and lazy
  lines; list items, their content column and which ones interrupt a
  paragraph, at most 32 deep; fenced blocks inside their container, ended
  with it, closed by a fence indented from its content column; the seven
  kinds of HTML block; ATX and setext headings; thematic breaks; indented
  code. When a paragraph ends, `_defined` matches the definitions it starts
  with, one pattern over the joined lines: label (over lines if need be),
  colon, destination on the same line or the next, optional title on either
  and checked to end its line. `decoded` turns a destination's escapes and
  character references into text in one pass; `normal_label`, `ANGLED`,
  `TITLE` and `LABEL_LIMIT` are shared with the link reading.
- `tools/release_workflow/changelog/curated_links.py` (new, 321 lines):
  `block_links(blocks)` reads each paragraph or heading once. A backtick run
  after a backslash is one token, closing a code span with all its
  backticks and opening one with those after the escaped one. A `<` starts
  raw HTML or an autolink when one matches there: comment, processing
  instruction, CDATA and declaration ends are searched forward per marker
  from where the last search ended; `_TAG` matches open tags with their
  attributes over lines, closing tags and autolinks; the tokens inside are
  skipped. Brackets then pair as in round 1: image pending lists, the
  inactive-link floor, iterative flattening. `working_links(path, content)`
  reads the blocks from bytes and fails on an open fence; `resolve` is
  unchanged.
- `tools/release_workflow/changelog/document.py`:
  `CuratedRead(parsed, refused, unclosed, blocks)` and
  `read_curated_file(path, content)`, which takes its fenced lines and open
  fence from `read_blocks` and parses the lines above an open fence as the
  whole file. `_parse` now takes the lines, which join back to the content,
  and optionally the fenced lines; the strict readers keep `FenceTracker`.
- `tools/release_workflow/changelog/classification.py`:
  `check_released_sections(sections, history, *, target, mode)`, the
  released sections no eligible release names, the target's aside;
  `check_agreement` is unchanged.
- `tools/release_workflow/changelog/text.py`:
  `fence_never_closes(path, index, run)` words the open-fence failure for
  `FenceTracker` and `read_blocks`; round 2's `unclosed_fence` and its
  helpers are gone, and `FenceTracker` keeps its behavior.
- `tools/release_workflow/changelog/__init__.py`: the package docstring
  lists the modules of Steps 7 to 9, `curated_blocks` and `curated_links`
  included (CRLF kept).
- `tests/unit/tools/release_workflow/changelog_support.py`: adds
  `curated_settings`, `write_project`, `CuratedProject` and `curated_inputs`.
- Tests: `test_changelog_curated_tdd.py` (the checks, partial reading with
  the untagged section shown, release validation, lookup and isolation),
  `test_changelog_curated_links_tdd.py` (24 link, 44 block, 22 inline and
  11 definition and list-fence cases, 7 character references, destinations,
  30 archive-link cases, linear scans), `test_changelog_curated_links_pbt.py`
  (two properties); `test_changelog_document_tdd.py` (the lines above an
  open fence, list item fences), `test_changelog_text_tdd.py` (the shared
  wording) and `test_changelog_agreement_tdd.py` (the direction alone).
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: Step 9
  reads Yes again, with the repairs, both splits and the evidence.

Differences from the plan's sketch, each recorded in the validation plan:
`lookup` takes `CuratedFiles` rather than the inputs, so a lookup reads no
Git; the inputs come from `read_inputs` and the files from `read_files`; the
link parser and resolver left `curated.py`, as the plan's split guidance
asks, into `curated_links.py` and, for the blocks the curated reader shares,
`curated_blocks.py`; `document.read_curated_file`, `document.CuratedRead`,
`classification.check_released_sections` and `text.fence_never_closes` are
added; duplicates are reported once, in the first check's place, with the
expected file the design's third check asks for; a missing root or an open
fence withholds only the claims that a release lacks a section; and a
property-based test file is added.

Writer notes: `.reviews/a.changelog-management.step9.journal.md` and
`.reviews/a.changelog-management.step9.handoff.md`.

### Change summary for step 9 changelog-management (round 3)

Staged paths (16), grouped in the root `a.commit` from least to most
dependent:

1. `feat(release): check sections against releases`:
   `tools/release_workflow/changelog/classification.py`,
   `tests/unit/tools/release_workflow/test_changelog_classification/test_changelog_agreement_tdd.py`
2. `feat(release): read curated blocks and headings`:
   `tools/release_workflow/changelog/text.py`,
   `tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_tdd.py`,
   `tools/release_workflow/changelog/curated_blocks.py`,
   `tools/release_workflow/changelog/document.py`,
   `tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_tdd.py`
3. `feat(release): validate a curated changelog`:
   `tools/release_workflow/changelog/curated.py`,
   `tools/release_workflow/changelog/curated_links.py`,
   `tools/release_workflow/changelog/__init__.py`
4. `test(release): cover curated checks, links, lookup`:
   `tests/unit/tools/release_workflow/changelog_support.py`,
   `tests/unit/tools/release_workflow/test_changelog_curated/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_links_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_links_pbt.py`
5. `docs(changelog-management): record step 9 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Since round 2: `classification.py` and its agreement test are new in the
staged set, as group 1; `curated_blocks.py` joins group 2, since
`document.py` imports it; group 3 keeps the curated modules; groups 4 and 5
carry the regression cases and the restored Yes entry. Group 1 imports only
existing modules; group 2 imports existing Step 1 and 3 modules, its block
reader importing only `text`; group 3 imports groups 1 and 2 and existing
Step 1, 3, 4 and 7 modules, the shared `tags` selector and version-sources;
group 4 imports group 3's `curated` and `curated_links` and existing test
support. Every commit imports cleanly. Every staged path is LF in the index
except the package `__init__.py`, which was CRLF before this step and stays
so. `commit-plan-check.bat --format json` reports the plan ready (exit 0).

### Writer response for step 9 changelog-management (round 3)

Writer response:

All five round 2 findings are accepted and repaired; none is disputed.

1. History during a partial read. Accepted. Step 4's
   `classification.check_released_sections` runs the direction the sections
   shown establish alone: each released section no eligible release names,
   the target's aside, worded as `check_agreement` words it, with no release
   said to lack a section. When a file is not read whole, curated validation
   runs it in place of `check_agreement`, which keeps its signature and
   behavior; the unreadable lead now says no release is said to lack a
   section. `test_a_partial_read_still_names_each_section_no_release_names`
   is your scenario: an archive's open fence and the root's untagged
   `0.0.19`, reported in design order (the fence, the disagreement, then its
   placement), the target's `0.0.25` exempt, and none of the releases the
   hidden lines might hold named. The agreement tests pin the new function
   with the target exemption.
2. Fence boundaries. Accepted. The block reading moved to a new
   `curated_blocks.py`, and `document.read_curated_file` takes its fenced
   lines and its open fence from `read_blocks`, as the link reading does, so
   both agree. `text.unclosed_fence` is gone; `text.fence_never_closes` keeps
   one wording for `FenceTracker` and `read_blocks`. Covered by your complete
   root (`item-fence-then-link`: a list item's fence with a dummy link inside
   and the archive link after it passes validation), the same root without
   the real link failing (`item-fence-only`), a list item's fence closed by
   an indented fence or by its item's end in the link tests, an indented
   heading inside a list item's fence naming no section, and a list item's
   fence left open at the end failing with status 2, as a top-level one
   still does.
3. Escaped backticks. Accepted. A backtick run after a backslash is now one
   token: it closes a code span with every backtick, the backslash being
   literal there, and opens one only with the backticks after the escaped
   one. Your route (`span-closed-after-backslash`) fails the archive check
   and the link right after the span passes (`link-after-span`); three more
   cases pin an escaped backtick, an escaped run that still opens a span,
   and an escaped backslash before a run.
4. Inline HTML. Accepted. A `<` now starts raw HTML when CommonMark reads
   one there: a comment, a processing instruction, a declaration, CDATA, an
   open tag with its attributes over lines, quoted or not, a closing tag, or
   an autolink; the tokens inside are skipped, and an unclosed one is plain
   text. Your attribute route fails the archive check and the link between
   two tags passes; 15 more inline cases pin the rest, and
   `test_unclosed_raw_html_stays_linear` keeps thousands of unclosed tags,
   comments, instructions, declarations and quoted values linear, each
   marker's search resuming where the previous one ended.
5. Multiline definitions. Accepted. Definitions are now read from the start
   of each paragraph when it ends, as CommonMark reads them: a label, over
   lines if need be, the destination on the same line or the next, and a
   title on either, a title followed by text dropping out. Your used form
   passes the archive check and the unused form fails it; seven more cases pin
   titles, labels and text around definitions.

The validation plan's Step 9 section reads Yes again, without the missing
work entries, and records the repairs, the second split, the line counts and
the evidence; the commit plan now has five groups, with the agreement check
first and the block reading beside the document reader that imports it.

### Reviewer focus for step 9 changelog-management (round 3)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-9-round-3 -->

## Round 3 by reviewer - Step 9

- Recorded: 2026-12-09T14:54:28+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 9
- Outcome: answer

### Assessed index identity for step 9 changelog-management (exchange 1) (round 3)

Baseline index tree: a4f363a3d1743d4c614e38a4d445813f3c2915aa

Assessed index tree: 47efa3f5d11a9fd37ccfce3a0d22b8bb6303ff2e

### Implementation check for step 9 changelog-management (exchange 1) (round 3)

Result:

No. Step 9 has NOT been fully implemented.

The five round 2 cases have corresponding code and tests. The shared block reader still ends a fence early when a sample contains a quoted delimiter.

Validation plan effects:

Updated the Step 9 verdict, summary and missing work in `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`.

### Pre-repair mandatory checks and coverage for step 9 changelog-management (exchange 1) (round 3)

The writer reports 448 focused tests and 9,552 whole-suite tests passing, with 100% measured coverage of `tools`. The reviewer assessed those results and inspected the staged code and tests. The quoted delimiter inside a sample lacks regression coverage.

### Resolved validation set and sources for step 9 changelog-management (exchange 1) (round 3)

`ghog day --full=speed --whole-suite` (project source). The project scope supplies the whole-suite selector and the built-in speed validation supplies the level.

### Resolver drift and direction for step 9 changelog-management (exchange 1) (round 3)

The current resolver matches the request. There is no `.review-validation` override.

### Repository state around validation for step 9 changelog-management (exchange 1) (round 3)

The request and baseline trees matched `a4f363a3d1743d4c614e38a4d445813f3c2915aa`. The assessed tree is `47efa3f5d11a9fd37ccfce3a0d22b8bb6303ff2e`. The validation-state comparison flagged the validation plan and `<index>`. The attributable patch and tree comparison account for both through the Step 9 metadata edit alone. The umbrella digest matched.

### Repair inventory for step 9 changelog-management (exchange 1) (round 3)

Repairs made:

- Polishing-only review metadata. Recorded the Step 9 assessment and missing work.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

### Commit plan assessment for step 9 changelog-management (exchange 1) (round 3)

Independent `commit-plan-check.bat --format json` returned exit 0, `valid`, `ready: true`, five groups, sixteen staged paths and no diagnostics. The grouping, order and subjects in `a.commit` fit the staged changes.

- `feat(release): check sections against releases` covers `tools/release_workflow/changelog/classification.py`, `tests/unit/tools/release_workflow/test_changelog_classification/test_changelog_agreement_tdd.py`.
- `feat(release): read curated blocks and headings` covers `tools/release_workflow/changelog/text.py`, `tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_tdd.py`, `tools/release_workflow/changelog/curated_blocks.py`, `tools/release_workflow/changelog/document.py`, `tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_tdd.py`.
- `feat(release): validate a curated changelog` covers `tools/release_workflow/changelog/curated.py`, `tools/release_workflow/changelog/curated_links.py`, `tools/release_workflow/changelog/__init__.py`.
- `test(release): cover curated checks, links, lookup` covers `tests/unit/tools/release_workflow/changelog_support.py`, `tests/unit/tools/release_workflow/test_changelog_curated/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_links_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_links_pbt.py`.
- `docs(changelog-management): record step 9 validation` covers `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`.

### Findings and boundaries for step 9 changelog-management (exchange 1) (round 3)

Unresolved findings:

- In `tools/release_workflow/changelog/curated_blocks.py`, `_Blocks.add` strips all leading quote markers before `_fenced` matches the closer. Inside a top-level `~~~` sample, `> ~~~` therefore closes the fence. The real closer opens a new one. Curated validation can count a sample heading or link, hide a real section and archive link, and report a spurious unclosed fence.

Boundary-crossing work:

- The finding and required regression belong to Step 9.

### Writer instructions for step 9 changelog-management (exchange 1) (round 3)

Consume only the active fence's enclosing container prefix before testing for a closing delimiter. Cover a top-level fence containing `> ~~~`, a dummy heading and dummy link, then a genuine closer, real section and real archive link. Verify the dummy content stays fenced, validation succeeds and lookup finds the real section. Cover an extra quote marker within a quoted fence and retain the genuine unclosed-fence test.

### Decision rationale for step 9 changelog-management (exchange 1) (round 3)

Identity, staged attribution and the commit plan passed. The writer supplied passing validation and coverage evidence. Completeness and unresolved findings block commit readiness because a valid curated changelog can fail validation.

### Final reviewer decision for step 9 changelog-management (exchange 1) (round 3)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-9-round-3 -->

## Round 4 by requestor - Step 9

- Recorded: 2026-12-09T15:12:56+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 9
- Outcome: request

### Review identity for step 9 changelog-management (round 4)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 9
Review round: 4

### Code review evidence for step 9 changelog-management (round 4)

request_index_tree: da7b93923f9b1741655061f935b96bccb47aab7f
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): check sections against releases
group 1 path: tools/release_workflow/changelog/classification.py
group 1 path: tests/unit/tools/release_workflow/test_changelog_classification/test_changelog_agreement_tdd.py
group 2: feat(release): read curated blocks and headings
group 2 path: tools/release_workflow/changelog/text.py
group 2 path: tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_tdd.py
group 2 path: tools/release_workflow/changelog/curated_blocks.py
group 2 path: tools/release_workflow/changelog/document.py
group 2 path: tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_tdd.py
group 3: feat(release): validate a curated changelog
group 3 path: tools/release_workflow/changelog/curated.py
group 3 path: tools/release_workflow/changelog/curated_links.py
group 3 path: tools/release_workflow/changelog/__init__.py
group 4: test(release): cover curated checks, links, lookup
group 4 path: tests/unit/tools/release_workflow/changelog_support.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_curated/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_links_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_links_pbt.py
group 5: docs(changelog-management): record step 9 validation
group 5 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/changelog_support.py
staged path: tests/unit/tools/release_workflow/test_changelog_classification/test_changelog_agreement_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_curated/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_links_pbt.py
staged path: tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_links_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_tdd.py
staged path: tools/release_workflow/changelog/__init__.py
staged path: tools/release_workflow/changelog/classification.py
staged path: tools/release_workflow/changelog/curated.py
staged path: tools/release_workflow/changelog/curated_blocks.py
staged path: tools/release_workflow/changelog/curated_links.py
staged path: tools/release_workflow/changelog/document.py
staged path: tools/release_workflow/changelog/text.py
```

### Validation scope for step 9 changelog-management (round 4)

Validation scope: the whole suite.

### Requestor assessment for step 9 changelog-management (round 4)

Step 9 is fully implemented: every deliverable the plan lists for it is in the
staged work, the round 3 finding is repaired with its regression cases, as
are the five of round 2 and the four of round 1, and the validation plan's
Step 9 section reads Yes again with the repairs and their evidence.

- Tests: `ghog day --full=speed --whole-suite`, the speed level of the
  command `pw scope day` resolves for this effort, reports 9570 tests
  passing, coverage 100 over `tools`, no duration outlier and no exclusion
  (`exit=0`, `proof=speed`, check and affected reused from the walk just
  before) on the staged tree. The walk just before had check and the
  affected tests green, and its full stage stopped on one CPU overrun in an
  untouched test, `test_release_history_tdd.py[99-declared24]`, at 0.141 s
  against its 0.10 s ceiling, not yet proven. Run alone with
  `ghog single --full=speed --whole-suite`, as ghog advised, it passed, and
  the rerun walk above passed whole. Before that, `ghog single` on
  `test_changelog_curated`, `test_changelog_document`, `test_changelog_text`
  and `test_changelog_classification` passed 466 tests.
- Round 3 regression cases: a top-level `~~~markdown` sample holding
  `> ~~~`, a sample `## 0.0.24` and a sample archive link, then the real
  closer, archive link and sections, passing validation with the lookup
  printing the real `0.0.24`; the archive linked only inside such a sample
  failing, and passing with the real link after it; `> ~~~` in a top-level
  fence and a list item's, an extra quote marker in a quoted fence, a lone
  `>` in a top-level HTML block, HTML blocks ending with their quote or
  item, and a quoted comment over a `>` line, in both line endings; a quoted
  fence whose only closing candidate is `> > ~~~` still failing as open,
  beside the kept open-fence tests. 13 of the 15 cases selected fail on the
  staged reader before the repair.
- Round 2 regression cases: an archive's open fence beside the root's
  untagged `0.0.19`, named with its placement, the target's `0.0.25` exempt
  and no release said to lack a section; `check_released_sections` with the
  target exemption; a complete root holding a list item's fence with a dummy
  link inside and the archive link after it, passing, and the same root
  without the real link failing; an indented heading inside a list item's
  fence naming no section, and a list item's fence left open failing with
  status 2; a code span closed after a backslash as the only route failing,
  and the link right after it passing; an HTML attribute as the only route
  failing, and the link between two tags passing; a definition whose
  destination sits on the next line, used and passing, unused and failing.
- Round 1 regression cases, kept: a refused heading above an archive's open
  fence, a reversed readable root and a reserved target in one failure; a
  missing root with the classification still run; a root cut short, only
  the archive's link back checked; the lookup failing on an open fence;
  indented code, comments, HTML blocks, definitions continuing a paragraph
  or inside a code span, links in image text, and character references.
- Plan-named tests, kept: a fenced `## 0.0.25` beside the real one;
  `## [0.0.25 notes` named and satisfying no release check; an empty
  `## Unreleased` kept and not counted; the target without its section as a
  status 0 notice; duplicates and misplaced sections with their expected
  file; newest-first order; every failure in the design's order; release
  validation from a snapshot `version.txt`; links inside inline code, by an
  unused definition and by `[archive][old]`; absolute destinations refused;
  the CRLF lookup with LF; a missing section naming the files searched; and
  the isolation test.
- Completion grep: `rg -n 'import'` on `curated.py`, `curated_blocks.py` and
  `curated_links.py` shows no import of `render`, `rules`, `legacy_rules`,
  `cliff_config` or a git-cliff module, and none comes through `placement`,
  `classification`, `document` or `text`.
- Static checks: ruff, pyright strict and radon (grade B or better) are
  clean on the changed modules and tests; `markdownlint-cli2` and cSpell
  report nothing on the changed validation plan.
- Coverage: pytest-cov on the four test folders measures 100% of the lines
  and branches of `curated.py`, `curated_blocks.py`, `curated_links.py`,
  `document.py`, `classification.py` and `text.py`, with no pragma.
- Architecture: the new functions take values and return values or raise;
  only `read_files` and `read_inputs` read, through `FileView` and the Git
  context passed in, and nothing writes. `curated_blocks.py` imports Step
  3's `text` and the standard library alone; `curated_links.py` adds
  `curated_blocks`; the imports form no cycle.
- Performance: each file is read and parsed once, up to an open fence; each
  line is classified once against a container stack at most 32 items deep,
  a line inside a fenced or HTML block reading its container's prefix once
  more;
  each paragraph's definitions are matched once from its start; each
  paragraph is tokenized once, code spans pair through forward pointers, raw
  HTML ends are searched forward per marker from where the last search
  ended, and the tokens a link or raw HTML consumes are skipped. Nested
  brackets, nested list markers and thousands of unclosed raw HTML
  constructs stay linear in tests. Placement is O(S x A), as in Step 7.
- Feature integrity: `parse_curated_file`, `FenceTracker` and
  `check_agreement` keep their behavior and tests; no command reaches the
  curated modules before Steps 11 and 13.
- Line counts: `curated.py` 356, `curated_blocks.py` 368 and
  `curated_links.py` 321, all below 550, the split done as the plan's
  guidance asks; `document.py` 457, `classification.py` 308, `text.py` 191;
  the test files 403, 419, 46, 301, 202 and 265 lines.

### Implementation report for step 9 changelog-management (round 4)

Step 9 adds curated validation and the read-only lookup (`curated.py`), the
blocks of a curated file as CommonMark reads them (`curated_blocks.py`), the
links those blocks render (`curated_links.py`), a lenient curated reader in
`document.py` that takes its fences from those blocks and reads up to an
open fence, the agreement direction the sections shown establish alone in
`classification.py`, and the open-fence wording `text.py` shares. Validation
and lookup read no file and start no process; only the two reading
functions read, and nothing writes. No command reaches the modules yet:
Step 11's release entry point and Step 13's commands wire them in.

- `tools/release_workflow/changelog/curated.py` (new, 356 lines):
  - `read_inputs(root, settings, git)` and `read_files(root, settings, view)`
    read `version.txt`, the root and each existing declared archive through
    one `FileView`, then the release history and the reservation.
  - `validate(inputs, *, release_version=None)` reads each file once with
    `document.read_curated_file` into a private `_Read` (parsed files,
    refused headings, what stops a full reading, the blocks of each file
    read whole) and builds one block per failed check, in the design's
    order: a missing root and each fenced block left open, under the lead
    "the curated changelog cannot be read whole, so no release is said to
    lack a section and the other checks cover only the lines read"; the
    headings outside the four forms; the versions named in several sections;
    Step 4's `check_agreement` in curated mode when every file was read
    whole, `check_released_sections` otherwise; sections outside their
    destination or in a gap; a version section after an older one in its
    file; the missing links, none required from a file missing or cut short;
    then Step 4's `classify` and `refusal` for the version.txt version. At
    release, `release_version` replaces the classification. Success returns
    `CuratedReport(checked, notices)`.
  - `lookup(files, version)` searches the root, then the version's
    destination archive, and returns the first matching section with CRLF
    replaced by LF; a missing section or an open fence in a file searched
    fails with status 2.
- `tools/release_workflow/changelog/curated_blocks.py` (new, 368 lines):
  `read_blocks(path, lines)` returns
  `Blocks(paragraphs, definitions, fenced, unclosed)`. `_Blocks` reads each
  line once: block quotes and lazy
  lines; list items, their content column and which ones interrupt a
  paragraph, at most 32 deep; fenced blocks inside their container, ended
  with it, closed by a fence indented from its content column; the seven
  kinds of HTML block; ATX and setext headings; thematic breaks; indented
  code. An open fenced or HTML block reads each line through `_within`,
  which strips exactly its container's prefix (the quote markers of its
  depth, then indentation reaching its content column) or reports that the
  line leaves the container, ending the block; only then is the closing
  fence, the HTML end pattern or a blank line looked for (round 3). When a
  paragraph ends, `_defined` matches the definitions it starts
  with, one pattern over the joined lines: label (over lines if need be),
  colon, destination on the same line or the next, optional title on either
  and checked to end its line. `decoded` turns a destination's escapes and
  character references into text in one pass; `normal_label`, `ANGLED`,
  `TITLE` and `LABEL_LIMIT` are shared with the link reading.
- `tools/release_workflow/changelog/curated_links.py` (new, 321 lines):
  `block_links(blocks)` reads each paragraph or heading once. A backtick run
  after a backslash is one token, closing a code span with all its
  backticks and opening one with those after the escaped one. A `<` starts
  raw HTML or an autolink when one matches there: comment, processing
  instruction, CDATA and declaration ends are searched forward per marker
  from where the last search ended; `_TAG` matches open tags with their
  attributes over lines, closing tags and autolinks; the tokens inside are
  skipped. Brackets then pair as in round 1: image pending lists, the
  inactive-link floor, iterative flattening. `working_links(path, content)`
  reads the blocks from bytes and fails on an open fence; `resolve` is
  unchanged.
- `tools/release_workflow/changelog/document.py`:
  `CuratedRead(parsed, refused, unclosed, blocks)` and
  `read_curated_file(path, content)`, which takes its fenced lines and open
  fence from `read_blocks` and parses the lines above an open fence as the
  whole file. `_parse` now takes the lines, which join back to the content,
  and optionally the fenced lines; the strict readers keep `FenceTracker`.
- `tools/release_workflow/changelog/classification.py`:
  `check_released_sections(sections, history, *, target, mode)`, the
  released sections no eligible release names, the target's aside;
  `check_agreement` is unchanged.
- `tools/release_workflow/changelog/text.py`:
  `fence_never_closes(path, index, run)` words the open-fence failure for
  `FenceTracker` and `read_blocks`; round 2's `unclosed_fence` and its
  helpers are gone, and `FenceTracker` keeps its behavior.
- `tools/release_workflow/changelog/__init__.py`: the package docstring
  lists the modules of Steps 7 to 9, `curated_blocks` and `curated_links`
  included (CRLF kept).
- `tests/unit/tools/release_workflow/changelog_support.py`: adds
  `curated_settings`, `write_project`, `CuratedProject` and `curated_inputs`.
- Tests: `test_changelog_curated_tdd.py` (403 lines: the checks, partial
  reading with the untagged section shown, a sample fence holding `> ~~~`,
  release validation, lookup and isolation),
  `test_changelog_curated_links_tdd.py` (419 lines: 24 link, 44 block, 22
  inline, 11 definition and list-fence and 7 container-prefix cases, 7
  character references, destinations, 2 open fences, 32 archive-link cases,
  linear scans), `test_changelog_curated_links_pbt.py`
  (two properties); `test_changelog_document_tdd.py` (the lines above an
  open fence, list item fences), `test_changelog_text_tdd.py` (the shared
  wording) and `test_changelog_agreement_tdd.py` (the direction alone).
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: Step 9
  reads Yes again, with the repairs, both splits and the evidence.

Differences from the plan's sketch, each recorded in the validation plan:
`lookup` takes `CuratedFiles` rather than the inputs, so a lookup reads no
Git; the inputs come from `read_inputs` and the files from `read_files`; the
link parser and resolver left `curated.py`, as the plan's split guidance
asks, into `curated_links.py` and, for the blocks the curated reader shares,
`curated_blocks.py`; `document.read_curated_file`, `document.CuratedRead`,
`classification.check_released_sections` and `text.fence_never_closes` are
added; duplicates are reported once, in the first check's place, with the
expected file the design's third check asks for; a missing root or an open
fence withholds only the claims that a release lacks a section; and a
property-based test file is added.

Writer notes: `.reviews/a.changelog-management.step9.journal.md` and
`.reviews/a.changelog-management.step9.handoff.md`.

### Change summary for step 9 changelog-management (round 4)

Staged paths (16), grouped in the root `a.commit` from least to most
dependent:

1. `feat(release): check sections against releases`:
   `tools/release_workflow/changelog/classification.py`,
   `tests/unit/tools/release_workflow/test_changelog_classification/test_changelog_agreement_tdd.py`
2. `feat(release): read curated blocks and headings`:
   `tools/release_workflow/changelog/text.py`,
   `tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_tdd.py`,
   `tools/release_workflow/changelog/curated_blocks.py`,
   `tools/release_workflow/changelog/document.py`,
   `tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_tdd.py`
3. `feat(release): validate a curated changelog`:
   `tools/release_workflow/changelog/curated.py`,
   `tools/release_workflow/changelog/curated_links.py`,
   `tools/release_workflow/changelog/__init__.py`
4. `test(release): cover curated checks, links, lookup`:
   `tests/unit/tools/release_workflow/changelog_support.py`,
   `tests/unit/tools/release_workflow/test_changelog_curated/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_links_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_links_pbt.py`
5. `docs(changelog-management): record step 9 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Since round 3: the staged paths and groups are unchanged. Group 2's
`curated_blocks.py` and its description gain the container-prefix rule;
group 4's two curated test files and description gain the round 3 cases;
group 5 carries the restored Yes entry. Group 1 imports only
existing modules; group 2 imports existing Step 1 and 3 modules, its block
reader importing only `text`; group 3 imports groups 1 and 2 and existing
Step 1, 3, 4 and 7 modules, the shared `tags` selector and version-sources;
group 4 imports group 3's `curated` and `curated_links` and existing test
support. Every commit imports cleanly. Every staged path is LF in the index
except the package `__init__.py`, which was CRLF before this step and stays
so. `commit-plan-check.bat --format json` reports the plan ready (exit 0).

### Writer response for step 9 changelog-management (round 4)

Writer response:

The round 3 finding is accepted and repaired; nothing is disputed.

1. Container prefix before a closing fence. Accepted. A new `_within`
   helper in `curated_blocks.py` strips exactly a container's prefix from a
   line: the block quote markers of its depth, then the indentation, which
   must reach the list item content column unless the line is blank; a line
   that lacks them leaves the container. `_Blocks._fenced` now looks for the
   closing fence after that prefix alone, so `> ~~~` inside a top-level
   `~~~` sample is a line of code, and an extra quote marker inside a quoted
   fence closes nothing. The same root cause affected HTML blocks, which also
   read lines with every quote marker stripped: a line holding only `>`
   inside a top-level HTML block counted as blank and ended it, and an HTML
   block in a block quote or list item outlived its container. An open HTML
   block now records its container's quote depth and content column
   (`_Html`) and reads each line through `_within` too.

Regression cases, as asked:

- `test_a_quote_marker_inside_a_fence_keeps_its_sample_fenced` (curated
  validation): a top-level `~~~markdown` sample holding `> ~~~`, a sample
  `## 0.0.24` and a sample archive link, then the real closer, the real
  archive link and the real `## 0.0.24` to `## 0.0.22`. Validation passes
  with five sections checked and the target's notice, so the sample heading
  is no duplicate, and the lookup prints the real `0.0.24` section, not the
  sample's.
- Archive-link cases `quote-in-fence-only` (the archive linked only inside
  such a sample: the missing-link failure) and `quote-in-fence-then-link`
  (the real link after it: passes).
- `test_a_block_strips_only_its_containers_prefix`, in both line endings:
  `> ~~~` inside a top-level fence and inside a list item's fence, an extra
  quote marker inside a quoted fence, a lone `>` inside a top-level HTML
  block, a quoted HTML block ending with its quote, a quoted comment over a
  `>` line, and a list item's HTML block ending with its item.
- `test_an_open_fence_fails_the_scan` keeps its top-level case and adds a
  quoted fence whose only closing candidate is `> > ~~~`: it still fails,
  naming line 1. The other open-fence tests (document, curated validation
  and lookup) are unchanged.

Run against the staged reader before the repair, 13 of the 15 cases selected
fail, the curated validation and lookup case included; the two quoted-comment
cases passed already and guard the end pattern.

The validation plan's Step 9 section reads Yes again, without the missing
work entries, and records the container-prefix rule, the new cases and the
line counts; the commit plan keeps its five groups, with the rule described
in group 2 and the new cases in group 4.

### Reviewer focus for step 9 changelog-management (round 4)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-9-round-4 -->

## Round 4 by reviewer - Step 9

- Recorded: 2026-12-09T15:15:54+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 9
- Outcome: answer

### Assessed index identity for step 9 changelog-management (exchange 1) (round 4)

Baseline index tree: da7b93923f9b1741655061f935b96bccb47aab7f

Assessed index tree: da7b93923f9b1741655061f935b96bccb47aab7f

### Implementation check for step 9 changelog-management (exchange 1) (round 4)

Result:

Yes. Step 9 has been fully implemented.

The shared block reader now consumes the active container's prefix before testing a delimiter. The staged regression covers the real section through lookup and validation, the sample-only archive link, extra quote markers, and genuinely unclosed fences. HTML blocks end at the correct container boundary in the added cases.

Validation plan effects:

The Step 9 verdict and implementation evidence in `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md` already match the staged work.

### Pre-repair mandatory checks and coverage for step 9 changelog-management (exchange 1) (round 4)

The writer reports 466 focused tests and 9,570 whole-suite tests passing, with 100% measured coverage of `tools`. The reviewer inspected the staged code and tests, including the failing and passing archive-link cases and the exact lookup assertion.

### Resolved validation set and sources for step 9 changelog-management (exchange 1) (round 4)

`ghog day --full=speed --whole-suite` (project source). `pw scope day` selects the whole suite, and the bound request specifies speed proof.

### Resolver drift and direction for step 9 changelog-management (exchange 1) (round 4)

The current resolver matches the request. There is no `.review-validation` override.

### Repository state around validation for step 9 changelog-management (exchange 1) (round 4)

The request, baseline and final index trees matched `da7b93923f9b1741655061f935b96bccb47aab7f`. The validation-state comparison passed across the sixteen reviewed paths. The umbrella digest matched.

### Repair inventory for step 9 changelog-management (exchange 1) (round 4)

Repairs made: None.

Paths staged: None.

### Commit plan assessment for step 9 changelog-management (exchange 1) (round 4)

Independent `commit-plan-check.bat --format json` returned exit 0, `valid`, `ready: true`, five groups, sixteen staged paths and no diagnostics. The subjects and dependency order in `a.commit` accurately describe the staged work.

- `feat(release): check sections against releases` covers `tools/release_workflow/changelog/classification.py`, `tests/unit/tools/release_workflow/test_changelog_classification/test_changelog_agreement_tdd.py`.
- `feat(release): read curated blocks and headings` covers `tools/release_workflow/changelog/text.py`, `tests/unit/tools/release_workflow/test_changelog_text/test_changelog_text_tdd.py`, `tools/release_workflow/changelog/curated_blocks.py`, `tools/release_workflow/changelog/document.py`, `tests/unit/tools/release_workflow/test_changelog_document/test_changelog_document_tdd.py`.
- `feat(release): validate a curated changelog` covers `tools/release_workflow/changelog/curated.py`, `tools/release_workflow/changelog/curated_links.py`, `tools/release_workflow/changelog/__init__.py`.
- `test(release): cover curated checks, links, lookup` covers `tests/unit/tools/release_workflow/changelog_support.py`, `tests/unit/tools/release_workflow/test_changelog_curated/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_links_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_links_pbt.py`.
- `docs(changelog-management): record step 9 validation` covers `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`.

### Findings and boundaries for step 9 changelog-management (exchange 1) (round 4)

Unresolved findings: None.

Boundary-crossing work: None.

### Writer instructions for step 9 changelog-management (exchange 1) (round 4)

The advisory commit-ready recommendation is available for the requestor's convergence decision.

### Decision rationale for step 9 changelog-management (exchange 1) (round 4)

Round identity, implementation completeness, validation and coverage evidence, staged scope, finding resolution and commit grouping all pass. The writer supplied the repairs and regressions before this round.

### Final reviewer decision for step 9 changelog-management (exchange 1) (round 4)

Decision: commit-ready (advisory). The evidence floor is complete, but this recommendation does not authorize a commit; authority remains at the durable human gate.

<!-- review-entry-id: answer-step-9-round-4 -->

## Round 4 by human - Step 9 - human-confirmation

- Recorded: 2026-12-09T16:57:15+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 9
- Outcome: human-confirmation

Human choice: Commit
Outcome: continue-owning-workflow

<!-- review-entry-id: human-confirmation-round-4 -->

## Round 1 by requestor - Step 10

- Recorded: 2026-12-10T09:55:06+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Implementation step: 10
- Outcome: request

### Review identity for step 10 changelog-management (round 1)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 10
Review round: 1

### Code review evidence for step 10 changelog-management (round 1)

request_index_tree: 0689ab43406ab44a151b0ffbf98e131f19d1cfa7
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: test(release): shorten the long release history
group 1 path: tests/unit/tools/release_workflow/test_release_tags/test_release_history_tdd.py
group 2: feat(release): share preview rows and their layout
group 2 path: tools/release_workflow/changelog/placement.py
group 2 path: tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_placement_tdd.py
group 3: feat(release): encode the changelog preview record
group 3 path: tools/release_workflow/changelog/preview_record.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_tdd.py
group 4: feat(release): read a generated plan's inputs once
group 4 path: tools/release_workflow/changelog/inputs.py
group 4 path: tests/unit/tools/release_workflow/changelog_support.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_inputs/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_inputs/test_changelog_inputs_tdd.py
group 5: feat(release): plan a generated changelog run
group 5 path: tools/release_workflow/changelog/planning.py
group 5 path: tools/release_workflow/changelog/__init__.py
group 6: test(release): cover plans, digests and previews
group 6 path: tests/unit/tools/release_workflow/test_changelog_planning/__init__.py
group 6 path: tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py
group 6 path: tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py
group 7: docs(changelog-management): record step 10 validation
group 7 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/changelog_support.py
staged path: tests/unit/tools/release_workflow/test_changelog_inputs/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_inputs/test_changelog_inputs_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_placement_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_planning/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py
staged path: tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_tdd.py
staged path: tests/unit/tools/release_workflow/test_release_tags/test_release_history_tdd.py
staged path: tools/release_workflow/changelog/__init__.py
staged path: tools/release_workflow/changelog/inputs.py
staged path: tools/release_workflow/changelog/placement.py
staged path: tools/release_workflow/changelog/planning.py
staged path: tools/release_workflow/changelog/preview_record.py
```

### Validation scope for step 10 changelog-management (round 1)

Validation scope: the whole suite.

### Requestor assessment for step 10 changelog-management (round 1)

Step 10 is fully implemented: every deliverable the plan lists for it is in the
staged work, and the validation plan's Step 10 section records it with its
evidence and the five differences from the plan's sketch.

- Tests: `ghog day --full=speed --whole-suite`, the speed level of the
  command `pw scope day` resolves for this effort, reports 9618 tests
  passing, coverage 100 over `tools`, no duration outlier and no exclusion
  (`exit=0`, `proof=speed`) on the staged tree, check and the 45 affected
  tests green in the same walk. Two earlier walks stopped on CPU overruns
  in untouched tests: two `test_audit_declarations_tdd.py` cases, proven
  alone, and the 99-commit case of `test_release_history_tdd.py`, which also
  failed alone and is now shortened (next bullet). Before them, `ghog single` on
  `test_changelog_planning`, `test_changelog_preview_record`,
  `test_changelog_inputs` and `test_changelog_placement` passed 101 tests,
  and `ghog day --whole-suite`, the command `pw scope day` prints, reported
  `exit=0` with check and the affected tests green.
- Test budget (user decision): Step 1's history test checks its long mixed
  history over 30 commits instead of 99, at 0.03 s of CPU instead of 0.16 s
  to 0.27 s; the selector test keeps its 99-tag case. No exclusion was
  added.
- Plan-named tests: two runs on unchanged inputs give equal plans and
  digests with the notes once; a hash-bearing unreleased heading is
  replaced; another version's unreleased section is dropped and named; the
  listing has one tab-separated line per path in byte order with `absent`;
  the automatic `init` converts `.changelog.fixes` or takes the starter and
  joins the write set; a rerun on the tagged HEAD with the rules file present
  plans nothing; the preview starts with `preview: confirmation needed`,
  ends with `end of preview` and holds no digest;
  `test_real_request_gives_preview_bytes` plans a non-interactive split with
  the fake starter, checks the complete preview bytes, encodes and decodes
  the record of its digest, and reads the import statements of `planning.py`
  and `inputs.py` with `ast`; the property-based tests show the digest
  independent of the order of the writes and changed by any byte of any
  side; the preview record round-trips and holds only the digest and its
  time.
- Completion greps: `rg -n 'transition|operation_lock|managed_files'` on
  `planning.py`, `preview_record.py` and `inputs.py` finds nothing;
  `rg -n 'digest' planning.py` shows no digest in `preview_text`.
- Static checks: ruff, pyright strict and radon (grade B or better) are clean
  on the changed modules and tests; markdown-check and cSpell report nothing
  on the changed validation plan.
- Coverage: pytest-cov on the four test folders measures 100% of the lines
  and branches of `planning.py`, `inputs.py`, `preview_record.py` and
  `placement.py`, with no pragma.
- Architecture: `plan_generated`, `plan_listing`, `plan_digest`,
  `preview_text` and the record functions take values and return values or
  raise; the renderer is passed in; only `read_inputs` reads, through
  `FileView`, the configuration reader, the shared tag selector and the Git
  context passed in. No module imports a lock, write or git-cliff module.
- Performance: each input is read once and each source parsed once; one
  render per missing release, one for the target or the revised release;
  the only new sort is the write set by path, bounded by the number of
  files, as the plan's complexity clarification allows.
- Feature integrity: `preview_lines` prints the same lines; nothing calls
  planning before Steps 11 and 13.
- Line counts: `planning.py` 549 (advisory 490), `inputs.py` 130,
  `preview_record.py` 93 (advisory 50), `placement.py` 549; the planning
  tests 407 and 76 lines, above their estimates for the revision, refusal
  and case 1 cases.

### Implementation report for step 10 changelog-management (round 1)

Step 10 assembles Steps 3 to 9 into one generated plan: the complete write set
with its digest, a preview without digest, and the bytes of the private preview
record. Planning reads no file, starts no process, takes no lock and writes
nothing; only `inputs.read_inputs` reads. No command reaches these modules yet:
Step 11's transition and Step 13's commands wire them in.

- `tools/release_workflow/changelog/planning.py` (new):
  - `ChangelogRequest(version, lines, accept, interactive)`: `version` is the
    version the operation token names, `None` for no token or `latest`;
    `lines` is the `--commit-list-lines` region. Planning decides what the
    version means from `version.txt` and the tags: an eligible release HEAD
    reaches asks for its revision, the `version.txt` version tagged on HEAD
    included (case 1); otherwise the `version.txt` version renders as usual;
    any other version fails with status 2 naming both choices; a region
    without a revision fails too. The plan's `revision` field is left out: one
    typed version cannot fill two fields, and the field would repeat
    planning's own decision (user decision, recorded in the validation plan).
  - `plan_generated(inputs, request, renderer)`: refuses curated mode,
    classifies the version and applies Step 4's `refusal` except to a
    revision; parses the root, the declared archives and the obsolete
    archives the engine owns in the root's line ending, with Step 3's preamble
    checks and Step 7's candidate check; checks duplicates, a released-form
    target heading, the history when the root exists, and gaps; runs the
    automatic `init` in memory (rules file read, or converted from
    `.changelog.fixes`, or taken from the starter), so a created rules file
    joins the write set. An ordinary run drops the root's unreleased sections
    of other versions and names each, renders a first render's missing
    releases from their tags when the root is missing, and rebuilds the
    target in case 4, keeping an identical section. A revision needs a root,
    refuses while the root holds another version's unreleased section (an
    ordinary run drops it first), renders its release again, composes the
    fresh list under the section's own heading, locates the region with Step
    8's `locate` and replaces only it. The set is placed, a revision refused
    while a repartition is pending (`check_no_repartition`), assembled and
    checked by Step 7's `check_assembled`.
  - `PlannedWrite(path, action, captured, new)` and planning's own
    `WriteAction` (create, replace, delete): the changed and deleted changelog
    files, the rules file created by the automatic `init`, and the provenance
    record when the run writes or deletes an archive or writes a released
    section, with the baselines of the released sections it writes taken from
    the assembled spans. The writes are sorted once by path bytes.
  - `plan_listing(plan)`: one tab-separated line per path in byte order
    (action, path, SHA-256 of the captured and new bytes, or `absent`);
    `plan_digest(plan)` is its SHA-256. `preview_text(plan)` frames the plan's
    `preview` rows between `preview: confirmation needed` and
    `end of preview`: placement's rows, then each other written file in path order
    with what changes in it, then a revision's line differences computed on
    the whole file holding the section. No digest reaches it.
- `tools/release_workflow/changelog/inputs.py` (new, split from `planning.py`
  as the plan's split guidance asks once it passed 550 lines):
  `PlanningContext` (project, configuration, Git port), `ChangelogInputs` and
  `read_inputs(context, *, fresh_settings)`, which reads the settings as
  loaded or `.release.ini` again, `version.txt`, `changelog-header.md`, the
  root and declared archives, the provenance record once, the candidates with
  one status call, the rules file, or `.changelog.fixes` only without it, the
  starter, the history, the reservation and the HEAD commit.
- `tools/release_workflow/changelog/preview_record.py` (new):
  `PreviewRecord(digest, created)` refuses a digest other than 64 lowercase
  hexadecimal characters and a time without offset; `encode_record` writes
  sorted-key JSON with LF lines; `decode_record` refuses with status 2
  anything else and says to preview again.
- `tools/release_workflow/changelog/placement.py`: `preview_lines` split into
  `preview_rows` and `row_lines` (which drops the trailing spaces of a row
  without detail), with `PREVIEW_FIRST` and `PREVIEW_LAST`; its lines are
  unchanged.
- `tools/release_workflow/changelog/__init__.py`: the docstring names the
  three new modules; CRLF kept.
- Tests: `test_changelog_planning/` (17 tdd tests, 27 cases, and 2
  property-based tests over the digest), `test_changelog_inputs/` (4),
  `test_changelog_preview_record/` (4 tests, 14 cases), one new placement
  test; `changelog_support.py` gains the generated project factory, its
  context, its inputs and a renderer over the fake git-cliff starter.
- `tests/unit/tools/release_workflow/test_release_tags/test_release_history_tdd.py`
  (Step 1's test, outside this step's file list, user decision of
  2026-12-10): its long mixed history has 30 commits and tags, the snapshot
  on `c15`, instead of 99. The 99-commit case ran the selector once per
  release twice over and cost 0.16 s to 0.27 s of CPU against 0.1 s, failing
  the speed walk and failing alone; at 30 it costs 0.03 s. The selector
  test keeps its own 99-tag case.
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: the Step 10
  section reads Yes, with the five differences from the plan's sketch and
  the test budget change.

Writer notes: `.reviews/a.changelog-management.step10.journal.md` and
`.reviews/a.changelog-management.step10.handoff.md`.

### Change summary for step 10 changelog-management (round 1)

Staged paths (16), grouped in the root `a.commit` from least to most
dependent:

1. `test(release): shorten the long release history`:
   `tests/unit/tools/release_workflow/test_release_tags/test_release_history_tdd.py`
2. `feat(release): share preview rows and their layout`:
   `tools/release_workflow/changelog/placement.py`,
   `tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_placement_tdd.py`
3. `feat(release): encode the changelog preview record`:
   `tools/release_workflow/changelog/preview_record.py`,
   `tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_tdd.py`
4. `feat(release): read a generated plan's inputs once`:
   `tools/release_workflow/changelog/inputs.py`,
   `tests/unit/tools/release_workflow/changelog_support.py`,
   `tests/unit/tools/release_workflow/test_changelog_inputs/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_inputs/test_changelog_inputs_tdd.py`
5. `feat(release): plan a generated changelog run`:
   `tools/release_workflow/changelog/planning.py`,
   `tools/release_workflow/changelog/__init__.py`
6. `test(release): cover plans, digests and previews`:
   `tests/unit/tools/release_workflow/test_changelog_planning/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py`
7. `docs(changelog-management): record step 10 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Group 1 changes one fixture of an existing test; group 2 imports only
existing modules; group 3 imports Step 3's `text`; group 4 imports existing
modules and its test support imports group 4's `inputs` and existing test
modules; group 5 imports groups 2 and 4 and Steps 3 to 8; group 6 imports
groups 3 to 5 and the test support. Every commit imports cleanly. Every
staged path is LF in the index except the package `__init__.py`, which was
CRLF before this step and stays so. `commit-plan-check.bat --format json`
reports the plan ready (exit 0).

### Writer response for step 10 changelog-management (round 1)

Writer response:

First round of this exchange: no earlier feedback to accept or dispute.

### Reviewer focus for step 10 changelog-management (round 1)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-10-round-1 -->

## Round 1 by reviewer - Step 10

- Recorded: 2026-12-10T10:02:37+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 10
- Outcome: answer

### Assessed index identity for step 10 changelog-management (exchange 1) (round 1)

Baseline index tree: 0689ab43406ab44a151b0ffbf98e131f19d1cfa7

Assessed index tree: 3ae18f9c882f9ac9d42b07b0f6cf4902184895cc

### Implementation check for step 10 changelog-management (exchange 1) (round 1)

Result:

No. Step 10 has NOT been fully implemented.

The staged code builds the expected digest and confirmation record. Three gaps remain in the final plan and its provenance handling.

Validation plan effects:

Updated and staged only the Step 10 verdict, missing work, performance, test coverage and feature integrity in the existing validation plan. Markdown lint reported zero issues.

### Pre-repair mandatory checks and coverage for step 10 changelog-management (exchange 1) (round 1)

The received tree matched the request. The writer reports 9,618 tests passing and 100% measured coverage of tools. Static inspection identified scenarios outside the assertions in the planning tests. The reviewer did not repeat the writer's test walk.

### Resolved validation set and sources for step 10 changelog-management (exchange 1) (round 1)

`ghog day --full=speed --whole-suite` (project). The request binds the whole suite, with speed proof.

### Resolver drift and direction for step 10 changelog-management (exchange 1) (round 1)

No drift. The checkout uses the built-in project default and the bound whole-suite selector. The request has no additional validation-command source.

### Repository state around validation for step 10 changelog-management (exchange 1) (round 1)

The umbrella digest matched. The comparison flagged the validation document and the index. The attributable Step 10 validation patch accounts for both. All other captured paths matched.

### Repair inventory for step 10 changelog-management (exchange 1) (round 1)

Repairs made:

- Review metadata only. Staged the Step 10 validation findings. No implementation or test repair.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`
- `tests/unit/tools/release_workflow/changelog_support.py`
- `tests/unit/tools/release_workflow/test_changelog_inputs/__init__.py`
- `tests/unit/tools/release_workflow/test_changelog_inputs/test_changelog_inputs_tdd.py`
- `tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_placement_tdd.py`
- `tests/unit/tools/release_workflow/test_changelog_planning/__init__.py`
- `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py`
- `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py`
- `tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py`
- `tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_tdd.py`
- `tests/unit/tools/release_workflow/test_release_tags/test_release_history_tdd.py`
- `tools/release_workflow/changelog/__init__.py`
- `tools/release_workflow/changelog/inputs.py`
- `tools/release_workflow/changelog/placement.py`
- `tools/release_workflow/changelog/planning.py`
- `tools/release_workflow/changelog/preview_record.py`

### Commit plan assessment for step 10 changelog-management (exchange 1) (round 1)

The independent checker returned state `valid`, ready `true`, exit 0 and zero diagnostics on receipt. All 16 staged paths are listed above. The ordered groups and their paths were:

1. `test(release): shorten the long release history` covers `tests/unit/tools/release_workflow/test_release_tags/test_release_history_tdd.py`.
2. `feat(release): share preview rows and their layout` covers `tools/release_workflow/changelog/placement.py`, `tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_placement_tdd.py`.
3. `feat(release): encode the changelog preview record` covers `tools/release_workflow/changelog/preview_record.py`, `tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_tdd.py`.
4. `feat(release): read a generated plan's inputs once` covers `tools/release_workflow/changelog/inputs.py`, `tests/unit/tools/release_workflow/changelog_support.py`, `tests/unit/tools/release_workflow/test_changelog_inputs/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_inputs/test_changelog_inputs_tdd.py`.
5. `feat(release): plan a generated changelog run` covers `tools/release_workflow/changelog/planning.py`, `tools/release_workflow/changelog/__init__.py`.
6. `test(release): cover plans, digests and previews` covers `tests/unit/tools/release_workflow/test_changelog_planning/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py`.
7. `docs(changelog-management): record step 10 validation` covers `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`.

The grouping and subjects fit the received changes. Refresh the validation commit body when the findings are addressed.

### Findings and boundaries for step 10 changelog-management (exchange 1) (round 1)

Unresolved findings:

- `planning.py:389` turns the revised span into a `NewSection`. Final assembly passes it to `arrange` as generated content, stripping trailing blank or space-only lines and possibly adding a final newline to editorial text outside the selected region. A revision must preserve its complete prefix and suffix. The current planning test covers a canonical separator only.
- `planning.py:292` checks release agreement before `_notices` can inspect unowned files. With an existing root and the only copy of a tagged release in an unowned archive, planning reports a missing section without naming the file, its line, or the manual move that resolves it. Use the already parsed candidates to report the actionable ownership diagnostic, and test the public planning call.
- `planning.py:417` checks membership in the deletion tuple once per recorded archive. Deleting many archives makes provenance filtering quadratic. Build a deletion set once, then filter the entries and check the resulting record with several deletions and a retained entry.

Boundary-crossing work: None.

### Writer instructions for step 10 changelog-management (exchange 1) (round 1)

Preserve the revised bytes through assembly, surface the unowned-only release diagnostic, and index deleted paths before filtering provenance. Add the three planning regression cases listed in the validation plan, run the bound validation and submit the updated staged tree.

### Decision rationale for step 10 changelog-management (exchange 1) (round 1)

Identity and staged attribution pass. The received commit plan passed its mechanical check. Implementation completeness, behavioral test coverage and the unresolved-findings check require another round.

### Final reviewer decision for step 10 changelog-management (exchange 1) (round 1)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-10-round-1 -->

## Round 2 by requestor - Step 10

- Recorded: 2026-12-10T11:10:17+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 10
- Outcome: request

### Review identity for step 10 changelog-management (round 2)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 10
Review round: 2

### Code review evidence for step 10 changelog-management (round 2)

request_index_tree: be22dfbe6e05e74e003894edb1f309313d0b5bd7
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: perf(tests): check two audit marks directly
group 1 path: tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py
group 2: test(release): shorten the long release history
group 2 path: tests/unit/tools/release_workflow/test_release_tags/test_release_history_tdd.py
group 3: feat(release): share preview rows and their layout
group 3 path: tools/release_workflow/changelog/placement.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_placement_tdd.py
group 4: feat(release): encode the changelog preview record
group 4 path: tools/release_workflow/changelog/preview_record.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_tdd.py
group 5: feat(release): read a generated plan's inputs once
group 5 path: tools/release_workflow/changelog/inputs.py
group 5 path: tests/unit/tools/release_workflow/changelog_support.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_inputs/__init__.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_inputs/test_changelog_inputs_tdd.py
group 6: feat(release): plan a generated changelog run
group 6 path: tools/release_workflow/changelog/planning.py
group 6 path: tools/release_workflow/changelog/__init__.py
group 7: test(release): cover plans, digests and previews
group 7 path: tests/unit/tools/release_workflow/test_changelog_planning/__init__.py
group 7 path: tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py
group 7 path: tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py
group 8: docs(changelog-management): record step 10 validation
group 8 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/changelog_support.py
staged path: tests/unit/tools/release_workflow/test_changelog_inputs/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_inputs/test_changelog_inputs_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_placement_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_planning/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py
staged path: tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_tdd.py
staged path: tests/unit/tools/release_workflow/test_release_tags/test_release_history_tdd.py
staged path: tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py
staged path: tools/release_workflow/changelog/__init__.py
staged path: tools/release_workflow/changelog/inputs.py
staged path: tools/release_workflow/changelog/placement.py
staged path: tools/release_workflow/changelog/planning.py
staged path: tools/release_workflow/changelog/preview_record.py
```

### Validation scope for step 10 changelog-management (round 2)

Validation scope: the whole suite.

### Requestor assessment for step 10 changelog-management (round 2)

Step 10 is fully implemented: every deliverable the plan lists for it is in the
staged work, the three round 1 findings are repaired with regression tests,
and the validation plan's Step 10 section reads Yes again with its evidence,
the repairs and the five differences from the plan's sketch.

- Tests: `ghog day --full=speed --whole-suite`, the speed level of the
  command `pw scope day` resolves for this effort, reports 9622 tests
  passing, coverage 100 over `tools`, no duration outlier and no exclusion
  (`exit=0`, `proof=speed`) on the staged tree, check and the 42 affected
  tests green in the same walk. Before it, `ghog single` on
  `test_changelog_planning`, `test_changelog_preview_record`,
  `test_changelog_inputs` and `test_changelog_placement` passed with exit 0.
- Round 1 repairs: a revision keeps every byte around its region (interior
  with editorial text, a space-only line and extra blank lines; final with
  an unterminated last line); with a root, a release only an unowned archive
  holds fails naming that archive, the section's line and the manual move;
  the deleted archives are filtered from the record through one set, checked
  by a merge deleting two archives the engine wrote and keeping an unrelated
  record entry.
- Test budget (user decisions): Step 1's history test checks its long mixed
  history over 30 commits instead of 99, at 0.03 s of CPU instead of 0.16 s
  to 0.27 s; the selector test keeps its 99-tag case. The process audit
  plugin's malformed-reason and class-mark checks no longer start an
  embedded pytest session (0.109 s to 0.19 s in whole-suite walks, failing
  three of four): the bare mark fails `AuditSession.validate` on a stand-in
  collected session and the class mark the collector check, at 0.03 s and
  less; real sessions in that file still prove the wiring. No exclusion was
  added.
- Plan-named tests: two runs on unchanged inputs give equal plans and
  digests with the notes once; a hash-bearing unreleased heading is
  replaced; another version's unreleased section is dropped and named; the
  listing has one tab-separated line per path in byte order with `absent`;
  the automatic `init` converts `.changelog.fixes` or takes the starter and
  joins the write set; a rerun on the tagged HEAD with the rules file present
  plans nothing; the preview starts with `preview: confirmation needed`,
  ends with `end of preview` and holds no digest;
  `test_real_request_gives_preview_bytes` plans a non-interactive split with
  the fake starter, checks the complete preview bytes, encodes and decodes
  the record of its digest, and reads the import statements of `planning.py`
  and `inputs.py` with `ast`; the property-based tests show the digest
  independent of the order of the writes and changed by any byte of any
  side; the preview record round-trips and holds only the digest and its
  time.
- Completion greps: `rg -n 'transition|operation_lock|managed_files'` on
  `planning.py`, `preview_record.py` and `inputs.py` finds nothing;
  `rg -n 'digest' planning.py` shows no digest in `preview_text`.
- Static checks: ruff, pyright strict and radon (grade B or better) are clean
  on the changed modules and tests; markdown-check and cSpell report nothing
  on the changed validation plan.
- Coverage: pytest-cov on the four test folders, 105 tests, measures 100% of
  the lines and branches of `planning.py`, `inputs.py`, `preview_record.py`
  and `placement.py`, with no pragma.
- Architecture: `plan_generated`, `plan_listing`, `plan_digest`,
  `preview_text` and the record functions take values and return values or
  raise; the renderer is passed in; only `read_inputs` reads, through
  `FileView`, the configuration reader, the shared tag selector and the Git
  context passed in. No module imports a lock, write or git-cliff module.
- Performance: each input is read once and each source parsed once; one
  render per missing release, one for the target or the revised release;
  the unowned files are checked once against one dictionary of the sources'
  released sections; the record filters against a set of deleted paths; the
  only new sort is the write set by path, bounded by the number of files.
- Feature integrity: `preview_lines` prints the same lines; nothing calls
  planning before Steps 11 and 13.
- Line counts: `planning.py` 549 (advisory 490), `inputs.py` 130,
  `preview_record.py` 93 (advisory 50), `placement.py` 549; the planning
  tests 456 and 76 lines, above their estimates for the revision, refusal,
  case 1 and round 1 cases.

### Implementation report for step 10 changelog-management (round 2)

Step 10 assembles Steps 3 to 9 into one generated plan: the complete write set
with its digest, a preview without digest, and the bytes of the private preview
record. Planning reads no file, starts no process, takes no lock and writes
nothing; only `inputs.read_inputs` reads. No command reaches these modules yet:
Step 11's transition and Step 13's commands wire them in.

- `tools/release_workflow/changelog/planning.py` (new):
  - `ChangelogRequest(version, lines, accept, interactive)`: `version` is the
    version the operation token names, `None` for no token or `latest`;
    `lines` is the `--commit-list-lines` region. Planning decides what the
    version means from `version.txt` and the tags: an eligible release HEAD
    reaches asks for its revision, the `version.txt` version tagged on HEAD
    included (case 1); otherwise the `version.txt` version renders as usual;
    any other version fails with status 2 naming both choices; a region
    without a revision fails too. The plan's `revision` field is left out: one
    typed version cannot fill two fields, and the field would repeat
    planning's own decision (user decision, recorded in the validation plan).
  - `plan_generated(inputs, request, renderer)`: refuses curated mode,
    classifies the version and applies Step 4's `refusal` except to a
    revision; parses the root, the declared archives and the obsolete
    archives the engine owns in the root's line ending, with Step 3's preamble
    checks and Step 7's candidate check; checks duplicates, a released-form
    target heading, and, when the root exists, the unowned candidates against
    the sources' released sections and then the history (round 1 repair: a
    release only an unowned archive holds fails naming that archive, the
    section's line and the manual move), and gaps; runs the
    automatic `init` in memory (rules file read, or converted from
    `.changelog.fixes`, or taken from the starter), so a created rules file
    joins the write set. An ordinary run drops the root's unreleased sections
    of other versions and names each, renders a first render's missing
    releases from their tags when the root is missing, and rebuilds the
    target in case 4, keeping an identical section. A revision needs a root,
    refuses while the root holds another version's unreleased section (an
    ordinary run drops it first), renders its release again, composes the
    fresh list under the section's own heading, locates the region with Step
    8's `locate` and replaces only it; the revised section stays a read
    `Section` with its new span, so assembly writes it as it is (round 1
    repair: the generated layout no longer touches the bytes around the
    list). The set is placed, a revision refused
    while a repartition is pending (`check_no_repartition`), assembled and
    checked by Step 7's `check_assembled`.
  - `PlannedWrite(path, action, captured, new)` and planning's own
    `WriteAction` (create, replace, delete): the changed and deleted changelog
    files, the rules file created by the automatic `init`, and the provenance
    record when the run writes or deletes an archive or writes a released
    section, with the baselines of the released sections it writes taken from
    the assembled spans; the deleted archives are filtered out through a set
    built once (round 1 repair). The writes are sorted once by path bytes.
  - `plan_listing(plan)`: one tab-separated line per path in byte order
    (action, path, SHA-256 of the captured and new bytes, or `absent`);
    `plan_digest(plan)` is its SHA-256. `preview_text(plan)` frames the plan's
    `preview` rows between `preview: confirmation needed` and
    `end of preview`: placement's rows, then each other written file in path order
    with what changes in it, then a revision's line differences computed on
    the whole file holding the section. No digest reaches it.
- `tools/release_workflow/changelog/inputs.py` (new, split from `planning.py`
  as the plan's split guidance asks once it passed 550 lines):
  `PlanningContext` (project, configuration, Git port), `ChangelogInputs` and
  `read_inputs(context, *, fresh_settings)`, which reads the settings as
  loaded or `.release.ini` again, `version.txt`, `changelog-header.md`, the
  root and declared archives, the provenance record once, the candidates with
  one status call, the rules file, or `.changelog.fixes` only without it, the
  starter, the history, the reservation and the HEAD commit.
- `tools/release_workflow/changelog/preview_record.py` (new):
  `PreviewRecord(digest, created)` refuses a digest other than 64 lowercase
  hexadecimal characters and a time without offset; `encode_record` writes
  sorted-key JSON with LF lines; `decode_record` refuses with status 2
  anything else and says to preview again.
- `tools/release_workflow/changelog/placement.py`: `preview_lines` split into
  `preview_rows` and `row_lines` (which drops the trailing spaces of a row
  without detail), with `PREVIEW_FIRST` and `PREVIEW_LAST`; its lines are
  unchanged.
- `tools/release_workflow/changelog/__init__.py`: the docstring names the
  three new modules; CRLF kept.
- Tests: `test_changelog_planning/` (20 tdd tests, 31 cases, the round 1
  regression cases included, and 2 property-based tests over the digest),
  `test_changelog_inputs/` (4),
  `test_changelog_preview_record/` (4 tests, 14 cases), one new placement
  test; `changelog_support.py` gains the generated project factory, its
  context, its inputs and a renderer over the fake git-cliff starter.
- `tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py`
  (outside this step, user decision of 2026-12-10): the malformed-reason
  check calls `AuditSession.validate`, the check `pytest_collection_finish`
  runs before any setup, on a stand-in collected session, and the class mark
  joins the module mark in one direct collector-check test, instead of two
  embedded pytest sessions that whole-suite speed walks measured at 0.109 s
  to 0.19 s of CPU against 0.1 s.
- `tests/unit/tools/release_workflow/test_release_tags/test_release_history_tdd.py`
  (Step 1's test, outside this step's file list, user decision of
  2026-12-10): its long mixed history has 30 commits and tags, the snapshot
  on `c15`, instead of 99. The 99-commit case ran the selector once per
  release twice over and cost 0.16 s to 0.27 s of CPU against 0.1 s, failing
  the speed walk and failing alone; at 30 it costs 0.03 s. The selector
  test keeps its own 99-tag case.
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: the Step 10
  section reads Yes, with the five differences from the plan's sketch and
  the test budget change.

Writer notes: `.reviews/a.changelog-management.step10.journal.md` and
`.reviews/a.changelog-management.step10.handoff.md`.

### Change summary for step 10 changelog-management (round 2)

Staged paths (17), grouped in the root `a.commit` from least to most
dependent:

1. `perf(tests): check two audit marks directly`:
   `tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py`
2. `test(release): shorten the long release history`:
   `tests/unit/tools/release_workflow/test_release_tags/test_release_history_tdd.py`
3. `feat(release): share preview rows and their layout`:
   `tools/release_workflow/changelog/placement.py`,
   `tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_placement_tdd.py`
4. `feat(release): encode the changelog preview record`:
   `tools/release_workflow/changelog/preview_record.py`,
   `tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_tdd.py`
5. `feat(release): read a generated plan's inputs once`:
   `tools/release_workflow/changelog/inputs.py`,
   `tests/unit/tools/release_workflow/changelog_support.py`,
   `tests/unit/tools/release_workflow/test_changelog_inputs/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_inputs/test_changelog_inputs_tdd.py`
6. `feat(release): plan a generated changelog run`:
   `tools/release_workflow/changelog/planning.py`,
   `tools/release_workflow/changelog/__init__.py`
7. `test(release): cover plans, digests and previews`:
   `tests/unit/tools/release_workflow/test_changelog_planning/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py`
8. `docs(changelog-management): record step 10 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Groups 1 and 2 change existing tests only; group 3 imports only existing
modules; group 4 imports Step 3's `text`; group 5 imports existing modules
and its test support imports group 5's `inputs` and existing test modules;
group 6 imports groups 3 and 5 and Steps 3 to 8; group 7 imports groups 4 to
6 and the test support. Every commit imports cleanly. Every staged path is
LF in the index except the package `__init__.py`, which was CRLF before this
step and stays so. `commit-plan-check.bat --format json` reports the plan
ready (exit 0). Since round 1, group 1 is new (user decision, after the
speed walk failed three of four times on those two tests) and the bodies of
groups 6 to 8 name the round 1 repairs; no other membership or subject
changed.

### Writer response for step 10 changelog-management (round 2)

Writer response:

All three round 1 findings are accepted and repaired, each with a regression
test through `plan_generated`; no disagreement.

- Revision bytes: the revised section stays a read `Section`
  (`dataclasses.replace(section, span=revised)`) instead of a `NewSection`,
  so `arrange` writes it as it is and never passes it through the generated
  layout. `test_a_revision_keeps_every_byte_around_its_region` checks the
  complete prefix and suffix of the planned root for an interior revision
  with editorial text after the list, a space-only line and extra blank
  lines, and for a final section ending with unterminated editorial text.
- Unowned-only release: with a root, `_check_sources` runs
  `unowned_notices` against the released sections of the sources before
  `check_agreement`, so the failure names the unowned archive, the
  section's line, the missing ownership evidence and the manual move.
  `test_a_release_only_an_unowned_file_holds_is_named_first` covers it with
  an existing root lacking `v0.0.23` and an unowned archive holding it.
- Provenance filtering: `_extra` builds the set of deleted paths once and
  `_record` filters the recorded archives against it.
  `test_a_merge_deletes_both_archives_and_keeps_other_record_entries`
  merges two archives the engine wrote into one: both deleted, the new
  archive recorded, an unrelated entry kept.

Outside the findings, the speed walk failed three of four times on two
untouched tests of the process audit plugin, each starting an embedded
pytest session; on the user's decision they now check the bare mark and the
class mark directly (new first `a.commit` group, see the change summary).

The validation plan's Step 10 section reads Yes again: the missing work
section is removed, the three repairs and their tests are recorded, and the
performance, coverage and feature-integrity conclusions follow the repaired
code. The `a.commit` bodies of the planning, planning-test and validation
groups name the repairs; membership and subjects are unchanged.

### Reviewer focus for step 10 changelog-management (round 2)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-10-round-2 -->

## Round 2 by reviewer - Step 10

- Recorded: 2026-12-10T11:17:21+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 10
- Outcome: answer

### Assessed index identity for step 10 changelog-management (exchange 1) (round 2)

Baseline index tree: be22dfbe6e05e74e003894edb1f309313d0b5bd7

Assessed index tree: 51d115a35acc139ef4435c4a8f29cab7b4bb1756

### Implementation check for step 10 changelog-management (exchange 1) (round 2)

Result:

No. The three round 1 cases now pass static inspection. Revised sections go through verbatim assembly, existing-root checks diagnose the only copy before generic history validation, and deleted-archive membership uses a set. The new tests exercise each through plan_generated. The two audit-test substitutions still assert the specific UsageError and the real-session tests cover collection failure. First-render ownership diagnostics remain incomplete.

Validation plan effects:

Updated only the Step 10 analysis, missing work, performance description and diagnostic assessment. The validation entry records the missing-root case separately from the repaired existing-root case.

### Pre-repair mandatory checks and coverage for step 10 changelog-management (exchange 1) (round 2)

The independently captured tree matched the request. The writer reports 9,622 passing tests, 42 affected tests green and 100% measured coverage over tools. Static inspection identified a missing first-render assertion. The reviewer did not repeat the walk or measure coverage.

### Resolved validation set and sources for step 10 changelog-management (exchange 1) (round 2)

`ghog day --full=speed --whole-suite` from the project. The bound whole-suite scope fingerprint matches the request.

### Resolver drift and direction for step 10 changelog-management (exchange 1) (round 2)

The current resolver returned the same command and source as the request.

### Repository state around validation for step 10 changelog-management (exchange 1) (round 2)

The validation-state comparison was clean before the reviewer edited the Step 10 entry. The final comparison identified only the validation plan and its staged index update. The umbrella digest matched. Baseline `be22dfbe6e05e74e003894edb1f309313d0b5bd7`, assessed tree `51d115a35acc139ef4435c4a8f29cab7b4bb1756`. The CRLF-aware staged whitespace check passed.

### Repair inventory for step 10 changelog-management (exchange 1) (round 2)

Repairs made:

- Review metadata only. Staged the attributable Step 10 validation-plan patch. The reviewer made no substantive repairs.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`
- `tests/unit/tools/release_workflow/changelog_support.py`
- `tests/unit/tools/release_workflow/test_changelog_inputs/__init__.py`
- `tests/unit/tools/release_workflow/test_changelog_inputs/test_changelog_inputs_tdd.py`
- `tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_placement_tdd.py`
- `tests/unit/tools/release_workflow/test_changelog_planning/__init__.py`
- `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py`
- `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py`
- `tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py`
- `tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_tdd.py`
- `tests/unit/tools/release_workflow/test_release_tags/test_release_history_tdd.py`
- `tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py`
- `tools/release_workflow/changelog/__init__.py`
- `tools/release_workflow/changelog/inputs.py`
- `tools/release_workflow/changelog/placement.py`
- `tools/release_workflow/changelog/planning.py`
- `tools/release_workflow/changelog/preview_record.py`

### Commit plan assessment for step 10 changelog-management (exchange 1) (round 2)

The independent checker returned `valid`, ready `true`, exit 0 and zero diagnostics on receipt and after the validation update. The eight groups account for all 17 staged paths in dependency order.

1. `perf(tests): check two audit marks directly` covers `tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py`.
2. `test(release): shorten the long release history` covers `tests/unit/tools/release_workflow/test_release_tags/test_release_history_tdd.py`.
3. `feat(release): share preview rows and their layout` covers `tools/release_workflow/changelog/placement.py`, `tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_placement_tdd.py`.
4. `feat(release): encode the changelog preview record` covers `tools/release_workflow/changelog/preview_record.py`, `tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_tdd.py`.
5. `feat(release): read a generated plan's inputs once` covers `tools/release_workflow/changelog/inputs.py`, `tests/unit/tools/release_workflow/changelog_support.py`, `tests/unit/tools/release_workflow/test_changelog_inputs/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_inputs/test_changelog_inputs_tdd.py`.
6. `feat(release): plan a generated changelog run` covers `tools/release_workflow/changelog/planning.py`, `tools/release_workflow/changelog/__init__.py`.
7. `test(release): cover plans, digests and previews` covers `tests/unit/tools/release_workflow/test_changelog_planning/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py`.
8. `docs(changelog-management): record step 10 validation` covers `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`.

The received grouping and subjects are accurate. Refresh the validation commit body with the outcome of the next repair.

### Findings and boundaries for step 10 changelog-management (exchange 1) (round 2)

Unresolved findings:

- When the root is absent and an unowned archive contains the sole on-disk copy of a tagged release, `_check_sources` at planning.py:285 skips the ownership check. `_first_render` at line 327 creates a replacement in memory. `_notices` at line 461 then reports a duplicate in the planned destination and advises deleting one by hand. That destination has never been written. Following the advice could discard the only copy of editorial changes. This conflicts with the manual-move remedy in the design and requirement Q12.

Boundary-crossing work:

- The request records user decisions for the two test-budget changes outside the original Step 10 file list. The open ownership diagnostic is within Step 10.

### Writer instructions for step 10 changelog-management (exchange 1) (round 2)

Check unowned archives against actual source sections before first rendering any missing release. Cover an absent root and one unowned archive holding an eligible release. Assert the archive path, section line, ownership explanation, manual move and zero renderer calls. Preserve the existing-root, true-duplicate and benign-unowned cases. Update Step 10 validation and submit the repaired tree.

### Decision rationale for step 10 changelog-management (exchange 1) (round 2)

Identity, staged attribution and the mechanical commit plan passed. The writer's green run covers the reported scope. Completeness, static test coverage of the ownership remedy and the absence-of-findings check fail on first render. Changes requested.

### Final reviewer decision for step 10 changelog-management (exchange 1) (round 2)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-10-round-2 -->

## Round 3 by requestor - Step 10

- Recorded: 2026-12-10T11:26:43+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 10
- Outcome: request

### Review identity for step 10 changelog-management (round 3)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 10
Review round: 3

### Code review evidence for step 10 changelog-management (round 3)

request_index_tree: 169296dea1664029e50d3b8eb3b0a2e76822c1da
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: perf(tests): check two audit marks directly
group 1 path: tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py
group 2: test(release): shorten the long release history
group 2 path: tests/unit/tools/release_workflow/test_release_tags/test_release_history_tdd.py
group 3: feat(release): share preview rows and their layout
group 3 path: tools/release_workflow/changelog/placement.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_placement_tdd.py
group 4: feat(release): encode the changelog preview record
group 4 path: tools/release_workflow/changelog/preview_record.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_tdd.py
group 5: feat(release): read a generated plan's inputs once
group 5 path: tools/release_workflow/changelog/inputs.py
group 5 path: tests/unit/tools/release_workflow/changelog_support.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_inputs/__init__.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_inputs/test_changelog_inputs_tdd.py
group 6: feat(release): plan a generated changelog run
group 6 path: tools/release_workflow/changelog/planning.py
group 6 path: tools/release_workflow/changelog/__init__.py
group 7: test(release): cover plans, digests and previews
group 7 path: tests/unit/tools/release_workflow/test_changelog_planning/__init__.py
group 7 path: tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py
group 7 path: tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py
group 8: docs(changelog-management): record step 10 validation
group 8 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/changelog_support.py
staged path: tests/unit/tools/release_workflow/test_changelog_inputs/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_inputs/test_changelog_inputs_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_placement_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_planning/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py
staged path: tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_tdd.py
staged path: tests/unit/tools/release_workflow/test_release_tags/test_release_history_tdd.py
staged path: tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py
staged path: tools/release_workflow/changelog/__init__.py
staged path: tools/release_workflow/changelog/inputs.py
staged path: tools/release_workflow/changelog/placement.py
staged path: tools/release_workflow/changelog/planning.py
staged path: tools/release_workflow/changelog/preview_record.py
```

### Validation scope for step 10 changelog-management (round 3)

Validation scope: the whole suite.

### Requestor assessment for step 10 changelog-management (round 3)

Step 10 is fully implemented: every deliverable the plan lists for it is in the
staged work, the round 1 and round 2 findings are repaired with regression
tests, and the validation plan's Step 10 section reads Yes again with its
evidence, the repairs and the five differences from the plan's sketch.

- Tests: `ghog day --full=speed --whole-suite`, the speed level of the
  command `pw scope day` resolves for this effort, reports 9625 tests
  passing, coverage 100 over `tools`, no duration outlier and no exclusion
  (`exit=0`, `proof=speed`) on the staged tree, check and the 36 affected
  tests green in the same walk. Before it, `ghog single` on
  `test_changelog_planning`, `test_changelog_preview_record`,
  `test_changelog_inputs` and `test_changelog_placement` passed 108 tests
  with exit 0.
- Round 2 repair: the unowned check against the source sections runs before
  any render with or without a root, so without a root a release only an
  unowned archive holds fails naming that archive, the section's line, the
  missing ownership evidence and the manual move, with no renderer call,
  instead of a first render recreating it and a notice asking to delete a
  copy. The tests also keep the existing-root case, a true unowned
  duplicate (delete one copy) and a benign unowned file (kept with a
  notice).
- Round 1 repairs: a revision keeps every byte around its region (interior
  with editorial text, a space-only line and extra blank lines; final with
  an unterminated last line); with a root, a release only an unowned archive
  holds fails naming that archive, the section's line and the manual move;
  the deleted archives are filtered from the record through one set, checked
  by a merge deleting two archives the engine wrote and keeping an unrelated
  record entry.
- Test budget (user decisions): Step 1's history test checks its long mixed
  history over 30 commits instead of 99, at 0.03 s of CPU instead of 0.16 s
  to 0.27 s; the selector test keeps its 99-tag case. The process audit
  plugin's malformed-reason and class-mark checks no longer start an
  embedded pytest session (0.109 s to 0.19 s in whole-suite walks, failing
  three of four): the bare mark fails `AuditSession.validate` on a stand-in
  collected session and the class mark the collector check, at 0.03 s and
  less; real sessions in that file still prove the wiring. No exclusion was
  added.
- Plan-named tests: two runs on unchanged inputs give equal plans and
  digests with the notes once; a hash-bearing unreleased heading is
  replaced; another version's unreleased section is dropped and named; the
  listing has one tab-separated line per path in byte order with `absent`;
  the automatic `init` converts `.changelog.fixes` or takes the starter and
  joins the write set; a rerun on the tagged HEAD with the rules file present
  plans nothing; the preview starts with `preview: confirmation needed`,
  ends with `end of preview` and holds no digest;
  `test_real_request_gives_preview_bytes` plans a non-interactive split with
  the fake starter, checks the complete preview bytes, encodes and decodes
  the record of its digest, and reads the import statements of `planning.py`
  and `inputs.py` with `ast`; the property-based tests show the digest
  independent of the order of the writes and changed by any byte of any
  side; the preview record round-trips and holds only the digest and its
  time.
- Completion greps: `rg -n 'transition|operation_lock|managed_files'` on
  `planning.py`, `preview_record.py` and `inputs.py` finds nothing;
  `rg -n 'digest' planning.py` shows no digest in `preview_text`.
- Static checks: ruff, pyright strict and radon (grade B or better) are clean
  on the changed modules and tests; markdown-check and cSpell report nothing
  on the changed validation plan.
- Coverage: pytest-cov on the four test folders, 108 tests, measures 100% of
  the lines and branches of `planning.py`, `inputs.py`, `preview_record.py`
  and `placement.py`, with no pragma.
- Architecture: `plan_generated`, `plan_listing`, `plan_digest`,
  `preview_text` and the record functions take values and return values or
  raise; the renderer is passed in; only `read_inputs` reads, through
  `FileView`, the configuration reader, the shared tag selector and the Git
  context passed in. No module imports a lock, write or git-cliff module.
- Performance: each input is read once and each source parsed once; one
  render per missing release, one for the target or the revised release;
  the unowned files are checked once against one dictionary of the sources'
  released sections; the record filters against a set of deleted paths; the
  only new sort is the write set by path, bounded by the number of files.
- Feature integrity: `preview_lines` prints the same lines; nothing calls
  planning before Steps 11 and 13.
- Line counts: `planning.py` 549 (advisory 490), `inputs.py` 130,
  `preview_record.py` 93 (advisory 50), `placement.py` 549; the planning
  tests 485 and 76 lines, above their estimates for the revision, refusal,
  case 1 and round 1 and 2 cases.

### Implementation report for step 10 changelog-management (round 3)

Step 10 assembles Steps 3 to 9 into one generated plan: the complete write set
with its digest, a preview without digest, and the bytes of the private preview
record. Planning reads no file, starts no process, takes no lock and writes
nothing; only `inputs.read_inputs` reads. No command reaches these modules yet:
Step 11's transition and Step 13's commands wire them in.

- `tools/release_workflow/changelog/planning.py` (new):
  - `ChangelogRequest(version, lines, accept, interactive)`: `version` is the
    version the operation token names, `None` for no token or `latest`;
    `lines` is the `--commit-list-lines` region. Planning decides what the
    version means from `version.txt` and the tags: an eligible release HEAD
    reaches asks for its revision, the `version.txt` version tagged on HEAD
    included (case 1); otherwise the `version.txt` version renders as usual;
    any other version fails with status 2 naming both choices; a region
    without a revision fails too. The plan's `revision` field is left out: one
    typed version cannot fill two fields, and the field would repeat
    planning's own decision (user decision, recorded in the validation plan).
  - `plan_generated(inputs, request, renderer)`: refuses curated mode,
    classifies the version and applies Step 4's `refusal` except to a
    revision; parses the root, the declared archives and the obsolete
    archives the engine owns in the root's line ending, with Step 3's preamble
    checks and Step 7's candidate check; checks duplicates, a released-form
    target heading, the unowned candidates against the sources' released
    sections before any render, with or without a root (round 1 and 2
    repairs: a release only an unowned archive holds fails naming that
    archive, the section's line and the manual move, never recreated by a
    first render), then the history when the root exists, and gaps; runs the
    automatic `init` in memory (rules file read, or converted from
    `.changelog.fixes`, or taken from the starter), so a created rules file
    joins the write set. An ordinary run drops the root's unreleased sections
    of other versions and names each, renders a first render's missing
    releases from their tags when the root is missing, and rebuilds the
    target in case 4, keeping an identical section. A revision needs a root,
    refuses while the root holds another version's unreleased section (an
    ordinary run drops it first), renders its release again, composes the
    fresh list under the section's own heading, locates the region with Step
    8's `locate` and replaces only it; the revised section stays a read
    `Section` with its new span, so assembly writes it as it is (round 1
    repair: the generated layout no longer touches the bytes around the
    list). The set is placed, a revision refused
    while a repartition is pending (`check_no_repartition`), assembled and
    checked by Step 7's `check_assembled`.
  - `PlannedWrite(path, action, captured, new)` and planning's own
    `WriteAction` (create, replace, delete): the changed and deleted changelog
    files, the rules file created by the automatic `init`, and the provenance
    record when the run writes or deletes an archive or writes a released
    section, with the baselines of the released sections it writes taken from
    the assembled spans; the deleted archives are filtered out through a set
    built once (round 1 repair). The writes are sorted once by path bytes.
  - `plan_listing(plan)`: one tab-separated line per path in byte order
    (action, path, SHA-256 of the captured and new bytes, or `absent`);
    `plan_digest(plan)` is its SHA-256. `preview_text(plan)` frames the plan's
    `preview` rows between `preview: confirmation needed` and
    `end of preview`: placement's rows, then each other written file in path order
    with what changes in it, then a revision's line differences computed on
    the whole file holding the section. No digest reaches it.
- `tools/release_workflow/changelog/inputs.py` (new, split from `planning.py`
  as the plan's split guidance asks once it passed 550 lines):
  `PlanningContext` (project, configuration, Git port), `ChangelogInputs` and
  `read_inputs(context, *, fresh_settings)`, which reads the settings as
  loaded or `.release.ini` again, `version.txt`, `changelog-header.md`, the
  root and declared archives, the provenance record once, the candidates with
  one status call, the rules file, or `.changelog.fixes` only without it, the
  starter, the history, the reservation and the HEAD commit.
- `tools/release_workflow/changelog/preview_record.py` (new):
  `PreviewRecord(digest, created)` refuses a digest other than 64 lowercase
  hexadecimal characters and a time without offset; `encode_record` writes
  sorted-key JSON with LF lines; `decode_record` refuses with status 2
  anything else and says to preview again.
- `tools/release_workflow/changelog/placement.py`: `preview_lines` split into
  `preview_rows` and `row_lines` (which drops the trailing spaces of a row
  without detail), with `PREVIEW_FIRST` and `PREVIEW_LAST`; its lines are
  unchanged.
- `tools/release_workflow/changelog/__init__.py`: the docstring names the
  three new modules; CRLF kept.
- Tests: `test_changelog_planning/` (22 tdd tests, 34 cases, the round 1
  and round 2 regression cases included, and 2 property-based tests over
  the digest),
  `test_changelog_inputs/` (4),
  `test_changelog_preview_record/` (4 tests, 14 cases), one new placement
  test; `changelog_support.py` gains the generated project factory, its
  context, its inputs and a renderer over the fake git-cliff starter.
- `tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py`
  (outside this step, user decision of 2026-12-10): the malformed-reason
  check calls `AuditSession.validate`, the check `pytest_collection_finish`
  runs before any setup, on a stand-in collected session, and the class mark
  joins the module mark in one direct collector-check test, instead of two
  embedded pytest sessions that whole-suite speed walks measured at 0.109 s
  to 0.19 s of CPU against 0.1 s.
- `tests/unit/tools/release_workflow/test_release_tags/test_release_history_tdd.py`
  (Step 1's test, outside this step's file list, user decision of
  2026-12-10): its long mixed history has 30 commits and tags, the snapshot
  on `c15`, instead of 99. The 99-commit case ran the selector once per
  release twice over and cost 0.16 s to 0.27 s of CPU against 0.1 s, failing
  the speed walk and failing alone; at 30 it costs 0.03 s. The selector
  test keeps its own 99-tag case.
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: the Step 10
  section reads Yes, with the five differences from the plan's sketch and
  the test budget change.

Writer notes: `.reviews/a.changelog-management.step10.journal.md` and
`.reviews/a.changelog-management.step10.handoff.md`.

### Change summary for step 10 changelog-management (round 3)

Staged paths (17), grouped in the root `a.commit` from least to most
dependent:

1. `perf(tests): check two audit marks directly`:
   `tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py`
2. `test(release): shorten the long release history`:
   `tests/unit/tools/release_workflow/test_release_tags/test_release_history_tdd.py`
3. `feat(release): share preview rows and their layout`:
   `tools/release_workflow/changelog/placement.py`,
   `tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_placement_tdd.py`
4. `feat(release): encode the changelog preview record`:
   `tools/release_workflow/changelog/preview_record.py`,
   `tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_tdd.py`
5. `feat(release): read a generated plan's inputs once`:
   `tools/release_workflow/changelog/inputs.py`,
   `tests/unit/tools/release_workflow/changelog_support.py`,
   `tests/unit/tools/release_workflow/test_changelog_inputs/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_inputs/test_changelog_inputs_tdd.py`
6. `feat(release): plan a generated changelog run`:
   `tools/release_workflow/changelog/planning.py`,
   `tools/release_workflow/changelog/__init__.py`
7. `test(release): cover plans, digests and previews`:
   `tests/unit/tools/release_workflow/test_changelog_planning/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py`
8. `docs(changelog-management): record step 10 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Groups 1 and 2 change existing tests only; group 3 imports only existing
modules; group 4 imports Step 3's `text`; group 5 imports existing modules
and its test support imports group 5's `inputs` and existing test modules;
group 6 imports groups 3 and 5 and Steps 3 to 8; group 7 imports groups 4 to
6 and the test support. Every commit imports cleanly. Every staged path is
LF in the index except the package `__init__.py`, which was CRLF before this
step and stays so. `commit-plan-check.bat --format json` reports the plan
ready (exit 0). Since round 2, membership, order and subjects are
unchanged; the bodies of groups 6 to 8 now also name the round 2 repair.

### Writer response for step 10 changelog-management (round 3)

Writer response:

The round 2 finding is accepted and repaired; no disagreement.

- First render and unowned archives: `_check_sources` now builds the map of
  the sources' released sections and runs `unowned_notices` against it with
  or without a root, before any render; only `check_agreement` stays behind
  the root test. Without a root, a release only an unowned archive holds
  fails naming that archive, the section's line, the missing ownership
  evidence and the manual move, so no first render recreates it and no
  notice asks to delete a copy.
- Tests through `plan_generated`:
  `test_a_release_only_an_unowned_file_holds_is_named_before_any_render`
  runs with a root and without one, asserting the archive path, line 5,
  the ownership explanation, the manual move and an empty list of renderer
  requests; `test_an_unowned_copy_of_a_held_release_asks_to_delete_one`
  keeps the true duplicate case; `test_an_unowned_file_holding_no_release_is_kept_with_a_notice`
  keeps the benign case.

The validation plan's Step 10 section reads Yes again: its missing work
section is removed, the round 2 repair and tests are recorded, and the
performance and diagnostics text follows the repaired order. The `a.commit`
bodies of groups 6 to 8 name the repair; membership and subjects are
unchanged.

### Reviewer focus for step 10 changelog-management (round 3)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-10-round-3 -->

## Round 3 by reviewer - Step 10

- Recorded: 2026-12-10T11:30:09+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 10
- Outcome: answer

### Assessed index identity for step 10 changelog-management (exchange 1) (round 3)

Baseline index tree: 169296dea1664029e50d3b8eb3b0a2e76822c1da

Assessed index tree: 169296dea1664029e50d3b8eb3b0a2e76822c1da

### Implementation check for step 10 changelog-management (exchange 1) (round 3)

Result:

Yes. Step 10 produces a deterministic write set, digest, preview and record. The first-render repair checks ownership against released sections already on disk before rendering missing history. With and without a root, the entry-point regression asserts the path, line, manual-move remedy and zero renderer requests. Adjacent tests distinguish genuine duplicate copies from benign unowned files. The earlier byte-preservation and provenance repairs remain covered.

Validation plan effects:

The staged Step 10 Yes entry accurately describes the repair, its two ownership checks, regression cases and validation evidence. No reviewer edit was needed.

### Pre-repair mandatory checks and coverage for step 10 changelog-management (exchange 1) (round 3)

The writer reports 9,625 tests passing, 36 affected tests green, 100% measured coverage over tools, and no duration exclusions or outliers. The writer also reports full line and branch coverage of the four changed changelog modules across 108 focused cases. Reviewer evidence consists of the staged source, assertions, bound scope and independent checker and resolver results.

### Resolved validation set and sources for step 10 changelog-management (exchange 1) (round 3)

`ghog day --full=speed --whole-suite` from the project. The whole-suite fingerprint matches the request.

### Resolver drift and direction for step 10 changelog-management (exchange 1) (round 3)

The current resolver returned the same command and source as the request.

### Repository state around validation for step 10 changelog-management (exchange 1) (round 3)

The baseline and assessed index trees both equal `169296dea1664029e50d3b8eb3b0a2e76822c1da`. The validation-state comparison found no changed paths and the umbrella digest matched. The staged diff passed the whitespace check with CRLF recognized.

### Repair inventory for step 10 changelog-management (exchange 1) (round 3)

Repairs made:

- None. The writer supplied the implementation and test repairs before this round.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`
- `tests/unit/tools/release_workflow/changelog_support.py`
- `tests/unit/tools/release_workflow/test_changelog_inputs/__init__.py`
- `tests/unit/tools/release_workflow/test_changelog_inputs/test_changelog_inputs_tdd.py`
- `tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_placement_tdd.py`
- `tests/unit/tools/release_workflow/test_changelog_planning/__init__.py`
- `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py`
- `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py`
- `tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py`
- `tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_tdd.py`
- `tests/unit/tools/release_workflow/test_release_tags/test_release_history_tdd.py`
- `tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py`
- `tools/release_workflow/changelog/__init__.py`
- `tools/release_workflow/changelog/inputs.py`
- `tools/release_workflow/changelog/placement.py`
- `tools/release_workflow/changelog/planning.py`
- `tools/release_workflow/changelog/preview_record.py`

### Commit plan assessment for step 10 changelog-management (exchange 1) (round 3)

The independent checker returned `valid`, ready `true`, exit 0 and zero diagnostics. The eight groups account for the 17 staged paths. Their membership, subjects and dependency order fit the changes.

1. `perf(tests): check two audit marks directly` covers `tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py`.
2. `test(release): shorten the long release history` covers `tests/unit/tools/release_workflow/test_release_tags/test_release_history_tdd.py`.
3. `feat(release): share preview rows and their layout` covers `tools/release_workflow/changelog/placement.py`, `tests/unit/tools/release_workflow/test_changelog_placement/test_changelog_placement_tdd.py`.
4. `feat(release): encode the changelog preview record` covers `tools/release_workflow/changelog/preview_record.py`, `tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_tdd.py`.
5. `feat(release): read a generated plan's inputs once` covers `tools/release_workflow/changelog/inputs.py`, `tests/unit/tools/release_workflow/changelog_support.py`, `tests/unit/tools/release_workflow/test_changelog_inputs/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_inputs/test_changelog_inputs_tdd.py`.
6. `feat(release): plan a generated changelog run` covers `tools/release_workflow/changelog/planning.py`, `tools/release_workflow/changelog/__init__.py`.
7. `test(release): cover plans, digests and previews` covers `tests/unit/tools/release_workflow/test_changelog_planning/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py`.
8. `docs(changelog-management): record step 10 validation` covers `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`.

### Findings and boundaries for step 10 changelog-management (exchange 1) (round 3)

Unresolved findings: None.

Boundary-crossing work: None.

### Writer instructions for step 10 changelog-management (exchange 1) (round 3)

The staged tree is ready for the human commit decision.

### Decision rationale for step 10 changelog-management (exchange 1) (round 3)

All six readiness checks pass. The request identity and tree agree, Step 10 meets its acceptance criteria, the writer's validation and the static coverage review support the result, the staged changes are attributable, all carried findings are resolved, and the commit plan is accurate. The recommendation is advisory.

### Final reviewer decision for step 10 changelog-management (exchange 1) (round 3)

Decision: commit-ready (advisory). The evidence floor is complete, but this recommendation does not authorize a commit; authority remains at the durable human gate.

<!-- review-entry-id: answer-step-10-round-3 -->

## Round 3 by human - Step 10 - human-confirmation

- Recorded: 2026-12-10T14:17:06+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 10
- Outcome: human-confirmation

Human choice: Commit
Outcome: continue-owning-workflow

<!-- review-entry-id: human-confirmation-round-3 -->

## Round 1 by requestor - Step 11

- Recorded: 2026-12-10T17:15:49+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Implementation step: 11
- Outcome: request

### Review identity for step 11 changelog-management (round 1)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 11
Review round: 1

### Code review evidence for step 11 changelog-management (round 1)

request_index_tree: d7ecfc6f3edd617d9101e56f0f7dc60e095a5770
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: perf(tests): check fixture declarations directly
group 1 path: tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py
group 2: feat(release): rebind a changelog renderer
group 2 path: tools/release_workflow/changelog/render.py
group 2 path: tests/unit/tools/release_workflow/test_changelog_render/test_changelog_render_tdd.py
group 3: feat(release): plan the released heading at release
group 3 path: tools/release_workflow/changelog/planning.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py
group 4: feat(release): store the changelog preview record
group 4 path: tools/release_workflow/changelog/preview_record.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_store_tdd.py
group 5: feat(release): confirm and write a changelog plan
group 5 path: tools/release_workflow/changelog/transition.py
group 5 path: tools/release_workflow/changelog/__init__.py
group 6: test(release): cover the changelog transition
group 6 path: tests/unit/tools/release_workflow/changelog_support.py
group 6 path: tests/unit/tools/release_workflow/changelog_transition_support.py
group 6 path: tests/unit/tools/release_workflow/test_changelog_transition/__init__.py
group 6 path: tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_transition_tdd.py
group 6 path: tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_acceptance_flow_tdd.py
group 6 path: tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_lifecycle_tdd.py
group 7: docs(changelog-management): record step 11 validation
group 7 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/changelog_support.py
staged path: tests/unit/tools/release_workflow/changelog_transition_support.py
staged path: tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_store_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_render/test_changelog_render_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_transition/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_acceptance_flow_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_lifecycle_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_transition_tdd.py
staged path: tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py
staged path: tools/release_workflow/changelog/__init__.py
staged path: tools/release_workflow/changelog/planning.py
staged path: tools/release_workflow/changelog/preview_record.py
staged path: tools/release_workflow/changelog/render.py
staged path: tools/release_workflow/changelog/transition.py
```

### Validation scope for step 11 changelog-management (round 1)

Validation scope: the whole suite.

### Requestor assessment for step 11 changelog-management (round 1)

Step 11 is fully implemented: every deliverable the plan lists for it is in the
staged work, and the validation plan's Step 11 section records it with its
evidence and the six differences from the plan's sketch.

- Tests: `ghog day --full=speed --whole-suite`, the speed level of the
  command `pw scope day` resolves for this effort, reports 9672 tests
  passing, coverage 100 over `tools`, no duration outlier and no exclusion
  (`exit=0`, `proof=speed`), check and the 42 affected tests green, on the
  staged tree. Before it, `ghog day --whole-suite`, the command
  `pw scope day` prints, reported `exit=0` with check and 596 affected tests
  green; `ghog single` on `test_changelog_transition`,
  `test_changelog_preview_record`, `test_managed_transition` and
  `test_operation_lock` (the plan's readiness run) and on
  `test_changelog_planning` and `test_changelog_render` passed. Every new
  test measures 0.047 s of CPU or less; no exclusion was added.
- Test budget: an earlier speed walk on a loaded machine (1 h 34 min against
  4.5 min for the green one) failed only on two unused-fixture declaration cases of
  `test_audit_declarations_tdd.py`, outside this step, at 0.44 and 0.55 s of
  CPU against the 0.25 s band top; alone they cost 0.03 s or less. As Step 10
  did for the mark checks of the same file (a user decision then), the six
  cases now call the declaration check directly on a decorated stand-in
  fixture, at 0.016 s or less; real sessions in that file still prove that
  an invalid declaration stops every test.
- Plan-named tests: the store keeps a later record, replaces an earlier or
  damaged one and removes only for its digest; the flow tests check with the
  lock record present on every record change. An ordinary refresh
  provisions once and renders once; the write order follows the design's
  classes; a failure after the first write restores the set with the rules
  file `init` created; a cleanup failure after the boundary keeps the
  writes; an empty plan under another lock is status 1. The acceptance flow
  covers every case the plan names, including
  `test_renamed_group_between_passes_stops` and
  `test_comment_edit_between_passes_keeps_confirmation`, and redirected stdin
  through `invocation.create_context(stdin_console=False)`, whose policy
  never calls `confirm`. The lifecycle tests cover the released heading and
  write set, the pending repartition, apply under a held lock with a lock
  factory that fails on any acquisition, the kept evidence and restore
  handle, three refusals before any write, and the read-only entry points.
- Repair found by the tests: a first record where `docs/` does not exist
  failed and was restored, because the shared transition creates no folder;
  missing folders of created files are now created before the transition,
  with a regression test.
- Completion grep: `rg -n 'print\(|sys\.stdout' tools/release_workflow/changelog`
  finds nothing.
- Static checks: ruff, pyright strict and radon (grade B or better) are clean
  on the changed modules and tests; markdownlint and cSpell report nothing
  on the changed validation plan.
- Coverage: pytest-cov on the four test folders measures 100% of the lines
  of `transition.py`, `preview_record.py`, `planning.py` and `render.py`,
  with no pragma.
- Architecture: the transition composes the domain modules with injected
  ports (git-cliff starter, `confirm`, `TransitionPorts`) and prints
  nothing; only the standalone flow takes and releases the lock; item 5's
  apply only verifies the lock it is given. Planning and inputs still import
  no lock or write module.
- Performance: both passes share one render cache, so unchanged inputs
  render once; the second read is the design's fresh read; the only new
  sort ranks the write set, bounded by the number of files.
- Feature integrity: planning and rendering behave as before without the new
  arguments; nothing calls the transition before Step 13.
- Line counts: `transition.py` 431 (advisory 400), `preview_record.py` 156,
  `planning.py` 559 (over the 550 advisory, under the 650 ceiling); the new
  test files 100, 235, 370 and 172 lines, each under its estimate.

### Implementation report for step 11 changelog-management (round 1)

Step 11 confirms, locks, plans again and writes Step 10's generated plan
through the shared recoverable transition, keeps the preview record under the
operation lock, and gives item 5's release lifecycle its four entry points.
Nothing prints: `run_changelog` returns a result that Step 13's command will
render. No command reaches the transition yet.

- `tools/release_workflow/changelog/transition.py` (new):
  - `ChangelogContext` is a protocol: planning's `project`, `configuration`
    and `git`, plus `artifacts` and `non_interactive`; `InvocationContext`
    fits it. `ChangelogPorts(starter, confirm, transition)` holds the
    git-cliff starter, the prompt that shows a preview and answers yes or
    no, and the shared `TransitionPorts`.
    `ChangelogResult(status, written, preview, notices, diagnostics)` is
    what a run ends with.
  - `run_changelog(context, request, ports)`: the first pass provisions
    git-cliff once (the preflight), reads the inputs, validates the project
    `cliff.toml` or the default for the preflight's pin, copies it privately
    and plans with no lock. A status 2 failure of that pass holds the lock
    briefly when the artifact home exists, so leftover evidence of either
    domain (status 2) or another operation's lock (status 1) replaces it.
  - A plan that needs confirmation where no prompt is possible (the
    context's `non_interactive`, or a request that is not interactive)
    prepares the home, holds the lock, checks the evidence, writes the
    record of its digest and returns status 1 with the preview. An
    interactive run reconciles the same way, releases the lock, then calls
    `confirm` with the preview text; a no is status 1 with nothing written.
  - Every run that goes on prepares the home and takes the lock, an empty
    plan included, so contention is status 1 and never `unchanged`. It
    removes completed standalone residue with a notice; other evidence
    stops it with status 2. Under the lock, `--accept` reads the record
    (none: status 1, saying to preview first); the second pass reads
    `.release.ini` again, validates and copies `cliff.toml` again, rebinds
    the renderer to that copy and reuses every render whose range,
    configuration bytes and pin are unchanged. A confirmed plan (a yes, or
    the remembered digest for `--accept`) is written only when the second
    plan has that digest; otherwise status 1 with the new preview, which an
    `--accept` run remembers. A plan that needed no confirmation forgets any
    record and is written, unless it now needs one (status 1, its preview,
    remembered when no prompt is possible). `--accept` on a run with nothing
    to confirm adds a notice.
  - `ordered_writes(root, plan)` ranks created archives, replaced archives,
    the root, the rules file, the provenance record and deleted archives,
    each class in the plan's byte order, and maps planning's `WriteAction`
    to the shared `FileAction` by value. Missing folders of created files,
    such as `docs/` for a first record, are created through
    `managed_files.prepare_directory` before `apply_writes`, which runs
    under the owner `standalone` with the changelog domain's messages; after
    the completion boundary the record of the applied digest is removed.
  - A lock release failure after an unchanged plan raises a
    `TransitionError` with status 1; after a write it is status 1 with the
    files kept; after a remembered preview, status 1 with the record kept.
  - Item 5:
    `plan_release_changelog(context, *, version, release_date, ports)`
    plans with the captured date and fails with status 2 and the
    preview on a pending repartition;
    `apply_release_changelog(context, plan, *, version, lifecycle, ports)`
    refuses a standalone or empty transaction (status 2) and a lock not held
    for this project (status 1), never acquires or releases the lock, checks
    evidence under the transaction, writes in the same order and returns
    the `ManagedResult` with its restore handle, the evidence kept
    `complete`; `validate_curated_release(context, version)` and
    `release_rules(context)` only read.
- `tools/release_workflow/changelog/preview_record.py`: `read_record`,
  `write_record(..., replace)` and `remove_record(..., digest, remove)` in
  the prepared artifact home. A write reads the record again and keeps one
  created later, replacing an earlier or undecodable one; a removal reads it
  again and removes only a record holding the digest, or any record for
  `None`. The path is authorized by `managed_files.authorize_write`; the
  callers hold the lock and pass the transition's ports.
- `tools/release_workflow/changelog/planning.py`:
  `ChangelogRequest.release_date` (default `None`); when it is set, the
  target section gets `released_heading(version, date, title)` and its
  record baseline, and the assembly is checked at release. The file is 559
  lines, over the 550 advisory and under the 650 ceiling.
- `tools/release_workflow/changelog/render.py`:
  `Renderer.rebound(path, config)` returns a renderer over the new copy and
  bytes, sharing the
  starter, cache and pin; an unused preflight moves to it, so only the
  latest renderer closes it.
- `tools/release_workflow/changelog/__init__.py`: the docstring names the
  transition and the record store; CRLF line endings kept.
- Tests: `changelog_support.transition_context` places a project in the
  sandbox's repository `A`, whose artifact home Git can prepare;
  `changelog_transition_support.py` holds the projects (`linked_project` is
  the cheapest repartition, a root link to an archive no longer declared),
  ports over the managed-write recorder, the `Prompt` fake, a lock whose
  release fails and the record reader. `test_changelog_transition/` holds
  the transition, acceptance flow and lifecycle tests;
  `test_changelog_preview_record_store_tdd.py` the store; one test each in
  the render and planning folders covers `rebound` and the release date.
- `tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py`
  (outside this step's file list): the six unused-fixture declaration cases
  build each declaration on a decorated stand-in fixture and call
  `AuditSession._declarations` with a fixture index, instead of starting an
  embedded pytest session each; a loaded speed walk had measured two of
  them over the CPU band.
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: Step 11
  reads Yes with six differences from the plan's sketch: `release_date`,
  `Renderer.rebound`, the store's ports, the entry points' extra
  parameters, the named port and result shapes, and the folder creation;
  a test budget note; its opening summary lists Steps 1 to 11 as
  implemented.

Writer notes: `.reviews/a.changelog-management.step11.journal.md` and
`.reviews/a.changelog-management.step11.handoff.md`.

### Change summary for step 11 changelog-management (round 1)

Staged paths (17), grouped in the root `a.commit` from least to most
dependent:

1. `perf(tests): check fixture declarations directly`:
   `tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py`
2. `feat(release): rebind a changelog renderer`:
   `tools/release_workflow/changelog/render.py`,
   `tests/unit/tools/release_workflow/test_changelog_render/test_changelog_render_tdd.py`
3. `feat(release): plan the released heading at release`:
   `tools/release_workflow/changelog/planning.py`,
   `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py`
4. `feat(release): store the changelog preview record`:
   `tools/release_workflow/changelog/preview_record.py`,
   `tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_store_tdd.py`
5. `feat(release): confirm and write a changelog plan`:
   `tools/release_workflow/changelog/transition.py`,
   `tools/release_workflow/changelog/__init__.py`
6. `test(release): cover the changelog transition`:
   `tests/unit/tools/release_workflow/changelog_support.py`,
   `tests/unit/tools/release_workflow/changelog_transition_support.py`,
   `tests/unit/tools/release_workflow/test_changelog_transition/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_transition_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_acceptance_flow_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_lifecycle_tdd.py`
7. `docs(changelog-management): record step 11 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Group 1 changes one existing test file and imports nothing new; groups 2 to 4
change one existing module each with its tests and import only existing
modules; group 5 imports groups 2 to 4 and the shared transition, lock and
artifact modules; group 6 imports group 5 and existing test support. Every
commit imports cleanly. Every staged path is LF in the index except the
package `__init__.py`, which was CRLF before this step and stays so.
`commit-plan-check.bat --format json` reports the plan ready (exit 0).

### Writer response for step 11 changelog-management (round 1)

Writer response:

First round of this exchange: no earlier feedback to accept or dispute.

### Reviewer focus for step 11 changelog-management (round 1)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-11-round-1 -->

## Round 1 by reviewer - Step 11

- Recorded: 2026-12-10T17:22:06+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 11
- Outcome: answer

### Assessed index identity for step 11 changelog-management (exchange 1) (round 1)

Baseline index tree: d7ecfc6f3edd617d9101e56f0f7dc60e095a5770

Assessed index tree: 7aa5d06a20e9b4fdc883f7134f2d3765fd4a6dd7

### Implementation check for step 11 changelog-management (exchange 1) (round 1)

Result:

No. Step 11 has NOT been fully implemented.

The standalone transition and four lifecycle entry points are present. The six cases below affect preview ownership, failure reporting and release identity.

Validation plan effects:

Updated the Step 11 verdict, store description, missing-work list and diagnostics. The evidence launcher attributed the four hunks to the review against the recorded pre-edit validation blob. Staged only that file.

### Pre-repair mandatory checks and coverage for step 11 changelog-management (exchange 1) (round 1)

Writer evidence on the submitted index reports 9,672 tests passing, 42 affected tests green and 100% measured line coverage over tools. The independent review traced the branches and their staged tests. It ran no tests and measured no coverage. The sequential two-flow test, the failed evidence-directory cleanup test, and the matching-target lifecycle test leave the cases below uncovered.

### Resolved validation set and sources for step 11 changelog-management (exchange 1) (round 1)

The request and independently recomputed step 11 resolver both give `ghog day --full=speed --whole-suite`, source `project`. The core-owned scope file selects the whole suite, fingerprint `686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6`.

### Resolver drift and direction for step 11 changelog-management (exchange 1) (round 1)

No resolver drift in either direction.

### Repository state around validation for step 11 changelog-management (exchange 1) (round 1)

Request-time and independently captured baseline tree `d7ecfc6f3edd617d9101e56f0f7dc60e095a5770`. Assessed tree `7aa5d06a20e9b4fdc883f7134f2d3765fd4a6dd7`. The validation-state comparison flagged only the reviewed validation plan and its staged index update. The umbrella digest matched. The staged whitespace check passed.

### Repair inventory for step 11 changelog-management (exchange 1) (round 1)

Repairs made:

- Reviewer changes are confined to Step 11 validation metadata. No substantive repair or literal human guidance.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`
- `tests/unit/tools/release_workflow/changelog_support.py`
- `tests/unit/tools/release_workflow/changelog_transition_support.py`
- `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py`
- `tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py`
- `tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_store_tdd.py`
- `tests/unit/tools/release_workflow/test_changelog_render/test_changelog_render_tdd.py`
- `tests/unit/tools/release_workflow/test_changelog_transition/__init__.py`
- `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_acceptance_flow_tdd.py`
- `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_lifecycle_tdd.py`
- `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_transition_tdd.py`
- `tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py`
- `tools/release_workflow/changelog/__init__.py`
- `tools/release_workflow/changelog/planning.py`
- `tools/release_workflow/changelog/preview_record.py`
- `tools/release_workflow/changelog/render.py`
- `tools/release_workflow/changelog/transition.py`

### Commit plan assessment for step 11 changelog-management (exchange 1) (round 1)

The independent checker returned exit 0, state `valid`, ready `true`, 17 paths, seven groups and zero diagnostics. The post-metadata check also passed. Group order and membership:

1. `perf(tests): check fixture declarations directly` — `tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py`
2. `feat(release): rebind a changelog renderer` — `tools/release_workflow/changelog/render.py`, `tests/unit/tools/release_workflow/test_changelog_render/test_changelog_render_tdd.py`
3. `feat(release): plan the released heading at release` — `tools/release_workflow/changelog/planning.py`, `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py`
4. `feat(release): store the changelog preview record` — `tools/release_workflow/changelog/preview_record.py`, `tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_store_tdd.py`
5. `feat(release): confirm and write a changelog plan` — `tools/release_workflow/changelog/transition.py`, `tools/release_workflow/changelog/__init__.py`
6. `test(release): cover the changelog transition` — `tests/unit/tools/release_workflow/changelog_support.py`, `tests/unit/tools/release_workflow/changelog_transition_support.py`, `tests/unit/tools/release_workflow/test_changelog_transition/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_transition_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_acceptance_flow_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_lifecycle_tdd.py`
7. `docs(changelog-management): record step 11 validation` — `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

The separate performance group directly exercises all six invalid fixture declarations. Remaining real sessions cover collection wiring and refusal before setup. Its scope and measured motivation are disclosed. The Step 10 decision was for that earlier round.

### Findings and boundaries for step 11 changelog-management (exchange 1) (round 1)

Unresolved findings:

1. Preserve preview ownership across overlapping invocations. `_remember` timestamps the old first-pass plan only after acquiring the lock and ignores the record returned by `write_record`. Interleave A reading P, B recording Q from edited inputs, and A resuming. Keep Q eligible for immediate acceptance and return a truthful result for A, including when a later-dated record is already present.
2. Preserve the completion result if removal of the accepted preview record fails. `_write` already has an applied result when `remove_record` can raise. Return status 1 with the written plan, the path of the remaining record and any earlier managed diagnostics. Inject a removal failure for the preview file and verify the project bytes stay written.
3. Keep the remembered preview on a failed write that needed no confirmation. `_unconfirmed` deletes it before folder preparation and `apply_writes`. Defer invalidation until an unchanged or applied outcome is known. Exercise a failed, restored transition with a pre-existing record and verify its original bytes survive.
4. Carry notices from `check_leftover` through the brief lock. `_held` discards them after actually deleting completed standalone evidence. Cover a non-interactive preview, a declined prompt and an early check failure with completed residue. Preserve the original outcome and report the removed path once.
5. Give the correct next action when an interactive locked replan first discovers a confirmation requirement. `_unconfirmed` returns the instruction to use `--accept` even though it only stores the preview in the non-interactive branch. Exercise the interactive case with no record and direct the caller to rerun for confirmation.
6. Bind the lifecycle plan and evidence to the same release target. `plan_release_changelog` currently routes a historical eligible version into ordinary changelog revision, bypassing the release-target refusal. `apply_release_changelog` also labels evidence from a separately supplied version. Refuse mismatched targets before rendering or writing, and test that a plan for one version cannot produce evidence labelled with another.

Boundary-crossing work:

- The writer's audit-test performance adjustment is outside the plan's file list and addresses the reported whole-suite speed gate. It is isolated in its own group. All reviewer edits concern the reviewed validation entry.

### Writer instructions for step 11 changelog-management (exchange 1) (round 1)

Address the six missing-work bullets in the Step 11 validation entry with focused regression tests. Update the implementation evidence and commit grouping, run the bound writer validation and submit the revised step for review.

### Decision rationale for step 11 changelog-management (exchange 1) (round 1)

Changes requested. Exact identity passes. Implementation completeness fails. Writer validation is green, with behavioral test gaps identified by static review. Staging attribution passes. Six findings remain open. The commit-plan check passes.

### Final reviewer decision for step 11 changelog-management (exchange 1) (round 1)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-11-round-1 -->

## Round 2 by requestor - Step 11

- Recorded: 2026-12-10T18:01:35+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 11
- Outcome: request

### Review identity for step 11 changelog-management (round 2)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 11
Review round: 2

### Code review evidence for step 11 changelog-management (round 2)

request_index_tree: 5ebd7b92263edde7dbacb2872fc73848cda144a4
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: perf(tests): check fixture declarations directly
group 1 path: tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py
group 2: feat(release): rebind a changelog renderer
group 2 path: tools/release_workflow/changelog/render.py
group 2 path: tests/unit/tools/release_workflow/test_changelog_render/test_changelog_render_tdd.py
group 3: feat(release): plan the released heading at release
group 3 path: tools/release_workflow/changelog/planning.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py
group 4: feat(release): store the changelog preview record
group 4 path: tools/release_workflow/changelog/preview_record.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_store_tdd.py
group 5: feat(release): confirm and write a changelog plan
group 5 path: tools/release_workflow/changelog/transition.py
group 5 path: tools/release_workflow/changelog/__init__.py
group 6: test(release): cover the changelog transition
group 6 path: tests/unit/tools/release_workflow/changelog_support.py
group 6 path: tests/unit/tools/release_workflow/changelog_transition_support.py
group 6 path: tests/unit/tools/release_workflow/test_changelog_transition/__init__.py
group 6 path: tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_transition_tdd.py
group 6 path: tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_acceptance_flow_tdd.py
group 6 path: tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_lifecycle_tdd.py
group 7: docs(changelog-management): record step 11 validation
group 7 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/changelog_support.py
staged path: tests/unit/tools/release_workflow/changelog_transition_support.py
staged path: tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py
staged path: tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_store_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_render/test_changelog_render_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_transition/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_acceptance_flow_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_lifecycle_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_transition_tdd.py
staged path: tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py
staged path: tools/release_workflow/changelog/__init__.py
staged path: tools/release_workflow/changelog/planning.py
staged path: tools/release_workflow/changelog/preview_record.py
staged path: tools/release_workflow/changelog/render.py
staged path: tools/release_workflow/changelog/transition.py
```

### Validation scope for step 11 changelog-management (round 2)

Validation scope: the whole suite.

### Requestor assessment for step 11 changelog-management (round 2)

Step 11 is fully implemented after the six round 1 repairs: every deliverable
the plan lists for it is in the staged work, each repair has a focused
regression test, and the validation plan's Step 11 section records it with its
evidence and the seven differences from the plan's sketch.

- Tests: `ghog day --full=speed --whole-suite`, the speed level of the
  command `pw scope day` resolves for this effort, run again on the
  repaired staged tree, reports 9682 tests passing, coverage 100 over
  `tools`, no duration outlier and no exclusion (`exit=0`, `proof=speed`),
  check and the 87 affected tests green. Before it, `ghog single` on
  `test_changelog_transition`, `test_changelog_preview_record`,
  `test_managed_transition` and `test_operation_lock` (the plan's
  readiness run) plus `test_changelog_planning` and
  `test_changelog_render` passed 248 tests (exit 0). Every Step 11 test
  measures 0.078 s of CPU or less; no exclusion was added. In round 1 the
  same walk reported 9672 tests, coverage 100, no outlier and no exclusion.
- Round 1 repairs (details in the writer response): a preview remembered
  with the time its read began never displaces a newer record of another
  run, and then returns no preview; a failed record removal after an
  applied write keeps the written plan with status 1; a failed write keeps
  the record; residue removed under a brief lock is named once; an
  interactive replan newly needing confirmation says to run again without
  `--accept`; a release plans only the `version.txt` version, refused
  before any render otherwise, and its evidence carries `plan.target`.
- Test budget: an earlier speed walk on a loaded machine (1 h 34 min against
  4.5 min for the green one) failed only on two unused-fixture declaration cases of
  `test_audit_declarations_tdd.py`, outside this step, at 0.44 and 0.55 s of
  CPU against the 0.25 s band top; alone they cost 0.03 s or less. As Step 10
  did for the mark checks of the same file (a user decision then), the six
  cases now call the declaration check directly on a decorated stand-in
  fixture, at 0.016 s or less; real sessions in that file still prove that
  an invalid declaration stops every test.
- Plan-named tests: the store keeps a later record, replaces an earlier or
  damaged one and removes only for its digest; the flow tests check with the
  lock record present on every record change. An ordinary refresh
  provisions once and renders once; the write order follows the design's
  classes; a failure after the first write restores the set with the rules
  file `init` created; a cleanup failure after the boundary keeps the
  writes; an empty plan under another lock is status 1. The acceptance flow
  covers every case the plan names, including
  `test_renamed_group_between_passes_stops` and
  `test_comment_edit_between_passes_keeps_confirmation`, and redirected stdin
  through `invocation.create_context(stdin_console=False)`, whose policy
  never calls `confirm`. The lifecycle tests cover the released heading and
  write set, the pending repartition, apply under a held lock with a lock
  factory that fails on any acquisition, the kept evidence and restore
  handle, three refusals before any write, and the read-only entry points;
  every round 1 repair adds its regression test (writer response).
- Repair found by the tests: a first record where `docs/` does not exist
  failed and was restored, because the shared transition creates no folder;
  missing folders of created files are now created before the transition,
  with a regression test.
- Completion grep: `rg -n 'print\(|sys\.stdout' tools/release_workflow/changelog`
  finds nothing.
- Static checks: ruff, pyright strict and radon (grade B or better, the
  release check moved out of `_revision` to keep it at B) are clean
  on the changed modules and tests; markdownlint and cSpell report nothing
  on the changed validation plan.
- Coverage: pytest-cov on the four test folders measures 100% of the lines
  and branches
  of `transition.py`, `preview_record.py`, `planning.py` and `render.py`,
  with no pragma.
- Architecture: the transition composes the domain modules with injected
  ports (git-cliff starter, `confirm`, `TransitionPorts`) and prints
  nothing; only the standalone flow takes and releases the lock; item 5's
  apply only verifies the lock it is given. Planning and inputs still import
  no lock or write module.
- Performance: both passes share one render cache, so unchanged inputs
  render once; the second read is the design's fresh read; the only new
  sort ranks the write set, bounded by the number of files.
- Feature integrity: planning and rendering behave as before without the new
  arguments; nothing calls the transition before Step 13.
- Line counts: `transition.py` 495 (advisory 400, over it by the round 1
  repairs), `preview_record.py` 156,
  `planning.py` 581 (over the 550 advisory, under the 650 ceiling); the new
  test files 100, 305, 432 and 193 lines, each under its estimate.

### Implementation report for step 11 changelog-management (round 2)

Step 11 confirms, locks, plans again and writes Step 10's generated plan
through the shared recoverable transition, keeps the preview record under the
operation lock, and gives item 5's release lifecycle its four entry points.
Nothing prints: `run_changelog` returns a result that Step 13's command will
render. No command reaches the transition yet.

- `tools/release_workflow/changelog/transition.py` (new):
  - `ChangelogContext` is a protocol: planning's `project`, `configuration`
    and `git`, plus `artifacts` and `non_interactive`; `InvocationContext`
    fits it. `ChangelogPorts(starter, confirm, transition)` holds the
    git-cliff starter, the prompt that shows a preview and answers yes or
    no, and the shared `TransitionPorts`.
    `ChangelogResult(status, written, preview, notices, diagnostics)` is
    what a run ends with.
  - `run_changelog(context, request, ports)`: the first pass provisions
    git-cliff once (the preflight), reads the inputs, validates the project
    `cliff.toml` or the default for the preflight's pin, copies it privately
    and plans with no lock. A status 2 failure of that pass holds the lock
    briefly when the artifact home exists, so leftover evidence of either
    domain (status 2) or another operation's lock (status 1) replaces it;
    completed residue removed meanwhile is added to the failure as notes.
  - A plan that needs confirmation where no prompt is possible (the
    context's `non_interactive`, or a request that is not interactive)
    prepares the home, holds the lock, checks the evidence, writes the
    record of its digest with the time its read began (`_Planned.read_at`,
    taken from the transition clock before the read) and returns status 1
    with the preview. When `write_record` keeps a record of another plan
    read later, the run returns status 1 with no preview, saying another run
    remembered a newer one. An interactive run reconciles the same way,
    releases the lock, then calls `confirm` with the preview text; a no is
    status 1 with nothing written. Residue removed under these brief locks
    is named once in the result's notices.
  - Every run that goes on prepares the home and takes the lock, an empty
    plan included, so contention is status 1 and never `unchanged`. It
    removes completed standalone residue with a notice; other evidence
    stops it with status 2. Under the lock, `--accept` reads the record
    (none: status 1, saying to preview first); the second pass reads
    `.release.ini` again, validates and copies `cliff.toml` again, rebinds
    the renderer to that copy and reuses every render whose range,
    configuration bytes and pin are unchanged. A confirmed plan (a yes, or
    the remembered digest for `--accept`) is written only when the second
    plan has that digest; otherwise status 1 with the new preview, which an
    `--accept` run remembers. A plan that needed no confirmation is written,
    then forgets any record once applied or unchanged (a failed write keeps
    it), unless it now needs one: status 1 with its preview, remembered when
    no prompt is possible, else saying to run again to confirm it, with no
    `--accept` advice. `--accept` on a run with nothing to confirm adds a
    notice.
  - `ordered_writes(root, plan)` ranks created archives, replaced archives,
    the root, the rules file, the provenance record and deleted archives,
    each class in the plan's byte order, and maps planning's `WriteAction`
    to the shared `FileAction` by value. Missing folders of created files,
    such as `docs/` for a first record, are created through
    `managed_files.prepare_directory` before `apply_writes`, which runs
    under the owner `standalone` with the changelog domain's messages and the
    evidence labelled with `plan.target`; after the completion boundary
    `_forget` removes the record of the applied digest, and a removal failure
    keeps the written plan and managed diagnostics with status 1, naming the
    record that remains.
  - A lock release failure after an unchanged plan raises a
    `TransitionError` with status 1; after a write it is status 1 with the
    files kept; after a remembered preview, status 1 with the record kept.
  - Item 5:
    `plan_release_changelog(context, *, version, release_date, ports)`
    plans with the captured date, refuses any version but the one
    `version.txt` prepares with status 2 before any render, and fails with
    status 2 and the preview on a pending repartition;
    `apply_release_changelog(context, plan, *, lifecycle, ports)` takes no
    version: it labels the evidence with `plan.target`. It
    refuses a standalone or empty transaction (status 2) and a lock not held
    for this project (status 1), never acquires or releases the lock, checks
    evidence under the transaction, writes in the same order and returns
    the `ManagedResult` with its restore handle, the evidence kept
    `complete`; `validate_curated_release(context, version)` and
    `release_rules(context)` only read.
- `tools/release_workflow/changelog/preview_record.py`: `read_record`,
  `write_record(..., replace)` and `remove_record(..., digest, remove)` in
  the prepared artifact home. A write reads the record again and keeps one
  created later, replacing an earlier or undecodable one; a removal reads it
  again and removes only a record holding the digest, or any record for
  `None`. The path is authorized by `managed_files.authorize_write`; the
  callers hold the lock and pass the transition's ports.
- `tools/release_workflow/changelog/planning.py`:
  `ChangelogRequest.release_date` (default `None`); when it is set,
  `_check_release_target` refuses any version but the one `version.txt`
  prepares (status 2, before any render) and no revision is planned; the
  target section gets `released_heading(version, date, title)` and its
  record baseline, and the assembly is checked at release.
  `ChangelogPlan.target` holds the classified core version. The file is 581
  lines, over the 550 advisory and under the 650 ceiling.
  `test_changelog_planning_pbt.py` builds its plans with a target.
- `tools/release_workflow/changelog/render.py`:
  `Renderer.rebound(path, config)` returns a renderer over the new copy and
  bytes, sharing the
  starter, cache and pin; an unused preflight moves to it, so only the
  latest renderer closes it.
- `tools/release_workflow/changelog/__init__.py`: the docstring names the
  transition and the record store; CRLF line endings kept.
- Tests: `changelog_support.transition_context` places a project in the
  sandbox's repository `A`, whose artifact home Git can prepare;
  `changelog_transition_support.py` holds the projects (`linked_project` is
  the cheapest repartition, a root link to an archive no longer declared),
  ports over the managed-write recorder, the `Prompt` fake, a lock whose
  release fails, the record reader and `remembered`, which writes a record
  of another plan at a given time. `test_changelog_transition/` holds
  the transition, acceptance flow and lifecycle tests, with the round 1
  regression tests named in the writer response;
  `test_changelog_preview_record_store_tdd.py` the store; one test each in
  the render and planning folders covers `rebound` and the release date.
- `tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py`
  (outside this step's file list): the six unused-fixture declaration cases
  build each declaration on a decorated stand-in fixture and call
  `AuditSession._declarations` with a fixture index, instead of starting an
  embedded pytest session each; a loaded speed walk had measured two of
  them over the CPU band.
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: Step 11
  reads Yes again with seven differences from the plan's sketch:
  `release_date`, the plan's `target`, `Renderer.rebound`, the store's
  ports, the entry points' extra parameters, the named port and result
  shapes, and the folder creation; a "Code review round 1 repairs" bullet
  replaces the missing-work list; a test budget note; its opening summary
  lists Steps 1 to 11 as implemented.

Writer notes: `.reviews/a.changelog-management.step11.journal.md` and
`.reviews/a.changelog-management.step11.handoff.md`.

### Change summary for step 11 changelog-management (round 2)

Staged paths (18), grouped in the root `a.commit` from least to most
dependent; round 2 adds
`tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py`
to group 3, because `ChangelogPlan` gains a required `target`:

1. `perf(tests): check fixture declarations directly`:
   `tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py`
2. `feat(release): rebind a changelog renderer`:
   `tools/release_workflow/changelog/render.py`,
   `tests/unit/tools/release_workflow/test_changelog_render/test_changelog_render_tdd.py`
3. `feat(release): plan the released heading at release`:
   `tools/release_workflow/changelog/planning.py`,
   `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py`
4. `feat(release): store the changelog preview record`:
   `tools/release_workflow/changelog/preview_record.py`,
   `tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_store_tdd.py`
5. `feat(release): confirm and write a changelog plan`:
   `tools/release_workflow/changelog/transition.py`,
   `tools/release_workflow/changelog/__init__.py`
6. `test(release): cover the changelog transition`:
   `tests/unit/tools/release_workflow/changelog_support.py`,
   `tests/unit/tools/release_workflow/changelog_transition_support.py`,
   `tests/unit/tools/release_workflow/test_changelog_transition/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_transition_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_acceptance_flow_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_lifecycle_tdd.py`
7. `docs(changelog-management): record step 11 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Group 1 changes one existing test file and imports nothing new; groups 2 to 4
change one existing module each with its tests and import only existing
modules; group 5 imports groups 2 to 4 and the shared transition, lock and
artifact modules; group 6 imports group 5 and existing test support. Every
commit imports cleanly, and each commit's tests pass at that commit: the
property test that builds a `ChangelogPlan` moves with the field. The bodies
of groups 3, 5, 6 and 7 now describe the round 1 repairs. Every staged path
is LF in the index except the package `__init__.py`, which was CRLF before
this step and stays so. `commit-plan-check.bat --format json` reports the plan
valid and ready (exit 0, no diagnostics). The review transcript stays out of
the plan.

### Writer response for step 11 changelog-management (round 2)

Writer response:

Round 1 asked for six repairs. I accept all six; there is no disagreement.
Each repair has a focused regression test, and the validation plan's Step 11
entry reads Yes again, with a "Code review round 1 repairs" bullet in place of
the missing-work list. Your other edits to that entry (the store description
and the summary of Steps 8 to 11) are kept.

1. Preview ownership across overlapping runs. `_Passes.plan` now reads the
   transition clock before it reads the inputs and returns a `_Planned`
   (plan and `read_at`). `_previewed` writes the record with that time and
   checks the record `write_record` returns: when it holds another digest,
   the run returns status 1 with no preview and says that another run
   remembered a newer preview (`_SUPERSEDED`). All three places that remember
   a preview use it: the non-interactive first pass, `--accept` with a
   changed plan, and the locked replan. Tests:
   `test_a_newer_preview_remembered_meanwhile_keeps_its_place` runs B (edited
   notes, preview remembered) inside A's first render through the fake
   starter, on one clock that ticks across both runs; B's record stays, A
   returns no preview, and an immediate `--accept` writes B's files.
   `test_a_later_dated_record_of_another_plan_is_kept` starts with a record
   dated a day later: it is kept byte for byte and the run returns no
   preview.
2. A record removal failing after an applied write. `_forget` wraps
   `remove_record`. On `OSError` or `ValueError` it keeps the result's status
   (at least 1), the written plan and the managed diagnostics, and adds "the
   changelog is written, but its preview record PATH remains: removing it
   failed: ...". `test_a_failed_record_removal_after_the_write_keeps_the_written_plan`
   fails the record's removal through the recorder's evidence hook. It finds
   status 1, the root holding the plan's new bytes, the record named and
   still present.
3. The record kept on a failed write. `_unconfirmed` no longer removes the
   record before the write. `_write` calls `_forget` only when the managed
   outcome is applied, and an unchanged plan calls it directly. The
   restoration test now starts with a remembered record (the new support
   helper `remembered`) and finds its bytes unchanged after the restored
   failure.
4. Residue notices through the brief lock. `_held` yields `check_leftover`'s
   notices and `_reconcile` returns them. The non-interactive preview and the
   declined prompt add them to the result's notices; a yes passes them to the
   locked result; a first-pass status 2 failure carries them as exception
   notes (`add_note`, the codebase's existing pattern for extra lines on an
   error). `test_residue_removed_by_the_brief_lock_is_named_once` covers the
   preview, the declined prompt and the check failure with completed residue:
   each keeps its outcome, names the removed directory exactly once, and the
   directory is gone. The locked pass finds no residue left, so nothing is
   reported twice.
5. The interactive replan's advice. When the locked replan of an interactive
   run newly needs confirmation, the run returns `_RECONFIRM`: "nothing is
   written or remembered; run changelog again to confirm it", with no
   mention of `--accept`, and still shows the preview.
   `test_an_interactive_replan_newly_needing_confirmation_asks_for_a_new_run`
   changes the archive ranges during the first render of an interactive run;
   `confirm` is never called and no record exists.
6. One release target. Planning's `_revision` delegates to a new
   `_check_release_target` when a release date is set. It refuses any version
   other than the one `version.txt` prepares, with status 2, before any
   render, and never plans a revision at release. `ChangelogPlan` gains
   `target`, the classified core version. Both flows label their evidence
   with `str(plan.target)`, and `apply_release_changelog` no longer takes a
   `version`, which matches the plan's sketch. Tests:
   `test_release_planning_refuses_another_version_before_rendering` (0.0.24,
   a release HEAD reaches, and 0.0.30, unknown) finds status 2 and no
   git-cliff request; the apply test asserts the manifest's target equals
   the plan's target, 0.0.25.

While I measured coverage I added
`test_a_failed_first_render_is_status_1_without_the_lock`. It covers the
first-pass branch whose failure is not status 2: status 1 as it is, with no
brief lock and no artifact home created.

### Reviewer focus for step 11 changelog-management (round 2)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-11-round-2 -->

## Round 2 by reviewer - Step 11

- Recorded: 2026-12-10T18:06:05+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 11
- Outcome: answer

### Assessed index identity for step 11 changelog-management (exchange 1) (round 2)

Baseline index tree: 5ebd7b92263edde7dbacb2872fc73848cda144a4

Assessed index tree: 06dce0bde6ca0d5ea2fce765a507522b6494a6f6

### Implementation check for step 11 changelog-management (exchange 1) (round 2)

Result:

No. Step 11 has NOT been fully implemented.

Four earlier findings close. The applied outcome survives preview-file cleanup failure, restoration retains the previous preview, an interactive replan gives usable advice, and release planning and evidence share one target. The two remaining cases concern preview ordering and cleanup notices.

Validation plan effects:

Updated only the Step 11 verdict and missing-work entries. The evidence launcher attributed both hunks against the writer's recorded validation blob before staging.

### Pre-repair mandatory checks and coverage for step 11 changelog-management (exchange 1) (round 2)

Writer evidence reports 9,682 tests passing, 87 affected tests green, 100% measured coverage over tools, and 248 tests passing in six focused folders. The reviewer statically traced the changed paths and regression tests without running tests or measuring coverage. The overlapping-flow regression forces distinct clock ticks. The brief-lock residue regression covers decline, preview and first-pass failure. Neither exercises the remaining cases.

### Resolved validation set and sources for step 11 changelog-management (exchange 1) (round 2)

The request and independently recomputed step 11 resolver both give `ghog day --full=speed --whole-suite`, source `project`. The core-owned scope selects the whole suite, fingerprint `686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6`.

### Resolver drift and direction for step 11 changelog-management (exchange 1) (round 2)

No resolver drift in either direction.

### Repository state around validation for step 11 changelog-management (exchange 1) (round 2)

Baseline `5ebd7b92263edde7dbacb2872fc73848cda144a4` matches the request. Assessed tree `06dce0bde6ca0d5ea2fce765a507522b6494a6f6`. Only the reviewed validation plan and its index update differ within the captured set. The umbrella digest matched. The staged whitespace check passed.

### Repair inventory for step 11 changelog-management (exchange 1) (round 2)

Repairs made:

- Reviewer edits are confined to validation metadata. No substantive repair or literal human guidance.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`
- `tests/unit/tools/release_workflow/changelog_support.py`
- `tests/unit/tools/release_workflow/changelog_transition_support.py`
- `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py`
- `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py`
- `tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py`
- `tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_store_tdd.py`
- `tests/unit/tools/release_workflow/test_changelog_render/test_changelog_render_tdd.py`
- `tests/unit/tools/release_workflow/test_changelog_transition/__init__.py`
- `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_acceptance_flow_tdd.py`
- `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_lifecycle_tdd.py`
- `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_transition_tdd.py`
- `tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py`
- `tools/release_workflow/changelog/__init__.py`
- `tools/release_workflow/changelog/planning.py`
- `tools/release_workflow/changelog/preview_record.py`
- `tools/release_workflow/changelog/render.py`
- `tools/release_workflow/changelog/transition.py`

### Commit plan assessment for step 11 changelog-management (exchange 1) (round 2)

Independent checker exit 0, state `valid`, ready `true`, 18 paths in seven groups and zero diagnostics. The check after staging the validation entries also passed. Group order and membership:

1. `perf(tests): check fixture declarations directly` — `tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py`
2. `feat(release): rebind a changelog renderer` — `tools/release_workflow/changelog/render.py`, `tests/unit/tools/release_workflow/test_changelog_render/test_changelog_render_tdd.py`
3. `feat(release): plan the released heading at release` — `tools/release_workflow/changelog/planning.py`, `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py`
4. `feat(release): store the changelog preview record` — `tools/release_workflow/changelog/preview_record.py`, `tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_store_tdd.py`
5. `feat(release): confirm and write a changelog plan` — `tools/release_workflow/changelog/transition.py`, `tools/release_workflow/changelog/__init__.py`
6. `test(release): cover the changelog transition` — `tests/unit/tools/release_workflow/changelog_support.py`, `tests/unit/tools/release_workflow/changelog_transition_support.py`, `tests/unit/tools/release_workflow/test_changelog_transition/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_transition_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_acceptance_flow_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_lifecycle_tdd.py`
7. `docs(changelog-management): record step 11 validation` — `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

### Findings and boundaries for step 11 changelog-management (exchange 1) (round 2)

Unresolved findings:

1. Prevent two differing previews with equal read timestamps from overwriting the newer preview. A can read P, B can record Q after an edit, and A can resume with the same clock reading as B. The strict `current.created > record.created` check lets A replace Q with P, so immediate acceptance of Q fails. Cover this interleaving with a fixed clock, capture Q inside B before A resumes, and also preserve legitimate sequential previews. Resolve ambiguous ordering under the lock using current state, without requiring the wall clock to advance.
2. Keep the cleanup notice when an interactive yes is followed by a failed locked replan. `_decide` removes residue before the prompt but adds the notice only after `_locked` returns normally. If the header disappears during the prompt, the second plan raises and the notice is lost. Preserve the error status and attach the removed path once. Test that case through `run_changelog`, and preserve notices when `_locked` itself removes residue before a failing replan.

Boundary-crossing work:

- The isolated process-audit speed adjustment is unchanged from round 1. The updated planning property-test constructor follows the additional plan target. No reviewer implementation edits.

### Writer instructions for step 11 changelog-management (exchange 1) (round 2)

Address the two remaining cases in the Step 11 missing-work list, add focused regression coverage, refresh the writer validation and resubmit.

### Decision rationale for step 11 changelog-management (exchange 1) (round 2)

Changes requested. Exact identity passes. Completeness fails in two cases. The writer validation is green with behavioral gaps in the current tests. Staging attribution passes. Two carried findings remain partially open. The commit-plan check passes.

### Final reviewer decision for step 11 changelog-management (exchange 1) (round 2)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-11-round-2 -->

## Round 3 by requestor - Step 11

- Recorded: 2026-12-10T18:23:31+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 11
- Outcome: request

### Review identity for step 11 changelog-management (round 3)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 11
Review round: 3

### Code review evidence for step 11 changelog-management (round 3)

request_index_tree: 824cb2981c9172688577e08ea07aa60df1a3707c
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: perf(tests): check fixture declarations directly
group 1 path: tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py
group 2: feat(release): rebind a changelog renderer
group 2 path: tools/release_workflow/changelog/render.py
group 2 path: tests/unit/tools/release_workflow/test_changelog_render/test_changelog_render_tdd.py
group 3: feat(release): plan the released heading at release
group 3 path: tools/release_workflow/changelog/planning.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py
group 4: feat(release): store the changelog preview record
group 4 path: tools/release_workflow/changelog/preview_record.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_store_tdd.py
group 5: feat(release): confirm and write a changelog plan
group 5 path: tools/release_workflow/changelog/transition.py
group 5 path: tools/release_workflow/changelog/__init__.py
group 6: test(release): cover the changelog transition
group 6 path: tests/unit/tools/release_workflow/changelog_support.py
group 6 path: tests/unit/tools/release_workflow/changelog_transition_support.py
group 6 path: tests/unit/tools/release_workflow/test_changelog_transition/__init__.py
group 6 path: tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_transition_tdd.py
group 6 path: tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_acceptance_flow_tdd.py
group 6 path: tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_lifecycle_tdd.py
group 7: docs(changelog-management): record step 11 validation
group 7 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/changelog_support.py
staged path: tests/unit/tools/release_workflow/changelog_transition_support.py
staged path: tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py
staged path: tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_store_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_render/test_changelog_render_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_transition/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_acceptance_flow_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_lifecycle_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_transition_tdd.py
staged path: tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py
staged path: tools/release_workflow/changelog/__init__.py
staged path: tools/release_workflow/changelog/planning.py
staged path: tools/release_workflow/changelog/preview_record.py
staged path: tools/release_workflow/changelog/render.py
staged path: tools/release_workflow/changelog/transition.py
```

### Validation scope for step 11 changelog-management (round 3)

Validation scope: the whole suite.

### Requestor assessment for step 11 changelog-management (round 3)

Step 11 is fully implemented after the six round 1 repairs and the two round 2
repairs: every deliverable the plan lists for it is in the staged work, each
repair has a focused regression test, and the validation plan's Step 11 section
records it with its evidence and the seven differences from the plan's sketch.

- Tests: `ghog day --full=speed --whole-suite`, the speed level of the
  command `pw scope day` resolves for this effort, run again on the
  round 2 repaired staged tree, reports 9686 tests passing, coverage 100
  over `tools`, no duration outlier and no exclusion (`exit=0`,
  `proof=speed`), check and the 74 affected tests green. Before it,
  `ghog single` on
  `test_changelog_transition`, `test_changelog_preview_record`,
  `test_managed_transition` and `test_operation_lock` (the plan's
  readiness run) plus `test_changelog_planning` and
  `test_changelog_render` passed 252 tests (exit 0), none in the CPU band.
  Every Step 11 test measures 0.094 s of CPU or less; no exclusion was
  added. In round 2 the same walk reported 9682 tests, coverage 100, no
  outlier and no exclusion.
- Round 2 repairs (details in the writer response): on an equal clock
  reading, a record that is no longer the one a run saw as its read began is
  kept, while sequential previews still replace each other; residue removed
  before a locked replan that fails, after a yes or by the locked pass, is
  named once in the failure's notes.
- Round 1 repairs: a preview remembered
  with the time its read began never displaces a newer record of another
  run, and then returns no preview; a failed record removal after an
  applied write keeps the written plan with status 1; a failed write keeps
  the record; residue removed under a brief lock is named once; an
  interactive replan newly needing confirmation says to run again without
  `--accept`; a release plans only the `version.txt` version, refused
  before any render otherwise, and its evidence carries `plan.target`.
- Test budget: an earlier speed walk on a loaded machine (1 h 34 min against
  4.5 min for the green one) failed only on two unused-fixture declaration cases of
  `test_audit_declarations_tdd.py`, outside this step, at 0.44 and 0.55 s of
  CPU against the 0.25 s band top; alone they cost 0.03 s or less. As Step 10
  did for the mark checks of the same file (a user decision then), the six
  cases now call the declaration check directly on a decorated stand-in
  fixture, at 0.016 s or less; real sessions in that file still prove that
  an invalid declaration stops every test.
- Plan-named tests: the store keeps a later record, replaces an earlier or
  damaged one and removes only for its digest; the flow tests check with the
  lock record present on every record change. An ordinary refresh
  provisions once and renders once; the write order follows the design's
  classes; a failure after the first write restores the set with the rules
  file `init` created; a cleanup failure after the boundary keeps the
  writes; an empty plan under another lock is status 1. The acceptance flow
  covers every case the plan names, including
  `test_renamed_group_between_passes_stops` and
  `test_comment_edit_between_passes_keeps_confirmation`, and redirected stdin
  through `invocation.create_context(stdin_console=False)`, whose policy
  never calls `confirm`. The lifecycle tests cover the released heading and
  write set, the pending repartition, apply under a held lock with a lock
  factory that fails on any acquisition, the kept evidence and restore
  handle, three refusals before any write, and the read-only entry points;
  every round 1 repair adds its regression test (writer response).
- Repair found by the tests: a first record where `docs/` does not exist
  failed and was restored, because the shared transition creates no folder;
  missing folders of created files are now created before the transition,
  with a regression test.
- Completion grep: `rg -n 'print\(|sys\.stdout' tools/release_workflow/changelog`
  finds nothing.
- Static checks: ruff, pyright strict and radon (grade B or better, the
  release check moved out of `_revision` to keep it at B) are clean
  on the changed modules and tests; markdownlint and cSpell report nothing
  on the changed validation plan.
- Coverage: pytest-cov on the four test folders measures 100% of the lines
  and branches (after the round 2 repairs as well)
  of `transition.py`, `preview_record.py`, `planning.py` and `render.py`,
  with no pragma.
- Architecture: the transition composes the domain modules with injected
  ports (git-cliff starter, `confirm`, `TransitionPorts`) and prints
  nothing; only the standalone flow takes and releases the lock; item 5's
  apply only verifies the lock it is given. Planning and inputs still import
  no lock or write module.
- Performance: both passes share one render cache, so unchanged inputs
  render once; the second read is the design's fresh read; the only new
  sort ranks the write set, bounded by the number of files.
- Feature integrity: planning and rendering behave as before without the new
  arguments; nothing calls the transition before Step 13.
- Line counts: `transition.py` 515 (advisory 400, over it by the round 1
  and round 2 repairs), `preview_record.py` 179 (about 110),
  `planning.py` 581 (over the 550 advisory, under the 650 ceiling); the new
  test files 115, 330, 443 and 193 lines (estimates 110, 320, 470 and 240).

### Implementation report for step 11 changelog-management (round 3)

Step 11 confirms, locks, plans again and writes Step 10's generated plan
through the shared recoverable transition, keeps the preview record under the
operation lock, and gives item 5's release lifecycle its four entry points.
Nothing prints: `run_changelog` returns a result that Step 13's command will
render. No command reaches the transition yet.

- `tools/release_workflow/changelog/transition.py` (new):
  - `ChangelogContext` is a protocol: planning's `project`, `configuration`
    and `git`, plus `artifacts` and `non_interactive`; `InvocationContext`
    fits it. `ChangelogPorts(starter, confirm, transition)` holds the
    git-cliff starter, the prompt that shows a preview and answers yes or
    no, and the shared `TransitionPorts`.
    `ChangelogResult(status, written, preview, notices, diagnostics)` is
    what a run ends with.
  - `run_changelog(context, request, ports)`: the first pass provisions
    git-cliff once (the preflight), reads the inputs, validates the project
    `cliff.toml` or the default for the preflight's pin, copies it privately
    and plans with no lock. A status 2 failure of that pass holds the lock
    briefly when the artifact home exists, so leftover evidence of either
    domain (status 2) or another operation's lock (status 1) replaces it;
    completed residue removed meanwhile is added to the failure as notes.
  - A plan that needs confirmation where no prompt is possible (the
    context's `non_interactive`, or a request that is not interactive)
    prepares the home, holds the lock, checks the evidence, writes the
    record of its digest with the time its read began (`_Planned.read_at`,
    taken from the transition clock before the read, with the record bytes
    seen then, `_Planned.seen`) and returns status 1 with the preview. When
    `write_record` keeps a record of another plan, read later or written
    since this run's read began on an equal clock reading, the run returns
    status 1 with no preview, saying another run remembered a newer one. An
    interactive run reconciles the same way, releases the lock, then calls
    `confirm` with the preview text; a no is status 1 with nothing written.
    Residue removed under these brief locks is named once in the result's
    notices; `_noting` adds it to the notes of any later failure, a locked
    replan failing after a yes included, and the locked pass does the same
    for residue it removes itself.
  - Every run that goes on prepares the home and takes the lock, an empty
    plan included, so contention is status 1 and never `unchanged`. It
    removes completed standalone residue with a notice; other evidence
    stops it with status 2. Under the lock, `--accept` reads the record
    (none: status 1, saying to preview first); the second pass reads
    `.release.ini` again, validates and copies `cliff.toml` again, rebinds
    the renderer to that copy and reuses every render whose range,
    configuration bytes and pin are unchanged. A confirmed plan (a yes, or
    the remembered digest for `--accept`) is written only when the second
    plan has that digest; otherwise status 1 with the new preview, which an
    `--accept` run remembers. A plan that needed no confirmation is written,
    then forgets any record once applied or unchanged (a failed write keeps
    it), unless it now needs one: status 1 with its preview, remembered when
    no prompt is possible, else saying to run again to confirm it, with no
    `--accept` advice. `--accept` on a run with nothing to confirm adds a
    notice.
  - `ordered_writes(root, plan)` ranks created archives, replaced archives,
    the root, the rules file, the provenance record and deleted archives,
    each class in the plan's byte order, and maps planning's `WriteAction`
    to the shared `FileAction` by value. Missing folders of created files,
    such as `docs/` for a first record, are created through
    `managed_files.prepare_directory` before `apply_writes`, which runs
    under the owner `standalone` with the changelog domain's messages and the
    evidence labelled with `plan.target`; after the completion boundary
    `_forget` removes the record of the applied digest, and a removal failure
    keeps the written plan and managed diagnostics with status 1, naming the
    record that remains.
  - A lock release failure after an unchanged plan raises a
    `TransitionError` with status 1; after a write it is status 1 with the
    files kept; after a remembered preview, status 1 with the record kept.
  - Item 5:
    `plan_release_changelog(context, *, version, release_date, ports)`
    plans with the captured date, refuses any version but the one
    `version.txt` prepares with status 2 before any render, and fails with
    status 2 and the preview on a pending repartition;
    `apply_release_changelog(context, plan, *, lifecycle, ports)` takes no
    version: it labels the evidence with `plan.target`. It
    refuses a standalone or empty transaction (status 2) and a lock not held
    for this project (status 1), never acquires or releases the lock, checks
    evidence under the transaction, writes in the same order and returns
    the `ManagedResult` with its restore handle, the evidence kept
    `complete`; `validate_curated_release(context, version)` and
    `release_rules(context)` only read.
- `tools/release_workflow/changelog/preview_record.py`: `read_record`,
  `seen_record(home)`, `write_record(..., seen, replace)` and
  `remove_record(..., digest, remove)` in the prepared artifact home.
  `seen_record` reads the record's bytes with no lock, for ordering only. A
  write reads the record again and keeps one created later, or created at
  the same time but no longer the bytes seen, replacing the record seen, an
  earlier or an undecodable one; a removal reads it
  again and removes only a record holding the digest, or any record for
  `None`. The path is authorized by `managed_files.authorize_write`; the
  callers hold the lock and pass the transition's ports.
- `tools/release_workflow/changelog/planning.py`:
  `ChangelogRequest.release_date` (default `None`); when it is set,
  `_check_release_target` refuses any version but the one `version.txt`
  prepares (status 2, before any render) and no revision is planned; the
  target section gets `released_heading(version, date, title)` and its
  record baseline, and the assembly is checked at release.
  `ChangelogPlan.target` holds the classified core version. The file is 581
  lines, over the 550 advisory and under the 650 ceiling.
  `test_changelog_planning_pbt.py` builds its plans with a target.
- `tools/release_workflow/changelog/render.py`:
  `Renderer.rebound(path, config)` returns a renderer over the new copy and
  bytes, sharing the
  starter, cache and pin; an unused preflight moves to it, so only the
  latest renderer closes it.
- `tools/release_workflow/changelog/__init__.py`: the docstring names the
  transition and the record store; CRLF line endings kept.
- Tests: `changelog_support.transition_context` places a project in the
  sandbox's repository `A`, whose artifact home Git can prepare;
  `changelog_transition_support.py` holds the projects (`linked_project` is
  the cheapest repartition, a root link to an archive no longer declared),
  ports over the managed-write recorder, the `Prompt` fake, a lock whose
  release fails, the record reader and `remembered`, which writes a record
  of another plan at a given time. `test_changelog_transition/` holds
  the transition, acceptance flow and lifecycle tests, with the round 1 and
  round 2
  regression tests named in the writer response;
  `test_changelog_preview_record_store_tdd.py` the store; one test each in
  the render and planning folders covers `rebound` and the release date.
- `tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py`
  (outside this step's file list): the six unused-fixture declaration cases
  build each declaration on a decorated stand-in fixture and call
  `AuditSession._declarations` with a fixture index, instead of starting an
  embedded pytest session each; a loaded speed walk had measured two of
  them over the CPU band.
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: Step 11
  reads Yes again with seven differences from the plan's sketch:
  `release_date`, the plan's `target`, `Renderer.rebound`, the store's
  ports, the entry points' extra parameters, the named port and result
  shapes, and the folder creation; a "Code review round 1 repairs" bullet
  and a "Code review round 2 repairs" bullet replace the missing-work
  list; a test budget note; its opening summary
  lists Steps 1 to 11 as implemented.

Writer notes: `.reviews/a.changelog-management.step11.journal.md` and
`.reviews/a.changelog-management.step11.handoff.md`.

### Change summary for step 11 changelog-management (round 3)

Staged paths (18), unchanged since round 2, grouped in the root `a.commit`
from least to most dependent; round 3 amends only the bodies of groups 4, 5
and 7 for the two round 2 repairs:

1. `perf(tests): check fixture declarations directly`:
   `tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py`
2. `feat(release): rebind a changelog renderer`:
   `tools/release_workflow/changelog/render.py`,
   `tests/unit/tools/release_workflow/test_changelog_render/test_changelog_render_tdd.py`
3. `feat(release): plan the released heading at release`:
   `tools/release_workflow/changelog/planning.py`,
   `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py`
4. `feat(release): store the changelog preview record`:
   `tools/release_workflow/changelog/preview_record.py`,
   `tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_store_tdd.py`
5. `feat(release): confirm and write a changelog plan`:
   `tools/release_workflow/changelog/transition.py`,
   `tools/release_workflow/changelog/__init__.py`
6. `test(release): cover the changelog transition`:
   `tests/unit/tools/release_workflow/changelog_support.py`,
   `tests/unit/tools/release_workflow/changelog_transition_support.py`,
   `tests/unit/tools/release_workflow/test_changelog_transition/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_transition_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_acceptance_flow_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_lifecycle_tdd.py`
7. `docs(changelog-management): record step 11 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Group 1 changes one existing test file and imports nothing new; groups 2 to 4
change one existing module each with its tests and import only existing
modules; group 5 imports groups 2 to 4 and the shared transition, lock and
artifact modules; group 6 imports group 5 and existing test support. Every
commit imports cleanly, and each commit's tests pass at that commit: the
property test that builds a `ChangelogPlan` moves with the field. The bodies
of groups 3, 5, 6 and 7 describe the round 1 repairs, and those of groups 4,
5 and 7 the round 2 repairs. Every staged path
is LF in the index except the package `__init__.py`, which was CRLF before
this step and stays so. `commit-plan-check.bat --format json` reports the plan
valid and ready (exit 0, no diagnostics). The review transcript stays out of
the plan.

### Writer response for step 11 changelog-management (round 3)

Writer response:

Round 2 left two cases open. I accept both; there is no disagreement. Each now
has a focused regression test. The validation plan's Step 11 entry reads Yes
again, with a "Code review round 2 repairs" bullet in place of the missing-work
list.

1. Equal read timestamps. Ordering now uses the record's current state, not
   only the clock. `_Passes.plan` reads the record's bytes with no lock just
   before it reads the inputs (`preview_record.seen_record`) and keeps them in
   `_Planned.seen`. Under the lock, `write_record(..., seen=...)` still keeps a
   record created later. It now also keeps a record with the same time whose
   bytes are not the ones seen: another run wrote it after this run's read
   began, and the clock cannot order the two. It replaces the record seen, an
   earlier one or one that does not decode. Sequential previews therefore
   still replace each other on an unchanged clock:
   `test_two_flows_accept_the_last_preview` runs on the recorder's fixed clock
   and passes unchanged. `test_a_newer_preview_remembered_meanwhile_keeps_its_place`
   is now parametrized on a ticking and a fixed clock. It captures B's record
   inside B, before A resumes, and asserts that the record after A is that
   capture, that A returns no preview, and that an immediate `--accept` writes
   B's files. The store test
   `test_an_equal_time_keeps_a_record_written_since_it_was_seen` checks both
   outcomes of an equal time directly.
2. Residue notices on a failing locked replan. A `_noting(removed)` context
   manager adds the removed-residue notices as notes to any failure raised
   inside it, and the run then re-raises. It wraps:
   - the prompt and the locked run after a yes;
   - the locked pass after its own `check_leftover`;
   - a non-interactive preview's record write;
   - the release failure after an unchanged plan;
   - the first-pass check failure, which already carried them.

   `test_residue_removed_before_a_failing_replan_is_named_once` covers both
   cases through `run_changelog`. "after-a-yes": the brief lock removes the
   residue and the prompt answers yes after removing the header, so the
   locked replan fails. "by-the-locked-pass": a run needing no confirmation
   removes the header during its first render, and the locked pass removes
   the residue before its replan fails. Each ends with status 2, names the
   residue once in the notes, and leaves no residue directory.

### Reviewer focus for step 11 changelog-management (round 3)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-11-round-3 -->

## Round 3 by reviewer - Step 11

- Recorded: 2026-12-10T18:26:30+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 11
- Outcome: answer

### Assessed index identity for step 11 changelog-management (exchange 1) (round 3)

Baseline index tree: 824cb2981c9172688577e08ea07aa60df1a3707c

Assessed index tree: 5c005f33d44bb73f3ba3cbc252751d98bd5f32e7

### Implementation check for step 11 changelog-management (exchange 1) (round 3)

Result:

No. Step 11 has NOT been fully implemented.

The cleanup-notice finding closes. The new timestamp tie handling covers the older plan finishing second. A newer plan finishing second can still be suppressed by the older plan.

Validation plan effects:

Updated only the step 11 verdict and concrete missing work. Both hunks were attributable to the review against the recorded pre-edit validation blob.

### Pre-repair mandatory checks and coverage for step 11 changelog-management (exchange 1) (round 3)

Writer reports 9,686 tests passing, 74 affected tests green and 100% measured coverage over tools. The reviewer statically checked the delta, including both new failed-replan notice paths and fixed-clock tests, without running tests or measuring coverage. The overlap test always publishes the newer plan first. The lock-observation test instruments writes and removes only.

### Resolved validation set and sources for step 11 changelog-management (exchange 1) (round 3)

The request and independently recomputed step 11 resolver give `ghog day --full=speed --whole-suite`, source `project`. Core-owned whole-suite scope fingerprint `686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6`.

### Resolver drift and direction for step 11 changelog-management (exchange 1) (round 3)

No resolver drift in either direction.

### Repository state around validation for step 11 changelog-management (exchange 1) (round 3)

Baseline `824cb2981c9172688577e08ea07aa60df1a3707c` matches the request. Assessed tree `5c005f33d44bb73f3ba3cbc252751d98bd5f32e7`. Only the reviewed validation plan and its staging differ in the captured state. The umbrella digest matched. The staged whitespace check passed.

### Repair inventory for step 11 changelog-management (exchange 1) (round 3)

Repairs made:

- Reviewer changes concern only validation metadata. No substantive repair or literal human guidance.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`
- `tests/unit/tools/release_workflow/changelog_support.py`
- `tests/unit/tools/release_workflow/changelog_transition_support.py`
- `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py`
- `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py`
- `tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py`
- `tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_store_tdd.py`
- `tests/unit/tools/release_workflow/test_changelog_render/test_changelog_render_tdd.py`
- `tests/unit/tools/release_workflow/test_changelog_transition/__init__.py`
- `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_acceptance_flow_tdd.py`
- `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_lifecycle_tdd.py`
- `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_transition_tdd.py`
- `tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py`
- `tools/release_workflow/changelog/__init__.py`
- `tools/release_workflow/changelog/planning.py`
- `tools/release_workflow/changelog/preview_record.py`
- `tools/release_workflow/changelog/render.py`
- `tools/release_workflow/changelog/transition.py`

### Commit plan assessment for step 11 changelog-management (exchange 1) (round 3)

Independent checker exit 0, state valid, ready true, 18 paths in 7 groups, zero diagnostics. The final check also passed.

1. `perf(tests): check fixture declarations directly` — `tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py`
2. `feat(release): rebind a changelog renderer` — `tools/release_workflow/changelog/render.py`, `tests/unit/tools/release_workflow/test_changelog_render/test_changelog_render_tdd.py`
3. `feat(release): plan the released heading at release` — `tools/release_workflow/changelog/planning.py`, `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py`
4. `feat(release): store the changelog preview record` — `tools/release_workflow/changelog/preview_record.py`, `tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_store_tdd.py`
5. `feat(release): confirm and write a changelog plan` — `tools/release_workflow/changelog/transition.py`, `tools/release_workflow/changelog/__init__.py`
6. `test(release): cover the changelog transition` — `tests/unit/tools/release_workflow/changelog_support.py`, `tests/unit/tools/release_workflow/changelog_transition_support.py`, `tests/unit/tools/release_workflow/test_changelog_transition/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_transition_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_acceptance_flow_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_lifecycle_tdd.py`
7. `docs(changelog-management): record step 11 validation` — `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

### Findings and boundaries for step 11 changelog-management (exchange 1) (round 3)

Unresolved findings:

- Resolve differing same-time previews against current project inputs while holding the operation lock. Both runs can initially see no record, A can read P, B can read Q after an edit, and A can publish P before B tries to publish Q. The current comparison rejects B as superseded and leaves P remembered even though Q matches the project. The next acceptance must preview Q again. Remove the unlocked `seen_record` dependency, which also makes release planning read standalone preview bookkeeping. A locked replan on an ambiguous digest is one way to choose the current preview. Cover both publication orders at a fixed clock, sequential previews, and the step's requirement that every preview-record read and change occurs under the lock.

Boundary-crossing work:

- Group 1 retains the separately identified process-audit speed adjustment from the initial submission. No new boundary-crossing work.

### Writer instructions for step 11 changelog-management (exchange 1) (round 3)

Cover both publication orders and keep all preview-record reads under the operation lock. Preserve the completed notice repair, refresh validation, and resubmit.

### Decision rationale for step 11 changelog-management (exchange 1) (round 3)

Changes requested. Exact identity, staging attribution and commit-plan grouping pass. Writer validation is green. Completeness and behavioral coverage remain open for one preview-ordering case.

### Final reviewer decision for step 11 changelog-management (exchange 1) (round 3)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-11-round-3 -->

## Round 4 by requestor - Step 11

- Recorded: 2026-12-10T18:53:30+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 11
- Outcome: request

### Review identity for step 11 changelog-management (round 4)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 11
Review round: 4

### Code review evidence for step 11 changelog-management (round 4)

request_index_tree: 5c9a7fa81ed4c5662cfbac28f289d05b1cb00429
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: perf(tests): check fixture declarations directly
group 1 path: tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py
group 2: feat(release): rebind a changelog renderer
group 2 path: tools/release_workflow/changelog/render.py
group 2 path: tests/unit/tools/release_workflow/test_changelog_render/test_changelog_render_tdd.py
group 3: feat(release): plan the released heading at release
group 3 path: tools/release_workflow/changelog/planning.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py
group 4: feat(release): store the changelog preview record
group 4 path: tools/release_workflow/changelog/preview_record.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_store_tdd.py
group 5: feat(release): confirm and write a changelog plan
group 5 path: tools/release_workflow/changelog/transition.py
group 5 path: tools/release_workflow/changelog/__init__.py
group 6: test(release): cover the changelog transition
group 6 path: tests/unit/tools/release_workflow/changelog_support.py
group 6 path: tests/unit/tools/release_workflow/changelog_transition_support.py
group 6 path: tests/unit/tools/release_workflow/test_changelog_transition/__init__.py
group 6 path: tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_transition_tdd.py
group 6 path: tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_acceptance_flow_tdd.py
group 6 path: tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_lifecycle_tdd.py
group 7: docs(changelog-management): record step 11 validation
group 7 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/changelog_support.py
staged path: tests/unit/tools/release_workflow/changelog_transition_support.py
staged path: tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py
staged path: tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_store_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_render/test_changelog_render_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_transition/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_acceptance_flow_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_lifecycle_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_transition_tdd.py
staged path: tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py
staged path: tools/release_workflow/changelog/__init__.py
staged path: tools/release_workflow/changelog/planning.py
staged path: tools/release_workflow/changelog/preview_record.py
staged path: tools/release_workflow/changelog/render.py
staged path: tools/release_workflow/changelog/transition.py
```

### Validation scope for step 11 changelog-management (round 4)

Validation scope: the whole suite.

### Requestor assessment for step 11 changelog-management (round 4)

Step 11 is fully implemented after the repairs of review rounds 1 to 3: every
deliverable the plan lists for it is in the staged work, each repair has a
focused regression test, and the validation plan's Step 11 section records it
with its evidence and the seven differences from the plan's sketch.

- Tests: `ghog day --full=speed --whole-suite`, the speed level of the
  command `pw scope day` resolves for this effort, run again on the
  round 3 repaired staged tree, reports 9690 tests passing, coverage 100
  over `tools`, no duration outlier and no exclusion (`exit=0`,
  `proof=speed`), check and the 78 affected tests green. Before it,
  `ghog single` on
  `test_changelog_transition`, `test_changelog_preview_record`,
  `test_managed_transition` and `test_operation_lock` (the plan's
  readiness run) plus `test_changelog_planning` and
  `test_changelog_render` passed 256 tests (exit 0), none in the CPU band.
  Every Step 11 test measures 0.078 s of CPU or less; no exclusion was
  added. In round 3 the same walk reported 9686 tests, coverage 100, no
  outlier and no exclusion.
- Round 3 repair (details in the writer response): no pass reads the
  preview record, so it is read and changed only under the lock and release
  planning reads none of it; a record of another plan with the same time is
  settled by a replan from a fresh read under the held lock, the record of
  the current plan staying whichever run remembers first; both orders,
  sequential previews and the reads under the lock are tested.
- Round 2 repairs: equal clock readings are tested on a fixed clock (their
  first ordering was replaced in round 3); residue removed before a locked
  replan that fails, after a yes or by the locked pass, is named once in
  the failure's notes.
- Round 1 repairs: a preview remembered
  with the time its read began never displaces a newer record of another
  run, and then returns no preview; a failed record removal after an
  applied write keeps the written plan with status 1; a failed write keeps
  the record; residue removed under a brief lock is named once; an
  interactive replan newly needing confirmation says to run again without
  `--accept`; a release plans only the `version.txt` version, refused
  before any render otherwise, and its evidence carries `plan.target`.
- Test budget: an earlier speed walk on a loaded machine (1 h 34 min against
  4.5 min for the green one) failed only on two unused-fixture declaration cases of
  `test_audit_declarations_tdd.py`, outside this step, at 0.44 and 0.55 s of
  CPU against the 0.25 s band top; alone they cost 0.03 s or less. As Step 10
  did for the mark checks of the same file (a user decision then), the six
  cases now call the declaration check directly on a decorated stand-in
  fixture, at 0.016 s or less; real sessions in that file still prove that
  an invalid declaration stops every test.
- Plan-named tests: the store keeps a later record, replaces an earlier or
  damaged one and removes only for its digest; the flow tests check with the
  lock record present on every record change. An ordinary refresh
  provisions once and renders once; the write order follows the design's
  classes; a failure after the first write restores the set with the rules
  file `init` created; a cleanup failure after the boundary keeps the
  writes; an empty plan under another lock is status 1. The acceptance flow
  covers every case the plan names, including
  `test_renamed_group_between_passes_stops` and
  `test_comment_edit_between_passes_keeps_confirmation`, and redirected stdin
  through `invocation.create_context(stdin_console=False)`, whose policy
  never calls `confirm`. The lifecycle tests cover the released heading and
  write set, the pending repartition, apply under a held lock with a lock
  factory that fails on any acquisition, the kept evidence and restore
  handle, three refusals before any write, and the read-only entry points;
  every round 1 repair adds its regression test (writer response).
- Repair found by the tests: a first record where `docs/` does not exist
  failed and was restored, because the shared transition creates no folder;
  missing folders of created files are now created before the transition,
  with a regression test.
- Completion grep: `rg -n 'print\(|sys\.stdout' tools/release_workflow/changelog`
  finds nothing.
- Static checks: ruff, pyright strict and radon (grade B or better, the
  release check moved out of `_revision` to keep it at B) are clean
  on the changed modules and tests; markdownlint and cSpell report nothing
  on the changed validation plan.
- Coverage: pytest-cov on the four test folders measures 100% of the lines
  and branches (after the round 3 repair as well)
  of `transition.py`, `preview_record.py`, `planning.py` and `render.py`,
  with no pragma.
- Architecture: the transition composes the domain modules with injected
  ports (git-cliff starter, `confirm`, `TransitionPorts`) and prints
  nothing; only the standalone flow takes and releases the lock; item 5's
  apply only verifies the lock it is given. Planning and inputs still import
  no lock or write module.
- Performance: both passes share one render cache, so unchanged inputs
  render once; the second read is the design's fresh read; the only new
  sort ranks the write set, bounded by the number of files.
- Feature integrity: planning and rendering behave as before without the new
  arguments; nothing calls the transition before Step 13.
- Line counts: `transition.py` 521 (advisory 400, over it by the repairs
  of rounds 1 to 3), `preview_record.py` 169 (about 110),
  `planning.py` 581 (over the 550 advisory, under the 650 ceiling); the new
  test files 136, 330, 496 and 193 lines (estimates 110, 320, 470 and 240).

### Implementation report for step 11 changelog-management (round 4)

Step 11 confirms, locks, plans again and writes Step 10's generated plan
through the shared recoverable transition, keeps the preview record under the
operation lock, and gives item 5's release lifecycle its four entry points.
Nothing prints: `run_changelog` returns a result that Step 13's command will
render. No command reaches the transition yet.

- `tools/release_workflow/changelog/transition.py` (new):
  - `ChangelogContext` is a protocol: planning's `project`, `configuration`
    and `git`, plus `artifacts` and `non_interactive`; `InvocationContext`
    fits it. `ChangelogPorts(starter, confirm, transition)` holds the
    git-cliff starter, the prompt that shows a preview and answers yes or
    no, and the shared `TransitionPorts`.
    `ChangelogResult(status, written, preview, notices, diagnostics)` is
    what a run ends with.
  - `run_changelog(context, request, ports)`: the first pass provisions
    git-cliff once (the preflight), reads the inputs, validates the project
    `cliff.toml` or the default for the preflight's pin, copies it privately
    and plans with no lock. A status 2 failure of that pass holds the lock
    briefly when the artifact home exists, so leftover evidence of either
    domain (status 2) or another operation's lock (status 1) replaces it;
    completed residue removed meanwhile is added to the failure as notes.
  - A plan that needs confirmation where no prompt is possible (the
    context's `non_interactive`, or a request that is not interactive)
    prepares the home, holds the lock, checks the evidence, writes the
    record of its digest with the time its read began (`_Planned.read_at`,
    taken from the transition clock before the read) and returns status 1
    with the preview. No pass reads the record. A record of another plan
    with the same time is settled by `_Run.current_digest`, a replan from a
    fresh read under the held lock. When `write_record` keeps a record of
    another plan, read later or current by that replan, the run returns
    status 1 with no preview, saying another run remembered its preview
    and this one is not of the current changelog files. An
    interactive run reconciles the same way, releases the lock, then calls
    `confirm` with the preview text; a no is status 1 with nothing written.
    Residue removed under these brief locks is named once in the result's
    notices; `_noting` adds it to the notes of any later failure, a locked
    replan failing after a yes included, and the locked pass does the same
    for residue it removes itself.
  - Every run that goes on prepares the home and takes the lock, an empty
    plan included, so contention is status 1 and never `unchanged`. It
    removes completed standalone residue with a notice; other evidence
    stops it with status 2. Under the lock, `--accept` reads the record
    (none: status 1, saying to preview first); the second pass reads
    `.release.ini` again, validates and copies `cliff.toml` again, rebinds
    the renderer to that copy and reuses every render whose range,
    configuration bytes and pin are unchanged. A confirmed plan (a yes, or
    the remembered digest for `--accept`) is written only when the second
    plan has that digest; otherwise status 1 with the new preview, which an
    `--accept` run remembers. A plan that needed no confirmation is written,
    then forgets any record once applied or unchanged (a failed write keeps
    it), unless it now needs one: status 1 with its preview, remembered when
    no prompt is possible, else saying to run again to confirm it, with no
    `--accept` advice. `--accept` on a run with nothing to confirm adds a
    notice.
  - `ordered_writes(root, plan)` ranks created archives, replaced archives,
    the root, the rules file, the provenance record and deleted archives,
    each class in the plan's byte order, and maps planning's `WriteAction`
    to the shared `FileAction` by value. Missing folders of created files,
    such as `docs/` for a first record, are created through
    `managed_files.prepare_directory` before `apply_writes`, which runs
    under the owner `standalone` with the changelog domain's messages and the
    evidence labelled with `plan.target`; after the completion boundary
    `_forget` removes the record of the applied digest, and a removal failure
    keeps the written plan and managed diagnostics with status 1, naming the
    record that remains.
  - A lock release failure after an unchanged plan raises a
    `TransitionError` with status 1; after a write it is status 1 with the
    files kept; after a remembered preview, status 1 with the record kept.
  - Item 5:
    `plan_release_changelog(context, *, version, release_date, ports)`
    plans with the captured date, refuses any version but the one
    `version.txt` prepares with status 2 before any render, and fails with
    status 2 and the preview on a pending repartition;
    `apply_release_changelog(context, plan, *, lifecycle, ports)` takes no
    version: it labels the evidence with `plan.target`. It
    refuses a standalone or empty transaction (status 2) and a lock not held
    for this project (status 1), never acquires or releases the lock, checks
    evidence under the transaction, writes in the same order and returns
    the `ManagedResult` with its restore handle, the evidence kept
    `complete`; `validate_curated_release(context, version)` and
    `release_rules(context)` only read.
- `tools/release_workflow/changelog/preview_record.py`: `read_record`,
  `write_record(..., replace, current_digest)` and
  `remove_record(..., digest, remove)` in the prepared artifact home. A
  write reads the record again and keeps one created later; for a record of
  another plan created at the same time it calls `current_digest`, the
  caller's replan under the same lock, and keeps the record of the plan it
  gives; it replaces an earlier record, one of the same plan or an
  undecodable one; a removal reads it
  again and removes only a record holding the digest, or any record for
  `None`. The path is authorized by `managed_files.authorize_write`; the
  callers hold the lock and pass the transition's ports.
- `tools/release_workflow/changelog/planning.py`:
  `ChangelogRequest.release_date` (default `None`); when it is set,
  `_check_release_target` refuses any version but the one `version.txt`
  prepares (status 2, before any render) and no revision is planned; the
  target section gets `released_heading(version, date, title)` and its
  record baseline, and the assembly is checked at release.
  `ChangelogPlan.target` holds the classified core version. The file is 581
  lines, over the 550 advisory and under the 650 ceiling.
  `test_changelog_planning_pbt.py` builds its plans with a target.
- `tools/release_workflow/changelog/render.py`:
  `Renderer.rebound(path, config)` returns a renderer over the new copy and
  bytes, sharing the
  starter, cache and pin; an unused preflight moves to it, so only the
  latest renderer closes it.
- `tools/release_workflow/changelog/__init__.py`: the docstring names the
  transition and the record store; CRLF line endings kept.
- Tests: `changelog_support.transition_context` places a project in the
  sandbox's repository `A`, whose artifact home Git can prepare;
  `changelog_transition_support.py` holds the projects (`linked_project` is
  the cheapest repartition, a root link to an archive no longer declared),
  ports over the managed-write recorder, the `Prompt` fake, a lock whose
  release fails, the record reader and `remembered`, which writes a record
  of another plan at a given time. `test_changelog_transition/` holds
  the transition, acceptance flow and lifecycle tests, with the round 1 to 3
  regression tests named in the writer response;
  `test_changelog_preview_record_store_tdd.py` the store; one test each in
  the render and planning folders covers `rebound` and the release date.
- `tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py`
  (outside this step's file list): the six unused-fixture declaration cases
  build each declaration on a decorated stand-in fixture and call
  `AuditSession._declarations` with a fixture index, instead of starting an
  embedded pytest session each; a loaded speed walk had measured two of
  them over the CPU band.
- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`: Step 11
  reads Yes again with seven differences from the plan's sketch:
  `release_date`, the plan's `target`, `Renderer.rebound`, the store's
  ports, the entry points' extra parameters, the named port and result
  shapes, and the folder creation; a "Code review round 1 repairs" bullet
  and the "Code review round 2 repairs" and "Code review round 3 repair"
  bullets replace the missing-work
  list; a test budget note; its opening summary
  lists Steps 1 to 11 as implemented.

Writer notes: `.reviews/a.changelog-management.step11.journal.md` and
`.reviews/a.changelog-management.step11.handoff.md`.

### Change summary for step 11 changelog-management (round 4)

Staged paths (18), unchanged since round 2, grouped in the root `a.commit`
from least to most dependent; round 4 amends the bodies of groups 4, 5, 6
and 7 for the round 3 repair:

1. `perf(tests): check fixture declarations directly`:
   `tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py`
2. `feat(release): rebind a changelog renderer`:
   `tools/release_workflow/changelog/render.py`,
   `tests/unit/tools/release_workflow/test_changelog_render/test_changelog_render_tdd.py`
3. `feat(release): plan the released heading at release`:
   `tools/release_workflow/changelog/planning.py`,
   `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py`
4. `feat(release): store the changelog preview record`:
   `tools/release_workflow/changelog/preview_record.py`,
   `tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_store_tdd.py`
5. `feat(release): confirm and write a changelog plan`:
   `tools/release_workflow/changelog/transition.py`,
   `tools/release_workflow/changelog/__init__.py`
6. `test(release): cover the changelog transition`:
   `tests/unit/tools/release_workflow/changelog_support.py`,
   `tests/unit/tools/release_workflow/changelog_transition_support.py`,
   `tests/unit/tools/release_workflow/test_changelog_transition/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_transition_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_acceptance_flow_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_lifecycle_tdd.py`
7. `docs(changelog-management): record step 11 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Group 1 changes one existing test file and imports nothing new; groups 2 to 4
change one existing module each with its tests and import only existing
modules; group 5 imports groups 2 to 4 and the shared transition, lock and
artifact modules; group 6 imports group 5 and existing test support. Every
commit imports cleanly, and each commit's tests pass at that commit: the
property test that builds a `ChangelogPlan` moves with the field. The bodies
of groups 3, 5, 6 and 7 describe the round 1 repairs, and those of groups 4,
5 and 7 the round 2 repairs, and those of groups 4 to 7 the round 3
repair. Every staged path
is LF in the index except the package `__init__.py`, which was CRLF before
this step and stays so. `commit-plan-check.bat --format json` reports the plan
valid and ready (exit 0, no diagnostics). The review transcript stays out of
the plan.

### Writer response for step 11 changelog-management (round 4)

Writer response:

Round 3 left one case open. I accept it and the requested direction, with no
disagreement. The validation plan's Step 11 entry reads Yes again, with a "Code
review round 3 repair" bullet in place of the missing-work list. The round 2
notice repair is unchanged.

1. Same-time previews of different plans. The unlocked record read is gone:
   `seen_record` and `_Planned.seen` are removed, so no pass reads the
   preview record. Release planning therefore reads no standalone preview
   bookkeeping, and the record is read and changed only with the lock held.
   Under the lock, `write_record(prepared, record, *, replace, current_digest)`
   still keeps a record created later. When it meets a record of another
   plan with the same time, it calls `current_digest`, which is
   `_Run.current_digest`: a replan from a fresh read under the same held
   lock, reusing unchanged renders. The new record replaces the old one only
   when it holds the plan that replan gives. Otherwise the record stays, and
   this run's preview is neither remembered nor returned. The diagnostic now
   says another run remembered its preview and this one is not of the
   current changelog files. That wording holds whether the other record is
   current or, after a third edit, neither is. An earlier record, one of the
   same plan or an undecodable one is replaced, and those writes ask for no
   replan.

   Coverage:
   - The first order on a fixed clock, where B remembers first:
     `test_a_newer_preview_remembered_meanwhile_keeps_its_place[fixed-clock]`.
     A's replan reads B's notes, so B's record stays. A returns no preview,
     and an immediate `--accept` writes B's files.
   - The other order, which the finding describes:
     `test_an_older_preview_remembered_first_gives_way_to_the_current_one`.
     B reads the edited notes. A runs inside B's first render with the edit
     undone, remembers its preview first, and the edit is redone. B then
     meets A's record of the same time, and its replan reads B's notes. B's
     record replaces A's, B returns its preview, and an immediate `--accept`
     writes B's files. On the fixed clock the order of the two reads cannot
     be told apart, so this is the state the finding describes. The test
     fails with the round 3 code.
   - Sequential previews on the recorder's fixed clock:
     `test_two_flows_accept_the_last_preview`. The second flow meets the
     first flow's record of the same time, and its locked replan settles
     it; `--accept` then writes the second flow's files.
   - Reads under the lock: the flow tests' watcher now notes each read of
     the record through `Path.read_bytes`, which is the store's only read,
     and each change through the ports, with whether the lock record exists
     at that moment. The preview test sees a read then a change. The
     `--accept` test sees two reads then a change. The second of two flows
     sees a read then a change. Every one happens with the lock held.
   - The store: `test_an_equal_time_keeps_the_record_of_the_current_plan`
     covers the record's plan being current, neither plan being current,
     and the new plan being current. `test_an_equal_time_of_the_same_plan_needs_no_replan`
     covers the same plan. The other store tests pass a stand-in that fails
     if a replan is asked.

### Reviewer focus for step 11 changelog-management (round 4)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-11-round-4 -->

## Round 4 by reviewer - Step 11

- Recorded: 2026-12-10T18:57:25+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 11
- Outcome: answer

### Assessed index identity for step 11 changelog-management (exchange 1) (round 4)

Baseline index tree: 5c9a7fa81ed4c5662cfbac28f289d05b1cb00429

Assessed index tree: 5c9a7fa81ed4c5662cfbac28f289d05b1cb00429

### Implementation check for step 11 changelog-management (exchange 1) (round 4)

Result:

Yes. Step 11 implements the confirmed changelog transition and the release lifecycle entry points. The previous finding is closed. With a fixed clock, different preview digests trigger a fresh plan under the operation lock. Both publication orders and sequential previews retain the preview that can immediately be accepted. If neither candidate matches, the incoming stale preview cannot displace the record. The transition tests observe the lock at each record read, replacement and removal.

Validation plan effects:

The staged step 11 Yes entry describes the implemented behavior and the regression cases. It required no reviewer edit.

### Pre-repair mandatory checks and coverage for step 11 changelog-management (exchange 1) (round 4)

The writer reports 78 affected tests passing and 9,690 passing in the whole-suite speed walk with 100% measured coverage over tools, no duration outliers and no exclusions. The reviewer independently checked the resolver, staged tests, coverage evidence and repository state. Test execution and coverage measurement are attributed to the writer.

### Resolved validation set and sources for step 11 changelog-management (exchange 1) (round 4)

The request and independently recomputed step 11 resolver give `ghog day --full=speed --whole-suite`, source `project`. Core-owned whole-suite scope fingerprint `686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6`.

### Resolver drift and direction for step 11 changelog-management (exchange 1) (round 4)

No resolver drift in either direction.

### Repository state around validation for step 11 changelog-management (exchange 1) (round 4)

Baseline `5c9a7fa81ed4c5662cfbac28f289d05b1cb00429` matches the request. Assessed tree `5c9a7fa81ed4c5662cfbac28f289d05b1cb00429`. The validation-state comparison was clean. The umbrella digest matched. The staged whitespace check passed.

### Repair inventory for step 11 changelog-management (exchange 1) (round 4)

Repairs made:

- No reviewer repairs or literal human guidance.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`
- `tests/unit/tools/release_workflow/changelog_support.py`
- `tests/unit/tools/release_workflow/changelog_transition_support.py`
- `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py`
- `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py`
- `tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py`
- `tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_store_tdd.py`
- `tests/unit/tools/release_workflow/test_changelog_render/test_changelog_render_tdd.py`
- `tests/unit/tools/release_workflow/test_changelog_transition/__init__.py`
- `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_acceptance_flow_tdd.py`
- `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_lifecycle_tdd.py`
- `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_transition_tdd.py`
- `tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py`
- `tools/release_workflow/changelog/__init__.py`
- `tools/release_workflow/changelog/planning.py`
- `tools/release_workflow/changelog/preview_record.py`
- `tools/release_workflow/changelog/render.py`
- `tools/release_workflow/changelog/transition.py`

### Commit plan assessment for step 11 changelog-management (exchange 1) (round 4)

Independent checker exit 0, state valid, ready true, 18 paths in 7 groups, zero diagnostics. The final check also passed.

1. `perf(tests): check fixture declarations directly` — `tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py`
2. `feat(release): rebind a changelog renderer` — `tools/release_workflow/changelog/render.py`, `tests/unit/tools/release_workflow/test_changelog_render/test_changelog_render_tdd.py`
3. `feat(release): plan the released heading at release` — `tools/release_workflow/changelog/planning.py`, `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_planning/test_changelog_planning_pbt.py`
4. `feat(release): store the changelog preview record` — `tools/release_workflow/changelog/preview_record.py`, `tests/unit/tools/release_workflow/test_changelog_preview_record/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_preview_record/test_changelog_preview_record_store_tdd.py`
5. `feat(release): confirm and write a changelog plan` — `tools/release_workflow/changelog/transition.py`, `tools/release_workflow/changelog/__init__.py`
6. `test(release): cover the changelog transition` — `tests/unit/tools/release_workflow/changelog_support.py`, `tests/unit/tools/release_workflow/changelog_transition_support.py`, `tests/unit/tools/release_workflow/test_changelog_transition/__init__.py`, `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_transition_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_acceptance_flow_tdd.py`, `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_lifecycle_tdd.py`
7. `docs(changelog-management): record step 11 validation` — `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

### Findings and boundaries for step 11 changelog-management (exchange 1) (round 4)

Unresolved findings: None.

Boundary-crossing work: None.

### Writer instructions for step 11 changelog-management (exchange 1) (round 4)

No further changes requested for step 11. The requestor owns the commit decision.

### Decision rationale for step 11 changelog-management (exchange 1) (round 4)

All six criteria pass. The plan, step, round, occurrence and index tree match the request. The staged implementation completes step 11. Writer validation and coverage meet the resolved whole-suite speed gate. All 18 staged paths are accounted for, including the separately grouped speed adjustment. No findings remain open. The independent commit-plan checker accepts all seven groups.

### Final reviewer decision for step 11 changelog-management (exchange 1) (round 4)

Decision: commit-ready (advisory). The evidence floor is complete, but this recommendation does not authorize a commit; authority remains at the durable human gate.

<!-- review-entry-id: answer-step-11-round-4 -->

## Round 4 by human - Step 11 - human-confirmation

- Recorded: 2026-12-10T19:17:18+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 11
- Outcome: human-confirmation

Human choice: Commit
Outcome: continue-owning-workflow

<!-- review-entry-id: human-confirmation-round-4 -->

## Round 1 by requestor - Step 12

- Recorded: 2026-12-11T08:56:34+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Implementation step: 12
- Outcome: request

### Review identity for step 12 changelog-management (round 1)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 12
Review round: 1

### Code review evidence for step 12 changelog-management (round 1)

request_index_tree: cfe996dad9cadec9bb310a096bc4d83a53cb88f2
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: perf(tests): check imported fixtures directly
group 1 path: tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py
group 2: perf(tests): confirm the write order in one run
group 2 path: tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_transition_tdd.py
group 3: test(release): record changelog parity inputs
group 3 path: .gitattributes
group 3 path: .vscode/settings.json
group 3 path: tests/unit/tools/release_workflow/changelog_parity_support.py
group 3 path: tests/unit/tools/release_workflow/changelog_parity_recorder.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/index.json
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/cliff.1.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/cliff.2.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/cliff.3.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/engine.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/git.json
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/input/changelog-header.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/input/version.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/legacy.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.latest/cliff.1.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.latest/engine.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.latest/git.json
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.latest/input/CHANGELOG.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.latest/input/changelog-header.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.latest/input/version.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.latest/legacy.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/cliff.1.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/engine.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/git.json
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/input/.changelog.fixes
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/input/CHANGELOG.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/input/changelog-header.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/input/version.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/legacy.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/cliff.1.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/cliff.2.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/cliff.3.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/engine.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/git.json
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/input/changelog-header.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/input/version.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/legacy.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.latest/cliff.1.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.latest/engine.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.latest/git.json
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.latest/input/CHANGELOG.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.latest/input/changelog-header.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.latest/input/version.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.latest/legacy.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/cliff.1.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/cliff.2.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/cliff.3.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/engine.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/git.json
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/input/changelog-header.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/input/version.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/legacy.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.latest/cliff.1.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.latest/engine.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.latest/git.json
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.latest/input/CHANGELOG.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.latest/input/changelog-header.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.latest/input/version.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.latest/legacy.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.first/cliff.1.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.first/engine.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.first/git.json
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.first/input/changelog-header.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.first/input/version.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.first/legacy.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.latest/cliff.1.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.latest/engine.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.latest/git.json
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.latest/input/CHANGELOG.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.latest/input/changelog-header.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.latest/input/version.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.latest/legacy.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/cliff.default.toml
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/cliff.sort_commits.toml
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/cliff.topo_order.toml
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/cliff.topo_order_commits.toml
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/head.default.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/head.sort_commits.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/head.topo_order.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/head.topo_order_commits.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.1.0.default.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.1.0.sort_commits.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.1.0.topo_order.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.1.0.topo_order_commits.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.2.0.default.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.2.0.sort_commits.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.2.0.topo_order.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.2.0.topo_order_commits.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.first/cliff.1.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.first/engine.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.first/git.json
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.first/input/changelog-header.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.first/input/version.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.first/legacy.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.latest/cliff.1.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.latest/engine.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.latest/git.json
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.latest/input/CHANGELOG.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.latest/input/changelog-header.md
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.latest/input/version.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.latest/legacy.md
group 4: test(release): replay the parity recordings
group 4 path: tests/unit/tools/release_workflow/test_changelog_parity/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_parity/test_changelog_parity_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_parity/test_changelog_membership_tdd.py
group 5: docs(changelog-management): record step 12 validation
group 5 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: .gitattributes
staged path: .vscode/settings.json
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/changelog_parity_recorder.py
staged path: tests/unit/tools/release_workflow/changelog_parity_support.py
staged path: tests/unit/tools/release_workflow/test_changelog_parity/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/index.json
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/cliff.1.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/cliff.2.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/cliff.3.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/engine.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/git.json
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/input/changelog-header.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/input/version.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/legacy.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.latest/cliff.1.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.latest/engine.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.latest/git.json
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.latest/input/CHANGELOG.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.latest/input/changelog-header.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.latest/input/version.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.latest/legacy.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/cliff.1.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/engine.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/git.json
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/input/.changelog.fixes
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/input/CHANGELOG.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/input/changelog-header.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/input/version.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/legacy.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/cliff.1.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/cliff.2.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/cliff.3.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/engine.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/git.json
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/input/changelog-header.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/input/version.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/legacy.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.latest/cliff.1.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.latest/engine.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.latest/git.json
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.latest/input/CHANGELOG.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.latest/input/changelog-header.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.latest/input/version.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.latest/legacy.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/cliff.1.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/cliff.2.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/cliff.3.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/engine.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/git.json
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/input/changelog-header.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/input/version.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/legacy.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.latest/cliff.1.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.latest/engine.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.latest/git.json
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.latest/input/CHANGELOG.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.latest/input/changelog-header.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.latest/input/version.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.latest/legacy.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.first/cliff.1.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.first/engine.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.first/git.json
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.first/input/changelog-header.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.first/input/version.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.first/legacy.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.latest/cliff.1.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.latest/engine.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.latest/git.json
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.latest/input/CHANGELOG.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.latest/input/changelog-header.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.latest/input/version.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.latest/legacy.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/cliff.default.toml
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/cliff.sort_commits.toml
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/cliff.topo_order.toml
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/cliff.topo_order_commits.toml
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/head.default.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/head.sort_commits.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/head.topo_order.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/head.topo_order_commits.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.1.0.default.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.1.0.sort_commits.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.1.0.topo_order.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.1.0.topo_order_commits.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.2.0.default.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.2.0.sort_commits.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.2.0.topo_order.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.2.0.topo_order_commits.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.first/cliff.1.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.first/engine.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.first/git.json
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.first/input/changelog-header.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.first/input/version.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.first/legacy.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.latest/cliff.1.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.latest/engine.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.latest/git.json
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.latest/input/CHANGELOG.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.latest/input/changelog-header.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.latest/input/version.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.latest/legacy.md
staged path: tests/unit/tools/release_workflow/test_changelog_parity/test_changelog_membership_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_parity/test_changelog_parity_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_transition_tdd.py
staged path: tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py
```

### Validation scope for step 12 changelog-management (round 1)

Validation scope: the whole suite.

### Requestor assessment for step 12 changelog-management (round 1)

Step 12 is fully implemented: every deliverable the plan lists for it is in the
staged work, and the validation plan's Step 12 section records it with every
observed difference from the legacy root and its reason.

- Tests: `ghog day --full=speed --whole-suite`, the speed level of the
  command `pw scope day` resolves for this effort, reports 9744 tests
  passing, coverage 100 over `tools`, no duration outlier and no exclusion
  (`exit=0`), check and the 62 affected tests green. Before it,
  `ghog day --whole-suite`, the command `pw scope day` prints, reported
  `exit=0`, and `ghog single` on `test_changelog_parity` (the plan's
  readiness run after the recorder) passed its 54 tests; at speed level
  every one is proven, the slowest at 0.031 s of CPU. No exclusion was
  added.
- Test budget: the first whole-suite speed walk failed only on the untouched
  `test_imported_fixture_resolution[imported]` case of
  `test_audit_declarations_tdd.py` (0.156 s of lifecycle CPU against the
  0.100 s ceiling), and Step 11's `test_the_writes_follow_the_design_classes`
  lost its proof after three runs at 0.109 s. As in Steps 10 and 11, both
  were made cheaper rather than run again: the imported-fixture cases now
  check declarations directly (0.016 s or less) and the write-order case
  confirms with an interactive yes in one run (0.031 s). Real collection and
  the acceptance flow tests keep what each covered before.
- Recordings: the recorder ran twice by hand with Git 2.56.0, Git for
  Windows' bash 5.3, Perl 5.42.3 and the provisioned git-cliff 2.14.2, the
  second run checking the recorded tag refs. The completion search
  `rg -n '[A-Za-z]:[\\/]|/Users/|/home/' tests/unit/tools/release_workflow/test_changelog_parity`
  finds nothing.
- Plan-named checks: root-only output equal to the legacy root apart from the
  listed differences, each required to apply; the `### 🔨 Build` group equal
  to `sed`'s bytes and last; membership as a count per commit with the order
  checked apart; `test_duplicated_entry_fails`; every recorded file listed
  with its SHA-256; source digests with CRLF read as LF, one source fed in
  both forms; a missing ref list and a stale digest refused.
- Static checks: ruff, pyright strict and radon are clean through the
  groundhog check stage; markdownlint and cSpell report nothing on the
  staged Markdown, the recorded changelog copies included after two words
  were added to the project and user dictionaries.
- Coverage: Step 12 changes no file under `tools`, so the gate's 100% stays;
  the staged Python files are outside it and every top-level symbol in them
  is referenced (validation plan, coverage row).
- Architecture: every new file is test-side; the recorder and the replay
  plan through one call, `changelog_parity_support.plan_root`; only the
  recorder starts processes, the tests start none.
- Performance: each test module reads `index.json` once; declaring a case's
  graph is linear in its commits; no comparison is quadratic.
- Feature integrity: no production file changed; the `-text` attribute
  covers only the recordings.

### Implementation report for step 12 changelog-management (round 1)

Step 12 adds the by-hand parity recorder, its committed recordings and two
process-free replay test files. No production file changes.

- `tests/unit/tools/release_workflow/changelog_parity_support.py` (new):
  the frozen commit `cb525363238b242ee1e5f189b1b762d4fb309f06`, the four
  digested sources (`render.py`, `compose.py`, `rules.py`, the default
  `cliff.toml`), the recorded layout as typed dictionaries (`Index`, `Case`,
  `Render`, `Frozen`, `FrozenRef`, `Membership`, `MembershipRange`,
  `MembershipRun`, `RecordedTag`, `Observations`), `load_index`,
  `placeholders` (the private configuration copy after `-c` written
  `<config>`, the root after `-w` written `<root>`) and `plan_root`, which
  plans as Step 11's first pass does and returns the planned root bytes, or
  the existing ones when the plan leaves the root alone. The recorder calls
  it with the real starter and the replay with the fake one.
- `tests/unit/tools/release_workflow/changelog_parity_recorder.py` (new,
  504 lines, run by hand only): `main(argv)` with `--output`. It builds
  every input in a temporary directory outside the repository with item 3's
  evidence Git environment and provisions 2.14.2 through item 3, wrapping
  the launch seam so each render's argument vector and output are kept.
  - llm-shared at the frozen commit is fetched into a new repository with
    exactly the 12 tag refs that commit reaches, then checked out detached;
    a later recording reuses the index's ref list and fails on a moved tag.
  - Five snapshot histories from item 3's fast-import fixture, as ref edits:
    marker below HEAD, marker on HEAD, markers only, no tag, legacy
    spellings. Each is recorded `.first` (no root) and `.latest` (seeded
    from the engine's first root); llm-shared once.
  - Per case: input files, the engine's planned root (`engine.md`) and
    renders (`cliff.N.txt`), the Git observations planning read
    (`git.json`: HEAD, tag records, commit graph), and the root that
    `update-changelog.sh latest` leaves (`legacy.md`), run unchanged with
    Git for Windows' bash from the dev_workflow files of the submodule commit
    the frozen commit records, `PRGS` naming a copy of the provisioned
    2.14.2.
  - Membership: the fixture plus an unvalidated release `v0.2.1` between its
    markers; the shipped default `cliff.toml` with `tag_pattern`,
    `skip_tags`, `ignore_tags` and `count_tags` set, a body writing one
    commit ID per entry and its comment lines dropped; each range of the
    release history rendered with the default ordering, `topo_order`,
    `topo_order_commits` and `sort_commits = "newest"`.
  - `index.json`: recording date with its offset, pin, tool versions, frozen
    commit with its submodule commits and tag refs, source digests, cases,
    membership ranges and runs, and the SHA-256 of every recorded file.
- `tests/unit/tools/release_workflow/test_changelog_parity/recorded/` (new):
  11 cases, 4 membership configurations and 12 membership renders,
  `index.json`.
- `test_changelog_parity/test_changelog_parity_tdd.py` (new, 378 lines):
  - Each case replays over the repository simulation (`git.json` declared)
    and the fake starter: the requests equal the recorded argument vectors
    and the planned root equals `engine.md`.
  - Legacy's root becomes the engine's by the case's listed differences, in
    order, each required to change the text: nearest tag, marker sections,
    dated headings, hash-free heading. The final bytes equal `engine.md`.
  - The llm-shared `### 🔨 Build (v0.14.0)` group equals legacy's bytes and
    is the last group of its section.
  - Index tests: listing (changed, missing, unlisted file reported), current
    source digests, stale or missing digest refused, LF and CRLF forms of one
    source giving the recorded digest, frozen tag refs present and equal to
    the llm-shared observations, missing or incomplete refs refused, dated
    index, no absolute path.
- `test_changelog_parity/test_changelog_membership_tdd.py` (new, 176 lines):
  fixture facts; the commit-group policy read from the recorded
  configuration skipping exactly six commits; per render, the IDs equal the
  range's kept IDs as a count per commit; `test_duplicated_entry_fails`;
  only `sort_commits` changes the order, to the default's reverse; each
  render requests the recorded argument vector over the recorded
  configuration's bytes.
- `test_changelog_parity/__init__.py` (new): package docstring.
- `.gitattributes`: `recorded/** -text`, so recorded bytes stay exact.
- `.vscode/settings.json`: `llmup's` and `pytest's`, two words of the
  recorded llm-shared changelog copies, which cannot be reworded.
- `test_audit_declarations_tdd.py` (test budget): the three imported-fixture
  cases call the declaration check directly with a decorated stand-in
  definition hashed by identity, instead of an embedded pytest session.
- `test_changelog_transition_tdd.py` (test budget): the write-order case
  confirms the split with an interactive yes in one run instead of a preview
  and `--accept`.
- Validation plan: Step 12 analysis, implementation, the four observed kinds
  of difference with their reasons (hash-free heading, marker sections,
  range from the nearest tag including a history with no tag, dated released
  headings), the listed differences these inputs do not show, the recorded
  deviations from the plan (the support module, the membership configuration
  built from the shipped default, the frozen clone limited to the tags the
  frozen commit reaches), line budgets, test budget and evidence.

Writer notes: `.reviews/a.changelog-management.step12.journal.md` and
`.reviews/a.changelog-management.step12.handoff.md`.

### Change summary for step 12 changelog-management (round 1)

Staged paths (106), grouped in the root `a.commit` from least to most
dependent:

1. `perf(tests): check imported fixtures directly`:
   `tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py`
2. `perf(tests): confirm the write order in one run`:
   `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_transition_tdd.py`
3. `test(release): record changelog parity inputs`:
   `.gitattributes`, `.vscode/settings.json`,
   `tests/unit/tools/release_workflow/changelog_parity_support.py`,
   `tests/unit/tools/release_workflow/changelog_parity_recorder.py`, and the
   96 files under
   `tests/unit/tools/release_workflow/test_changelog_parity/recorded/`
   (`index.json`, 11 case folders, `membership/`), each listed in
   `a.commit`
4. `test(release): replay the parity recordings`:
   `tests/unit/tools/release_workflow/test_changelog_parity/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_parity/test_changelog_parity_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_parity/test_changelog_membership_tdd.py`
5. `docs(changelog-management): record step 12 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Groups 1 and 2 change one existing test file each and import nothing new.
Group 3 imports only existing production and test modules; the recorder runs
by hand and no test imports it. Group 4 imports group 3's support module and
reads its recordings; it is a new test package, so collection at group 3 is
unaffected. Every commit imports cleanly. Recorded files are stored with
`-text`, byte for byte as recorded; every other staged path is LF.
`commit-plan-check.bat --format json` reports the plan ready (exit 0).

### Writer response for step 12 changelog-management (round 1)

Writer response:

First round of this exchange: no earlier feedback to accept or dispute.

### Reviewer focus for step 12 changelog-management (round 1)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-12-round-1 -->

## Round 1 by reviewer - Step 12

- Recorded: 2026-12-11T09:21:34+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 12
- Outcome: answer

### Assessed index identity for step 12 changelog-management (exchange 1) (round 1)

Baseline index tree: cfe996dad9cadec9bb310a096bc4d83a53cb88f2

Assessed index tree: 6ed4099482d3332f73c664912994b3cd6cdbe20d

### Implementation check for step 12 changelog-management (exchange 1) (round 1)

Result:

No. Step 12 has NOT been fully implemented.

The fixture suite records 11 parity cases and checks membership counts and order across 12 renders. The latest-run comparison, frozen tag selection, output replacement and path-scan findings below block readiness.

Validation plan effects:

Updated and staged the Step 12 verdict, missing work, path-scan result, performance analysis and feature integrity in the validation plan. Markdown lint returned zero issues.

### Pre-repair mandatory checks and coverage for step 12 changelog-management (exchange 1) (round 1)

The requestor reports 9,744 passing tests and 100% measured line coverage under `tools`. All changed Python files are test-side. Static review found that a mutation to retained legacy text escapes the parity comparison. This gap is outside the measured coverage scope. The reviewer used the staged sources, recordings and the exact completion search. The full walk was requestor evidence.

### Resolved validation set and sources for step 12 changelog-management (exchange 1) (round 1)

`ghog day --full=speed --whole-suite` (project). The round has a bound whole-suite scope.

### Resolver drift and direction for step 12 changelog-management (exchange 1) (round 1)

The built-in speed policy and the current whole-suite selector match the request.

### Repository state around validation for step 12 changelog-management (exchange 1) (round 1)

The captured index matched the published request. The evidence comparison identified only the reviewed validation-plan path across all 106 staged paths and the validation log. The umbrella digest matched before and after the review.

### Repair inventory for step 12 changelog-management (exchange 1) (round 1)

Repairs made:

- Review metadata only. Updated the Step 12 assessment and recorded the four writer actions.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

### Commit plan assessment for step 12 changelog-management (exchange 1) (round 1)

The independent checker returned `valid`, `ready=true`, exit 0, with 106 staged paths, five groups and zero diagnostics. The groups cover the fixture declaration test, write-order test, parity recorder and data, replay tests, and validation plan in that order. The assessment stays within the existing validation group.

### Findings and boundaries for step 12 changelog-management (exchange 1) (round 1)

Unresolved findings:

- P1. `test_changelog_parity_tdd.py:209` replaces the latest legacy output from its header to its first stable heading with the first-run recording. In `marker-below-head.latest`, changing the retained `Expose the reader` entry disappears during normalization. Validate the retained bytes before restoring only the content omitted by the documented range. Add a negative case that changes this retained entry.
- P1. `changelog_parity_recorder.py:477` recursively deletes the existing output directory, including unlisted files, before writing the new files. A write failure also loses the previous complete recording. Prepare and validate the replacement first, preserve or refuse unlisted files, and verify recovery on write failure.
- P2. `changelog_parity_recorder.py:251` derives frozen tags from the checkout whenever the output has no prior index. Recording to a new directory after a tag alias is added to an ancestor changes the ref set for the same frozen commit. Use the committed ref list across output destinations and verify the fetched tag identities.
- P3. `test_changelog_parity_tdd.py:82` contains the home-directory strings sought by the plan's path scan. The specified command returns one match on this line. Express the same detector without a self-match and repeat the exact directory-wide check.

Boundary-crossing work: None.

### Writer instructions for step 12 changelog-management (exchange 1) (round 1)

Correct the parity comparison and recorder behavior, add focused regression cases, and rerun the directory scan. Update Step 12 validation and submit the revised staged tree for review.

### Decision rationale for step 12 changelog-management (exchange 1) (round 1)

Identity, staged scope and commit grouping pass. The discarded legacy text leaves the parity claim unverified. Recorder replacement and ref selection need correction, and the prescribed path scan still matches the test. These four findings require another round.

### Final reviewer decision for step 12 changelog-management (exchange 1) (round 1)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-12-round-1 -->

## Round 2 by requestor - Step 12

- Recorded: 2026-12-11T10:13:51+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 12
- Outcome: request

### Review identity for step 12 changelog-management (round 2)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 12
Review round: 2

### Code review evidence for step 12 changelog-management (round 2)

request_index_tree: 1ed160664842b0a452a649a3064df9e85639e8f7
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: perf(tests): check imported fixtures directly
group 1 path: tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py
group 2: perf(tests): confirm the write order in one run
group 2 path: tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_transition_tdd.py
group 3: test(release): record changelog parity inputs
group 3 path: .gitattributes
group 3 path: .vscode/settings.json
group 3 path: tests/unit/tools/release_workflow/changelog_parity_support.py
group 3 path: tests/unit/tools/release_workflow/changelog_parity_recorder.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/index.json
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/cliff.1.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/cliff.2.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/cliff.3.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/engine.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/git.json
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/input/changelog-header.md.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/input/version.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/legacy.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.latest/cliff.1.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.latest/engine.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.latest/git.json
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.latest/input/CHANGELOG.md.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.latest/input/changelog-header.md.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.latest/input/version.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.latest/legacy.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/cliff.1.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/engine.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/git.json
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/input/.changelog.fixes
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/input/CHANGELOG.md.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/input/changelog-header.md.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/input/version.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/legacy.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/cliff.1.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/cliff.2.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/cliff.3.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/engine.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/git.json
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/input/changelog-header.md.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/input/version.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/legacy.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.latest/cliff.1.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.latest/engine.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.latest/git.json
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.latest/input/CHANGELOG.md.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.latest/input/changelog-header.md.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.latest/input/version.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.latest/legacy.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/cliff.1.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/cliff.2.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/cliff.3.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/engine.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/git.json
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/input/changelog-header.md.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/input/version.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/legacy.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.latest/cliff.1.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.latest/engine.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.latest/git.json
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.latest/input/CHANGELOG.md.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.latest/input/changelog-header.md.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.latest/input/version.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.latest/legacy.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.first/cliff.1.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.first/engine.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.first/git.json
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.first/input/changelog-header.md.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.first/input/version.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.first/legacy.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.latest/cliff.1.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.latest/engine.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.latest/git.json
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.latest/input/CHANGELOG.md.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.latest/input/changelog-header.md.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.latest/input/version.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.latest/legacy.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/cliff.default.toml
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/cliff.sort_commits.toml
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/cliff.topo_order.toml
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/cliff.topo_order_commits.toml
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/head.default.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/head.sort_commits.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/head.topo_order.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/head.topo_order_commits.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.1.0.default.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.1.0.sort_commits.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.1.0.topo_order.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.1.0.topo_order_commits.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.2.0.default.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.2.0.sort_commits.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.2.0.topo_order.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.2.0.topo_order_commits.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.first/cliff.1.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.first/engine.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.first/git.json
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.first/input/changelog-header.md.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.first/input/version.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.first/legacy.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.latest/cliff.1.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.latest/engine.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.latest/git.json
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.latest/input/CHANGELOG.md.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.latest/input/changelog-header.md.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.latest/input/version.txt
group 3 path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.latest/legacy.txt
group 4: test(release): replay the parity recordings
group 4 path: tests/unit/tools/release_workflow/test_changelog_parity/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_parity/test_changelog_parity_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_parity/test_changelog_membership_tdd.py
group 5: docs(changelog-management): record step 12 validation
group 5 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: .gitattributes
staged path: .vscode/settings.json
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/changelog_parity_recorder.py
staged path: tests/unit/tools/release_workflow/changelog_parity_support.py
staged path: tests/unit/tools/release_workflow/test_changelog_parity/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/index.json
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/cliff.1.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/cliff.2.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/cliff.3.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/engine.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/git.json
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/input/changelog-header.md.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/input/version.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.first/legacy.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.latest/cliff.1.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.latest/engine.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.latest/git.json
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.latest/input/CHANGELOG.md.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.latest/input/changelog-header.md.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.latest/input/version.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/legacy-spellings.latest/legacy.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/cliff.1.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/engine.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/git.json
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/input/.changelog.fixes
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/input/CHANGELOG.md.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/input/changelog-header.md.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/input/version.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/llm-shared/legacy.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/cliff.1.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/cliff.2.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/cliff.3.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/engine.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/git.json
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/input/changelog-header.md.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/input/version.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.first/legacy.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.latest/cliff.1.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.latest/engine.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.latest/git.json
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.latest/input/CHANGELOG.md.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.latest/input/changelog-header.md.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.latest/input/version.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-below-head.latest/legacy.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/cliff.1.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/cliff.2.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/cliff.3.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/engine.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/git.json
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/input/changelog-header.md.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/input/version.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.first/legacy.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.latest/cliff.1.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.latest/engine.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.latest/git.json
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.latest/input/CHANGELOG.md.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.latest/input/changelog-header.md.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.latest/input/version.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/marker-on-head.latest/legacy.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.first/cliff.1.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.first/engine.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.first/git.json
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.first/input/changelog-header.md.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.first/input/version.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.first/legacy.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.latest/cliff.1.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.latest/engine.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.latest/git.json
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.latest/input/CHANGELOG.md.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.latest/input/changelog-header.md.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.latest/input/version.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/markers-only.latest/legacy.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/cliff.default.toml
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/cliff.sort_commits.toml
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/cliff.topo_order.toml
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/cliff.topo_order_commits.toml
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/head.default.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/head.sort_commits.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/head.topo_order.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/head.topo_order_commits.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.1.0.default.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.1.0.sort_commits.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.1.0.topo_order.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.1.0.topo_order_commits.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.2.0.default.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.2.0.sort_commits.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.2.0.topo_order.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/membership/v0.2.0.topo_order_commits.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.first/cliff.1.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.first/engine.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.first/git.json
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.first/input/changelog-header.md.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.first/input/version.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.first/legacy.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.latest/cliff.1.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.latest/engine.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.latest/git.json
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.latest/input/CHANGELOG.md.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.latest/input/changelog-header.md.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.latest/input/version.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/recorded/no-tag.latest/legacy.txt
staged path: tests/unit/tools/release_workflow/test_changelog_parity/test_changelog_membership_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_parity/test_changelog_parity_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_transition_tdd.py
staged path: tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py
```

### Validation scope for step 12 changelog-management (round 2)

Validation scope: the whole suite.

### Requestor assessment for step 12 changelog-management (round 2)

Step 12 is fully implemented: every deliverable the plan lists for it is in the
staged work, the four gaps code review round 1 found are repaired with
regression tests, and the validation plan's Step 12 section records it with
every observed difference from the legacy root and its reason.

- Tests: on the repaired tree, `ghog day --full=speed --whole-suite`, the
  speed level of the command `pw scope day` resolves for this effort,
  reports 9752 tests passing, coverage 100 over `tools`, no duration
  outlier and no exclusion (`exit=0`), check and the 44 affected
  tests green. `ghog single` on `test_changelog_parity` passes its 62
  tests (54 in round 1, plus three negative nearest-tag cases, four
  recording-folder tests and the guard against recorded `.md` names). No
  exclusion was added.
- Repairs, each with its regression test: the nearest-tag difference
  checks the later run's retained text exactly per shape before putting
  back only marker sections
  (`test_a_changed_retained_entry_fails_the_nearest_tag_difference`); the
  recorder fetches the committed tag refs for any output folder and checks
  every fetched ref (`committed_refs`); the output folder is replaced only
  by a complete, checked recording, a failed write or swap keeping the
  previous one and an unlisted file refused (four folder tests); the
  path pattern no longer matches the plan's search.
- Recordings: with the repaired code, the recorder ran twice by hand into a
  new scratch folder. The first run reproduced all 96 committed files byte
  for byte, `index.json` differing only by its date; the second replaced
  that folder through `replace_recording` and left nothing beside it. It
  then ran once into the committed folder with the `.txt` names for
  recorded Markdown copies, replacing it in place, every file keeping its
  bytes and `index.json` changing only its paths and date. The completion
  search
  `rg -n '[A-Za-z]:[\\/]|/Users/|/home/' tests/unit/tools/release_workflow/test_changelog_parity`
  finds nothing.
- Test budget: unchanged from round 1; the two earlier tests made cheaper
  (imported-fixture declarations, the write-order case) stay as they were.
- Static checks: ruff, pyright strict and radon are clean through the
  groundhog check stage, whose Markdown check now passes with the recorded
  copies stored as `.txt` (a first walk failed on them; see the writer
  response); cSpell reports nothing on the staged Markdown.
- Coverage: Step 12 changes no file under `tools`, so the gate's 100% stays;
  the staged Python files are outside it and every top-level symbol in them
  is referenced (validation plan, coverage row).
- Architecture: every new file is test-side; the recorder and the replay
  plan through one call, `changelog_parity_support.plan_root`, and the
  recording folder is written through one call, `replace_recording`; only
  the recorder starts processes, the tests start none.
- Performance: each test module reads `index.json` once; declaring a case's
  graph is linear in its commits; the file inventory and diagnostics sort
  small key sets.
- Feature integrity: no production file changed; the `-text` attribute
  covers only the recordings.

### Implementation report for step 12 changelog-management (round 2)

Step 12 adds the by-hand parity recorder, its committed recordings and two
process-free replay test files. No production file changes. Round 2 repairs
the four round 1 findings; the entries below describe the repaired state.

- `tests/unit/tools/release_workflow/changelog_parity_support.py` (new):
  the frozen commit `cb525363238b242ee1e5f189b1b762d4fb309f06`, the four
  digested sources (`render.py`, `compose.py`, `rules.py`, the default
  `cliff.toml`), the recorded layout as typed dictionaries (`Index`, `Case`,
  `Render`, `Frozen`, `FrozenRef`, `Membership`, `MembershipRange`,
  `MembershipRun`, `RecordedTag`, `Observations`), `load_index`,
  `placeholders` (the private configuration copy after `-c` written
  `<config>`, the root after `-w` written `<root>`) and `plan_root`, which
  plans as Step 11's first pass does and returns the planned root bytes, or
  the existing ones when the plan leaves the root alone. The recorder calls
  it with the real starter and the replay with the fake one.
  - Round 1 repairs: `RecorderError` (moved from the recorder);
    `committed_refs(folder=RECORDED)`, the frozen tag refs of the
    committed recording or `None` before the first one;
    `recorded_files` and `listing_errors` (moved from the parity test);
    `replace_recording(output, index, recorded)`, which refuses an existing
    folder without an index or with a file its index does not list, writes
    the recording into a hidden sibling folder, checks it with
    `listing_errors`, renames the previous folder aside, renames the new
    one into place (moving the previous one back if that fails) and removes
    the previous one; the sibling is removed on any failure.
- `tests/unit/tools/release_workflow/changelog_parity_recorder.py` (new,
  494 lines, run by hand only): `main(argv)` with `--output`. It builds
  every input in a temporary directory outside the repository with item 3's
  evidence Git environment and provisions 2.14.2 through item 3, wrapping
  the launch seam so each render's argument vector and output are kept.
  - llm-shared at the frozen commit is fetched into a new repository with
    exactly the committed recording's 12 tag refs, whatever the output
    folder, then checked out detached; every fetched ref must have the
    committed name, object ID and peeled commit. Only a first recording,
    with no committed index, takes the tags the frozen commit reaches.
  - Five snapshot histories from item 3's fast-import fixture, as ref edits:
    marker below HEAD, marker on HEAD, markers only, no tag, legacy
    spellings. Each is recorded `.first` (no root) and `.latest` (seeded
    from the engine's first root); llm-shared once.
  - Per case: input files, the engine's planned root (`engine.txt`) and
    renders (`cliff.N.txt`), the Git observations planning read
    (`git.json`: HEAD, tag records, commit graph), and the root that
    `update-changelog.sh latest` leaves (`legacy.txt`), run unchanged with
    Git for Windows' bash from the dev_workflow files of the submodule commit
    the frozen commit records, `PRGS` naming a copy of the provisioned
    2.14.2.
  - Membership: the fixture plus an unvalidated release `v0.2.1` between its
    markers; the shipped default `cliff.toml` with `tag_pattern`,
    `skip_tags`, `ignore_tags` and `count_tags` set, a body writing one
    commit ID per entry and its comment lines dropped; each range of the
    release history rendered with the default ordering, `topo_order`,
    `topo_order_commits` and `sort_commits = "newest"`.
  - `index.json`: recording date with its offset, pin, tool versions, frozen
    commit with its submodule commits and tag refs, source digests, cases,
    membership ranges and runs, and the SHA-256 of every recorded file.
  - `main` writes through `replace_recording`; `write` and
    `_previous_refs` are gone.
- Recorded names (round 2): copies of Markdown files end in `.txt`
  (`stored`; roots `legacy.txt` and `engine.txt`), because the
  repository's Markdown check lints every tracked `.md` file;
  `test_no_recorded_file_has_a_markdown_name` guards it.
- `tests/unit/tools/release_workflow/test_changelog_parity/recorded/` (new):
  11 cases, 4 membership configurations and 12 membership renders,
  `index.json`.
- `test_changelog_parity/test_changelog_parity_tdd.py` (new, 514 lines):
  - Each case replays over the repository simulation (`git.json` declared)
    and the fake starter: the requests equal the recorded argument vectors
    and the planned root equals `engine.txt`.
  - Legacy's root becomes the engine's by the case's listed differences, in
    order, each required to change the text: nearest tag, marker sections,
    dated headings, hash-free heading. The final bytes equal `engine.txt`.
  - Nearest tag (round 1 repair): `_Legacy` now knows whether the history
    holds a tag and one on HEAD. The later run's text before its first
    stable release must equal the first run's newest section (tag below
    HEAD), `## [unreleased] -` and a blank line (tag on HEAD) or a lone
    blank line (no tag); the first run's remaining sections, each a snapshot
    marker's (with no tag, the unreleased one), are put back.
    `test_a_changed_retained_entry_fails_the_nearest_tag_difference` changes
    the retained text of one case per shape and expects the check to fail.
  - The llm-shared `### 🔨 Build (v0.14.0)` group equals legacy's bytes and
    is the last group of its section.
  - Index tests: listing (changed, missing, unlisted file reported), current
    source digests, stale or missing digest refused, LF and CRLF forms of one
    source giving the recorded digest, frozen tag refs present and equal to
    the llm-shared observations and to `committed_refs()`, none for a
    folder with no recording, missing or incomplete refs refused, dated
    index, no absolute path (the pattern spells its home folders
    `/[U]sers/` and `/[h]ome/` so the plan's search does not match it).
  - Recording folder (round 1 repair): a replacement leaving only the new
    files and nothing beside the folder; a failed write (a file below a
    file, and files that differ from the index) and a failed swap
    (`Path.replace` refused for the new folder) keeping the previous
    recording; a folder without an index, or with an unlisted file, refused
    and untouched.
- `test_changelog_parity/test_changelog_membership_tdd.py` (new, 176 lines,
  unchanged in round 2):
  fixture facts; the commit-group policy read from the recorded
  configuration skipping exactly six commits; per render, the IDs equal the
  range's kept IDs as a count per commit; `test_duplicated_entry_fails`;
  only `sort_commits` changes the order, to the default's reverse; each
  render requests the recorded argument vector over the recorded
  configuration's bytes.
- `test_changelog_parity/__init__.py` (new): package docstring.
- `.gitattributes`: `recorded/** -text`, so recorded bytes stay exact.
- `.vscode/settings.json`: `llmup's` and `pytest's`, two words of the
  recorded llm-shared changelog copies, which cannot be reworded.
- `test_audit_declarations_tdd.py` (test budget): the three imported-fixture
  cases call the declaration check directly with a decorated stand-in
  definition hashed by identity, instead of an embedded pytest session.
- `test_changelog_transition_tdd.py` (test budget): the write-order case
  confirms the split with an interactive yes in one run instead of a preview
  and `--accept`.
- Validation plan: Step 12 analysis, implementation, the four observed kinds
  of difference with their reasons (hash-free heading, marker sections,
  range from the nearest tag including a history with no tag, dated released
  headings), the listed differences these inputs do not show, the recorded
  deviations from the plan (the support module, the membership configuration
  built from the shipped default, the frozen clone limited to the tags the
  frozen commit reaches), line budgets, test budget and evidence, and since
  round 2 the round 1 repairs with their tests.

Writer notes: `.reviews/a.changelog-management.step12.journal.md` and
`.reviews/a.changelog-management.step12.handoff.md`.

### Change summary for step 12 changelog-management (round 2)

Staged paths (106, unchanged in number), grouped in the root `a.commit` from
least to most dependent:

1. `perf(tests): check imported fixtures directly`:
   `tests/unit/tools/shared_lifecycle/test_audit_declarations/test_audit_declarations_tdd.py`
2. `perf(tests): confirm the write order in one run`:
   `tests/unit/tools/release_workflow/test_changelog_transition/test_changelog_transition_tdd.py`
3. `test(release): record changelog parity inputs`:
   `.gitattributes`, `.vscode/settings.json`,
   `tests/unit/tools/release_workflow/changelog_parity_support.py`,
   `tests/unit/tools/release_workflow/changelog_parity_recorder.py`, and the
   96 files under
   `tests/unit/tools/release_workflow/test_changelog_parity/recorded/`, each
   listed in `a.commit`
4. `test(release): replay the parity recordings`:
   `tests/unit/tools/release_workflow/test_changelog_parity/__init__.py`,
   `tests/unit/tools/release_workflow/test_changelog_parity/test_changelog_parity_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_parity/test_changelog_membership_tdd.py`
5. `docs(changelog-management): record step 12 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

Changed since round 1: `changelog_parity_support.py` (`stored`, `LEGACY_ROOT`, `ENGINE_ROOT`, `RecorderError`,
`committed_refs`, `recorded_files`, `listing_errors`, `replace_recording`),
`changelog_parity_recorder.py` (`_clone` on the committed refs, `write` and
`_previous_refs` removed, docstring), `test_changelog_parity_tdd.py` (exact
nearest-tag check, eight new tests, the pattern, the stored names), the validation plan, and
the bodies of groups 3 to 5 in `a.commit`. The recordings keep every byte;
copies of Markdown files are renamed with a `.txt` suffix (`engine.md` and
`legacy.md` became `engine.txt` and `legacy.txt`, `input/CHANGELOG.md`
and `input/changelog-header.md` gained `.txt`), so `index.json` changes
its paths and recording date, and the 96 recorded paths of group 3 are the
renamed ones.

Group 4 imports the new support names from group 3, so every commit still
imports cleanly in order. Recorded files are stored with `-text`, byte for
byte as recorded; every other staged path is LF.
`commit-plan-check.bat --format json` reports the plan ready (exit 0).

### Writer response for step 12 changelog-management (round 2)

Writer response:

All four round 1 findings are accepted and repaired; there is no disagreement.

- P1, nearest-tag comparison: `_nearest_tag` no longer replaces the later
  run's text before its first stable release. It first requires that text
  to be exactly what the range from the nearest tag gives: the first run's
  newest section when the tag is below HEAD (`marker-below-head`,
  `markers-only`, `legacy-spellings`), git-cliff's empty
  `## [unreleased] -` heading when it is on HEAD (`marker-on-head`), and a
  blank line where the script removed the empty section when no tag exists
  (`no-tag`). Only then does it put back the first run's sections the range
  left out, each required to be a snapshot marker's (with no tag, the
  unreleased section). The new
  `test_a_changed_retained_entry_fails_the_nearest_tag_difference` has one
  case per shape; the `marker-below-head.latest` one changes the retained
  `Expose the reader` entry, as asked.
- P1, recorder replacement: `write` is gone. `replace_recording`, now in
  `changelog_parity_support.py` so tests reach it without importing the
  recorder, writes the new recording into a hidden sibling folder, checks
  it against its index with `listing_errors`, then swaps the folders,
  moving the previous one back if the swap fails; a failed write removes
  only the sibling. An existing folder without an index, or with a file its
  index does not list, is refused and left untouched. Four tests cover a
  replacement, a failed write (a file that cannot be created, and written
  files that differ from the index), a failed swap and both refusals.
- P2, frozen tag refs: `_clone` takes `committed_refs()`, the committed
  recording's list, for any output folder, and compares every fetched ref
  (name, object ID, peeled commit) with it. Only a first recording, with no
  committed index, takes the tags the frozen commit reaches in the checkout.
- P3, path search: the pattern spells its home folders `/[U]sers/` and
  `/[h]ome/`, same meaning; the plan's exact search now finds nothing in
  the directory. My round 1 claim that it found nothing was wrong.

The reviewer's validation plan edits: the Step 12 verdict is back to Yes
now that the missing work is done, with a "Code review round 1 repairs"
bullet and a summary paragraph; the "Missing work" section and the feature
integrity bullet describing the defects are replaced by the repaired
behavior; the corrected performance line (the sorted inventory and
diagnostics are O(n log n) on small inputs) is kept as written.

One writer correction beyond the findings: the first speed walk on the
repaired tree failed in its check stage, because the Markdown check lints
every tracked `.md` file and the recorded changelog copies, staged only after
the round 1 walk, now counted; their bytes cannot be edited. Recorded copies
of Markdown files now end in `.txt` (`stored` in the support module; the
roots are `legacy.txt` and `engine.txt`), the recorder ran again into the
committed folder through `replace_recording`, every file keeping its bytes,
and `test_no_recorded_file_has_a_markdown_name` guards it. The round 1
request's claim of a clean Markdown check rested on that earlier walk.

`a.commit` keeps its five groups and order; the bodies of groups 3 to 5 now
list the new support functions, the new tests and the repairs.

### Reviewer focus for step 12 changelog-management (round 2)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-12-round-2 -->

## Round 2 by reviewer - Step 12

- Recorded: 2026-12-11T10:19:49+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 12
- Outcome: answer

### Assessed index identity for step 12 changelog-management (exchange 1) (round 2)

Baseline index tree: 1ed160664842b0a452a649a3064df9e85639e8f7

Assessed index tree: ebb6ddf312d0a1747fd0a681ca79923ab4295170

### Implementation check for step 12 changelog-management (exchange 1) (round 2)

Result:

Yes. Step 12 has been fully implemented.

The 11 replay cases check the requested render arguments and root bytes. The membership cases check commit multiplicity separately from order. Each of the four findings from round 1 is resolved. The latest-run comparison validates retained bytes, the recorder stages and checks the new recording before replacement, fresh destinations use the committed refs, and the prescribed path scan returned zero matches. The recorded Markdown copies were renamed with their bytes preserved.

Validation plan effects:

Added the independent affected-test result, directory scan and commit-plan check to Step 12. Markdown lint returned zero issues.

### Pre-repair mandatory checks and coverage for step 12 changelog-management (exchange 1) (round 2)

The reviewer ran `ghog affected --no-cov` using the captured scope. The fresh log reported exit 0 with zero failures and warnings. The requestor reports 9,752 passing tests on its whole-suite speed walk and 100% measured line coverage of `tools`. The new Python is test-side and outside that gate. The revised tests exercise retained-entry corruption, failed writes, failed swaps and unlisted files. The recorder calls the committed-ref loader for every destination.

### Resolved validation set and sources for step 12 changelog-management (exchange 1) (round 2)

`ghog day --full=speed --whole-suite` from the project default with the captured whole-suite scope.

### Resolver drift and direction for step 12 changelog-management (exchange 1) (round 2)

The current selector and built-in speed policy match round 2.

### Repository state around validation for step 12 changelog-management (exchange 1) (round 2)

The received tree matches the published request. The evidence comparison found the reviewer’s Step 12 validation row and the refreshed ignored groundhog log. The umbrella digest matched before and after the assessment.

### Repair inventory for step 12 changelog-management (exchange 1) (round 2)

Repairs made:

- Review metadata only. Added the independent verification results to the existing Step 12 validation section.

Paths staged:

- `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`

### Commit plan assessment for step 12 changelog-management (exchange 1) (round 2)

The independent checker returned `valid`, `ready=true`, exit 0, with 106 staged paths in five groups and zero diagnostics. The groups cover fixture declarations, write order, recordings, replay tests and validation, in dependency order. The reviewer update belongs to the existing validation group.

### Findings and boundaries for step 12 changelog-management (exchange 1) (round 2)

Unresolved findings: None.

Boundary-crossing work: None.

### Writer instructions for step 12 changelog-management (exchange 1) (round 2)

Present the advisory commit-ready recommendation at the human decision gate.

### Decision rationale for step 12 changelog-management (exchange 1) (round 2)

The identity, step deliverables, validation and static coverage assessment, staged attribution, resolution of the four findings, and commit grouping all pass. The reviewer staged only the verification note.

### Final reviewer decision for step 12 changelog-management (exchange 1) (round 2)

Decision: commit-ready (advisory). The evidence floor is complete, but this recommendation does not authorize a commit; authority remains at the durable human gate.

<!-- review-entry-id: answer-step-12-round-2 -->

## Round 2 by human - Step 12 - human-confirmation

- Recorded: 2026-12-11T11:02:46+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 12
- Outcome: human-confirmation

Human choice: Commit
Outcome: continue-owning-workflow

<!-- review-entry-id: human-confirmation-round-2 -->

## Round 1 by requestor - Step 13

- Recorded: 2026-12-11T14:06:20+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Implementation step: 13
- Outcome: request

### Review identity for step 13 changelog-management (round 1)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 13
Review round: 1

### Code review evidence for step 13 changelog-management (round 1)

request_index_tree: 7c7a7ac187887f105635b2b977e3e09186c9d46d
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): show selector and config notices
group 1 path: tools/release_workflow/changelog/planning.py
group 1 path: tools/release_workflow/changelog/transition.py
group 2: feat(release): ship changelog and fixes commands
group 2 path: tools/release_workflow/invocation.py
group 2 path: tools/release_workflow/changelog/__init__.py
group 2 path: tools/release_workflow/changelog/commands.py
group 2 path: tools/release_workflow/changelog/fixes_command.py
group 2 path: tools/release_workflow/cli.py
group 2 path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
group 2 path: tests/unit/tools/release_workflow/test_invocation/test_invocation_tdd.py
group 2 path: tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py
group 2 path: tests/unit/tools/release_workflow/test_version_commands/test_version_commands_tdd.py
group 2 path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json
group 3: test(release): run the changelog commands in tests
group 3 path: tests/unit/tools/release_workflow/launcher_simulation.py
group 3 path: tests/unit/tools/release_workflow/changelog_command_support.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_commands/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_commands/test_changelog_commands_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_fixes_command/__init__.py
group 3 path: tests/unit/tools/release_workflow/test_changelog_fixes_command/test_changelog_fixes_command_tdd.py
group 4: test(release): run the changelog acceptance rows
group 4 path: tests/unit/tools/release_workflow/test_changelog_acceptance/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_generated_acceptance_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_history_acceptance_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_archive_acceptance_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_curated_acceptance_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_rules_acceptance_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_recovery_acceptance_tdd.py
group 5: feat(release): add the uc and uvf aliases
group 5 path: bin/changelog.doskey
group 6: docs(wiki): document changelog management
group 6 path: wiki/README.md
group 6 path: wiki/reference/changelog-management.md
group 6 path: wiki/reference/aliases-and-launchers.md
group 6 path: wiki/reference/automation-and-direct-invocation.md
group 6 path: wiki/reference/templates.md
group 7: docs(changelog-management): record step 13 validation
group 7 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
group 7 path: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
staged path: bin/changelog.doskey
staged path: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/changelog_command_support.py
staged path: tests/unit/tools/release_workflow/launcher_simulation.py
staged path: tests/unit/tools/release_workflow/test_changelog_acceptance/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_archive_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_curated_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_generated_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_history_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_recovery_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_rules_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_commands/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_commands/test_changelog_commands_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_fixes_command/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_fixes_command/test_changelog_fixes_command_tdd.py
staged path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json
staged path: tests/unit/tools/release_workflow/test_invocation/test_invocation_tdd.py
staged path: tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_version_commands/test_version_commands_tdd.py
staged path: tools/release_workflow/changelog/__init__.py
staged path: tools/release_workflow/changelog/commands.py
staged path: tools/release_workflow/changelog/fixes_command.py
staged path: tools/release_workflow/changelog/planning.py
staged path: tools/release_workflow/changelog/transition.py
staged path: tools/release_workflow/cli.py
staged path: tools/release_workflow/invocation.py
staged path: wiki/README.md
staged path: wiki/reference/aliases-and-launchers.md
staged path: wiki/reference/automation-and-direct-invocation.md
staged path: wiki/reference/changelog-management.md
staged path: wiki/reference/templates.md
```

### Validation scope for step 13 changelog-management (round 1)

Validation scope: the whole suite.

### Requestor assessment for step 13 changelog-management (round 1)

Step 13 is fully implemented: every deliverable the plan lists for it is in
the staged work, every design acceptance row runs through `cli.main` in the
file the ownership map names, and the validation plan's Step 13 section
records it. A first implementation check found fifteen rows without that
proof (six revision, two first-render, two span-move, the second half of the
check-failure row and four recovery rows); they were written before this
request, and the second check gave Yes.

- Tests: `ghog day --full=speed --whole-suite`, the speed level of the
  command `pw scope day` resolves for this effort, reports 9947 tests
  passing, coverage 100 over `tools`, no duration outlier and no exclusion
  (`exit=0`, proof speed), check and affected reused from the
  `ghog day --whole-suite` run just before it (`exit=0`). The slowest call
  is an untouched groundhog status test at 0.31 s of wall time; no
  exclusion was added or raised.
- Test budget: three new acceptance tests first exceeded the 0.1 s CPU
  ceiling (the moved revision rows at 0.125 s and 0.141 s, a parser-change
  row at 0.14 s). They now answer yes at the prompt in one run, and the
  parser-change row was split into a baseline rerun and a preview-then-accept
  test; the preview and `--accept` path stays covered.
- Static checks: ruff, pyright strict, radon, vulture, the big-file check and
  the EOF check pass through the groundhog check stage. Radon first graded
  `cli._select` C, hence the `_check_tokens` and `_check_options` split;
  ruff's PLR0913 on the cross-domain recovery test led to its `_Meeting`
  case value. `markdown-check.bat` passes; cSpell reports no unknown word on
  the staged Markdown.
- Plan-named checks: `rg -n 'uv=|uvr=' bin/changelog.doskey` and
  `rg -n 'sha256|digest' wiki/reference/changelog-management.md` find
  nothing. The native record was taken again at milestone `final` and its
  sixteen checks and the timeout check passed.
- Coverage: the gate measures `tools`; `commands.py`, `fixes_command.py`,
  `cli.py`, `invocation.py`, `planning.py` and `transition.py` are at 100%.
- Architecture: the two handlers translate tokens and options into Step
  11's request and transition and render an `OperationResult`; they hold no
  changelog rule. Their domain imports stay inside functions, so `version`
  and `versions` load no changelog module. No domain module imports the CLI.
- Performance: a command costs what Step 11's transition costs, linear in
  the bytes of the managed files; the option check is constant.
- Feature integrity: `version` and `versions` keep their tokens and outputs
  and now refuse the two new options with status 2, as the step requires.
  Two production files outside the step's file list changed
  (`planning.py`, `transition.py`) so that two design acceptance rows can be
  observed on stderr. `senv.bat` does not load the alias fragment yet.

### Implementation report for step 13 changelog-management (round 1)

Step 13 ships the `changelog` and `fixes` commands with `--accept` and
`--commit-list-lines`, the `uc` and `uvf` alias fragment, the acceptance
matrix through `cli.main` and the reference pages.

- `tools/release_workflow/invocation.py`: `InvocationRequest` and
  `InvocationContext` gain `accept` and `commit_list_lines`, passed from the
  request to the context unchanged.
- `tools/release_workflow/cli.py`: `--accept` (store true) and
  `--commit-list-lines` (append, single) parse anywhere among the operation
  tokens. `Handler` gains `options` and `validate_options`;
  `SHIPPED_HANDLERS` adds `changelog` and `fixes`. `_select` now calls
  `_check_tokens` and `_check_options`, split for the complexity gate with
  the same messages in the same order: an option a handler does not declare
  fails with status 2 before any read, as a stray token does.
- `tools/release_workflow/changelog/commands.py` (new, 203 lines):
  - `validate_changelog`: no token, `latest`, or one stable version
    (`vX.Y.Z` or `X.Y.Z`); a snapshot token, a malformed version or an extra
    token fails with status 2 before any read.
  - `validate_options`: `--commit-list-lines` needs a version token and must
    read as `<start>:<end>`, also before any read.
  - `ChangelogCommand`: curated mode validates (`valid sections=<n>`) or
    prints one section with LF endings, never provisions git-cliff, refuses
    `--commit-list-lines` and takes `--accept` as a notice. Generated mode
    runs Step 11's `run_changelog` with the production starter
    (`production_starter`: the project's pin, the caller's budget, this
    checkout's cache), the console prompt (`console_confirm`: the preview
    and question on stderr, yes only on `y` or `yes`) and the transition's
    ports, each replaceable by tests.
  - Output: one `created`, `replaced` or `deleted` record per written file
    in write order, then one `rendered <version> range=<range> commits=<n>`
    per rendered range; `unchanged` when nothing is written; a preview is
    the whole of stdout. Notices and failures go to stderr; each failure
    keeps its status (1, 2 or 3).
- `tools/release_workflow/changelog/fixes_command.py` (new, 254 lines):
  `validate_fixes` takes exactly one of `init`, `convert` and `dry-run`.
  `init` and `convert` read their rules back before writing, then write
  `.changelog-fixes.toml` through the changelog transition under the
  operation lock (contention status 1, leftover evidence status 2,
  completed residue removed with a notice, a rules file appearing meanwhile
  checked again under the lock). `dry-run` prints the report and writes
  nothing. In curated mode each operation reads no rules or changelog file,
  writes nothing, exits 0 and explains on stderr why; `convert` first fails
  with status 2 when the TOML exists.
- `tools/release_workflow/changelog/planning.py` and `transition.py`
  (outside the step's file list): the plan's notices open with the release
  selector's warnings, and each transition pass prepends the git-cliff
  configuration's notices, so the unvalidated-release warning and the
  configuration files the engine does not read reach stderr, as two design
  acceptance rows require.
- `tools/release_workflow/changelog/__init__.py`: docstring names the two
  modules; its CRLF line endings are kept.
- `bin/changelog.doskey` (new): `uc` and `uvf`, both
  `release_alias.bat changelog $*`; `senv.bat` does not load it yet.
- Tests:
  - `test_cli_tdd.py`: tokens and both options reach the handler; invalid
    tokens, either option on another handler, a lone or malformed
    `--commit-list-lines` fail with status 2 before any read; the four
    shipped names.
  - `test_invocation_tdd.py`: both options reach the context.
  - `test_release_acceptance_tdd.py` and `test_version_commands_tdd.py`:
    the shipped table is now four names.
  - `changelog_command_support.py` (new): `Commands` binds a case's sandbox,
    lock facts, fake starter, prompt, recorder, lock factory and file view
    to the shipped handlers and runs one command through `cli.main`;
    `launcher_simulation.py` routes `head_commit`, `commit_graph` and
    `path_status` to the sandbox.
  - `test_changelog_commands_tdd.py` (14 tests) and
    `test_changelog_fixes_command_tdd.py` (14 tests): output contract,
    statuses, prompt, production starter, init, convert, dry-run and the
    curated notices.
  - `test_changelog_acceptance/` (new, six files, 93 test functions): every
    design acceptance row through `cli.main`, in the file the plan's
    ownership map names. Generated (458 lines) and history (311 lines) were
    split by the plan's 550-line guidance; archive 431, recovery 357, rules
    198, curated 138. `test_ordering_keys_keep_commits` and
    `test_frozen_inputs_root_only` replay Step 12's recordings. The
    recovery file kills a run between its writes by raising a
    `BaseException` from the recorder after the archive's write, so no
    handler restores, then checks that the next run names the evidence and
    each path of its write set and that the retained copies give back the
    original bytes.
  - `native_checks.v1.json`: recorded again at milestone `final` because its
    two `gcliff` checks bind the digest of `invocation.py`; all sixteen
    checks and the timeout check passed.
- Wiki: `wiki/reference/changelog-management.md` (new) covers the
  invocation model, where to change what a reader sees (requirement Q06),
  commands, options, aliases, output, statuses, configuration, generated
  and curated modes, fix rules and recovery; `aliases-and-launchers.md`,
  `automation-and-direct-invocation.md`, `templates.md` and the wiki index
  list the new commands, aliases and the starter rules template.
- Validation plan: Step 13 rows, document status `Yes, it is implemented.`;
  umbrella row 4 completed with its requirement and validation plan.

Writer notes: `.reviews/a.changelog-management.step13.journal.md` and
`.reviews/a.changelog-management.step13.handoff.md`.

### Change summary for step 13 changelog-management (round 1)

Staged paths (33), grouped in the root `a.commit` from least to most
dependent:

1. `feat(release): show selector and config notices`:
   `tools/release_workflow/changelog/planning.py`,
   `tools/release_workflow/changelog/transition.py`
2. `feat(release): ship changelog and fixes commands`:
   `tools/release_workflow/invocation.py`,
   `tools/release_workflow/changelog/__init__.py`,
   `tools/release_workflow/changelog/commands.py`,
   `tools/release_workflow/changelog/fixes_command.py`,
   `tools/release_workflow/cli.py`,
   `tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py`,
   `tests/unit/tools/release_workflow/test_invocation/test_invocation_tdd.py`,
   `tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py`,
   `tests/unit/tools/release_workflow/test_version_commands/test_version_commands_tdd.py`,
   `tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json`
3. `test(release): run the changelog commands in tests`:
   `tests/unit/tools/release_workflow/launcher_simulation.py`,
   `tests/unit/tools/release_workflow/changelog_command_support.py`, and the
   package marker and test module of `test_changelog_commands/` and
   `test_changelog_fixes_command/`
4. `test(release): run the changelog acceptance rows`: the package marker and
   the six `_tdd.py` files of
   `tests/unit/tools/release_workflow/test_changelog_acceptance/`
5. `feat(release): add the uc and uvf aliases`: `bin/changelog.doskey`
6. `docs(wiki): document changelog management`: `wiki/README.md`,
   `wiki/reference/changelog-management.md`,
   `wiki/reference/aliases-and-launchers.md`,
   `wiki/reference/automation-and-direct-invocation.md`,
   `wiki/reference/templates.md`
7. `docs(changelog-management): record step 13 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`,
   `docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md`

Group 2 holds the tests that pin the shipped table, and the native record
whose digest binds `invocation.py`, so every commit's suite stays green.
Group 3 and 4 are new test modules that import group 2's handlers. Every
staged path is LF but `tools/release_workflow/changelog/__init__.py`, kept
CRLF as before. `commit-plan-check.bat --format json` reports the plan ready
(exit 0).

### Writer response for step 13 changelog-management (round 1)

Writer response:

First round of this exchange: no earlier feedback to accept or dispute.

### Reviewer focus for step 13 changelog-management (round 1)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-13-round-1 -->

## Round 1 by reviewer - Step 13

- Recorded: 2026-12-11T14:14:37+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 13
- Outcome: answer

### Assessed index identity for step 13 changelog-management (exchange 1) (round 1)

Baseline index tree: 7c7a7ac187887f105635b2b977e3e09186c9d46d

Assessed index tree: 754f2d2a5d5e2d603e2d90d922dc085430ca463c

### Implementation check for step 13 changelog-management (exchange 1) (round 1)

Result:

No. Step 13 has NOT been fully implemented. The staged handlers expose the four operations, the alias fragment provides both macros, and the acceptance files exercise generated and curated behavior. Two curated lookup defects, recovery precedence, two acceptance evidence gaps and one invocation example require changes.

Validation plan effects:

Changed and staged only the Step 13 assessment and missing-work rows. The independent evidence comparison identified only this tracked path and the ignored test log. The umbrella digest matched.

### Pre-repair mandatory checks and coverage for step 13 changelog-management (exchange 1) (round 1)

The requestor reports 9,947 passing tests, 100% coverage of tools and a green native milestone. The reviewer independently ran ghog affected --no-cov using the bound whole-suite scope. The fresh log reports exit 0, zero failures and zero warnings. Static inspection identified scenarios missing from the command-level assertions.

### Resolved validation set and sources for step 13 changelog-management (exchange 1) (round 1)

`ghog day --full=speed --whole-suite` is the project-sourced command. `pw scope day` resolves the whole suite, and the built-in project validation policy supplies the speed level.

### Resolver drift and direction for step 13 changelog-management (exchange 1) (round 1)

The scope and validation policy match the request. There are no added or removed commands.

### Repository state around validation for step 13 changelog-management (exchange 1) (round 1)

The received Git index matched 7c7a7ac187887f105635b2b977e3e09186c9d46d. After staging the attributable Step 13 validation metadata, the assessed index was 754f2d2a5d5e2d603e2d90d922dc085430ca463c. The affected-test run changed only its ignored log.

### Repair inventory for step 13 changelog-management (exchange 1) (round 1)

Repairs made:

- The reviewer staged assessment metadata only. The writer owns the implementation, tests and documentation changes listed below.

Paths staged:

- Reviewer-attributable metadata: `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`. The checker accounted for all 33 received paths.

### Commit plan assessment for step 13 changelog-management (exchange 1) (round 1)

The independent checker returned state valid, ready true, with seven ordered groups, 33 staged paths and zero diagnostics. The ordered subjects were:

- `feat(release): show selector and config notices` (2 paths)
- `feat(release): ship changelog and fixes commands` (10 paths)
- `test(release): run the changelog commands in tests` (6 paths)
- `test(release): run the changelog acceptance rows` (7 paths)
- `feat(release): add the uc and uvf aliases` (1 paths)
- `docs(wiki): document changelog management` (5 paths)
- `docs(changelog-management): record step 13 validation` (2 paths)

Membership, ordering and subjects fit the received work. Refresh the final group’s completion claims and the writer-owned overall status after the findings are addressed.

### Findings and boundaries for step 13 changelog-management (exchange 1) (round 1)

Unresolved findings:

1. **Curated lookup changes section content.** `commands._curated` passes the lookup through `results.render`, which replaces every lone carriage return with LF. Step 9’s curated helper already preserves a lone return inside a line. The public command therefore splits a valid body line. Preserve the normalized section through stdout and extend the CLI test with a CRLF section containing an embedded lone return.
2. **Curated lookup reads unrelated archives.** `commands._curated` calls `curated.read_files` before `lookup`. It opens every declared archive, even when the requested section is in the root. An unreadable unrelated archive can fail a valid lookup. Restrict lookup reads to the root and the destination archive as needed. Check success through the CLI with an unrelated archive that raises on read.
3. **A provisioning check can hide interrupted-write evidence.** `commands.production_starter` resolves the download budget before `_generated` enters `transition.run_changelog`. An invalid timeout raises status 2 outside the transition’s reconciliation path. With unfinished evidence already present, the caller sees the budget error and loses the recovery diagnostic. Put starter initialization failures through the same reconciliation as other generated checks. Cover the production budget failure with unfinished evidence and with lock contention.
4. **The ordering acceptance test discards unexpected output.** `test_ordering_keys_keep_commits` drops every written line absent from the default fixture before counting. It checks ordering on the recording instead of the written section. Extra commit entries and a writer that always restores default order can both pass. Exercise explicit `topo_order = false`, `true`, and `sort_commits = "newest"`, extract the complete written list, and compare it with each recording in order and with multiplicity.
5. **Release-rule preprocessing lacks the claimed command-level proof.** `test_the_release_reader_converts_in_memory_and_creates_nothing` invokes `release_rules` directly. Its acceptance row never traverses `cli.main`. Keep the direct check and exercise the shared release reader through the shipped `fixes dry-run` command on legacy-only input. Assert the rule takes effect, the conversion notice reaches stderr, and the tree has no new TOML. Identify the future release lifecycle entry separately in validation.
6. **The first documented script invocation fails preflight.** The invocation model in `wiki/reference/changelog-management.md` gives `release_workflow.bat changelog` without a project selector. `create_context` requires one for the explicit launcher. Give a runnable invocation with `--project-root` or `--project-root-env` in that paragraph.

Boundary-crossing work:

- The reviewer changed only the exact step validation rows. The writer owns the umbrella and document-level completion claims.

### Writer instructions for step 13 changelog-management (exchange 1) (round 1)

Address each finding, update the corresponding command-level regressions and the invocation example, then refresh the step evidence and commit grouping and submit a new round.

### Decision rationale for step 13 changelog-management (exchange 1) (round 1)

Exact identity and staged attribution pass. The independent commit-plan check passes. The requestor’s coverage evidence and the reviewer’s affected run are green, but command-level behavioral evidence remains incomplete. Implementation completeness and the unresolved-findings check fail. The disposition is changes-requested.

### Final reviewer decision for step 13 changelog-management (exchange 1) (round 1)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-13-round-1 -->

## Round 2 by requestor - Step 13

- Recorded: 2026-12-11T16:02:47+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 13
- Outcome: request

### Review identity for step 13 changelog-management (round 2)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 13
Review round: 2

### Code review evidence for step 13 changelog-management (round 2)

request_index_tree: aa802447129d0d1b5f909e7f4d3611febd905710
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): show selector and config notices
group 1 path: tools/release_workflow/changelog/planning.py
group 1 path: tools/release_workflow/changelog/transition.py
group 2: feat(release): print curated lookups unchanged
group 2 path: tools/release_workflow/results.py
group 2 path: tools/release_workflow/changelog/curated.py
group 2 path: tests/unit/tools/release_workflow/test_results/test_results_tdd.py
group 2 path: tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_tdd.py
group 3: feat(release): ship changelog and fixes commands
group 3 path: tools/release_workflow/invocation.py
group 3 path: tools/release_workflow/changelog/__init__.py
group 3 path: tools/release_workflow/changelog/commands.py
group 3 path: tools/release_workflow/changelog/fixes_command.py
group 3 path: tools/release_workflow/cli.py
group 3 path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_invocation/test_invocation_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_version_commands/test_version_commands_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json
group 4: test(release): run the changelog commands in tests
group 4 path: tests/unit/tools/release_workflow/launcher_simulation.py
group 4 path: tests/unit/tools/release_workflow/changelog_command_support.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_commands/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_commands/test_changelog_commands_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_fixes_command/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_fixes_command/test_changelog_fixes_command_tdd.py
group 5: test(release): run the changelog acceptance rows
group 5 path: tests/unit/tools/release_workflow/test_changelog_acceptance/__init__.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_generated_acceptance_tdd.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_history_acceptance_tdd.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_archive_acceptance_tdd.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_curated_acceptance_tdd.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_rules_acceptance_tdd.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_recovery_acceptance_tdd.py
group 6: feat(release): add the uc and uvf aliases
group 6 path: bin/changelog.doskey
group 7: docs(wiki): document changelog management
group 7 path: wiki/README.md
group 7 path: wiki/reference/changelog-management.md
group 7 path: wiki/reference/aliases-and-launchers.md
group 7 path: wiki/reference/automation-and-direct-invocation.md
group 7 path: wiki/reference/templates.md
group 8: docs(changelog-management): record step 13 validation
group 8 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
group 8 path: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
staged path: bin/changelog.doskey
staged path: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/changelog_command_support.py
staged path: tests/unit/tools/release_workflow/launcher_simulation.py
staged path: tests/unit/tools/release_workflow/test_changelog_acceptance/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_archive_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_curated_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_generated_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_history_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_recovery_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_rules_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_commands/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_commands/test_changelog_commands_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_fixes_command/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_fixes_command/test_changelog_fixes_command_tdd.py
staged path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json
staged path: tests/unit/tools/release_workflow/test_invocation/test_invocation_tdd.py
staged path: tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_results/test_results_tdd.py
staged path: tests/unit/tools/release_workflow/test_version_commands/test_version_commands_tdd.py
staged path: tools/release_workflow/changelog/__init__.py
staged path: tools/release_workflow/changelog/commands.py
staged path: tools/release_workflow/changelog/curated.py
staged path: tools/release_workflow/changelog/fixes_command.py
staged path: tools/release_workflow/changelog/planning.py
staged path: tools/release_workflow/changelog/transition.py
staged path: tools/release_workflow/cli.py
staged path: tools/release_workflow/invocation.py
staged path: tools/release_workflow/results.py
staged path: wiki/README.md
staged path: wiki/reference/aliases-and-launchers.md
staged path: wiki/reference/automation-and-direct-invocation.md
staged path: wiki/reference/changelog-management.md
staged path: wiki/reference/templates.md
```

### Validation scope for step 13 changelog-management (round 2)

Validation scope: the whole suite.

### Requestor assessment for step 13 changelog-management (round 2)

Step 13 is fully implemented: every deliverable the plan lists for it is in
the staged work, every design acceptance row runs through `cli.main` in the
file the ownership map names, and the validation plan's Step 13 section
records it. A first implementation check found fifteen rows without that
proof (six revision, two first-render, two span-move, the second half of the
check-failure row and four recovery rows); they were written before this
request, and the second check gave Yes. Code review round 1 found six
more gaps; each is repaired with its regression test (see the writer
response), and the validation plan names them.

- Tests: `ghog day --full=speed --whole-suite`, the speed level of the
  command `pw scope day` resolves for this effort, run on the repaired
  tree, reports 9965 tests passing, coverage 100 over `tools`, no duration
  outlier and no exclusion (`exit=0`, proof speed, ended
  2026-12-11T15:58:59+01:00), with check and affected run afresh in the
  same walk (`exit=0` each). The slowest call is an untouched groundhog
  status test at 0.31 s of wall time; no exclusion was added or raised.
- Test budget: three new acceptance tests first exceeded the 0.1 s CPU
  ceiling (the moved revision rows at 0.125 s and 0.141 s, a parser-change
  row at 0.14 s). They now answer yes at the prompt in one run, and the
  parser-change row was split into a baseline rerun and a preview-then-accept
  test; the preview and `--accept` path stays covered. After the round 1
  repairs, the first walk measured
  `test_a_byte_preserving_move_keeps_the_recorded_offset` at 0.109 s; it
  now runs on a project whose HEAD carries `v0.0.25`, so only its two
  revisions render: 0.0625 s, the same row checked.
- Static checks: ruff, pyright strict, radon, vulture, the big-file check and
  the EOF check pass through the groundhog check stage. Radon first graded
  `cli._select` C, hence the `_check_tokens` and `_check_options` split;
  ruff's PLR0913 on the cross-domain recovery test led to its `_Meeting`
  case value. `markdown-check.bat` passes; cSpell reports no unknown word on
  the staged Markdown.
- Plan-named checks: `rg -n 'uv=|uvr=' bin/changelog.doskey` and
  `rg -n 'sha256|digest' wiki/reference/changelog-management.md` find
  nothing. The native record was taken again at milestone `final` and its
  sixteen checks and the timeout check passed.
- Coverage: the gate measures `tools`; `commands.py`, `fixes_command.py`,
  `cli.py`, `invocation.py`, `planning.py`, `transition.py`, `results.py`
  and `curated.py` are at 100%.
- Architecture: the two handlers translate tokens and options into Step
  11's request and transition and render an `OperationResult`; they hold no
  changelog rule. Their domain imports stay inside functions, so `version`
  and `versions` load no changelog module. No domain module imports the CLI.
- Performance: a command costs what Step 11's transition costs, linear in
  the bytes of the managed files; the option check is constant.
- Feature integrity: `version` and `versions` keep their tokens and outputs
  and now refuse the two new options with status 2, as the step requires.
  Four production files outside the step's file list changed:
  `planning.py` and `transition.py` so that two design acceptance rows can
  be observed on stderr, and in round 2 `results.py` (`verbatim`, used only
  by the curated lookup; every other operation's data and every diagnostic
  is still normalized) and `curated.py` (`lookup_section`; `lookup` and
  `read_files` are unchanged). `senv.bat` does not load the alias fragment
  yet.

### Implementation report for step 13 changelog-management (round 2)

Step 13 ships the `changelog` and `fixes` commands with `--accept` and
`--commit-list-lines`, the `uc` and `uvf` alias fragment, the acceptance
matrix through `cli.main` and the reference pages. Round 2 repairs the six
round 1 findings; the entries below describe the repaired state.

- `tools/release_workflow/results.py` (round 2): `OperationResult.verbatim`;
  `render` writes verbatim data unchanged and normalizes all other data and
  every diagnostic to LF as before.
- `tools/release_workflow/changelog/curated.py` (round 2):
  `lookup_section` reads the root, then the destination archive only when
  the root lacks the section, through `_candidates`, which `_searched` now
  shares; `lookup` and `read_files` are unchanged.

- `tools/release_workflow/invocation.py`: `InvocationRequest` and
  `InvocationContext` gain `accept` and `commit_list_lines`, passed from the
  request to the context unchanged.
- `tools/release_workflow/cli.py`: `--accept` (store true) and
  `--commit-list-lines` (append, single) parse anywhere among the operation
  tokens. `Handler` gains `options` and `validate_options`;
  `SHIPPED_HANDLERS` adds `changelog` and `fixes`. `_select` now calls
  `_check_tokens` and `_check_options`, split for the complexity gate with
  the same messages in the same order: an option a handler does not declare
  fails with status 2 before any read, as a stray token does.
- `tools/release_workflow/changelog/commands.py` (new, 228 lines):
  - `validate_changelog`: no token, `latest`, or one stable version
    (`vX.Y.Z` or `X.Y.Z`); a snapshot token, a malformed version or an extra
    token fails with status 2 before any read.
  - `validate_options`: `--commit-list-lines` needs a version token and must
    read as `<start>:<end>`, also before any read.
  - `ChangelogCommand`: curated mode validates (`valid sections=<n>`) or
    prints one section with LF endings through `lookup_section`, `verbatim`
    so a lone carriage return stays, never provisions git-cliff, refuses
    `--commit-list-lines` and takes `--accept` as a notice. Generated mode
    runs Step 11's `run_changelog` with the production starter
    (`production_starter`: the project's pin, the caller's budget, this
    checkout's cache, resolved once at the starter's first call, inside the
    transition's reconciled check), the console prompt (`console_confirm`:
    the preview and question on stderr, yes only on `y` or `yes`) and the
    transition's ports, each replaceable by tests.
  - Output: one `created`, `replaced` or `deleted` record per written file
    in write order, then one `rendered <version> range=<range> commits=<n>`
    per rendered range; `unchanged` when nothing is written; a preview is
    the whole of stdout. Notices and failures go to stderr; each failure
    keeps its status (1, 2 or 3).
- `tools/release_workflow/changelog/fixes_command.py` (new, 254 lines):
  `validate_fixes` takes exactly one of `init`, `convert` and `dry-run`.
  `init` and `convert` read their rules back before writing, then write
  `.changelog-fixes.toml` through the changelog transition under the
  operation lock (contention status 1, leftover evidence status 2,
  completed residue removed with a notice, a rules file appearing meanwhile
  checked again under the lock). `dry-run` prints the report and writes
  nothing. In curated mode each operation reads no rules or changelog file,
  writes nothing, exits 0 and explains on stderr why; `convert` first fails
  with status 2 when the TOML exists.
- `tools/release_workflow/changelog/planning.py` and `transition.py`
  (outside the step's file list): the plan's notices open with the release
  selector's warnings, and each transition pass prepends the git-cliff
  configuration's notices, so the unvalidated-release warning and the
  configuration files the engine does not read reach stderr, as two design
  acceptance rows require.
- `tools/release_workflow/changelog/__init__.py`: docstring names the two
  modules; its CRLF line endings are kept.
- `bin/changelog.doskey` (new): `uc` and `uvf`, both
  `release_alias.bat changelog $*`; `senv.bat` does not load it yet.
- Tests:
  - `test_cli_tdd.py`: tokens and both options reach the handler; invalid
    tokens, either option on another handler, a lone or malformed
    `--commit-list-lines` fail with status 2 before any read; the four
    shipped names.
  - `test_invocation_tdd.py`: both options reach the context.
  - `test_release_acceptance_tdd.py` and `test_version_commands_tdd.py`:
    the shipped table is now four names.
  - `changelog_command_support.py` (new): `Commands` binds a case's sandbox,
    lock facts, fake starter, prompt, recorder, lock factory and file view
    to the shipped handlers and runs one command through `cli.main`;
    `launcher_simulation.py` routes `head_commit`, `commit_graph` and
    `path_status` to the sandbox.
  - `test_changelog_commands_tdd.py` (16 test functions) and
    `test_changelog_fixes_command_tdd.py` (14 tests): output contract,
    statuses, prompt, production starter, init, convert, dry-run and the
    curated notices; round 2 adds the lone carriage return, the unreadable
    unrelated archive and the refused budget (alone, with unfinished
    evidence, under another lock).
  - `test_results_tdd.py` and `test_changelog_curated_tdd.py` (round 2):
    verbatim rendering, and both lookups over the Step 9 lookup cases plus
    a section of the root found beside an unreadable archive.
  - `test_changelog_acceptance/` (new, six files, 94 test functions): every
    design acceptance row through `cli.main`, in the file the plan's
    ownership map names. Generated (468 lines) and history (311 lines) were
    split by the plan's 550-line guidance; archive 431, recovery 357, rules
    219, curated 138. `test_ordering_keys_keep_commits` (round 2: the four
    recorded orderings, the whole written list compared with each
    recording in order) and `test_frozen_inputs_root_only` replay Step
    12's recordings; round 2 adds `fixes dry-run` over legacy-only rules
    to the rules file. The
    recovery file kills a run between its writes by raising a
    `BaseException` from the recorder after the archive's write, so no
    handler restores, then checks that the next run names the evidence and
    each path of its write set and that the retained copies give back the
    original bytes.
  - `native_checks.v1.json`: recorded again at milestone `final` because its
    two `gcliff` checks bind the digest of `invocation.py`; all sixteen
    checks and the timeout check passed.
- Wiki: `wiki/reference/changelog-management.md` (new) covers the
  invocation model (round 2: a script names the project with
  `--project-root` or `--project-root-env`), where to change what a reader
  sees (requirement Q06),
  commands, options, aliases, output, statuses, configuration, generated
  and curated modes, fix rules and recovery; `aliases-and-launchers.md`,
  `automation-and-direct-invocation.md`, `templates.md` and the wiki index
  list the new commands, aliases and the starter rules template.
- Validation plan: Step 13 rows, document status `Yes, it is implemented.`,
  and the round 1 repairs with their regression tests; umbrella row 4
  completed with its requirement and validation plan.

Writer notes: `.reviews/a.changelog-management.step13.journal.md` and
`.reviews/a.changelog-management.step13.handoff.md`.

### Change summary for step 13 changelog-management (round 2)

Staged paths (37), grouped in the root `a.commit` from least to most
dependent:

1. `feat(release): show selector and config notices`:
   `tools/release_workflow/changelog/planning.py`,
   `tools/release_workflow/changelog/transition.py`
2. `feat(release): print curated lookups unchanged` (new in round 2):
   `tools/release_workflow/results.py`,
   `tools/release_workflow/changelog/curated.py`,
   `tests/unit/tools/release_workflow/test_results/test_results_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_tdd.py`
3. `feat(release): ship changelog and fixes commands`:
   `tools/release_workflow/invocation.py`,
   `tools/release_workflow/changelog/__init__.py`,
   `tools/release_workflow/changelog/commands.py`,
   `tools/release_workflow/changelog/fixes_command.py`,
   `tools/release_workflow/cli.py`,
   `tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py`,
   `tests/unit/tools/release_workflow/test_invocation/test_invocation_tdd.py`,
   `tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py`,
   `tests/unit/tools/release_workflow/test_version_commands/test_version_commands_tdd.py`,
   `tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json`
4. `test(release): run the changelog commands in tests`:
   `tests/unit/tools/release_workflow/launcher_simulation.py`,
   `tests/unit/tools/release_workflow/changelog_command_support.py`, and the
   package marker and test module of `test_changelog_commands/` and
   `test_changelog_fixes_command/`
5. `test(release): run the changelog acceptance rows`: the package marker and
   the six `_tdd.py` files of
   `tests/unit/tools/release_workflow/test_changelog_acceptance/`
6. `feat(release): add the uc and uvf aliases`: `bin/changelog.doskey`
7. `docs(wiki): document changelog management`: `wiki/README.md`,
   `wiki/reference/changelog-management.md`,
   `wiki/reference/aliases-and-launchers.md`,
   `wiki/reference/automation-and-direct-invocation.md`,
   `wiki/reference/templates.md`
8. `docs(changelog-management): record step 13 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`,
   `docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md`

Group 2 changes only what group 3 calls (`verbatim`, `lookup_section`), and
its tests import nothing new, so each commit's suite stays green. Group 3
holds the tests that pin the shipped table, and the native record whose
digest binds `invocation.py`; `results.py` and `curated.py` are not bound by
it. Groups 4 and 5 are new test modules that import group 3's handlers.
Every staged path is LF but `tools/release_workflow/changelog/__init__.py`,
kept CRLF as before. The review transcript stays unstaged for its residual
commit. `commit-plan-check.bat --format json` reports the plan ready
(exit 0).

### Writer response for step 13 changelog-management (round 2)

Writer response:

All six round 1 findings are accepted and repaired; there is no disagreement.
The reviewer's staged change to the Step 13 analysis (No, with a missing-work
list) is replaced by the repaired state: Yes, with a "Code review round 1
repairs" bullet naming each repair and its regression test.

1. Lone carriage return in a curated lookup: `OperationResult` gains
   `verbatim`; `render` writes such data unchanged and still normalizes
   every other operation's data and every diagnostic. The lookup's section
   is `verbatim`. `test_curated_lookup_prints_the_section_with_lf` now runs
   a CRLF root whose `0.0.23` line holds a lone return, through `cli.main`,
   and expects it on stdout; `test_verbatim_data_keeps_its_carriage_returns`
   covers `render` both ways.
2. Unrelated archives: `curated.lookup_section` reads the root, then the
   version's destination archive only when the root lacks the section, and
   opens no other declared archive; the command uses it.
   `test_curated_lookup_opens_no_unrelated_archive` declares two archives,
   makes the unneeded one a directory (unreadable), and looks up a section
   of the root and a section of the other archive through `cli.main`. The
   Step 9 lookup unit tests run both `lookup` and `lookup_section`, and
   `test_lookup_section_opens_no_archive_for_a_section_of_the_root` first
   shows that the directory raises on read.
3. Budget before reconciliation: `production_starter` now returns a starter
   that resolves the pin and the download budget once, at its first call,
   which `run_changelog` makes inside its reconciled check.
   `test_a_refused_budget_is_reconciled_like_a_check` binds the production
   starter through `cli.main` with
   `LLM_SHARED_GIT_CLIFF_DOWNLOAD_TIMEOUT_SECONDS=5`: alone, status 2 naming
   the variable; with unfinished changelog evidence, status 2 naming the
   evidence; under another operation's lock, status 1.
   `test_production_starter_binds_pin_budget_and_cache` now checks that
   nothing is bound before the first call and that two calls bind once.
4. Ordering row: `test_ordering_keys_keep_commits` runs the four recorded
   configurations (`topo_order = false` or `true`, `topo_order_commits`,
   `sort_commits = "newest"`), extracts every line after the target's
   `### Features (v0.0.25)` heading up to the next released section, and
   compares it with the recording as a list, so order and multiplicity
   both count; it also asserts that the `newest` recording is the reverse
   of the default one, so restoring the default order would fail.
5. Release reader through the command:
   `test_fixes_dry_run_reads_the_legacy_rules_in_memory` runs
   `fixes dry-run` with `.changelog.fixes` alone and a root line holding
   `v1.2`: the report shows the converted `=>` rule changing it, stderr has
   the in-memory notice and the rule's behavior-change notice, the tree is
   unchanged and git-cliff is never provisioned. The direct
   `release_rules` check stays; the validation plan names item 5's release
   lifecycle as its other, not yet shipped, caller.
6. Reference page: the invocation model now gives
   `release_workflow.bat changelog --project-root C:\work\app` and
   `--project-root-env RELEASE_PROJECT`.

The first speed walk on the repaired tree measured
`test_a_byte_preserving_move_keeps_the_recorded_offset` at 0.109 s of
lifecycle CPU, over the 0.100 s ceiling; it now runs on a project whose HEAD
carries `v0.0.25`, so only its two revisions render (0.0625 s), and the
second walk is green.

`a.commit` gains a group before the commands group,
`feat(release): print curated lookups unchanged` (`results.py`,
`curated.py` and their two test files), and the bodies of the commands,
command-test, acceptance, wiki and validation groups name the repairs.

### Reviewer focus for step 13 changelog-management (round 2)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-13-round-2 -->

## Round 2 by reviewer - Step 13

- Recorded: 2026-12-11T16:10:54+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 13
- Outcome: answer

### Assessed index identity for step 13 changelog-management (exchange 1) (round 2)

Baseline index tree: aa802447129d0d1b5f909e7f4d3611febd905710

Assessed index tree: 318dc388c46a950fa7e9f8cd28de6bb8be40e9de

### Implementation check for step 13 changelog-management (exchange 1) (round 2)

Result:

No. Step 13 has NOT been fully implemented. The reviewer verified all six round 1 repairs in the staged implementation, tests and wiki. Two findings remain in the public curated lookup.

Validation plan effects:

Updated the Step 13 completion, missing work, performance and feature-integrity entries. The umbrella digest matched its baseline.

### Pre-repair mandatory checks and coverage for step 13 changelog-management (exchange 1) (round 2)

The writer reports 9,965 tests passing, 100% tools coverage and green speed and native gates. The independent ghog affected --no-cov run used the bound whole-suite scope and exited 0 with fail=0 and warn=0. Both findings follow from the staged command path.

### Resolved validation set and sources for step 13 changelog-management (exchange 1) (round 2)

`ghog day --full=speed --whole-suite` is the project-sourced gate. The current scope resolver selects the whole suite, and the built-in speed policy supplies the level.

### Resolver drift and direction for step 13 changelog-management (exchange 1) (round 2)

The current validation set and sources match the request.

### Repository state around validation for step 13 changelog-management (exchange 1) (round 2)

The ordered comparison reports the updated Step 13 assessment at docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md and the ignored test log a.ghog.log. The validation-plan edit was attributable and passed git apply --cached --check. The assessed tree is 318dc388c46a950fa7e9f8cd28de6bb8be40e9de. The remaining paths and the umbrella digest matched.

### Repair inventory for step 13 changelog-management (exchange 1) (round 2)

Repairs made:

- The reviewer updated the Step 13 assessment. The writer owns both technical repairs.

Paths staged:

- docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md contains the attributable assessment. The independent checker accounted for all 37 received paths.

### Commit plan assessment for step 13 changelog-management (exchange 1) (round 2)

The independent checker returned valid, ready=true, 37 staged paths, eight ordered groups and zero diagnostics. The grouping, order and subjects match the staged work.

- `feat(release): show selector and config notices` (2 paths)
- `feat(release): print curated lookups unchanged` (4 paths)
- `feat(release): ship changelog and fixes commands` (10 paths)
- `test(release): run the changelog commands in tests` (6 paths)
- `test(release): run the changelog acceptance rows` (7 paths)
- `feat(release): add the uc and uvf aliases` (1 paths)
- `docs(wiki): document changelog management` (5 paths)
- `docs(changelog-management): record step 13 validation` (2 paths)

### Findings and boundaries for step 13 changelog-management (exchange 1) (round 2)

Unresolved findings:

1. **Malformed bytes change on successful lookup.** At `tools/release_workflow/changelog/commands.py:223`, a valid heading followed by a body byte such as `0xff` reaches `decode` with replacement enabled. `read_blocks` tolerates the byte while the section span retains it. The CLI then emits U+FFFD and status 0. Check the selected span strictly, return a diagnostic with empty stdout on malformed UTF-8, and cover this case through the CLI. Keep CRLF normalization and embedded lone CR behavior for valid text.
2. **A missing version parses both files twice.** At the end of `curated.lookup_section`, each present candidate has already passed through `_spans`. Calling `lookup` repeats the entire parse of the root and any present destination archive to construct the diagnostic. Use the first pass to report the searched and absent paths. Cover a missing version and assert one parse per present file.

Boundary-crossing work:

- The writer owns umbrella and overall completion entries. Reviewer edits were confined to the Step 13 validation assessment.

### Writer instructions for step 13 changelog-management (exchange 1) (round 2)

Address the two lookup findings, run the focused regressions and the resolved validation gate, then refresh Step 13 evidence and the commit plan before publishing the next round.

### Decision rationale for step 13 changelog-management (exchange 1) (round 2)

Identity, received index, staged attribution and commit-plan checks pass. The writer supplied green validation and coverage evidence, and the independent affected run passed. Completeness and unresolved-findings checks fail because the public lookup changes malformed content on success and repeats parsing on a miss. Changes requested.

### Final reviewer decision for step 13 changelog-management (exchange 1) (round 2)

Decision: changes-requested. The writer must address the concrete instructions and publish another review round. This advisory answer does not authorize a commit.

<!-- review-entry-id: answer-step-13-round-2 -->

## Round 3 by requestor - Step 13

- Recorded: 2026-12-11T16:31:33+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 13
- Outcome: request

### Review identity for step 13 changelog-management (round 3)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Implementation plan: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Implementation step: 13
Review round: 3

### Code review evidence for step 13 changelog-management (round 3)

request_index_tree: dbbe82e1cb972f499c83f7ee95eeb97d635c50b0
resolved_validation_set:

- `ghog day --full=speed --whole-suite` (sources: project)

test_scope:
{"fingerprint": "686958cdf490661b3207a810e06364a48e923f6bf1c8c33c9a555c7f23cc75b6", "group": null, "proof": "speed", "requirement": "docs/v0.14.0/feature-request.v0.14.0.changelog-management.md", "scope": "whole"}

commit_plan_result:

```text
state: valid
ready: true
group 1: feat(release): show selector and config notices
group 1 path: tools/release_workflow/changelog/planning.py
group 1 path: tools/release_workflow/changelog/transition.py
group 2: feat(release): print curated lookups unchanged
group 2 path: tools/release_workflow/results.py
group 2 path: tools/release_workflow/changelog/curated.py
group 2 path: tests/unit/tools/release_workflow/test_results/test_results_tdd.py
group 2 path: tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_tdd.py
group 3: feat(release): ship changelog and fixes commands
group 3 path: tools/release_workflow/invocation.py
group 3 path: tools/release_workflow/changelog/__init__.py
group 3 path: tools/release_workflow/changelog/commands.py
group 3 path: tools/release_workflow/changelog/fixes_command.py
group 3 path: tools/release_workflow/cli.py
group 3 path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_invocation/test_invocation_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_version_commands/test_version_commands_tdd.py
group 3 path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json
group 4: test(release): run the changelog commands in tests
group 4 path: tests/unit/tools/release_workflow/launcher_simulation.py
group 4 path: tests/unit/tools/release_workflow/changelog_command_support.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_commands/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_commands/test_changelog_commands_tdd.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_fixes_command/__init__.py
group 4 path: tests/unit/tools/release_workflow/test_changelog_fixes_command/test_changelog_fixes_command_tdd.py
group 5: test(release): run the changelog acceptance rows
group 5 path: tests/unit/tools/release_workflow/test_changelog_acceptance/__init__.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_generated_acceptance_tdd.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_history_acceptance_tdd.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_archive_acceptance_tdd.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_curated_acceptance_tdd.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_rules_acceptance_tdd.py
group 5 path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_recovery_acceptance_tdd.py
group 6: feat(release): add the uc and uvf aliases
group 6 path: bin/changelog.doskey
group 7: docs(wiki): document changelog management
group 7 path: wiki/README.md
group 7 path: wiki/reference/changelog-management.md
group 7 path: wiki/reference/aliases-and-launchers.md
group 7 path: wiki/reference/automation-and-direct-invocation.md
group 7 path: wiki/reference/templates.md
group 8: docs(changelog-management): record step 13 validation
group 8 path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
group 8 path: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
staged path: bin/changelog.doskey
staged path: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
staged path: docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md
staged path: tests/unit/tools/release_workflow/changelog_command_support.py
staged path: tests/unit/tools/release_workflow/launcher_simulation.py
staged path: tests/unit/tools/release_workflow/test_changelog_acceptance/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_archive_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_curated_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_generated_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_history_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_recovery_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_acceptance/test_changelog_rules_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_commands/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_commands/test_changelog_commands_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_tdd.py
staged path: tests/unit/tools/release_workflow/test_changelog_fixes_command/__init__.py
staged path: tests/unit/tools/release_workflow/test_changelog_fixes_command/test_changelog_fixes_command_tdd.py
staged path: tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py
staged path: tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json
staged path: tests/unit/tools/release_workflow/test_invocation/test_invocation_tdd.py
staged path: tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py
staged path: tests/unit/tools/release_workflow/test_results/test_results_tdd.py
staged path: tests/unit/tools/release_workflow/test_version_commands/test_version_commands_tdd.py
staged path: tools/release_workflow/changelog/__init__.py
staged path: tools/release_workflow/changelog/commands.py
staged path: tools/release_workflow/changelog/curated.py
staged path: tools/release_workflow/changelog/fixes_command.py
staged path: tools/release_workflow/changelog/planning.py
staged path: tools/release_workflow/changelog/transition.py
staged path: tools/release_workflow/cli.py
staged path: tools/release_workflow/invocation.py
staged path: tools/release_workflow/results.py
staged path: wiki/README.md
staged path: wiki/reference/aliases-and-launchers.md
staged path: wiki/reference/automation-and-direct-invocation.md
staged path: wiki/reference/changelog-management.md
staged path: wiki/reference/templates.md
```

### Validation scope for step 13 changelog-management (round 3)

Validation scope: the whole suite.

### Requestor assessment for step 13 changelog-management (round 3)

Step 13 is fully implemented: every deliverable the plan lists for it is in
the staged work, every design acceptance row runs through `cli.main` in the
file the ownership map names, and the validation plan's Step 13 section
records it. A first implementation check found fifteen rows without that
proof (six revision, two first-render, two span-move, the second half of the
check-failure row and four recovery rows); they were written before this
request, and the second check gave Yes. Code review round 1 found six
more gaps and round 2 two more in the curated lookup; each is repaired with
its regression test (see the writer response), and the validation plan
names them.

- Tests: `ghog day --full=speed --whole-suite`, the speed level of the
  command `pw scope day` resolves for this effort, run on the tree with the
  round 2 repairs, reports 9969 tests passing, coverage 100 over `tools`,
  no duration outlier and no exclusion (`exit=0`, proof speed, ended
  2026-12-11T16:29:48+01:00), with check and affected run afresh in the
  same walk (`exit=0` each); the check stage only wrapped the new
  `curated.py` import, staged as formatted. The slowest call is an untouched groundhog
  status test at 0.31 s of wall time; no exclusion was added or raised.
- Test budget: three new acceptance tests first exceeded the 0.1 s CPU
  ceiling (the moved revision rows at 0.125 s and 0.141 s, a parser-change
  row at 0.14 s). They now answer yes at the prompt in one run, and the
  parser-change row was split into a baseline rerun and a preview-then-accept
  test; the preview and `--accept` path stays covered. After the round 1
  repairs, the first walk measured
  `test_a_byte_preserving_move_keeps_the_recorded_offset` at 0.109 s; it
  now runs on a project whose HEAD carries `v0.0.25`, so only its two
  revisions render: 0.0625 s, the same row checked.
- Static checks: ruff, pyright strict, radon, vulture, the big-file check and
  the EOF check pass through the groundhog check stage. Radon first graded
  `cli._select` C, hence the `_check_tokens` and `_check_options` split;
  ruff's PLR0913 on the cross-domain recovery test led to its `_Meeting`
  case value. `markdown-check.bat` passes; cSpell reports no unknown word on
  the staged Markdown.
- Plan-named checks: `rg -n 'uv=|uvr=' bin/changelog.doskey` and
  `rg -n 'sha256|digest' wiki/reference/changelog-management.md` find
  nothing. The native record was taken again at milestone `final` and its
  sixteen checks and the timeout check passed.
- Coverage: the gate measures `tools`; `commands.py`, `fixes_command.py`,
  `cli.py`, `invocation.py`, `planning.py`, `transition.py`, `results.py`
  and `curated.py` are at 100%.
- Architecture: the two handlers translate tokens and options into Step
  11's request and transition and render an `OperationResult`; they hold no
  changelog rule. Their domain imports stay inside functions, so `version`
  and `versions` load no changelog module. No domain module imports the CLI.
- Performance: a command costs what Step 11's transition costs, linear in
  the bytes of the managed files; the option check is constant. A curated
  lookup parses each file it reads once, a missing version included.
- Feature integrity: `version` and `versions` keep their tokens and outputs
  and now refuse the two new options with status 2, as the step requires.
  Four production files outside the step's file list changed:
  `planning.py` and `transition.py` so that two design acceptance rows can
  be observed on stderr, and in round 2 `results.py` (`verbatim`, used only
  by the curated lookup; every other operation's data and every diagnostic
  is still normalized) and `curated.py` (`lookup_section`, and in round 3
  the UTF-8 check of the found section, which `lookup` shares; `lookup`
  otherwise and `read_files` are unchanged). `senv.bat` does not load the
  alias fragment yet.

### Implementation report for step 13 changelog-management (round 3)

Step 13 ships the `changelog` and `fixes` commands with `--accept` and
`--commit-list-lines`, the `uc` and `uvf` alias fragment, the acceptance
matrix through `cli.main` and the reference pages. Round 2 repaired the six
round 1 findings and round 3 repairs the two round 2 findings; the entries
below describe the repaired state.

- `tools/release_workflow/results.py` (round 2): `OperationResult.verbatim`;
  `render` writes verbatim data unchanged and normalizes all other data and
  every diagnostic to LF as before.
- `tools/release_workflow/changelog/curated.py` (rounds 2 and 3):
  `lookup_section` reads the root, then the destination archive only when
  the root lacks the section, through `_candidates`, which `_searched` now
  shares, and reports a missing section from its own pass through
  `_not_found`, which `lookup` shares, parsing each file once. `_sections`
  (formerly `_spans`) yields the matching `Section`; `_printed` checks each
  line of the found section with `text.line_text` and returns it with LF
  endings, so both lookups refuse bytes that are not UTF-8 with status 2
  naming file, line and byte. `read_files` is unchanged.

- `tools/release_workflow/invocation.py`: `InvocationRequest` and
  `InvocationContext` gain `accept` and `commit_list_lines`, passed from the
  request to the context unchanged.
- `tools/release_workflow/cli.py`: `--accept` (store true) and
  `--commit-list-lines` (append, single) parse anywhere among the operation
  tokens. `Handler` gains `options` and `validate_options`;
  `SHIPPED_HANDLERS` adds `changelog` and `fixes`. `_select` now calls
  `_check_tokens` and `_check_options`, split for the complexity gate with
  the same messages in the same order: an option a handler does not declare
  fails with status 2 before any read, as a stray token does.
- `tools/release_workflow/changelog/commands.py` (new, 232 lines):
  - `validate_changelog`: no token, `latest`, or one stable version
    (`vX.Y.Z` or `X.Y.Z`); a snapshot token, a malformed version or an extra
    token fails with status 2 before any read.
  - `validate_options`: `--commit-list-lines` needs a version token and must
    read as `<start>:<end>`, also before any read.
  - `ChangelogCommand`: curated mode validates (`valid sections=<n>`) or
    prints one section with LF endings through `lookup_section`, decoded
    strictly (round 3) and `verbatim`
    so a lone carriage return stays, never provisions git-cliff, refuses
    `--commit-list-lines` and takes `--accept` as a notice. Generated mode
    runs Step 11's `run_changelog` with the production starter
    (`production_starter`: the project's pin, the caller's budget, this
    checkout's cache, resolved once at the starter's first call, inside the
    transition's reconciled check), the console prompt (`console_confirm`:
    the preview and question on stderr, yes only on `y` or `yes`) and the
    transition's ports, each replaceable by tests.
  - Output: one `created`, `replaced` or `deleted` record per written file
    in write order, then one `rendered <version> range=<range> commits=<n>`
    per rendered range; `unchanged` when nothing is written; a preview is
    the whole of stdout. Notices and failures go to stderr; each failure
    keeps its status (1, 2 or 3).
- `tools/release_workflow/changelog/fixes_command.py` (new, 254 lines):
  `validate_fixes` takes exactly one of `init`, `convert` and `dry-run`.
  `init` and `convert` read their rules back before writing, then write
  `.changelog-fixes.toml` through the changelog transition under the
  operation lock (contention status 1, leftover evidence status 2,
  completed residue removed with a notice, a rules file appearing meanwhile
  checked again under the lock). `dry-run` prints the report and writes
  nothing. In curated mode each operation reads no rules or changelog file,
  writes nothing, exits 0 and explains on stderr why; `convert` first fails
  with status 2 when the TOML exists.
- `tools/release_workflow/changelog/planning.py` and `transition.py`
  (outside the step's file list): the plan's notices open with the release
  selector's warnings, and each transition pass prepends the git-cliff
  configuration's notices, so the unvalidated-release warning and the
  configuration files the engine does not read reach stderr, as two design
  acceptance rows require.
- `tools/release_workflow/changelog/__init__.py`: docstring names the two
  modules; its CRLF line endings are kept.
- `bin/changelog.doskey` (new): `uc` and `uvf`, both
  `release_alias.bat changelog $*`; `senv.bat` does not load it yet.
- Tests:
  - `test_cli_tdd.py`: tokens and both options reach the handler; invalid
    tokens, either option on another handler, a lone or malformed
    `--commit-list-lines` fail with status 2 before any read; the four
    shipped names.
  - `test_invocation_tdd.py`: both options reach the context.
  - `test_release_acceptance_tdd.py` and `test_version_commands_tdd.py`:
    the shipped table is now four names.
  - `changelog_command_support.py` (new): `Commands` binds a case's sandbox,
    lock facts, fake starter, prompt, recorder, lock factory and file view
    to the shipped handlers and runs one command through `cli.main`;
    `launcher_simulation.py` routes `head_commit`, `commit_graph` and
    `path_status` to the sandbox.
  - `test_changelog_commands_tdd.py` (17 test functions) and
    `test_changelog_fixes_command_tdd.py` (14 tests): output contract,
    statuses, prompt, production starter, init, convert, dry-run and the
    curated notices; round 2 adds the lone carriage return, the unreadable
    unrelated archive and the refused budget (alone, with unfinished
    evidence, under another lock); round 3 adds a section that is not UTF-8
    (status 2, nothing on stdout).
  - `test_results_tdd.py` and `test_changelog_curated_tdd.py` (round 2):
    verbatim rendering, and both lookups over the Step 9 lookup cases plus
    a section of the root found beside an unreadable archive; round 3 adds
    a section that is not UTF-8 among others, for both lookups, and one
    parse per file for a missing section.
  - `test_changelog_acceptance/` (new, six files, 94 test functions): every
    design acceptance row through `cli.main`, in the file the plan's
    ownership map names. Generated (468 lines) and history (311 lines) were
    split by the plan's 550-line guidance; archive 431, recovery 357, rules
    219, curated 138. `test_ordering_keys_keep_commits` (round 2: the four
    recorded orderings, the whole written list compared with each
    recording in order) and `test_frozen_inputs_root_only` replay Step
    12's recordings; round 2 adds `fixes dry-run` over legacy-only rules
    to the rules file. The
    recovery file kills a run between its writes by raising a
    `BaseException` from the recorder after the archive's write, so no
    handler restores, then checks that the next run names the evidence and
    each path of its write set and that the retained copies give back the
    original bytes.
  - `native_checks.v1.json`: recorded again at milestone `final` because its
    two `gcliff` checks bind the digest of `invocation.py`; all sixteen
    checks and the timeout check passed.
- Wiki: `wiki/reference/changelog-management.md` (new) covers the
  invocation model (round 2: a script names the project with
  `--project-root` or `--project-root-env`), where to change what a reader
  sees (requirement Q06),
  commands, options, aliases, output, statuses, configuration, generated
  and curated modes, fix rules and recovery; `aliases-and-launchers.md`,
  `automation-and-direct-invocation.md`, `templates.md` and the wiki index
  list the new commands, aliases and the starter rules template.
- Validation plan: Step 13 rows, document status `Yes, it is implemented.`,
  and the round 1 repairs with their regression tests; umbrella row 4
  completed with its requirement and validation plan.

Writer notes: `.reviews/a.changelog-management.step13.journal.md` and
`.reviews/a.changelog-management.step13.handoff.md`.

### Change summary for step 13 changelog-management (round 3)

Staged paths (37), grouped in the root `a.commit` from least to most
dependent:

1. `feat(release): show selector and config notices`:
   `tools/release_workflow/changelog/planning.py`,
   `tools/release_workflow/changelog/transition.py`
2. `feat(release): print curated lookups unchanged` (new in round 2; round 3
   adds the UTF-8 check of the found section and the single parse on a miss):
   `tools/release_workflow/results.py`,
   `tools/release_workflow/changelog/curated.py`,
   `tests/unit/tools/release_workflow/test_results/test_results_tdd.py`,
   `tests/unit/tools/release_workflow/test_changelog_curated/test_changelog_curated_tdd.py`
3. `feat(release): ship changelog and fixes commands`:
   `tools/release_workflow/invocation.py`,
   `tools/release_workflow/changelog/__init__.py`,
   `tools/release_workflow/changelog/commands.py`,
   `tools/release_workflow/changelog/fixes_command.py`,
   `tools/release_workflow/cli.py`,
   `tests/unit/tools/release_workflow/test_cli/test_cli_tdd.py`,
   `tests/unit/tools/release_workflow/test_invocation/test_invocation_tdd.py`,
   `tests/unit/tools/release_workflow/test_release_acceptance/test_release_acceptance_tdd.py`,
   `tests/unit/tools/release_workflow/test_version_commands/test_version_commands_tdd.py`,
   `tests/unit/tools/release_workflow/test_git_cliff_native_evidence/native_checks.v1.json`
4. `test(release): run the changelog commands in tests`:
   `tests/unit/tools/release_workflow/launcher_simulation.py`,
   `tests/unit/tools/release_workflow/changelog_command_support.py`, and the
   package marker and test module of `test_changelog_commands/` and
   `test_changelog_fixes_command/`
5. `test(release): run the changelog acceptance rows`: the package marker and
   the six `_tdd.py` files of
   `tests/unit/tools/release_workflow/test_changelog_acceptance/`
6. `feat(release): add the uc and uvf aliases`: `bin/changelog.doskey`
7. `docs(wiki): document changelog management`: `wiki/README.md`,
   `wiki/reference/changelog-management.md`,
   `wiki/reference/aliases-and-launchers.md`,
   `wiki/reference/automation-and-direct-invocation.md`,
   `wiki/reference/templates.md`
8. `docs(changelog-management): record step 13 validation`:
   `docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md`,
   `docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md`

Group 2 changes only what group 3 calls (`verbatim`, `lookup_section`), and
its tests import nothing new, so each commit's suite stays green. Group 3
holds the tests that pin the shipped table, and the native record whose
digest binds `invocation.py`; `results.py` and `curated.py` are not bound by
it. Groups 4 and 5 are new test modules that import group 3's handlers.
Every staged path is LF but `tools/release_workflow/changelog/__init__.py`,
kept CRLF as before. The review transcript stays unstaged for its residual
commit. `commit-plan-check.bat --format json` reports the plan ready
(exit 0).

### Writer response for step 13 changelog-management (round 3)

Writer response:

Both round 2 findings are accepted and repaired; there is no disagreement.
The reviewer's staged change to the Step 13 analysis (No, with a
missing-work list, and the performance and feature-integrity lines) is
replaced by the repaired state: Yes, a "Code review round 2 repairs" bullet
naming each repair and its regression test, and the two lines restated
with the facts.

1. Malformed bytes on a successful lookup: `curated._printed` checks each
   line of the found section with `text.line_text`, the decoder the grammar
   checks already use, before returning it with LF endings. Bytes that are
   not UTF-8 fail with status 2 as
   `<file>:<line>: not UTF-8 at byte <n> of the line; a changelog file is UTF-8`;
   bytes elsewhere in the file are not checked, since the design's lookup
   runs no other check. `commands._curated` now decodes strictly, so no
   replacement character can reach stdout. CRLF normalization and the
   embedded lone carriage return are unchanged (their tests still pass).
   `test_curated_lookup_refuses_a_section_that_is_not_utf8` runs a CRLF root
   with `0xff` in the `0.0.23` body through `cli.main`: status 2, empty
   stdout, the line and byte on stderr, no U+FFFD.
   `test_a_found_section_that_is_not_utf8_fails_naming_its_line` runs both
   lookups: `0.0.24` is still found while `0.0.23` holds the byte, and
   `0.0.23` fails at line 9, byte 7.
2. Double parse on a missing version: `lookup_section` now collects the
   present and absent candidates itself and raises `_not_found`, the
   message builder `lookup` also uses, so it never calls `lookup`.
   `_spans` became `_sections`, yielding the `Section` so `_printed` can name
   the line. `test_lookup_section_parses_each_file_once_for_a_missing_section`
   wraps `read_curated_file` and asserts exactly one parse of the root and
   one of its archive for a missing `0.0.19`; the four existing
   missing-section cases still give the same message for both lookups, so
   the searched and absent paths are kept.

`a.commit` keeps its eight groups and 37 paths; the curated lookup group, the
commands group, the command-test group and the validation group name the
round 2 repairs.

### Reviewer focus for step 13 changelog-management (round 3)

Check the exact plan step, staged implementation, test evidence, repaired path inventory, and a.commit accuracy.

<!-- review-entry-id: request-step-13-round-3 -->

## Round 3 by reviewer - Step 13

- Recorded: 2026-12-11T16:35:39+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 13
- Outcome: answer

### Assessed index identity for step 13 changelog-management (exchange 1) (round 3)

Baseline index tree: dbbe82e1cb972f499c83f7ee95eeb97d635c50b0

Assessed index tree: 5eaec078199caedeeeea8bb30a1d96a5cf56f716

### Implementation check for step 13 changelog-management (exchange 1) (round 3)

Result:

Yes. Step 13 has been fully implemented. The staged command surface, aliases, acceptance suite and reference pages meet the step. The reviewer verified that the two round 2 lookup findings are closed and that the six round 1 repairs are present.

Validation plan effects:

Added the round 3 regression and affected-test evidence under the Step 13 assessment. The overall status and umbrella remained writer-owned. The umbrella digest matched before and after.

### Pre-repair mandatory checks and coverage for step 13 changelog-management (exchange 1) (round 3)

The writer reports 9,969 tests passing, 100% coverage of tools and passing speed and native gates. The independent reviewer ran ghog affected --no-cov with the bound whole-suite scope. The fresh log reported exit 0, fail=0 and warn=0. The CLI regression checks the malformed byte diagnostic, status 2 and empty stdout. The domain tests cover malformed bytes outside the selected section and exactly one parse per present candidate on a miss.

### Resolved validation set and sources for step 13 changelog-management (exchange 1) (round 3)

`ghog day --full=speed --whole-suite`, project source. The scope resolver selected the whole suite and the built-in project validation command supplied the speed level.

### Resolver drift and direction for step 13 changelog-management (exchange 1) (round 3)

The current command, scope and source match the request.

### Repository state around validation for step 13 changelog-management (exchange 1) (round 3)

The received index matched dbbe82e1cb972f499c83f7ee95eeb97d635c50b0. Validation changed only the ignored a.ghog.log. The ordered comparison found zero tracked and zero untracked side effects. The subsequent validation-plan patch passed attribution and the cached apply check. The assessed index is 5eaec078199caedeeeea8bb30a1d96a5cf56f716.

### Repair inventory for step 13 changelog-management (exchange 1) (round 3)

Repairs made:

- Polishing only. Added the independently verified round 3 evidence to the Step 13 validation assessment.

Paths staged:

- docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md

### Commit plan assessment for step 13 changelog-management (exchange 1) (round 3)

The independent commit-plan checker returned valid, ready=true, 37 staged paths and zero diagnostics. The eight group subjects and their membership match the staged work, and the dependency order is appropriate.

- `feat(release): show selector and config notices` (2 paths)
- `feat(release): print curated lookups unchanged` (4 paths)
- `feat(release): ship changelog and fixes commands` (10 paths)
- `test(release): run the changelog commands in tests` (6 paths)
- `test(release): run the changelog acceptance rows` (7 paths)
- `feat(release): add the uc and uvf aliases` (1 paths)
- `docs(wiki): document changelog management` (5 paths)
- `docs(changelog-management): record step 13 validation` (2 paths)

### Findings and boundaries for step 13 changelog-management (exchange 1) (round 3)

Unresolved findings: None.

Boundary-crossing work: None.

### Writer instructions for step 13 changelog-management (exchange 1) (round 3)

Return the advisory recommendation to the human commit decision.

### Decision rationale for step 13 changelog-management (exchange 1) (round 3)

The exact identity and baseline match. Step 13 is complete, the validation and coverage evidence passes, the reviewer patch is attributable, all findings are resolved, and the commit plan is accurate. The reviewer recommends commit-ready. The human owns the commit decision.

### Final reviewer decision for step 13 changelog-management (exchange 1) (round 3)

Decision: commit-ready (advisory). The evidence floor is complete, but this recommendation does not authorize a commit; authority remains at the durable human gate.

<!-- review-entry-id: answer-step-13-round-3 -->

## Round 3 by human - Step 13 - human-confirmation

- Recorded: 2026-12-11T20:44:22+01:00
- Exchange: code/code/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Implementation step: 13
- Outcome: human-confirmation

Human choice: Commit
Outcome: continue-owning-workflow

<!-- review-entry-id: human-confirmation-round-3 -->
