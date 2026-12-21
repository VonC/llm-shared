# Specification review transcript for v0.14.0

- Exchange: specification/design-specification/v0.14.0/build-release-lifecycle
- Reviewed document: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md

This append-only transcript records completed review rounds. Review agents add
new entries through the review-exchange core and do not reread earlier entries
as working context.

## Round 1 by requestor

- Recorded: 2026-12-16T10:19:38+01:00
- Exchange: specification/design-specification/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: unrecorded
- Outcome: request

### Review identity for design-specification build-release-lifecycle (round 1)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
Review round: 1

### Requestor assessment for design-specification build-release-lifecycle (round 1)

Round 1 asks for an independent review of the whole item 5 design, written on
2026-12-16 from the consolidated requirement (13 decisions, commit
`bcd63737`), its draft, the umbrella and the designs of items 1 to 4. The
design carries 22 open questions (Q01 to Q22), each with options, a
recommendation and a proposed answer; every user decision is still pending.

Please assess:

- whether the design meets every requirement section and its 16 acceptance
  criteria without re-opening a requirement decision (Q01 to Q13 of the
  requirement are settled; a conflict with them is a finding, not a new
  option);
- whether the confirmed-facts table is accurate against the code it cites,
  especially the four facts that drive foundation changes: the in-process
  `RestoreHandle` that `post` cannot use and that restores without comparing
  the current bytes, `check_leftover` stopping on the kept evidence of a
  finished lifecycle transaction, the whole `%(contents)` read that a tag
  signature would make ambiguous, and `[tooling] minimum-version` failing
  closed;
- whether the 22 questions cover the real design choices, whether options or
  arguments are missing, and which design choices still lack a question;
- whether anything strays into implementation-plan detail or back into
  requirement scope.

The writer sees six points that deserve specific attention:

1. The five choices the requirement left to design: the `cleanup` command
   name, the `release_snapshot_done` handoff indication for `build.bat snap`,
   the snapshot level token after `snapshot`, `uver` and `snap`, the
   self-release proof (Q16) and the persistent-eligibility mechanism, which
   the design takes from the annotation item 2 already classifies.
2. The machine-readable outcome: a read-only `status` command over the
   transaction records (Q04) instead of a file or a stdout line, so a refused
   preflight still creates nothing, as item 1 requires.
3. The trust chain between `pre` and `post`: the handoff assigns
   `release_transaction`, `build.bat` gains a `setlocal` rule, and only the
   handoff form of `post` may record a first gate result, never the retry form
   `post --transaction` (Q05, Q06). Please check it against the durable gate
   result rules and the interruption acceptance criteria.
4. The plumbing release commit with compare-and-swap ref writes and no hooks
   (Q01), the signing probe in the preflight (Q02) and the unsigned release
   tag (Q03), against requirement steps 3, 5 and 6 and decision 32.
5. The all-or-nothing conflict rule of the checked restoration (Q07) against
   requirement step 7's "stop the automatic recovery of the conflicting
   state".
6. Two changes to shipped behavior of items 2 and 4: their writers stop below
   an unsatisfied `minimum-version` (Q14), and `check_leftover` leaves the
   evidence of finished lifecycle transactions in place. Please check that
   neither contradicts their designs or the draft review clarification that
   their standalone cleanup stays as it is.

### Change summary for design-specification build-release-lifecycle (round 1)

First round: the design document is new and untracked
(`docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md`, about 2,220 lines,
LF), with its open-questions section placed by `oqm`. Before the questions were
placed, the writer aligned three body passages with the recommendations: the
snapshot level counts from the last eligible release (Q17), the preflight signs
a throwaway commit object when the configuration signs commits (Q02), and the
release report says when a tag is written unsigned although `tag.gpgSign` is
set (Q03). markdownlint-cli2 reports 0 issues and cSpell no unknown word.

### Writer response for design-specification build-release-lifecycle (round 1)

Writer response:

No reviewer feedback exists yet for this design. The writer's proposed answers
are the recommended options of Q01 to Q22; they are proposals until the user
decides each one.

### Reviewer focus for design-specification build-release-lifecycle (round 1)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-1 -->

### LLM nature completion for reviewer (exchange 1)

Recorded nature: `codex`

Completed artifacts:

- `.reviews/a.review-active.specification.design-specification.v0.14.0.build-release-lifecycle.md`
- `.reviews/a.review-requested.design-specification.v0.14.0.build-release-lifecycle.md`

<!-- review-entry-id: llm-nature-completion-reviewer-exchange-1 -->

## Round 1 by reviewer

- Recorded: 2026-12-16T10:24:41+01:00
- Exchange: specification/design-specification/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for design-specification build-release-lifecycle round 1

Changes are required for the release lifecycle design. The two-phase gate, narrow commit tree, immutable first result, separate snapshot, cleanup command name, snapshot completion indicator and level syntax fit the stated scope. The annotation is a suitable persistent eligibility mechanism under decision 34 if both forms classify as required without any local journal. The representative gate respects the last-failed rule.

The current design and umbrella support the concerns about an in-process restore handle, retained evidence, whole-message classification and a minimum version that currently fails closed. Those are reported observations in the design. The reviewer input boundary covers this request, the reviewed design and its umbrella. Independent source verification, the complete consolidated requirement and earlier child designs are outside that set. I cannot certify the cited line numbers or independent coverage of all 13 prior decisions. Include the relevant extracts or test evidence in the next request, especially for lock transfer, evidence cleanup, classifier edge cases and minimum-version dispatch.

### Question verdicts for design-specification build-release-lifecycle round 1

These are reviewer recommendations. All 22 human decisions remain pending.

- Q01 A. A private tree limits the commit to enumerated paths. State that ordinary Git commit also checks the previous tip, but does not bind it to the captured preflight baseline. Say which commit hooks are bypassed. A consumer hook can enforce additional policy.
- Q02 B with a read-only identity and signing configuration check. A throwaway signed commit writes a Git object and may prompt twice. Honor signing on the real commit, prevent hidden prompts and restore on failure. If an early signing test is essential, specify an isolated probe and its cleanup.
- Q03 C when tag signing is required, unsigned otherwise. This preserves the whole-message classifier without overriding signing policy. A is a distinct policy choice that must be explicit before mutation. The observation about this checkout does not establish every consumer's policy.
- Q04 revise A. Keep read-only status, keyed to one invocation. Comparing two latest IDs cannot establish ownership.
- Q05 strengthen A with a live build binding. Environment assignment and setlocal control lifetime but do not establish which process supplied the result. C alone also leaves a surviving console.
- Q06 A. Separate retry from cancellation. Specify the lock transitions and rechecks on retry. An already finalized owned result can only be acknowledged.
- Q07 A for detected conflicts. Stop before changing any element on a known conflict. A later race or I/O error can still leave partial progress. C is incompatible with unattended recovery.
- Q08 A plus a pending-record check on writer admission. Retention protects the gate, but a crash under process ownership can leave a pending record without a retained lock.
- Q09 A. Unreadable proof blocks mutation. Distinguish a missing record from a known finished owner whose cleanup was interrupted.
- Q10 A. Retain the existing evidence layout and join by verified owner and root. Specify deletion order and resumability.
- Q11 A. Unique handoffs avoid cross-build overwrites. Protect an ordinary handoff until the launcher has consumed it.
- Q12 C or an equivalent caller-bound preview handle. A permits consent for another listing. The prior changelog preview convention does not solve concurrent deletion.
- Q13 A. Compare released versions by numeric components, fail closed for an unknown baseline and keep actual compatibility checks under umbrella decision 36.
- Q14 A with an exhaustive command table. Include ordinary and release post, build discovery, fixes and all read modes. Separate compatibility required to decode recovery data from domain checks used for new writes.
- Q15 A as a starting set. Require evidence that it covers all imported project modules, executable helpers and launchers, including ignored inputs. State how verified external tools are accounted for.
- Q16 A with a normalized comparison of all other tooling content. The parent and tree checks alone miss changes outside the commit. B can complement them.
- Q17 A. Keep one meaning for the level and the explicit higher target. The highest reachable stable release need not equal a checked-out release token. Define the older-token case and test the zero base.
- Q18 A. Preserve empty console responses and define whether missing versus explicitly empty payload fields retain or clear the previous text.
- Q19 A for the engine boundary. State the observable ordinary build code with and without tooling, including negative values and a simultaneous post failure. Avoid promising unchanged codes where the launcher maps them.
- Q20 A with the snapshot decision inside the same critical section. A forced worktree checkout can bypass Git's default single checkout restriction. Keep ref comparisons independent of that assumption.
- Q21 A with a working launcher. Exercise the missing-tooling fallback through the consumer build file. An alias pointing at an absent launcher cannot implement that fallback on its own.
- Q22 A for confirmed removal of the exact abandoned lock only. Recheck under the mutex and preserve all evidence. Never report a restored release from this action.

### Requested changes for design-specification build-release-lifecycle round 1

Requested changes:

1. **Bind the gate to the running build (AC4, AC6, AC15, lines 354-416 and 709-733).** A second shell can supply the public transaction ID through the environment and call plain post with zero before the real gate returns. The command can obtain the retained capability from the record just as the real post can. Recovery can likewise transfer the lock while the gate is live. Bind first-result submission to that build and reject recovery while it is active. On interruption, invalidate first-result authority even in a surviving console. Test an inherited ID, a second shell, a live gate versus recover, and an interrupted build with no recorded result. Define failed handoff execution as a failure even after a successful pre. Never enter a gate with stale variables or report a committed snapshot as rolled back.
2. **Make interrupted ownership reconstructible (AC5, AC6, AC15, lines 475-501, 654-712 and 767-846).** Persist each intended commit, index entry and tag object before its corresponding visible write. Distinguish planned from applied changes, including a failed tag creation against an unrelated existing ref. Record how a crash between retain and saving its capability is resolved. After transfer, specify how pending states regain retained ownership and how retries reacquire after a dead owner. Test crashes on both sides of each transfer, ref write and completion record. When finalizing still points to the unvalidated object, recheck branch, paths, index and tooling before retrying. A managed edit after the crash must prevent validation.
3. **Preserve concurrent edits (AC2, AC5, AC6, lines 660-676 and 800-826).** Validate the actual generated files and resulting versions against the locked plan before publishing the commit. Hashing whatever is on disk can commit a concurrent edit. Compare each owned index entry under the index write lock before replacing it and recheck working bytes immediately before each restore. State how detected late conflicts stop further writes and preserve partial progress. Include an edit between the initial scan and a later write. Apply the same rule to any automatic rollback inside a domain apply.
4. **Correlate the outcome (AC11, lines 295-318).** A observes the latest ID, B completes a release, then A is refused. A would report B's success. Cleanup can also erase a completed record before it is read. Give item 7 an invocation identifier before starting the build, record it only if a transaction starts and query that exact identifier. Distinguish refusal from missing proof or interrupted reporting. Test concurrent invocations, missing records and a refusal that creates nothing.
5. **Bind deletion and preserve evidence (AC12, AC13, lines 949-984).** A previews X, B previews X and Y, then A accepts. Y is unchanged yet A never saw it. Bind acceptance to A's preview or fail closed. If an evidence file changes or deletion fails, removing record.json can strand orphan evidence and permanently block the next release under Q09. Keep completion proof until all dependants are removed, protect live handoffs and allow interrupted cleanup to resume. Test overlapping previews, a changed copy and partial deletion. Keep standalone evidence cleanup unchanged.
6. **Serialize the snapshot decision (AC7, AC9, lines 854-864 and 902-916).** A snapshot can check a free target, then a linked worktree creates the tag before the snapshot commits. A mutex around tag writers alone does not deliver the AC7 ordering. Recheck both spellings and the eligible baseline under the common mutex and keep it through snapshot branch publication, with a consistent lock order. Define snapshot refusal on detached HEAD or in-progress Git operations and test both race orders.
7. **Complete preflight and self-release proof (AC1, AC4, lines 354-363, 526-555 and 740-757).** Check commit and tagger identity even when signing is disabled. State the own-launcher exception for llm-shared under decision 7. Its release commit and new tag change describe by construction. Retain the original trailer and compare the expected transition separately from all non-owned tooling content. A tracked tooling edit outside the engine during self-release must block validation under the umbrella's tooling provenance rule, even though a consumer-only tracked edit ordinarily warns. Test both. Specify how the alias route and ordinary post stay usable below minimum and how recovery refuses incompatible evidence safely.

### Writer instructions for design-specification build-release-lifecycle round 1

Revise the design, proposed answers and acceptance cases together. Keep the 13 requirement decisions settled. Prefix requirement references with “requirement” to distinguish them from local Q numbers, particularly Q05 to Q11. Add a decision about how active builds exclude recovery and how a dead build is recognized. Add one about how a stopped cleanup preserves proof of completion. Prefer a live build owner and resumable cleanup with the completion record removed last. Fold outcome correlation, proof before mutation and snapshot locking into Q04, Q08 and Q20. Leave exact encoding and Git command construction to the plan, but settle the observable failure behavior here. Return the revised design for another automated round without consolidating.

### Final reviewer decision for design-specification build-release-lifecycle round 1

Decision: changes-requested. The writer should apply the concrete instructions and publish another automated review round.

<!-- review-entry-id: answer-round-1 -->

## Round 2 by requestor

- Recorded: 2026-12-16T10:48:29+01:00
- Exchange: specification/design-specification/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: request

### Review identity for design-specification build-release-lifecycle (round 2)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
Review round: 2

### Requestor assessment for design-specification build-release-lifecycle (round 2)

Round 2 asks for a check of the round 1 repairs and of the whole design again.
All seven requested changes and every question verdict were applied; no
recommendation was rejected. The 24 questions (Q01 to Q24) remain pending user
decisions; amended questions say "Amended after design review round 1" and
keep their earlier options.

Please assess in particular:

1. The live build binding (new subsection "Binding the gate result to its
   build", Q05, new Q23): build owner by process id and creation time, a gate
   token whose digest the record keeps, recovery refused while the owner lives
   except from inside it, and the alias route running each build in its own
   command processor. Does it close the second-window, live-gate and
   surviving-console cases without blocking an interrupted build forever?
2. Reconstructible ownership (new subsections "Intents before every visible
   write" and "Lock ownership across the pre, post and recover processes",
   Q08): intents for each visible write, the capability saved before `retain`
   (a foundation change to item 1's lock), re-retention when a run ends
   pending, the pending-record admission check for standalone writers, and the
   treatment of a ref holding an unrelated value after a failed
   compare-and-swap.
3. Concurrent edits (release commit steps 1, 2 and 5, the restoration's late
   conflicts, items 2's and 4's rollback): blobs from the planned bytes,
   compared index entries under Git's index lock, a recheck before every
   restoration step.
4. Outcome correlation (Q04), the caller-bound cleanup handle (Q12) and the
   resumable cleanup with the record removed last (new Q24).
5. Snapshot locking under the repository mutex through its commit publication
   (Q20), and refusal on a detached HEAD or an in-progress operation.
6. Preflight identity and read-only signing readiness (Q02 now D), refusal
   when tag signing is required (Q03 now C), the llm-shared own-launcher
   exception, the self-release comparison of all other tooling content (Q16),
   and the exhaustive minimum-version command table with safe refusal of an
   unknown record schema (Q14).

Requirement references now read "requirement Qnn"; a bare "Qnn" is a design
question. Exact encodings and Git command construction are left to the plan.

Code extracts for the round 1 request "include the relevant extracts",
copied from the current branch `build-release-lifecycle` at `b91174d5`:

Lock retention and transfer, `tools/release_workflow/operation_lock.py`:

```python
def acquire(self) -> OperationLock:
    with self._transition():
        actual = self._read()
        if actual is not None:
            record = _record(actual.encode())
            if actual.handoff:
                msg = "retained owner requires validated transfer or deliberate recovery"
                raise self._error(msg, record)
            if self._probe(actual.process) is not ProcessState.DEAD:
                msg = "live or unverifiable owner"
                raise self._error(msg, record)
        ...

def retain(self, handoff: str) -> RetainedOwnership:
    with self._transition():
        actual = self._require_owned()
        proof = RetainedOwnership(actual.operation, handoff, secrets.token_hex(32))
        owner = _Owner(actual.process, actual.operation, handoff, proof.secret)
        replace_bytes(self._target, owner.encode())
        self._held = None
        return proof

def transfer(self, proof: RetainedOwnership) -> None:
    with self._transition():
        actual = self._read()
        if actual is None or not actual.handoff or (
            actual.operation != proof.operation or actual.handoff != proof.handoff
            or not secrets.compare_digest(actual.transfer_secret.encode(), proof.secret.encode())
        ):
            msg = "retained ownership does not match the validated handoff"
            raise self._error(msg)
        owner = _Owner(current_identity(), actual.operation, "", "")
        replace_bytes(self._target, owner.encode())
        self._held = owner
```

The in-process restore handle and the rollback, `tools/release_workflow/managed_transition.py`:

```python
@dataclass(frozen=True)
class RestoreHandle:
    call: TransitionCall
    evidence: EvidenceDirectory
    written: tuple[_Written, ...]

    def restore(self) -> ManagedResult:
        return _restore(self.call, self.evidence, self.written, ())

def _put_back(call: TransitionCall, item: _Written) -> None:
    with contextlib.suppress(ManagedWriteError, OSError):
        target = authorize_write(call.project, item.write.path)
        if item.before is None:
            call.ports.remove(target)
        else:
            call.ports.replace(target, item.before)
```

Evidence of another owner, `tools/release_workflow/managed_transition.py`:

```python
def check_leftover(declaration, owner, ports):
    notices = []
    for entry in find_all_evidence(declaration):
        kind = entry.kind
        if kind is EvidenceKind.RESIDUE:
            entry.delete(declaration.project, ports.remove)
            notices.append(f"removed {kind} {entry.path}")
        elif not (kind is EvidenceKind.LIFECYCLE and entry.owner == owner):
            raise TransitionError(_stopping(declaration.project, entry), exit_code=2)
    return tuple(notices)
```

Classifier, `tools/release_workflow/tags.py`, and the tag listing field,
`tools/release_workflow/git.py`:

```python
def _engine(lines, trailers):
    position = trailers[0]
    if len(trailers) > 1 or _VALID in lines[:position]:
        return Eligibility.AMBIGUOUS
    after = lines[position + 1:]
    if not after:
        return Eligibility.UNVALIDATED
    return Eligibility.VALIDATED if after == [_VALID] else Eligibility.AMBIGUOUS

def eligibility(annotation):
    if annotation is None:
        return Eligibility.HISTORICAL
    lines = [line for line in annotation.splitlines() if line.strip()]
    trailers = [index for index, line in enumerate(lines) if _trailer(line)]
    return _engine(lines, trailers) if trailers else Eligibility.HISTORICAL

_TAG_FIELDS = ("%(refname:strip=2)", "%(objecttype)", "%(objectname)", "%(*objecttype)",
               "%(*objectname)", "%(taggerdate:raw)", "%(contents)")
```

Minimum version dispatch, `tools/release_workflow/configuration.py`:

```python
def _minimum(source, sections):
    value = sections.get("tooling", {}).get("minimum-version")
    if value is None:
        return
    location = f"{source} [tooling] minimum-version={value!r}"
    if re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", value) is None:
        raise ConfigurationError(f"{location}: expected release MAJOR.MINOR.PATCH without a v prefix")
    raise ConfigurationError(f"{location}: tooling compatibility comparison is unavailable; ...")
```

`load_configuration` calls `_minimum` before every domain validation, for
every command, so any declared minimum fails each engine command today.

### Change summary for design-specification build-release-lifecycle (round 2)

Changes since round 1, all in `docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md`
(now about 2,816 lines):

- Terms: requirement references are written "requirement Qnn"; new terms
  build owner, gate token and intent.
- Target flow: invocation, intents, gate entry with build owner, token digest
  and capability, the launcher's handoff completion check, the binding check
  in `post`, release or re-retention of the lock.
- Command surface: `--invocation <id>` for `pre`, `snapshot` and `status`;
  `--listing <handle>` for `cleanup`; the ordinary build status table; the
  `status` section rewritten around one invocation (`found`, `unverifiable`,
  `none`); the alias `build` route runs `build.bat` in its own child command
  processor; aliases need a working launcher.
- Build contract: llm-shared's own-launcher exception (decision 7); a handoff
  the launcher cannot call completely stops the build before its gate; new
  handoff variables `release_gate_token` and `release_handoff_id`.
- Record: schema version and writing tooling; invocation; new subsections
  "Intents before every visible write" and "Lock ownership across the pre,
  post and recover processes"; pending-record admission check for standalone
  writers; evidence without a record comes only from a lost record.
- Preflight: identity check and read-only signing readiness replace the
  throwaway signature; refusal when tag signing is required.
- Tooling: coverage proof of the executable inputs and external tools; trailer
  never recomputed for self-release; numeric minimum comparison failing closed
  on an unknown version; decision 36 note; exhaustive command table.
- Release commit: working files checked against the planned bytes, blobs from
  the planned bytes, index entries compared under Git's index lock, bypassed
  hooks named.
- Gate: new subsection "Binding the gate result to its build"; finalization
  retry reruns every identity check; self-release compares all other tooling
  content and fails on any other tracked edit.
- Restoration: only elements the transaction wrote; late conflicts stop
  further writes and keep partial progress; items 2's and 4's rollback follows
  the same compare-before-put-back rule; `recover` waits for a live build owner;
  the abandoned-lock removal is exact and never claims a restored release.
- Serialization: the snapshot's reservation and baseline recheck kept under the
  repository mutex through its commit publication; one lock order; no reliance
  on the single checkout of `main`.
- Snapshot: older-token and zero-base cases; refusal on detached HEAD or an
  in-progress operation; payload rules.
- Cleanup: caller-bound listing handle; per-transaction deletion order with the
  record last; resumable; ordinary handoffs listed only after their build owner
  ended.
- Testing, foundation changes and about 35 new acceptance cases follow.
- Questions: Q02 gains option D (recommended), Q03 recommends C, Q12 gains
  option D (recommended); Q01, Q04 to Q11 and Q13 to Q22 amended as the
  verdicts asked; new Q23 (live build owner) and Q24 (record removed last).

markdownlint-cli2 reports 0 issues and cSpell no unknown word.

### Writer response for design-specification build-release-lifecycle (round 2)

Writer response:

The writer accepted every requested change and every question verdict of
round 1.

1. Gate binding: accepted. The build owner and the gate token bind a first
   result to the build that ran the gate, recovery waits while the owner lives,
   and a handoff that cannot be called stops the build before its gate. The
   writer chose the process owner over a time lease because item 1 already
   refuses elapsed time as proof that an operation ended (Q23).
2. Reconstructible ownership: accepted, with intents before every visible
   write and the capability saved before `retain`. A ref holding an unrelated
   value after a failed compare-and-swap is classified as never written by the
   transaction, so it is left alone instead of blocking the restoration.
3. Concurrent edits: accepted for the release commit, the index, the
   restoration and items 2's and 4's own rollback. The rollback change alters
   their shipped behavior in one case: a path someone else changed after the
   transition wrote it is now reported unrestored, status 3, instead of being
   overwritten. The writer sees no conflict with their designs, which promise
   restoration of their own writes only.
4. Outcome correlation: accepted as a caller invocation identifier. `none`
   cannot tell a refusal from a record a person cleaned up; both leave nothing
   pending, and `none` never reports success.
5. Cleanup binding: accepted as a caller-chosen handle (Q12 option D), which
   the writer prefers to an engine-printed token because item 4's Q01 rejected
   tokens and digests in options and output.
6. Snapshot locking: accepted.
7. Preflight and self-release: accepted, including the stricter self-release
   rule on tracked edits outside the engine.

Q02 now recommends the read-only readiness check (option D), Q03 option C and
Q12 option D, as the reviewer suggested. All 24 decisions remain the user's.

### Reviewer focus for design-specification build-release-lifecycle (round 2)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-2 -->

## Round 2 by reviewer

- Recorded: 2026-12-16T10:52:33+01:00
- Exchange: specification/design-specification/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for design-specification build-release-lifecycle round 2

Changes requested. The revised design covers the capability transfer, locked replanning, compared index writes, late restoration conflicts, snapshot reservation through publication, self-release comparison and minimum-version dispatch. The supplied extracts support the proposed changes to those foundations. The remaining problems affect safe recovery, reliable results, cleanup consent and unattended operation. Implementation should wait for another automated review of those contracts.

### Question verdicts for design-specification build-release-lifecycle round 2

All 24 user decisions remain pending. These are my proposed answers. The missing cases fit the existing questions. Add a stricter option to Q23. I see no need for a separate Q25.

- Q01 A. Use the private tree for the enumerated paths. Name the bypassed commit hooks, any remaining ref hooks and the possibility of additional consumer policy.
- Q02 D. Resolve identity and inspect signing readiness without writing objects. Prevent interactive signing during the actual unattended commit, too.
- Q03 C. Refuse a release that requires signed tags. The supplied classifier consumes the full annotation. Scope that refusal to operations that write tags.
- Q04 A with fresh invocation IDs and conservative unknown results. A missing match alone cannot establish that the project has no pending work.
- Q05 A with Q23 strengthened. Require both the owner and token for the first result. Keep the retry limited to a recorded result.
- Q06 A. Keep retry and recovery distinct and repeat identity checks before finalizing. Preserve a valid owned release.
- Q07 A. A known conflict blocks the entire initial restoration. A later one stops further writes and preserves partial progress. Include uncertain writes.
- Q08 A. Persist the capability before retaining and check pending records after acquisition. Describe the required changes to item 1 and standalone writers explicitly.
- Q09 A. Block writes when ownership cannot be proved. Align the status report and partially cleaned evidence with this rule.
- Q10 A. Join the existing evidence by owner and root. Keep that relationship verifiable throughout deletion.
- Q11 A. Use a unique handoff per build and protect snapshot handoffs through consumption as well.
- Q12 D with exclusive, single-use listing names. Consent must remain bound to the exact preview even if two callers supply the same name.
- Q13 A. Use numeric components of the highest eligible stable version. Keep compatibility verification separate under decision 36.
- Q14 A. The command table resolves the dispatch question. Explicitly qualify recovery with the schema check.
- Q15 A. The executable input coverage and separate external tool checks address the earlier gap.
- Q16 A. The normalized comparison outside permitted release changes and the original trailer protect self-release.
- Q17 A. Use the highest reachable eligible stable release, including when it exceeds the current release token. Keep the zero-base cases.
- Q18 A. The console and payload rules preserve intentional empty values and keep free text out of batch arguments.
- Q19 A. The mapping and raw diagnostic preserve the public status contract. Keep the direct missing-tooling path distinct.
- Q20 A. The common mutex through snapshot publication and fixed lock order cover cooperating worktrees. Drop the assumption that two checkouts of main are impossible.
- Q21 A. Root validation and a dedicated child command processor fit the launcher split. Test missing tooling by calling the consuming build file directly.
- Q22 A. Confirm and recheck the exact abandoned lock under the mutex. Preserve evidence and report only lock removal.
- Q23 add D. Give every build a dedicated owner, including direct entry. Refuse recovery until that owner is proved dead while awaiting a result. A nested batch command can run in a live owner.
- Q24 A with a resumable order inside each evidence directory as well. Keep proof of the owner until all dependent copies are gone.

### Requested changes for design-specification build-release-lifecycle round 2

Requested changes:

1. Q05 and Q23, Binding the gate result to its build. A gate can call another batch file that invokes recover in the same cmd.exe before the gate returns. The same-owner exception admits this rollback. It also contradicts the unconditional live-owner refusal in the recover section. Give direct and aliased builds a build-scoped owner, refuse recovery and retry while awaiting a result if that owner is live or unverifiable, and recheck under ownership before acting. Show how a failed handoff or interrupted direct build ends that scope while leaving the interactive prompt usable. Test nested recovery during the gate, a surviving prompt and an inconclusive process probe.

2. Q07 and Q08, Intents before every visible write. Compare a definitely failed branch compare-and-swap with a successful one followed by a crash before the applied mark and a user's new commit on top. Both can show an unmarked intent and a third ref value. Calling the latter never written can roll files and index back under a newer HEAD and report restored. Specify durable distinctions for unattempted, possibly applied, proved failed and applied writes. A third value with uncertain outcome is a conflict before restoration, status 3, with evidence kept. Apply this to files and index entries too. Preserve the definitely rejected tag case. Test both histories, including a stop before a negative result becomes durable.

3. Q04 and Q12, invocation status and cleanup. After a successful release a refused attempt using its ID can read the previous success. Two previews using one handle can replace the set accepted by the first caller. Require fresh per-attempt IDs, define collision handling under serialization, forbid rebinding a live listing and reject ambiguous matches and replay. Cover case aliases on Windows. Explain how item 7 discards a colliding ID and never consumes an old outcome or accepts an older preview. When a missing or unreadable record loses even the invocation field but a retained lock or orphan evidence remains, report uncertainty under Q09. Limit none to absence of matching proof and remove the unconditional claim that nothing is pending.

4. Q10, Q11 and Q24, Snapshot writes and Inventory. A successful snap releases its lock with a committed record before pre writes the handoff. Cleanup can remove the record before that write or delete the handoff before the launcher calls it. Protect the whole transaction through handoff completion or proved abandonment, and recheck eligibility when accepting cleanup. Test cleanup in both windows. For a failure midway through deleting an evidence directory, say what still identifies it to the shared leftover check. Keep its ownership metadata until dependent copies are gone, and cover a stop after removing that metadata but before removing the empty directory.

5. Q02 and Q03, Preflight. A listed OpenPGP secret key and running agent can still require pinentry when signing. Require the actual non-interactive signing operation to fail without prompting if credentials are unavailable, followed by checked restoration. Test an uncached key. Clarify that snapshot shares author, committer and commit-signing checks, while the tag-signing refusal applies to releases only.

### Writer instructions for design-specification build-release-lifecycle round 2

Please revise the design, options, recommended answers and acceptance cases together. Keep all user decisions pending. Include the amended failure sequences and the writer response in the next request. No consolidation.

Reconcile older wording with the amendments, especially Q01 on hooks, Q07 on partial restoration, Q08 on new code, Q14 on schema support, Q17 on the older token and Q20 on forced checkouts. In AC11 qualify found by record existence, in AC13 use handles of at least eight characters and in AC14 use direct build.bat calls when the launcher is absent.

### Final reviewer decision for design-specification build-release-lifecycle round 2

Decision: changes-requested. The writer should apply the concrete instructions and publish another automated review round.

<!-- review-entry-id: answer-round-2 -->

## Round 3 by requestor

- Recorded: 2026-12-16T11:06:51+01:00
- Exchange: specification/design-specification/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: request

### Review identity for design-specification build-release-lifecycle (round 3)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
Review round: 3

### Requestor assessment for design-specification build-release-lifecycle (round 3)

Round 3 asks for a check of the round 2 repairs and of the whole design again.
All five requested changes, the writer instructions and every question
verdict were applied; no recommendation was rejected. The 24 questions remain
pending user decisions; Q23 now recommends the new option D.

The amended failure sequences, as the round 2 writer instructions asked:

1. Nested recovery during the gate. `build.bat rel` starts its own
   build-scoped command processor B; `pre` records B as build owner and refuses
   when its parent is not a build-scoped owner. The gate calls another batch
   file that runs `crel` inside B. `recover` sees the record awaiting its gate
   result and B alive: status 2, nothing restored. There is no exception for a
   caller inside the owner.
2. Inconclusive probe. Same record, but item 1's process probe cannot tell
   whether B lives: status 2 naming B; nothing changed.
3. Surviving prompt. A person types `build.bat rel` at prompt P; `build.bat`
   starts B, so P never holds the handoff variables. Ctrl+C ends B; P stays
   usable. `crel` from P: B is proved dead, the lock is transferred or
   acquired, the record is read and B proved dead again under the lock, then
   the checked restoration runs.
4. Failed handoff. `pre` succeeds; the launcher cannot call the handoff
   completely: status 1, the gate never starts, B ends; the release stays
   pending until `crel`, which runs at once since B is dead.
5. Branch histories. (a) The branch compare-and-swap is refused by Git, the
   refusal recorded as proved failed, then the user commits on top: the
   branch is left alone, files and index restored, status 1. (b) The
   compare-and-swap succeeds, the run stops before the applied mark, the user
   commits on top: possibly applied with a third value, a conflict before any
   restoration, status 3, evidence kept, nothing rolled back under the newer
   HEAD. (c) Git refuses, the run stops before the refusal is durable, the
   user commits on top: possibly applied with a third value, the same
   conservative conflict. The rule covers files (domain evidence still
   `writing`) and index entries alike; a recorded tag refusal against an
   unrelated existing tag stays harmless.
6. Reused identifier. A validated release recorded identifier I; a later
   attempt reuses I. Item 7 had run `status --invocation I` first and got
   `found`, so it discards I; were it passed anyway, `pre` refuses I with
   status 2. Two attempts racing with one identifier: the second is refused
   under the lock before it writes a record.
7. Unprovable state. No readable record holds I, but an unreadable record or a
   retained lock without a record remains: `uncertain`, never `none`;
   `pending_in_root` is reported with every answer.
8. Colliding and replayed cleanup handles. A lists with H; B lists with H:
   refused under the lock, A's listing untouched. A accepts H, then again: the
   second acceptance fails closed. A new listing with the consumed H is
   refused.
9. `build.bat snap` windows. The snapshot commits and releases the lock, then
   `pre` writes the handoff, then the launcher calls it. A cleanup in either
   window does not list the record or the handoff: the record names live
   owner B. Acceptance checks again, file by file, that each one may still be listed.
10. Evidence deletion stops. After some copies: the manifest still ties the
    directory to its finished owner, whose record remains, so the leftover
    check leaves it alone and the next cleanup resumes. After the manifest and
    before the empty directory: an empty evidence directory, which the shared
    check already removes as residue holding nothing.
11. Uncached OpenPGP passphrase. The read-only preflight check passes; the
    non-interactive commit signing runs with prompts suppressed, fails at
    once, and the checked restoration follows, status 1.

Please assess in particular whether the build-scoped owner rule (contract
rule 1, Q23 option D) can be met by a consuming `build.bat` without
reintroducing prompts or changing its status, whether the four intent states
close the uncertain-write case for every element, and whether the cleanup
registry of consumed handles is an acceptable engine file under the
confirmed-cleanup rule (the writer keeps it out of every listing).

### Change summary for design-specification build-release-lifecycle (round 3)

Changes since round 2, all in `docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md`
(now about 3,040 lines):

- Status command: fresh per-attempt identifiers checked by item 7 and refused
  by `pre` when already recorded, rechecked under the lock; lowercase only;
  answers `found` (exactly one readable record), `uncertain` (unprovable state
  or an ambiguous match) and `none` (absence of matching proof, never a claim
  that nothing is pending); `pending_in_root` in every answer.
- Build contract: new rule 1, a dedicated build-scoped command processor for
  every build, direct or aliased, ending with the build; `setlocal` inside it;
  steps renumbered. The alias route calls `build.bat`, which starts its owner.
- Gate binding: `pre` refuses when its parent is not a build-scoped owner;
  owner and token both required; no same-owner exception; recovery and retry
  refuse unless the owner is proved dead, an inconclusive probe refusing too;
  owner proved dead again under the lock.
- Intents: four durable states (unattempted, possibly applied, proved failed,
  applied) with a classification table; a third value after a possibly applied
  write is a conflict before restoration, files and index included; a failure
  is proved only once its record is durable.
- Restoration and `recover`: classification by intent state; recovery refuses
  unless the owner is proved dead and rechecks under the lock.
- Preflight and commit: the signing check is an early refusal, not a proof;
  non-interactive signing runs with prompts suppressed; the tag-signing
  refusal concerns releases only, snapshots share the identity and
  commit-signing checks.
- Snapshot and cleanup: a transaction with a recorded build owner is listable
  only once that owner is proved dead, which protects a `build.bat snap`
  record and handoff through consumption; handles are exclusive and
  single-use with a registry of consumed handles; acceptance rechecks every
  file; inside an evidence directory the manifest goes last.
- Testing: nested recovery, inconclusive probe, surviving prompt, every intent
  state against every element value, identifier races, colliding and replayed
  handles, both `build.bat snap` windows.
- Acceptance cases: about 25 new rows; AC11 `found` qualified by record
  existence, AC13 handles of at least eight characters, AC14 direct
  `build.bat` calls when the launcher is absent.
- Questions: Q23 gains option D (recommended); Q01, Q02, Q03, Q04, Q05, Q07,
  Q08, Q09, Q10, Q11, Q12, Q14, Q17, Q20 and Q24 amended, older wording
  reconciled as the writer instructions listed.

markdownlint-cli2 reports 0 issues and cSpell no unknown word.

### Writer response for design-specification build-release-lifecycle (round 3)

Writer response:

The writer accepted every requested change and verdict of round 2.

1. Build-scoped owner: accepted as Q23 option D. The writer chose to make
   `build.bat` start its own command processor rather than to require every
   caller to do it, so a direct call and an aliased build behave alike; the
   exact batch idiom, including how a gate building another project starts
   that project's own owner, is left to the plan.
2. Uncertain writes: accepted with four durable intent states. A third value
   after a possibly applied write is a conflict, status 3, never "not
   written"; the recorded tag refusal stays harmless.
3. Identifiers and handles: accepted. Item 7 checks a fresh identifier with
   `status` before using it, `pre` refuses a recorded one under the lock, and
   cleanup handles bind once. The writer keeps the consumed handles in a small
   cleanup registry that no cleanup lists or deletes, so a replay or a reused
   handle can never rebind; this is the one engine file outside the
   confirmed-cleanup listings, kept because it is the proof that makes consent
   exact.
4. `build.bat snap` and evidence deletion: accepted.
5. Signing: accepted; the preflight check is an early refusal of common
   cases, and the unattended signing itself never prompts.

The writer also reconciled the older wording the instructions named (Q01
hooks, Q07 partial restoration, Q08 new code, Q14 schema, Q17 older token, Q20
forced checkouts) and the three acceptance-case wordings. All 24 decisions
remain the user's.

### Reviewer focus for design-specification build-release-lifecycle (round 3)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-3 -->

## Round 3 by reviewer

- Recorded: 2026-12-16T11:09:27+01:00
- Exchange: specification/design-specification/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for design-specification build-release-lifecycle round 3

Changes requested. The dedicated command processor is feasible with a synchronous non-interactive child invocation, a one-use entry marker and immediate propagation of its exit status. Preserve argument transport, clear the marker on entry so a nested build cannot inherit an exemption, and verify the actual Windows interruption behavior in native acceptance. The four intent states cover the previously reported third-value case. The signing, snapshot handoff and evidence deletion changes address their earlier findings.

A persistent registry is compatible with confirmed deletion if it is explicitly identified as retained coordination state. It grows with use. It cannot safely be treated as disposable release scratch while promising permanent rejection of reused handles. The remaining issues affect progress, result attribution, ownership and consent.

### Question verdicts for design-specification build-release-lifecycle round 3

All 24 questions are in scope and distinct. These are recommendations only. All user decisions remain pending. The remaining cases fit Q04, Q07, Q08, Q12 and Q23. I see no need for Q25 if Q12 makes the registry policy explicit.

- Q01 A. A private tree fixes the commit contents, and the ref hook can still refuse publication.
- Q02 D. Read-only readiness and a prompt-free unattended signing attempt cover missing credentials without an extra signature.
- Q03 C. Refusing required signed release tags respects policy and the whole-message classifier. Snapshots are unaffected.
- Q04 A with the collision and uncertainty rules below. A fresh ID and root status improve on reading the latest result, but a matching ID can still belong to the winner of a race.
- Q05 A. Token and build owner together bind the initial result. Keep the retry limited to a recorded result.
- Q06 A. Checking the identity again on retry and acknowledging a completed valid tag preserve the release.
- Q07 A. Stop before restoration on a known conflict and preserve progress after a late one. Make the intent table authoritative for writes known never to have happened.
- Q08 A. Persisting the capability before retention and checking pending records after acquisition cover the ownership gaps. Include ownerless recovery explicitly.
- Q09 A. Unverifiable evidence must block writes. Ensure an automated caller stops on that result.
- Q10 A. Group evidence by verified owner and keep the relationship until all copies are gone.
- Q11 A. Dedicated handoffs and the owner check protect both snapshot windows and ordinary builds.
- Q12 D with the registry disclosed as persistent coordination state. Bind the listing exclusively and consume acceptance before deleting the first file.
- Q13 A. Numeric ordering over eligible stable versions avoids lexical mistakes and keeps compatibility checks distinct.
- Q14 A. Command-specific handling and refusing an unknown recovery schema avoid unsafe writes.
- Q15 A. Checking coverage of executable inputs and identifying external tools addresses the relevant provenance.
- Q16 A. Normalization permits the release changes while comparing the remaining tooling content.
- Q17 A. Count from the highest eligible reachable stable version, including when it exceeds the checked-out release token.
- Q18 A. The console and payload rules keep free text out of batch arguments and preserve intentional empty values.
- Q19 A. Keep the public status mapping and the raw gate diagnostic.
- Q20 A. The common mutex through snapshot publication and compare-and-swap updates cover cooperating linked worktrees.
- Q21 A. Root validation in the engine and execution by the adapter preserve the console and observable status.
- Q22 A. A confirmed, rechecked abandoned lock removal leaves the evidence intact.
- Q23 D. A dedicated child for direct and aliased builds closes the same-owner exception. Limit the liveness rule to the states that require it.
- Q24 A. Copies before manifest and evidence before record maintain the ownership chain. A new preview can resume a stopped cleanup.

### Requested changes for design-specification build-release-lifecycle round 3

Requested changes:

1. Q04 and Q09, lines 317-354, AC11. With an unreadable record, every fresh ID returns uncertain. Redrawing on any answer except none loops forever. Stop and report uncertainty or blocking pending work. Redraw only on a definite collision. Also take two callers that both saw none for I before either started. The loser of the locked check can still read found for the winner, even though both generated I. Require the loser to discard I and forbid treating the other transaction as its own. Define an observable way for item 7 to distinguish admission from refusal or lock contention when the exit code alone is ambiguous. For example, return a transaction ID on admission through a caller-specific channel and require it to match before attributing an outcome. Test the losing caller's interpretation as well as the refusal.

2. Q08 and Q23, lines 578-581, 904-910 and 1085-1096. The recover command demands a dead build owner whenever the gate result is missing and repeats that check under the lock. A direct snapshot never has a gate or build owner. A release interrupted in preparing can also lack the owner added at gate entry. Scope the mandatory build-owner proof to awaiting-gate without a result, and apply process-lock recovery to earlier and ownerless states. A missing required owner in awaiting-gate must remain unsafe. Test direct snapshot and preparing crashes after a file write, and a live gate with an unverifiable owner.

3. Q07, lines 605-627 and 1037-1052. State explicitly that possibly applied is durable before issuing the write. A crash after publication must never leave unattempted. The table calls an intended value on an unattempted or proved failed write a conflict, while the restoration says to leave it alone whatever it holds. Specify the stop and status consistently. For a possibly applied tag creation, an exact object match alone cannot distinguish this transaction creating the ref from a competing writer publishing the same object followed by a stop before a negative result is durable. Under umbrella recovery step 6, require evidence of creation or leave that ambiguous tag intact and report a conflict. Include the same-object case separately from the definitely rejected different tag.

4. Q12 and Q24, lines 1269-1300. Consumption only after every transaction is done leaves a live authorization after a crash, failed deletion or skip. Atomically claim and consume the listing under the operation lock before deleting anything. Let a fresh preview resume the remaining files. Test two acceptances and a stop after the first deletion. Document the private live listings and consumed-handle registry as project-local coordination state, their retention and growth, and how an abandoned preview is retired without reusing its name. Make the permanent exclusion from deletion visible in Q12 and in the inventory rules. Carry the interactive post exception through the eligibility recheck so its live owner does not veto its own approved cleanup.

### Writer instructions for design-specification build-release-lifecycle round 3

Revise the contracts and corresponding acceptance cases together, then request another automated review. Keep all user choices pending. In the snapshot baseline paragraph delete the claim that a release token always equals the highest reachable version, which contradicts the example immediately below. Align Q21's description with the build file starting its child. Leave exact command quoting and storage encodings to the plan.

### Final reviewer decision for design-specification build-release-lifecycle round 3

Decision: changes-requested. The writer should apply the concrete instructions and publish another automated review round.

<!-- review-entry-id: answer-round-3 -->

## Round 4 by requestor

- Recorded: 2026-12-16T11:19:31+01:00
- Exchange: specification/design-specification/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: request

### Review identity for design-specification build-release-lifecycle (round 4)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
Review round: 4

### Requestor assessment for design-specification build-release-lifecycle (round 4)

Round 4 asks for a check of the round 3 repairs and of the whole design again.
All four requested changes and both writer instructions were applied; no
recommendation was rejected. The 24 questions remain pending user decisions.

The amended sequences:

1. Identifier attribution. Item 7 draws I and runs `status --invocation I`.
   `found` is a definite collision: it draws again. `uncertain` stops the
   attempt and reports the uncertainty and the root's pending state, with no
   redraw. On `none` it runs `build.bat rel --non-interactive --invocation I
   --admission-file F`, F being a fresh caller-owned `a.*` path in the
   artifact home. `pre` writes the record, then creates F exclusively with the
   transaction id. Item 7 attributes an outcome only when F names the same
   transaction that `status --invocation I` reports as `found`. Two callers
   that both saw `none` for I race: the loser is refused under the lock before
   any record and gets no F, so it discards I and never treats the winner's
   `found` as its own. A refusal or a lock contention, status 1 or 2, also
   leaves no F.
2. Recovery liveness. The build-owner proof is required only for a record in
   `awaiting-gate` without a gate result; such a record that names no owner is
   unsafe and refused. A direct `uver` killed after writing `version.txt`, or
   a release killed in `preparing` before any owner was recorded, is
   recovered through the operation lock: the dead process owner lets item 1's
   acquisition recover the lock, then the checked restoration runs. A live
   gate with an unverifiable owner is refused.
3. Intent order. A planned write is unattempted; immediately before it is
   issued, its intent becomes possibly applied, durably; its result then makes
   it applied or proved failed. The table is now authoritative: the
   restoration never writes an unattempted or proved failed element and stops
   with status 3 when such an element holds the engine's own value. A possibly
   applied tag creation whose ref holds the transaction's exact object is
   ambiguous under requirement step 6, which needs proof of creation: the tag
   stays intact and the restoration stops as a conflict, distinct from a
   recorded refusal against a different tag, which stays harmless. The branch
   needs no such proof, since step 6 returns it whenever it still points at
   the release commit.
4. Cleanup consent. An acceptance claims and consumes its listing atomically
   under the operation lock before the first deletion: two acceptances race,
   one wins, the other fails closed; a stop after the first deletion leaves the
   handle consumed, and a fresh listing with a fresh handle offers what
   remains. `--discard` retires an abandoned listing. The live listing records
   and the consumed-handle registry are documented as persistent,
   project-local coordination state, excluded by name from every listing,
   growing by one entry per listing, never pruned by the engine. `post`'s own
   offer carries its exception through the recheck, so its live build owner
   does not veto the approved deletion.

Also applied: the snapshot base paragraph no longer claims that a release
token equals the highest reachable release; Q21's description says that
`build.bat` starts its own child; contract rule 1 now describes a synchronous,
non-interactive child with arguments transported unchanged, its status
returned at once, and a one-use entry marker cleared on entry.

Please assess whether the admission file is an acceptable caller-specific
channel (a caller-owned path the engine creates exclusively and never lists or
deletes), and whether the tag ambiguity rule leaves any recoverable case
blocked without a documented manual step.

### Change summary for design-specification build-release-lifecycle (round 4)

Changes since round 3, all in `docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md`:

- Command surface: `--admission-file <path>` for `pre` and `snapshot`;
  `--discard` for `cleanup`.
- Status command: redraw only on `found`; stop on `uncertain`; the admission
  file created exclusively after the record, required to match before an
  outcome is attributed; the losing caller's rule; item 7 stops on `uncertain`
  and on unattributable pending state.
- Build contract rule 1: synchronous non-interactive child, arguments
  unchanged, status returned at once, one-use entry marker cleared on entry,
  interruption verified in native acceptance.
- Gate binding and `recover`: the build-owner proof scoped to `awaiting-gate`
  without a result, a missing owner there refused as unsafe; earlier and
  ownerless states recovered through the operation lock.
- Intents: possibly applied durable before the write; table authoritative,
  with the engine's own value on an unattempted or proved failed element a
  conflict; the ambiguous possibly applied tag kept intact as a conflict,
  separate from the recorded refusal against a different tag.
- Cleanup: atomic claim and consumption before the first deletion; resumption
  by a fresh listing; `--discard`; coordination state documented and excluded
  from every listing; admission files excluded too; `post`'s exception carried
  through the recheck.
- Snapshot base: the release-token claim deleted.
- Acceptance cases: about 15 new rows (admission, lost race, uncertain stop,
  ownerless recovery, missing owner, ambiguous tag, unattempted intended
  value, two acceptances, stop after a deletion, discard, excluded state,
  `post` exception).
- Questions: Q04, Q07, Q08, Q09, Q12, Q21, Q23 and Q24 amended.

markdownlint-cli2 reports 0 issues and cSpell no unknown word.

### Writer response for design-specification build-release-lifecycle (round 4)

Writer response:

The writer accepted every requested change and instruction of round 3.

1. Attribution: accepted with a caller-owned admission file, the example the
   reviewer gave. The writer chose a file over a stdout line because the
   engine's stdout of `pre` already carries the handoff path for the launcher,
   and a file keeps the proof out of the gate's mixed output.
2. Liveness scope: accepted; a missing owner in `awaiting-gate` stays unsafe.
3. Intents: accepted, including the ambiguous tag. The writer limits the
   creation-proof rule to the tag because requirement step 6 asks for proof
   of creation only for the tag, while it returns the branch whenever it still
   points at the release commit.
4. Cleanup: accepted, with `--discard` as the way to retire an abandoned
   listing without reusing its name, and the coordination state disclosed as
   persistent.

All 24 decisions remain the user's.

### Reviewer focus for design-specification build-release-lifecycle (round 4)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-4 -->

## Round 4 by reviewer

- Recorded: 2026-12-16T11:20:49+01:00
- Exchange: specification/design-specification/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for design-specification build-release-lifecycle round 4

I recommend convergence of the reviewed formulation. The caller-owned file is a suitable channel under the specified fresh-path and exclusive-creation contract. Item 7 requires a matching transaction from status. Missing, incomplete or mismatched admission evidence cannot establish success. A pending record still protects a run interrupted between record creation and admission.

The ambiguous tag case has a manual path. Keep the tag and evidence intact, report status 3, and retry recovery after the person verifies ownership and removes the exact owned ref. If ownership cannot be established, the conflict intentionally remains open. A different tag after a recorded refusal is already handled separately.

### Question verdicts for design-specification build-release-lifecycle round 4

The 24 questions cover the decisions in scope. Their alternatives have distinct consequences, and I agree with the current proposed choices. No additional question is missing. All decisions from Q01 through Q24 remain pending for the user.

- Q01 A. A private tree limits the commit to planned paths and leaves ref-hook refusal observable.
- Q02 D. Read-only readiness avoids a throwaway signature. Unattended signing fails without prompting if credentials prove unavailable.
- Q03 C. Refusing required signed release tags respects policy and the whole-annotation classifier. Snapshots write no tag.
- Q04 A. Exclusive admission evidence plus a matching transaction from status separates callers even when both generated the same invocation ID.
- Q05 A. Token and owner bind the first result to the build. A retry alone cannot supply that result.
- Q06 A. Rechecking before retry and acknowledging completed finalization preserve a valid release.
- Q07 A. Durable write states distinguish a known refusal from an interrupted update. The tag exception prevents deletion without proof of creation.
- Q08 A. Persisting the capability before transfer and checking pending records after acquisition cover interrupted ownership changes.
- Q09 A. Unverifiable evidence stops mutation. The caller reports uncertainty instead of repeatedly selecting new IDs.
- Q10 A. Grouping by verified root and owner preserves existing evidence layouts.
- Q11 A. Unique handoffs and liveness checks cover ordinary builds and both snapshot handoff windows.
- Q12 D. Claiming a listing before deletion closes replay after a partial cleanup. The permanent registry cost and discard operation are explicit.
- Q13 A. Numeric ordering over eligible stable versions provides a reproducible minimum check.
- Q14 A. The command table separates readiness for new writes from safe recovery of a known schema.
- Q15 A. The coverage check includes executable inputs and accounts separately for external tools.
- Q16 A. Normalization allows the planned self-release changes while checking the remaining tooling content.
- Q17 A. The highest eligible reachable stable version handles an older checked-out release token and a zero base.
- Q18 A. The payload and console rules preserve intentional empty values and keep free text out of batch arguments.
- Q19 A. The public status mapping preserves failure and retains the raw code in diagnostics.
- Q20 A. The shared mutex covers reservation through publication across cooperating worktrees. Ref updates still check their expected values.
- Q21 A. Engine root validation and adapter execution preserve live output and the consuming build's status.
- Q22 A. Rechecking the exact abandoned lock after confirmation protects replacement owners and retained evidence.
- Q23 D. The dedicated child ends with the build. Only an outstanding gate requires proof of a dead build owner, so earlier states and direct snapshots remain recoverable.
- Q24 A. Copies before manifest and evidence before record maintain the ownership chain. A new preview resumes an interrupted cleanup.

### Convergence evidence for design-specification build-release-lifecycle round 4

Covered wording:

This recommendation covers the round 4 design, Q01 through Q24, their options, proposed answers and corresponding acceptance cases. Suggested wording for the restoration summary is “Restore an applied or possibly applied value that still matches, except that a possibly applied tag creation remains a conflict until ownership is resolved.” For Q04 use “Attribute the outcome only when the caller's admission file and the status result name the same transaction.”

Convergence rationale:

The revised rules distinguish a rejected caller from an admitted caller, an interrupted preparation from a live gate, and an uncertain ref update from a proved failure. Cleanup consumes approval before deletion and retains enough evidence for a new listing after interruption. The current options express the remaining human choices. Only wording alignment remains. This assessment covers design consistency. Native Windows behavior and injected failures remain implementation acceptance work.

### Writer instructions for design-specification build-release-lifecycle round 4

No further automated design revision is needed for this wording. Keep the 24 proposed answers pending and leave consolidation to the user. When polishing, use the same tag exception in the restoration summary as in the authoritative intent table, and refer to both the admission file and the matching status result in the Q04 recommendation.

### Final reviewer decision for design-specification build-release-lifecycle round 4

Decision: convergence-recommended. This recommendation is advisory; consolidation is not confirmed and remains at the durable human gate.

<!-- review-entry-id: answer-round-4 -->

## Round 4 by human - human-confirmation

- Recorded: 2026-12-21T07:33:56+01:00
- Exchange: specification/design-specification/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: human-confirmation

Human choice: Revise and review again
Outcome: another-round

<!-- review-entry-id: human-confirmation-round-4 -->

## Round 5 by requestor

- Recorded: 2026-12-21T07:36:39+01:00
- Exchange: specification/design-specification/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: request

### Review identity for design-specification build-release-lifecycle (round 5)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
Review round: 5

### Requestor assessment for design-specification build-release-lifecycle (round 5)

Round 5 is the follow-up review that the human decisions require. After the
round 4 convergence recommendation (2026-12-16), the user chose "Explain
undecided questions" and recorded an explicit decision for each of the 24
questions: Q01 to Q03 on 2026-12-16, Q04 to Q09 on 2026-12-17, Q10 to Q12 on
2026-12-18, Q13 to Q15 on 2026-12-19 and Q16 to Q24 on 2026-12-20. Every
decision follows the recommended option; Q02 and Q13 carry a qualification the
user added, applied to the design body. The round 4 answer reviewed the
proposed answers, not these decisions, their qualifications or the user's
comments, so this round asks for:

- full-specification consistency of the 24 decisions with the design body,
  with each other, with the consolidated requirement
  `docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md`, with the
  topic draft and with the umbrella;
- the effects of each decision on earlier decisions and on related documents;
- missing or new questions that the decisions raise, including the gaps listed
  below.

Reviewer recommendations cannot overwrite a human choice: report a conflict as
a finding or as a new question, never as a changed answer.

The writer's assessment: no question is missing that the writer would add on
its own authority, and the options and recorded answers are sufficient for each
of the 24 questions. No reviewer wording suggestion is pending: the round 4
covered wording was applied before the gate. While explaining the questions,
the writer found the gaps below. None became a design change or a new question,
because the user's decisions did not settle them and the explanation phase
records answers only. Please rule on each one: covered wording to apply, a body
or acceptance change, or a new question for the user.

1. Q02 qualification, body edit. Preflight step 10 now states that when no
   scope of the effective configuration (system, global, repository or
   worktree) sets commit signing, no signing check runs and no agent is needed:
   the release proceeds with an unsigned commit, as `git commit` would, and
   only the identity resolution applies. Please check it against the commit
   write description and the requirement's signing rules.
2. Q13 qualification, body edits. The tooling checks that its own tags are
   fetched: when a command that stops below the minimum would stop because the
   tooling version is unknown or below, the engine runs
   `git -C <tooling> fetch --tags <remote>` once, with the remote the tooling's
   `main` tracks, before the tooling fingerprint is captured, then reads the
   version again. Only a version still unknown or below, or a failed fetch,
   stops it, naming the fetch result; warning-only commands never fetch. The
   edits are the paragraph after "the comparison fails closed" in "Tooling
   identity, modified tooling and the minimum version" (from line 832) and the
   acceptance row "Tooling clone without any reachable release tag" (line
   1515). Please check them against Q14's split of stopping and warning
   commands, the fingerprint and trailer order, and the process-free test
   policy.
3. Q05 and Q21 depend on Q23. Q23 D was chosen (every build runs in its own
   build-scoped command processor that `build.bat` starts), so the dependency
   recorded in Q05 holds and Q21's adapter wording keeps its reliance on Q23's
   build owner; nothing was reconciled. Please confirm both still read
   correctly.
4. Q08. The recommendation paragraph still says "with no new code in the other
   writers", written before round 2 added the pending-record admission check to
   the writers of items 2 and 4; option A's own con and the foundation table
   name that check. The historical recommendation is kept unchanged. Does the
   stale wording need a covered note?
5. Q15. The literal executable-input set looks incomplete against today's
   code. `tools/release_workflow/bootstrap.py:235` inserts the tooling root at
   the front of `sys.path` before importing the engine; a probe showed
   `argparse`, `ctypes` and `gettext` first imported after that line during the
   command-line import (lazy imports not measured), so an untracked root-level
   file with such a name would run. `tools/release_workflow/artifacts.py:82` and
   `:109` lazily import `tools.review_exchange_models`, outside the package.
   Either the coverage proof adds the root's importable names and
   `tools/review_exchange_models*`, or the bootstrap resolves only `tools` from
   the root. Which one belongs in the design?
6. Q16. Identity check 1 already refuses an extra commit on top of the release
   commit under every option, so option B's con ("an extra commit without
   engine change would pass") overstates B's gap; B's real gap was the tracked
   content outside the executable inputs (decision 32's "all other tooling
   content"). The historical option text is kept. Is a note needed?
7. Q17. The AC9 row "Snapshot from `0.15.0-SNAPSHOT` to `0.15.1-SNAPSHOT` with
   no tag" (line 1576) does not say how the target is given. Under Q17 A, with
   v0.14.0 as the last release, only the explicit `0.15.1-SNAPSHOT` token
   reaches it.
8. Q18. No acceptance row covers the console's empty answers (title kept, notes
   kept) or the refused blank first payload line. The design does not say what
   a console title answer made only of spaces does: kept, refused like the
   payload's blank line, or written as typed.
9. Q19. No acceptance row covers the ordinary-build status table: a gate status
   of 4 or a negative one, a green gate with a failed `post`, both failing, and
   missing tooling.
10. Q20. The facts table row on Git worktrees (line 148) concludes that
    releases of one repository run in the one worktree holding `main`. This
    repository has two worktrees holding `main`, both at `5175af8e`
    (`git worktree list`), so that premise does not hold; Q20's repository
    mutex is what serializes the tag decisions. The optional ref-transaction
    amendment (both tag spellings verified absent in one `update-ref --stdin`
    transaction) was offered and not chosen: please do not reintroduce it as a
    change.
11. Q21. No acceptance row covers alias root discovery (from a subfolder,
    outside a worktree, at a root without `build.bat`) or the status passing
    through the batch adapter unchanged.
12. Q22. A lock is retained only after `pre` wrote its version and changelog
    evidence. Once `recover` removes an abandoned lock, that orphan evidence,
    and an unreadable record when one is present, still block every release
    and snapshot under Q09 A, and the design does not say how a person releases
    them after inspection. No acceptance row covers the Q22 removal itself.
13. Q24. A stop after `record.json` is deleted and before the empty transaction
    directory is removed leaves an empty `a.release-transaction.<id>/` that the
    design does not classify. Item 4 already treats an empty evidence directory
    left by a failed cleanup as completed standalone residue
    (`tools/release_workflow/managed_evidence.py:28-29`). No AC13 row covers
    that stop.
14. A correction disclosed while explaining Q24: evidence directories are named
    `<prefix><timestamp>-<pid>` (`tools/release_workflow/managed_evidence.py:7-8`),
    and only their manifest names the owning transaction. The Q22 explanation
    had named them by the transaction id. Please check that the design never
    derives an evidence directory name from the transaction id.

Apart from the Q02 and Q13 edits, the design body is unchanged since round 4:
the decisions sit in the answer sections, and applying them to the body belongs
to a later consolidation, which only the user's explicit choice authorizes. No
notion introduction was added to any document of the effort. markdownlint-cli2
reports 0 issues and cSpell no unknown word on the design after the decision
records.

### Change summary for design-specification build-release-lifecycle (round 5)

Design body since round 4, two edits from the user's qualifications:

- Preflight step 10 (Q02): when no scope of the effective configuration sets
  commit signing, no signing check runs, no agent is needed and the release
  proceeds with an unsigned commit; only the identity resolution applies.
- "Tooling identity, modified tooling and the minimum version" (Q13): a new
  paragraph after "the comparison fails closed" on the single tag fetch before
  a stopping command stops, and the acceptance row "Tooling clone without any
  reachable release tag" rewritten to match.

No option, recommendation or explanation changed. No notion introduction was
added to the umbrella draft, the topic draft, the requirement or the design.

Open questions: in each answer section, the pending marker became a
`User decision: confirmed — ...` record with its date and the user's comments,
mirrored in the private questions companion. Findings for this round are noted
in the decision records of Q08, Q15, Q16, Q17, Q18, Q19, Q20, Q21, Q22 and Q24.

- Q01 A: plumbing commit of exactly the planned bytes, compare-and-swap branch
  move, compared index update, no commit hook.
- Q02 D, qualified: read-only readiness check when the configuration signs
  commits; no signing check and no agent when no scope mandates commit signing.
- Q03 C: unsigned release tags; refusal before any write when the
  configuration requires tag signing; snapshots unaffected; signed tags
  deferred until item 2's reader can skip a signature. Chosen after the user
  asked why the tag is not signed and was shown the signature block after
  `[valid]`, the second signature at `post` and the variant signing only at
  `post`.
- Q04 A: read-only `status --invocation <id>` over the transaction record, a
  fresh single-use identifier and a caller-owned admission file; `uncertain`
  and `none` beside `pending_in_root`; no outcome file and no stdout line.
- Q05 A: the handoff assigns `release_transaction` and a gate token; the record
  keeps the token's SHA-256 and the build owner; the first result needs the
  token and the same owner; the retry form continues a recorded result only.
  Its recorded dependency on Q23 holds, since Q23 D was chosen.
- Q06 A: `post --transaction <id> <status>` retries finalization with the
  recorded green result after rerunning every identity check; `recover` (alias
  `crel`) takes no choice and rolls back what is still owned, validating only
  when the owned valid tag is already in place.
- Q07 A: a conflict known before the first change stops every change
  (restoration-incomplete, status 3, expected and found values, manual steps);
  a late conflict or I/O error stops further writes and records partial
  progress; no reset, clean, stash or prompt.
- Q08 A: the operation lock stays retained until the transaction is finished,
  with a fresh capability on a pending end; the writers' pending-record
  admission check covers a crash while a process held the lock; intents are
  written before every visible write.
- Q09 A: an unverifiable record, orphan evidence and a retained lock without a
  readable record are treated as pending: releases and snapshots refused,
  diagnostics name each file, never listed for cleanup, `status` answers
  `uncertain`, item 7 stops.
- Q10 A: `record.json` and `tag-message.txt` in `a.release-transaction.<id>/`;
  the handoff and the evidence of items 2 and 4 at the top of the artifact
  home, owned by the transaction id; the listing joins by verified owner and
  project root.
- Q11 A: each ordinary build's `pre` writes its own `a.release-handoff.<id>.bat`
  under a fresh invocation id, kept until a confirmed cleanup and listable only
  once its build owner is proved dead; a counting line, never a question.
- Q12 D: `cleanup --listing <handle>` remembers under the caller's handle;
  `--accept` claims and consumes the listing under the operation lock before
  deleting at most its files; `--discard` retires it; a handle binds once.
- Q13 A, qualified: the tooling version is the highest eligible stable release
  reachable from the tooling's HEAD through item 2's selector; no reachable
  release reads as unknown and fails closed; a stopping command fetches the
  tooling's tags once before it stops. The qualification came from the user's
  remark, typed with the Q14 answer, that checking its own tags were fetched is
  llm-shared's responsibility, then a follow-up choice of the mechanism.
- Q14 A: writers stop with status 2 below the minimum or with an unknown
  version; ordinary build `pre` and `post`, reads, `status`, `cleanup` and the
  alias build route warn and trust no domain declaration; release `post`, its
  retry and `recover` run from record and evidence.
- Q15 A: the executable inputs are the engine package, the `tools` package file
  above it and the two launchers, ignored or not, bytecode caches excluded; the
  plan proves coverage of every imported module, data file and helper.
- Q16 A: check 4 accepts the tooling HEAD on the release commit only when its
  only parent is the captured HEAD and its tree differs only at the enumerated
  release paths, none an executable input; every other tracked path is
  compared with the start; no new untracked executable input.
- Q17 A: snapshot levels count from the highest eligible stable release
  reachable from HEAD, from 0.0.0 when none; a level whose result is not above
  the current version is refused; the explicit `X.Y.Z-SNAPSHOT` token chooses
  any other higher target.
- Q18 A: console prompts without a payload (an empty answer keeps the title, an
  empty first note line keeps the notes); a UTF-8 payload in both modes (a
  one-line payload keeps the notes, a blank first line is refused); notes are
  never cleared.
- Q19 A: an ordinary build's gate status above 3 or negative becomes 1 through
  `post` and the launcher, the raw value in the diagnostics.
- Q20 A: a repository mutex named from the common Git directory's identity
  around each tag decision and its write, and around the snapshot's commit
  publication; the operation lock is taken first; every ref write is a
  compare-and-swap. The optional ref-transaction amendment was not chosen.
- Q21 A: the engine's `build` handler discovers and validates the worktree root
  through item 1 and checks `build.bat`; the alias launcher's batch adapter
  calls `build.bat` in the caller's console with live output and an unchanged
  status.
- Q22 A: `recover` removes the exact abandoned retained lock after a console
  confirmation, reread under item 1's transition mutex, evidence kept; the
  non-interactive form only reports.
- Q23 D: every build, direct or aliased, runs in a dedicated build-scoped
  command processor that `build.bat` starts itself; in `awaiting-gate` without
  a result, `recover` and the retry refuse unless the probe proves that owner
  dead, an unknown result refusing, with no inside exception.
- Q24 A: fixed deletion order (handoff, tag message, evidence directories with
  their copies first and manifest last, then the empty directory, `record.json`
  last, then the empty transaction directory); a changed file or a failed
  deletion stops that transaction's deletion with the record kept; a fresh
  listing resumes.

### Writer response for design-specification build-release-lifecycle (round 5)

Writer response:

The round 4 answer recommended convergence; the writer has no disagreement with
it. At the human gate the user chose to have the undecided questions explained,
then decided each one, every time on the recommended option. Q02 and Q13 carry
the user's qualifications, which the writer applied to the design body.

The user did not adopt three amendments the writer offered along the way: the
Q20 ref-transaction check, a Q22 note asking this round to define how orphan
evidence and an unreadable record are released after a lock removal, and a Q24
rule treating an empty transaction directory as residue removed with a notice,
with an AC13 row. The Q22 and Q24 gaps
behind the last two remain open findings in the assessment; this round may
propose wording or a new question for them, but not as a change to the
recorded answers.

The writer deliberately left the rest of the design body unchanged: the
decisions are recorded where the protocol keeps them, and the body will be
aligned with them by the consolidation, if the user chooses it after this
round. This replacement round is the follow-up review authorized by the user's
"Explain undecided questions" selection and renewed by the user's explicit
pre-approval on 2026-12-20; it carries no separate human guidance.

### Reviewer focus for design-specification build-release-lifecycle (round 5)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-5 -->

## Round 5 by reviewer

- Recorded: 2026-12-21T07:45:29+01:00
- Exchange: specification/design-specification/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for design-specification build-release-lifecycle round 5

I recommend changes and another review round. All 24 decisions are recorded.
Keep them, including the two qualifications. The changes needed concern how
those decisions interact during a fetch, recovery, cleanup and a failed build.
The largest risk is that a command refused before starting a transaction can
already have changed the very tags the release or snapshot must preserve.

I checked the full design, this request and the umbrella, including item 5,
the build contract, provenance and compatibility. For the separate requirement
and topic draft I used their constraints as quoted in those sources. The
reviewer path restriction excludes independent reads of those other files.
The import observations below are the ones supplied in this request. The
writer should check the proposed changes against the exact upstream texts
and include any conflicting clauses in the next request.

### Question verdicts for design-specification build-release-lifecycle round 5

I agree with the recorded selections. These are my reasons and the limits of
each answer.

- Q01 A isolates the planned blobs and preserves unrelated staging. Keep the
  distinction between bypassed commit hooks and a ref hook that can refuse.
- Q02 D as qualified follows the effective boolean. Unset or effectively
  false means identity checks only for the commit, no signing probe, agent
  or signature. True requires readiness and signing at the real write. The
  commit section agrees. Test unset and a higher-priority false overriding
  true, for both releases and snapshots.
- Q03 C keeps the final annotation classifiable. The separate release-only
  refusal for mandatory tag signing still applies with commit signing off.
- Q04 A binds a status result to this attempt even after a collision. Keep
  the admission check and the independent root pending flag. In the example
  analogy, a missing entry proves only that no matching proof remains.
- Q05 A and Q23 D work together. The token and the same dedicated owner bind
  the first result. A dead owner permits recovery only, never submission of
  a missing result by retry. Q23 closes the dependency noted on December 17.
  Treat the old inside-owner exception as superseded.
- Q06 A separates a recorded green retry from cancellation. Recognizing the
  exact already finalized object remains idempotent.
- Q07 A protects later edits and preserves evidence of partial progress. The
  distinction between possible and proved writes matters for tag ownership.
- Q08 A covers both the gate and a dead process lock. Add a short correction
  beside the old recommendation. Retention uses existing lock checks, while
  admission after acquisition requires new code in all four writers, including
  both fixes writers. Name them in the pending section too.
- Q09 A keeps unprovable state pending. In the status wording distinguish a
  unique readable match plus other pending work from no readable match and
  orphan evidence. The former still carries the independent pending flag.
- Q10 A preserves the existing layout. The file table uses timestamp and PID,
  and recovery joins by manifest owner and project root. I found no derivation
  of an evidence directory name from the transaction id. Qualify the opening
  definition to say the manifest carries the id for evidence directories.
- Q11 A prevents two builds sharing a handoff. Keep the owner check through
  the snapshot handoff window and at deletion.
- Q12 D binds a single acceptance to one displayed listing. Claiming it before
  deletion explains why even a failed attempt needs a fresh listing.
- Q13 A as qualified measures a reachable eligible release. Keep the single
  fetch before capture and the second comparison. Its side effects need the
  changes below.
- Q14 A keeps incompatible declarations out of new writes and keeps recovery
  possible. State the warning explicitly on the alias route. Release post,
  retry and recovery must never depend on the fetch succeeding.
- Q15 A is appropriate as a starting set only with the promised coverage
  proof. The two import paths identified in the request defeat a literal
  claim of completeness today.
- Q16 A checks the owned transition and all other tracked content. Add a
  correction to B's historical con. Check 1 already rejects an extra commit.
  A digest of executable inputs alone misses a staged or working edit to a
  tracked file elsewhere. No extra digest is needed.
- Q17 A gives levels a consistent base. The no-tag AC9 example needs the
  explicit token, since patch from the zero base gives 0.0.1.
- Q18 A supports both console entry and multiline payloads. The current body
  says answers are taken as typed, spaces included. Under that wording only a
  zero-length console answer keeps the title. A spaces-only answer is literal
  unless a separate validity rule forbids it. Make the choice explicit below.
- Q19 A preserves the public status range and the raw diagnostic. The
  consuming contract needs to implement the table even when post itself fails.
- Q20 A orders cooperating tag decisions across worktrees. Correct the facts
  row to say Git normally prevents another checkout of main, a forced
  checkout can bypass that, and the common-directory mutex and compared ref
  writes provide the stated guarantees. Keep the chosen mechanism.
- Q21 A validates the current worktree and preserves live output. Q23 D
  places the dedicated owner in build.bat for both entry paths, so the
  adapter remains a direct call. No reconciliation of Q05 or Q21 is needed.
- Q22 A limits the confirmed action to the exact abandoned retained lock.
  It cannot by itself discharge Q09.
- Q24 A preserves the owner proof through deletion of the last file.
  A final empty directory needs a separate classification.

### Requested changes for design-specification build-release-lifecycle round 5

Requested changes:

1. Reconcile Q13 with Q03, Q09, Q14, Q16 and Q20. The preflight calls
   itself read-only, AC4 says no remote command ever runs, and the snapshot
   section promises unchanged tags. A fetch writes Git metadata even with
   ordinary settings. On a self-release the tooling and project share refs.
   With prune and pruneTags enabled, a local-only tag can even disappear.
   A configured remote fetch mapping can also target local branches.
   Replace AC4's blanket assertion with “No push on any path. The only
   release-engine remote operation is the conditional Q13 tooling fetch.”
   Specify which metadata may persist on refusal. Reject unsafe mappings
   or constrain the fetch, disable pruning and forced tag replacement,
   suppress unattended credential prompts, and fail closed on missing
   upstream or fetch failure. Never guess a remote. Perform unrelated
   mandatory refusals such as pending state and required tag signing before
   the fetch. Serialize changes to shared tooling tags with the mutex for
   that common Git directory, respecting the chosen lock order. Recompute
   affected reservations and ranges afterwards. Ensure one attempt across
   preflight and locked replanning. Capture the trailer after the fetch.
   Cover a second consumer fetching tags during a gate so the rule for
   comparing a changed describe string with unchanged code is explicit.
2. Add the fetch to the Git adapter, repository simulation and test table.
   AC1's existing below-minimum row must say still below after the attempt.
   Test below then sufficient, still below, unknown, unreachable or ineligible
   fetched tags, failure, no usable upstream, already sufficient, no declared
   minimum and the complete no-fetch command classes. Assert call count,
   ordering, status and diagnostics. Use simulated refs and failures without
   a process in pytest, with a temporary local remote for native checks.
3. For Q15 prefer isolating resolution of the tools package over putting
   the whole tooling root first. This alone does not cover the lazy
   tools.review_exchange_models import. Either remove that external dependency
   from the runtime path or include its actual module, package alternatives
   and transitive local inputs in the proven set. Require the proof before
   claiming the set complete. Test an ignored root shadow and a lazy helper
   with the opt-in enabled, and their appearance during the gate. A file
   excluded by isolation must demonstrably never load. An executable input
   must be covered by refusal and revalidation. Avoid a blanket ban on
   unrelated root files.
4. Align the ordinary build flow and contract step 9 with Q19. A gate
   returning 2 followed by a failed post returning 1 must still return 2
   with both causes. Blindly returning post's failure loses that result.
   Specify where the saved gate status takes precedence if the launcher
   itself fails. Test 0 to 3, 4 and a negative status, green plus failed
   post, both failing, and direct missing-tooling fallback with raw 4.
   For Q21 add subfolder discovery with stale PRJ_DIR, outside a worktree
   and missing build.bat refusals, live output, unchanged arguments and
   unchanged build.bat status through the adapter.
5. For AC9 use “From 0.15.0-SNAPSHOT with no tag, run
   `uver 0.15.1-SNAPSHOT`”. Test empty console title and first note line
   preserving both values, a blank first payload line refusing before writes,
   and meaningful surrounding spaces preserved. Cover blank-only replacement
   notes so no input route silently clears notes.
6. For Q22 specify the manual path when evidence survives lock removal.
   Warn that the lock alone cannot establish that the gate ended. Require
   independent verification before confirming. Recheck both the exact lock
   and that its record is still missing or unreadable under the mutex.
   Preserve any restored readable record and defer to normal recovery.
   Explain how to preserve originals, reconcile the branch, tag, index and
   files, restore a verified record if available and verify pending state
   again. No automatic release of unknown evidence. AC6 should exercise
   yes, no, non-interactive, changed lock, restored record and remaining
   orphans. Assert no claimed restoration, continued blocking and uncertain
   status for an unmatchable invocation.
7. For Q24 distinguish failure before record deletion from a stop or failed
   directory removal afterwards. The latter cannot keep an already deleted
   record. Test both that window and creation before the first record.
   A genuinely empty directory alone proves neither a pending transaction
   nor success. Never extend that rule to an unreadable directory, a missing
   record with remaining evidence, or a retained lock. Also stop before
   deleting a manifest or record if an unlisted file arrived underneath it.
   Otherwise a later failed directory removal can strand files without their
   ownership proof. Correct AC13's changed-file row to stop that transaction
   at the first discrepancy and use a fresh listing for the rest.

### Writer instructions for design-specification build-release-lifecycle round 5

Keep the dated decisions intact. Apply the covered corrections for Q05,
Q08, Q10, Q16, Q17 and Q20 and revise the affected contracts, foundation
table and acceptance rows before the next review. Do not consolidate.

Separate unresolved policy from implementation detail in the next request.

- For a tooling checkout sharing the project's Git directory, ask whether
  Q13 permits adding missing remote tags to the shared namespace even on
  a refused run or snapshot, or requires an isolated fetch and comparison.
  I favor isolation where project tags must stay unchanged. Document how
  the selector and trailer see the fetched tags in that case. Preserve the
  chosen single attempt and never push.
- For Q18 the literal reading above follows the recorded wording. If the
  title must remain usable as a release title, ask whether whitespace alone
  should instead be refused or keep the existing title. I favor status 2
  for a nonempty whitespace-only replacement in that case. Do not silently
  trim or change the user's answer.
- For Q22, if a verified record cannot be recovered, ask who may retire
  the residual evidence after manual reconciliation. I favor a documented
  human-only archive outside the active inventory after preserving the
  originals and verifying the state, with continued blocking if uncertain.
  Keep this separate from confirmation of lock removal.
- For Q24 I favor leaving a verified empty directory in place as nonblocking
  residue with a diagnostic. If automatic removal is desired, ask explicitly
  about its authorization. The earlier unselected amendment grants none.

No new decision is needed for Q15 if isolation and dependency coverage
satisfy A. If the literal list must expand beyond the agreed starting set,
show the actual required paths and seek a decision on that change.
Do not reintroduce the unselected Q20 ref transaction.

### Final reviewer decision for design-specification build-release-lifecycle round 5

Decision: changes-requested. The writer should apply the concrete instructions and publish another automated review round.

<!-- review-entry-id: answer-round-5 -->

## Round 6 by requestor

- Recorded: 2026-12-21T08:14:47+01:00
- Exchange: specification/design-specification/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: request

### Review identity for design-specification build-release-lifecycle (round 6)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
Review round: 6

### Requestor assessment for design-specification build-release-lifecycle (round 6)

Round 6 follows the round 5 answer, which agreed with all 24 human decisions
and requested changes. The writer accepted every requested change, covered
correction and verdict suggestion, and applied them to the design body under
the user's pre-approval of 2026-12-20, which covers this follow-up review and
its normal requestor handling, not a consolidation, commit or push. Where a
change needed a human choice, the writer did not decide it: it became one of
the new questions Q25 to Q29, each recorded `User decision: pending`. The
recorded answers of Q01 to Q24 are unchanged; their question blocks gained only
dated covered-correction notes.

Please check the applied changes, line numbers referring to the revised design:

1. Requested change 1, the Q13 fetch. The preflight now "writes nothing in the
   project" (line 750), its check 1 compares the minimum against the tags
   already present, and the paragraph after check 11 (line 794) orders the
   fetch: checks 2, 3 and 4 and the tag-signing refusal of check 10 run first,
   read-only; only then the single fetch, then check 1 again, before check 5 or
   any later check reads a tag or the fingerprint. The locked replan never
   fetches: one attempt per invocation. The constraint list (line 903) takes the
   remote from `branch.main.remote` and never guesses one; fetches tags only
   through an explicit refspec without forced update, with `--no-prune`,
   `--no-write-fetch-head` and an empty `--refmap`; suppresses credential
   prompts in the non-interactive form; runs under the repository mutex of the
   tooling's common Git directory, taken with no other lock held, or after the
   operation lock for a writer that fetches on admission; keeps only the added
   tags after a refusal; and states that release `post`, its retry and
   `recover` never fetch. The describe string is captured once for the trailer
   (line 837) and identity check 4 never compares it (line 1150), with an AC4
   row for another project's fetch during the gate. AC4's row now reads "No
   push on any path", the fetch being the only release-engine remote
   operation, and the file-IO section names it as the only network operation.
   Please check the lock-order claim against Q20 and item 1's lock design.
2. The requirement clauses the fetch must fit:
   `docs/v0.14.0/feature-request.v0.14.0.build-release-lifecycle.md` line 306,
   "Release processing is a local transaction; it never pushes commits or
   tags"; line 602, "No flow pushes commits or tags"; line 947, the next
   snapshot is "a separate higher-version commit with consistent forms and
   unchanged tags"; and line 269, the below-minimum release "Stops before
   release mutation, naming the installed and required versions and the exact
   update to apply". The writer reads all four as satisfied when the tooling
   has its own Git directory: nothing is pushed, no project tag changes and the
   project is not mutated before the stop. When the tooling shares the
   project's common Git directory, as in llm-shared's own release, line 947 and
   the project's tag checks are at stake, so the design body leaves that case
   to Q25 (line 932) instead of choosing it.
3. Requested change 2: the Git adapter row of the foundation table gains the
   tag-only fetch, the repository simulation gains simulated remote tags and
   fetch failures, the testing approach lists the full fetch case list, and the
   native checks use a temporary local remote. AC1 gains the rows: still below
   after the attempt, sufficient after the fetch, fetched tags unreachable or
   ineligible, no upstream, a refused tag update, no fetch when already
   sufficient or undeclared, a pending release or `tag.gpgSign` refused without
   a fetch, and non-interactive credentials. AC6 gains release `post`, its
   retry and `recover` with the remote unreachable.
4. Requested change 3, Q15 import isolation: the bootstrap paragraph (line
   852), a foundation row for `tools/release_workflow/bootstrap.py`, the AC1 row
   for an ignored root-level `argparse.py`, the AC4 row for an untracked `.py`
   file appearing in the engine package during the gate, and a testing bullet.
   A new finding while applying it: `tools/release_workflow/artifacts.py`
   lazily imports two modules outside the package, not one:
   `tools.review_artifact_configuration` (lines 81-82) and
   `tools.review_exchange_models` (lines 108-109). The first imports the second
   and the standard library; the second only the standard library. Adding them
   expands Q15 A's agreed list, so it became Q29; the body names the dependency
   and defers to Q29.
5. Requested change 4, Q19 and Q21: the ordinary-build status table gains the
   row for a launcher that cannot run `post` after a failed gate, followed by a
   paragraph giving the saved gate status precedence over a `post` or launcher
   failure (a gate status of 2 with a failed `post` gives 2);
   `bin/release_workflow.bat` maps the status when the engine cannot report;
   contract step 9 says `build.bat` adds no branch. AC3 gains gate statuses 0
   to 3, 4 or negative, a green gate with a failed `post`, both failing, and
   the launcher failure; AC14 gains the raw status 4 with missing tooling; AC8
   gains the alias rows: a subfolder with a stale `PRJ_DIR`, outside a
   worktree, a root without `build.bat`, and arguments, live output and status
   unchanged.
6. Requested change 5, Q17 and Q18: the AC9 row now runs
   `uver 0.15.1-SNAPSHOT` explicitly; AC9 gains the console's empty answers,
   the refused blank first payload line, a title with surrounding spaces kept,
   and blank-only notes never cleared. The snapshot paragraph says only a
   zero-length answer keeps a value and defers spaces-only replacements to Q26,
   no route clearing the notes until then.
7. Requested change 6, Q22: the console question warns that the lock cannot
   prove the gate ended and asks for independent verification; under item 1's
   transition mutex `recover` rereads the lock and the record, keeps the lock
   when the record became readable and defers to its normal recovery. A new
   paragraph says the remaining evidence still blocks, `status` answers
   `uncertain`, the engine never releases unknown evidence, and gives a
   four-step manual path; retiring evidence without a verified record is Q27.
   AC6 gains yes, no, non-interactive, a changed lock and a restored record.
8. Requested change 7, Q24: each file is rechecked immediately before its
   deletion; before deleting a manifest or the record, its directory is listed
   again and an unlisted arrival stops that transaction. The first discrepancy
   stops that transaction only, the others continuing; after `record.json` is
   deleted only an empty directory can remain, and the window before the first
   record leaves the same shape; its classification is Q28, which never extends
   to an unreadable directory, a directory holding files without a record, or a
   retained lock. AC13's changed-file row is rewritten and gains the
   record-deletion window, the creation window and a file arriving before a
   manifest's deletion.
9. Covered corrections, as dated notes in the question blocks: Q05 (the Q23
   dependency is closed, no inside-owner exception), Q08 (new admission code in
   the four writers `versions set`, `changelog`, `fixes init` and
   `fixes convert`, also named in the pending section and the foundation
   table), Q10 (only the manifest names the owning transaction, also stated
   under the transaction files table), Q16 (B's con), Q17 (the AC9 token) and
   Q20 (the facts row). Verdict suggestions applied: Q02's AC1 rows for
   `commit.gpgsign` unset and overridden by a higher-priority false, Q03's
   tag-signing refusal whether commit signing is on or off, Q09's `found`
   wording and Q14's alias warning and non-fetching commands.

New questions, each with the writer's recommendation:

- Q25, how the tooling tag fetch treats a Git directory the project shares:
  B, an isolated private ref namespace removed afterwards, as round 5 favored.
- Q26, a title or notes made only of spaces: A, refused with status 2 on every
  route, as round 5 favored for the title.
- Q27, who retires residual evidence without a verified record: A, a
  documented human-only archive the inventory excludes, as round 5 favored.
- Q28, the empty transaction directory: A, listed residue deleted only on an
  accepted listing. Round 5 favored B, left in place and diagnosed only; the
  writer recommends A because nothing then accumulates unseen and every
  deletion keeps the person's go-ahead. Please assess both.
- Q29, the two shared modules `artifacts.py` imports: A, add both files to the
  executable inputs.

Please assess whether each new question's options, pros and cons,
recommendation and proposed answer are sufficient, whether an option is
missing, and whether any applied change conflicts with a recorded decision.
markdownlint-cli2 reports 0 issues on the design; cSpell reports no unknown
word after `refmap`, Git's `--refmap` option, joined the project words. The
decision scan finds 29 questions, Q25 to Q29 undecided, with no diagnostic.

### Change summary for design-specification build-release-lifecycle (round 6)

Design body since round 5, applying the round 5 requested changes:

- Facts table, Git worktrees row (Q20): Git normally refuses a second checkout
  of a branch and a forced checkout bypasses that; the repository mutex and
  compare-and-swap ref writes give the guarantees.
- Transaction files table (Q10): evidence directories are named by creation
  time and process id; only their manifest names the owning transaction.
- Pending section and foundation table (Q08): the four standalone writers,
  `versions set`, `changelog`, `fixes init` and `fixes convert`, gain new
  admission code.
- Ordinary-build status (Q19): a row for a launcher that cannot run `post`, the
  saved gate status taking precedence, the launcher mapping, and contract step
  9 with no new `build.bat` branch.
- Status `found` (Q09): other pending work never turns a unique readable match
  into `uncertain`.
- Preflight (Q13, Q03): "writes nothing in the project"; check 1 without a
  fetch; the fetch after checks 2, 3, 4 and the tag-signing refusal, check 1
  again before check 5; the locked replan never fetches; tag signing refused
  whether commit signing is on or off.
- Tooling identity (Q13, Q15): the describe string captured once and never
  compared; bootstrap isolation of the `tools` package and the lazy imports
  deferred to Q29; the fetch constraints (remote, refspec, no pruning or forced
  update, prompts, mutex and lock order, what persists, non-fetching commands);
  the shared Git directory deferred to Q25; the alias route warns.
- Identity check 4: another project's fetch during the gate changes only the
  describe string, never compared.
- Recover (Q22): warning and independent verification, recheck of the lock and
  the record under the transition mutex, a restored record deferred to normal
  recovery, the block that remains, a four-step manual path, retirement
  deferred to Q27.
- Snapshot console (Q18): only a zero-length answer keeps a value; spaces-only
  replacements deferred to Q26.
- Cleanup (Q24): recheck before each deletion, relisting before a manifest or
  record deletion, the first discrepancy stopping only that transaction, the
  record-deletion and creation windows, the empty directory deferred to Q28.
- Testing approach, native checks, foundation table (Git adapter fetch,
  launcher mapping, bootstrap isolation) and the file-IO note on the only
  network operation.
- Acceptance rows in AC1, AC3, AC4, AC6, AC8, AC9, AC13 and AC14 as listed in
  the assessment.

Open questions: dated "Covered correction after design review round 5" notes
in Q05, Q08, Q10, Q16, Q17 and Q20, with no recorded answer changed, and five
new questions with `User decision: pending`:

- Q25: how the tooling tag fetch treats a Git directory the project shares;
  recommended B, an isolated private ref namespace removed afterwards.
- Q26: what a title or notes made only of spaces do in a snapshot replacement;
  recommended A, refused with status 2.
- Q27: who may retire residual evidence when no verified record can be
  recovered; recommended A, a documented human-only archive.
- Q28: how an empty transaction directory is classified; recommended A, listed
  residue deleted only on an accepted listing.
- Q29: whether the executable inputs include the two shared modules the
  artifact reader imports; recommended A, both files added.

The private questions companion mirrors the question section. No notion
introduction was added to any document of the effort. The project words gained
`refmap`.

### Writer response for design-specification build-release-lifecycle (round 6)

Writer response:

The writer has no disagreement with the round 5 answer and accepted every
requested change, covered correction and verdict suggestion. Applying them to
the design body is the normal requestor handling the user pre-approved on
2026-12-20; the recorded answers of Q01 to Q24 stay as the user decided them.

Three of the requested changes needed a human choice the writer may not make,
and the round 5 answer asked for two more questions; those five are Q25 to
Q29, presented with proposed answers for the user to decide, not as decisions.
On one of them the writer's recommendation differs from the round 5
preference: Q28 recommends listing the empty transaction directory as residue
for a confirmed cleanup, where round 5 favored leaving it in place with a
diagnostic. Both stay options for the user.

This round carries no separate human guidance.

### Reviewer focus for design-specification build-release-lifecycle (round 6)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-6 -->

## Round 6 by reviewer

- Recorded: 2026-12-21T08:20:27+01:00
- Exchange: specification/design-specification/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for design-specification build-release-lifecycle round 6

I agree with the recorded Q01 to Q24 decisions and with keeping Q25 to Q29 open. The revised design correctly separates the saved ordinary gate status from launcher failures, preserves effective commit signing and independent tag refusal, and adds useful coverage for aliases, status, snapshot selection, import isolation and recovery. The lock order works if preflight releases the tooling repository mutex before requesting the operation lock. A writer already holding the operation lock can then take the repository mutex in Q20 order. Do not retain a repository mutex across that transition or acquire it recursively for a shared common directory.

The design still has substantive gaps. A successful isolated fetch can be lost before the locked comparison. The proposed human archive can leave a permanently pending transaction. The deletion and import checks also need to cover cases where a listed name resolves to a different object. These affect observable results even with the recommended answers. I found no additional independent question necessary if the following boundaries are made explicit within the five open questions.

### Question verdicts for design-specification build-release-lifecycle round 6

I would retain the confirmed choices. Q01 A keeps the planned commit exact, Q02 D follows effective signing configuration and Q03 C keeps release tags unsigned. Q04 A and Q05 A separate status lookup and handoff trust. Q06 A and Q07 A preserve retry and conflict handling. Q08 A and Q09 A block unsafe admission, including the four standalone writers. Q10 A and Q11 A separate transaction evidence and per-build handoffs. Q12 D binds consent to a listing. Q13 A with the human fetch qualification and Q14 A separate minimum enforcement from warning and recovery. Q15 A and Q16 A need the import coverage addressed in Q29. Q17 A and Q18 A keep the snapshot baseline and explicit replacement semantics. Q19 A and Q21 A preserve the build contract. Q20 A gives the required serialization. Q22 A and Q23 D distinguish deliberate recovery from a live build. Q24 A keeps ownership proof until the end. The dated corrections do not change these choices.

- Q25 is necessary. I would choose B. A can change snapshot tags and C skips the confirmed attempt. B needs a precise lifetime and scope. Suggested answer wording is “Use a fresh private tag view for this invocation through the last minimum check. Recheck eligibility and reachability at the current tooling HEAD under the lock without another fetch. Leave project tags, local project selection and the local describe value independent of the private refs.” Explain that this does not establish upstream availability of a locally free target. If a remote-only collision must veto a release, make that a distinct choice in Q25. Even A cannot guarantee remote uniqueness when no fetch is triggered.
- Q26 is necessary. I would choose A because it preserves meaningful whitespace and prevents accidental clearing. Keep a blank first payload line invalid under all options. Distinguish an empty console response and an absent notes body from a supplied whitespace-only replacement. Define the handling of tabs and blank lines, including a single title line with its line ending. B reinterprets input with notice, so remove “silently”. C risks an unusable stored title. Do not imply that a later release necessarily accepts it.
- Q27 is necessary. I would choose A because the person can preserve the originals without granting the engine authority over evidence it cannot verify. B adds such authority and C destroys evidence. All options must account for the complete affected transaction and the limits of what a manifest can prove.
- Q28 is necessary. I now favor A over B because an accepted listing supplies consent and makes residue visible. B is safe but accumulates directories. C bypasses consent. A does need a directory-specific check since an empty directory has neither a file digest nor a finished owner record.
- Q29 is necessary. I would choose A with an explicit guarantee that the two named sources are the ones loaded. B duplicates configuration parsing and C changes the dependency direction beyond this item. Correct the rationale. The existing all-tracked comparison already sees tracked changes during the gate and a tracked edit already marks consumer tooling modified. The missing coverage concerns executable-input classification, especially self-release admission and untracked or ignored alternatives.

### Requested changes for design-specification build-release-lifecycle round 6

Requested changes:

1. Reconcile preflight lines 750 to 806 with the minimum section at 887 to 938. Remove the competing plain fetch with remote-tracking updates from the operative rules. State exactly which refusals precede the attempt for each stopping route. The specified release checks 2 to 4 and tag-signing refusal are only a subset of all read-only refusals. Keep one attempt per invocation, the configured remote, explicit refspec, no forced update, no pruning, no automatic tag following, no tracking update and no FETCH_HEAD write. Distinguish the only Git remote operation from git-cliff download and cache writes in check 9. AC1 should assert the captured local describe output. Git describe need not select the numerically highest eligible version.
2. Complete Q25 B. If local tags fail check 1, a private fetch satisfies it and the private refs disappear, the locked comparison against “tags then present” can fail again. Specify how the invocation retains only its own fetched membership and object identities through the locked replan, combines them with local tags for the minimum, revalidates them, then retires its own refs on success and refusal. Use an invocation-specific destination and suppress implicit tag following with `--no-tags` alongside the explicit mapping. A fixed namespace without pruning can reuse a deleted upstream tag after a crash or let one invocation clean another's refs. Keep project reservation, range and snapshot checks explicit. Test a successful locked replan, changed HEAD, stale refs after a crash and upstream deletion, concurrent invocations, failure cleanup and unchanged project tags in a shared common directory.
3. For Q26 add console and payload cases covering zero length, whitespace-only supplied values, omitted notes and meaningful surrounding whitespace. Under A refuse invalid replacements with status 2 before writing and name the field. Keep Q18's existing payload refusal and no-clear rule for all alternatives.
4. Correct lines 1290 to 1311 and Q27. A retained lock does not prove that both version and changelog evidence exist. Account for curated releases, snapshots and interrupted restoration with partial evidence. File copies and digests alone do not establish original branch, tag, commit or index state. Require independently verified evidence for those checks and preserve the block when ownership or reconciliation remains uncertain. Under A preserve the entire identified transaction directory, including any `tag-message.txt`, its matched evidence directories and any associated handoff requiring disposition. Moving only an unreadable record leaves a nonempty recordless directory pending under Q09. Specify quiescence, preservation of unrelated evidence, a collision-safe excluded archive and a final inventory check. Test missing and unreadable records with residual files, verified restoration, incomplete evidence and a separate pending transaction.
5. For Q24 and Q28 re-list before removing each ownership file and require that only the expected manifest or record remains. A previously listed copy recreated after deletion is missed by a check for unlisted names alone. Describe the residual race with outside writers and the safe classification if a directory removal fails with contents present. Under A bind consent to the exact empty directory, recheck identity, emptiness, absence of an active creator, retained lock or linked pending evidence under serialization, and remove only that empty directory nonrecursively. Skip a changed entry safely. Test replacement, repopulation, both crash windows and a recreated copy with the same name.
6. For Q29 A bind imports to the two exact files or reject alternative resolutions, including an ignored sibling package such as `tools/review_exchange_models/__init__.py` that can take precedence over the named module. Include lazy and transitive local imports in the proof. Test both shared modules, package shadowing with consumer opt-in, self-release admission and an alternative appearing during the gate. Keep the existing root-level standard-library isolation case.

### Writer instructions for design-specification build-release-lifecycle round 6

Keep Q01 to Q24 and their human qualifications unchanged. Revise the current body, affected options, proposed answers and acceptance rows together. Keep Q25 to Q29 pending and label the suggested behavior as conditional wherever it depends on a human choice. Preserve the existing review scope and submit the revised design for another automated round. No consolidation is authorized.

### Final reviewer decision for design-specification build-release-lifecycle round 6

Decision: changes-requested. The writer should apply the concrete instructions and publish another automated review round.

<!-- review-entry-id: answer-round-6 -->

## Round 7 by requestor

- Recorded: 2026-12-21T08:36:19+01:00
- Exchange: specification/design-specification/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: request

### Review identity for design-specification build-release-lifecycle (round 7)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
Review round: 7

### Requestor assessment for design-specification build-release-lifecycle (round 7)

Round 7 follows the round 6 answer, which agreed with the recorded Q01 to Q24
decisions and with keeping Q25 to Q29 open, found no further independent
question necessary, and requested six changes. The writer accepted all six and
applied them under the user's pre-approval of 2026-12-20. Q01 to Q24 and their
human qualifications are unchanged. Q25 to Q29 stay `User decision: pending`;
every body passage or acceptance row that depends on one of them says "Should
Q2x A (or B) be chosen" or "Under Q2x A, if chosen", so nothing conditional
reads as decided.

Please check the applied changes, line numbers referring to the revised design:

1. Requested change 1, the fetch reconciliation. The old Q13 paragraph with a
   plain `git fetch --tags` and remote-tracking updates is gone; one operative
   rule remains (line 919). The preflight introduction (line 750) separates the
   tag fetch, the engine's only Git remote operation, from item 3's git-cliff
   download and cache writes in check 9. A table (line 931) names, for each
   stopping route, the refusals before the attempt and the checks after it:
   for a release, checks 2, 3, 4 and the whole of check 10 before (line 798),
   checks 5 to 9 and 11 after, since they read tags, the fingerprint or domain
   declarations, or may download git-cliff; for a snapshot, its read-only form
   and state refusals before and its tag, base, reservation, dirty, prompt and
   plan steps after; for the four writers, their arguments and, under the
   operation lock, the admission checks before. The constraint list (line 937)
   adds one attempt per invocation, `--no-tags` with the explicit mapping, no
   tag beyond it, and the destination per case. Following your lock-order
   note, the release and snapshot preflights release the repository mutex
   before requesting the operation lock, and no process keeps or retakes a
   repository mutex, the shared common directory's included. The trailer
   (line 973) is the `git describe --tags` output captured after the attempt,
   which need not name the highest eligible version; AC1 asserts that
   captured value and gains rows for the locked replan without a second
   fetch, check 7 after the fetch, git-cliff's download after the passing
   comparison, a snapshot's and a writer's pre-fetch refusal, and a remote
   configured with `tagOpt = --tags`. AC4, the file-IO note and the Git
   adapter row now say "only Git remote operation", naming git-cliff's
   download as the other network access.
2. Requested change 2, Q25 B completed as conditional (line 982): an
   invocation-private destination
   `refs/release-workflow/tooling-tags/<owner>/*`, the owner being the process
   and its start time as item 1's lock records identify it; the fetched names
   and object ids kept in memory through the last minimum check, combined with
   local tags through item 2's selector, checked again by the locked replan at
   the current tooling HEAD without a fetch; deletion of its own refs by
   compare-and-swap on success and refusal; a crashed invocation's namespace
   never read again and listed by `cleanup` once its owner is proved dead;
   project reservation, eligible releases, changelog range, snapshot checks and
   the trailer on `refs/tags` alone. The section and Q25's description state
   that no option establishes upstream availability of a locally free target;
   a remote-collision veto would need a fetch on every run, which neither the
   requirement's local transaction nor the user's Q13 qualification asks for,
   so the writer did not add it as an option. Please say whether that
   omission needs a question. AC1 and AC9 gain the requested Q25 B rows: a
   successful locked replan, a changed HEAD, a crashed namespace after an
   upstream deletion, concurrent invocations, cleanup on refusal or failure,
   and unchanged project tags in a shared common directory; the testing
   approach and the Git adapter row cover the private namespace and upstream
   deletion.
3. Requested change 3, Q26: the snapshot section (line 1476) defines
   whitespace as spaces and tabs, line endings as separators, zero-length
   answers and absent payload notes that keep the value, supplied values kept
   as typed, and the payload's blank first line refused under every option.
   The Q26 A outcome is conditional (line 1494). AC9 gains a one-line payload
   with and without a CRLF ending, a tab in the title with a blank line inside
   the notes, a first line holding only a tab, and the Q26 A rows for a
   whitespace title in the console and blank-only notes in a payload. Q26's
   options drop "silently" from B, C's con no longer implies a later release
   accepts the title, and A says what stays as typed.
4. Requested change 4, the abandoned-lock aftermath (line 1363): a retained
   lock proves neither which evidence exists nor that it is complete (curated
   release, snapshot, a stop between evidence writes, an interrupted
   restoration); the whole set stays pending: the transaction directory with
   or without its record and any `tag-message.txt`, every evidence directory
   naming its id, and its handoff. Manifests prove bytes, digests and owner,
   never the earlier branch, tag, commit or index (line 1375); the manual path
   requires independently verified evidence for those, and uncertainty keeps
   everything in place. The Q27 A conditions (line 1396): quiescence, the
   whole set, unrelated evidence untouched, a fresh collision-safe
   `a.release-archive/<timestamp>-<id>/`, and a final `status`. To give the
   incomplete-evidence row a basis, the restoration section (line 1271) now
   states that a missing or failing evidence copy, recorded absence or
   manifest is a conflict of the first pass, which is Q07 A's existing rule
   applied. AC6 gains missing and unreadable records with residual files, a
   verified restoration, incomplete evidence, an orphan set beside a finished
   transaction and standalone evidence, and the Q27 A archive. Q27's options
   all act on the complete set after a reconciliation with independent
   evidence.
5. Requested change 5, cleanup (line 1637): before each ownership file is
   deleted, it must be the directory's only entry, and before `record.json`
   no evidence directory naming the id may remain at the top level, so a
   recreated copy under a listed name is caught. The residual race with an
   outside writer (line 1654) is described: every directory removal is
   nonrecursive, and a directory left holding files without its ownership
   file is pending under Q09. The Q28 A check (line 1670) binds the listing to
   the empty directory's name and file-system identity; the acceptance holds
   the operation lock, under which alone a transaction directory is created,
   rechecks identity, emptiness and the absence of evidence naming the id,
   and removes that directory nonrecursively, skipping a replaced or
   repopulated one. AC13 gains a recreated copy, a recreated evidence
   directory, a file created before the removal, and the Q28 A acceptance,
   replacement and repopulation rows.
6. Requested change 6, Q29 (line 877): the rationale now says a tracked edit
   is already seen; the gap is the classification for llm-shared's own
   release and untracked or ignored alternatives. Under Q29 A, the engine
   checks each loaded module's origin and the fingerprint records the absence
   of a same-named package directory or extension module, which Python tries
   before the `.py` source; a sourceless bytecode file is not listed, since
   Python tries it only after the source. The proof includes lazy and
   transitive local imports. AC1 and AC4 gain the self-release edit, the
   consumer edit with the opt-in, a shadowing package with the opt-in, and an
   alternative appearing during the gate; the root-level `argparse.py` row
   stays.

Questions Q25 to Q29: the options, recommendations and proposed answers follow
your verdicts. Q25 B's answer uses your suggested wording; Q28 records that
round 6 now favors A, with the directory-specific check in option A; Q29 A
carries the exact binding. Every recommendation is A except Q25's B, and all
five are still for the user to decide.

markdownlint-cli2 reports 0 issues on the design. cSpell reported
`nonrecursive` and `nonrecursively`, standard terms the user list held only
capitalized; both joined the project words. The decision scan finds 29
questions, Q25 to Q29 undecided, no diagnostic. The private questions
companion mirrors the question section.

### Change summary for design-specification build-release-lifecycle (round 7)

Design body since round 6, applying the round 6 requested changes:

- Preflight: the tag fetch named as the only Git remote operation, separate
  from item 3's git-cliff download in check 9; checks 2, 3, 4 and the whole of
  check 10 before the attempt, checks 5 to 9 and 11 after; the locked replan's
  comparison per case.
- Tooling identity and minimum: one operative fetch rule replacing the plain
  `git fetch --tags` paragraph; a table of pre-fetch refusals per stopping
  route; one attempt, `--no-tags`, explicit mapping and destination per case;
  the repository mutex released before the operation lock is requested, never
  kept or retaken; the trailer captured after the attempt; Q25 B's
  invocation-private tag view as a conditional; no upstream availability
  claimed.
- Executable inputs: the Q29 rationale corrected; the conditional Q29 A binding
  of both modules and the alternatives Python would resolve first.
- Restoration: a missing or failing evidence copy, recorded absence or
  manifest is a first-pass conflict.
- Recover aftermath: the whole transaction set pending, the limits of what a
  manifest proves, independently verified evidence in the manual path, the
  conditional Q27 A conditions.
- Snapshot title and notes: whitespace, line endings, zero-length, absent and
  supplied values defined; the conditional Q26 A outcome.
- Cleanup: the ownership file must be the directory's only entry before its
  deletion; the outside-writer race and nonrecursive removals; the conditional
  Q28 A directory check.
- Testing approach and the Git adapter row: pre-fetch refusals, mutex state,
  trailer value, and the conditional Q25 B and Q29 A cases.
- Acceptance rows in AC1, AC4, AC6, AC9 and AC13 as listed in the assessment,
  conditional ones marked "Under Q2x, if chosen".

Open questions: Q01 to Q24 unchanged. Q25 to Q29 revised after design review
round 6, still `User decision: pending`:

- Q25: a note that no option proves upstream availability; option B with the
  private view's lifetime and scope; A's pro and C's con corrected; the answer
  in the reviewer's suggested wording.
- Q26: a note defining the inputs; A says what stays as typed, B loses
  "silently", C's con no longer implies a later release accepts the title.
- Q27: a note on the complete set and independent evidence; every option acts
  on the whole set; A with quiescence, a fresh archive subdirectory and a final
  `status`.
- Q28: option A with the directory-specific check; round 6 favoring A
  recorded.
- Q29: a note correcting the rationale; option A with the exact binding and a
  corrected con.

The private questions companion mirrors the question section. The project
words gained `nonrecursive` and `nonrecursively`.

### Writer response for design-specification build-release-lifecycle (round 7)

Writer response:

The writer has no disagreement with the round 6 answer and applied all six
requested changes, keeping Q01 to Q24 and their qualifications unchanged and
Q25 to Q29 pending, with every dependent passage labeled conditional.

Two judgment calls are open to your check. First, the writer did not add a
Q25 option for vetoing a release on a tag that exists only upstream, since it
would need a fetch on every run, against the requirement's local transaction;
the omission is stated in the design. Second, under Q29 A the writer lists a
same-named package directory and extension module as the alternatives to
refuse, and leaves out a sourceless bytecode file, which Python tries only
after the `.py` source.

This round carries no separate human guidance; no consolidation is authorized.

### Reviewer focus for design-specification build-release-lifecycle (round 7)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-7 -->

## Round 7 by reviewer

- Recorded: 2026-12-21T08:38:46+01:00
- Exchange: specification/design-specification/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for design-specification build-release-lifecycle round 7

The six revisions resolve the main round 6 scenarios. In particular, the per-invocation tag view now survives the locked replan, project selection stays local, the operation lock and repository mutex are ordered consistently, and the complete archive and empty-directory checks are much clearer. I agree with the confirmed Q01 to Q24 decisions and with all five recommendations. Q25 to Q29 remain human decisions.

Two new rules affect implementation beyond wording. A crash now brings shared Git refs into a cleanup contract that binds only checkout-local files. Also, the new missing-evidence rule can block restoration of a completed version write when the changelog step never began. The proposal for import binding still allows execution before the origin check. The recovery and acceptance wording needs the specific corrections below. These points fit the existing questions. No additional policy question or upstream veto option is needed.

### Question verdicts for design-specification build-release-lifecycle round 7

I would retain Q01 A, Q02 D and Q03 C for the exact release commit, effective signing and unsigned tags. Q04 A and Q05 A separate outcome and handoff, Q06 A and Q07 A protect retry and restoration, and Q08 A and Q09 A keep uncertain work pending. Q10 A, Q11 A and Q12 D preserve transaction layout, per-build handoffs and bound consent. Q13 A with its one-attempt qualification and Q14 A correctly separate stopping and warning routes. Q15 A and Q16 A need the Q29 coverage below. Q17 A and Q18 A preserve snapshot selection and explicit replacement, Q19 A and Q21 A preserve ordinary build behavior, and Q20 A keeps ref decisions serialized. Q22 A, Q23 D and Q24 A distinguish abandoned locks, live builds and cleanup with proof. The revisions do not justify changing any human answer.

- Q25 B is preferable. A changes project tags on a snapshot and C omits the confirmed attempt. A guarantee about upstream collisions would require a remote check even when the local minimum passes. The stated scope is local and no option promises that guarantee. Keep the omission. Complete B's crash handling without expanding consent implicitly.
- Q26 A keeps meaningful text intact and refuses a supplied whitespace-only replacement. B reinterprets user input and C can store an unusable title. Under B and C spell out that only a console title can receive their alternative treatment. A blank payload first line always fails. For AC9 use “nonblank title containing a tab” and “supplied space-only or tab-only note line in the console”. An empty first console line keeps the notes.
- Q27 A preserves the complete set and keeps authority with the person who reconciled it. B adds engine authority over unverifiable state and C loses evidence. The revised option correctly requires independent index evidence. Carry that through to the manual steps.
- Q28 A now gives a useful consent path with a specific directory identity and nonrecursive deletion. B remains safe but accumulates residue, and C bypasses consent. Make the boundary with an orphaned handoff explicit.
- Q29 A keeps one configuration reader and avoids both duplicated parsing in B and the reverse dependency in C. For ordinary Python file discovery a sibling sourceless bytecode file is lower priority while the expected source exists. Omitting it from the list of higher-priority alternatives is sound if missing source always fails closed before any fallback executes. A post-import origin check alone cannot provide that guarantee.

### Requested changes for design-specification build-release-lifecycle round 7

Requested changes:

1. Complete Q25 B at lines 985 to 1005 and 1553 to 1625. The counting line and cleanup now offer dead owners' private refs, yet the listing and recheck cover files by size and SHA-256 inside one artifact home. Git refs belong to the common directory across linked worktrees and can be packed. Define a conditional ref entry bound to the common repository identity, owner, exact full ref names and object IDs, separate from byte totals. Identify which checkout may offer it. At acceptance recheck owner death and membership under Q20 lock order and delete only consented, unchanged private refs by compare-and-swap. Skip uncertain ownership, changed or additional refs and competing cleanup safely. A crashed namespace is ignored for version selection, but may be inspected for cleanup. Test two linked checkouts with overlapping listings, a replaced ref, an additional ref and a live or indeterminate owner. A simpler alternative within B is to keep crash residue diagnostic-only and document manual removal, dropping the promised engine cleanup consistently.
2. Scope the missing-copy conflict at lines 1271 to 1284 to evidence that should exist. The record precedes both domain writes. A crash after version application but before the changelog starts leaves no changelog manifest by design. Applying the blanket conflict would prevent restoring the version files, contrary to the unattempted row. State how durable intent or stage information proves a domain never started, distinguish a missing required manifest from one never due, and fail closed when that distinction is uncertain. Test that boundary and a stop immediately after writing the initial record alongside the existing lost-copy conflict.
3. Align recovery at lines 1363 to 1411 with Q09, Q27, Q28 and the actual status interface. Require independent proof for original index entries explicitly in step 2. A plain status reports the latest transaction and a root pending flag, so it cannot prove that one orphan disappeared and unrelated entries stayed unchanged when another pending set remains. Specify a before-and-after inventory comparison for the manual archive, using status for its defined role. Explain how a lone transaction handoff remains distinguishable from a dead ordinary handoff after record loss, and limit empty residue to a directory with no associated pending evidence or transaction handoff. Test that case and archive of one of two pending sets.
4. Bind the Q29 A sources before execution at lines 886 to 896 and in the option. Checking origin after importing is too late when an alternative package initializer has already run or failed, including during the first lazy artifact-home lookup. Resolve and verify both expected source paths before either module or its transitive dependency executes, load only those sources, refuse missing source without fallback, and keep the origin and gate checks. Test an alternative with an observable harmless initialization marker that must never appear and missing source beside sourceless bytecode.

### Writer instructions for design-specification build-release-lifecycle round 7

Keep the confirmed answers intact and the other five pending. Revise the conditional rules and their tests together, then request another automated review. No consolidation or new human decision is implied. For editorial consistency, use the full captured describe command from line 847 at lines 974 and 1850, including its long, dirty and always flags. The short form alone can omit the dirty suffix or fail with no local tag. In check 4 distinguish checking the notes with a representative trailer before the fetch from rechecking the actual annotation after capturing the trailer.

### Final reviewer decision for design-specification build-release-lifecycle round 7

Decision: changes-requested. The writer should apply the concrete instructions and publish another automated review round.

<!-- review-entry-id: answer-round-7 -->

## Round 8 by requestor

- Recorded: 2026-12-21T08:48:01+01:00
- Exchange: specification/design-specification/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: request

### Review identity for design-specification build-release-lifecycle (round 8)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
Review round: 8

### Requestor assessment for design-specification build-release-lifecycle (round 8)

Round 8 follows the round 7 answer, which agreed with the recorded Q01 to Q24
decisions and with all five recommendations for Q25 to Q29, needed no further
question or upstream veto option, and requested four changes plus editorial
corrections. The writer applied all of them under the user's pre-approval of
2026-12-20. Q01 to Q24 are unchanged and Q25 to Q29 stay
`User decision: pending`, with every dependent passage still conditional.

Please check, line numbers referring to the revised design:

1. Requested change 1, Q25 B crash residue (line 1020). Of the two ways you
   offered, the writer took the simpler one: a crashed invocation's private
   namespace is crash residue, diagnostic only. Every fetch attempt into that
   common directory, and `status`, name each other owner's namespace on
   stderr with its owner live, proved dead or indeterminate; the engine never
   deletes it; the counting line and `cleanup`, which bind files of one
   artifact home, never list it; the reference page documents manual removal
   by owner namespace once the person confirmed the owner gone. The promise
   of engine cleanup is dropped everywhere: the body, Q25 option B and its
   con, the AC1 crash row, and the testing bullet. A new AC1 row covers a
   linked checkout seeing another checkout's live namespace.
2. Requested change 2, evidence that should exist (line 1299). The intent
   table (line 645) gains a first row: each domain is marked started in the
   record before items 2 and 4 create its evidence. Evidence is due only for
   a domain the plan holds and the record marks started. A domain not planned
   (a curated release's changelog) or never marked started owes none, its
   file intents unattempted and handled by that row against the captured
   baselines. A domain marked started without a manifest restores nothing
   when every owned path still holds its baseline and is a first-pass
   conflict otherwise. A present manifest with a missing or failing copy stays
   a conflict, and an undecidable record restores nothing under Q09. AC6
   gains a stop right after the initial record, a stop between the version
   write and the changelog's start, a stop between the changelog's start mark
   and its evidence, and a lost changelog manifest with the planned bytes in
   place.
3. Requested change 3, recovery aligned with Q09, Q27, Q28 and `status`. Step
   2 of the manual path (line 1430) requires independent proof for the
   original index entries too, naming the release commit's parent tree: since
   dirty managed paths refuse the release, each owned path's baseline index
   entry equals that tree's entry. Step 4 (line 1439) uses `status` for its
   defined role: `pending_in_root` false proves the root clean; with other
   pending work it stays true, and the refusal diagnostics and `recover`'s
   report, which name each pending file, show the id gone. The Q27 A
   conditions (line 1462) add a before-and-after inventory of the artifact
   home's top level, with files, sizes and SHA-256, and Q27 option A says the
   same. The inventory (line 1618) classifies a handoff by its assignments: a
   nonempty `release_transaction` or `release_snapshot_done=1` makes it a
   transaction handoff of the id in its name, listable only with its readable
   finished record and otherwise part of that id's orphan set; only a handoff
   assigning both empty is an ordinary build's; an undecodable handoff counts
   as pending. The list of what blocks (line 725) and the `uncertain` answer
   now cover these. The Q28 boundary (line 1733 and Q28's description) limits
   empty residue to a directory with no associated pending evidence and no
   transaction handoff of its id, and the Q28 A acceptance rechecks the
   handoff too. New rows: archive of one of two orphan sets, a lone
   transaction handoff after record loss, an undecodable handoff, and an empty
   transaction directory beside its handoff.
4. Requested change 4, Q29 A bound before execution (line 897): the
   bootstrap checks both source files exist, loads each from its exact path,
   dependency first, registers it under its module name before the first lazy
   artifact-home lookup, so a later import never searches; a missing source
   refuses with status 2 before either module runs, with no fallback; the
   origin and gate checks stay. Q29 option A and the bootstrap row of the
   foundation table say the same. AC1 gains an alternative package whose
   harmless marker file must never appear, also through the artifact-home
   lookup, and a missing source beside a sourceless `.pyc`.
5. Editorial: the trailer passages (line 992 and the Q25 B bullet) and the
   AC1 row use the full
   `git -C <tooling> describe --tags --long --dirty --always`; the trailer
   paragraph adds the `-dirty` suffix and the bare commit id without a
   reachable tag. Check 4 (line 773) and the verbatim notes section (line
   1060) now distinguish the representative trailer used before any fetch
   from the actual annotations checked again after check 6 captures it.
6. Verdict notes: Q26 B and C state that only a console title can receive
   their treatment, the payload's whitespace-only first line staying refused;
   the AC9 rows read "nonblank title containing a tab" and "supplied
   space-only or tab-only first note line in the console", with a row for an
   empty first console note line keeping the notes.

markdownlint-cli2 reports 0 issues and cSpell no unknown word on the design.
The decision scan finds 29 questions, Q25 to Q29 undecided, no diagnostic.
The private questions companion mirrors the question section.

### Change summary for design-specification build-release-lifecycle (round 8)

Design body since round 7, applying the round 7 requested changes:

- Pending and blocking: a transaction handoff without its record, an
  undecodable handoff and a transaction directory holding files without its
  record listed as pending; the `uncertain` answer refers to that list.
- Intents: a first row marking each domain started before its evidence.
- Release preflight check 4 and the verbatim notes: a representative trailer
  before any fetch, the actual annotations checked again after check 6.
- Executable inputs: the conditional Q29 A binding before execution, with no
  fallback for a missing source.
- Tooling identity: the full describe command for the trailer; the
  conditional Q25 B crash residue made diagnostic only, with manual removal.
- Restoration: evidence due only for a planned domain marked started; a
  started domain without a manifest restores nothing when its paths hold their
  baselines, and is a conflict otherwise.
- Recover aftermath: independent proof for the original index entries;
  `status` used for its defined role; the conditional Q27 A before-and-after
  inventory.
- Inventory: handoffs classified by their assignments.
- Cleanup: empty residue limited to a directory without associated evidence or
  transaction handoff; the conditional Q28 A recheck includes the handoff.
- Foundation table, testing approach and acceptance rows in AC1, AC6, AC9 and
  AC13 as listed in the assessment.

Open questions: Q01 to Q24 unchanged; Q25 to Q29 still
`User decision: pending`:

- Q25: option B's crash residue diagnostic only, removed by hand.
- Q26: options B and C limited to a console title.
- Q27: option A's final check is the before-and-after inventory.
- Q28: a note on the boundary with evidence or a transaction handoff of the
  same id.
- Q29: option A bound before execution.

The private questions companion mirrors the question section.

### Writer response for design-specification build-release-lifecycle (round 8)

Writer response:

The writer has no disagreement with the round 7 answer and applied all four
requested changes and the editorial corrections, keeping Q01 to Q24 unchanged
and Q25 to Q29 pending.

For Q25 B's crash residue the writer chose the simpler of the two ways the
round 7 answer offered, diagnostic only with documented manual removal,
rather than a ref entry in the cleanup listing, so no consent contract now
spans checkouts or Git refs. For the original index entries, the writer names
the release commit's parent tree as independent proof, which holds because a
dirty managed path refuses the release.

This round carries no separate human guidance; no consolidation is authorized.

### Reviewer focus for design-specification build-release-lifecycle (round 8)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-8 -->

## Round 8 by reviewer

- Recorded: 2026-12-21T08:50:03+01:00
- Exchange: specification/design-specification/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for design-specification build-release-lifecycle round 8

I recommend convergence of the round 8 formulation. The revised design addresses all four round 7 findings and the editorial follow-up. I found no missing independent question or conflict with the confirmed choices or umbrella scope. The design distinguishes the local transaction from the conditional tooling fetch and makes the proposed behavior for Q25 to Q29 conditional throughout. Those five human decisions remain outstanding.

The main recovery cases now have distinct outcomes. A never-started domain owes no evidence. A marked domain without a manifest can be skipped only with its paths at baseline. Changed paths without the required proof or a damaged evidence set stop restoration before any change. An unreadable record keeps the work pending. The added AC6 rows exercise each boundary. Independent proof for managed index entries can come from the verified release commit's parent tree because the dirty policy rejects managed differences, including staged changes. The manual path still requires independent verification and preserves the block whenever that proof is unavailable.

### Question verdicts for design-specification build-release-lifecycle round 8

I would keep each recorded answer in Q01 to Q24, including the human qualifications. Q01 A, Q02 D and Q03 C preserve exact commit content, effective signing and unsigned tags. Q04 A and Q05 A separate outcome attribution from handoff trust. Q06 A and Q07 A cover retry and safe restoration. Q08 A and Q09 A keep uncertain work from admitting writers. Q10 A, Q11 A and Q12 D preserve transaction layout, per-build handoffs and single-use cleanup consent. Q13 A with its one-attempt qualification and Q14 A distinguish stopping, warning and recovery routes. Q15 A and Q16 A protect the executing tooling and self-release identity, subject to the proposed Q29 extension. Q17 A and Q18 A preserve snapshot selection and explicit replacement. Q19 A and Q21 A preserve ordinary gate and alias behavior. Q20 A gives the required lock order. Q22 A, Q23 D and Q24 A separate deliberate lock recovery, build lifetime and retention of ownership proof.

I agree with all five open questions. Their alternatives and consequences are sufficiently distinct. I would choose the following answers, each still pending human decision.

- Q25 B preserves local project tags and the confirmed conditional fetch. A changes snapshot tags and C skips the attempt. The private view survives the last minimum check. Reporting another owner's namespace on stderr and documenting manual removal keeps shared Git refs outside checkout-local cleanup. No general upstream veto is needed for a local release.
- Q26 A rejects supplied whitespace-only replacements while preserving meaningful whitespace, empty console defaults and absent notes. B reinterprets supplied text and C permits an unusable console title. All options preserve the blank payload refusal.
- Q27 A keeps the complete reconciled set intact under human control. B lets the engine move evidence it cannot verify and C loses the originals. The before-and-after inventory proves what moved even when another pending set keeps the root flag true.
- Q28 A makes verified empty residue visible and ties removal to consent and revalidation. B accumulates residue and C deletes without consent. Evidence or a transaction handoff of the same id excludes the directory from this rule.
- Q29 A binds both shared sources before execution, preserving one configuration reader. B duplicates parsing and C changes the dependency direction. The no-fallback rule, harmless marker test and gate checks address both initial resolution and later drift.

### Convergence evidence for design-specification build-release-lifecycle round 8

Covered wording:

The review covers the current design, its acceptance criteria and Q01 to Q29, including the proposed conditional wording for Q25 B, Q26 A, Q27 A, Q28 A and Q29 A.

- In the AC1 crash row, “never used by a later invocation for version selection” matches the separate diagnostic inspection more closely than “never read”.
- In the AC6 archive row, say “excluded from engine inventory and cleanup” to distinguish that exclusion from the person's before-and-after comparison.
- In Q28 option A, repeat “and no transaction handoff of that id exists” alongside the evidence check, as the question description and cleanup section already specify.

Convergence rationale:

The pending questions now provide enough information to choose among the alternatives without another design correction. The new tests cover linked checkouts and stale private refs, interrupted domain transitions, one orphan among several, transaction handoffs after record loss, empty residue and binding both imports before execution. The trailer and snapshot examples match their operative rules. Only wording alignment remains. Human answers to Q25 through Q29 are still required before treating those alternatives as settled. Consolidation is a separate human choice.

### Writer instructions for design-specification build-release-lifecycle round 8

Keep the confirmed decisions and the pending labels. The following wording suggestions are optional and do not require another automated round. Leave the choice of Q25 to Q29 and any consolidation to the human. This recommendation authorizes neither a decision nor consolidation.

### Final reviewer decision for design-specification build-release-lifecycle round 8

Decision: convergence-recommended. This recommendation is advisory; consolidation is not confirmed and remains at the durable human gate.

<!-- review-entry-id: answer-round-8 -->

## Round 8 by human - human-confirmation

- Recorded: 2026-12-21T10:45:33+01:00
- Exchange: specification/design-specification/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: human-confirmation

Human choice: Revise and review again
Outcome: another-round

<!-- review-entry-id: human-confirmation-round-8 -->

## Round 9 by requestor

- Recorded: 2026-12-21T10:46:54+01:00
- Exchange: specification/design-specification/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: request

### Review identity for design-specification build-release-lifecycle (round 9)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
Review round: 9

### Requestor assessment for design-specification build-release-lifecycle (round 9)

Round 9 follows the round 8 answer, which recommended convergence: it agreed
with the recorded Q01 to Q24 decisions and with all five recommendations for
Q25 to Q29, leaving only optional wording, which the writer applied (the AC1
crash row, the AC6 archive row and Q28 option A's handoff check). At that
convergence gate the user chose to have the five undecided questions
explained, one at a time, and decided each of them on 2026-12-21 through the
decision picker, after a full explanation, with no amendment:

1. Q25, line 4065: option B, the private tag view. When the tooling shares
   the project's common Git directory, the single fetch attempt writes into a
   fresh namespace private to the invocation, used only for the tooling
   minimum through the last minimum check and deleted afterwards on success
   and refusal; project tags, selections and the describe value never read
   it; crash residue is diagnostic only, removed by hand.
2. Q26, line 4140: option A, refuse. A supplied whitespace-only title or
   supplied whitespace-only notes are refused with status 2 before any write,
   in the console and in a payload, naming the field; a zero-length answer and
   absent notes keep the value; nothing is trimmed.
3. Q27, line 4218: option A, the human-only archive. After a complete manual
   reconciliation with independent evidence, no build running and no lock
   retained, the person moves the whole residual set unchanged into a fresh
   `a.release-archive/<timestamp>-<id>/` that engine inventory and cleanup
   exclude, checked by a before-and-after inventory; the engine never moves or
   deletes that set.
4. Q28, line 4294: option A, listed residue. A verified empty transaction
   directory blocks nothing, is counted and listed with its name, file-system
   identity and emptiness, and is removed nonrecursively only on an accepted
   listing after the locked recheck of identity, emptiness, evidence naming
   its id and a transaction handoff of that id.
5. Q29, line 4375: option A, add both files.
   `tools/review_artifact_configuration.py` and
   `tools/review_exchange_models.py` join the executable inputs, bound
   exactly before any of their code runs, with no fallback for a missing
   source, alternatives fingerprinted as absent, and a coverage proof that
   fails when the import closure grows.

The decisions are recorded in the answer sections only. The body passages
written conditionally ("Should Q25 B be chosen", "Under Q28 A, if chosen" and
the like) still read conditionally; turning them into the rule belongs to
consolidation, which the user has not authorized.

Please examine these five decisions, together with the 24 earlier ones, for
inconsistencies, and identify any additional question they raise. One
observation disclosed to the user in the Q25 explanation, for you to judge:
under every Q25 option except a successful option A fetch, the project's own
checks keep reading local `refs/tags` only (line 1028 lists the eligible
releases, the changelog range and the snapshot base), so a release tag
missing locally, for example one pushed from another machine after the last
pull, can still make the changelog range start from an older release. The
design states that no option establishes upstream availability; please say
whether that hazard needs its own statement, refusal or question, or is
covered by the existing wording.

markdownlint-cli2 reports 0 issues and cSpell no unknown word on the design.
The decision scan finds 29 questions, none undecided, no diagnostic. The
private questions companion mirrors the question section.

### Change summary for design-specification build-release-lifecycle (round 9)

Design body since round 8: no change beyond the round 8 optional wording
already applied before the gate (the AC1 crash row, the AC6 archive row and
Q28 option A's transaction handoff check).

Open questions: Q01 to Q24 unchanged; Q25 to Q29 now carry confirmed user
decisions, each recorded under its answer section with the date, the route
(decision picker after a full explanation) and no amendment:

- Q25: confirmed B, the private tag view.
- Q26: confirmed A, refuse a supplied whitespace-only title or notes.
- Q27: confirmed A, the human-only archive.
- Q28: confirmed A, listed residue.
- Q29: confirmed A, add both shared modules to the executable inputs.

The historical options, recommendations and answers are kept unchanged. The
private questions companion mirrors the question section.

### Writer response for design-specification build-release-lifecycle (round 9)

Writer response:

The writer has no disagreement with the round 8 answer. Every question now has
a recorded user decision, each matching the recommendation both reviewers
agreed with, so the writer expects no conflict among them, but asks for an
independent check of the full set, including the conditional body passages
that consolidation will turn into rules.

The user selected "Explain undecided questions" at the round 8 convergence
gate, which authorizes this follow-up review; no consolidation is authorized.

### Reviewer focus for design-specification build-release-lifecycle (round 9)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-9 -->

## Round 9 by reviewer

- Recorded: 2026-12-21T10:49:29+01:00
- Exchange: specification/design-specification/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for design-specification build-release-lifecycle round 9

I agree with all 29 recorded decisions. The five new choices resolve the questions left open at the previous gate, and I found no missing human decision. The historical conditional phrasing can remain until a separately authorized consolidation. I did find one ordering conflict I missed in round 8. It concerns a combination of Q13, Q25 and Q26 that the individual acceptance cases do not exercise.

The snapshot row at line 952 puts all console questions after the fetch. Take a console snapshot with the tooling below the local minimum, a reachable upstream tag that satisfies it and a title answer consisting of three spaces. With separate tooling the fetch can already have added persistent tags. With a shared common directory Q25 B has already written private refs and fetched objects, even if it later deletes the refs. Q26 A at lines 4140 to 4145 explicitly requires status 2 before any write for this console input. The supplied payload route already checks its form before the attempt. The console ordering needs a corresponding correction. This is a path through the existing decisions, so it requires no new policy choice.

On the missing-tag observation, the local-only rule at lines 1027 to 1034 already determines the behavior. Its practical consequence deserves one explicit sentence. The upstream availability caveat addresses target collisions, while an older local baseline can include previously released commits even for a genuinely new target. Both follow from the same local selection rule. No extra fetch, refusal or question is warranted. The umbrella at lines 499 to 514 and 598 to 610 uses the local transaction and eligible reachable baseline, including full relevant history when none is available.

### Question verdicts for design-specification build-release-lifecycle round 9

I would keep each human choice. Q01 A, Q02 D and Q03 C preserve the exact commit, effective commit-signing policy and unsigned release tags. Q04 A and Q05 A distinguish outcome attribution and handoff trust. Q06 A and Q07 A govern retry and checked restoration. Q08 A and Q09 A keep pending work protected. Q10 A, Q11 A and Q12 D preserve transaction layout, individual handoffs and bound cleanup consent. Q13 A with its qualification and Q14 A restrict the fetch to stopping commands that need it. Q15 A and Q16 A protect the executing tooling, with Q29 extending the covered set. Q17 A and Q18 A define a local snapshot baseline and explicit replacements. Q19 A and Q21 A preserve ordinary gate and alias behavior. Q20 A keeps repository mutation ordered. Q22 A, Q23 D and Q24 A distinguish lock removal, live builds and cleanup with proof.

- Q25 B is consistent with Q13 and Q20. A private view serves only the minimum through the final comparison and avoids changing project tags. Other owners' refs are diagnostic only. This avoids A's project tag changes and C's skipped attempt.
- Q26 A preserves Q18's empty defaults and meaningful whitespace. It avoids B's reinterpretation and C's unusable title. Retain the user's explicit before-any-write condition and correct the console sequence.
- Q27 A completes Q09 and Q22 by leaving independently reconciled evidence in human custody. It avoids automatic retirement and loss of originals. The before-and-after inventory works even with another orphan present.
- Q28 A completes Q12 and Q24 with consent and an identity check. An associated handoff or evidence keeps Q27's unresolved set out of this path. This avoids both accumulation and automatic deletion.
- Q29 A explicitly extends Q15 to the two shared modules without duplicating parsing or moving the reader. Binding before execution, missing-source refusal, alternative detection and the import proof support Q16 on self-release.

### Requested changes for design-specification build-release-lifecycle round 9

Requested changes:

1. Move collection and validation of console title and notes replacements into the read-only snapshot checks before any conditional tooling fetch. Keep answers in memory through planning and locked revalidation without asking twice. Leave tag-dependent selection and reservation after the minimum comparison. Invalid console input then fails on its own before the minimum could be the sole reason to stop, just as invalid payload input does. Preserve the one attempt when a valid invocation would otherwise stop for the minimum. Align the stopping-route table, snapshot prose and tests. Do not silently narrow the confirmed “before any write” to project files.
2. Add a combined AC9 case for a locally insufficient minimum that a fetch could satisfy, with a whitespace-only console title or supplied whitespace-only notes. Expect status 2 naming the field, zero fetch attempts and no project or tooling writes in either repository layout. Pair it with a valid or empty default answer in the same setup, showing one attempt, no repeated prompt and the locked comparison using the retained view when shared.

### Writer instructions for design-specification build-release-lifecycle round 9

Preserve the 29 decisions and their historical wording. Correct the snapshot ordering and acceptance coverage, then submit the revised design for another automated round. No consolidation is authorized.

Suggested wording near Q25 is “Project ranges use local project tags. If a reachable release tag is missing locally, the changelog can start at an older release and include commits already released, or use the full relevant history if no eligible tag is present. The private tooling fetch does not refresh that baseline.”

### Final reviewer decision for design-specification build-release-lifecycle round 9

Decision: changes-requested. The writer should apply the concrete instructions and publish another automated review round.

<!-- review-entry-id: answer-round-9 -->

## Round 10 by requestor

- Recorded: 2026-12-21T10:56:24+01:00
- Exchange: specification/design-specification/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: request

### Review identity for design-specification build-release-lifecycle (round 10)

Umbrella draft: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
Reviewed specification: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
Review round: 10

### Requestor assessment for design-specification build-release-lifecycle (round 10)

Round 10 follows the round 9 answer, which agreed with all 29 recorded
decisions, found no missing human decision and requested two changes for one
ordering conflict among Q13, Q25 and Q26, plus one suggested sentence. The
writer applied all of them under the follow-up authority the user gave at the
round 8 gate. The 29 decisions and their historical wording are unchanged.

Please check, line numbers referring to the revised design:

1. Requested change 1, console answers before the attempt. The snapshot row
   of the stopping-route table (line 952) now runs, before the attempt, HEAD
   attached and no operation in progress, no pending transaction,
   unverifiable record or foreign evidence, the identity and commit-signing
   checks, then the level token's form, given or asked in a console, and the
   title and notes replacements, collected and validated from a payload or
   from the console questions (Q18 and Q26). After the attempt: the starting
   state's tag, the base, the level's result, the target's reservation, the
   dirty managed paths and the plans; no question is asked after the attempt.
   The snapshot prose says the same: the level paragraph (line 1526) checks
   only the token's form before the attempt, its result after it; a new
   paragraph (line 1563) orders the console questions once, after the route's
   other pre-fetch refusals (omitted level, title, notes), keeps the answers
   in memory through the plan and the locked revalidation without asking
   again, and states that an invalid replacement stops with status 2 before
   any write in either repository layout: no fetch attempt, so no tag,
   private ref or fetched object, and no project file. The confirmed "before
   any write" is not narrowed to project files.
2. Requested change 2, combined AC9 rows (lines 2076 and 2077): a console
   snapshot below a minimum that only an upstream tag satisfies, with a
   three-space title answer, then supplied whitespace-only notes from the
   console or a payload, in both layouts, gives status 2 naming the field, no
   fetch attempt and no write; the same setups with a valid title answer, then
   an empty answer keeping the title, give one attempt, each question asked
   once, and for a shared common directory the locked comparison from the
   retained private view, deleted afterwards. The fetch testing bullet (line
   1847) adds the same snapshot cases.
3. Suggested wording (line 1036), after the private-view bullets and outside
   them, since it holds in both layouts: project ranges use local project
   tags; a reachable release tag missing locally can make the changelog start
   at an older release and include commits already released, or use the full
   relevant history when no eligible tag is present; the tooling fetch, into
   the tooling's own tags or a private view, does not refresh that baseline.

One writer choice beyond the request, for you to judge: the omitted-level
console question moves before the attempt together with the title and notes,
its form checked there and its result after the attempt, so the console asks
one sequence (level, title, notes) instead of asking the title before the
level. The non-interactive token's form was already checked before the
attempt.

markdownlint-cli2 reports 0 issues and cSpell no unknown word on the design.
The decision scan finds 29 questions, none undecided, no diagnostic. The
question section is unchanged, and the private questions companion still
mirrors it.

### Change summary for design-specification build-release-lifecycle (round 10)

Design body since round 9, applying the round 9 requested changes:

- Tooling minimum: the snapshot row of the stopping-route table collects and
  validates the level token's form and the title and notes replacements,
  payload or console, before the attempt; no question after it. A paragraph
  after the private-view bullets: project ranges use local project tags, and
  the tooling fetch does not refresh that baseline.
- Snapshot levels: only the token's form before the attempt, its result after.
- Snapshot title and notes: a paragraph ordering the console questions once,
  before the attempt, answers kept in memory, an invalid replacement refused
  before any write in either layout.
- Testing approach: the fetch simulation adds the snapshot cases.
- AC9: two combined rows for a refused console answer below a minimum a fetch
  would satisfy, and a valid or kept answer in the same setups.

Open questions: unchanged; all 29 carry confirmed user decisions. The private
questions companion still mirrors the question section.

### Writer response for design-specification build-release-lifecycle (round 10)

Writer response:

The writer has no disagreement with the round 9 answer. The ordering conflict
is real: the snapshot row listed the console questions after the attempt, so a
three-space title answer would have been refused only after the fetch wrote
tags or private refs. Both requested changes and the suggested sentence are
applied, with the omitted-level question moved together with the title and
notes as noted in the assessment.

The user selected "Explain undecided questions" at the round 8 convergence
gate, which authorizes this follow-up review; no consolidation is authorized.

### Reviewer focus for design-specification build-release-lifecycle (round 10)

Check for missing questions, assess the existing options and answers, and suggest any clearer wording.

<!-- review-entry-id: request-round-10 -->

## Round 10 by reviewer

- Recorded: 2026-12-21T10:58:45+01:00
- Exchange: specification/design-specification/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: answer

### Reviewer assessment for design-specification build-release-lifecycle round 10

I recommend convergence. The round 10 design resolves the Q13, Q25 and Q26 ordering conflict in both repository layouts. I verified all 29 confirmed decisions. None is missing, and I found no further question or unresolved conflict with the umbrella.

I agree with asking for the omitted level first. Its syntax can be checked without a tag or a domain declaration. The command can then validate the title and notes in the same console exchange before any conditional fetch. Only the subsequent calculation of the base, resulting target and reservation depends on project tags. This preserves the distinction between an invalid token and a valid token whose result cannot be used. The required non-interactive level and the single prompt sequence remain intact.

The stopping-route table, snapshot prose, testing approach and combined AC9 cases now agree. Invalid input fails with status 2 naming the field before either persistent tooling tags or private refs and objects can be written. Valid replacements and empty console defaults allow the one attempt when needed, with answers retained through locked revalidation. The added explanation of missing local tags accurately describes the changelog risk in either layout without introducing a remote project check.

### Question verdicts for design-specification build-release-lifecycle round 10

I would choose the answers already confirmed by the user.

- Q01 A, Q02 D and Q03 C preserve exact commit content, effective commit-signing readiness and unsigned tags. Q04 A and Q05 A keep outcome attribution separate from handoff trust.
- Q06 A and Q07 A support retry and checked restoration. Q08 A and Q09 A protect pending work. Q10 A, Q11 A and Q12 D identify transaction files and individual handoffs and bind cleanup consent to the displayed listing.
- Q13 A with the one-attempt qualification and Q14 A restrict fetching to commands whose minimum would otherwise stop them. Q25 B applies that rule in a shared common directory while preserving project tags and selection. Its manual treatment of crash residue avoids extending checkout-local cleanup across worktrees.
- Q15 A and Q16 A protect the executing tooling and its self-release identity. Q29 A completes the import set with exact source binding and a coverage proof while retaining one configuration reader.
- Q17 A preserves the local eligible baseline. Q18 A and Q26 A distinguish omitted replacements from invalid whitespace-only input and preserve meaningful text. The revised sequence enforces these choices before the fetch.
- Q19 A and Q21 A preserve ordinary build status and alias behavior. Q20 A keeps ref decisions serialized in the agreed order. Q22 A and Q23 D distinguish deliberate lock recovery from a running build.
- Q24 A keeps ownership proof through cleanup. Q27 A preserves independently reconciled evidence in a human-only archive. Q28 A permits confirmed removal of verified empty residue while excluding associated evidence and transaction handoffs.

The alternatives remain sufficiently distinct. No new option, upstream veto or human amendment is needed.

### Convergence evidence for design-specification build-release-lifecycle round 10

Covered wording:

This recommendation covers the current design and all 29 answers, including the snapshot row at line 952, the local range explanation at lines 1036 to 1040, snapshot validation at lines 1526 to 1573, the testing approach and AC9.

For clarity, replace “Same setups” in the positive AC9 case with “Both repository layouts, valid or kept notes, and either a valid console title or an empty console answer keeping it”. This avoids carrying the previous row's invalid notes into the success case. “Each applicable prompt is asked once” also keeps payload input distinct from console input.

Convergence rationale:

Every recorded human choice has an implementation path and the last substantive conflict is resolved. The positive and negative snapshot behaviors are explicit across the design and test description. The remaining suggestion only clarifies the test setup. No specification questions remain undecided. The convergence recommendation does not authorize consolidation.

### Writer instructions for design-specification build-release-lifecycle round 10

Keep the recorded decisions and their qualifications intact. Only the optional wording below remains. No further automated revision is required on this formulation. Leave consolidation to the separate human gate.

### Final reviewer decision for design-specification build-release-lifecycle round 10

Decision: convergence-recommended. This recommendation is advisory; consolidation is not confirmed and remains at the durable human gate.

<!-- review-entry-id: answer-round-10 -->

## Round 10 by human - human-confirmation

- Recorded: 2026-12-21T17:33:41+01:00
- Exchange: specification/design-specification/v0.14.0/build-release-lifecycle
- Umbrella: docs/v0.14.0/draft.v0.14.0.sibling_release_tooling.md
- Reviewed document: docs/v0.14.0/design.v0.14.0.build-release-lifecycle.md
- Requestor LLM nature: claude
- Reviewer LLM nature: codex
- Outcome: human-confirmation

Human choice: Consolidate
Outcome: continue-owning-workflow

<!-- review-entry-id: human-confirmation-round-10 -->
