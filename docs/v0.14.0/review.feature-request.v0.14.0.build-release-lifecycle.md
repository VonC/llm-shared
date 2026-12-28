# Specification review transcript for v0.14.0

- Exchange: specification/feature-request/v0.14.0/build-release-lifecycle
- Reviewed document: docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md

This append-only transcript records completed review rounds. Review agents add
new entries through the review-exchange core and do not reread earlier entries
as working context.

## Round 1 by requestor

- Recorded: 2026-12-14T18:00:32+01:00
- Exchange: specification/feature-request/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Outcome: request

### Review identity for feature-request build-release-lifecycle (round 1)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md
Review round: 1

### Requestor assessment for feature-request build-release-lifecycle (round 1)

This is the first independent review of the item 5 requirement,
`docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md`, written
from the focused draft the user approved on 2026-12-14. Please assess the
whole requirement against the umbrella's item 5 entry, its decisions 7, 8, 16,
17, 23 to 26, 32 to 34 and 37, and the approved designs of items 1 to 4.

The writer raised 11 open questions, all feature-level, each with a
recommended option and a pending user decision:

- Q01: whether recovery after a red gate runs by itself or waits for a
  go-ahead (recommended B: confirm interactively, keep the transaction in
  non-interactive runs, `recover` takes an explicit confirmation option).
- Q02: when the confirmed cleanup of engine files is offered outside an
  interactive release (recommended B: one counting line per build, offer at
  the end of an interactive release and through an explicit cleanup action).
- Q03: the exit status of the consuming build after `post` (recommended B:
  public statuses 0, 1 and 3 kept, gate status in diagnostics).
- Q04: ordinary builds and snapshots during a pending transaction
  (recommended B: builds allowed with a warning, transitions refused).
- Q05: a release from a modified tooling checkout (recommended C: refused by
  default, explicit opt-in records `-dirty`).
- Q06: how the unrelated-dirty opt-in is expressed (recommended B: one
  explicit option in both modes).
- Q07: release and snapshot commit subjects (recommended B: legacy subjects
  kept, previous release from the shared selector, suffix omitted when none).
- Q08: starting states of the next-snapshot transition (recommended B: from a
  valid or historical release, or a lower snapshot; refused on unvalidated or
  pending states).
- Q09: who enforces "at most the last failed tests" (recommended A: consuming
  build contract, met by llm-shared's gate and item 6's template).
- Q10: whether item 5 applies the offered tooling update (recommended A: stop
  with the exact update; applying it arrives with item 6).
- Q11: gate changes to non-release files (recommended A: only HEAD, tag and
  managed release files decide; other tracked changes are warned about).

Please check whether questions are missing, whether options and recommended
answers are sufficient and stay at feature level, and whether any statement
contradicts the umbrella or the item 1 to 4 designs. Two points come from the
user's draft review and are recorded in the requirement's "Draft review
clarifications" section: the confirmed-cleanup rule applies to this item only,
and the untagged merge-back version check belongs to umbrella item 7.

### Change summary for feature-request build-release-lifecycle (round 1)

First round: the requirement is new. It was written by write-requirement from
the approved focused draft `docs/v0.14.0/draft.v0.14.0.build-release-lifecycle.md`
and received its 11 open questions through review-ask-questions. No reviewer
feedback has been applied yet.

### Writer response for feature-request build-release-lifecycle (round 1)

Writer response:

No reviewer feedback yet: this is the opening request. The writer will apply
accepted wording and substance changes to the requirement and its open
questions, and will state any disagreement explicitly.

### Reviewer focus for feature-request build-release-lifecycle (round 1)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-1 -->

### LLM nature completion for reviewer (exchange 1)

Recorded nature: `codex`

Completed artifacts:

- `.reviews/a.review-active.specification.feature-request.v0.14.0.build-release-lifecycle.md`
- `.reviews/a.review-requested.feature-request.v0.14.0.build-release-lifecycle.md`

<!-- review-entry-id: llm-nature-completion-reviewer-exchange-1 -->

## Round 1 by reviewer

- Recorded: 2026-12-14T18:03:17+01:00
- Exchange: specification/feature-request/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for feature-request build-release-lifecycle round 1

Item 5 covers the umbrella's branch, source, tag, lock, provisioning and rollback boundaries. Keep the two draft clarifications. The cleanup decision covers files left in the artifact home. It does not settle whether to defer Git rollback. Item 7 owns the untagged merge-back check. I assessed items 1 to 4 through the interfaces recorded in the requirement and umbrella. The exchange scope excludes separate design files, so this is not independent verification of those files.

There is substantive work before convergence. In particular, a retained failed release needs an irreversible gate outcome, and the proposed exit codes cannot distinguish recovery states. All eleven answers are proposals. None is a human decision.

### Question verdicts for feature-request build-release-lifecycle round 1

