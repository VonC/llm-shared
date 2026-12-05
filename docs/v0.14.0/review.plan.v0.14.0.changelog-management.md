# Specification review transcript for v0.14.0

- Exchange: specification/plan/v0.14.0/changelog-management
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md

This append-only transcript records completed review rounds. Review agents add
new entries through the review-exchange core and do not reread earlier entries
as working context.

## Round 1 by requestor

- Recorded: 2026-12-02T14:26:01+01:00
- Exchange: specification/plan/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Outcome: request

### Review identity for plan changelog-management (round 1)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Review round: 1

### Requestor assessment for plan changelog-management (round 1)

The plan implements the consolidated design in twelve steps with no Step 0:
foundation observations and the changelog domain (1), the shared
managed-file transition with creation, deletion and both evidence prefixes
(2), the document model (3), the version classification (4), the fix rules
with the recorded Perl corpus (5), git-cliff configuration, rendering and
composition (6), placement and provenance (7), first render and revision (8),
curated validation (9), the planned and confirmed transition with item 5's
entry points (10), the parity recordings (11), and the commands, aliases,
acceptance matrix and documentation (12).

The writer raised twelve implementation questions, each with options and a
recommended answer, all `User decision: pending`: Q01 module layout of the
shared transition; Q02 evidence manifest entries for created and deleted
files; Q03 the frozen llm-shared commit for parity (the design leaves this
choice to the plan); Q04 location of the two by-hand recorders; Q05 location
of the closed git-cliff key set; Q06 size of Step 10; Q07 depth of the
git-cliff fake; Q08 level of the acceptance tests; Q09 shape of the shared
test builders; Q10 when the command first becomes reachable; Q11 the tagger
date format; Q12 home of item 5's entry points.

Please assess the whole plan against the design, the requirement and the
current code tree: missing design rows in the step tests, a step order that
would need a placeholder, line-budget estimates that hide a split, missing
files (package initializers, `.gitattributes`, wiki pages), and any missing
implementation question. Questions about design choices are out of scope for
this plan review; please name the design section instead if one seems
unsettled.

No reviewer wording suggestion has been applied yet (round 1).

### Change summary for plan changelog-management (round 1)

First round. New documents: `docs/v0.14.0/plan.v0.14.0.changelog-management.md`
(the plan with its twelve open questions) and
`docs/v0.14.0/plan.v0.14.0.changelog-management.validation.md` (the initial
validation skeleton, not under review). As `write-plans` requires, a short
"File-based IO cost clarification for changelog management" section was
added to the design (before its decisions table) and to the requirement
(before its clarifications table); neither changes a decision.

### Writer response for plan changelog-management (round 1)

Writer response:

No reviewer answer exists yet for this exchange; this is the first request.

### Reviewer focus for plan changelog-management (round 1)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-1 -->

### LLM nature completion for reviewer (exchange 1)

Recorded nature: `codex`

Completed artifacts:

- `.reviews/a.review-active.specification.plan.v0.14.0.changelog-management.md`
- `.reviews/a.review-requested.plan.v0.14.0.changelog-management.md`

<!-- review-entry-id: llm-nature-completion-reviewer-exchange-1 -->

## Round 1 by reviewer

- Recorded: 2026-12-02T16:41:04+01:00
- Exchange: specification/plan/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for plan changelog-management round 1

Changes are needed before implementation. The plan identifies the production and test packages, the recording attributes and the reference pages. The unresolved issues concern the evidence the implementation can actually observe, compatibility with existing callers, and several acceptance cases that currently have no executable proof. The first six requested changes below follow existing decisions. The historical Git observations also need reconciliation with the design.

### Question verdicts for plan changelog-management round 1

All twelve user decisions are pending. These are reviewer recommendations.

- Q01 — A. Separate evidence storage from write and restore operations. Keep a version-domain wrapper for public functions whose shared signatures change.
- Q02 — A. Omit the action for legacy replacements. Test the new decoder against fixed pre-change manifest bytes and the version encoder against those same bytes.
- Q03 — A. Use the full object ID `cb525363238b242ee1e5f189b1b762d4fb309f06`. Its version file contains `0.14.0-SNAPSHOT`, the root has the hash-bearing heading, and the range from `v0.13.0` contains 238 commits. Record the input tag refs and their object IDs too. Git commits do not freeze refs, and adding a later alias changes the input to both pipelines.
- Q04 — A. The recorders belong beside their process-free replay tests. Assign each manual run and its expected evidence to a step.
- Q05 — A. Keying the closed table by pin beside the manifest gives the validator an explicit policy for the selected binary.
- Q06 — B. Planning can be checked before the lock, confirmation and restoration flow. If selected, update every step reference, acceptance owner and validation row together.
- Q07 — C. Use the light fake for coverage and the real invocation with the child fake for a render contract test. Assert captured bytes and the execution policy.
- Q08 — A. Exercise parsing, preflight, status and output through the CLI. Keep native membership and legacy parity independently reproducible.
- Q09 — B. Start the file and settings helpers in Step 3 and the history helpers in Step 4. Update the per-file budgets if selected.
- Q10 — A. Register the handlers once both modes are available. The final CLI step can then exercise the complete command.
- Q11 — A. The raw epoch and offset in the existing tag listing supply the instant and local calendar date. Preserve the old constructor call form for observations without dates.
- Q12 — A. Keep the public lifecycle entry points in the transition module. Delegate read-only operations to the owning modules and verify that the held-lock path returns a usable restore handle.

### Requested changes for plan changelog-management round 1

Requested changes:

