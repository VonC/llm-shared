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