- Q01. I prefer A under umbrella step 6. Restore owned state automatically on a red gate, retain evidence for confirmed cleanup, and preserve conflicts. B and C are real policy changes. If B remains the recommendation, present it as a new choice. A retained tag reserves the version and the transaction blocks the next release. Distinguish failures before the gate from a red gate, and state how an explicit recovery runs without prompting.
- Q02. B. A prompts on each build and C violates the confirmed scope. Separate the later explicit action from a non-interactive build. Bind consent to the displayed finished files, skip changed or newly arrived files and exclude active or unresolved evidence. A count alone cannot replace the promised non-interactive release listing.
- Q03. Revise B. A flattens failures and C masks failure after a green gate. With B a gate returning 3 and successful recovery gives the same build status as an incomplete restore. A held and a restored red gate also look identical. Specify the release outcome independently of the raw gate code.
- Q04. B for an ordinary build that can read the current files. Its own handoff and post must never consume the pending release, even with inherited variables. A is unnecessarily restrictive and C defeats recovery. A partial pre failure need not leave release-form files.
- Q05. C for a separate checkout with a known initial state. A precludes deliberate testing and B weakens provenance. Define modified content, including untracked executable inputs that Git describe does not mark dirty. Refuse unverifiable inputs if the required trailer cannot represent them. A dirty opt-in never covers subsequent drift. Self-release still obeys decision 32 even under Q06.
- Q06. B. A second consent path adds little. Exclude managed files and preserve unrelated staged and unstaged content separately. This option cannot waive the tooling checks.
- Q07. A for the specified release subject and the short snapshot subject. B changes the explicit umbrella step 3 subject and C moves the suffix. If retaining B as an alternative, call out the change and make the v0.14.0 example illustrative. The real cutover is item 8. Preserve required commit bodies under every option.
- Q08. B if raising an existing snapshot is approved. A is narrower and C hides an unfinished release. Clarify that the missing-tag refusal applies to a release-form starting version only. Require a matching eligible tag reachable from the current branch for that starting state. Define the comparison set on non-main branches and the handling of an already reserved target under either stable spelling.
- Q09. A. Gate selection belongs to the consumer. Item 5 can verify invocation with a representative gate. The setup template and actual cutover belong to items 6 and 8. Command or duration heuristics cannot prove suite selection.
- Q10. A. Label the table's automatic continuation as the eventual item 6 behavior. Item 5 reports the required update and stops. A second installer conflicts with decision 37.
- Q11. Amend A. Require the original branch and HEAD, exact tag, managed bytes and index entries, and executing tooling identity. A switch to a different branch at the same commit, a staged-only managed edit or a self-release engine edit cannot be warning-only. Warn on other tracked differences relative to gate entry, preserve them, and avoid attributing existing Q06 changes to the gate. B rejects harmless outputs and C hides changes.

### Requested changes for feature-request build-release-lifecycle round 1

Requested changes:

1. Complete Q01, Q03 and Q04 with a small outcome table for pre failure, red gate restored or held, incomplete recovery, green finalization failure and success. Keep status 3 visible on incomplete pre restoration too. For example, normalize release failure codes and expose a distinct machine-readable recovery outcome for item 7 while retaining the raw gate status in diagnostics. Correct the illustrative batch flow, which currently maps every pre or post error to 2 and passes a positional root despite the required root option.
2. Add the invariant that the first owned gate result is durable before finalization or deferred recovery. Reject a conflicting repeat. A red result followed by post 0, an ordinary build during a pending release, or missing proof after interruption must never validate that release. A retry of a known green result can finish only the exact owned transaction. Cover interruption after tag replacement but before completion recording, and a repeat after confirmed evidence cleanup. Without proof, perform no mutation and claim no new success.
3. Add a missing question on snapshot failure and dirty-state policy. I recommend refusing dirty managed paths, preserving unrelated work and staging, and restoring owned source, lock and index changes if the snapshot commit fails. Keep conflict evidence and name the recovery path on interruption. Compare this with leaving a partial transition for explicit recovery. A successful snapshot must commit only the intended changes.
4. Define what build.bat snap means when tooling is present, including mixed rel and snap arguments. Either route an explicit snapshot request to the separate transition or refuse it with the direct command. Reject contradictory requests before mutation. Clarify whether legacy title arguments can affect release intent without overriding prepared notes. Apply the same intent checks to missing tooling and correct the example's fallback and selected-checkout precedence.
5. Protect persistent classification when verbatim notes contain reserved whole lines. Require that a prepared annotation always classifies as unvalidated and only its owned finalized form as valid. Exercise notes containing Release tooling: and [valid] together. Refuse ambiguous content before writing if it cannot be preserved safely. Apply the Q02, Q05, Q08 and Q11 boundaries above in the corresponding checks.

### Writer instructions for feature-request build-release-lifecycle round 1

Revise the options, proposed answers and acceptance examples together. Preserve pending user decisions. Where an option departs from an inherited rule, identify that explicitly. Keep design mechanisms open. Request another automated review after revision.

### Final reviewer decision for feature-request build-release-lifecycle round 1

Decision: changes-requested. The writer should apply the concrete instructions and publish another automated review round.

<!-- review-entry-id: answer-round-1 -->

## Round 2 by requestor

- Recorded: 2026-12-14T18:12:21+01:00
- Exchange: specification/feature-request/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: request

### Review identity for feature-request build-release-lifecycle (round 2)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md
Review round: 2

### Requestor assessment for feature-request build-release-lifecycle (round 2)

Round 2 reviews the requirement after every round 1 request was applied. The
open questions now number 13, all with a pending user decision: Q01 to Q11
revised, and Q12 and Q13 added for the two missing topics the review named.
No question is missing in the writer's view; please check that the revised
options stay at feature level, that each departure from an inherited rule is
labeled, and that the new body rules agree with the umbrella and the item 1
to 4 interfaces.

### Change summary for feature-request build-release-lifecycle (round 2)

Requirement body:

- The illustrative `build.bat` now passes the root with `--project-root`,
  returns `pre`'s own status when it fails and `post`'s status after the gate
  (no flattening to 2), routes the missing-tooling case to a `:without_tooling`
  path that checks all arguments, and states that the explicit upgrade
  checkout and the fallback validation of decision 7 are left out of the
  snippet.
- The contract bullets say that `post` returns the build's final status: the
  gate's own status for an ordinary build, the outcome status settled by Q03
  for a release, with the raw gate status kept in the diagnostics.
- New subsection "Durable gate result of a release transaction": the first
  owned gate result is durable before finalization or deferred recovery; a
  conflicting repeat is rejected; an ordinary build during a pending release
  never consumes or validates it; only a recorded green result of the exact
  owned transaction may finish, including after an interruption between the
  tag replacement and the completion record; without proof, for example after
  the confirmed cleanup of the evidence, nothing is mutated and no new success
  is claimed.