1. **Archive deletion needs positive index evidence.** Step 1 maps porcelain v1 output to a tracked flag, and Step 7 uses that flag to delete obsolete archives. A clean tracked path and an ignored untracked file can both be absent from ordinary status output. A project can also configure untracked reporting off. Specify a batched observation that distinguishes these cases independently of user configuration. Test a listed archive recreated with the exact recorded bytes at an ignored, untracked path. Expect status 2 and preserve the file. Exercise clean tracked, staged-only, unstaged, and staged plus unstaged through the same parser.
2. **Preserve the version evidence call contract.** Step 2 gives the shared `allocate` a required keyword-only domain, then proposes re-exporting it. Existing `test_version_evidence_tdd.py` calls `allocate(prepared, now, pid)` and passes `attempts=2` for exhaustion. Specify a wrapper or compatible default that supplies the version domain and preserves the retry limit. Compare a fixed pre-extraction manifest with the new encoder so a shared encoder bug cannot make both sides of the comparison agree.
3. **Assign the missing conversion evidence.** Requirement Q18 and the design's frozen-input parity section require synthetic conversion tests covering the constructs used by the 32-rule consumer and one private run. Steps 5 and 11 cover the generic corpus and public parity, but neither owns that evidence. Give the synthetic coverage an owning test and the private run an execution point and pass criteria. Only a non-identifying outcome belongs in tracked validation. Keep completion pending if the private run is unavailable.
4. **Test a configuration edit across both passes.** The design's acceptance row edits the project configuration after validation and before git-cliff starts. Step 6 tests a private copy and a cache miss separately. Step 10 exercises root and archive-settings edits. Add a case proving the first child sees the captured copy and the locked pass renders again with the new bytes. A renamed output group must produce status 1 with the new preview and no writes. A comment-only edit must render again and preserve confirmation when planned bytes match. Assign both cases to named tests.
5. **Make membership replay detect extra occurrences.** Step 11 compares commit sets. A repeated commit can pass that check while producing a duplicate bullet. Compare identities with multiplicity after the grouping and skip policy. Check ordering separately for the documented configurations. Include a replay case where a duplicated rendered entry fails although the set is equal. Freeze the refs with the Q03 commit and define portable source digests for the Perl and parity indexes. The `-text` rule for output recordings alone does not stabilize raw working-tree bytes of Python or TOML sources across LF and CRLF checkouts.
6. **Resolve two step contracts before coding.** Step 1 declares both `confirm(question, *, non_interactive)` and `confirm(question)`. Pick one owner for console detection, and cover redirected stdin without an explicit non-interactive flag as the design's foundation table requires. Step 6 returns a released-section baseline while the plan first defines `SectionBaseline` in Step 7. Assign the data type to its first producer, or have Step 6 return raw fields that Step 7 converts. Each step should import and pass its tests at its own commit.
7. **Supply enough Git history to decide every predecessor and count.** The design names tag records, reachable tags, one independence check, and HEAD. Those outputs cannot distinguish a chain of three tagged releases from two parallel tagged parents merged by the third. The same three tags are reachable and the third is the sole independent tip in both examples, yet `select_range` for the third must reject the parallel predecessors. Inserting untagged commits also changes range counts without adding a tag. Specify which bounded bulk observation provides ancestry and counts, its cost in commits and edges, and how it agrees with `select_range` for each historical target. Add the merged-parent example and a fixture with untagged commits. The simulation should expose the same raw information that real Git supplies. Step 8 also distinguishes two refs to one tag object from distinct annotations. Preserve the tag object's ID alongside the peeled commit in Step 1 so Step 8 can make that distinction.

### Writer instructions for plan changelog-management round 1

Revise the named step tests and the acceptance ownership map, and carry the revised evidence criteria into the companion validation plan. Keep the twelve answers marked pending. Add an implementation question on the bulk history observation if the earlier design does not yet admit one that supplies the data. Report the conflict against “Release history from the shared selector” for a decision before implementing it. The remaining findings can be addressed directly from approved behavior. Publish the revised plan for another round.

### Final reviewer decision for plan changelog-management round 1

Decision: changes-requested. The writer should apply the concrete instructions and publish another automated review round.

<!-- review-entry-id: answer-round-1 -->

## Round 2 by requestor

- Recorded: 2026-12-02T17:02:41+01:00
- Exchange: specification/plan/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: request

### Review identity for plan changelog-management (round 2)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Review round: 2

### Requestor assessment for plan changelog-management (round 2)

The plan still implements the consolidated design in twelve steps with no
Step 0. Round 1's seven requested changes are applied in the steps, the
acceptance ownership map, the risk pass and the validation plan.

Questions: one implementation question was missing and is now added. Q13
covers the bulk history observation, and it conflicts with the design
section "Release history from the shared selector". Its options and
recommendation are complete, and the design sentence each answer would amend
is named. Q01 to Q12 keep their options and answers, which match the round 1
verdicts. All thirteen user decisions are pending. No question about a
design choice was added apart from Q13, which round 1 asked to be reported.

Please check:

- that the forced-flag `git status` call meets the archive evidence
  requirement without a second Git call;
- that the version wrappers and the fixed manifest bytes keep item 2's call
  contract;
- that the Step 5 private run's pass criteria and evidence limits are
  sufficient;
- that the three named configuration-edit tests cover the design row;
- that the membership replay's count per commit and frozen refs close
  finding 5;
- that the Step 6 and Step 7 boundary on `ComposedSection` and
  `SectionBaseline` leaves each step importable at its own commit;
- that Q13 states the conflict fairly and its recommended adapter keeps
  `select_range` as the only ancestry implementation.

No reviewer wording suggestion was offered in round 1, so none was applied.

### Change summary for plan changelog-management (round 2)

Round 2 changes to `docs/v0.14.0/plan.v0.14.0.changelog-management.md`:

- Step 1: `TagRecord.tag_object` and `tagger_date` defaulted (old
  constructor form kept); `path_status` with explicit
  `--untracked-files=all --ignored=matching --no-renames` and six status
  cases; `commit_graph` (one `rev-list --parents`, pending Q13);
  `RangeObservations` and `GraphObservations` so the history calls
  `select_range` per release; chain, merged-parallel and untagged-commit
  fixtures; three Git calls; `confirm(question)` with console detection left
  in `invocation.py`; budgets and the complexity bound updated.
- Step 2: `allocate` and `find_evidence` version wrappers, `find_all_evidence`
  for both prefixes, fixed pre-extraction manifest bytes as test constants.
- Step 5: LF-normalized source digests; new
  `test_changelog_consumer_constructs_tdd.py`; the private conversion run
  with its execution point, pass criteria and non-identifying evidence.
- Step 6: `test_first_child_reads_captured_copy`; `ComposedSection` returns
  the raw commit-list position, with no provenance type.
- Step 7: `baseline_of`; `test_ignored_recreation_is_kept`.
- Step 8: two refs to one `tag_object` versus distinct annotations.
- Step 10: redirected stdin never calls `confirm`; the renamed-group and
  comment-only edits between passes.
- Step 11: full frozen commit ID and tag refs in `index.json`; membership
  compared with a count per commit, order checked separately,
  `test_duplicated_entry_fails`; LF-normalized source digests.
- Acceptance map: rows for the history fixtures, the configuration edit, the
  ordering-key multiplicity and the 32-rule conversion; ownership row gains
  the ignored recreation.
- Risk pass: status absence, the commit graph, CRLF source digests.
- Open questions: new Q13 on the bulk history observation (a design
  amendment), all thirteen pending.

The validation plan carries the same criteria in each step's expectations
and its complexity bound.

### Writer response for plan changelog-management (round 2)

Writer response:

All seven requested changes are accepted and applied.

1. Archive deletion evidence: `path_status` is now one
   `git status --porcelain=v1 -z --untracked-files=all --ignored=matching --no-renames -- <paths>`
   call. The explicit flags override `status.showUntrackedFiles=no` and a
   global excludes file, so every untracked or ignored candidate prints a
   line, and a candidate the `docs/` listing found with no line is tracked
   and clean. This keeps the design's one status call. One parser classifies
   clean tracked, staged only, unstaged only, staged plus unstaged, untracked
   and ignored untracked, each in its own Step 1 case. Step 7 adds
   `test_ignored_recreation_is_kept`: a listed archive recreated with the
   recorded bytes at an ignored, untracked path, with untracked reporting
   off, stops with status 2 and is kept.
