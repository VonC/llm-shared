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