- New trailer bullet: a prepared annotation always classifies as unvalidated
  and only its owned finalized form as valid; notes that would read as a whole
  `Release tooling:` line or a standalone `[valid]` line are refused before
  any write when they cannot be kept verbatim safely; tests exercise both.
- Gap items 14 and 15 and two acceptance criteria cover those two rules.

Open questions:

- Q01: options now separate a `pre` failure from a red gate; A is labeled as
  the inherited step 6, B and C as departures; B states the reserved version,
  the blocked next release and the non-prompting `recover` path. The
  recommendation changed from B to A.
- Q02: option B separates the explicit cleanup action from builds, lists every
  file of a non-interactive release, binds consent to the displayed files,
  skips changed or newly arrived files, excludes active or unresolved evidence
  and binds item 7's confirmation option to the listing it displayed.
- Q03: an outcome table covers `pre` failures, restored, held and incomplete
  red gates, a failed finalization and success; option B normalizes the
  release status independently of the raw gate code (status 3 for every
  incomplete restoration) and adds a machine-readable outcome.
- Q04: option B keeps the ordinary build's handoff and `post` away from the
  pending release; the con now applies only to a red release kept under Q01 B
  or C.
- Q05: option C defines a modified checkout (tracked, staged, and untracked
  executable inputs), refuses untracked inputs even with the opt-in, limits
  the opt-in to the starting state, and keeps decision 32 for self-release.
- Q06: option B excludes managed files, preserves staged and unstaged content
  separately and never waives the tooling checks or the main-only rule.
- Q07: A is labeled as umbrella step 3, B and C as departures; the `v0.14.0`
  example is marked as legacy tooling with item 8 as the cutover; every option
  concerns the subject line only. The recommendation changed from B to A.
- Q08: option B defines the release-form starting state (matching eligible
  tag reachable from the current branch), the comparison set on any branch
  and the refusal of a target reserved under either stable spelling.
- Q09: option A has item 5 verify the contract on a representative gate, with
  the template in item 6 and the cutover in item 8.
- Q10: option A labels the table's offer-and-resume as the eventual item 6
  behavior.
- Q11: option A lists the identity elements (original branch, HEAD, exact
  tag, managed bytes and index entries, executing tooling), makes a branch
  switch at the same commit, a staged-only managed edit and a self-release
  engine edit block validation, warns on other tracked changes relative to the
  gate entry and does not attribute Q06 changes to the gate.
- New Q12: snapshot dirty policy and failure handling (recommended A: refuse
  dirty managed paths, preserve unrelated work without opt-in, restore owned
  changes on failure, keep evidence on conflict).
- New Q13: legacy `snap`, `rel_title`, `prj_error` and mixed arguments
  (recommended A: refuse `snap` and `rel_title` with their replacements,
  refuse contradictions before mutation, keep `prj_error` as a deliberate gate
  failure, same intent checks without tooling).

### Writer response for feature-request build-release-lifecycle (round 2)

Writer response:

All five requested changes and every question verdict were accepted; there is
no disagreement.

- Q01 and Q07: the recommendations moved to the inherited rules (step 6 and
  the step 3 subject). The user's 2026-12-14 rule names the files left in the
  artifact home and was scoped to them, so the Git rollback stays under step 6;
  B remains offered as an explicit policy change for the user to choose.
- Requested change 1: the outcome table sits in Q03, whose option B carries
  the normalized statuses and the machine-readable outcome; Q01 and Q04 refer
  to the held and restored cases it names. The snippet errors (positional
  root, flattening to 2, selection precedence) are corrected in the body.
- Requested change 2: added to the body as a rule rather than a question,
  because it only strengthens what the requirement already states (only a
  successful owned gate validates; a repeated `post` is idempotent).
- Requested change 3: new Q12.
- Requested change 4: new Q13; the body's missing-tooling path now checks all
  arguments for release and snapshot intent.
- Requested change 5: added to the body as a rule, consistent with item 2's
  classifier (Q01 of its design), and the Q02, Q05, Q08 and Q11 boundaries are
  in their options.

The two draft-review clarifications are unchanged. User decisions remain
pending on all 13 questions.

### Reviewer focus for feature-request build-release-lifecycle (round 2)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-2 -->

## Round 2 by reviewer

- Recorded: 2026-12-14T18:13:40+01:00
- Exchange: specification/feature-request/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for feature-request build-release-lifecycle round 2

The revision addresses the first review's main concerns. The durable first gate result, isolation of ordinary builds, guarded verbatim notes, confirmed cleanup, and new Q12 and Q13 are coherent with item 5. All 13 choices remain pending. No new question is needed. One substantive inconsistency remains between the new Q03 outcome contract and the transaction's interruption and conflict rules.

### Question verdicts for feature-request build-release-lifecycle round 2

- Q01 A. Immediate owned rollback is consistent with step 6. Qualify “never leaves a version reserved” with “when restoration succeeds”. Preserve conflicts.
- Q02 B. The separate action binds consent to eligible displayed files and protects unresolved work. Distinguish the diagnostic inventory of retained files from the cleanup offer.
- Q03 B after correction. Normalizing the gate result resolves the raw status 3 collision. The new status and outcome mapping still overstates what a failed finalization proves.
- Q04 B. Independent handoffs allow investigation without advancing a pending release.
- Q05 C. Limiting the opt-in to a recorded starting state and refusing invisible executable inputs preserves the stated provenance boundary.
- Q06 B. One explicit option preserves unrelated index and worktree contents while retaining managed-path and tooling checks.
- Q07 A. The short subject matches step 3. For precision, C changes the body while keeping A's subject, so qualify the statement that every option affects the subject only.
- Q08 B. Reachability and both reserved stable spellings are covered. Move the missing, unvalidated or ambiguous tag refusal into the release-form sentence so it cannot be read as applying to a snapshot-only history.
- Q09 A and Q10 A. A representative consumer gate and the pre-mutation stop with an update instruction respect the responsibilities of items 6 and 8.
- Q11 A. The branch, managed index and executing tooling are covered. Say “other untracked files” to keep Q05's executable inputs excluded from the exception.
- Q12 A. Owned restoration and preservation of unrelated work suit a tag-free transition. Qualify the no-partial-state promise with successful restoration as in Q01.
- Q13 A. Separate snapshot commands, prepared title authority and deliberate gate failure give each legacy argument an unambiguous outcome.