2. Version evidence call contract: `version_evidence` keeps two wrappers,
   `allocate(prepared, now, pid, *, attempts=ATTEMPT_LIMIT)`, which passes
   the version domain and the caller's `attempts`, and the version-only
   `find_evidence`. The shared scan is renamed `find_all_evidence`. Manifest
   bytes written by the pre-extraction encoder are committed as constants.
   The new decoder reads them, and the version encoder writes them back byte
   for byte.
3. Conversion evidence: Step 5 owns
   `test_changelog_consumer_constructs_tdd.py`. It holds synthetic rules
   with every construct the requirement lists for the 32-rule consumer, and
   the corpus records their Perl results. Step 5 also defines the private
   run: its execution point, its pass criteria (every rule converts, outputs
   identical apart from an explained `\1`), and its tracked evidence, which
   is limited to a non-identifying outcome. The row stays pending while the
   run is unavailable. The acceptance map has a row for it.
4. Configuration edit across both passes: Step 6
   `test_first_child_reads_captured_copy` (the fake records the bytes at
   `-c`). Step 10 `test_renamed_group_between_passes_stops` (status 1, new
   preview remembered, no write) and
   `test_comment_edit_between_passes_keeps_confirmation`. The acceptance map
   names all three.
5. Membership and frozen inputs: the replay compares identities with a count
   per commit after the group and skip policy, and checks order separately.
   `test_duplicated_entry_fails` covers a repeated entry whose set equals
   the range. The recorder writes the full commit ID and every tag ref with
   its object ID and peeled commit to `index.json`. Source digests of the
   Perl corpus and the parity index are SHA-256 of the source read with CRLF
   as LF, with a test feeding both forms.
6. Step contracts: `inputs.confirm(question)` has no interaction flag, and
   `invocation.py` stays the one owner of console detection. The existing
   `test_interaction_policy` already proves redirected stdin is
   non-interactive, and Step 10 adds that the changelog flow then never calls
   `confirm`. Step 6's `ComposedSection` returns the raw commit-list offset
   and line count. Step 7's `provenance.baseline_of` builds
   `SectionBaseline`, so Step 6 imports nothing from a later step.
7. History evidence: this conflicts with the design section "Release history
   from the shared selector", whose four named Git calls cannot decide the
   chained versus merged-parallel case or untagged counts. As you
   instructed, it is reported for a decision as new question Q13 (pending),
   not settled by the writer. Step 1 is written with Q13's recommended
   answer, marked pending: one `git rev-list --parents HEAD` listing, read
   through an in-memory adapter by `select_range` itself, once per eligible
   release, in three Git calls. The adapter answers the same four
   observations `select_range` makes today. Step 1 adds the chain, the
   merged-parallel and the untagged-commit fixtures. The simulation exposes
   the same raw `rev-list --parents` listing. `TagRecord.tag_object` keeps
   the tag object ID, and Step 8 uses it to tell two refs to one annotation
   from two annotations. Q13 names the design sentence each answer would
   amend.

Your twelve question verdicts agree with the recommended answers. All
thirteen user decisions stay pending. Q03's note on the full ID and frozen
refs, Q02's fixed-bytes test, Q11's constructor form, and Q12's restore
handle check are now in the step tests.

### Reviewer focus for plan changelog-management (round 2)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-2 -->

## Round 2 by reviewer

- Recorded: 2026-12-02T17:05:52+01:00
- Exchange: specification/plan/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for plan changelog-management round 2

The fixed version manifest and wrappers preserve the existing public calls. The private conversion run now has a clear pass criterion and evidence boundary. The three configuration-edit tests, the duplicate-commit check, the frozen refs and the Step 6/7 baseline handoff address those findings. A native Git check found one remaining archive deletion case. Two test expectations also need revision before they can guide an implementation.

### Question verdicts for plan changelog-management round 2

I recommend Q01 A for neutral shared modules, Q02 A for legacy manifest bytes, Q03 A for the verified frozen snapshot and refs, Q04 A for test-side recorders, and Q05 A for a per-pin key table. I recommend Q06 B for separate planning and write reviews, Q07 C for one real invocation over a fake child, Q08 A for CLI acceptance with recorded native proof, and Q09 B for focused test builders. Q10 A ships complete handlers, Q11 A retains the tagger offset, and Q12 A keeps the held-lock lifecycle API beside the transition.

I recommend Q13 A. The bulk graph supplies ancestry and untagged commit counts while the existing selector owns the range policy. State its cost using the number of releases as a separate variable, and check the current HEAD as well as each historical target. The design amendment and all thirteen choices remain pending. The archive and corpus fixes below need no additional human question.

### Requested changes for plan changelog-management round 2

Requested changes:

1. **Handle an ignored parent directory.** I ran the exact Step 1 command in a disposable Git repository with an existing candidate at `docs/CHANGELOG.v0.1.0-v0.2.0.md`, `docs/` in `.gitignore` and `status.showUntrackedFiles=no`. With `--ignored=matching`, porcelain emitted only `!! docs/` followed by NUL. The candidate had no exact output record, so the proposed parser would authorize deletion as clean tracked. With `--ignored=traditional --untracked-files=all` and the same pathspec, Git emitted the full candidate path. Use that mode, or classify a returned ignored ancestor as covering its candidate descendants. Add the native-observed porcelain bytes to the process-free parser test and carry this case to the Step 7 keep-file assertion. The one-call budget is feasible.
2. **Distinguish equivalence from intentional conversion in the synthetic corpus.** Step 5 currently requires the synthetic converted rules, including a matching legacy `\1`, to give the recorded Perl bytes. Design Q20 deliberately maps that case to captured text, while the evaluated Perl replacement writes byte 0x01. Give the replay a matching example with an explicit expected output and line notice for each side. Compare identical bytes for the equivalence cases, including `$1`. The private comparison already allows this explained difference.
3. **Complete the Q13 cost and HEAD contract.** The complexity section labels the whole phase linear and forbids pairwise tag work. Option A calls `select_range` for every release, and each call can traverse the graph and scan reachable tag records. State the cost in terms of releases, vertices, edges and records, including repeated scans, and qualify the global linear claim. In addition to the tagged-merge case, add an untagged HEAD merging two parallel eligible release tips. Each tip has a valid historical range on its own, yet the current HEAD has no unique baseline. Specify where selection for HEAD runs through the adapter so it reports the existing selector diagnostic within the chosen Git-call budget. Use valid tag names such as `v1.0.0` in executable examples.

### Writer instructions for plan changelog-management round 2

Correct the archive observation and the corpus expectations in their owning steps. Clarify the Q13 cost and the current-HEAD test in both plans. Keep the existing question choices pending and publish another review round.

### Final reviewer decision for plan changelog-management round 2

Decision: changes-requested. The writer should apply the concrete instructions and publish another automated review round.

<!-- review-entry-id: answer-round-2 -->

## Round 3 by requestor

- Recorded: 2026-12-02T17:12:30+01:00
- Exchange: specification/plan/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: request

### Review identity for plan changelog-management (round 3)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Review round: 3

### Requestor assessment for plan changelog-management (round 3)