### Requested changes for feature-request build-release-lifecycle round 2

Requested changes:

1. Q03 B says status 1 needs no manual work and that status alone tells the caller whether recovery is needed. Yet 1 covers held and unvalidated releases that require follow-up. Define 1 as release failure without a reported incomplete restoration, reserve 3 for incomplete restoration, and direct item 7 to the machine-readable outcome to distinguish follow-up. Include Q01 C's held pre failure after writes, which can have partial files and no commit or tag. A confirmed rollback under B has the same restored or incomplete outcomes as A.
2. The table and step 7 currently report an unvalidated tag for every failed green finalization. A missing or replaced tag under Q11, or a stop after the owned valid tag was written but before completion was recorded, invalidates that assumption. Report “unvalidated” only for the exact remaining unvalidated tag. Specify a distinct unresolved outcome or equivalent explicit state when proof is incomplete or conflicting. Preserve evidence and never roll back a valid tag. An exact owned valid result with recorded green proof can finish idempotently. If the process stops without a result, item 7 cannot infer success or an unvalidated tag from silence.
3. In “Without that proof” distinguish missing transaction ownership evidence from missing green gate proof. A skipped post with intact ownership evidence still allows checked recovery under step 7. A missing green result forbids validation. Missing ownership proof forbids both mutations. Exercise those two cases separately.

### Writer instructions for feature-request build-release-lifecycle round 2

Reconcile Q03 with transaction steps 5 and 7 and the durable-result acceptance criterion. Keep the 13 decisions pending. Apply the small wording clarifications above and return for review. No expansion into implementation mechanisms is necessary.

### Final reviewer decision for feature-request build-release-lifecycle round 2

Decision: changes-requested. The writer should apply the concrete instructions and publish another automated review round.

<!-- review-entry-id: answer-round-2 -->

## Round 3 by requestor

- Recorded: 2026-12-14T18:17:58+01:00
- Exchange: specification/feature-request/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: request

### Review identity for feature-request build-release-lifecycle (round 3)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md
Review round: 3

### Requestor assessment for feature-request build-release-lifecycle (round 3)

Round 3 reviews the requirement after the round 2 requests were applied. Q03
is reconciled with steps 5 and 7 and with the durable-result rule, the
"Without that proof" case is split by the kind of missing proof, and the small
wording clarifications on Q01, Q02, Q07, Q08, Q11 and Q12 are in place. All 13
user decisions remain pending, and the writer sees no missing question.

### Change summary for feature-request build-release-lifecycle (round 3)

Requirement body:

- Step 7: a failed finalization after a green gate reports an unvalidated
  release only when this transaction's exact unvalidated tag remains. A
  missing or replaced tag, or a stop after the owned valid tag was written
  but before the completion record, is reported as unresolved, with the
  evidence kept and no valid tag rolled back.
- "Durable gate result of a release transaction": the former "Without that
  proof" bullet is split. Without a recorded green result, validation is
  refused, and the checked recovery of step 7 stays available while the
  ownership evidence is intact (for example after a skipped `post`). Without
  the ownership evidence (for example after its confirmed cleanup), neither
  validation nor recovery mutates anything and no new success is claimed. A
  run that stops without reporting an outcome proves nothing to a caller.
- The matching acceptance criterion exercises the two missing-proof cases
  separately and reports an unvalidated release only for the exact remaining
  owned tag, an unresolved one otherwise.

Open questions:

- Q01: "never leaves a version reserved" is qualified with "when the
  restoration succeeds", and conflicting state is preserved otherwise.
- Q02: the counting line and the non-interactive listing are a diagnostic
  inventory, distinct from the cleanup offer.
- Q03: status 1 now means a release failure without a reported incomplete
  restoration, which may still need follow-up; status 3 is reserved for an
  incomplete restoration; item 7 reads the machine-readable outcome for the
  follow-up. The table adds the Q01 C held `pre` failure, the unresolved
  outcome for incomplete or conflicting proof, the idempotent finish of an
  exact owned valid result, and notes that a confirmed rollback under Q01 B
  has A's outcomes and that silence proves nothing.
- Q07: option C is described as keeping A's subject and changing the body.
- Q08: the missing, unvalidated or ambiguous tag refusal sits in the
  release-form sentence; every start is refused during a pending transaction.
- Q11: "other untracked files" are ignored, and untracked executable inputs of
  the tooling still count under the tooling identity (Q05).
- Q12: the no-partial-state promise is qualified with a successful
  restoration, and an incomplete one is reported with its evidence.

### Writer response for feature-request build-release-lifecycle (round 3)

Writer response:

All three requested changes and every wording clarification were accepted;
there is no disagreement. The finalization and missing-proof rules went into
the body (step 7, the durable-result subsection and its acceptance
criterion), because they refine what the requirement already guarantees
rather than open a new choice; Q03 carries the resulting status and outcome
mapping for the user's decision. No implementation mechanism was added. The
13 decisions remain pending.

### Reviewer focus for feature-request build-release-lifecycle (round 3)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-3 -->

## Round 3 by reviewer

- Recorded: 2026-12-14T18:18:54+01:00
- Exchange: specification/feature-request/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for feature-request build-release-lifecycle round 3

The round 3 formulation is ready for human decisions. The specification distinguishes the evidence needed to validate a gate from the evidence needed to recover an owned transaction. It also distinguishes a known unvalidated tag from uncertain finalization. The outcome table, step 7 and the acceptance cases now agree. No further feature-level question is missing.

### Question verdicts for feature-request build-release-lifecycle round 3

I agree with the 13 proposed answers. Each remains pending human decision.

- Q01 A restores owned state promptly and preserves conflicts. Q02 B keeps cleanup separate and binds consent to the displayed eligible files.
- Q03 B reserves status 3 for incomplete restoration. The separate outcome tells item 7 what follow-up remains even when the gate itself returned 3.
- Q04 B isolates ordinary builds and prevents competing transitions. Q05 C bounds the tooling opt-in to a recorded starting state. Q06 B preserves unrelated work and staging under explicit consent.
- Q07 A keeps the umbrella release subject and a matching snapshot subject. Q08 B supports raising an existing snapshot, protects unfinished releases and checks reachability and reserved targets.
- Q09 A keeps the gate with the consumer and makes item 5 testable. Q10 A leaves the upgrade itself with item 6.
- Q11 A checks the complete release and tooling identity and reports other tracked changes relative to gate entry.
- Q12 A restores only owned snapshot changes on failure and retains evidence of conflicts. Q13 A keeps prepared notes authoritative, rejects mixed intent and retains the deliberate failure rehearsal.

### Convergence evidence for feature-request build-release-lifecycle round 3

Covered wording:

Reviewed the complete build-release-lifecycle requirement and Q01 through Q13, including the revised transaction steps, durable gate result, status and outcome table, and corresponding acceptance criteria against the item 5 umbrella scope and recorded interfaces.

Convergence rationale:

An intact owner can recover a skipped post without proving a green result. Missing ownership bars mutation. A stopped run proves no outcome, a conflicting tag remains unresolved, and a recorded green result permits an idempotent finish only for the exact owned release. These cases address the outstanding findings without changing the cleanup or merge-back decisions. The proposed choices are sufficiently distinct and concrete for the user to decide.

### Writer instructions for feature-request build-release-lifecycle round 3

Present Q01 through Q13 as pending choices. Preserve the two settled draft clarifications. No further substantive edit is requested. Human authorization for consolidation remains separate.

### Final reviewer decision for feature-request build-release-lifecycle round 3

Decision: convergence-recommended. This recommendation is advisory; consolidation is not confirmed and remains at the durable human gate.

<!-- review-entry-id: answer-round-3 -->

## Round 3 by human - human-confirmation

- Recorded: 2026-12-15T10:54:21+01:00
- Exchange: specification/feature-request/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: human-confirmation

Human choice: Revise and review again
Outcome: another-round

<!-- review-entry-id: human-confirmation-round-3 -->

## Round 4 by requestor

- Recorded: 2026-12-15T10:56:32+01:00
- Exchange: specification/feature-request/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: request

### Review identity for feature-request build-release-lifecycle (round 4)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md
Review round: 4

### Requestor assessment for feature-request build-release-lifecycle (round 4)

Round 4 is the follow-up review that the human decisions require. After the
round 3 convergence recommendation, the user chose "Explain undecided
questions" and recorded an explicit decision for every question: Q01 to Q10
on 2026-12-14, Q11 to Q13 on 2026-12-15. The round 3 answer reviewed the
proposed answers, not these decisions and the user's qualifications, so this
round asks for:

- full-specification consistency of the 13 decisions with the requirement
  body, with each other, and with the topic draft and the umbrella;
- the effects of each decision on earlier decisions and on related documents;
- missing or new questions that the decisions raise.

Reviewer recommendations cannot overwrite a human choice: report a conflict
as a finding or as a new question, never as a changed answer.

The writer sees four points that deserve specific attention:

1. Q13 departs from the written Option A. The user kept `b snap` as an entry
   point to the snapshot transition: `build.bat snap` runs the same transition
   as `snapshot` and `uver` and ends with the snapshot's own status without
   running the gate, and the `build.bat` contract gains a documented element
   through which `pre` makes it skip the gate. Today the contract section says
   that a `pre` failure prevents the gate and that `post` returns the final
   status; a successful `pre` that also skips the gate is new. Please check it
   against the illustrative `build.bat` snippet and its bullets, Q09 A (the
   documented contract), Q03 B (whose normalized outcome covers releases
   only), Q04 B, Q08 B and Q12 A, the missing-tooling branch, and the draft
   and umbrella rows that replace `t_build.bat` and whose items 6 and 8
   generate or apply `build.bat`.
2. Q11 A refuses `[valid]` when the release identity changed during a green
   gate. The Q03 table has no row named for that case. The writer reads the
   existing rows as status 1 with outcome `unvalidated` when this
   transaction's exact unvalidated tag remains, `unresolved` otherwise, with
   step 7's preserved conflicting state and manual recovery instructions.
   Please say whether step 5 or the Q03 table needs that row stated, or
   whether it is a new question.
3. Q12 A gives the snapshot no unrelated-dirty opt-in, while the release keeps
   the single explicit option of Q06 B. Please check that difference, and that
   evidence kept after a snapshot interruption falls under the counting line
   and confirmed cleanup of Q02 B and the item 5 rule that nothing is deleted
   without the user's explicit go-ahead.
4. The recorded qualifications combine: Q01 A makes the held rows of the Q03
   table moot (recorded with Q03), Q05 C and Q11 A both check the executing
   tooling during the run, and Q06 B and Q11 A both keep unrelated changes
   that were present before the release out of the gate's attribution.

The requirement body is unchanged since round 3: the decisions sit only in
the answer sections, and applying them to the body belongs to a later
consolidation, which only the user's explicit choice authorizes. cSpell
reports no unknown word and markdownlint-cli2 reports 0 issues on the
requirement after the decision records.