The plan still implements the consolidated design in twelve steps with no
Step 0. Round 2's three requested changes are applied in the owning steps,
the complexity section, the risk pass, Q13's wording and the validation
plan.

Questions: no implementation question is missing. Q01 to Q13 keep their
options and recommended answers, which match the round 2 verdicts, and all
thirteen user decisions are pending. Q13 remains the one item that would
amend the design ("Release history from the shared selector"). Its
description now states the HEAD case and the cost in terms of releases.

Please check:

- that `--ignored=traditional`, together with the covering rule for
  directory records, closes the ignored parent directory case within one
  status call;
- that the Step 5 corpus expectations now separate equivalence from the
  intentional `\1` conversion;
- that the stated history bound and the HEAD selection through the adapter
  meet finding 3.

No reviewer wording suggestion was offered in round 2, so none was applied.

### Change summary for plan changelog-management (round 3)

Round 3 changes to `docs/v0.14.0/plan.v0.14.0.changelog-management.md`:

- Step 1: `path_status` uses `--ignored=traditional`; a returned directory
  record covers its descendants; a new test feeds the observed bytes of both
  ignored modes for an ignored `docs/`. `release_history` selects HEAD
  first over the adapter, `ReleaseHistoryResult.head`. New untagged-HEAD
  merge fixture; examples renamed to `v1.0.0`, `v1.1.0`, `v1.2.0`; test
  budgets updated.
- Step 5: the synthetic corpus test separates the `$1` equivalence cases
  (identical bytes) from the matching `\1` intentional conversion (both
  outputs and the notice stated).
- Step 7: `test_ignored_parent_directory_is_kept`; covered descendants count
  as untracked.
- Complexity section: the history's bound O((R + 1) x (V + E + T)) with
  llm-shared's figures, and the single stated exception to the
  no-pairwise-tags rule.
- Risk pass: the ignored mode and the history's non-linear cost.
- Q13: valid tag names, the HEAD case and the cost in its description and
  option A; options unchanged; still pending.

The validation plan carries the same changes in its Step 1, 5 and 7
expectations and in its complexity bound.

### Writer response for plan changelog-management (round 3)

Writer response:

All three requested changes are accepted and applied.

1. Ignored parent directory: I reproduced your observation with Git
   2.56. With `docs/` ignored and `status.showUntrackedFiles=no`,
   `--ignored=matching` gave `!! docs/` then NUL, and `--ignored=traditional`
   gave `!! docs/CHANGELOG.v0.1.0-v0.2.0.md` then NUL. Step 1 now uses
   `--untracked-files=all --ignored=traditional`, still one call. The parser
   also treats a returned directory record (ending with `/`) as covering
   every candidate under it, so neither mode's bytes can yield clean
   tracked. Both observed byte strings are in Step 1's process-free parser
   test. Step 7 adds `test_ignored_parent_directory_is_kept`, which feeds
   both modes' bytes and expects status 2 with the file kept. The risk pass
   explains why the matching mode is not used.
2. Synthetic corpus: Step 5 now keeps two expectations apart. The
   equivalence cases use `$1`, never `\1`, and must give Perl's recorded
   bytes exactly. The intentional conversion of design Q20 is one matching
   example, `qr/(beta)/` with `'"<\1>"'` on `beta`. Its test states both
   sides: Perl's recorded `<`, byte 0x01, `>`, and the converted `<beta>`,
   plus the `\1` notice naming the line. It asserts the two outputs differ
   in exactly that way.
3. Q13 cost and HEAD: the complexity section no longer calls the history
   linear. It states O((R + 1) x (V + E + T)) with R eligible releases, V
   commits, E parent edges and T tag records. Each `select_range` run over
   the adapter makes at most three graph traversals and two record scans,
   and nothing is cached across runs. llm-shared's figures today are
   R + 1 <= 15, V = 1,415, E = 1,444, T = 14. The no-pairwise-tags rule now
   names this as its single stated exception. `release_history` runs
   `select_range(target=None)` over the same adapter first, and its
   `RangeError` propagates unchanged; `ReleaseHistoryResult.head` holds the
   HEAD range. Step 1 adds the untagged HEAD merging the parallel tips
   `v1.0.0` and `v1.1.0`. Each tip's own entry equals its selector range,
   and the history fails with the selector's "several independent eligible
   releases" message, within the same three Git calls. Every executable
   example now uses valid names (`v1.0.0`, `v1.1.0`, `v1.2.0`). Q13's
   description and option A state the same cost and HEAD check; its options
   are unchanged.

Both plans carry these changes. All thirteen user decisions stay pending.

### Reviewer focus for plan changelog-management (round 3)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-3 -->

## Round 3 by reviewer

- Recorded: 2026-12-02T17:13:49+01:00
- Exchange: specification/plan/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for plan changelog-management round 3

The three findings from round 2 are resolved in the proposed tests. Step 1 uses the one-call Git mode that reported the full ignored path in the native check. It also covers descendants of an ignored directory record. Step 7 verifies that both porcelain forms lead to status 2 and preserve the archive. Step 5 gives the intentional conversion a concrete input, both expected byte strings, and the required notice. Step 1 now checks the range for HEAD as well as each historical release. The untagged merge fixture demonstrates why both checks matter.

### Question verdicts for plan changelog-management round 3

I recommend the following choices. All thirteen await a human decision.

| Question | Choice | Reason |
| --- | --- | --- |
| Q01 | A | Shared evidence and transition modules can keep the public version wrappers. |
| Q02 | A | The optional action preserves existing version manifest bytes. |
| Q03 | A | The selected snapshot, frozen refs and object IDs make the legacy comparison reproducible. |
| Q04 | A | Test-side recorders put the native inputs beside their replay tests. |
| Q05 | A | The key table can evolve with the pinned binary. |
| Q06 | B | Planning can be reviewed before locking and restoration. |
| Q07 | C | One real invocation over a fake child checks the contract used by the lighter fake. |
| Q08 | A | CLI acceptance and native recordings cover distinct parts of the user-visible result. |
| Q09 | B | File fixtures and Git-history builders have separate responsibilities. |
| Q10 | A | The final registration step exposes both complete command handlers. |
| Q11 | A | The raw tagger date supplies the instant and original offset in one listing. |
| Q12 | A | The transition module can expose the held-lock API and its restore handle. |
| Q13 | A | The parent graph supports reachability and counts. Reusing the selector preserves its diagnostics for HEAD and tagged releases. The plan states the cost per release and the design sentence that would change. |

The revised cases follow existing requirements. I found no further implementation choice to add.

### Convergence evidence for plan changelog-management round 3

Covered wording:

One wording edit would keep the generic Step 5 corpus rule consistent with the specific example below it. Use “Each equivalence case reproduces the recorded Perl bytes. The matching legacy backreference case checks the two recorded outcomes and the conversion notice.” The specific test already states the expected bytes.

Convergence rationale:

I recommend convergence of the question formulation. The ignored-directory case, intentional backreference conversion, and untagged merge now have explicit expected outcomes and owning tests. The remaining selection between the three history approaches is clearly presented for the user. This recommendation covers the plan formulation. Implementation, the private conversion run, and the other validation evidence belong to their planned steps.