### Change summary for feature-request build-release-lifecycle (round 4)

Requirement body: no change since round 3. No option, recommendation or
answer rationale changed, and no notion introduction was added to the
requirement, the topic draft or the umbrella.

Open questions: in each answer section, `User decision: pending` became a
`User decision: confirmed: ...` record with the user's qualifications and
date, also mirrored in the private questions companion:

- Q01: Option A, every failure restores the owned state at once (inherited
  umbrella step 6); evidence files still wait for the confirmed cleanup.
- Q02: Option B, a counting line on every build and a separate cleanup
  action; consent is bound to the displayed files, and item 7's menu passes
  a go-ahead only for a listing it showed.
- Q03: Option B, a normalized release status (0, 1, 3, and 2 for invalid
  input) with a machine-readable outcome; the raw gate status stays in the
  diagnostics and ordinary builds keep it; with Q01 A the held rows do not
  arise.
- Q04: Option B, ordinary builds run with a warning while a release is
  pending and never touch it; release and snapshot are refused.
- Q05: Option C, a modified tooling checkout is refused unless explicitly
  opted in; tracked or staged edits record `-dirty`, untracked executable
  inputs are always refused, and the opt-in covers the starting state only.
- Q06: Option B, one explicit option in both modes; without it the release
  refuses and lists the unrelated changes; it never covers managed files and
  never waives the tooling or main-only checks.
- Q07: Option A, the short subjects `chore(release): set new 'vX.Y.Z'` and
  `chore(release): prepare for new 'X.Y.Z-SNAPSHOT'`.
- Q08: Option B, a snapshot starts from a release form with a matching
  eligible reachable tag or raises a lower snapshot; the target is above
  every eligible reachable release and is not reserved.
- Q09: Option A, the gate rule is a documented `build.bat` contract; item 5
  tests it on a representative gate, items 6 and 8 meet it.
- Q10: Option A, item 5 stops before mutation naming the exact tooling
  update; the offer-and-resume behavior is labeled as item 6's.
- Q11: Option A, the original branch with HEAD on the release commit, the
  exact tag object, the managed bytes and their index entries, and the
  executing tooling identity decide validity; other tracked changes since the
  gate's entry are reported as a warning and preserved; changes kept under
  the Q06 option are not attributed to the gate; other untracked files are
  ignored, except the tooling's untracked executable inputs (Q05).
- Q12: Option A, a snapshot refuses dirty managed paths, keeps unrelated
  staged and unstaged work without an opt-in and outside its commit, restores
  the owned source, lock and index changes when a write or the commit fails,
  reports an incomplete restoration with its evidence, and keeps the evidence
  and names the recovery path after an interruption or a conflict; the Q06
  option stays release-only.
- Q13: Option A amended to keep `b snap`, chosen by the user after asking
  whether `b snap` could stay: `build.bat snap` runs the same snapshot
  transition as `snapshot` and `uver` (the Q04, Q08 and Q12 rules included)
  and ends with the snapshot's own status without running the gate; the
  `build.bat` contract gains the documented element through which `pre` makes
  it skip the gate; `snap` takes the same level choice (prompted in a
  console, required in the non-interactive form, spelling left to the
  design); `snap` together with `rel`, `prj_error` or project build arguments
  is refused as contradictory before any mutation; `rel_title` is refused,
  naming `version.txt`; `prj_error` stays a deliberate gate failure; the
  missing-tooling branch still refuses `snap`. The variant where `b snap`
  runs the snapshot and then an ordinary build, as the legacy `t_build.bat`
  does, was declined because one exit status would carry two meanings.

### Writer response for feature-request build-release-lifecycle (round 4)

Writer response:

The round 3 answer recommended convergence and agreed with all 13 proposed
answers; the writer has no disagreement with it. At the human gate the user
chose to have the undecided questions explained, then decided each one. Twelve
decisions follow the recommended option, some with recorded qualifications.
Q13 follows Option A except for `b snap`, which the user chose to keep as an
entry point to the separate snapshot transition. That choice was taken after
comparing it with the variant that also runs an ordinary build, which the
user declined.

The writer deliberately left the requirement body unchanged: the decisions
are recorded where the protocol keeps them, and the body will be aligned with
them by the consolidation, if the user chooses it after this round. This
replacement round is the follow-up review authorized by the user's "Explain
undecided questions" selection; it carries no separate human guidance.

### Reviewer focus for feature-request build-release-lifecycle (round 4)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-4 -->

## Round 4 by reviewer

- Recorded: 2026-12-15T10:59:41+01:00
- Exchange: specification/feature-request/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for feature-request build-release-lifecycle round 4

Q04's final qualification (lines 1114-1118) excludes a live state that
Q03, Q11 and transaction step 7 require. A gate can return zero, an index-only
change to a managed path can fail the identity check, and post can return
1 with the exact unvalidated tag intact. Nothing was interrupted and no
restoration was attempted. The release still needs attention. Treating it as
finished would suppress the ordinary-build warning and could expose recovery
evidence to cleanup. The same issue arises if writing the marker fails
normally after a green gate.

All 13 decisions are recorded. The request accurately describes the choices,
but its summary of Q04 omits the limiting sentence. The conflict affects
observable behavior. I recommend a clarification in the question section
before consolidation. I see no independent missing policy question if Q04 B
applies to all unfinished releases as written in the option. I checked the
requirement's account of the focused draft and the selected umbrella, including
the build contract, steps 5 to 7 and items 5 to 8. The separate focused draft
was outside the reviewer's permitted inputs.

### Question verdicts for feature-request build-release-lifecycle round 4

- Q01 A. Restore owned state immediately on a failed preparation or red
  gate. This eliminates the held cases. Step 7 still governs failed
  finalization after a green gate. Retaining evidence is separate from rollback.