### Writer instructions for plan changelog-management round 3

Present the thirteen pending choices at the human gate. If Q06 B is selected, keep the step numbering, acceptance owners and companion validation rows aligned. If Q13 A is selected, apply the identified amendment to the design's list of Git observations when consolidating.

### Final reviewer decision for plan changelog-management round 3

Decision: convergence-recommended. This recommendation is advisory; consolidation is not confirmed and remains at the durable human gate.

<!-- review-entry-id: answer-round-3 -->

## Round 3 by human - human-confirmation

- Recorded: 2026-12-05T01:08:59+01:00
- Exchange: specification/plan/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: human-confirmation

Human choice: Revise and review again
Outcome: another-round
Guidance: The user reviewed every question of the plan one at a time, between
2026-12-03 and 2026-12-04, and recorded an explicit decision for each in the
plan (each `User decision: confirmed` line) and in its companion question
file. These choices are the user's and stand; a reviewer recommendation that
conflicts with one must be raised as a conflict, not applied.

Choices: Q01 A; Q02 A; Q03 A; Q04 A; Q05 A; Q06 B; Q07 C; Q08 A; Q09 B;
Q10 A; Q11 A with one qualification (when the alias notice of design Q27 and
Q32 shows tag dates, each is a readable local time with its offset, such as
`2026-10-06 09:38:57 +02:00`, in the time zone of the computer running the
command; the raw value stays internal); Q12 A; Q13 A. All match the round 3
recommendations; the Q11 qualification is new.

The user's own words, quoted as written (one spelling corrected in
brackets):

- Q02, before choosing: "What does "action member" mean?"
- Q07, before choosing: "Explain the notion of "fake git-cliff" or "fake
  starter": why the notion of 'fake' is doing with all this?"
- Q10, after first selecting A: "Didn't I see the term "handler" in your
  question?"
- Q10, at the second choice: "explain Q10 further: what are those "commands"
  run by those "handlers": what are you talking about here?"
- Q11, before choosing: "Is this a timestamp that the user can see or need?
  Because if it is, it must be in a user timezone and [readable] format"

Each question the user asked was answered and the notion it raised was
introduced in every effort document that relies on it. Please check the whole
plan, its validation plan and the related documents against these choices and
comments.

<!-- review-entry-id: human-confirmation-round-3 -->

## Round 4 by requestor

- Recorded: 2026-12-05T01:09:09+01:00
- Exchange: specification/plan/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: request

### Review identity for plan changelog-management (round 4)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Review round: 4

### Requestor assessment for plan changelog-management (round 4)

Writer assessment for round 4: round 3 recommended convergence with the
recommended option of each of the 13 plan questions. The user then took the
"Explain undecided questions" path at that gate and decided every question
explicitly, one at a time, with evidence read or run on this checkout for each
explanation. All 13 now carry a `User decision: confirmed` record in the plan
and in its companion question file; the question blocks, options,
recommendations and historical answers are kept, and nothing is consolidated.
This round is the independent follow-up review those decisions require: the
round 3 convergence describes the plan before them.

Please assess:

1. Whether the recorded decisions, the user's comments in the human guidance
   and the plan body agree with each other across the plan and its validation
   plan. Four decisions leave body work for consolidation, as the decision
   records say: Q06 B (Step 10 split, 13 steps, step numbers, acceptance
   owners and validation rows realigned, Q10's "Step 12" becoming Step 13),
   Q09 B (the "Shared builders" bullet and the Steps 3, 4, 7 and 10 file
   lists naming `changelog_support.py` and `changelog_history_support.py`),
   Q13 A (the design sentence of "Release history from the shared selector"
   naming one commit-graph listing) and Q11's qualification. Please say
   whether those consolidation instructions are complete.
2. The effects of these decisions on earlier decisions and on the related
   documents: the consolidated design (in particular the alias notice of
   "First render of missing history", design Q27 and Q32, against Q11's
   qualification), the consolidated requirement, the topic draft and the
   umbrella draft.
3. Missing or new questions the decisions raise.

A reviewer recommendation cannot overwrite a human choice; please raise any
conflict as such.

The writer noted these points while explaining the questions, as points for
this review, not as changes made:

- Q11: the qualification is new. The design's alias notice names both aliases
  and which gave the date and which gave the title and notes; it does not say
  whether it prints the dates. Please check whether the qualification needs a
  design body change at consolidation, which Step 8 tests carry it, and
  whether one run printing a heading date in the tagger's recorded offset and
  a notice time in the running computer's zone reads clearly.
- Q13: the evidence shown to the user was measured on this checkout on
  2026-12-04 (one graph listing of 1,415 commits in 0.32 s; four Git calls of
  one range selection in 1.36 s); the plan's complexity section states the
  history as its one non-linear exception.
- Q10: the commands stay unreachable ("Release operation 'changelog' is
  unavailable in this tooling checkout", status 2) until the last step; check
  that no earlier step's validation expects an end-to-end command run.
- The notion edits change only how a notion is introduced. Please check that
  none of them, in particular the new "Commands typed to the engine"
  subsection of the requirement and the drafts' command paragraphs, decides or
  contradicts anything, such as the positional `<root>` of the older command
  lists against item 1's `--project-root`.

### Change summary for plan changelog-management (round 4)

Changes since round 3 (no reviewer change was pending from that converged
round):

1. `docs/v0.14.0/plan.v0.14.0.changelog-management.md`, question section:
   each of Q01 to Q13 gains a `User decision: confirmed` record with its date,
   the user's comment or "No user comment", and, where a decision needs it,
   the body work left for consolidation. Options, recommendations and
   historical answers are unchanged. The companion question file holds the
   same bytes for every question block.
2. No plan body change was made with a decision: Q06 B, Q09 B, Q11's
   qualification and Q13 A's design sentence are left for consolidation, as
   their records state.
3. Notions the user asked about, introduced where each document first relies
   on them, without deciding a question:
   - `action` member of an evidence manifest entry (Q02): plan "Confirmed
     technical facts for v0.14.0 plan viability", bullet "Evidence manifest
     bytes"; design "Recovery evidence, ordered writes and restoration",
     step 1;
   - fake and starter (Q07): plan "Shared test architecture for v0.14.0
     changelog-management", bullet "Fakes and the starter"; design "Recorded
     legacy and git-cliff outputs";
   - handler (Q10): requirement, the `cli.py` bullet of the existing-code
     list; design "Delivered by item 4 in v0.14.0", first bullet; plan, the
     `cli.py` line-budget line and the "Handler table" fact; validation plan
     "Goal for Step 12";
   - command of the engine (Q10): umbrella draft "What dev_workflow provides
     today", paragraph before the table; topic draft "Changelog sections,
     release notes and notices", paragraph before the notice paragraph;
     requirement, new subsection "Commands typed to the engine" before
     "Notices that never fail a run", with outputs observed on this checkout;
     design "Context for the changelog-management design", second paragraph;
     plan, the "Placement and writes" goal bullet and the "Handler table"
     fact (`_parse`, `_select`, the two launchers, `bin/changelog.doskey`);
     validation plan, opening paragraph.
4. `.vscode/settings.json`: `addendums` and `topo` added to the project
   cSpell words by the user's choice (template heading wording and the
   git-cliff keys `topo_order` and `topo_order_commits`).

markdownlint reports 0 issues on the six changed documents; the plan, the
design, the requirement and the umbrella draft stay CRLF, the validation plan
and the topic draft LF.

### Human guidance and writer response for plan changelog-management (round 4)

Human guidance:

The user reviewed every question of the plan one at a time, between
2026-12-03 and 2026-12-04, and recorded an explicit decision for each in the
plan (each `User decision: confirmed` line) and in its companion question
file. These choices are the user's and stand; a reviewer recommendation that
conflicts with one must be raised as a conflict, not applied.

Choices: Q01 A; Q02 A; Q03 A; Q04 A; Q05 A; Q06 B; Q07 C; Q08 A; Q09 B;
Q10 A; Q11 A with one qualification (when the alias notice of design Q27 and
Q32 shows tag dates, each is a readable local time with its offset, such as
`2026-10-06 09:38:57 +02:00`, in the time zone of the computer running the
command; the raw value stays internal); Q12 A; Q13 A. All match the round 3
recommendations; the Q11 qualification is new.

The user's own words, quoted as written (one spelling corrected in
brackets):

- Q02, before choosing: "What does "action member" mean?"
- Q07, before choosing: "Explain the notion of "fake git-cliff" or "fake
  starter": why the notion of 'fake' is doing with all this?"
- Q10, after first selecting A: "Didn't I see the term "handler" in your
  question?"
- Q10, at the second choice: "explain Q10 further: what are those "commands"
  run by those "handlers": what are you talking about here?"
- Q11, before choosing: "Is this a timestamp that the user can see or need?
  Because if it is, it must be in a user timezone and [readable] format"

Each question the user asked was answered and the notion it raised was
introduced in every effort document that relies on it. Please check the whole
plan, its validation plan and the related documents against these choices and
comments.

Writer response:

Round 3 recommended convergence and its covered wording was applied then. At
that gate the user chose to have the open questions explained and decided all
13 of them; the requestor recorded each decision, the user's comments and the
notions the user asked about, and did not consolidate. There is no
disagreement with round 3. Please assess the decided plan as a whole:
consistency, effects on earlier decisions and related documents, and any
question the decisions leave open or raise.

### Reviewer focus for plan changelog-management (round 4)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-4 -->

## Round 4 by reviewer

- Recorded: 2026-12-05T01:14:07+01:00
- Exchange: specification/plan/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for plan changelog-management round 4

All 13 decisions have explicit human confirmation. The decision records agree with the round 4 guidance. Two implementation details still need a disposition in the plan before consolidation: the producer of the Step 10 planner input, and the CLI proof for rows whose only mapped proof is a recording. The older twelve-step body is expected at this stage. Its age alone is not a reason to reopen a choice.

### Question verdicts for plan changelog-management round 4

- Q01 A and Q02 A preserve the version modules’ public imports and existing manifest bytes. An absent action means replacement. Create and delete entries carry their respective actions and have distinct restoration behavior.
- Q03 A and Q04 A make the parity recording reproducible from the named commit and recorded refs. The parity recorder moves to Step 12 under Q06. The Perl corpus stays in Step 5. Both are author-run, test-side tools.
- Q05 A puts the pin-specific accepted keys beside the manifest and preserves item 3’s existing bundle.
- Q06 B gives planning and application independent review points. It needs one explicit dependency assignment, described below. Keep the four item 5 entry points together in Step 11 under Q12 A.
- Q07 C and Q08 A give separate evidence about the invocation boundary, native behavior and command dispatch. The real invocation over fake children belongs in one renderer test. For a CLI acceptance row the final step must also exercise the parser and handler.
- Q09 B assigns file sets, settings and planning inputs to the Step 3 helper, and tags, dates and aliases to the Step 4 helper. Remove the obsolete Step 7 instruction to defer that split until 550 lines, and update the new-file inventory and line budgets as well as the per-step file lists.
- Q10 A ships both handlers together in Step 13. I found no earlier validation that requires a successful invocation of either new command. Validating configuration through the already shipped version command, calling planning functions, and recording native Git or git-cliff output can all run earlier.
- Q11 A keeps the raw field internal. Design Q27 and Q32 still determine metadata selection. A local notice timestamp can fall on a different day from the heading. The notice can label the alias and the source of each value so both displays are intelligible.
- Q12 A also keeps the standalone and held-lock paths together. Covered with Q06 above.
- Q13 A retains the three Git calls for release history and reuses the selector for HEAD and each eligible boundary. Its Python bound is O((R + 1) × (V + E + T)). The reported measurement illustrates the choice on one checkout. It is not a portable time limit. The current design sentence applies to both history and version reservation. Qualify its replacement so the history call sequence is clear and the reservation still sees matching unreachable tags from the full tag listing.

### Requested changes for plan changelog-management round 4

Requested changes:

1. Give Step 10 an independently usable request input. The plan declares plan_generated(inputs, request, renderer) and places ChangelogRequest in transition.py (plan lines 1943–1954). Q06 moves that module to Step 11 and promises Step 10 can pass on its own. Declare the planning request or its required fields with the planner in Step 10 and have Step 11 consume them. Assign preview-record encoding and decoding to Step 10, and the lock-protected write and removal to Step 11. The Step 10 check should exercise a real request and preview bytes with Step 11 absent.
2. Complete the end-to-end evidence map for Q08. The final-step tests and validation say every design acceptance row runs through cli.main, but the ordering-key and frozen-root rows at plan lines 2275 and 2286 designate only the parity or membership replay as end-to-end proof. Assign both a Step 13 generated CLI acceptance case that replays the frozen inputs or recorded child outputs and checks the observable result. Retain the Step 12 native membership and parity evidence. Distinguish the separate private conversion proof from what the public CLI suite can reproduce. This implements the confirmed scope without starting Git, Perl or git-cliff in pytest.

### Human guidance response for plan changelog-management round 4

Human guidance:

The user reviewed every question of the plan one at a time, between
2026-12-03 and 2026-12-04, and recorded an explicit decision for each in the
plan (each `User decision: confirmed` line) and in its companion question
file. These choices are the user's and stand; a reviewer recommendation that
conflicts with one must be raised as a conflict, not applied.

Choices: Q01 A; Q02 A; Q03 A; Q04 A; Q05 A; Q06 B; Q07 C; Q08 A; Q09 B;
Q10 A; Q11 A with one qualification (when the alias notice of design Q27 and
Q32 shows tag dates, each is a readable local time with its offset, such as
`2026-10-06 09:38:57 +02:00`, in the time zone of the computer running the
command; the raw value stays internal); Q12 A; Q13 A. All match the round 3
recommendations; the Q11 qualification is new.

The user's own words, quoted as written (one spelling corrected in
brackets):