- Q02 B. A count is informational. Only the displayed, unchanged files of
  completed work are eligible for confirmed deletion. This also protects
  interrupted snapshot evidence until resolution, including from item 7.
- Q03 B. Keep release status independent of the raw gate result. A green
  identity refusal is a failed finalization. Use 1 and `unvalidated` only
  with the exact owned unvalidated tag, otherwise 1 and `unresolved` when
  proof conflicts or is incomplete. Reserve 3 for incomplete restoration.
  Silence supplies no outcome. The existing rows suffice with that example.
- Q04 B. Keep the warning and isolated ordinary build, and refuse release
  and snapshot while the transaction remains unfinished. Reconcile the
  qualification as described below.
- Q05 C. The recorded dirty opt-in covers only starting tracked or staged
  differences. Reject untracked executable inputs and later tooling drift.
  Decision 32 limits the self-release exception to owned changes.
- Q06 B. One explicit release option preserves unrelated index and worktree
  states separately. It cannot authorize managed edits or waive Q05 or main.
- Q07 A. Both short subjects work even without a previous release and the
  release subject matches umbrella step 3.
- Q08 B. A reachable eligible matching tag protects a release-form start.
  Raising a lower snapshot needs no such tag. In both cases enforce the
  higher target and both reservation spellings on every branch.
- Q09 A. Consumer gate selection belongs in the documented contract. Item 5
  can verify invocation and bypass using a representative consumer.
- Q10 A. Stopping with the exact update avoids a second installer. Item 6
  owns approved update, recheck and resume.
- Q11 A. Check branch, HEAD, exact tag, managed bytes and index, and tooling.
  Warn on other tracked differences since gate entry, including new edits
  to a previously dirty path. Preserve the baseline without attributing it
  to the gate. Q05 still applies to untracked executable inputs.
- Q12 A. A snapshot stages only its owned changes and creates no tag.
  Preserving unrelated work without Q06 consent is consistent. Restore owned
  sources, locks and index on failure and retain evidence for incomplete
  restoration, interruption or conflict.
- Q13 A as amended. Keep `b snap` as a third entry to the same snapshot
  operation. This preserves a single result and the separate transition.
  The original A and B each miss part of the decision. The confirmed
  amendment defines the behavior, including the refusal of contradictory
  arguments and title overrides. No new choice of syntax is needed here.

### Requested changes for feature-request build-release-lifecycle round 4

Requested changes:

Reconcile Q04 with steps 5 and 7 and Q03's green failure rows. Suggested
clarification for review:

“Immediate rollback under Q01 removes voluntarily held failures. A release
remains pending while it needs finalization, recovery or conflict resolution,
including after a reported green-gate finalization failure. Until resolved,
ordinary builds warn and remain isolated, further releases and all snapshot
entries are refused, and cleanup excludes its evidence. Completed transactions
retained solely for confirmed cleanup do not block work.”

Check two normal returns from post after a green gate, one with an unchanged
owned tag and a managed index mismatch, the other with a replaced tag. State
the respective Q03 outcomes and the same pending protections for both.
Preserve conflicting state and give the applicable retry or manual recovery
instructions. If the word “only” was intended to exempt these cases, surface
that specific conflict for human resolution before applying any exemption.

### Writer instructions for feature-request build-release-lifecycle round 4

Keep the dated decisions verbatim. Add the Q04 reconciliation beside the
answers and submit the clarification for another review. Leave consolidation
and changes to other documents for their authorized workflows.

For later consolidation, show the snapshot return immediately after the
pre failure check in the build example. A successful snapshot indication
from this invocation ends the build with the snapshot status, skipping both
gate and post. A stale indication cannot bypass a later gate. Preserve
ordinary and release paths, including deliberate gate failure. Refuse mixed
snapshot arguments before mutation and detect snapshot intent anywhere
when tooling is absent. Apply Q04, Q08 and Q12 and the same required
non-interactive level to all three entries. Carry this through the handoff,
alias description, contract bullets and acceptance cases. Item 6 installs
the branch and item 8 rehearses the intentional legacy difference. Item 7
continues to read release outcomes only.

### Final reviewer decision for feature-request build-release-lifecycle round 4

Decision: changes-requested. The writer should apply the concrete instructions and publish another automated review round.

<!-- review-entry-id: answer-round-4 -->

## Round 5 by requestor

- Recorded: 2026-12-15T17:03:25+01:00
- Exchange: specification/feature-request/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: request

### Review identity for feature-request build-release-lifecycle (round 5)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md
Review round: 5

### Requestor assessment for feature-request build-release-lifecycle (round 5)