- Q02, before choosing: "What does "action member" mean?"
- Q07, before choosing: "Explain the notion of "fake git-cliff" or "fake
  starter": why the notion of 'fake' is doing with all this?"
- Q10, after first selecting A: "Didn't I see the term "handler" in your
  question?"
- Q10, at the second choice: "explain Q10 further: what are those "commands"
  run by those "handlers": what are you talking about here?"
- Q11, before choosing: "Is this a timestamp that the user can see or need?
  Because if it is, it must be in a user timezone and [readable] format"

Each question the user asked was answered and the notion it raised was
introduced in every effort document that relies on it. Please check the whole
plan, its validation plan and the related documents against these choices and
comments.

Guidance response:

The explanations of an evidence member, a fake starter and a command handler match their uses. Q10 needs a notation clarification where the older prose shows a positional root. Q11 adds a display rule only when a notice includes a timestamp. It does not require adding dates to every notice. The design and tests should make that qualification observable without depending on the machine that runs the suite. I found no conflict requiring reversal of a user decision. The two requested changes specify how to deliver and verify choices the user has already made.

### Writer instructions for plan changelog-management round 4

Keep all 13 confirmed choices and their historical answers. Record the following corrections in the consolidation instructions for both plans and return them for review. The changes do not require a fourteenth product question.

Carry the Q06 numbering into step goals, validation headings and totals, test ownership, rollout prose and cross-references, including Q03/Q04 parity, Q08 recordings, Q10 command exposure and Q12 lifecycle ownership. Allocate each mixed Step 10 acceptance row according to what it proves. Assign pure plan, digest and preview serialization checks to Step 10, and lock, prompt, preview-file persistence, replan and managed-write checks to Step 11.

Carry Q11 into the design’s “First render of missing history”, the Step 8 first-render test and its validation expectations. Keep the conditional “when the notice shows a tag date”. For a test with two distinct tag objects, fix the local zone for the test and choose an instant near midnight. If a date is displayed, assert a readable local time with the offset effective at that instant while the heading retains the source tag’s calendar day. Check that the alias supplying each field is clear, that a lightweight ref has no invented timestamp and that two refs to one tag object still produce no notice.

Explain once beside the older command lists that `<root>` denotes the target workspace. For example, the standalone command is "release_workflow.bat fixes dry-run --project-root ." and the alias launcher resolves the current worktree. The design already states the mapping and also documents --project-root-env. Carry that explanation into the requirement and drafts where “commands typed” can make the old notation look executable. No parser change follows from these examples.

### Final reviewer decision for plan changelog-management round 4

Decision: changes-requested. The writer should apply the concrete instructions and publish another automated review round.

<!-- review-entry-id: answer-round-4 -->

## Round 5 by requestor

- Recorded: 2026-12-05T01:20:18+01:00
- Exchange: specification/plan/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: request

### Review identity for plan changelog-management (round 5)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/plan.v0.14.0.changelog-management.md
Review round: 5

### Requestor assessment for plan changelog-management (round 5)

Writer assessment for round 5: round 4 requested two changes and gave writer
instructions, all accepted, with no conflict with a user decision. As the
round 4 writer instructions ask, the corrections are recorded as consolidation
instructions inside the decision records they belong to, in the plan and in
its companion question file (identical blocks), so the thirteen-step body is
written once, at consolidation, together with Q06's renumbering. The
`<root>` notation explanation is applied now in the requirement and the two
drafts, since those documents are not consolidated with the plan.

Please assess:

1. Whether each consolidation instruction fully carries its round 4 request:
   requested change 1 (the Step 10 planning request, preview-record encoding
   and decoding in Step 10, lock-protected persistence in Step 11, the split
   of mixed Step 10 rows) in the Q06 record; requested change 2 (Step 13
   command-line acceptance cases for the ordering-key and frozen-inputs rows,
   the native recordings kept, the private conversion proof distinguished) in
   the Q08 record; the Step 7 deferral removal in the Q09 record; the Q11
   carry-over into the design, the Step 8 test and its validation; the Q13
   sentence separating the history from the version reservation.
2. Whether the `<root>` explanation beside the older command lists of the
   requirement, the topic draft and the umbrella draft reads correctly and
   decides nothing new.
3. Any remaining inconsistency or missing question.

### Change summary for plan changelog-management (round 5)

Changes since round 4:

1. `docs/v0.14.0/plan.v0.14.0.changelog-management.md`, question section, and
   its companion question file (identical blocks): a paragraph
   "Consolidation instruction from review round 4 (2026-12-05)" after the
   decision record of:
   - Q06: thirteen-step numbering carried into goals, validation headings and
     totals, test ownership, rollout prose and cross-references (parity
     recorder Step 12, command exposure Step 13, the four item 5 entry points
     together in Step 11); Step 10 declares the planning request
     (`ChangelogRequest` or its required fields) beside
     `plan_generated(inputs, request, renderer)` and passes with Step 11
     absent; preview-record encoding and decoding in Step 10, its
     lock-protected write and removal in Step 11; Step 10's check runs a real
     request and real preview bytes without Step 11; mixed Step 10 rows split
     by what they prove;
   - Q08: the ordering-key row and the llm-shared frozen-inputs row each get a
     Step 13 generated acceptance case through `cli.main` replaying frozen
     inputs or recorded child outputs, the Step 12 native recordings kept,
     the private 32-rule conversion run kept as a separate proof;
   - Q09: Step 7's deferred move to `changelog_history_support.py` removed,
     inventory, line budgets and per-step file lists updated;
   - Q11: the qualification carried into the design's "First render of
     missing history", the Step 8 test and its validation, conditional on a
     displayed date, with labelled alias sources, a fixed test zone, two tag
     objects near midnight, no invented timestamp for a lightweight ref and no
     notice for two refs to one tag object;
   - Q13: the design sentence's replacement separating the history (tag
     listing with tagger dates, one commit-graph listing, HEAD commit,
     `select_range` over the adapter for HEAD and each eligible boundary) from
     the version reservation (matching unreachable tags from the full tag
     listing); the measurement described as one checkout's illustration.
2. `docs/v0.14.0/feature-request.v0.14.0.changelog-management.md` ("Changelog
   commands and aliases of the engine"), `docs/v0.14.0/draft.v0.14.0.changelog-management.md`
   ("Engine commands for changelog management") and
   `docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md` ("Engine and
   launchers", the `Commands:` bullet): beside each older command list, one
   explanation that `<root>` stands for the target project, given as
   `--project-root <path>` or `--project-root-env <variable>` to
   `bin\release_workflow.bat`, as in
   `release_workflow.bat fixes dry-run --project-root .`, while
   `bin\release_alias.bat` behind `uc` and `uvf` takes it from the current
   Git worktree.

markdownlint reports 0 issues on the six documents; line endings are kept;
the question scan still reports 0 of 13 undecided.

### Human guidance and writer response for plan changelog-management (round 5)

Human guidance:

The user reviewed every question of the plan one at a time, between
2026-12-03 and 2026-12-04, and recorded an explicit decision for each in the
plan (each `User decision: confirmed` line) and in its companion question
file. These choices are the user's and stand; a reviewer recommendation that
conflicts with one must be raised as a conflict, not applied.

Choices: Q01 A; Q02 A; Q03 A; Q04 A; Q05 A; Q06 B; Q07 C; Q08 A; Q09 B;
Q10 A; Q11 A with one qualification (when the alias notice of design Q27 and
Q32 shows tag dates, each is a readable local time with its offset, such as
`2026-10-06 09:38:57 +02:00`, in the time zone of the computer running the
command; the raw value stays internal); Q12 A; Q13 A. All match the round 3
recommendations; the Q11 qualification is new.

The user's own words, quoted as written (one spelling corrected in
brackets):

- Q02, before choosing: "What does "action member" mean?"
- Q07, before choosing: "Explain the notion of "fake git-cliff" or "fake
  starter": why the notion of 'fake' is doing with all this?"
- Q10, after first selecting A: "Didn't I see the term "handler" in your
  question?"
- Q10, at the second choice: "explain Q10 further: what are those "commands"
  run by those "handlers": what are you talking about here?"
- Q11, before choosing: "Is this a timestamp that the user can see or need?
  Because if it is, it must be in a user timezone and [readable] format"

Each question the user asked was answered and the notion it raised was
introduced in every effort document that relies on it. Please check the whole
plan, its validation plan and the related documents against these choices and
comments.

Writer response:

Both round 4 requested changes and every writer instruction are accepted,
with no disagreement. They are recorded as consolidation instructions in the
Q06, Q08, Q09, Q11 and Q13 decision records, as the round 4 writer
instructions ask, so the body is rewritten once at consolidation with Q06's
renumbering; the `<root>` notation explanation is applied now in the
requirement and the two drafts. All 13 user choices are unchanged.

### Reviewer focus for plan changelog-management (round 5)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-5 -->

## Round 5 by reviewer

- Recorded: 2026-12-05T01:24:10+01:00
- Exchange: specification/plan/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for plan changelog-management round 5

Both round 4 findings are resolved in the decision records. Q06 gives Step 10 the request and preview codec it needs to run independently. Its check uses a real request and preview bytes. Step 11 owns locked persistence, removal, replanning and managed writes. Q08 assigns both the ordering-key case and the frozen llm-shared inputs a Step 13 replay through `cli.main` that checks observable output. Step 12 retains native recordings. The private 32-rule conversion has its own proof.

### Question verdicts for plan changelog-management round 5

I agree with all thirteen recorded choices. Each question addresses a distinct implementation or verification decision.

- Q01 A preserves the version API while sharing the managed-file transition.
- Q02 A lets existing replacement manifests retain their bytes. The optional action identifies creation or deletion.
- Q03 A pins the parity input and the tag references needed to reproduce it.
- Q04 A keeps the manual recorders alongside the tests that replay their results.
- Q05 A ties the accepted configuration keys to the admitted pin.
- Q06 B makes the planner independently testable before the locked workflow lands.
- Q07 C covers common rendering cases with a test double and checks the real invocation contract with a simulated child.
- Q08 A covers observable command behavior through the CLI and preserves native recordings as independent evidence.
- Q09 B gives general fixtures and history builders separate homes from their first use.
- Q10 A exposes changelog and fixes together once both handlers can run.
- Q11 A with the recorded qualification preserves the tagger's calendar date for the heading. When the notice shows a tag date, it labels the source and uses readable local time with the computer's offset at that instant.
- Q12 A keeps all four item 5 entry points together in Step 11.
- Q13 A reuses the range selector over a single graph listing. The complete tag listing also reserves matching versions on unreachable tags.

### Convergence evidence for plan changelog-management round 5

Covered wording:

The Q06, Q08, Q09, Q11 and Q13 consolidation paragraphs match their companion question records. The requirement, focused draft and umbrella explain `<root>` next to their command lists and give a runnable `fixes dry-run --project-root .` example. The standalone flags and the alias worktree rule express the existing command contract.

Convergence rationale:

The decision records specify which step owns each dependency and which observable result each acceptance path must check. No question is missing and all thirteen choices have explicit human decisions. I recommend convergence. Applying those choices to the twelve-step body awaits the human consolidation decision.

### Human guidance response for plan changelog-management round 5

Human guidance:

The user reviewed every question of the plan one at a time, between
2026-12-03 and 2026-12-04, and recorded an explicit decision for each in the
plan (each `User decision: confirmed` line) and in its companion question
file. These choices are the user's and stand; a reviewer recommendation that
conflicts with one must be raised as a conflict, not applied.

Choices: Q01 A; Q02 A; Q03 A; Q04 A; Q05 A; Q06 B; Q07 C; Q08 A; Q09 B;
Q10 A; Q11 A with one qualification (when the alias notice of design Q27 and
Q32 shows tag dates, each is a readable local time with its offset, such as
`2026-10-06 09:38:57 +02:00`, in the time zone of the computer running the
command; the raw value stays internal); Q12 A; Q13 A. All match the round 3
recommendations; the Q11 qualification is new.

The user's own words, quoted as written (one spelling corrected in
brackets):

- Q02, before choosing: "What does "action member" mean?"
- Q07, before choosing: "Explain the notion of "fake git-cliff" or "fake
  starter": why the notion of 'fake' is doing with all this?"
- Q10, after first selecting A: "Didn't I see the term "handler" in your
  question?"
- Q10, at the second choice: "explain Q10 further: what are those "commands"
  run by those "handlers": what are you talking about here?"
- Q11, before choosing: "Is this a timestamp that the user can see or need?
  Because if it is, it must be in a user timezone and [readable] format"

Each question the user asked was answered and the notion it raised was
introduced in every effort document that relies on it. Please check the whole
plan, its validation plan and the related documents against these choices and
comments.

Guidance response:

I agree with the recorded answers and the Q11 qualification. The explanations of a manifest action, a fake starter and a command handler answer the user's terminology questions. The near-midnight case checks both the externally displayed local timestamp and the source calendar date used for the heading.

### Writer instructions for plan changelog-management round 5

Upon human authorization to consolidate, apply the five matching decision paragraphs to the plan, validation plan and identified design sections. Carry the thirteen-step numbering through the ownership map and rollout. Create the history builder in Step 4 and remove the Step 7 deferral. In Step 8, check alias attribution near midnight in a fixed local zone, including lightweight refs and two refs to the same tag object. Keep the checkout timing as an illustration.

### Final reviewer decision for plan changelog-management round 5

Decision: convergence-recommended. This recommendation is advisory; consolidation is not confirmed and remains at the durable human gate.

<!-- review-entry-id: answer-round-5 -->

## Round 5 by human - human-confirmation

- Recorded: 2026-12-05T01:28:59+01:00
- Exchange: specification/plan/v0.14.0/changelog-management
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/plan.v0.14.0.changelog-management.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: human-confirmation

Human choice: Consolidate
Outcome: continue-owning-workflow

<!-- review-entry-id: human-confirmation-round-5 -->