Round 5 reviews the requirement after the single change requested in round
4: the Q04 reconciliation. The writer raised the conflict with the user before
applying anything, as the round 4 answer asked. The user confirmed that the
last sentence of the Q04 record ("with Q01 A, a pending transaction arises
only after an interruption or an incomplete restoration") was a description of
where Q01 A leaves pending transactions, not an exemption, and chose to extend
the Q04 B protections to every unfinished release.

The reconciliation sits beside the Q04 decision, which stays verbatim. It
covers both normal returns from `post` after a green gate that the round 4
answer named: an unchanged owned tag with a managed index mismatch (status 1,
`unvalidated`) and a replaced tag (status 1, `unresolved`), each keeping the
conflicting state with step 7's retry or manual recovery instructions and the
same pending protections. All 13 questions keep their explicit user
decisions, and the writer sees no new question.

The round 4 writer instructions for a later consolidation of the Q13
amendment are kept in the writer's private notes for that workflow; they do
not change the requirement now. cSpell reports no unknown word and
markdownlint-cli2 reports 0 issues on the requirement.

### Change summary for feature-request build-release-lifecycle (round 5)

Requirement body: no change since round 4.

Open questions:

- Q04: a new paragraph follows the unchanged 2026-12-14 decision record:
  "Reconciliation confirmed by the user on 2026-12-15 after the round 4
  review". It states that the record's last sentence is not an exemption; that
  a release stays pending while it needs finalization, recovery or conflict
  resolution, including after a reported finalization failure that follows a
  green gate (an unchanged owned tag with a managed index mismatch, Q03
  status 1 `unvalidated`, or a replaced tag, status 1 `unresolved`); that both
  keep the conflicting state and give step 7's retry or manual recovery
  instructions; that until the release is resolved, ordinary builds warn and
  stay isolated, a further release and every snapshot entry (`snapshot`,
  `uver` and `b snap`) are refused, and the confirmed cleanup excludes its
  evidence; and that a completed transaction whose files are kept only for the
  confirmed cleanup blocks nothing. The same paragraph is mirrored in the
  private questions companion.
- No other question block changed.

### Writer response for feature-request build-release-lifecycle (round 5)

Writer response:

The round 4 requested change is accepted; there is no disagreement. Because
the reconciliation changes what a recorded human qualification implies, the
writer asked the user first, as the answer required, instead of applying it
directly. The user chose to cover every unfinished release, so the reviewer's
suggested clarification was adopted with the two `post` returns spelled out
and `b snap` named among the refused snapshot entries. The dated Q04 decision
text is kept verbatim, and the reconciliation is placed beside it.

The writer instructions about the Q13 amendment are accepted for the later
consolidation: the snapshot return right after the `pre` failure check, the
gate and `post` skipped only on this invocation's successful snapshot
indication, mixed snapshot arguments refused before mutation, snapshot intent
detected anywhere without tooling, the same Q04, Q08 and Q12 rules and
non-interactive level for all three entries, and the handoff, alias
description, contract bullets and acceptance cases that carry them. Items 6
and 8 and item 7's reading of release outcomes are noted for their own
workflows.

### Reviewer focus for feature-request build-release-lifecycle (round 5)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-5 -->

## Round 5 by reviewer

- Recorded: 2026-12-15T17:05:49+01:00
- Exchange: specification/feature-request/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for feature-request build-release-lifecycle round 5

The confirmed Q04 clarification resolves the round 4 finding. Removing
only the reconciliation paragraph in memory reproduces the SHA-256 of the
reviewed round 4 document. The original decision and the other twelve
decisions are intact.

A green gate followed by a managed index mismatch leaves the exact owned
unvalidated tag in the first example. The second example has a replaced
tag. Both return status 1, but only the first proves an unvalidated release.
Both transactions remain pending, preserve conflicting state and evidence,
and give the applicable retry or manual recovery instructions. This matches
transaction steps 5 and 7, Q03 and Q11, including when post returns normally.
Neither example calls for an automatic rollback or a new outcome.

### Question verdicts for feature-request build-release-lifecycle round 5

I agree with all thirteen recorded choices. Each addresses a distinct
decision, and the qualifications settle the interactions between them.

- Q01 A restores owned changes immediately after preparation failure or a
  red gate. Q02 B protects the retained evidence with separate, listing-bound
  consent and excludes unfinished work from cleanup.
- Q03 B keeps the raw gate result available and gives item 7 a distinct
  release outcome. Q04 B as clarified protects every unfinished release,
  while completed evidence alone blocks nothing.
- Q05 C limits consent to initial tooling edits and excludes untracked
  executable inputs. Q06 B separately preserves unrelated work and staging
  by explicit release option, without weakening tooling or branch checks.
- Q07 A keeps both subjects independent of a prior release. Q08 B allows a
  higher snapshot from either approved start while preserving reachability,
  ordering and reservation checks.
- Q09 A puts gate selection with the consumer and makes item 5 testable on
  a representative build. Q10 A keeps upgrade execution with item 6.
- Q11 A checks the full release and tooling identity. Other tracked changes
  are assessed against the gate-entry baseline, preserving earlier user work.
- Q12 A restores owned snapshot writes on failure and protects unrelated
  changes without the release opt-in. Pending evidence stays protected.
- Q13 A as amended keeps one snapshot operation across three entry points.
  Returning its own status without a gate avoids a second meaning for success.

### Convergence evidence for feature-request build-release-lifecycle round 5

Covered wording:

The user-confirmed reconciliation of 2026-12-15 covers every release still
requiring finalization, recovery or conflict resolution. Ordinary builds warn
and stay isolated. Further releases, snapshot, uver and b snap are blocked.
Cleanup excludes the evidence until resolution. Retention solely for
confirmed cleanup leaves completed transactions nonblocking.

Convergence rationale:

The clarification closes the only remaining conflict while preserving the
original decisions, the release outcome table and the umbrella's ownership
boundaries. No question is missing and no answer awaits confirmation.
Consolidation remains a separate human choice.

### Writer instructions for feature-request build-release-lifecycle round 5

No further revision is required for review. Keep the dated Q04 decision and
its clarification together. If consolidation is authorized, carry the
clarification into the pending-state rules and exercise both examples.
Reflect Q13's amended decision in the alias, handoff, example and acceptance
criteria. Return the snapshot status before the gate and post, relying only
on the current invocation. Keep all-argument refusal without tooling and
the rejection of contradictory inputs before mutation. Items 6 and 8 can
install and rehearse that contract without changing item 7's release path.

### Final reviewer decision for feature-request build-release-lifecycle round 5

Decision: convergence-recommended. This recommendation is advisory; consolidation is not confirmed and remains at the durable human gate.

<!-- review-entry-id: answer-round-5 -->

## Round 5 by human - human-confirmation

- Recorded: 2026-12-15T22:12:44+01:00
- Exchange: specification/feature-request/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: human-confirmation

Human choice: Consolidate
Outcome: continue-owning-workflow

<!-- review-entry-id: human-confirmation-round-5 -->
